"""Read-only page/manifest and simulated recovery validation; never executes acquisition."""

import hashlib
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from uuid import UUID

from labgdd.adapters.alpaca import AcquisitionError
from labgdd.adapters.bronze import sha256
from labgdd.adapters.silver import verify_bronze_manifest
from labgdd.domain.market_bar import ContractError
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
}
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
    final_error: str | None = None
    failed_page_attempts: int = 0
    evidence_kind: str = "synthetic_fixture"

    def __post_init__(self) -> None:
        r = self.unit.request
        if (
            type(self.attempt_id) is not UUID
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
                for i, p in enumerate(self.pages, 1)
            )
            or sum(p.attempts for p in self.pages) + self.failed_page_attempts
            > r.max_pages * r.max_attempts
        ):
            raise ValueError("acquisition evidence: invalid bounded attempt inventory")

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


def inspect_completed_manifest(
    unit: PlannedRequest, manifest: Path, expected_sha256: str, *, expected_attempt_id: UUID
) -> str:
    """Reuse the physical Bronze verifier, plus exact planned scope; grants no authority."""
    if (
        type(expected_attempt_id) is not UUID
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
    return expected_sha256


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
