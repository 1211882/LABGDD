"""Versioned synthetic decision-clock experiments; no production trust or model interface."""

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta

from labgdd.ml.availability import (
    AvailabilityEvidence,
    ReturnVintage,
    assess_availability,
    evidence_inventory,
    select_evidence,
    select_vintage,
    vintage_inventory,
)
from labgdd.ml.volatility import (
    FEATURE_NAMES,
    HORIZONS,
    MINUTE,
    MLLineage,
    MLSession,
    build_synthetic_dataset,
    trailing_feature_values,
    utc,
)
from labgdd.processing.sector_execution import _digest

POLICY_VERSION = "ml-decision-time-policy-v1"
ROW_VERSION = "ml-decision-time-candidates-v1"
TIMING_FEATURE_VERSION = "ml-availability-aware-features-v1"
ALIGNED_TARGET_VERSION = "ml-decision-aligned-forward-rv-v1"


@dataclass(frozen=True, slots=True)
class DecisionPolicy:
    kind: str
    delay_seconds: int
    materialization_seconds: int
    max_staleness_minutes: int
    assumption_reference: str
    version: str = POLICY_VERSION

    def __post_init__(self) -> None:
        if (
            self.version != POLICY_VERSION
            or self.kind not in {"bar_close", "delayed", "last_confirmed"}
            or type(self.delay_seconds) is not int
            or not 0 <= self.delay_seconds < 60
            or type(self.materialization_seconds) is not int
            or not 0 <= self.materialization_seconds < 60
            or type(self.max_staleness_minutes) is not int
            or not 0 <= self.max_staleness_minutes <= 60
            or (
                self.kind == "bar_close"
                and (self.delay_seconds != 0 or self.max_staleness_minutes != 0)
            )
            or (
                self.kind == "delayed"
                and (self.delay_seconds == 0 or self.max_staleness_minutes != 0)
            )
            or type(self.assumption_reference) is not str
            or not self.assumption_reference.strip()
        ):
            raise ValueError("decision-time: invalid explicit synthetic policy")

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))

    def decision_at(self, nominal_close: datetime) -> datetime:
        if not utc(nominal_close) or nominal_close.second or nominal_close.microsecond:
            raise ValueError("decision-time: scheduled UTC close required")
        return nominal_close + timedelta(seconds=self.delay_seconds)

    def target_origin(self, nominal_close: datetime) -> datetime:
        # Skip the partially elapsed return when a decision is between scheduled closes.
        return nominal_close + (MINUTE if self.delay_seconds else timedelta(0))


