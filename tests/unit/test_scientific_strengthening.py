"""Synthetic checks of paired populations and weighting; no model fitting."""

from copy import deepcopy
from typing import Any

import pytest

from scripts.strengthen_science import Case, analyze, blocked_interval, pair_records


def records() -> list[dict[str, str]]:
    return [
        dict(
            sample_id="a" * 64,
            model=model,
            symbol="AAPL",
            sector="Technology",
            horizon="5",
            session_id="2026-10-19",
            origin="2026-10-19T14:31:00+00:00",
            target_end="2026-10-19T14:36:00+00:00",
            actual="1",
            prediction=str(prediction),
            absolute_error=str(prediction - 1),
            paired_evaluation_eligible="True",
            strict_pit_ready="False",
        )
        for model, prediction in [
            ("persistence", 2),
            ("training_mean", 3),
            ("intraday_har_ols", 1.5),
        ]
    ]


def test_pairs_share_exact_sample_and_target() -> None:
    result = pair_records(records(), {"AAPL": "Technology"})
    assert len(result) == 1 and result[0].losses == (1, 2, 0.5)


@pytest.mark.parametrize(
    "failure", ["duplicate", "missing_model", "target", "nonfinite", "flag", "time"]
)
def test_pairing_fails_closed(failure: str) -> None:
    rows = deepcopy(records())
    if failure == "duplicate":
        rows.append(rows[0])
    elif failure == "missing_model":
        rows.pop()
    elif failure == "target":
        rows[-1]["actual"] = "2"  # same absolute loss, contradictory realized target
    elif failure == "nonfinite":
        rows[-1]["prediction"] = "NaN"
    elif failure == "flag":
        rows[-1]["strict_pit_ready"] = "True"
    else:
        rows[-1]["target_end"] = "2026-10-19T14:37:00+00:00"
    with pytest.raises(ValueError):
        pair_records(rows, {"AAPL": "Technology"})


def example() -> list[Case]:
    return [
        *(Case(str(i), "2026-10-19", "AAPL", "Technology", 5, (1, 2, 0.5)) for i in range(3)),
        Case("b", "2026-10-19", "XOM", "Energy", 5, (5, 6, 4)),
        Case("c", "2026-10-20", "AAPL", "Technology", 5, (1, 2, 0.5)),
    ]


def test_observation_company_and_session_estimands_are_distinct() -> None:
    result = analyze(example(), ["2026-10-19", "2026-10-20"])
    row: dict[str, Any] = result["comparisons"][0]
    assert row["pooled"]["persistence"]["MAE"] == pytest.approx(1.8)
    assert row["equal_company_MAE"]["persistence"] == 3
    assert row["equal_session_loss_difference"] == pytest.approx(0.5625)
    assert row["wins"] == 2
    assert row["nontechnology"]["intraday_har_ols"]["MAE"] == 4
    assert row["technology_contributions"]["persistence"]["absolute_loss_share"] == pytest.approx(
        4 / 9
    )
    assert row["technology_contributions"]["persistence"]["squared_loss_share"] == pytest.approx(
        4 / 29
    )


def test_deterministic_replay_is_independent_of_input_order() -> None:
    first = analyze(example(), ["2026-10-19", "2026-10-20"])
    second = analyze(list(reversed(example())), ["2026-10-20", "2026-10-19"])
    assert first == second


def test_block_bootstrap_keeps_negative_and_constant_day_effects() -> None:
    assert blocked_interval([-2, -2, -2], replicates=100) == [-2, -2]
    assert blocked_interval([1, 3], replicates=200) == blocked_interval([1, 3], replicates=200)
    with pytest.raises(ValueError):
        blocked_interval([1])


def test_missing_session_is_rejected() -> None:
    with pytest.raises(ValueError, match="session_inventory"):
        analyze(example(), ["2026-10-19"])
