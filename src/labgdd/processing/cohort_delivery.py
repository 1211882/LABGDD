"""Exploratory cohort reporting around existing financial transforms and references."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from dataclasses import asdict
from datetime import timedelta
from pathlib import Path
from typing import Any

from labgdd.analytics.sector import (
    SECTOR_ELIGIBILITY_POLICY_VERSION,
    SECTOR_POPULATION_POLICY_VERSION,
    SectorMemberReturn,
    SectorPairCorrelation,
    SectorPopulationMember,
    SectorWindow,
    calculate_sector_measurements,
)
from labgdd.delivery_config import DeliveryScope


def selected_returns(scope: DeliveryScope, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    sessions = {s.label: s for s in scope.calendar.sessions}
    result: list[dict[str, Any]] = []
    seen: set[tuple[str, str, object]] = set()
    for row in rows:
        if (
            row["symbol"] not in scope.classification
            or row["sector"] != scope.classification[row["symbol"]]
        ):
            raise ValueError("contradictory_symbol_sector_membership")
        if row["symbol"] not in scope.symbols or row["session_id"] not in sessions:
            continue
        session = sessions[row["session_id"]]
        key = (row["symbol"], row["session_id"], row["return_end"])
        if key in seen:
            raise ValueError("duplicate_canonical_return_key")
        seen.add(key)
        if (
            row["session_open"] != session.open
            or row["session_close"] != session.close
            or not session.open < row["return_end"] <= session.close
        ):
            raise ValueError("contradictory_return_session_provenance")
        result.append(row)
    return sorted(result, key=lambda r: (r["symbol"], r["session_id"], r["return_end"]))


def coverage_rows(
    scope: DeliveryScope, canonical: list[dict[str, Any]], requested: set[tuple[str, str]]
) -> list[dict[str, Any]]:
    sessions = {s.label: s for s in scope.calendar.sessions}
    allowed = {(symbol, s.label) for symbol in scope.symbols for s in scope.calendar.sessions}
    if not requested <= allowed:
        raise ValueError("request_inventory_outside_delivery_scope")
    observed: dict[tuple[str, str], set[object]] = defaultdict(set)
    for row in canonical:
        key = (row["symbol"], row["session_id"])
        if key not in allowed:
            continue
        if key not in requested or row["sector"] != scope.classification[row["symbol"]]:
            raise ValueError("observation_outside_requested_membership")
        session = sessions[row["session_id"]]
        if (
            not session.open <= row["event_time"] < session.close
            or row["session_open"] != session.open
            or row["session_close"] != session.close
            or row["event_time"].second
            or row["event_time"].microsecond
        ):
            raise ValueError("invalid_canonical_session_timestamp")
        if row["event_time"] in observed[key]:
            raise ValueError("duplicate_canonical_observation_key")
        observed[key].add(row["event_time"])
    result = []
    for symbol, day in sorted(allowed):
        session = sessions[day]
        expected = int((session.close - session.open).total_seconds() / 60)
        count = len(observed[(symbol, day)])
        acquired = (symbol, day) in requested
        result.append(
            dict(
                symbol=symbol,
                sector=scope.classification[symbol],
                session_id=day,
                expected_minutes=expected,
                observed_minutes=count,
                missing_minutes=expected - count if acquired else None,
                coverage=count / expected if acquired else None,
                acquisition_scope=acquired,
                availability="observed"
                if count
                else "requested_no_observations"
                if acquired
                else "unrequested",
                classification_basis="project_declared_not_verified_history",
                membership_version=scope.settings.membership_version,
                research_reference_sha256=scope.research_reference_sha256,
                publication_authorized=False,
            )
        )
    return result


def population(
    scope: DeliveryScope, requested: set[tuple[str, str]]
) -> tuple[SectorPopulationMember, ...]:
    # Sector denominator includes every configured member, even for a selected subset.
    return tuple(
        SectorPopulationMember(
            symbol,
            sector,
            session.label,
            session.open,
            session.close,
            scope.membership_start,
            scope.membership_end,
            scope.settings.membership_version,
            scope.settings.dataset_version,
            "full_session",
            "declared_research_assumption",
            "unverified",
            "unverified",
            "project_defined_unverified",
            (symbol, session.label) in requested,
            SECTOR_POPULATION_POLICY_VERSION,
            scope.eligibility_policy,
            SECTOR_ELIGIBILITY_POLICY_VERSION,
            scope.research_reference_sha256,
        )
        for sector in scope.selected_sectors
        for symbol in sorted(scope.settings.universe[sector])
        for session in scope.calendar.sessions
    )


def sector_rows(
    scope: DeliveryScope, returns: list[dict[str, Any]], requested: set[tuple[str, str]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    member_returns = tuple(
        SectorMemberReturn(
            r["symbol"],
            r["sector"],
            r["session_id"],
            r["return_end"],
            r["observed_bars"],
            r["observed_bars"] == 2
            and r.get("quality_status") in {"canonical", "canonical_equivalent_duplicate"},
            r["eligible"],
            r["close_to_close_log_return"],
            r["reason"],
        )
        for r in returns
        if r["return_end"] > r["session_open"] + timedelta(minutes=1)
    )
    values = calculate_sector_measurements(
        population(scope, requested), member_returns, horizons=scope.horizons
    )

    def tagged(row: SectorWindow | SectorPairCorrelation) -> dict[str, Any]:
        return {
            **asdict(row),
            "mode": "exploratory_not_publication",
            "publication_authorized": False,
        }

    return [tagged(r) for r in values.windows], [tagged(r) for r in values.correlations]


def grouped_metrics(predictions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, int, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in predictions:
        if not row["paired_evaluation_eligible"]:
            continue
        for kind, name in (("pooled", "ALL"), ("symbol", row["symbol"]), ("sector", row["sector"])):
            groups[(row["model"], row["horizon"], kind, name)].append(row)
    return [
        dict(
            model=model,
            horizon=h,
            population_kind=kind,
            population=name,
            samples=len(rows),
            MAE=math.fsum(r["absolute_error"] for r in rows) / len(rows),
            RMSE=math.sqrt(math.fsum(r["squared_error"] for r in rows) / len(rows)),
            interpretation="individual_forecast_errors_not_sector_portfolio_predictions",
            strict_pit_ready=False,
            reliable_performance_claim=False,
        )
        for (model, h, kind, name), rows in sorted(groups.items())
    ]


def export_table(path: Path, rows: list[dict[str, Any]], fields: list[str] | None = None) -> None:
    keys = fields or (list(rows[0]) if rows else [])
    with path.open("x", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, keys, extrasaction="raise")
        writer.writeheader()
        writer.writerows(
            {k: "NULL" if row.get(k) is None else row.get(k) for k in keys} for row in rows
        )
