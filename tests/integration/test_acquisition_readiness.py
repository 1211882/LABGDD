"""Read-only physical and synthetic native readiness checks; no authenticated requests."""

import json
import os
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from labgdd.adapters.bronze import sha256
from labgdd.adapters.calendar import xnys_snapshot
from labgdd.config import load_settings
from labgdd.ml.acquisition_evidence import inspect_completed_manifest
from labgdd.processing.expected_series import generate_xnys_expected_series
from labgdd.processing.expected_series_spark import expected_series_frame
from labgdd.processing.historical import acquire_historical
from tests.integration import test_approved_sector as native
from tests.integration.test_historical_acquisition import client, response
from tests.unit.test_acquisition_readiness import ATTEMPT, NOW, ROOT, build, payload

spark = native.spark


def test_planned_manifest_checks_and_substitution(tmp_path: Path) -> None:
    plan = build()
    unit = plan.requests[0]
    settings = replace(load_settings(ROOT / "config/project.toml"), data_root=tmp_path / "data")
    fake, transport = client([response(payload(("AAPL",), unit.request.start, 2))])
    result = acquire_historical(
        settings, unit.request, fake, acquisition_id=ATTEMPT, clock=lambda: NOW
    )
    assert result.status == "complete" and len(transport.calls) == 1
    pin = sha256(result.manifest)
    assert (
        inspect_completed_manifest(
            unit, result.manifest, pin, expected_attempt_id=ATTEMPT, inspected_at=datetime.now(UTC)
        )
        == pin
    )
    assert sha256(result.manifest) == pin
    with pytest.raises(ValueError):
        inspect_completed_manifest(
            plan.requests[1],
            result.manifest,
            pin,
            expected_attempt_id=ATTEMPT,
            inspected_at=datetime.now(UTC),
        )
    with pytest.raises(ValueError):
        inspect_completed_manifest(
            unit,
            result.manifest,
            "f" * 64,
            expected_attempt_id=ATTEMPT,
            inspected_at=datetime.now(UTC),
        )
    doc = json.loads(result.manifest.read_text(encoding="utf-8"))
    artifact = result.manifest.parent / doc["artifacts"][0]["path"]
    artifact.write_bytes(artifact.read_bytes() + b"corrupt-synthetic-fixture")
    with pytest.raises(ValueError):
        inspect_completed_manifest(
            unit, result.manifest, pin, expected_attempt_id=ATTEMPT, inspected_at=datetime.now(UTC)
        )


@pytest.mark.skipif(os.name == "nt", reason="native proposed-scope parity verified on Linux")
def test_expanded_expected_population_native_strict_history_stays_ineligible(spark: Any) -> None:
    plan = build()
    calendar = xnys_snapshot(
        plan.requests[0].request.start.date(), plan.requests[-1].request.start.date()
    )
    reference = generate_xnys_expected_series(
        plan.scope.universe, calendar, tuple(r.session_id for r in plan.requests)
    )
    assert len(reference.rows) == 1860
    frame = expected_series_frame(
        spark,
        reference,
        source="alpaca",
        feed="iex",
        timeframe="1Min",
        adjustment="raw",
        strict_historical=True,
    )
    assert frame.count() == 1860
    assert frame.filter("expected_eligible").count() == 0
    assert frame.select("symbol").distinct().count() == 30
    assert frame.filter("session_membership_status != 'full_session'").count() == 0
    assert plan.scope.status == "proposed_not_approved" and not plan.execution_authorized


@pytest.mark.parametrize(
    "mutation",
    [
        "policy",
        "symbols",
        "calendar",
        "counts",
        "attempts",
        "future",
        "response_digest",
        "response_token",
        "response_schema",
        "observation_identity",
        "observation_value",
        "partial",
        "feed",
        "acquisition_copy",
    ],
)
def test_resealed_manifest_consistency_rejected(tmp_path: Path, mutation: str) -> None:
    import pyarrow as pa
    import pyarrow.parquet as pq

    unit = build().requests[0]
    settings = replace(load_settings(ROOT / "config/project.toml"), data_root=tmp_path / "data")
    fake, _ = client([response(payload(("AAPL",), unit.request.start, 2))])
    result = acquire_historical(
        settings, unit.request, fake, acquisition_id=ATTEMPT, clock=lambda: NOW
    )
    manifest = result.manifest
    doc = json.loads(manifest.read_text(encoding="utf-8"))
    if mutation == "policy":
        doc["policy"]["max_pages"] = 100
    elif mutation == "symbols":
        doc["symbols"] = ["AAPL"]
    elif mutation == "calendar":
        doc["calendar"]["version"] = "forged"
        (manifest.parent / "calendar.json").write_text(
            json.dumps(doc["calendar"]), encoding="utf-8"
        )
    elif mutation == "counts":
        doc["observations"] = 99
    elif mutation == "attempts":
        doc["request_attempts"] = 0
    elif mutation == "future":
        doc["finished_at"] = "2099-01-01T00:00:00+00:00"
    elif mutation == "partial":
        doc["status"] = "failed"
    elif mutation == "feed":
        doc["feed"] = "sip"
    elif mutation == "acquisition_copy":
        path = manifest.parent / "acquisition.json"
        initial = json.loads(path.read_text(encoding="utf-8"))
        initial["symbols"] = ["AAPL"]
        path.write_text(json.dumps(initial), encoding="utf-8")
    else:
        kind = "response" if mutation.startswith("response") else "observations"
        path = manifest.parent / (kind + "-000001.parquet")
        table = pq.ParquetFile(path).read()
        rows = table.to_pylist()
        if mutation == "response_digest":
            rows[0]["body_sha256"] = "f" * 64
        elif mutation == "response_token":
            rows[0]["request_token"] = "unexpected"
        elif mutation == "observation_identity":
            rows[0]["observation_id"] = "f" * 64
        elif mutation == "observation_value":
            rows[0]["raw_json"] = "{}"
        else:
            table = table.drop(["body_sha256"])
        pq.write_table(pa.Table.from_pylist(rows, schema=table.schema), path)
    # Reseal the synthetic inventory: these are semantic tests beyond corruption hashes.
    for artifact in doc["artifacts"]:
        path = manifest.parent / artifact["path"]
        artifact.update(sha256=sha256(path), bytes=path.stat().st_size)
    manifest.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(ValueError):
        inspect_completed_manifest(
            unit,
            manifest,
            sha256(manifest),
            expected_attempt_id=ATTEMPT,
            inspected_at=datetime.now(UTC),
        )
