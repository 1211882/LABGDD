"""Native/scalar parity and optional read-only actual Gold projection; no publication."""

import os
from dataclasses import asdict, replace
from datetime import UTC, date
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from labgdd.adapters.bronze import sha256
from labgdd.adapters.calendar import xnys_snapshot
from labgdd.config import load_settings
from labgdd.ml.volatility import HORIZONS, MINUTE, MLSession, build_synthetic_dataset
from labgdd.processing.ml_volatility import (
    ml_return_schema,
    ml_session_schema,
    project_approved_ml_candidates,
    transform_synthetic_ml,
)
from labgdd.sector_policy import _canonical
from tests.integration import test_approved_sector as approved
from tests.unit import test_ml_volatility as reference

spark = approved.spark
pytestmark = pytest.mark.skipif(os.name == "nt", reason="native ML integration validated on Linux")


def frames(spark: Any, sessions: tuple[Any, ...], observations: tuple[Any, ...]) -> tuple[Any, Any]:
    return (
        spark.createDataFrame([tuple(asdict(s).values()) for s in sessions], ml_session_schema()),
        spark.createDataFrame(
            [tuple(asdict(r).values()) for r in observations], ml_return_schema()
        ),
    )


@pytest.mark.parametrize("mode", ["complete", "missing_late", "unknown", "partial_unknown"])
def test_native_reference_parity_all_horizons_calendar_and_partition_replay(
    spark: Any, mode: str
) -> None:
    labels = ("2026-03-06", "2026-03-09", "2026-10-30", "2026-11-02", "2026-11-27")
    calendar = xnys_snapshot(date(2026, 3, 6), date(2026, 11, 27))
    selected = tuple(s for s in calendar.sessions if s.label in labels)
    sessions = tuple(MLSession("AAPL", s.label, s.open, s.close) for s in selected)
    assert [s.session_open.hour for s in sessions] == [14, 13, 13, 14, 14]
    assert int((sessions[-1].session_close - sessions[-1].session_open) / MINUTE) == 210
    observations = tuple(r for s in sessions for r in reference.returns(s))
    if mode == "missing_late":
        observations = tuple(
            replace(r, available_at=r.return_end + 100 * MINUTE)
            if r.return_end == sessions[0].session_open + 70 * MINUTE
            else r
            for r in observations
            if r.return_end != sessions[0].session_open + 90 * MINUTE
        )
    elif mode == "partial_unknown":
        observations = tuple(
            replace(r, available_at=None)
            if r.return_end == sessions[0].session_open + 70 * MINUTE
            else r
            for r in observations
        )
    elif mode == "unknown":
        observations = tuple(replace(r, available_at=None, captured_at=None) for r in observations)
    names = ("provider", "version", "calendar", "timezone", "tzdata_version", "schedule_sha256")
    lineage = replace(
        reference.lineage(), calendar_json=_canonical({k: calendar.metadata[k] for k in names})
    )
    expected = build_synthetic_dataset(lineage, sessions, observations)
    sf, rf = frames(spark, sessions, observations)
    native = transform_synthetic_ml(sf, rf, lineage)
    actual = {r.sample_id: r.asDict() for r in native.collect()}
    assert len(actual) == len(expected) == (390 * 4 + 210) * 4
    for row in expected:
        found = actual[row.sample_id]
        assert found["dataset_id"] == row.lineage.dataset_id
        assert (
            found["measurement_version"] == "2.0.0"
            and found["publication_status"] == "not_published"
        )
        for field in (
            "feature_eligible",
            "target_eligible",
            "feature_reason",
            "target_reason",
            "history_complete",
            "missing_feature_returns",
        ):
            assert found[field] == getattr(row, field)
        for field in (
            "origin",
            "feature_window_start",
            "feature_window_end",
            "target_start",
            "target_end",
            "target_available_at",
            "feature_available_at",
        ):
            value = found[field]
            assert (value.replace(tzinfo=UTC) if value is not None else None) == getattr(row, field)
        for a, b in zip(found["features"], row.features, strict=True):
            assert (a is None and b is None) or a == pytest.approx(b, abs=1e-12, rel=1e-10)
        assert (found["target"] is None and row.target is None) or found["target"] == pytest.approx(
            row.target, abs=1e-12, rel=1e-10
        )
    if mode == "complete":
        replay = transform_synthetic_ml(sf.repartition(3), rf.repartition(2), lineage)
        assert native.exceptAll(replay).count() == 0 and replay.exceptAll(native).count() == 0
    assert set(r.horizon for r in expected) == set(HORIZONS)


