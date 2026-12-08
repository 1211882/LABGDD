"""Synthetic multi-sector fixtures; never real acquisition/publication evidence."""

import json
import math
import random
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from labgdd.config import load_settings
from labgdd.delivery_config import load_delivery_scope
from labgdd.processing.cohort_delivery import (
    coverage_rows,
    grouped_metrics,
    population,
    sector_rows,
    selected_returns,
)
from scripts.cohort_delivery import ROOT, proposed_inventory
from scripts.delivery_sprint import evaluate_development, feature_candidates


def scope() -> Any:
    return load_delivery_scope(
        ROOT / "config/delivery_universe.toml", load_settings(ROOT / "config/project.toml")
    )


def fixture() -> tuple[Any, list[dict[str, Any]], list[dict[str, Any]], set[tuple[str, str]]]:
    original = scope()
    symbols = tuple(
        sorted((*original.settings.universe["Technology"], *original.settings.universe["Energy"]))
    )
    sessions = original.calendar.sessions[:3]
    study = replace(
        original,
        symbols=symbols,
        calendar=replace(original.calendar, sessions=sessions),
        train_start=sessions[0].open - timedelta(hours=1),
        train_end=sessions[2].open - timedelta(hours=1),
        validation_start=sessions[2].open,
        validation_end=sessions[2].close,
    )
    canonical = []
    returns = []
    requested = {(s, d.label) for s in symbols for d in sessions}
    for symbol_index, symbol in enumerate(symbols):
        rng = random.Random(27 + symbol_index)
        for day in sessions:
            prices = 100.0 + 10 * symbol_index
            previous = None
            for i in range(390):
                increment = rng.gauss(0.00001, 0.001 * (symbol_index + 1) / 10)
                prices *= math.exp(increment)
                instant = day.open + timedelta(minutes=i)
                base = dict(
                    symbol=symbol,
                    sector=study.classification[symbol],
                    session_id=day.label,
                    session_open=day.open,
                    session_close=day.close,
                )
                canonical.append(dict(**base, event_time=instant, open=prices, close=prices))
                returns.append(
                    dict(
                        **base,
                        event_time=instant,
                        return_end=instant + timedelta(minutes=1),
                        observed_bars=1 if i == 0 else 2,
                        quality_status="canonical",
                        eligible=i > 0,
                        reason="session_boundary" if i == 0 else None,
                        close_to_close_log_return=None
                        if previous is None
                        else math.log(prices / previous),
                    )
                )
                previous = prices
    return study, canonical, returns, requested


def test_full_cohort_and_expansion_inventory() -> None:
    study = scope()
    assert len(study.symbols) == 30 and len(study.selected_sectors) == 6
    assert len(study.calendar.sessions) == 42 and study.expected_observations == 491400
    proposal = proposed_inventory(study)
    assert (
        proposal["symbols_count"],
        proposal["sessions"],
        proposal["expected_symbol_minutes"],
    ) == (28, 42, 458640)
    assert proposal["nominal_pages"] == 84 and proposal["page_ceiling"] == 210
    assert (
        proposal["http_attempt_ceiling"] == 630 and proposal["status"] == "proposed_not_authorized"
    )
    assert not {"AAPL", "MSFT"} & set(proposal["symbols"])


def test_absent_symbol_session_and_minute_are_explicit() -> None:
    study, canonical, _, requested = fixture()
    day = study.calendar.sessions[-1]
    absent = study.symbols[0]
    missing = study.symbols[1]
    canonical = [
        r
        for r in canonical
        if not (r["symbol"] == absent and r["session_id"] == day.label)
        and not (r["symbol"] == missing and r["event_time"] == day.open + timedelta(minutes=25))
    ]
    rows = coverage_rows(study, canonical, requested)
    assert len(rows) == 30
    assert (
        next(r for r in rows if r["symbol"] == absent and r["session_id"] == day.label)[
            "missing_minutes"
        ]
        == 390
    )
    assert (
        next(r for r in rows if r["symbol"] == missing and r["session_id"] == day.label)[
            "missing_minutes"
        ]
        == 1
    )
    requested.remove((absent, day.label))
    row = next(
        r
        for r in coverage_rows(study, canonical, requested)
        if r["symbol"] == absent and r["session_id"] == day.label
    )
    assert (
        row["availability"] == "unrequested"
        and row["coverage"] is None
        and row["missing_minutes"] is None
    )


