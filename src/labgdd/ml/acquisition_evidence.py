"""Read-only page/manifest and simulated recovery validation; never executes acquisition."""

import hashlib
import json
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Protocol
from uuid import UUID

from labgdd.adapters.alpaca import AcquisitionError
from labgdd.adapters.bronze import sha256
from labgdd.adapters.calendar import xnys_snapshot
from labgdd.adapters.silver import verify_bronze_manifest
from labgdd.domain.market_bar import ContractError
from labgdd.historical_config import HistoricalRequest
from labgdd.ml.acquisition_plan import PlannedRequest
from labgdd.ml.volatility import utc
from labgdd.processing.historical import normalize_observation, observation_id, parse_page
from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import _sha

ERRORS = {
    "retry_exhausted",
    "interrupted",
    "page_limit_exhausted",
    "invalid_response_envelope",
    "repeated_response_page",
    "repeated_page_token",
    "http_failure",
    "invalid_pagination_chain",
    "response_page_limit_exceeded",
    "redirect_rejected",
    "response_too_large",
    "invalid_retry_after",
    "retry_after_exceeds_budget",
    "storage_failed_uncommitted",
} | {f"http_{status}" for status in range(100, 600) if status != 200}
STATES = {
    "planned",
    "running",
    "partial",
    "completed",
    "validated",
    "publication_candidate",
    "independently_approved",
}


@dataclass(frozen=True, slots=True)
class PageEvidence:
    request_id: str
    ordinal: int
    request_token: str | None
    payload: bytes = field(repr=False)
    payload_sha256: str
    received_at: datetime
    persisted_at: datetime
    attempts: int

    def __post_init__(self) -> None:
        if (
            not _sha(self.request_id)
            or type(self.ordinal) is not int
            or self.ordinal < 1
            or type(self.payload) is not bytes
            or len(self.payload) > 16 * 1024 * 1024
            or not _sha(self.payload_sha256)
            or hashlib.sha256(self.payload).hexdigest() != self.payload_sha256
            or not utc(self.received_at)
            or not utc(self.persisted_at)
            or self.persisted_at < self.received_at
            or type(self.attempts) is not int
            or not 1 <= self.attempts <= 3
            or (
                self.request_token is not None
                and (type(self.request_token) is not str or not self.request_token)
            )
        ):
            raise ValueError("acquisition evidence: invalid page identity/checksum/clock")

    @property
    def fingerprint(self) -> str:
        return _digest(
            (
                self.request_id,
                self.ordinal,
                self.request_token,
                self.payload_sha256,
                self.received_at,
                self.persisted_at,
                self.attempts,
            )
        )


