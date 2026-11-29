"""Fresh authority and Spark replay review; only private synthetic fixtures mutate."""

import json
import os
import shutil
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from labgdd.adapters.bronze import sha256
from labgdd.processing.sector_execution import preflight_sector_execution, require_real_staging
from tests.integration import test_approved_sector as base
from tests.integration import test_sector_execution as fixtures
from tests.integration import test_sector_publication as foundation

spark = fixtures.spark
fixture_root = fixtures.fixture_root
pytestmark = pytest.mark.skipif(os.name == "nt", reason="native execution review runs on Linux")


def test_native_plan_replay_across_partition_orders_no_outputs(
    fixture_root: Path, spark: Any
) -> None:
    selected = fixtures.request(fixture_root)
    settings = foundation._settings(fixture_root)
    before = {str(p): sha256(p) for p in fixture_root.rglob("*") if p.is_file()}
    original = spark.conf.get("spark.sql.shuffle.partitions")
    try:
        spark.conf.set("spark.sql.shuffle.partitions", "1")
        first = preflight_sector_execution(spark, settings, selected)
        spark.conf.set("spark.sql.shuffle.partitions", "3")
        second = preflight_sector_execution(
            spark, settings, selected, expected_plan_sha256=first.plan.fingerprint
        )
        assert first == second
        assert first.plan.canonical_json() == second.plan.canonical_json()
        with pytest.raises(PermissionError):
            require_real_staging(second, first.plan.fingerprint)
    finally:
        spark.conf.set("spark.sql.shuffle.partitions", original)
    assert before == {str(p): sha256(p) for p in fixture_root.rglob("*") if p.is_file()}
    assert not (settings.data_root / "sector_gold").exists()


@pytest.mark.parametrize("failure", ["calendar", "research"])
def test_changed_calendar_or_research_fails_before_staging(
    fixture_root: Path, spark: Any, tmp_path: Path, failure: str
) -> None:
    root = tmp_path / "evidence"
    shutil.copytree(fixture_root, root)
    selected = fixtures.request(root)
    if failure == "research":
        selected.research_reference.write_text(
            selected.research_reference.read_text() + "\n# changed reference bytes\n"
        )
    else:
        manifest = (
            root
            / "data/gold"
            / f"dataset={selected.source.dataset_version}"
            / f"run={selected.source.run_id}"
            / "manifest.json"
        )
        metadata = json.loads(manifest.read_bytes())
        metadata["calendar_name"] = "XNAS"
        manifest.write_text(json.dumps(metadata))
        base._registry(selected.gold_registry, manifest, metadata, gold=True)
        selected = replace(
            selected, source=replace(selected.source, manifest_sha256=sha256(manifest))
        )
    before = {str(p): sha256(p) for p in root.rglob("*") if p.is_file()}
    with pytest.raises(ValueError):
        preflight_sector_execution(spark, foundation._settings(root), selected)
    assert before == {str(p): sha256(p) for p in root.rglob("*") if p.is_file()}
    assert not (root / "data/sector_gold").exists()


def test_manifest_replacement_after_plan_cannot_reuse_preflight(
    fixture_root: Path, spark: Any, tmp_path: Path
) -> None:
    root = tmp_path / "evidence"
    shutil.copytree(fixture_root, root)
    selected = fixtures.request(root)
    settings = foundation._settings(root)
    first = preflight_sector_execution(spark, settings, selected)
    manifest = (
        root
        / "data/gold"
        / f"dataset={selected.source.dataset_version}"
        / f"run={selected.source.run_id}"
        / "manifest.json"
    )
    manifest.write_text("{}")
    with pytest.raises(ValueError):
        preflight_sector_execution(
            spark, settings, selected, expected_plan_sha256=first.plan.fingerprint
        )
    with pytest.raises(PermissionError):
        require_real_staging(first, first.plan.fingerprint)
    assert not (root / "data/sector_gold").exists()