@pytest.mark.parametrize(
    "bad", ["duplicate", "null", "wrong_type", "future_capture", "first_return", "session_label"]
)
def test_native_fail_closed(spark: Any, bad: str) -> None:
    from pyspark.sql import functions as F

    s = reference.session()
    obs = reference.returns(s)
    if bad == "duplicate":
        obs = (*obs, obs[-1])
    elif bad == "future_capture":
        obs = (
            *obs[:-1],
            replace(obs[-1], captured_at=obs[-1].return_end + MINUTE, available_at=None),
        )
        # Contradict the unavailable capture by assigning an earlier availability in Spark below.
    elif bad == "first_return":
        obs = (replace(obs[0], eligible=True, value=0.001, reason=None), *obs[1:])
    sf, rf = frames(spark, (s,), obs)
    if bad == "session_label":
        sf = sf.withColumn("session_id", F.lit("2026-02-30"))
        rf = rf.withColumn("session_id", F.lit("2026-02-30"))
    if bad == "null":
        sf = sf.withColumn("expected_eligible", F.lit(None).cast("boolean"))
    if bad == "wrong_type":
        rf = rf.withColumn("value", F.col("value").cast("string"))
    if bad == "future_capture":
        rf = rf.withColumn("available_at", F.col("return_end"))
    with pytest.raises(ValueError):
        transform_synthetic_ml(sf, rf, reference.lineage())


def test_optional_approved_gold_candidates_preserve_real_evidence_and_deny_pit(spark: Any) -> None:
    root = Path(__file__).resolve().parents[2]
    settings = load_settings(root / "config/project.toml")
    dataset = "gold-study-cohort-20260914-multisymbol-expected-v1"
    run = UUID("39ab367c-c6d2-480d-8c94-f35f767ed289")
    manifest = settings.data_root / "gold" / f"dataset={dataset}" / f"run={run}" / "manifest.json"
    if not manifest.parent.exists() and not manifest.parent.is_symlink():
        pytest.skip("optional exact approved multi-symbol Gold absent")
    registries = (root / "config/gold_publications.toml", root / "config/silver_publications.toml")
    before = tuple(sha256(p) for p in (manifest, *registries))
    args: dict[str, Any] = dict(
        registry=registries[0],
        silver_registry=registries[1],
        research_reference=root / "config/research_universe.toml",
        dataset_version=dataset,
        run_id=run,
        manifest_sha256="d97b0e48c8463b6a97aa58e576e7f24998b4246f496fabaa286982177ab605b2",
    )
    candidate = project_approved_ml_candidates(spark, settings, **args)
    from pyspark.sql import functions as F

    totals = candidate.rows.agg(
        F.count("*").alias("rows"),
        F.sum(F.col("history_complete").cast("long")).alias("mathematical_history"),
        F.sum(F.col("feature_eligible").cast("long")).alias("pit_features"),
        F.sum(F.col("target_eligible").cast("long")).alias("targets"),
    ).first()
    assert totals is not None
    assert totals.rows == 46800 and totals.mathematical_history == 3960 and totals.targets == 5117
    assert totals.pit_features == 0
    assert candidate.rows.filter(F.col("feature_available_at").isNotNull()).count() == 0
    assert candidate.lineage.input_authority == "approved_expected_gold"
    assert candidate.lineage.source.manifest_sha256 == args["manifest_sha256"]
    assert candidate.rows.select("symbol").distinct().count() == 30
    assert before == tuple(sha256(p) for p in (manifest, *registries))
    print("Real read-only ML candidates:", totals.asDict())
    with pytest.raises(ValueError):
        project_approved_ml_candidates(spark, settings, **{**args, "manifest_sha256": "0" * 64})