def test_duplicate_and_contradictory_membership_rejected() -> None:
    study, canonical, returns, requested = fixture()
    with pytest.raises(ValueError, match="duplicate_canonical"):
        coverage_rows(study, canonical + [canonical[0]], requested)
    with pytest.raises(ValueError, match="duplicate_canonical"):
        selected_returns(study, returns + [returns[0]])
    returns[0]["sector"] = "Healthcare"
    with pytest.raises(ValueError, match="membership"):
        selected_returns(study, returns)


def test_features_models_and_sector_error_denominators() -> None:
    study, _, returns, _ = fixture()
    rows = feature_candidates(selected_returns(study, returns))
    models, predictions, _ = evaluate_development(
        rows,
        counterfactual=True,
        train_start=study.train_start,
        train_end=study.train_end,
        val_start=study.validation_start,
        val_end=study.validation_end,
    )
    assert len(models) == 12 and predictions and all(m["status"] == "COMPLETE" for m in models)
    metrics = grouped_metrics(predictions)
    for model in study.models:
        for horizon in study.horizons:
            selected = [m for m in metrics if m["model"] == model and m["horizon"] == horizon]
            pooled = next(m for m in selected if m["population_kind"] == "pooled")
            sector = [m for m in selected if m["population_kind"] == "sector"]
            assert len(sector) == 2 and sum(m["samples"] for m in sector) == pooled["samples"]
            assert math.isclose(
                sum(m["MAE"] * m["samples"] for m in sector) / pooled["samples"],
                pooled["MAE"],
                abs_tol=1e-15,
            )
            assert math.isclose(
                math.sqrt(sum(m["RMSE"] ** 2 * m["samples"] for m in sector) / pooled["samples"]),
                pooled["RMSE"],
                abs_tol=1e-15,
            )
    shuffled = list(reversed(returns))
    assert feature_candidates(selected_returns(study, shuffled)) == rows


def test_missing_minute_propagates_and_sector_population_is_complete() -> None:
    study, _, returns, requested = fixture()
    window_before, _ = sector_rows(study, returns, requested)
    assert any(r["eligible"] for r in window_before) and {
        r["expected_members"] for r in window_before
    } == {5}
    symbol = study.symbols[0]
    opening = study.calendar.sessions[0].open
    affected = [
        r
        for r in returns
        if r["symbol"] == symbol
        and r["return_end"] in {opening + timedelta(minutes=10), opening + timedelta(minutes=11)}
    ]
    for row in affected:
        row.update(
            eligible=False,
            observed_bars=1,
            close_to_close_log_return=None,
            reason="missing_observed_bar",
        )
    windows, _ = sector_rows(study, returns, requested)
    assert any(not r["eligible"] and r["reason"] == "missing_observed_bar" for r in windows)
    assert all(r["portfolio_realized_volatility"] is None for r in windows if not r["eligible"])
    features = feature_candidates(selected_returns(study, returns))
    assert any(
        not r["history_complete"]
        for r in features
        if r["symbol"] == symbol and r["origin"] == opening + timedelta(minutes=65)
    )
    subset = replace(study, symbols=("AAPL", "MSFT"))
    members = population(
        subset, {(s, d.label) for s in subset.symbols for d in subset.calendar.sessions}
    )
    assert len({r.symbol for r in members}) == 5


def test_configured_horizons_models_and_holdout() -> None:
    study, _, returns, _ = fixture()
    rows = feature_candidates(returns, horizons=(5, 15))
    models, predictions, _ = evaluate_development(
        rows,
        counterfactual=True,
        horizons=(5,),
        baseline_models=("persistence",),
        train_end=study.train_end,
        val_start=study.validation_start,
        val_end=study.validation_end,
    )
    assert len(models) == 1 and {r["model"] for r in predictions} == {"persistence"}
    assert {r["horizon"] for r in predictions} == {5}
    with pytest.raises(ValueError, match="holdout"):
        feature_candidates([dict(returns[0], session_id="2026-11-02")])


def test_invalid_scope_rejects_relabelled_research(tmp_path: Path) -> None:
    import shutil

    shutil.copytree(ROOT / "config", tmp_path / "config")
    path = tmp_path / "config/research_scope.expanded.proposed.toml"
    path.write_text(
        path.read_text(encoding="utf-8").replace('sector = "Technology"', 'sector = "Energy"'),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="membership"):
        load_delivery_scope(
            tmp_path / "config/delivery_universe.toml",
            load_settings(tmp_path / "config/project.toml"),
        )


