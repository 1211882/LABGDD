"""Native independent ML review, offline and read-only for approved evidence."""

import os
from dataclasses import replace
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from labgdd.adapters.bronze import sha256
from labgdd.config import load_settings
from labgdd.ml.volatility import MINUTE, build_synthetic_dataset
from labgdd.processing import ml_volatility as native
from labgdd.processing.expected_gold import _source_sha256
from tests.integration import test_approved_sector as approved
from tests.integration.test_ml_volatility import frames
from tests.unit import test_ml_volatility as reference

spark = approved.spark

pytestmark = pytest.mark.skipif(os.name == "nt", reason="native ML review validated on Linux")


def test_shuffle_changes_and_future_corrections_cannot_change_past_features(spark: Any) -> None:
    from pyspark.sql import functions as F

    s = reference.session()
    obs = reference.returns(s)
    origin = s.session_open + 65 * MINUTE
    late = tuple(
        replace(r, available_at=r.return_end + 30 * MINUTE) if r.return_end == origin else r
        for r in obs
    )
    sf, rf = frames(spark, (s,), late)
    lineage = reference.lineage()
    old = spark.conf.get("spark.sql.shuffle.partitions")
    try:
        spark.conf.set("spark.sql.shuffle.partitions", "1")
        first = native.transform_synthetic_ml(sf, rf, lineage).cache()
        assert first.count() == 520
        spark.conf.set("spark.sql.shuffle.partitions", "5")
        replay = native.transform_synthetic_ml(
            sf.repartition(3), rf.orderBy(F.desc("return_end")).repartition(4), lineage
        )
        assert first.exceptAll(replay).count() == 0 and replay.exceptAll(first).count() == 0
        changed = tuple(replace(r, value=0.1) if r.return_end > origin else r for r in late)
        _, future = frames(spark, (s,), changed)
        after = native.transform_synthetic_ml(sf, future, lineage)
        fields = [
            "sample_id",
            "features",
            "feature_reason",
            "feature_eligible",
            "feature_available_at",
        ]
        before_features = first.filter(F.col("origin") <= origin).select(*fields)
        after_features = after.filter(F.col("origin") <= origin).select(*fields)
        assert before_features.exceptAll(after_features).count() == 0
        expected = build_synthetic_dataset(lineage, (s,), late)
        late_row = next(r for r in expected if r.origin == origin and r.horizon == 5)
        observed = first.filter((F.col("origin") == origin) & (F.col("horizon") == 5)).first()
        assert observed is not None
        assert (
            observed.feature_reason == late_row.feature_reason == "feature_available_after_origin"
        )
        assert (
            observed.features == [None] * 12
            and observed.feature_available_at.replace(tzinfo=origin.tzinfo) == origin + 30 * MINUTE
        )
        with pytest.raises(ValueError):
            native.transform_synthetic_ml(
                sf, rf, replace(lineage, input_authority="approved_expected_gold")
            )
    finally:
        spark.conf.set("spark.sql.shuffle.partitions", old)
        if "first" in locals():
            first.unpersist()


def selected(root: Path) -> dict[str, Any]:
    return dict(
        registry=root / "config/gold_publications.toml",
        silver_registry=root / "config/silver_publications.toml",
        research_reference=root / "config/research_universe.toml",
        dataset_version="gold-study-cohort-20260914-multisymbol-expected-v1",
        run_id=UUID("39ab367c-c6d2-480d-8c94-f35f767ed289"),
        manifest_sha256="d97b0e48c8463b6a97aa58e576e7f24998b4246f496fabaa286982177ab605b2",
    )


@pytest.mark.parametrize("present", [False, True])
def test_missing_or_corrupt_selected_source_is_not_a_valid_projection(
    spark: Any, tmp_path: Path, present: bool
) -> None:
    root = Path(__file__).resolve().parents[2]
    args = selected(root)
    settings = replace(load_settings(root / "config/project.toml"), data_root=tmp_path)
    if present:
        path = (
            tmp_path
            / "gold"
            / f"dataset={args['dataset_version']}"
            / f"run={args['run_id']}"
            / "manifest.json"
        )
        path.parent.mkdir(parents=True)
        path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        native.project_approved_ml_candidates(spark, settings, **args)


@pytest.mark.parametrize("changed", ["implementation", "registry"])
def test_optional_approved_projection_rechecks_after_materialization(
    spark: Any, monkeypatch: Any, changed: str
) -> None:
    root = Path(__file__).resolve().parents[2]
    settings = load_settings(root / "config/project.toml")
    args = selected(root)
    manifest = (
        settings.data_root
        / "gold"
        / f"dataset={args['dataset_version']}"
        / f"run={args['run_id']}"
        / "manifest.json"
    )
    if not manifest.parent.exists() and not manifest.parent.is_symlink():
        pytest.skip("optional exact approved multi-symbol Gold absent")
    protected = (manifest, args["registry"], args["silver_registry"])
    before = tuple(sha256(p) for p in protected)
    calls = 0
    if changed == "implementation":
        original = _source_sha256

        def code() -> str:
            nonlocal calls
            calls += 1
            return original() if calls == 1 else "0" * 64

        monkeypatch.setattr(native, "_source_sha256", code)
    else:
        original_sha = sha256

        def digest(path: Path) -> str:
            nonlocal calls
            if path == args["registry"]:
                calls += 1
                if calls > 1:
                    return "0" * 64
            return original_sha(path)

        monkeypatch.setattr(native, "sha256", digest)
    with pytest.raises(ValueError, match="changed during projection"):
        native.project_approved_ml_candidates(spark, settings, **args)
    assert calls == 2
    assert tuple(sha256(p) for p in protected) == before
