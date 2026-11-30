"""Read-only physical and synthetic native readiness checks; no authenticated requests."""

import json
import os
from dataclasses import replace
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
        inspect_completed_manifest(unit, result.manifest, pin, expected_attempt_id=ATTEMPT) == pin
    )
    assert sha256(result.manifest) == pin
    with pytest.raises(ValueError):
        inspect_completed_manifest(
            plan.requests[1], result.manifest, pin, expected_attempt_id=ATTEMPT
        )
    with pytest.raises(ValueError):
        inspect_completed_manifest(unit, result.manifest, "f" * 64, expected_attempt_id=ATTEMPT)
    doc = json.loads(result.manifest.read_text(encoding="utf-8"))
    artifact = result.manifest.parent / doc["artifacts"][0]["path"]
    artifact.write_bytes(artifact.read_bytes() + b"corrupt-synthetic-fixture")
    with pytest.raises(ValueError):
        inspect_completed_manifest(unit, result.manifest, pin, expected_attempt_id=ATTEMPT)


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
