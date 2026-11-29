"""Read-only proposed study inventory; no request construction, writer or authorization."""

import hashlib
import json
import tomllib
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path

from labgdd.adapters.bronze import sha256
from labgdd.adapters.calendar import xnys_snapshot
from labgdd.config import load_settings
from labgdd.ml.volatility import HORIZONS
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.expected_series import generate_xnys_expected_series
from labgdd.processing.sector_execution import _digest
from labgdd.research_config import load_research_universe
from labgdd.sector_policy import _canonical, _sha


@dataclass(frozen=True, slots=True)
class HistoricalStudyProposal:
    study_id: str
    definition_json: str
    definition_sha256: str
    settings_sha256: str
    research_sha256: str
    processing_source_sha256: str
    population: tuple[tuple[str, tuple[str, ...]], ...]
    sessions: tuple[tuple[str, str, str, str], ...]
    calendar_json: str
    proposed_symbol_minutes: int
    current_declared_membership_symbol_sessions: int
    max_http_attempts: int
    schema_version: str = "ml-historical-study-proposal-v1"

    def __post_init__(self) -> None:
        definition = json.loads(self.definition_json)
        calendar = json.loads(self.calendar_json)
        labels = tuple(r[0] for r in self.sessions)
        minutes = sum(
            int((datetime.fromisoformat(r[2]) - datetime.fromisoformat(r[1])).total_seconds() / 60)
            for r in self.sessions
        )
        if (
            self.schema_version != "ml-historical-study-proposal-v1"
            or definition.get("schema_version") != self.schema_version
            or definition.get("study_id") != self.study_id
            or definition.get("status") != "proposed_not_authorized"
            or definition.get("membership_scope") != "pending_new_versioned_research_assumption"
            or _canonical(definition) != self.definition_json
            or _canonical(calendar) != self.calendar_json
            or any(
                not _sha(v)
                for v in (
                    self.definition_sha256,
                    self.settings_sha256,
                    self.research_sha256,
                    self.processing_source_sha256,
                )
            )
            or type(self.population) is not tuple
            or len(self.population) != 6
            or self.population != tuple(sorted(self.population))
            or len({sector for sector, _ in self.population}) != 6
            or any(
                type(symbols) is not tuple
                or len(symbols) != 5
                or symbols != tuple(sorted(set(symbols)))
                for _, symbols in self.population
            )
            or len({symbol for _, symbols in self.population for symbol in symbols}) != 30
            or type(self.sessions) is not tuple
            or len(set(labels)) != len(labels)
            or labels != tuple(sorted(labels))
            or any(
                r[3]
                != (
                    "train"
                    if r[0] <= definition["train_end"]
                    else "validation"
                    if definition["validation_start"] <= r[0] <= definition["validation_end"]
                    else "test"
                    if definition["test_start"] <= r[0]
                    else "unassigned"
                )
                for r in self.sessions
            )
            or [(r[0], r[1], r[2]) for r in self.sessions]
            != [(r["session"], r["open"], r["close"]) for r in calendar["sessions"]]
            or self.proposed_symbol_minutes != 30 * minutes
            or type(self.current_declared_membership_symbol_sessions) is not int
            or not 0 <= self.current_declared_membership_symbol_sessions <= 30 * len(self.sessions)
            or self.max_http_attempts
            != len(self.sessions)
            * definition["max_pages_per_session"]
            * definition["max_attempts_per_page"]
        ):
            raise ValueError("study protocol: contradictory proposed inventory")

    @property
    def membership_extension_required(self) -> bool:
        return self.current_declared_membership_symbol_sessions < 30 * len(self.sessions)

    @property
    def acquisition_authorized(self) -> bool:
        return False

    @property
    def training_authorized(self) -> bool:
        return False

    @property
    def publication_authorized(self) -> bool:
        return False

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


