"""Synthetic per-company isolation, chronology and blocked-case tests."""

import copy
from typing import Any

import pytest

from scripts.train_company_models import train_company
from tests.unit.test_ml_improvement_sprint import features


@pytest.mark.parametrize("horizon", [5, 15, 30, 60])
def test_company_fit_isolated_from_other_companies_and_validation(horizon: int) -> None:
    rows = features(horizon)
    other = [dict(r, symbol="MSFT", sample_id="other-" + r["sample_id"]) for r in rows]
    first, models, predictions = train_company(rows + other, "AAPL", horizon)
    changed = copy.deepcopy(rows + other)
    for r in changed:
        if r["symbol"] == "MSFT" or r["session_id"] >= "2026-10-19":
            r["target"] += 100
    _, isolated, _ = train_company(changed, "AAPL", horizon)
    assert first["status"] == "COMPLETE"
    assert all(p["symbol"] == "AAPL" for p in predictions)
    for a, b in zip(models, isolated, strict=True):
        for name in ("coefficients", "means", "scales", "training_mean", "training_sha256"):
            assert a[name] == b[name]
    replay, again, repeated = train_company(list(reversed(rows + other)), "AAPL", horizon)
    assert (first, models, predictions) == (replay, again, repeated)
    # A different company's training distribution must produce separate parameters/identity.
    shifted = [dict(r, target=r["target"] + 0.1) for r in other]
    second, own, _ = train_company(rows + shifted, "MSFT", horizon)
    assert second["company_case_id"] != first["company_case_id"]
    assert own[0]["training_mean"] != models[0]["training_mean"]


@pytest.mark.parametrize("horizon", [5, 15, 30, 60])
def test_missing_company_is_explicit_and_never_zero_error(horizon: int) -> None:
    summary, models, predictions = train_company(features(horizon), "ABSENT", horizon)
    assert summary["status"] == "BLOCKED"
    assert summary["reasons"] == ["insufficient_independent_training_sessions"]
    assert len(models) == 3 and not predictions
    assert all(m["MAE"] is None and m["n"] == 0 for m in summary["models"])


@pytest.mark.parametrize("problem", ["validation", "few_rows", "rank"])
def test_inadequate_support_is_not_silently_relaxed(problem: str) -> None:
    rows: list[dict[str, Any]] = features()
    if problem == "validation":
        rows = [r for r in rows if r["session_id"] <= "2026-10-16"]
    elif problem == "few_rows":
        rows = rows[:4] + [r for r in rows if r["session_id"] >= "2026-10-19"]
    else:
        for r in rows:
            for h in (5, 15, 30, 60):
                r[f"lag_rv_{h}"] = 0.1
    summary, _, _ = train_company(rows, "AAPL", 5)
    assert summary["status"] == "BLOCKED"
    assert all(m["MAE"] is None for m in summary["models"])


def test_duplicate_samples_and_unknown_horizons_rejected() -> None:
    rows = features()
    with pytest.raises(ValueError, match="duplicate_company_sample"):
        train_company(rows + [rows[0]], "AAPL", 5)
    with pytest.raises(ValueError, match="unsupported_company_horizon"):
        train_company(rows, "AAPL", 7)
