"""Independent review adversaries; synthetic fixtures are never market evidence."""

from dataclasses import replace
from datetime import timedelta
from math import exp, fsum, log, sqrt
from typing import Any

import pytest

from labgdd.ml.forecasting import (
    RegimeThresholds,
    chronological_split,
    evaluate,
    fit_baseline,
    forecast,
)
from labgdd.ml.volatility import HORIZONS, MINUTE, MLReturn, build_synthetic_dataset
from tests.unit.test_ml_volatility import definition, fixture, lineage, returns, session


def test_evaluation_rejects_model_fitted_after_prediction_origins() -> None:
    split = chronological_split(fixture()[2], definition())
    model = fit_baseline(split, "training_mean", 5)
    predictions = forecast(model, split.test)
    future_model = replace(model, fit_as_of=split.test.cutoff + timedelta(days=1))
    forged = tuple(replace(p, model_id=future_model.model_id) for p in predictions)
    with pytest.raises(ValueError):
        evaluate(future_model, split.test, forged)


def test_split_sufficiency_cannot_be_changed_independently() -> None:
    split = chronological_split(fixture()[2], definition())
    with pytest.raises(ValueError):
        replace(split, sufficient=False, reason="insufficient_independent_sessions")


@pytest.mark.parametrize(
    "change",
    [
        {"horizon": 5.0},
        {"sample_id": "invalid"},
        {"target_end": definition().test_end},
        {"value": None, "reason": ""},
    ],
)
def test_forecast_contract_rejects_invalid_identity_and_reason(change: dict[str, Any]) -> None:
    split = chronological_split(fixture()[2], definition())
    model = fit_baseline(split, "training_mean", 5)
    prediction = next(p for p in forecast(model, split.test) if p.value is not None)
    with pytest.raises(ValueError):
        replace(prediction, **change)


@pytest.mark.parametrize("lower,upper", [(float("nan"), 1.0), (2.0, 1.0), (-1.0, 1.0)])
def test_regime_threshold_records_validate_bounds(lower: float, upper: float) -> None:
    with pytest.raises(ValueError):
        RegimeThresholds(5, lower, upper, "a" * 64)


def test_feature_availability_cannot_precede_latest_feature_event() -> None:
    row = next(r for r in fixture()[2] if r.feature_eligible)
    with pytest.raises(ValueError):
        replace(row, feature_available_at=row.origin - MINUTE)


@pytest.mark.parametrize("h", HORIZONS)
def test_independent_prices_define_exact_target_and_all_feature_boundaries(h: int) -> None:
    s = session()
    closes = [100.0 * exp(0.0001 * i + 0.000001 * i * i) for i in range(130)]
    increments = [log(b / a) for a, b in zip(closes, closes[1:], strict=False)]
    obs = tuple(
        MLReturn(
            s.symbol,
            s.session_id,
            s.session_open + (i + 1) * MINUTE,
            increments[i - 1] if i else None,
            i > 0,
            s.session_open + (i + 1) * MINUTE,
            s.session_open + (i + 1) * MINUTE,
            None if i else "session_boundary",
        )
        for i in range(130)
    )
    rows = build_synthetic_dataset(lineage(), (s,), obs)
    by_origin = {r.origin: r for r in rows if r.horizon == h}
    assert not by_origin[s.session_open + 60 * MINUTE].feature_eligible
    first = by_origin[s.session_open + 61 * MINUTE]
    assert first.feature_eligible
    past = increments[:60]
    var = [fsum(x * x for x in past[-k:]) for k in HORIZONS]
    mean = fsum(past[-5:]) / 5
    expected = (
        past[-1],
        *(sqrt(x) for x in var),
        *var,
        mean,
        sqrt(fsum((x - mean) ** 2 for x in past[-5:]) / 4),
        61 / 130,
    )
    assert first.features == pytest.approx(expected, abs=1e-12, rel=1e-10)
    expected_future = increments[60 : 60 + h]
    assert first.target == pytest.approx(sqrt(fsum(x * x for x in expected_future)))
    last = by_origin[s.session_close - h * MINUTE]
    assert last.target_eligible and last.target_end == s.session_close
    assert not by_origin[last.origin + MINUTE].target_eligible
    missing = tuple(r for r in obs if r.return_end != first.target_end)
    missing_row = next(
        r
        for r in build_synthetic_dataset(lineage(), (s,), missing)
        if r.origin == first.origin and r.horizon == h
    )
    assert missing_row.features == first.features
    assert missing_row.target is None and missing_row.target_reason == "incomplete_target_window"


