"""Bounded exploratory cohort configuration; never publication/execution authority."""

from __future__ import annotations

import hashlib
import json
import tomllib
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from labgdd.adapters.calendar import CalendarSnapshot, xnys_snapshot
from labgdd.config import Settings
from labgdd.historical_config import HistoricalRequest


def fingerprint(value: object) -> str:
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, default=str, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


@dataclass(frozen=True)
class DeliveryScope:
    settings: Settings
    symbols: tuple[str, ...]
    calendar: CalendarSnapshot
    train_start: datetime
    train_end: datetime
    validation_start: datetime
    validation_end: datetime
    horizons: tuple[int, ...]
    models: tuple[str, ...]
    eligibility_policy: str
    max_observations: int
    max_pages: int
    max_attempts: int
    already_acquired: tuple[str, ...]
    research_reference_sha256: str
    configuration_sha256: str
    membership_start: datetime
    membership_end: datetime

    @property
    def classification(self) -> dict[str, str]:
        return {
            symbol: sector
            for sector, symbols in self.settings.universe.items()
            for symbol in symbols
        }

    @property
    def selected_sectors(self) -> tuple[str, ...]:
        return tuple(sorted({self.classification[symbol] for symbol in self.symbols}))

    @property
    def expected_observations(self) -> int:
        return len(self.symbols) * sum(
            int((s.close - s.open).total_seconds() / 60) for s in self.calendar.sessions
        )

    def requests(self, *, remaining_only: bool = False) -> tuple[HistoricalRequest, ...]:
        symbols = tuple(
            s for s in self.symbols if not remaining_only or s not in self.already_acquired
        )
        if not symbols:
            return ()
        return tuple(
            HistoricalRequest(
                f"cohort-{self.configuration_sha256[:12]}-{session.label.replace('-', '')}",
                symbols,
                session.open,
                session.close,
                date.fromisoformat(session.label),
                max_pages=self.max_pages,
                max_attempts=self.max_attempts,
            )
            for session in self.calendar.sessions
        )


def load_delivery_scope(path: Path, settings: Settings) -> DeliveryScope:
    raw: dict[str, Any] = tomllib.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version",
        "research_reference",
        "symbols",
        "sectors",
        "start",
        "end_exclusive",
        "excluded_sessions",
        "train_start",
        "train_end",
        "validation_start",
        "validation_end",
        "horizons",
        "models",
        "eligibility_policy",
        "max_observations",
        "max_pages_per_request",
        "max_attempts_per_page",
        "already_acquired_symbols",
    }
    if set(raw) != required or raw["schema_version"] != "exploratory-universe-delivery-v1":
        raise ValueError("invalid_delivery_configuration")

    def strings(name: str) -> tuple[str, ...]:
        value = raw[name]
        if (
            not isinstance(value, list)
            or not all(isinstance(s, str) and s for s in value)
            or len(value) != len(set(value))
        ):
            raise ValueError("invalid_delivery_selection")
        return tuple(value)

    mapping = {s: sector for sector, symbols in settings.universe.items() for s in symbols}
    selected, sectors = strings("symbols"), strings("sectors")
    if not set(selected) <= mapping.keys() or not set(sectors) <= settings.universe.keys():
        raise ValueError("selection_outside_configured_cohort")
    symbols = tuple(
        sorted(s for s in selected or tuple(mapping) if not sectors or mapping[s] in sectors)
    )
    if not symbols:
        raise ValueError("empty_delivery_selection")
    reference = (path.parent / raw["research_reference"]).resolve()
    if not reference.is_relative_to(path.parent.resolve()):
        raise ValueError("research_reference_outside_configuration")
    research = tomllib.loads(reference.read_text(encoding="utf-8"))
    members = [(m["symbol"], m["sector"]) for m in research["members"]]
    if (
        research["schema_version"] != "ml-expanded-research-scope-v1"
        or research["status"] != "proposed_not_approved"
        or len(members) != len(set(members))
        or dict(members) != mapping
        or len(members) != len(mapping)
    ):
        raise ValueError("contradictory_research_membership")
    start, end = date.fromisoformat(raw["start"]), date.fromisoformat(raw["end_exclusive"])
    times = [
        datetime.fromisoformat(raw[k])
        for k in ("train_start", "train_end", "validation_start", "validation_end")
    ]
    membership_start = datetime.fromisoformat(research["valid_from"])
    membership_end = datetime.fromisoformat(research["valid_to"])
    if (
        any(t.utcoffset() != timedelta(0) for t in [*times, membership_start, membership_end])
        or not datetime.combine(start, datetime.min.time(), UTC)
        <= times[0]
        < times[1]
        <= times[2]
        < times[3]
        <= datetime.combine(end, datetime.min.time(), UTC)
        or end > date(2026, 11, 1)
        or membership_start.date() > start
        or membership_end.date() < end
    ):
        raise ValueError("invalid_chronological_or_membership_scope")
    exclusions = strings("excluded_sessions")
    if any(not start <= date.fromisoformat(value) < end for value in exclusions):
        raise ValueError("excluded_session_outside_study")
    from dataclasses import replace

    calendar = xnys_snapshot(start, end - timedelta(days=1))
    calendar = replace(
        calendar, sessions=tuple(s for s in calendar.sessions if s.label not in exclusions)
    )
    # The retained schedule hash describes the original provider schedule; selection is
    # separately fingerprinted and is never represented as a new calendar version.
    if not calendar.sessions:
        raise ValueError("empty_delivery_calendar")
    horizons = raw["horizons"]
    models = strings("models")
    if (
        not isinstance(horizons, list)
        or not horizons
        or any(type(h) is not int or h not in {5, 15, 30, 60} for h in horizons)
        or len(horizons) != len(set(horizons))
        or not models
        or not set(models) <= {"persistence", "training_mean", "intraday_har_ols"}
        or raw["eligibility_policy"]
        not in {"declared_research", "verified_historical_applicability"}
    ):
        raise ValueError("invalid_delivery_measurement_policy")
    for key, limit in (
        ("max_observations", 600000),
        ("max_pages_per_request", 10),
        ("max_attempts_per_page", 3),
    ):
        if type(raw[key]) is not int or not 1 <= raw[key] <= limit:
            raise ValueError("invalid_delivery_budget")
    acquired = strings("already_acquired_symbols")
    if not set(acquired) <= mapping.keys():
        raise ValueError("acquired_symbols_outside_cohort")
    research_pin = hashlib.sha256(reference.read_bytes()).hexdigest()
    config_pin = fingerprint(
        dict(
            configuration=raw,
            classification=mapping,
            research_reference=research_pin,
            calendar=calendar.metadata,
        )
    )
    result = DeliveryScope(
        settings,
        symbols,
        calendar,
        times[0],
        times[1],
        times[2],
        times[3],
        tuple(sorted(horizons)),
        models,
        raw["eligibility_policy"],
        raw["max_observations"],
        raw["max_pages_per_request"],
        raw["max_attempts_per_page"],
        acquired,
        research_pin,
        config_pin,
        membership_start,
        membership_end,
    )
    if result.expected_observations > result.max_observations:
        raise ValueError("delivery_population_exceeds_budget")
    return result