@dataclass(frozen=True, slots=True)
class DecisionCandidate:
    lineage: MLLineage
    policy: DecisionPolicy
    session: MLSession
    nominal_close: datetime
    decision_at: datetime
    feature_event_end: datetime | None
    target_origin: datetime
    horizon: int
    features: tuple[float | None, ...]
    feature_reason: str | None
    feature_materialized_at: datetime | None
    feature_evidence_fingerprints: tuple[str, ...]
    target: float | None
    target_reason: str | None
    target_available_at: datetime | None
    label_snapshot_at: datetime
    inventory_sha256: str
    schema_version: str = ROW_VERSION
    feature_version: str = TIMING_FEATURE_VERSION
    target_version: str = ALIGNED_TARGET_VERSION

    def __post_init__(self) -> None:
        from math import isfinite

        from labgdd.sector_policy import _sha

        if (
            self.schema_version != ROW_VERSION
            or self.feature_version != TIMING_FEATURE_VERSION
            or self.target_version != ALIGNED_TARGET_VERSION
            or self.lineage.input_authority != "synthetic_fixture"
            or self.lineage.evidence_kind != "synthetic_fixture"
            or type(self.horizon) is not int
            or self.horizon not in HORIZONS
            or not all(utc(t) for t in (self.nominal_close, self.decision_at, self.target_origin))
            or (self.feature_event_end is not None and not utc(self.feature_event_end))
            or (
                self.feature_materialized_at is not None
                and (
                    not utc(self.feature_materialized_at)
                    or (
                        self.feature_event_end is not None
                        and self.feature_materialized_at < self.feature_event_end
                    )
                )
            )
            or not self.session.session_open < self.nominal_close <= self.session.session_close
            or self.decision_at != self.policy.decision_at(self.nominal_close)
            or self.target_origin != self.policy.target_origin(self.nominal_close)
            or self.target_origin < self.decision_at
            or not utc(self.label_snapshot_at)
            or not _sha(self.inventory_sha256)
            or type(self.features) is not tuple
            or len(self.features) != len(FEATURE_NAMES)
            or type(self.feature_evidence_fingerprints) is not tuple
            or any(not _sha(v) for v in self.feature_evidence_fingerprints)
            or (
                self.feature_event_end is not None
                and (
                    not utc(self.feature_event_end)
                    or self.feature_event_end > self.nominal_close
                    or self.feature_event_end <= self.session.session_open
                    or (self.nominal_close - self.feature_event_end) % MINUTE != timedelta(0)
                    or self.nominal_close - self.feature_event_end
                    > self.policy.max_staleness_minutes * MINUTE
                )
            )
            or any(
                r is not None and (type(r) is not str or not r.strip())
                for r in (self.feature_reason, self.target_reason)
            )
            or (
                self.feature_reason is None
                and (
                    self.feature_event_end is None
                    or self.feature_materialized_at is None
                    or not utc(self.feature_materialized_at)
                    or self.feature_materialized_at < self.feature_event_end
                    or self.feature_materialized_at > self.decision_at
                    or len(self.feature_evidence_fingerprints) != 60
                    or self.feature_event_end < self.session.session_open + 61 * MINUTE
                    or any(type(v) is not float or not isfinite(v) for v in self.features)
                )
            )
            or (self.feature_reason is not None and any(v is not None for v in self.features))
            or (self.target is None) != (self.target_reason is not None)
            or (
                self.target is not None
                and (type(self.target) is not float or not isfinite(self.target) or self.target < 0)
            )
            or (self.target is not None and self.target_end > self.session.session_close)
            or (
                self.target_available_at is not None
                and (
                    not utc(self.target_available_at)
                    or self.target_available_at < self.target_end
                    or self.target is None
                )
            )
        ):
            raise ValueError("decision-time: contradictory or leaking synthetic candidate")

    @property
    def target_start(self) -> datetime:
        return self.target_origin + MINUTE

    @property
    def target_end(self) -> datetime:
        return self.target_origin + self.horizon * MINUTE

    @property
    def simulation_feature_eligible(self) -> bool:
        return self.feature_reason is None

    @property
    def simulation_label_eligible(self) -> bool:
        return (
            self.target is not None
            and self.target_available_at is not None
            and self.target_available_at <= self.label_snapshot_at
        )

    @property
    def strict_real_pit_eligible(self) -> bool:
        return False

    @property
    def publication_status(self) -> str:
        return "synthetic_experiment_not_published"

    @property
    def sample_id(self) -> str:
        return _digest(asdict(self))


