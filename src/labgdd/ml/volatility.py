"""Versioned, session-local financial features and forward targets (pure Python)."""

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from math import fsum, isfinite, sqrt

from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import PublicationSourceIdentity, _canonical, _sha

HORIZONS = (5, 15, 30, 60)
DATASET_VERSION = "ml-volatility-dataset-v1"
FEATURE_VERSION = "ml-trailing-rv-features-v1"
TARGET_VERSION = "ml-forward-realized-volatility-v1"
FEATURE_NAMES = (
    "lag_return_1",
    "lag_rv_5",
    "lag_rv_15",
    "lag_rv_30",
    "lag_rv_60",
    "lag_rvar_5",
    "lag_rvar_15",
    "lag_rvar_30",
    "lag_rvar_60",
    "mean_return_5",
    "sample_sd_return_5",
    "session_fraction",
)
MINUTE = timedelta(minutes=1)


def utc(t: object) -> bool:
    return type(t) is datetime and t.utcoffset() == timedelta(0)


@dataclass(frozen=True, slots=True)
class MLLineage:
    source: PublicationSourceIdentity
    input_authority: str
    research_sha256: str
    expected_plan_sha256: str
    calendar_json: str
    input_processing_sha256: str
    input_configuration_sha256: str
    authority_registry_sha256: str
    ml_processing_sha256: str
    evidence_kind: str = "synthetic_fixture"
    measurement_version: str = "2.0.0"

    def __post_init__(self) -> None:
        import json

        if (
            type(self.source) is not PublicationSourceIdentity
            or self.input_authority not in {"synthetic_fixture", "approved_expected_gold"}
            or self.evidence_kind
            not in {"synthetic_fixture", "unspecified", "real_market_observations"}
            or self.measurement_version != "2.0.0"
            or any(
                not _sha(v)
                for v in (
                    self.research_sha256,
                    self.expected_plan_sha256,
                    self.input_processing_sha256,
                    self.input_configuration_sha256,
                    self.authority_registry_sha256,
                    self.ml_processing_sha256,
                )
            )
        ):
            raise ValueError("ml: invalid lineage")
        calendar = json.loads(self.calendar_json)
        if (
            not isinstance(calendar, dict)
            or set(calendar)
            != {"provider", "version", "calendar", "timezone", "tzdata_version", "schedule_sha256"}
            or calendar["calendar"] != "XNYS"
            or calendar["timezone"] != "America/New_York"
            or not all(type(v) is str and v.strip() for v in calendar.values())
            or not _sha(calendar["schedule_sha256"])
            or _canonical(calendar) != self.calendar_json
        ):
            raise ValueError("ml: invalid calendar provenance")

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))

    @property
    def dataset_id(self) -> str:
        return _digest(
            (
                DATASET_VERSION,
                self.fingerprint,
                FEATURE_VERSION,
                TARGET_VERSION,
                FEATURE_NAMES,
                HORIZONS,
                "trailing60-complete-known-at-origin-v1",
            )
        )


@dataclass(frozen=True, slots=True)
class MLSession:
    symbol: str
    session_id: str
    session_open: datetime
    session_close: datetime
    acquisition_scope: bool = True
    expected_eligible: bool = True

    def __post_init__(self) -> None:
        import re
        from datetime import date

        if (
            re.fullmatch(r"[A-Z][A-Z0-9.]{0,15}", self.symbol) is None
            or date.fromisoformat(self.session_id).isoformat() != self.session_id
            or not utc(self.session_open)
            or not utc(self.session_close)
            or self.session_id != self.session_open.date().isoformat()
            or self.session_close.date() != self.session_open.date()
            or any(t.second or t.microsecond for t in (self.session_open, self.session_close))
            or self.session_close <= self.session_open
            or (self.session_close - self.session_open) % MINUTE != timedelta(0)
            or type(self.acquisition_scope) is not bool
            or type(self.expected_eligible) is not bool
        ):
            raise ValueError("ml: invalid session")


@dataclass(frozen=True, slots=True)
class MLReturn:
    symbol: str
    session_id: str
    return_end: datetime
    value: float | None
    eligible: bool
    captured_at: datetime | None
    available_at: datetime | None
    reason: str | None = None

    def __post_init__(self) -> None:
        if (
            not utc(self.return_end)
            or type(self.eligible) is not bool
            or self.eligible != (self.value is not None)
            or (
                self.value is not None
                and (type(self.value) is not float or not isfinite(self.value))
            )
            or (self.eligible and self.reason is not None)
            or (not self.eligible and (type(self.reason) is not str or not self.reason.strip()))
        ):
            raise ValueError("ml: contradictory return")
        for t in (self.captured_at, self.available_at):
            if t is not None and (not utc(t) or t < self.return_end):
                raise ValueError("ml: observation available before event end")
        if self.captured_at and self.available_at and self.available_at < self.captured_at:
            raise ValueError("ml: availability precedes capture")


