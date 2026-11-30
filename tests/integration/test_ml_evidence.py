"""Native compatibility and exact approved pilot reason audit; no acquisition or models."""

import os
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from labgdd.adapters.bronze import sha256
from labgdd.config import load_settings
from labgdd.ml.decision_time import DecisionPolicy, simulate_decisions
from labgdd.ml.volatility import MINUTE
from labgdd.processing.ml_evidence import audit_approved_ml_eligibility
from labgdd.processing.ml_volatility import transform_synthetic_ml
from tests.integration import test_approved_sector as approved
from tests.integration.test_ml_volatility import frames
from tests.unit import test_ml_evidence as evidence
from tests.unit import test_ml_volatility as reference

spark = approved.spark
pytestmark = pytest.mark.skipif(os.name == "nt", reason="native evidence audit validated on Linux")


def test_zero_latency_policy_compatibility_with_native_v1(spark: Any) -> None:
    s = reference.session()
    lineage = reference.lineage()
    vintages = evidence.observation_set(s, lineage)
    policy = DecisionPolicy("bar_close", 0, 0, 0, "fixture://native-compatibility")
    rows = simulate_decisions(
        lineage, (s,), vintages, policy, label_snapshot_at=s.session_close + MINUTE
    )
    sf, rf = frames(spark, (s,), tuple(v.observation for v in vintages))
    native = transform_synthetic_ml(sf, rf, lineage)
    lookup = {
        (r.origin.replace(tzinfo=s.session_open.tzinfo), r.horizon): r for r in native.collect()
    }
    assert len(lookup) == len(rows) == 520
    for row in rows:
        r = lookup[row.nominal_close, row.horizon]
        for a, b in zip(row.features, r.features, strict=True):
            assert (a is None and b is None) or a == pytest.approx(b, abs=1e-12, rel=1e-10)
        assert (row.target is None and r.target is None) or row.target == pytest.approx(
            r.target, abs=1e-12, rel=1e-10
        )
        assert row.simulation_feature_eligible == r.feature_eligible
        assert row.target_start == r.target_start.replace(tzinfo=s.session_open.tzinfo)
        assert not row.strict_real_pit_eligible


def test_optional_exact_pilot_bounded_reason_audit(spark: Any) -> None:
    root = Path(__file__).resolve().parents[2]
    settings = load_settings(root / "config/project.toml")
    dataset = "gold-study-cohort-20260914-multisymbol-expected-v1"
    run = UUID("39ab367c-c6d2-480d-8c94-f35f767ed289")
    manifest = settings.data_root / "gold" / f"dataset={dataset}" / f"run={run}" / "manifest.json"
    if not manifest.parent.exists() and not manifest.parent.is_symlink():
        pytest.skip("optional exact approved pilot absent")
    registry = root / "config/gold_publications.toml"
    silver = root / "config/silver_publications.toml"
    before = tuple(sha256(p) for p in (manifest, registry, silver))
    result = audit_approved_ml_eligibility(
        spark,
        settings,
        registry=registry,
        silver_registry=silver,
        research_reference=root / "config/research_universe.toml",
        dataset_version=dataset,
        run_id=run,
        manifest_sha256="d97b0e48c8463b6a97aa58e576e7f24998b4246f496fabaa286982177ab605b2",
    )
    assert (
        result.candidates,
        result.mathematical_histories,
        result.financial_targets,
        result.strict_pit_features,
    ) == (46800, 3960, 5117, 0)
    assert sum(n for _, n in result.feature_reasons) == 46800
    assert dict(result.feature_reasons)["feature_availability_unverified"] == 3960
    assert before == tuple(sha256(p) for p in (manifest, registry, silver))
    print("Actual pilot feature reasons:", dict(result.feature_reasons))
    assert len(result.fingerprint) == 64


@pytest.mark.parametrize("partitions", [1, 3])
def test_independent_close_path_clock_mapping_matches_native_finance(
    spark: Any, partitions: int
) -> None:
    from dataclasses import replace

    from tests.unit.test_ml_evidence_review import close_path_fixture

    s, lineage, returns, _ = close_path_fixture()
    zero = tuple(replace(r, captured_at=r.return_end, available_at=r.return_end) for r in returns)
    sf, rf = frames(spark, (s,), zero)
    native = transform_synthetic_ml(
        sf.repartition(partitions),
        rf.orderBy("return_end", ascending=False).repartition(partitions),
        lineage,
    )
    lookup = {
        (r.origin.replace(tzinfo=s.session_open.tzinfo), r.horizon): r for r in native.collect()
    }
    assert len(lookup) == 520
    for kind in ("bar_close", "delayed", "last_confirmed"):
        latency = 0 if kind == "bar_close" else 20
        policy = DecisionPolicy(
            kind,
            30 if kind == "delayed" else 0,
            5 if kind == "delayed" else 0,
            1 if kind == "last_confirmed" else 0,
            "fixture://native-clock-review",
        )
        rows = simulate_decisions(
            lineage,
            (s,),
            tuple(evidence.vintage(r, lineage, delay=latency) for r in returns),
            policy,
            label_snapshot_at=s.session_close + MINUTE,
            bar_evidence=evidence.raw_bars(s, lineage, latency),
        )
        for row in rows:
            if row.simulation_feature_eligible:
                assert row.feature_event_end is not None
                expected = lookup[row.feature_event_end, row.horizon]
                assert expected.feature_eligible
                assert row.features == pytest.approx(expected.features, abs=1e-12, rel=1e-10)
            else:
                assert row.features == (None,) * 12
            target = lookup.get((row.target_origin, row.horizon))
            expected_value = target.target if target is not None else None
            if expected_value is None:
                assert row.target is None
            else:
                assert row.target == pytest.approx(expected_value, abs=1e-12, rel=1e-10)
            assert not row.strict_real_pit_eligible