def load_study_proposal(
    path: Path, *, settings_path: Path, research_reference: Path
) -> HistoricalStudyProposal:
    """Regenerate exact XNYS reference sessions and bind the unchanged 30-symbol cohort."""
    code_before = _source_sha256()
    before = tuple(sha256(p) for p in (settings_path, research_reference))
    raw = path.read_bytes()
    try:
        spec = tomllib.loads(raw.decode("utf-8"))
        fixed = {
            "schema_version": "ml-historical-study-proposal-v1",
            "status": "proposed_not_authorized",
            "population_policy": "complete_configured_research_cohort",
            "measurement_version": "2.0.0",
            "feed": "iex",
            "timeframe": "1Min",
            "adjustment": "raw",
            "limit": 10000,
            "decision_policy": "pending_independent_review",
            "availability_verification": "unavailable",
            "statistical_adequacy": "not_established",
            "membership_scope": "pending_new_versioned_research_assumption",
        }
        keys = set(fixed) | {
            "study_id",
            "start",
            "end",
            "train_end",
            "validation_start",
            "validation_end",
            "test_start",
            "max_pages_per_session",
            "max_attempts_per_page",
            "timeout_seconds",
            "embargo_minutes",
            "horizons",
            "calendar_version",
            "tzdata_version",
            "schedule_sha256",
        }
        if set(spec) != keys or any(
            type(spec[k]) is not type(v) or spec[k] != v for k, v in fixed.items()
        ):
            raise ValueError
        if type(spec["study_id"]) is not str or not spec["study_id"].strip():
            raise ValueError
        for name, low, high in (
            ("max_pages_per_session", 1, 5),
            ("max_attempts_per_page", 1, 3),
            ("timeout_seconds", 1, 120),
            ("embargo_minutes", 60, 60),
        ):
            if type(spec[name]) is not int or not low <= spec[name] <= high:
                raise ValueError
        if (
            type(spec["horizons"]) is not list
            or any(type(h) is not int for h in spec["horizons"])
            or tuple(spec["horizons"]) != HORIZONS
        ):
            raise ValueError
        dates = tuple(
            date.fromisoformat(spec[k])
            for k in (
                "start",
                "train_end",
                "validation_start",
                "validation_end",
                "test_start",
                "end",
            )
        )
        a, train_end, val_start, val_end, test_start, b = dates
        if not a < train_end < val_start <= val_end < test_start < b:
            raise ValueError
        settings = load_settings(settings_path)
        research = load_research_universe(research_reference, settings)
        population = tuple(sorted((k, tuple(sorted(v))) for k, v in settings.universe.items()))
        if len(population) != 6 or len({s for _, symbols in population for s in symbols}) != 30:
            raise ValueError
        calendar = xnys_snapshot(a, b)
        if (
            not 4 <= len(calendar.sessions) <= 250
            or any(spec[k] != calendar.metadata[k] for k in ("schedule_sha256",))
            or spec["calendar_version"] != calendar.metadata["version"]
            or spec["tzdata_version"] != calendar.metadata["tzdata_version"]
        ):
            raise ValueError
        rows = []
        minutes = 0
        for s in calendar.sessions:
            d = date.fromisoformat(s.label)
            partition = (
                "train"
                if d <= train_end
                else "validation"
                if val_start <= d <= val_end
                else "test"
                if test_start <= d
                else None
            )
            if partition is None:
                raise ValueError
            rows.append((s.label, s.open.isoformat(), s.close.isoformat(), partition))
            minutes += int((s.close - s.open).total_seconds() / 60)
        if any(not any(r[3] == p for r in rows) for p in ("train", "validation", "test")):
            raise ValueError
        if (
            before != tuple(sha256(p) for p in (settings_path, research_reference))
            or path.read_bytes() != raw
            or code_before != _source_sha256()
        ):
            raise ValueError
        declared = generate_xnys_expected_series(
            research.universe, calendar, tuple(s.label for s in calendar.sessions)
        )
        current_covered = sum(r.session_membership_status == "full_session" for r in declared.rows)
        return HistoricalStudyProposal(
            spec["study_id"],
            _canonical(spec),
            hashlib.sha256(raw).hexdigest(),
            before[0],
            before[1],
            code_before,
            population,
            tuple(rows),
            _canonical(calendar.metadata),
            30 * minutes,
            current_covered,
            len(rows) * spec["max_pages_per_session"] * spec["max_attempts_per_page"],
        )
    except (ValueError, TypeError, KeyError, UnicodeError):
        raise ValueError("study protocol: invalid or changed unapproved proposal") from None
