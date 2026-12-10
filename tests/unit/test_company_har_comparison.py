"""Synthetic exact-pairing, missingness and numerical comparison checks."""

import hashlib
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from scripts.build_ml_defense import PIN
from scripts.compare_company_har import (
    HAR,
    compare_cases,
    index_har,
    paired_metrics,
    shared_pairs,
)


def row(horizon: int = 5, minute: int = 31, prediction: float = 0.3) -> dict[str, str]:
    origin = datetime(2026, 10, 19, 14, minute, tzinfo=UTC)
    actual = 0.2
    key = f"retrospective-v1|AAPL|2026-10-19|{origin.isoformat()}|{horizon}"
    return dict(
        sample_id=hashlib.sha256(key.encode()).hexdigest(),
        symbol="AAPL",
        sector="Technology",
        session_id="2026-10-19",
        horizon=str(horizon),
        origin=origin.isoformat(),
        target_end=(origin + timedelta(minutes=horizon)).isoformat(),
        model=HAR,
        actual=str(actual),
        prediction=str(prediction),
        absolute_error=str(abs(prediction - actual)),
        squared_error=str((prediction - actual) ** 2),
        paired_evaluation_eligible="True",
        strict_pit_ready="False",
        mode="retrospective_development_only",
    )


def indexed(rows: list[dict[str, str]]) -> Any:
    return index_har(rows, PIN, {"AAPL": "Technology"})


@pytest.mark.parametrize("horizon", [5, 15, 30, 60])
def test_exact_matching_numerics_and_order_replay(horizon: int) -> None:
    left = [row(horizon, 31), row(horizon, 32, 0.4)]
    right = [row(horizon, 31, 0.25), row(horizon, 32, 0.3)]
    pairs = shared_pairs(indexed(left), indexed(right))
    result = paired_metrics(pairs)
    assert result["n"] == 2
    assert result["pooled"]["MAE"] == pytest.approx(0.15)
    assert result["individual"]["MAE"] == pytest.approx(0.075)
    assert result["MAE_improvement_pct"] == pytest.approx(50)
    assert result["winner_RMSE"] == "individual"
    assert pairs == shared_pairs(indexed(list(reversed(left))), indexed(list(reversed(right))))


def test_duplicate_is_rejected_even_when_exact() -> None:
    with pytest.raises(ValueError, match="duplicate_har_forecast"):
        indexed([row(), row()])


@pytest.mark.parametrize("problem", ["target", "origin", "company", "horizon", "source"])
def test_inconsistent_shared_identity_is_rejected(problem: str) -> None:
    left = indexed([row()])
    value = next(iter(left.values()))
    changes = {
        "target": {"actual": 0.21},
        "origin": {"origin": value.origin + timedelta(minutes=1)},
        "company": {"symbol": "MSFT"},
        "horizon": {"horizon": 15},
        "source": {"source": "b" * 64},
    }
    with pytest.raises(ValueError, match="identity|inconsistent_shared"):
        shared_pairs(left, {value.sample: replace(value, **changes[problem])})


@pytest.mark.parametrize("problem", ["nonfinite", "negative", "time", "pit", "key", "loss"])
def test_invalid_forecast_evidence_rejected(problem: str) -> None:
    r = row()
    if problem == "nonfinite":
        r["prediction"] = "nan"
    elif problem == "negative":
        r["prediction"] = "-1"
    elif problem == "time":
        r["target_end"] = r["origin"]
    elif problem == "pit":
        r["strict_pit_ready"] = "True"
    elif problem == "key":
        r["sample_id"] = "f" * 64
    else:
        r["absolute_error"] = "0.99"
    with pytest.raises(ValueError):
        indexed([r])


def test_unmatched_and_blocked_cases_remain_visible_without_substitution() -> None:
    left = indexed([row(), row(minute=32)])
    right = indexed([row(prediction=0.25)])
    cases = [
        dict(
            symbol="AAPL",
            sector="Technology",
            horizon=5,
            status="COMPLETE",
            reasons=[],
            models=[dict(model=HAR, n=1, train_rows=500, training_sessions=5)],
        ),
        dict(
            symbol="AAPL",
            sector="Technology",
            horizon=15,
            status="BLOCKED",
            reasons=["validation_unavailable"],
            models=[dict(model=HAR, n=0, train_rows=500, training_sessions=5)],
        ),
    ]
    result = compare_cases(left, right, cases, {"AAPL": 0.95})
    first, blocked = result["cases"]
    assert first["n"] == 1 and first["pooled_only"] == 1
    assert first["comparison_coverage_pct"] == 50
    assert blocked["n"] == 0 and blocked["individual"]["MAE"] is None
    assert blocked["reasons"] == ["validation_unavailable"]
    assert result["company_win_counts"][0]["blocked_cases"] == 1
    assert result["company_win_counts"][0]["MAE_individual"] == 1


def test_eligibility_intersection_and_zero_denominator() -> None:
    p = indexed([row(prediction=0.2)])
    key, value = next(iter(p.items()))
    assert not shared_pairs(p, {key: replace(value, eligible=False)})
    result = paired_metrics(shared_pairs(p, p))
    assert result["MAE_improvement_pct"] is None and result["winner_MAE"] == "tie"


def test_duplicate_case_inventory_is_rejected() -> None:
    case = dict(symbol="AAPL", horizon=5)
    with pytest.raises(ValueError, match="duplicate_company_case"):
        compare_cases({}, {}, [case, case], {})
