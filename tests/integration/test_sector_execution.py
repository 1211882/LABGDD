"""Synthetic lifecycle only; optional real pilot is exclusively read-only."""

import json
import os
import shutil
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from labgdd.adapters.bronze import sha256
from labgdd.config import load_settings
from labgdd.processing.sector_execution import (
    SectorExecutionRequest,
    preflight_sector_execution,
    require_real_staging,
)
from labgdd.processing.sector_publication import (
    inspect_sector_candidate,
    publish_synthetic_sector_gold,
)
from labgdd.sector_policy import PublicationPolicy, PublicationSourceIdentity
from tests.integration import test_sector_publication as foundation

spark = foundation.spark
fixture_root = foundation.fixture_root
pytestmark = pytest.mark.skipif(os.name == "nt", reason="native execution safeguards run on Linux")


def request(root: Path, *, strict: bool = False) -> SectorExecutionRequest:
    publication = foundation._request(root, strict=strict)
    policy = PublicationPolicy("eligible_sector_analytics" if strict else "diagnostic_research")
    return SectorExecutionRequest(
        PublicationSourceIdentity(
            publication.input_dataset_version,
            publication.input_run_id,
            publication.input_manifest_sha256,
        ),
        publication.gold_registry,
        publication.silver_registry,
        publication.research_reference,
        policy,
        policy.fingerprint,
        publication.eligibility_policy,
    )


@pytest.mark.parametrize("strict", [False, True])
def test_denied_real_boundary_then_existing_synthetic_lifecycle(
    fixture_root: Path,
    spark: Any,
    strict: bool,
) -> None:
    settings = foundation._settings(fixture_root)
    selected = request(fixture_root, strict=strict)
    registry_before = {str(p): sha256(p) for p in (fixture_root / "config").glob("*.toml")}
    sector_root = settings.data_root / "sector_gold"
    before = {
        p.relative_to(sector_root).as_posix(): sha256(p)
        for p in sector_root.rglob("*")
        if p.is_file()
    }
    result = preflight_sector_execution(spark, settings, selected)
    assert not result.executable and not result.staging_eligible
    assert result.readiness.evidence()["evidence_kind"] == "synthetic_fixture"
    assert not result.assessment.evidence_qualifies_for_review
    assert "unsupported_evidence_classification" in result.plan.blockers
    with pytest.raises(PermissionError):
        require_real_staging(result, result.plan.fingerprint)
    assert before == {
        p.relative_to(sector_root).as_posix(): sha256(p)
        for p in sector_root.rglob("*")
        if p.is_file()
    }
    # This separately accepted test-only route requires a manifested synthetic source.
    # It does not consume the denied real plan or confer approval.
    publication = foundation._request(fixture_root, strict=strict)
    manifest = publish_synthetic_sector_gold(spark, settings, publication)
    doc = inspect_sector_candidate(spark, settings, publication, manifest, sha256(manifest))
    assert doc["evidence_kind"] == "synthetic_fixture"
    assert doc["publication_status"] == "pending_architecture_review"
    assert doc["counts"]["windows"] == {"rows": 360, "eligible": 0 if strict else 240}
    assert doc["counts"]["correlations"]["rows"] == 3600
    assert registry_before == {str(p): sha256(p) for p in (fixture_root / "config").glob("*.toml")}
    assert not (fixture_root / "config/sector_publications.toml").exists()
    assert doc["input_gold_manifest_sha256"] == result.plan.source.manifest_sha256


def test_replaced_manifest_denied_before_any_staging(
    fixture_root: Path, spark: Any, tmp_path: Path
) -> None:
    root = tmp_path / "copy"
    shutil.copytree(fixture_root, root)
    selected = request(root)
    manifest = (
        root
        / "data/gold"
        / f"dataset={selected.source.dataset_version}/run={selected.source.run_id}/manifest.json"
    )
    manifest.write_text("{}")
    sector_root = root / "data/sector_gold"
    before = {
        p.relative_to(sector_root).as_posix(): sha256(p)
        for p in sector_root.rglob("*")
        if p.is_file()
    }
    with pytest.raises(ValueError):
        preflight_sector_execution(spark, foundation._settings(root), selected)
    assert before == {
        p.relative_to(sector_root).as_posix(): sha256(p)
        for p in sector_root.rglob("*")
        if p.is_file()
    }


def test_optional_real_pilot_execution_denied_without_outputs(spark: Any) -> None:
    root = Path(__file__).resolve().parents[2]
    settings = load_settings(root / "config/project.toml")
    dataset = "gold-study-cohort-20260914-multisymbol-expected-v1"
    identity = UUID("39ab367c-c6d2-480d-8c94-f35f767ed289")
    manifest = settings.data_root / "gold" / f"dataset={dataset}/run={identity}/manifest.json"
    if not manifest.parent.exists() and not manifest.parent.is_symlink():
        pytest.skip("optional exact real Gold evidence absent")
    source = PublicationSourceIdentity(
        dataset, identity, "d97b0e48c8463b6a97aa58e576e7f24998b4246f496fabaa286982177ab605b2"
    )
    paths = [root / "config/gold_publications.toml", root / "config/silver_publications.toml"]
    before = [sha256(p) for p in paths]
    sector_root = settings.data_root / "sector_gold"
    inventory = {
        p.relative_to(sector_root).as_posix(): sha256(p)
        for p in sector_root.rglob("*")
        if p.is_file()
    }
    for use in ("diagnostic_research", "eligible_sector_analytics"):
        policy = PublicationPolicy(use)
        selected = SectorExecutionRequest(
            source,
            paths[0],
            paths[1],
            root / "config/research_universe.toml",
            policy,
            policy.fingerprint,
        )
        result = preflight_sector_execution(spark, settings, selected)
        d = json.loads(result.plan.expected_coverage_json)
        assert len(d["coverage"]) == 30 and len(d["scope"]) == 6
        assert sum(g["requested_members"] for g in d["scope"]) == 5
        assert (
            d["expected_slots"],
            d["observed_slots"],
            d["outside_acquisition_slots"],
            d["requested_missing_slots"],
        ) == (11700, 1861, 9750, 89)
        assert result.assessment.evidence_qualifies_for_review == (use == "diagnostic_research")
        assert not result.assessment.scientific_eligible
        assert not result.executable and not result.staging_eligible
        with pytest.raises(PermissionError):
            require_real_staging(result, result.plan.fingerprint)
    assert before == [sha256(p) for p in paths]
    assert inventory == {
        p.relative_to(sector_root).as_posix(): sha256(p)
        for p in sector_root.rglob("*")
        if p.is_file()
    }