@dataclass(frozen=True, slots=True)
class MLRow:
    lineage: MLLineage
    symbol: str
    session_id: str
    origin: datetime
    horizon: int
    session_open: datetime
    session_close: datetime
    feature_window_start: datetime
    feature_window_end: datetime
    target_start: datetime
    target_end: datetime
    features: tuple[float | None, ...]
    feature_eligible: bool
    feature_reason: str | None
    history_complete: bool
    missing_feature_returns: int
    target: float | None
    target_eligible: bool
    target_reason: str | None
    target_available_at: datetime | None
    feature_available_at: datetime | None
    feature_version: str = FEATURE_VERSION
    target_version: str = TARGET_VERSION

    def __post_init__(self) -> None:
        MLSession(self.symbol, self.session_id, self.session_open, self.session_close)
        if (
            type(self.lineage) is not MLLineage
            or type(self.horizon) is not int
            or self.horizon not in HORIZONS
            or self.feature_version != FEATURE_VERSION
            or self.target_version != TARGET_VERSION
            or any(
                not utc(t)
                for t in (
                    self.origin,
                    self.session_open,
                    self.session_close,
                    self.feature_window_start,
                    self.feature_window_end,
                    self.target_start,
                    self.target_end,
                )
            )
            or self.feature_window_end != self.origin
            or self.target_start != self.origin + MINUTE
            or self.target_end != self.origin + self.horizon * MINUTE
            or self.feature_window_start != self.origin - 60 * MINUTE
            or not self.session_open < self.origin <= self.session_close
            or self.session_id != self.session_open.date().isoformat()
            or self.session_close.date() != self.session_open.date()
            or (self.origin - self.session_open) % MINUTE != timedelta(0)
            or type(self.features) is not tuple
            or len(self.features) != len(FEATURE_NAMES)
            or any(
                type(v) is not bool
                for v in (self.feature_eligible, self.target_eligible, self.history_complete)
            )
            or type(self.missing_feature_returns) is not int
            or not 0 <= self.missing_feature_returns <= 60
            or self.history_complete
            != (
                self.origin >= self.session_open + 61 * MINUTE and self.missing_feature_returns == 0
            )
            or any(
                reason is not None and (type(reason) is not str or not reason.strip())
                for reason in (self.feature_reason, self.target_reason)
            )
            or (
                self.feature_available_at is not None
                and (
                    not utc(self.feature_available_at)
                    or not self.history_complete
                    or self.feature_available_at < self.origin
                )
            )
            or self.feature_eligible != (self.feature_reason is None)
            or self.target_eligible != (self.target_reason is None)
            or self.target_eligible != (self.target is not None)
            or (
                self.target is not None
                and (type(self.target) is not float or not isfinite(self.target) or self.target < 0)
            )
            or (self.target_eligible and self.target_end > self.session_close)
            or (
                self.feature_eligible
                and (
                    not self.history_complete
                    or self.missing_feature_returns != 0
                    or self.feature_window_start < self.session_open + MINUTE
                    or self.feature_available_at is None
                    or not utc(self.feature_available_at)
                    or self.feature_available_at > self.origin
                    or any(type(v) is not float or not isfinite(v) for v in self.features)
                )
            )
            or (not self.feature_eligible and any(v is not None for v in self.features))
            or (
                self.target_available_at is not None
                and (
                    not utc(self.target_available_at)
                    or self.target_available_at < self.target_end
                    or not self.target_eligible
                )
            )
        ):
            raise ValueError("ml: invalid, ineligible or leaking sample")

    @property
    def sample_id(self) -> str:
        return sample_identity(
            self.lineage.dataset_id, self.symbol, self.session_id, self.origin, self.horizon
        )

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


