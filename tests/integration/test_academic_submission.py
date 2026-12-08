"""Offline audit failure boundaries; no authoring applications or market requests."""

import json
import math
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from scripts import finalize_academic_submission as package
from scripts import prepare_academic_submission as audit


def test_manifest_checksums_and_escape(tmp_path: Path) -> None:
    artifact = tmp_path / "values.txt"
    artifact.write_text("fixture", encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps({"artifacts": [{"path": "values.txt", "sha256": audit.sha(artifact)}]}),
        encoding="utf-8",
    )
    pin = audit.sha(manifest)
    audit.verify_manifest(manifest, pin, tmp_path)
    artifact.write_text("tampered", encoding="utf-8")
    with pytest.raises(ValueError, match="artifact_checksum"):
        audit.verify_manifest(manifest, pin, tmp_path)
    with pytest.raises(ValueError, match="manifest_checksum"):
        audit.verify_manifest(manifest, "0" * 64, tmp_path)
    manifest.write_text(
        json.dumps({"artifacts": [{"path": "../outside.txt", "sha256": "0" * 64}]}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="path_escape"):
        audit.verify_manifest(manifest, audit.sha(manifest), tmp_path)


def test_csv_nulls_are_not_zero_and_timestamps_are_exact(tmp_path: Path) -> None:
    path = tmp_path / "fixture.csv"
    expected: list[dict[str, Any]] = [
        {"value": None, "instant": datetime(2026, 10, 19, tzinfo=UTC)}
    ]
    audit.write_csv(path, expected)
    audit.verify_csv(path, expected)
    path.write_text("value,instant\n0,2026-10-19T00:00:00+00:00\n", encoding="utf-8")
    with pytest.raises(ValueError, match="null_changed"):
        audit.verify_csv(path, expected)


def test_metrics_use_row_errors_and_exact_population() -> None:
    rows = [
        {
            "model": "persistence",
            "horizon": "5",
            "symbol": "AAPL",
            "prediction": "4",
            "actual": "2",
            "paired_evaluation_eligible": "True",
        },
        {
            "model": "persistence",
            "horizon": "5",
            "symbol": "MSFT",
            "prediction": "1",
            "actual": "5",
            "paired_evaluation_eligible": "True",
        },
        {
            "model": "persistence",
            "horizon": "5",
            "symbol": "MSFT",
            "prediction": "1000",
            "actual": "5",
            "paired_evaluation_eligible": "False",
        },
    ]
    metric = {
        "model": "persistence",
        "horizon": 5,
        "symbol": "ALL",
        "samples": 2,
        "MAE": 3,
        "RMSE": math.sqrt(10),
    }
    audit.verify_metrics(rows, [metric])
    with pytest.raises(ValueError, match="numeric_reconciliation"):
        audit.verify_metrics(rows, [dict(metric, RMSE=3)])
    with pytest.raises(ValueError, match="sample_count"):
        audit.verify_metrics(rows, [dict(metric, samples=3)])


@pytest.mark.parametrize("case", ["holdout", "availability"])
def test_ml_audit_rejects_holdout_or_fabricated_availability(case: str) -> None:
    row: dict[str, Any] = {
        "sample_id": "fixture",
        "symbol": "AAPL",
        "session_id": "2026-11-02" if case == "holdout" else "2026-10-19",
        "origin": datetime(2026, 10, 19, tzinfo=UTC),
        "horizon": 5,
        "strict_pit_eligible": True,
        "feature_available_at": None,
        "target_available_at": None,
    }
    with pytest.raises(ValueError, match="holdout_or_horizon|availability_claim"):
        audit.verify_ml([row], [], [], [])


def test_package_rejects_non_owned_target(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(package, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="owned_submission"):
        package.finalize(tmp_path / "outside", tmp_path / "outside/render", "0" * 64)


def test_package_rejects_unpinned_render(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(package, "ROOT", tmp_path)
    root = tmp_path / "data/submission/run=fixture"
    render = root / "render/run=fixture"
    render.mkdir(parents=True)
    (render / "render-manifest.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="render_identity"):
        package.finalize(root, render, "0" * 64)
