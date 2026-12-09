"""Synthetic trace guards: no provider calls, fitting or scientific contract changes."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from labgdd.ml.volatility import FEATURE_NAMES
from scripts.build_ml_defense import trace_fields


def fixture() -> tuple[dict[str, Any], dict[str, Any]]:
    origin = datetime(2026, 10, 19, 14, 31, tzinfo=UTC)
    common = dict(
        sample_id="synthetic",
        symbol="AAPL",
        sector="Technology",
        session_id="2026-10-19",
        origin=str(origin),
        horizon="15",
        target_end=str(origin + timedelta(minutes=15)),
    )
    prediction = dict(**common, actual="0.003", prediction="0.002", absolute_error="0.001")
    feature = dict(
        **common,
        target="0.003",
        target_start=str(origin + timedelta(minutes=1)),
        session_close="2026-10-19T20:00:00+00:00",
        feature_window_start=str(origin - timedelta(minutes=60)),
        feature_window_end=str(origin),
        strict_pit_eligible="False",
        feature_available_at="NULL",
        target_available_at="NULL",
        pit_reason="original_availability_unverified",
        **dict.fromkeys(FEATURE_NAMES, "0.001"),
    )
    return prediction, feature


def test_exact_trace_keeps_future_target_separate_from_historical_features() -> None:
    prediction, feature = fixture()
    row = trace_fields(prediction, feature)
    assert row["sample_id"] == feature["sample_id"]
    assert row["actual"] == feature["target"]
    assert "actual" not in FEATURE_NAMES and "target" not in FEATURE_NAMES
    assert row["feature_available_at"] == "NULL"


@pytest.mark.parametrize(
    "field,value,reason",
    [
        ("sample_id", "different", "key_mismatch"),
        ("target", "0.004", "target_mismatch"),
        ("feature_window_end", "2026-10-19T14:32:00+00:00", "future_feature"),
        ("target_start", "2026-10-19T14:31:00+00:00", "target_bounds"),
        ("strict_pit_eligible", "True", "PIT_claim"),
        ("lag_rv_15", "NaN", "nonfinite_historical_feature"),
    ],
)
def test_trace_rejects_mismatches_and_future_feature_information(
    field: str, value: str, reason: str
) -> None:
    prediction, feature = fixture()
    feature[field] = value
    with pytest.raises(ValueError, match=reason):
        trace_fields(prediction, feature)


def test_trace_rejects_nonfinite_prediction() -> None:
    prediction, feature = fixture()
    prediction["prediction"] = "NaN"
    with pytest.raises(ValueError, match="invalid_prediction_value"):
        trace_fields(prediction, feature)