@dataclass(frozen=True, slots=True)
class PageAudit:
    unit: PlannedRequest
    attempt_id: UUID
    pages: tuple[PageEvidence, ...]
    inspected_at: datetime = field(kw_only=True)
    final_error: str | None = None
    failed_page_attempts: int = 0
    evidence_kind: str = "synthetic_fixture"

    def __post_init__(self) -> None:
        r = self.unit.request
        if (
            not utc(self.inspected_at)
            or type(self.attempt_id) is not UUID
            or type(self.pages) is not tuple
            or len(self.pages) + int(self.failed_page_attempts > 0) > r.max_pages
            or self.evidence_kind not in {"synthetic_fixture", "retrospective_observations"}
            or self.final_error is not None
            and self.final_error not in ERRORS
            or (
                self.final_error == "retry_exhausted"
                and self.failed_page_attempts != r.max_attempts
            )
            or any(
                b.received_at < a.persisted_at
                for a, b in zip(self.pages, self.pages[1:], strict=False)
            )
            or type(self.failed_page_attempts) is not int
            or not 0 <= self.failed_page_attempts <= r.max_attempts
            or self.final_error is None
            and self.failed_page_attempts != 0
            or any(
                p.request_id != self.unit.request_id
                or p.ordinal != i
                or p.attempts > r.max_attempts
                or p.received_at < r.end
                or p.persisted_at > self.inspected_at
                for i, p in enumerate(self.pages, 1)
            )
            or sum(p.attempts for p in self.pages) + self.failed_page_attempts
            > r.max_pages * r.max_attempts
        ):
            raise ValueError("acquisition evidence: invalid bounded attempt inventory")
        if self.failed_page_attempts and self.pages:
            try:
                _, token = parse_page(self.pages[-1].payload)
            except AcquisitionError:
                token = None
            if token is None:
                raise ValueError("acquisition evidence: attempted request after terminal page")

    @property
    def fingerprint(self) -> str:
        return _digest(
            (
                "ml-acquisition-page-audit-v1",
                self.unit.request_id,
                self.attempt_id,
                tuple(p.fingerprint for p in self.pages),
                self.final_error,
                self.failed_page_attempts,
                self.evidence_kind,
                self.inspected_at,
            )
        )

    def summary(self) -> dict[str, object]:
        expected_token = None
        seen_tokens: set[str] = set()
        seen_bodies: set[str] = set()
        observed: dict[tuple[str, datetime], object] = {}
        symbols: set[str] = set()
        conflicts: set[tuple[str, datetime]] = set()
        previous: dict[str, datetime] = {}
        invalid = duplicates = out_of_order = total = 0
        failure = self.final_error
        terminal = False
        for page in self.pages:
            if terminal or page.request_token != expected_token:
                failure = failure or "invalid_pagination_chain"
            if page.payload_sha256 in seen_bodies:
                failure = failure or "repeated_response_page"
            seen_bodies.add(page.payload_sha256)
            try:
                bars, token = parse_page(page.payload)
            except AcquisitionError:
                failure = failure or "invalid_response_envelope"
                continue
            if sum(len(rows) for rows in bars.values()) > 10000:
                failure = failure or "response_page_limit_exceeded"
            for symbol, rows in bars.items():
                for index, raw in enumerate(rows):
                    total += 1
                    if total > 50000:
                        raise ValueError("acquisition evidence: observation budget exceeded")
                    identifier = observation_id(
                        self.attempt_id, page.ordinal, symbol, index, page.payload_sha256
                    )
                    try:
                        bar = normalize_observation(raw, symbol, page.received_at, identifier)
                        if (
                            symbol not in self.unit.request.symbols
                            or not self.unit.request.start <= bar.event_time < self.unit.request.end
                        ):
                            raise ContractError("outside_explicit_request")
                        key = (symbol, bar.event_time)
                        if symbol in previous and bar.event_time < previous[symbol]:
                            out_of_order += 1
                        previous[symbol] = bar.event_time
                        symbols.add(symbol)
                        if key in observed:
                            duplicates += 1
                            if observed[key] != bar.ohlcv:
                                conflicts.add(key)
                        else:
                            observed[key] = bar.ohlcv
                    except ContractError:
                        invalid += 1
            if token is not None:
                if token in seen_tokens:
                    failure = failure or "repeated_page_token"
                seen_tokens.add(token)
            expected_token = token
            terminal = token is None
        complete = bool(self.pages) and terminal and failure is None
        return {
            "transport_complete": complete,
            "error": failure if failure else None if complete else "unterminated_pagination",
            "observations": total,
            "valid_unique_slots": len(observed),
            "invalid_observations": invalid,
            "duplicate_observations": duplicates,
            "conflicting_logical_keys": len(conflicts),
            "out_of_order_observations": out_of_order,
            "expected_slots": self.unit.expected_slots,
            "missing_requested_slots": self.unit.expected_slots - len(observed),
            "missing_requested_symbols": tuple(sorted(set(self.unit.request.symbols) - symbols)),
            "unrequested_symbols_are_not_provider_failures": True,
            "request_attempts": sum(p.attempts for p in self.pages) + self.failed_page_attempts,
            "availability_classification": "simulated_only"
            if self.evidence_kind == "synthetic_fixture"
            else "unknown_original_availability",
            "strict_pit_ready": False,
            "ml_eligibility": "not_assessed_use_accepted_financial_and_ADR022_gates",
            "revision_order": "unresolved_no_order_inferred",
            "publication_authorized": False,
        }


class ManifestRequest(Protocol):
    @property
    def expected_slots(self) -> int: ...

    @property
    def request(self) -> HistoricalRequest: ...

    @property
    def session_calendar_sha256(self) -> str: ...