@pytest.mark.parametrize("h", HORIZONS)
def test_purge_and_default_embargo_exact_return_endpoint_separation(h: int) -> None:
    s = session(minutes=390)
    boundary = s.session_open + 150 * MINUTE
    d = replace(
        definition(),
        train_start=s.session_open,
        train_end=boundary,
        validation_end=s.session_open + 280 * MINUTE,
        test_end=s.session_close + MINUTE,
    )
    split = chronological_split(build_synthetic_dataset(lineage(), (s,), returns(s)), d)
    last = next(r for r in split.train.rows if r.origin == boundary - h * MINUTE and r.horizon == h)
    assert last.target_end == boundary
    purged = next(
        r
        for r in build_synthetic_dataset(lineage(), (s,), returns(s))
        if r.origin == boundary - (h - 1) * MINUTE and r.horizon == h
    )
    assert (purged.sample_id, "purged_target_overlap") in split.excluded
    earliest = min(r.origin for r in split.validation.rows)
    assert earliest == boundary + 60 * MINUTE
    assert earliest - 59 * MINUTE > last.target_end
    assert not split.sufficient


@pytest.mark.parametrize("h", HORIZONS)
def test_analytical_har_prediction_and_standardized_coefficients(h: int) -> None:
    # A controlled regression response, not a claimed realized-volatility time series.
    intercept = 0.0001
    beta = (0.05, 0.1, 0.15, 0.2)
    rows = tuple(
        replace(
            r, target=intercept + fsum(b * x for b, x in zip(beta, r.features[1:5], strict=True))
        )
        if r.feature_eligible and r.target_eligible
        else r
        for r in fixture()[2]
    )
    split = chronological_split(rows, definition())
    model = fit_baseline(split, "intraday_har_ols", h)
    assert model.reason is None
    assert model.coefficients[0] == pytest.approx(
        intercept + fsum(b * x for b, x in zip(beta, model.means, strict=True)), abs=1e-12
    )
    assert model.coefficients[1:] == pytest.approx(
        tuple(b * x for b, x in zip(beta, model.scales, strict=True)), abs=1e-12
    )
    result = evaluate(model, split.test, forecast(model, split.test))
    assert result.mae is not None and result.mae < 1e-12


@pytest.mark.parametrize("h", HORIZONS)
def test_real_authority_cannot_train_or_fit_regimes(h: int) -> None:
    from labgdd.ml.forecasting import fit_regime_thresholds

    real = replace(
        lineage(),
        input_authority="approved_expected_gold",
        evidence_kind="real_market_observations",
    )
    split = chronological_split(tuple(replace(r, lineage=real) for r in fixture()[2]), definition())
    assert (
        fit_baseline(split, "training_mean", h).reason == "real_training_not_authorized_milestone15"
    )
    with pytest.raises(ValueError):
        fit_regime_thresholds(split.train, h)


@pytest.mark.parametrize("h", HORIZONS)
def test_negative_predictions_remain_unavailable_without_clipping(h: int) -> None:
    split = chronological_split(fixture()[2], definition())
    model = replace(
        fit_baseline(split, "intraday_har_ols", h), coefficients=(-1.0, 0.0, 0.0, 0.0, 0.0)
    )
    predictions = forecast(model, split.test)
    active = [p for p in predictions if p.reason == "invalid_or_negative_forecast"]
    assert active and all(p.value is None for p in active)
    assert evaluate(model, split.test, predictions).mae is None