def build_synthetic_dataset(
    lineage: MLLineage,
    sessions: tuple[MLSession, ...],
    observations: tuple[MLReturn, ...],
) -> tuple[MLRow, ...]:
    """Independent reference; arbitrary frames/claims cannot become approved real authority."""
    if (
        lineage.input_authority != "synthetic_fixture"
        or lineage.evidence_kind != "synthetic_fixture"
    ):
        raise ValueError("ml: reference builder accepts synthetic fixtures only")
    session_map = {(s.symbol, s.session_id): s for s in sessions}
    if len(session_map) != len(sessions):
        raise ValueError("ml: duplicate sessions")
    by_key = {}
    for r in observations:
        key = (r.symbol, r.session_id, r.return_end)
        s = session_map.get(key[:2])
        if (
            key in by_key
            or s is None
            or not s.session_open < r.return_end <= s.session_close
            or (r.return_end - s.session_open) % MINUTE != timedelta(0)
            or (r.return_end == s.session_open + MINUTE and r.eligible)
        ):
            raise ValueError("ml: duplicate, off-grid or foreign observation")
        by_key[key] = r
    results = []
    for s in sorted(sessions, key=lambda s: (s.symbol, s.session_id)):
        minutes = int((s.session_close - s.session_open) / MINUTE)
        for i in range(1, minutes + 1):
            origin = s.session_open + i * MINUTE
            past = [
                by_key.get((s.symbol, s.session_id, origin - j * MINUTE))
                for j in reversed(range(60))
            ]
            numeric = [
                r.value for r in past if r is not None and r.eligible and r.value is not None
            ]
            missing = 60 - len(numeric)
            complete = i >= 61 and missing == 0
            reason = (
                "outside_acquisition_scope"
                if not s.acquisition_scope
                else "ineligible_expected_session"
                if not s.expected_eligible
                else "insufficient_history"
                if i < 61
                else "incomplete_feature_window"
                if missing
                else None
            )
            availability = [r.available_at for r in past if r is not None]
            available = max((t for t in availability if t is not None), default=None)
            if reason is None:
                if any(t is None for t in availability):
                    reason = "feature_availability_unverified"
                elif available is not None and available > origin:
                    reason = "feature_available_after_origin"
            values: tuple[float | None, ...] = (None,) * len(FEATURE_NAMES)
            if reason is None:
                values = trailing_feature_values(tuple(numeric), i / minutes)
            for h in HORIZONS:
                future = [
                    by_key.get((s.symbol, s.session_id, origin + j * MINUTE))
                    for j in range(1, h + 1)
                ]
                tv = [
                    r.value for r in future if r is not None and r.eligible and r.value is not None
                ]
                tr = (
                    "outside_acquisition_scope"
                    if not s.acquisition_scope
                    else "ineligible_expected_session"
                    if not s.expected_eligible
                    else "target_crosses_session"
                    if i + h > minutes
                    else "incomplete_target_window"
                    if len(tv) != h
                    else None
                )
                ta = None
                if tr is None and all(r is not None and r.available_at is not None for r in future):
                    ta = max(
                        r.available_at
                        for r in future
                        if r is not None and r.available_at is not None
                    )
                results.append(
                    MLRow(
                        lineage,
                        s.symbol,
                        s.session_id,
                        origin,
                        h,
                        s.session_open,
                        s.session_close,
                        origin - 60 * MINUTE,
                        origin,
                        origin + MINUTE,
                        origin + h * MINUTE,
                        values,
                        reason is None,
                        reason,
                        complete,
                        missing,
                        sqrt(fsum(v * v for v in tv)) if tr is None else None,
                        tr is None,
                        tr,
                        ta,
                        available
                        if complete and all(t is not None for t in availability)
                        else None,
                    )
                )
    return tuple(results)


def sample_identity(
    dataset_id: str, symbol: str, session_id: str, origin: datetime, horizon: int
) -> str:
    import hashlib

    return hashlib.sha256(
        "|".join(
            (
                "ml-sample-identity-v1",
                dataset_id,
                symbol,
                session_id,
                origin.isoformat(timespec="microseconds"),
                str(horizon),
            )
        ).encode()
    ).hexdigest()


def trailing_feature_values(
    values: tuple[float, ...], session_fraction: float
) -> tuple[float, ...]:
    """Shared twelve-feature arithmetic; timing/authority gates belong to each versioned caller."""
    if (
        len(values) != 60
        or any(type(v) is not float or not isfinite(v) for v in values)
        or type(session_fraction) is not float
        or not 0 < session_fraction <= 1
    ):
        raise ValueError("ml: sixty finite returns and session fraction required")
    variances = [fsum(v * v for v in values[-h:]) for h in HORIZONS]
    mean = fsum(values[-5:]) / 5
    return (
        values[-1],
        *(sqrt(v) for v in variances),
        *variances,
        mean,
        sqrt(fsum((v - mean) ** 2 for v in values[-5:]) / 4),
        session_fraction,
    )