def inspect_completed_manifest(
    unit: ManifestRequest,
    manifest: Path,
    expected_sha256: str,
    *,
    expected_attempt_id: UUID,
    inspected_at: datetime,
) -> str:
    """Reuse the physical Bronze verifier, plus exact planned scope; grants no authority."""
    if (
        not utc(inspected_at)
        or type(expected_attempt_id) is not UUID
        or not _sha(expected_sha256)
        or sha256(manifest) != expected_sha256
    ):
        raise ValueError("acquisition evidence: substituted manifest")
    verified = verify_bronze_manifest(manifest)
    d = verified.metadata
    calendar = d.get("calendar")
    if (
        verified.acquisition_id != str(expected_attempt_id)
        or verified.dataset_version != unit.request.dataset_version
        or d.get("parameters") != unit.request.parameters()
        or not isinstance(calendar, dict)
        or calendar.get("schedule_sha256") != unit.session_calendar_sha256
        or sha256(manifest) != expected_sha256
    ):
        raise ValueError("acquisition evidence: manifest outside planned scope")
    expected_calendar = xnys_snapshot(unit.request.start.date(), unit.request.end.date()).metadata
    acquisition = json.loads((manifest.parent / "acquisition.json").read_text(encoding="utf-8"))
    expected_policy = {
        "max_pages": unit.request.max_pages,
        "max_attempts": unit.request.max_attempts,
        "timeout_seconds": unit.request.timeout_seconds,
    }
    if (
        d.get("calendar") != expected_calendar
        or d.get("policy") != expected_policy
        or d.get("symbols") != list(unit.request.symbols)
        or d.get("run_id") != str(expected_attempt_id)
        or d.get("project_start_inclusive") != unit.request.start.isoformat()
        or d.get("project_end_exclusive") != unit.request.end.isoformat()
        or not isinstance(acquisition, dict)
        or acquisition.get("status") != "started"
        or set(acquisition)
        != {
            "manifest_version",
            "observation_identity_version",
            "schema_version",
            "acquisition_id",
            "run_id",
            "dataset_version",
            "source",
            "feed",
            "timeframe",
            "adjustment",
            "parameters",
            "project_start_inclusive",
            "project_end_exclusive",
            "started_at",
            "calendar",
            "membership_version",
            "symbols",
            "environment_versions",
            "python_version",
            "package_source_sha256",
            "status",
            "policy",
        }
        or not _sha(d.get("package_source_sha256"))
        or any(d.get(k) != v for k, v in acquisition.items() if k != "status")
        or d.get("error") is not None
    ):
        raise ValueError("acquisition evidence: contradictory acquisition metadata")
    try:
        started = datetime.fromisoformat(d["started_at"])
        finished = datetime.fromisoformat(d["finished_at"])
    except (ValueError, TypeError, KeyError):
        raise ValueError("acquisition evidence: invalid manifest clocks") from None
    if (
        not utc(started)
        or not utc(finished)
        or not unit.request.end <= started <= finished <= inspected_at
    ):
        raise ValueError("acquisition evidence: impossible manifest chronology")
    _inspect_pages(unit, manifest, d, expected_attempt_id, started, finished)
    if sha256(manifest) != expected_sha256:
        raise ValueError("acquisition evidence: changed manifest during inspection")
    verify_bronze_manifest(manifest)
    return expected_sha256


