"""Proposed availability claims and explicit non-production assessment; no verifier or I/O."""

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta

from labgdd.ml.volatility import MINUTE, MLReturn, MLSession, utc
from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import PublicationSourceIdentity, _sha

EVIDENCE_VERSION = "ml-availability-evidence-v1"
KINDS = frozenset(
    {
        "historically_observed",
        "independently_attested",
        "provider_reported",
        "simulated_latency",
        "unknown",
    }
)


def return_payload_sha256(row: MLReturn) -> str:
    return _digest(
        (row.symbol, row.session_id, row.return_end, row.value, row.eligible, row.reason)
    )


@dataclass(frozen=True, slots=True)
class AvailabilityEvidence:
    source: PublicationSourceIdentity
    symbol: str
    session_id: str
    event_time: datetime
    bar_close: datetime
    observation_id: str
    payload_sha256: str
    provider: str
    feed: str
    observation_kind: str
    underlying_observation_ids: tuple[str, ...]
    revision_kind: str
    supersedes_observation_id: str | None
    evidence_kind: str
    claimed_verification: str
    evidence_reference: str
    evidence_bytes_sha256: str
    provider_published_at: datetime | None
    client_received_at: datetime | None
    persisted_at: datetime | None
    observation_available_at: datetime | None
    uncertainty_seconds: int
    limitations: tuple[str, ...]
    schema_version: str = EVIDENCE_VERSION

    def __post_init__(self) -> None:
        if (
            type(self.source) is not PublicationSourceIdentity
            or self.schema_version != EVIDENCE_VERSION
            or self.evidence_kind not in KINDS
            or self.claimed_verification
            not in {"unverified", "claimed_verified", "synthetic_verified"}
            or not utc(self.event_time)
            or not utc(self.bar_close)
            or self.bar_close != self.event_time + MINUTE
            or self.event_time.second
            or self.event_time.microsecond
            or self.session_id != self.bar_close.date().isoformat()
            or any(
                not _sha(v)
                for v in (self.observation_id, self.payload_sha256, self.evidence_bytes_sha256)
            )
            or self.observation_kind not in {"minute_bar", "derived_adjacent_return"}
            or type(self.underlying_observation_ids) is not tuple
            or len(self.underlying_observation_ids)
            != (2 if self.observation_kind == "derived_adjacent_return" else 0)
            or len(set(self.underlying_observation_ids)) != len(self.underlying_observation_ids)
            or any(not _sha(v) for v in self.underlying_observation_ids)
            or self.revision_kind not in {"original", "revised"}
            or (self.revision_kind == "original") != (self.supersedes_observation_id is None)
            or (
                self.supersedes_observation_id is not None
                and not _sha(self.supersedes_observation_id)
            )
            or type(self.uncertainty_seconds) is not int
            or not 0 <= self.uncertainty_seconds <= 3600
            or any(
                type(v) is not str or not v.strip()
                for v in (self.provider, self.feed, self.evidence_reference)
            )
            or type(self.limitations) is not tuple
            or not self.limitations
            or any(type(v) is not str or not v.strip() for v in self.limitations)
        ):
            raise ValueError("availability: invalid evidence contract")
        MLSession(self.symbol, self.session_id, self.event_time, self.bar_close)
        for t in (
            self.provider_published_at,
            self.client_received_at,
            self.persisted_at,
            self.observation_available_at,
        ):
            if t is not None and (not utc(t) or t < self.bar_close):
                raise ValueError("availability: completed observation chronology contradicted")
        if (
            self.provider_published_at
            and self.client_received_at
            and self.provider_published_at > self.client_received_at
        ):
            raise ValueError("availability: publication follows receipt")
        if (
            self.client_received_at
            and self.persisted_at
            and self.client_received_at > self.persisted_at
        ):
            raise ValueError("availability: persistence precedes receipt")
        if self.observation_available_at and any(
            t is not None and t > self.observation_available_at
            for t in (self.provider_published_at, self.client_received_at, self.persisted_at)
        ):
            raise ValueError("availability: durable availability predates evidence")
        if (
            self.claimed_verification == "synthetic_verified"
            and self.evidence_kind != "simulated_latency"
        ):
            raise ValueError("availability: simulated verification cannot certify real claims")

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))

    @property
    def conservative_available_at(self) -> datetime | None:
        return (
            self.observation_available_at + timedelta(seconds=self.uncertainty_seconds)
            if self.observation_available_at is not None
            else None
        )


@dataclass(frozen=True, slots=True)
class AvailabilityAssessment:
    evidence: AvailabilityEvidence
    decision_at: datetime
    simulation_eligible: bool
    reason: str | None

    def __post_init__(self) -> None:
        if not utc(self.decision_at):
            raise ValueError("availability: UTC decision required")
        expected = _simulation_reason(self.evidence, self.decision_at)
        if (
            type(self.simulation_eligible) is not bool
            or self.simulation_eligible != (expected is None)
            or self.reason != expected
        ):
            raise ValueError("availability: contradictory assessment")

    @property
    def strict_real_pit_eligible(self) -> bool:
        return False

    @property
    def verification_status(self) -> str:
        return "synthetic_only" if self.simulation_eligible else "unverified_production"

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