def simulate_decisions(
    lineage: MLLineage,
    sessions: tuple[MLSession, ...],
    vintages: tuple[ReturnVintage, ...],
    policy: DecisionPolicy,
    *,
    label_snapshot_at: datetime,
    bar_evidence: tuple[AvailabilityEvidence, ...] = (),
) -> tuple[DecisionCandidate, ...]:
    """Reuse accepted finance/slots; add synthetic decision-clock and evidence gates only."""
    if (
        lineage.input_authority != "synthetic_fixture"
        or lineage.evidence_kind != "synthetic_fixture"
        or not utc(label_snapshot_at)
    ):
        raise ValueError("decision-time: synthetic authority and UTC label snapshot required")
    if (
        len(sessions) > 10
        or len(vintages) > 10000
        or len(bar_evidence) > 10000
        or type(bar_evidence) is not tuple
    ):
        raise ValueError("decision-time: bounded synthetic reference scope exceeded")
    inventory = vintage_inventory(vintages)
    if (
        any(v.evidence.feed != "iex" for v in inventory)
        or len({v.evidence.provider for v in inventory}) > 1
    ):
        raise ValueError("decision-time: source/feed substitution outside proposed IEX scope")
    evidence_fingerprints = {v.evidence.observation_id: v.evidence.fingerprint for v in inventory}
    session_keys = {(s.symbol, s.session_id): s for s in sessions}
    raw_by_id: dict[str, AvailabilityEvidence] = {}
    for e in bar_evidence:
        session = session_keys.get((e.symbol, e.session_id))
        if (
            e.observation_kind != "minute_bar"
            or e.source != lineage.source
            or e.feed != "iex"
            or session is None
            or not session.session_open < e.bar_close <= session.session_close
            or (e.observation_id in raw_by_id and raw_by_id[e.observation_id] != e)
        ):
            raise ValueError("decision-time: contradictory raw-bar confirmation evidence")
        raw_by_id[e.observation_id] = e
    all_evidence = evidence_inventory(
        tuple(v.evidence for v in inventory) + tuple(raw_by_id.values())
    )
    evidence_by_id = {e.observation_id: e for e in all_evidence}
    # Resolving a revision depends on its complete chain, not only the child's receipt.
    available_by_id: dict[str, datetime | None] = {}
    for e in all_evidence:
        supporting = [e.conservative_available_at]
        current = e
        while current.supersedes_observation_id is not None:
            current = evidence_by_id[current.supersedes_observation_id]
            supporting.append(current.conservative_available_at)
        available_by_id[e.observation_id] = (
            max(t for t in supporting if t is not None)
            if all(t is not None for t in supporting)
            else None
        )
    if len({v.evidence.provider for v in inventory} | {e.provider for e in raw_by_id.values()}) > 1:
        raise ValueError("decision-time: provider substitution")
    inventory_hash = _digest(
        (
            tuple(v.fingerprint for v in inventory),
            tuple(raw_by_id[k].fingerprint for k in sorted(raw_by_id)),
        )
    )
    grouped: dict[tuple[str, str, datetime], list[ReturnVintage]] = {}
    for v in inventory:
        r = v.observation
        s = session_keys.get((r.symbol, r.session_id))
        if (
            v.evidence.source != lineage.source
            or s is None
            or not s.session_open < r.return_end <= s.session_close
            or (r.return_end - s.session_open) % MINUTE != timedelta(0)
            or (r.return_end == s.session_open + MINUTE and r.eligible)
        ):
            raise ValueError("decision-time: substituted source, session or observation grid")
        grouped.setdefault((r.symbol, r.session_id, r.return_end), []).append(v)
    label_rows = []
    for values in grouped.values():
        chosen = select_vintage(tuple(values), label_snapshot_at)
        if chosen is not None:
            label_rows.append(
                replace(
                    chosen.observation, available_at=available_by_id[chosen.evidence.observation_id]
                )
            )
    # Accepted builder owns independent slot generation, financial target eligibility and RV.
    base = build_synthetic_dataset(lineage, sessions, tuple(label_rows))
    targets = {(r.symbol, r.session_id, r.origin, r.horizon): r for r in base}
    results = []
    feature_cache: dict[
        tuple[str, str, datetime],
        tuple[
            datetime | None, tuple[float | None, ...], str | None, datetime | None, tuple[str, ...]
        ],
    ] = {}
    for row in base:
        s = session_keys[(row.symbol, row.session_id)]
        nominal = row.origin
        decision = policy.decision_at(nominal)
        target_origin = policy.target_origin(nominal)
        feature_key = (s.symbol, s.session_id, nominal)
        if feature_key not in feature_cache:
            chosen_by_end = {}
            # Bounded synthetic reference only; no production or large-scale projector is implied.
            for (symbol, session_id, end), values in grouped.items():
                if (symbol, session_id) == (s.symbol, s.session_id) and end <= nominal:
                    chosen = select_vintage(tuple(values), decision)
                    if chosen is not None:
                        chosen_by_end[end] = chosen
            anchor: datetime | None = nominal
            confirmation: AvailabilityEvidence | None = None
            if policy.kind == "last_confirmed":
                # Confirm the raw bar, NOT its derived return. A late preceding close
                # must block the current return window rather than select an easier past window.
                anchor = max(
                    (
                        e.bar_close
                        for e in raw_by_id.values()
                        if (e.symbol, e.session_id) == (s.symbol, s.session_id)
                        and e.bar_close <= nominal
                        and assess_availability(e, decision).simulation_eligible
                    ),
                    default=None,
                )
                if anchor is not None:
                    confirmation = select_evidence(
                        tuple(
                            e
                            for e in raw_by_id.values()
                            if (e.symbol, e.session_id, e.bar_close)
                            == (s.symbol, s.session_id, anchor)
                        ),
                        decision,
                    )
            stale = anchor is not None and nominal - anchor > policy.max_staleness_minutes * MINUTE
            if stale:
                anchor = None
            past = (
                [chosen_by_end.get(anchor - i * MINUTE) for i in reversed(range(60))]
                if anchor
                else []
            )
            reason = (
                "outside_acquisition_scope"
                if not s.acquisition_scope
                else "ineligible_expected_session"
                if not s.expected_eligible
                else "decision_after_session"
                if decision > s.session_close
                else "no_confirmed_bar_within_staleness_bound"
                if anchor is None
                else "ambiguous_or_unconfirmed_raw_bar"
                if policy.kind == "last_confirmed" and confirmation is None
                else "insufficient_history"
                if anchor < s.session_open + 61 * MINUTE
                else "incomplete_or_unverified_feature_window"
                if any(v is None or not v.observation.eligible for v in past)
                else None
            )
            availability = [
                available_by_id[v.evidence.observation_id] for v in past if v is not None
            ]
            if confirmation is not None:
                availability.append(available_by_id[confirmation.observation_id])
            required_count = 61 if confirmation is not None else 60
            materialized = (
                max(t for t in availability if t is not None)
                + timedelta(seconds=policy.materialization_seconds)
                if len(availability) == required_count and all(t is not None for t in availability)
                else None
            )
            if reason is None and (materialized is None or materialized > decision):
                reason = "feature_materialization_after_decision"
            features: tuple[float | None, ...] = (None,) * len(FEATURE_NAMES)
            if reason is None and anchor is not None:
                numeric_values = tuple(
                    v.observation.value
                    for v in past
                    if v is not None and v.observation.value is not None
                )
                features = trailing_feature_values(
                    numeric_values, (anchor - s.session_open) / (s.session_close - s.session_open)
                )
            proof_ids = tuple(
                evidence_fingerprints[v.evidence.observation_id] for v in past if v is not None
            )
            feature_cache[feature_key] = (anchor, features, reason, materialized, proof_ids)
        anchor, features, reason, materialized, proof_ids = feature_cache[feature_key]
        target = targets.get((s.symbol, s.session_id, target_origin, row.horizon))
        target_reason = (
            "decision_after_session"
            if decision > s.session_close
            else "target_crosses_session"
            if target is None
            else target.target_reason
        )
        available = (
            target.target_available_at + timedelta(seconds=policy.materialization_seconds)
            if target is not None
            and target.target_available_at is not None
            and target_reason is None
            else None
        )
        results.append(
            DecisionCandidate(
                lineage,
                policy,
                s,
                nominal,
                decision,
                anchor,
                target_origin,
                row.horizon,
                features,
                reason,
                materialized,
                proof_ids,
                target.target if target is not None and target_reason is None else None,
                target_reason,
                available,
                label_snapshot_at,
                inventory_hash,
            )
        )
    return tuple(results)
