"""Known synthetic returns, causal features and train-only offline baselines."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from math import fsum, isclose, sin, sqrt
from random import Random
from typing import Any
from uuid import UUID

import pytest

from labgdd.ml.forecasting import (
    SplitDefinition,
    _ols,
    chronological_split,
    evaluate,
    expanding_backtests,
    fit_baseline,
    fit_regime_thresholds,
    forecast,
)
from labgdd.ml.volatility import (
    FEATURE_NAMES,
    HORIZONS,
    MINUTE,
    MLLineage,
    MLReturn,
    MLSession,
    build_synthetic_dataset,
)
from labgdd.processing.expected_gold import _source_sha256
from labgdd.sector_policy import PublicationSourceIdentity, _canonical


def lineage() -> MLLineage:
    return MLLineage(
        PublicationSourceIdentity("synthetic-ml-fixture", UUID(int=15), "a" * 64),
        "synthetic_fixture",
        "b" * 64,
        "c" * 64,
        _canonical(
            dict(
                provider="synthetic_fixture",
                version="v1",
                calendar="XNYS",
                timezone="America/New_York",
                tzdata_version="fixture",
                schedule_sha256="d" * 64,
            )
        ),
        "e" * 64,
        "f" * 64,
        "1" * 64,
        _source_sha256(),
    )


def session(
    day: str = "2026-09-14", minutes: int = 130, symbol: str = "AAPL", hour: int = 13
) -> MLSession:
    opening = datetime.fromisoformat(day + f"T{hour:02}:30:00+00:00")
    return MLSession(symbol, day, opening, opening + minutes * MINUTE)


def returns(s: MLSession, mode: str = "varying") -> tuple[MLReturn, ...]:
    rng = Random(42)
    result = []
    for i in range(1, int((s.session_close - s.session_open) / MINUTE) + 1):
        end = s.session_open + i * MINUTE
        value = (
            0.0
            if mode == "zero"
            else 0.001
            if mode == "constant"
            else (0.0005 + 0.0002 * sin(i / 17)) * (1 + ((i // 37) % 3))
            + rng.uniform(-0.0003, 0.0003)
        )
        result.append(
            MLReturn(
                s.symbol,
                s.session_id,
                end,
                value if i > 1 else None,
                i > 1,
                end,
                end,
                None if i > 1 else "session_boundary",
            )
        )
    return tuple(result)


@lru_cache(maxsize=1)
def fixture() -> tuple[tuple[MLSession, ...], tuple[MLReturn, ...], tuple[Any, ...]]:
    dates = ("2026-03-05", "2026-03-06", "2026-03-09", "2026-03-10", "2026-03-11", "2026-03-12")
    sessions = tuple(session(d, 130, hour=14 if i < 2 else 13) for i, d in enumerate(dates))
    obs = tuple(r for s in sessions for r in returns(s))
    return sessions, obs, build_synthetic_dataset(lineage(), sessions, obs)


def definition() -> SplitDefinition:
    return SplitDefinition(
        datetime(2026, 3, 5, tzinfo=UTC),
        datetime(2026, 3, 9, tzinfo=UTC),
        datetime(2026, 3, 10, tzinfo=UTC),
        datetime(2026, 3, 11, tzinfo=UTC),
    )


@pytest.mark.parametrize("h", HORIZONS)
@pytest.mark.parametrize("mode", ["zero", "constant"])
def test_known_rv_is_not_sample_sd(h: int, mode: str) -> None:
    s = session()
    rows = build_synthetic_dataset(lineage(), (s,), returns(s, mode))
    row = next(r for r in rows if r.origin == s.session_open + 65 * MINUTE and r.horizon == h)
    magnitude = 0 if mode == "zero" else 0.001
    assert row.feature_eligible and row.target_eligible
    assert row.target == pytest.approx(sqrt(h) * magnitude, abs=1e-15)
    assert row.features[FEATURE_NAMES.index(f"lag_rv_{h}")] == pytest.approx(sqrt(h) * magnitude)
    assert row.features[FEATURE_NAMES.index("sample_sd_return_5")] == 0
    assert row.target_start == row.origin + MINUTE and row.target_end == row.origin + h * MINUTE


@pytest.mark.parametrize("h", HORIZONS)
def test_independent_return_endpoint_alignment(h: int) -> None:
    s = session()
    obs = returns(s)
    rows = build_synthetic_dataset(lineage(), (s,), obs)
    row = next(r for r in rows if r.origin == s.session_open + 65 * MINUTE and r.horizon == h)
    future = [
        float(r.value)
        for r in obs
        if row.origin < r.return_end <= row.target_end and r.value is not None
    ]
    assert len(future) == h
    assert row.target == pytest.approx(sqrt(fsum(v * v for v in future)), rel=1e-12)
    past = [
        float(r.value)
        for r in obs
        if row.origin - h * MINUTE < r.return_end <= row.origin and r.value is not None
    ]
    assert row.features[FEATURE_NAMES.index(f"lag_rvar_{h}")] == pytest.approx(
        fsum(v * v for v in past)
    )


def test_missing_slots_preserved_and_no_overnight_bridge() -> None:
    s = session()
    missing = s.session_open + 70 * MINUTE
    obs = tuple(r for r in returns(s) if r.return_end != missing)
    rows = build_synthetic_dataset(lineage(), (s,), obs)
    assert len(rows) == 130 * 4
    target = next(r for r in rows if r.origin == s.session_open + 65 * MINUTE and r.horizon == 5)
    assert target.target is None and target.target_reason == "incomplete_target_window"
    assert target.feature_eligible
    after = next(r for r in rows if r.origin == missing and r.horizon == 5)
    assert not after.feature_eligible and after.missing_feature_returns == 1
    closing = next(r for r in rows if r.origin == s.session_close and r.horizon == 5)
    assert closing.target_reason == "target_crosses_session"
    next_session = session("2026-09-15")
    combined = build_synthetic_dataset(lineage(), (s, next_session), obs + returns(next_session))
    opening = next(
        r
        for r in combined
        if r.session_id == next_session.session_id
        and r.origin == next_session.session_open + MINUTE
    )
    assert opening.feature_reason == "insufficient_history"


@pytest.mark.parametrize("availability", ["late", "unknown"])
def test_feature_availability_is_not_event_time(availability: str) -> None:
    s = session()
    obs = tuple(
        replace(
            r, available_at=None if availability == "unknown" else r.return_end + timedelta(days=1)
        )
        for r in returns(s)
    )
    rows = build_synthetic_dataset(lineage(), (s,), obs)
    row = next(r for r in rows if r.origin == s.session_open + 65 * MINUTE and r.horizon == 5)
    assert row.history_complete and not row.feature_eligible
    assert all(v is None for v in row.features)
    assert row.feature_reason == (
        "feature_availability_unverified"
        if availability == "unknown"
        else "feature_available_after_origin"
    )
    assert row.target_eligible
    if availability == "unknown":
        assert row.target_available_at is None


def test_future_return_changes_targets_but_never_past_features() -> None:
    s = session()
    obs = returns(s)
    before = build_synthetic_dataset(lineage(), (s,), obs)
    origin = s.session_open + 65 * MINUTE
    changed = tuple(replace(r, value=0.1) if r.return_end > origin else r for r in obs)
    after = build_synthetic_dataset(lineage(), (s,), changed)
    for a, b in zip(before, after, strict=True):
        if a.origin == origin:
            assert a.features == b.features and a.target != b.target


@pytest.mark.parametrize(
    "change",
    [
        {"feature_window_end": datetime(2099, 1, 1, tzinfo=UTC)},
        {"target_start": datetime(2000, 1, 1, tzinfo=UTC)},
        {"target_end": datetime(2099, 1, 1, tzinfo=UTC)},
        {"feature_available_at": datetime(2099, 1, 1, tzinfo=UTC)},
        {"feature_version": "unknown"},
        {"target_version": "unknown"},
        {"horizon": 3},
    ],
)
def test_lookahead_or_contract_forgery_rejected(change: dict[str, Any]) -> None:
    row = next(r for r in fixture()[2] if r.feature_eligible and r.target_eligible)
    with pytest.raises(ValueError):
        replace(row, **change)


def test_duplicate_foreign_and_capture_contradictions_fail() -> None:
    s = session()
    obs = returns(s)
    with pytest.raises(ValueError):
        build_synthetic_dataset(lineage(), (s,), obs + (obs[0],))
    with pytest.raises(ValueError):
        replace(obs[-1], available_at=s.session_open)
    with pytest.raises(ValueError):
        replace(obs[-1], captured_at=obs[-1].return_end + MINUTE)
    with pytest.raises(ValueError):
        build_synthetic_dataset(
            replace(lineage(), input_authority="approved_expected_gold"), (s,), obs
        )
    assert build_synthetic_dataset(
        lineage(), (s,), tuple(reversed(obs))
    ) == build_synthetic_dataset(lineage(), (s,), obs)


def test_purging_embargo_and_session_sufficiency() -> None:
    s = session(minutes=390)
    rows = build_synthetic_dataset(lineage(), (s,), returns(s))
    d = SplitDefinition(
        s.session_open,
        s.session_open + 150 * MINUTE,
        s.session_open + 260 * MINUTE,
        s.session_close + MINUTE,
        embargo_minutes=10,
    )
    split = chronological_split(rows, d)
    assert not split.sufficient
    assert any(reason == "purged_target_overlap" for _, reason in split.excluded)
    assert any(reason == "outside_split_or_embargo" for _, reason in split.excluded)
    for part in (split.train, split.validation, split.test):
        assert all(r.target_end <= part.cutoff for r in part.rows)
    total = sum(len(p.rows) for p in (split.train, split.validation, split.test)) + len(
        split.excluded
    )
    assert total == len(rows)
    model = fit_baseline(split, "training_mean", 5)
    assert model.reason == "insufficient_independent_sessions"
    assert evaluate(model, split.test, forecast(model, split.test)).mae is None


@pytest.mark.parametrize("h", HORIZONS)
@pytest.mark.parametrize("kind", ["training_mean", "persistence", "intraday_har_ols"])
def test_synthetic_baselines_replay_and_finite_evaluation(h: int, kind: str) -> None:
    rows = fixture()[2]
    split = chronological_split(rows, definition())
    assert split.sufficient
    model = fit_baseline(split, kind, h)
    assert model.reason is None
    assert model == fit_baseline(split, kind, h)
    predictions = forecast(model, split.test)
    metrics = evaluate(model, split.test, predictions)
    assert metrics.eligible_forecasts > 0 and metrics.mae is not None and metrics.rmse is not None
    assert metrics.evidence_kind == "synthetic_fixture"
    assert metrics == evaluate(model, split.test, predictions)


def test_heldout_labels_do_not_fit_normalization_coefficients_or_thresholds() -> None:
    rows = fixture()[2]
    first = chronological_split(rows, definition())
    altered = tuple(
        replace(r, target=r.target * 100)
        if r.origin >= definition().train_end and r.target is not None
        else r
        for r in rows
    )
    second = chronological_split(altered, definition())
    for kind in ("training_mean", "intraday_har_ols"):
        a = fit_baseline(first, kind, 5)
        b = fit_baseline(second, kind, 5)
        assert (a.coefficients, a.means, a.scales, a.training_fingerprint) == (
            b.coefficients,
            b.means,
            b.scales,
            b.training_fingerprint,
        )
    assert fit_regime_thresholds(first.train, 5) == fit_regime_thresholds(second.train, 5)
    with pytest.raises(ValueError):
        fit_regime_thresholds(first.validation, 5)


def test_training_mean_and_metrics_have_independent_arithmetic() -> None:
    split = chronological_split(fixture()[2], definition())
    model = fit_baseline(split, "training_mean", 5)
    y = [
        r.target
        for r in split.train.rows
        if r.horizon == 5
        and r.feature_eligible
        and r.target_eligible
        and r.target_available_at is not None
        and r.target_available_at <= split.train.cutoff
    ]
    assert model.coefficients[0] == pytest.approx(
        fsum(float(v) for v in y if v is not None) / len(y)
    )
    predictions = forecast(model, split.test)
    metrics = evaluate(model, split.test, predictions)
    by_id = {r.sample_id: r for r in split.test.rows}
    errors = []
    for prediction in predictions:
        target = by_id[prediction.sample_id].target
        if prediction.value is not None and target is not None:
            errors.append(prediction.value - target)
    assert metrics.mae == pytest.approx(fsum(abs(e) for e in errors) / len(errors))
    assert metrics.rmse == pytest.approx(sqrt(fsum(e * e for e in errors) / len(errors)))
    with pytest.raises(ValueError):
        evaluate(
            model,
            split.test,
            (replace(predictions[0], origin=predictions[0].origin + MINUTE), *predictions[1:]),
        )
    with pytest.raises(ValueError):
        evaluate(model, split.test, predictions[1:])


def test_rank_deficiency_and_qr_known_linear_system() -> None:
    x = [[1.0, float(i), sin(i), sin(i / 3), sin(i / 7)] for i in range(50)]
    truth = (1.0, 2.0, 3.0, 4.0, 5.0)
    y = [fsum(a * b for a, b in zip(r, truth, strict=True)) for r in x]
    fitted = _ols(x, y)
    assert fitted is not None
    assert all(isclose(a, b, abs_tol=1e-10) for a, b in zip(fitted, truth, strict=True))
    assert _ols([[1.0, 0.0] for _ in range(20)], [0.0] * 20) is None


def test_expanding_backtests_are_chronological_and_reject_random_order() -> None:
    first = definition()
    second = replace(
        first,
        train_end=datetime(2026, 3, 11, tzinfo=UTC),
        validation_end=datetime(2026, 3, 12, tzinfo=UTC),
        test_end=datetime(2026, 3, 13, tzinfo=UTC),
    )
    folds = expanding_backtests(fixture()[2], (first, second))
    assert all(f.sufficient for f in folds)
    assert len(folds[1].train.rows) > len(folds[0].train.rows)
    with pytest.raises(ValueError):
        expanding_backtests(fixture()[2], (second, first))


def test_late_labels_cannot_enter_model_fit() -> None:
    original = fixture()[2]
    cutoff = definition().train_end
    delayed = tuple(
        replace(r, target_available_at=definition().test_end + MINUTE)
        if r.origin < cutoff and r.target_eligible
        else r
        for r in original
    )
    model = fit_baseline(chronological_split(delayed, definition()), "training_mean", 5)
    assert model.reason == "insufficient_eligible_training_rows" and model.trained_rows == 0


def test_ineligible_features_cannot_be_relabelled_as_forecasts() -> None:
    split = chronological_split(fixture()[2], definition())
    model = fit_baseline(split, "training_mean", 5)
    predictions = forecast(model, split.test)
    chosen = next(i for i, p in enumerate(predictions) if p.value is None)
    forged = (
        *predictions[:chosen],
        replace(predictions[chosen], value=1.0, reason=None),
        *predictions[chosen + 1 :],
    )
    with pytest.raises(ValueError):
        evaluate(model, split.test, forged)


@pytest.mark.parametrize("kind", ["session", "row"])
def test_session_label_cannot_forge_independent_trading_dates(kind: str) -> None:
    item = session() if kind == "session" else fixture()[2][0]
    with pytest.raises(ValueError):
        replace(item, session_id="2026-01-01")


@pytest.mark.parametrize("value", [True, float("inf"), float("nan")])
def test_nonfinancial_return_values_are_rejected(value: Any) -> None:
    with pytest.raises(ValueError):
        replace(returns(session())[-1], value=value)


def test_model_identity_and_fit_state_are_validated() -> None:
    split = chronological_split(fixture()[2], definition())
    model = fit_baseline(split, "training_mean", 5)
    for change in (
        {"kind": "unknown"},
        {"horizon": 3},
        {"coefficients": ()},
        {"evidence_kind": "real_market_observations"},
        {"split_id": "invalid"},
    ):
        with pytest.raises(ValueError):
            replace(model, **change)


def test_partial_availability_cannot_claim_a_complete_feature_timestamp() -> None:
    s = session()
    obs = tuple(
        replace(r, available_at=None) if r.return_end == s.session_open + 65 * MINUTE else r
        for r in returns(s)
    )
    row = next(
        r
        for r in build_synthetic_dataset(lineage(), (s,), obs)
        if r.origin == s.session_open + 70 * MINUTE and r.horizon == 5
    )
    assert row.history_complete and row.feature_reason == "feature_availability_unverified"
    assert row.feature_available_at is None and not row.feature_eligible


def test_horizon_type_cannot_alias_a_different_contract() -> None:
    row = fixture()[2][0]
    with pytest.raises(ValueError):
        replace(row, **dict[str, Any](horizon=5.0))
    call: Any = fit_baseline
    with pytest.raises(ValueError):
        call(chronological_split(fixture()[2], definition()), "persistence", 5.0)