def _inspect_pages(
    unit: ManifestRequest,
    manifest: Path,
    doc: Mapping[str, object],
    identity: UUID,
    started: datetime,
    finished: datetime,
) -> None:
    """Bounded raw-evidence consistency, not authentication or inferred durable clocks."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    count = doc.get("pages")
    attempts = doc.get("request_attempts")
    artifacts = doc.get("artifacts")
    if (
        type(count) is not int
        or not 1 <= count <= unit.request.max_pages
        or type(attempts) is not int
        or not count <= attempts <= count * unit.request.max_attempts
        or not isinstance(artifacts, list)
        or len(artifacts) != count * 2 + 2
    ):
        raise ValueError("acquisition evidence: invalid physical page/attempt inventory")
    names = {"acquisition.json", "calendar.json"} | {
        f"{kind}-{i:06d}.parquet"
        for i in range(1, count + 1)
        for kind in ("response", "observations")
    }
    if {a["path"] for a in artifacts} != names:
        raise ValueError("acquisition evidence: substituted physical page inventory")
    response_schema = pa.schema(
        [
            ("page", pa.int64()),
            ("received_at", pa.timestamp("us", tz="UTC")),
            ("request_token", pa.string()),
            ("body", pa.binary()),
            ("body_sha256", pa.string()),
        ]
    )
    expected_token = None
    previous_received = started
    bodies: set[str] = set()
    tokens: set[str] = set()
    observed: dict[tuple[str, datetime], object] = {}
    conflicts: set[tuple[str, datetime]] = set()
    total = invalid = duplicates = 0
    for i in range(1, count + 1):
        paths = [
            manifest.parent / f"{kind}-{i:06d}.parquet" for kind in ("response", "observations")
        ]
        files = [pq.ParquetFile(path) for path in paths]
        if (
            files[0].schema_arrow != response_schema
            or files[0].metadata.num_rows != 1
            or files[1].metadata.num_rows > 10000
            or any(
                sum(
                    f.metadata.row_group(j).total_byte_size
                    for j in range(f.metadata.num_row_groups)
                )
                > 256 * 1024 * 1024
                for f in files
            )
        ):
            raise ValueError("acquisition evidence: invalid or oversized physical page schema")
        response = files[0].read().to_pylist()[0]
        body, digest, received = (response[k] for k in ("body", "body_sha256", "received_at"))
        if (
            response["page"] != i
            or response["request_token"] != expected_token
            or type(body) is not bytes
            or len(body) > 16 * 1024 * 1024
            or not _sha(digest)
            or hashlib.sha256(body).hexdigest() != digest
            or digest in bodies
            or not utc(received)
            or not previous_received <= received <= finished
        ):
            raise ValueError("acquisition evidence: contradictory response identity/clock")
        bodies.add(digest)
        previous_received = received
        try:
            bars, token = parse_page(body)
        except AcquisitionError:
            raise ValueError("acquisition evidence: incomplete response envelope") from None
        if (
            sum(map(len, bars.values())) > 10000
            or (token is None) != (i == count)
            or token in tokens
        ):
            raise ValueError("acquisition evidence: incomplete or repeated pagination")
        if token is not None:
            tokens.add(token)
        expected_token = token
        expected_rows = []
        for symbol, values in bars.items():
            for index, raw in enumerate(values):
                identifier = observation_id(identity, i, symbol, index, digest)
                row: dict[str, object] = {
                    "observation_id": identifier,
                    "symbol": symbol,
                    "raw_json": json.dumps(raw, default=str, sort_keys=True),
                    "event_time": None,
                    "valid": False,
                    "reason": None,
                    "session": "unclassified",
                }
                total += 1
                try:
                    bar = normalize_observation(raw, symbol, received, identifier)
                    if symbol not in unit.request.symbols:
                        raise ContractError("unexpected_symbol")
                    if not unit.request.start <= bar.event_time < unit.request.end:
                        raise ContractError("outside_requested_interval")
                    row.update(event_time=bar.event_time, valid=True, session="regular")
                    key = (symbol, bar.event_time)
                    if key in observed:
                        duplicates += 1
                        if observed[key] != bar.ohlcv:
                            conflicts.add(key)
                    else:
                        observed[key] = bar.ohlcv
                except ContractError as error:
                    row["reason"] = str(error)
                    invalid += 1
                expected_rows.append(row)
        if files[1].read().to_pylist() != expected_rows:
            raise ValueError("acquisition evidence: observations contradict raw response")
    summary = {
        "observations": total,
        "invalid_observations": invalid,
        "duplicate_logical_keys": duplicates,
        "conflicting_logical_keys": len(conflicts),
        "expected_regular_symbol_minutes": unit.expected_slots,
        "observed_unique_regular_symbol_minutes": len(observed),
        "missing_regular_symbol_minutes": unit.expected_slots - len(observed),
    }
    if any(type(doc.get(k)) is not int or doc[k] != v for k, v in summary.items()):
        raise ValueError("acquisition evidence: manifest counts contradict raw evidence")


@dataclass(frozen=True, slots=True)
class Transition:
    state: str
    at: datetime
    manifest_sha256: str | None = None
    quality_sha256: str | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        if (
            self.state not in STATES
            or not utc(self.at)
            or any(
                v is not None and not _sha(v) for v in (self.manifest_sha256, self.quality_sha256)
            )
            or self.error is not None
            and self.error not in ERRORS
        ):
            raise ValueError("acquisition lifecycle: malformed transition")


def validate_lifecycle(
    audit: PageAudit,
    events: tuple[Transition, ...],
    *,
    previous_attempt_id: UUID | None = None,
    previous_terminal: str | None = None,
) -> dict[str, object]:
    """Validate a simulated trace; independent approval is outside this pure boundary."""
    if (
        type(events) is not tuple
        or not events
        or events[0].state != "planned"
        or any(e.at > audit.inspected_at for e in events)
        or (len(events) == 1 and (audit.pages or audit.failed_page_attempts))
        or previous_attempt_id is not None
        and (
            type(previous_attempt_id) is not UUID
            or previous_attempt_id == audit.attempt_id
            or previous_terminal not in {"partial", "interrupted"}
        )
        or (previous_attempt_id is None) != (previous_terminal is None)
    ):
        raise ValueError("acquisition lifecycle: invalid attempt/resume identity")
    allowed = {
        "planned": {"running"},
        "running": {"partial", "completed"},
        "partial": set(),
        "completed": {"validated"},
        "validated": {"publication_candidate"},
        "publication_candidate": {"independently_approved"},
    }
    if any(event.state != "partial" and event.error is not None for event in events):
        raise ValueError("acquisition lifecycle: error outside partial state")
    summary = audit.summary()
    manifest_pin = None
    for i, event in enumerate(events):
        if event.state == "independently_approved":
            raise PermissionError(
                "acquisition lifecycle: independent approval requires existing external authority"
            )
        if i and (
            event.state not in allowed.get(events[i - 1].state, set())
            or event.at < events[i - 1].at
        ):
            raise ValueError("acquisition lifecycle: invalid transition")
        if (
            event.state == "running"
            and audit.pages
            and event.at > min(p.received_at for p in audit.pages)
        ):
            raise ValueError("acquisition lifecycle: receipt precedes running state")
        if event.state == "partial":
            expected_error = summary["error"]
            if expected_error in {None, "unterminated_pagination"}:
                allowed_errors = {"interrupted"}
                if len(audit.pages) == audit.unit.request.max_pages and expected_error is not None:
                    allowed_errors.add("page_limit_exhausted")
            else:
                allowed_errors = {str(expected_error)}
            if event.error not in allowed_errors or (
                audit.pages and event.at < max(p.persisted_at for p in audit.pages)
            ):
                raise ValueError("acquisition lifecycle: unsupported partial error or clock")
        if event.state in {"completed", "validated", "publication_candidate"}:
            if (
                not summary["transport_complete"]
                or event.manifest_sha256 is None
                or event.quality_sha256 != audit.fingerprint
                or event.error is not None
                or audit.pages
                and event.at < max(p.persisted_at for p in audit.pages)
            ):
                raise ValueError("acquisition lifecycle: incomplete acquisition cannot complete")
            if manifest_pin is None:
                manifest_pin = event.manifest_sha256
            elif manifest_pin != event.manifest_sha256:
                raise ValueError("acquisition lifecycle: changed immutable manifest")
        elif event.manifest_sha256 is not None or event.quality_sha256 is not None:
            raise ValueError("acquisition lifecycle: premature completion evidence")
        if event.state == "partial" and event.error is None:
            raise ValueError("acquisition lifecycle: partial failure needs a controlled reason")
    state = "interrupted" if events[-1].state == "running" else events[-1].state
    return {
        "schema_version": "ml-acquisition-lifecycle-v1",
        "simulated_state": state,
        "trace_sha256": _digest(
            (
                audit.fingerprint,
                tuple(asdict(e) for e in events),
                previous_attempt_id,
                previous_terminal,
            )
        ),
        "execution_authorized": False,
        "publication_authorized": False,
        "independent_approval_required": True,
        "resume_requires_new_attempt_uuid": True,
    }