@pytest.mark.parametrize("field", ["dataset_id", "split_id", "model_id", "sample_id"])
def test_evaluation_rejects_wrong_bound_identity(field: str) -> None:
    split = chronological_split(fixture()[2], definition())
    model = fit_baseline(split, "training_mean", 5)
    predictions = forecast(model, split.test)
    forged = (replace(predictions[0], **dict[str, Any]({field: "0" * 64})), *predictions[1:])
    with pytest.raises(ValueError):
        evaluate(model, split.test, forged)


def test_duplicate_forecasts_and_forged_split_definitions_fail() -> None:
    split = chronological_split(fixture()[2], definition())
    model = fit_baseline(split, "training_mean", 5)
    predictions = forecast(model, split.test)
    with pytest.raises(ValueError):
        evaluate(model, split.test, (predictions[0], *predictions[:-1]))
    with pytest.raises(ValueError):
        replace(split, definition=replace(split.definition, embargo_minutes=0))
    with pytest.raises(ValueError):
        replace(split, train=replace(split.train, split_id="0" * 64))
    assert chronological_split(tuple(reversed(fixture()[2])), definition()) == split


@pytest.mark.parametrize("value", [-1.0, float("nan"), float("inf"), True])
def test_invalid_forecast_values_and_regime_inputs_fail(value: Any) -> None:
    split = chronological_split(fixture()[2], definition())
    model = fit_baseline(split, "training_mean", 5)
    prediction = next(p for p in forecast(model, split.test) if p.value is not None)
    with pytest.raises(ValueError):
        replace(prediction, value=value)
    with pytest.raises(ValueError):
        RegimeThresholds(5, 0.1, 0.2, "a" * 64).classify(value)


def test_unknown_and_late_labels_never_change_past_features_or_model_fit() -> None:
    from labgdd.ml.forecasting import fit_regime_thresholds

    original = chronological_split(fixture()[2], definition())
    altered = tuple(
        replace(
            r,
            target=(r.target or 1.0) * 100,
            target_eligible=True,
            target_reason=None,
            target_available_at=None,
        )
        if r.origin >= definition().train_end and r.target_end <= r.session_close
        else r
        for r in fixture()[2]
    )
    changed = chronological_split(altered, definition())
    for h in HORIZONS:
        for kind in ("persistence", "training_mean", "intraday_har_ols"):
            assert fit_baseline(original, kind, h) == fit_baseline(changed, kind, h)
        assert fit_regime_thresholds(original.train, h) == fit_regime_thresholds(changed.train, h)
    assert tuple(r.features for r in changed.test.rows) == tuple(
        r.features for r in original.test.rows
    )


def test_regime_edges_and_degenerate_training_design() -> None:
    from labgdd.ml.forecasting import fit_regime_thresholds

    s1, s2 = session("2026-03-05"), session("2026-03-06")
    other = fixture()[0][2:]
    sessions = (s1, s2, *other)
    obs = tuple(r for s in sessions for r in returns(s, "constant"))
    split = chronological_split(build_synthetic_dataset(lineage(), sessions, obs), definition())
    assert fit_baseline(split, "intraday_har_ols", 5).reason == "rank_deficient_training_features"
    thresholds = fit_regime_thresholds(split.train, 5)
    assert thresholds.lower == thresholds.upper
    assert thresholds.classify(thresholds.lower) == "NORMAL"


@pytest.mark.parametrize("h", HORIZONS)
@pytest.mark.parametrize("target,predicted", [(0.0, 1e155), (1e-200, 0.0)])
def test_evaluation_preserves_finite_large_and_tiny_error_norms(
    h: int, target: float, predicted: float
) -> None:
    rows = tuple(replace(r, target=target) if r.target_eligible else r for r in fixture()[2])
    split = chronological_split(rows, definition())
    model = fit_baseline(split, "training_mean", h)
    predictions = tuple(
        replace(p, value=predicted) if p.value is not None else p
        for p in forecast(model, split.test)
    )
    result = evaluate(model, split.test, predictions)
    error = abs(predicted - target)
    assert result.mae == pytest.approx(error, rel=1e-12, abs=0.0)
    assert result.rmse == pytest.approx(error, rel=1e-12, abs=0.0)