def _simulation_reason(e: AvailabilityEvidence, decision: datetime) -> str | None:
    if e.evidence_kind != "simulated_latency" or e.claimed_verification != "synthetic_verified":
        return "independent_verification_mechanism_unavailable"
    if (
        e.client_received_at is None
        or e.persisted_at is None
        or e.conservative_available_at is None
    ):
        return "availability_unknown"
    return (
        "observation_available_after_decision" if e.conservative_available_at > decision else None
    )


def assess_availability(
    evidence: AvailabilityEvidence, decision_at: datetime
) -> AvailabilityAssessment:
    if not utc(decision_at):
        raise ValueError("availability: UTC decision required")
    reason = _simulation_reason(evidence, decision_at)
    return AvailabilityAssessment(evidence, decision_at, reason is None, reason)


@dataclass(frozen=True, slots=True)
class ReturnVintage:
    observation: MLReturn
    evidence: AvailabilityEvidence

    def __post_init__(self) -> None:
        r, e = self.observation, self.evidence
        if (
            e.observation_kind != "derived_adjacent_return"
            or e.payload_sha256 != return_payload_sha256(r)
            or (r.symbol, r.session_id, r.return_end) != (e.symbol, e.session_id, e.bar_close)
            or r.available_at != e.observation_available_at
            or r.captured_at != e.client_received_at
        ):
            raise ValueError("availability: observation/evidence substitution")

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


def evidence_inventory(
    evidence: tuple[AvailabilityEvidence, ...],
) -> tuple[AvailabilityEvidence, ...]:
    """Validate immutable raw/derived revision graphs without authenticating their claims."""
    if type(evidence) is not tuple:
        raise ValueError("availability: immutable inventory required")
    by_id: dict[str, AvailabilityEvidence] = {}
    for e in evidence:
        if type(e) is not AvailabilityEvidence:
            raise ValueError("availability: unsupported evidence record")
        if e.observation_id in by_id and by_id[e.observation_id] != e:
            raise ValueError("availability: contradictory observation identity")
        by_id[e.observation_id] = e
    for e in by_id.values():
        seen = {e.observation_id}
        current = e
        while current.supersedes_observation_id is not None:
            key = current.supersedes_observation_id
            parent = by_id.get(key)
            if key in seen or parent is None or _evidence_key(parent) != _evidence_key(e):
                raise ValueError("availability: cyclic, dangling or foreign revision lineage")
            seen.add(key)
            current = parent
    return tuple(by_id[k] for k in sorted(by_id))


def _evidence_key(e: AvailabilityEvidence) -> tuple[object, ...]:
    return (e.source, e.symbol, e.session_id, e.bar_close, e.provider, e.feed, e.observation_kind)


def select_evidence(
    evidence: tuple[AvailabilityEvidence, ...], decision_at: datetime
) -> AvailabilityEvidence | None:
    """Select a unique fully known chain terminal; unknown parents and forks fail closed."""
    if not utc(decision_at):
        raise ValueError("availability: UTC decision required")
    evidence = evidence_inventory(evidence)
    if len({_evidence_key(e) for e in evidence}) > 1:
        raise ValueError("availability: one logical observation key required")
    known = {
        e.observation_id: e
        for e in evidence
        if assess_availability(e, decision_at).simulation_eligible
    }
    usable = {}
    for key, e in known.items():
        current = e
        while current.supersedes_observation_id in known:
            current = known[current.supersedes_observation_id]
        if current.supersedes_observation_id is None:
            usable[key] = e
    superseded = {e.supersedes_observation_id for e in usable.values()}
    terminal = [e for key, e in usable.items() if key not in superseded]
    return terminal[0] if len(terminal) == 1 else None


def vintage_inventory(vintages: tuple[ReturnVintage, ...]) -> tuple[ReturnVintage, ...]:
    if type(vintages) is not tuple:
        raise ValueError("availability: immutable inventory required")
    evidence = evidence_inventory(tuple(v.evidence for v in vintages))
    by_id = {v.evidence.observation_id: v for v in vintages}
    return tuple(by_id[e.observation_id] for e in evidence)


def select_vintage(
    vintages: tuple[ReturnVintage, ...], decision_at: datetime
) -> ReturnVintage | None:
    """Reuse the shared revision boundary for derived returns, never receipt ordering."""
    inventory = vintage_inventory(vintages)
    selected = select_evidence(tuple(v.evidence for v in inventory), decision_at)
    return next((v for v in inventory if v.evidence == selected), None)
