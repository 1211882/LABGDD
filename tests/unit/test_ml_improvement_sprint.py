"""Synthetic chronology, refit isolation and residual-estimand checks."""

import copy
import hashlib
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest

from labgdd.ml.volatility import FEATURE_NAMES
from scripts.ml_improvement_sprint import (
    Fold,
    define_folds,
    diagnostic_analysis,
    fit_fold,
    loss_metrics,
    validate_feature,
)


def sessions() -> list[str]:
    days = [date(2026, 9, 1) + timedelta(days=i) for i in range(60)]
    return [
        d.isoformat()
        for d in days
        if d.weekday() < 5 and d.isoformat() not in {"2026-09-07", "2026-09-14"}
    ]


def features(horizon: int = 5) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for day in sessions():
        for offset in range(2):
            i = len(result)
            origin = datetime.fromisoformat(day).replace(hour=14, minute=31 + offset, tzinfo=UTC)
            row: dict[str, Any] = dict(
                sample_id=hashlib.sha256(str(i).encode()).hexdigest(),
                symbol="AAPL",
                sector="Technology",
                session_id=day,
                horizon=horizon,
                origin=origin,
                target_start=origin + timedelta(minutes=1),
                target_end=origin + timedelta(minutes=horizon),
                session_close=origin.replace(hour=20, minute=0),
                feature_window_start=origin - timedelta(minutes=60),
                feature_window_end=origin,
                strict_pit_eligible="False",
                feature_available_at="NULL",
                target_available_at="NULL",
                history_complete="True",
                target_eligible="True",
                retrospective_eligible=True,
                **dict.fromkeys(FEATURE_NAMES, 0.001),
            )
            row.update(
                lag_rv_5=(i % 5 + 0.5) * 0.0001,
                lag_rv_15=(i * i % 7 + 0.5) * 0.0002,
                lag_rv_30=(i % 11 + 0.5) * 0.0003,
                lag_rv_60=(i % 13 + 0.5) * 0.0004,
                session_fraction=0.2,
            )
            row["target"] = 0.001 + sum(row[f"lag_rv_{lag}"] * 0.1 for lag in (5, 15, 30, 60))
            result.append(row)
    return result


def test_available_history_supports_four_predefined_expanding_folds() -> None:
    folds = define_folds(sessions())
    assert len(sessions()) == 42
    assert [(len(f.train), len(f.validation)) for f in folds] == [
        (20, 5),
        (25, 5),
        (30, 5),
        (35, 7),
    ]
    assert all(max(f.train) < min(f.validation) for f in folds)
    assert len({d for f in folds for d in f.validation}) == 22
    assert define_folds(sessions()[:24]) == []
    with pytest.raises(ValueError):
        define_folds(sessions() + ["2026-11-02"])


@pytest.mark.parametrize("horizon", [5, 15, 30, 60])
def test_validation_label_changes_cannot_change_training_parameters(horizon: int) -> None:
    fold = define_folds(sessions())[0]
    rows = features(horizon)
    first, _, _ = fit_fold(rows, fold, horizon)
    changed = copy.deepcopy(rows)
    for row in changed:
        if row["session_id"] in fold.validation:
            row["target"] += 10
    second, _, _ = fit_fold(changed, fold, horizon)
    for a, b in zip(first, second, strict=True):
        for key in ("training_mean", "means", "scales", "coefficients"):
            assert a[key] == b[key]


@pytest.mark.parametrize("horizon", [5, 15, 30, 60])
def test_fold_refits_and_replay_are_training_specific_and_deterministic(horizon: int) -> None:
    rows = features(horizon)
    folds = define_folds(sessions())
    first, pred, _ = fit_fold(rows, folds[0], horizon)
    repeated, replayed, _ = fit_fold(list(reversed(rows)), folds[0], horizon)
    assert first == repeated and pred == replayed
    later, _, _ = fit_fold(rows, folds[1], horizon)
    assert first[0]["train_rows"] == 40 and later[0]["train_rows"] == 50
    assert first[0]["means"] != later[0]["means"]
    assert all(m["paired_excluded"] == 0 for m in first)


@pytest.mark.parametrize("problem", ["future_feature", "target_after_close", "november", "PIT"])
def test_feature_contracts_fail_closed(problem: str) -> None:
    row = features()[0]
    if problem == "future_feature":
        row["feature_window_end"] = row["origin"] + timedelta(minutes=1)
    elif problem == "target_after_close":
        row["session_close"] = row["origin"]
    elif problem == "november":
        row["session_id"] = "2026-11-02"
    else:
        row["strict_pit_eligible"] = "True"
    with pytest.raises(ValueError):
        validate_feature(row)


def test_overlapping_train_and_validation_sessions_are_rejected() -> None:
    with pytest.raises(ValueError, match="nonchronological"):
        fit_fold(features(), Fold(1, ("2026-09-01",), ("2026-09-01",)), 5)


def test_residual_sign_and_unavailable_metrics() -> None:
    m = loss_metrics([{"prediction": 3, "actual": 1}, {"prediction": 0, "actual": 1}])
    assert m["bias"] == 0.5 and m["MAE"] == 1.5
    assert loss_metrics([])["MAE"] is None


def test_regime_cutoffs_depend_on_training_only() -> None:
    rows = features()
    val = [r for r in rows if r["session_id"] >= "2026-10-19"]
    predictions = [
        dict(
            sample_id=r["sample_id"],
            model="persistence",
            actual=str(r["target"]),
            prediction=str(r["target"] + 0.1),
            absolute_error="0.1",
            paired_evaluation_eligible="True",
        )
        for r in val
    ]
    first, _ = diagnostic_analysis(rows, predictions, 5)
    updated = copy.deepcopy(rows)
    for r in updated:
        if r["session_id"] >= "2026-10-19":
            r["target"] += 0.5
    changed = [
        dict(p, actual=str(float(p["actual"]) + 0.5), prediction=str(float(p["prediction"]) + 0.5))
        for p in predictions
    ]
    second, _ = diagnostic_analysis(updated, changed, 5)
    assert first["quartile_cuts"] == second["quartile_cuts"]