def test_proposal_file_is_not_execution_approval() -> None:
    document = json.loads(
        (ROOT / "docs/delivery/COHORT_EXPANSION_INVENTORY.proposed.json").read_text(
            encoding="utf-8"
        )
    )
    assert document["status"] == "proposed_not_authorized"


def test_configured_stream_scope_supports_full_cohort_without_execution() -> None:
    from labgdd.adapters.alpaca_websocket import StreamError, StreamScope

    study = scope()
    configured = StreamScope.from_settings(study.settings, study.symbols)
    assert configured.symbols == study.symbols and len(configured.allowed_symbols) == 30
    with pytest.raises(StreamError):
        StreamScope.from_settings(study.settings, ("UNKNOWN",))


def test_expansion_executor_has_no_effect_without_fresh_authorization(tmp_path: Path) -> None:
    from scripts.cohort_delivery import acquire_proposed_inventory

    with pytest.raises(PermissionError, match="new_exact_inventory"):
        acquire_proposed_inventory(scope(), tmp_path / "absent.json", "0" * 64, None)
    assert not list(tmp_path.iterdir())


def test_expansion_executor_uses_existing_bounded_adapter_with_mocked_pages(tmp_path: Path) -> None:
    from labgdd.adapters.alpaca import Credentials
    from labgdd.adapters.bronze import sha256
    from scripts.cohort_delivery import acquire_proposed_inventory
    from tests.integration.test_acquisition_execution import Stream, Transport

    study, _, _, _ = fixture()
    study = replace(study, settings=replace(study.settings, data_root=tmp_path / "data"))
    proposal = proposed_inventory(study)
    source = tmp_path / "proposal.json"
    source.write_text(json.dumps(proposal), encoding="utf-8")
    calls = []

    def factory(requests: Any, credentials: Any) -> Any:
        calls.extend(requests)
        return Transport(
            [
                Stream(
                    json.dumps(
                        dict(
                            bars={
                                s: [dict(t=r.start.isoformat(), o=100, h=101, l=99, c=100, v=1)]
                                for s in r.symbols
                            },
                            next_page_token=None,
                        )
                    ).encode()
                )
                for r in requests
            ]
        )

    output = acquire_proposed_inventory(
        study,
        source,
        sha256(source),
        Credentials("dummy", "dummy"),
        authorized=True,
        operator=proposal["proposed_operator"],
        approval_reference="chat-synthetic-fixture-only",
        transport_factory=factory,
    )
    result = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert result["status"] == "complete" and result["http_attempts"] == 3 and result["pages"] == 3
    assert len(calls) == 3 and all(
        set(r.symbols) == set(study.symbols) - {"AAPL", "MSFT"} for r in calls
    )
    assert result["publication_authorized"] is False


def test_strict_historical_sector_outputs_remain_null() -> None:
    study, _, returns, requested = fixture()
    study = replace(study, eligibility_policy="verified_historical_applicability")
    windows, _ = sector_rows(study, returns, requested)
    assert windows and all(not row["eligible"] for row in windows)
    assert {row["reason"] for row in windows} == {"unverified_historical_applicability"}
    assert all(row["portfolio_realized_volatility"] is None for row in windows)


def test_native_project_rejects_unlisted_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from labgdd.adapters.bronze import sha256
    from scripts import build_powerbi_project as builder

    monkeypatch.setattr(builder, "ROOT", tmp_path)
    root = tmp_path / "data/exploratory/fixture"
    root.mkdir(parents=True)
    source = root / "manifest.json"
    source.write_text(
        json.dumps(
            dict(
                schema_version="exploratory-cohort-export-v1",
                status="complete",
                publication_authorized=False,
                artifacts=[],
            )
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unlisted_input"):
        builder.build(source, sha256(source))


def test_native_project_rejects_missing_completion_status(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from labgdd.adapters.bronze import sha256
    from scripts import build_powerbi_project as builder

    monkeypatch.setattr(builder, "ROOT", tmp_path)
    root = tmp_path / "data/exploratory/incomplete"
    root.mkdir(parents=True)
    source = root / "manifest.json"
    for status in (None, "partial", "failed"):
        document = dict(
            schema_version="exploratory-cohort-export-v1",
            publication_authorized=False,
            artifacts=[],
        )
        if status is not None:
            document["status"] = status
        source.write_text(json.dumps(document), encoding="utf-8")
        with pytest.raises(ValueError, match="invalid_exploratory"):
            builder.build(source, sha256(source))
    assert not (tmp_path / "data/submission").exists()
