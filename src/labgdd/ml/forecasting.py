"""Chronological purging, train-only baseline fitting and offline synthetic evaluation."""

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from math import fsum, isfinite, sqrt

from labgdd.ml.volatility import FEATURE_NAMES, HORIZONS, TARGET_VERSION, MLRow, utc
from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import _sha


@dataclass(frozen=True, slots=True)
class SplitDefinition:
    train_start: datetime
    train_end: datetime
    validation_end: datetime
    test_end: datetime
    embargo_minutes: int = 60
    contract_version: str = "ml-chronological-purged-split-v1"

    def __post_init__(self) -> None:
        if (
            self.contract_version != "ml-chronological-purged-split-v1"
            or any(
                not utc(t)
                for t in (self.train_start, self.train_end, self.validation_end, self.test_end)
            )
            or not self.train_start < self.train_end < self.validation_end < self.test_end
            or type(self.embargo_minutes) is not int
            or self.embargo_minutes < 0
        ):
            raise ValueError("ml: invalid chronological split")


@dataclass(frozen=True, slots=True)
class Partition:
    role: str
    dataset_id: str
    split_id: str
    start: datetime
    cutoff: datetime
    rows: tuple[MLRow, ...]

    def __post_init__(self) -> None:
        if (
            self.role not in {"train", "validation", "test"}
            or not utc(self.start)
            or not utc(self.cutoff)
            or self.start >= self.cutoff
            or any(not _sha(v) for v in (self.dataset_id, self.split_id))
            or type(self.rows) is not tuple
            or len({r.sample_id for r in self.rows}) != len(self.rows)
            or any(
                r.lineage.dataset_id != self.dataset_id
                or not self.start <= r.origin < self.cutoff
                or r.target_end > self.cutoff
                for r in self.rows
            )
        ):
            raise ValueError("ml: contradictory or overlapping partition")

    @property
    def fingerprint(self) -> str:
        return _digest(
            (
                self.role,
                self.dataset_id,
                self.split_id,
                self.start,
                self.cutoff,
                tuple(r.fingerprint for r in self.rows),
            )
        )


@dataclass(frozen=True, slots=True)
class SplitResult:
    definition: SplitDefinition
    train: Partition
    validation: Partition
    test: Partition
    excluded: tuple[tuple[str, str], ...]
    sufficient: bool
    reason: str | None

    def __post_init__(self) -> None:
        parts = (self.train, self.validation, self.test)
        d = self.definition
        embargo = timedelta(minutes=d.embargo_minutes)
        starts = (d.train_start, d.train_end + embargo, d.validation_end + embargo)
        ends = (d.train_end, d.validation_end, d.test_end)
        expected_id = _digest((d.contract_version, asdict(d), self.train.dataset_id))
        row_ids = {r.sample_id for p in parts for r in p.rows}
        if (
            any(
                p.role != role
                or p.start != start
                or p.cutoff != end
                or p.dataset_id != self.train.dataset_id
                or p.split_id != expected_id
                for p, role, start, end in zip(
                    parts, ("train", "validation", "test"), starts, ends, strict=True
                )
            )
            or type(self.excluded) is not tuple
            or any(
                type(item) is not tuple
                or len(item) != 2
                or not _sha(item[0])
                or item[1] not in {"outside_split_or_embargo", "purged_target_overlap"}
                or item[0] in row_ids
                for item in self.excluded
            )
            or len({item[0] for item in self.excluded}) != len(self.excluded)
            or type(self.sufficient) is not bool
            or self.sufficient != _independent_sessions(parts)
            or self.reason != (None if self.sufficient else "insufficient_independent_sessions")
        ):
            raise ValueError("ml: contradictory split definition, identity or sufficiency")


def _independent_sessions(parts: tuple[Partition, ...]) -> bool:
    sessions = [{r.session_id for r in p.rows} for p in parts]
    return (
        len(sessions[0]) >= 2
        and len(sessions[1]) >= 1
        and len(sessions[2]) >= 1
        and not any(sessions[i] & sessions[j] for i in range(3) for j in range(i + 1, 3))
    )


def chronological_split(rows: tuple[MLRow, ...], definition: SplitDefinition) -> SplitResult:
    if not rows or len({r.sample_id for r in rows}) != len(rows):
        raise ValueError("ml: empty or duplicate dataset")
    datasets = {r.lineage.dataset_id for r in rows}
    if len(datasets) != 1:
        raise ValueError("ml: mixed source/definition datasets")
    dataset = next(iter(datasets))
    split_id = _digest((definition.contract_version, asdict(definition), dataset))
    embargo = timedelta(minutes=definition.embargo_minutes)
    starts = (
        definition.train_start,
        definition.train_end + embargo,
        definition.validation_end + embargo,
    )
    ends = (definition.train_end, definition.validation_end, definition.test_end)
    if any(a >= b for a, b in zip(starts, ends, strict=True)):
        raise ValueError("ml: embargo consumes partition")
    groups: list[list[MLRow]] = [[], [], []]
    excluded = []
    for row in sorted(rows, key=lambda r: (r.origin, r.symbol, r.horizon)):
        index = next(
            (i for i, (a, b) in enumerate(zip(starts, ends, strict=True)) if a <= row.origin < b),
            None,
        )
        if index is None:
            excluded.append((row.sample_id, "outside_split_or_embargo"))
        elif row.target_end > ends[index]:
            excluded.append((row.sample_id, "purged_target_overlap"))
        else:
            groups[index].append(row)
    parts = tuple(
        Partition(role, dataset, split_id, a, b, tuple(group))
        for role, a, b, group in zip(
            ("train", "validation", "test"), starts, ends, groups, strict=True
        )
    )
    sufficient = _independent_sessions(parts)
    return SplitResult(
        definition,
        parts[0],
        parts[1],
        parts[2],
        tuple(excluded),
        sufficient,
        None if sufficient else "insufficient_independent_sessions",
    )


def _fit_rows(part: Partition, horizon: int) -> tuple[MLRow, ...]:
    if part.role != "train" or type(horizon) is not int or horizon not in HORIZONS:
        raise ValueError("ml: preprocessing/fit accepts training partition only")
    return tuple(
        r
        for r in part.rows
        if r.horizon == horizon
        and r.feature_eligible
        and r.target_eligible
        and r.target_available_at is not None
        and r.target_available_at <= part.cutoff
    )


@dataclass(frozen=True, slots=True)
class Baseline:
    kind: str
    horizon: int
    dataset_id: str
    split_id: str
    training_fingerprint: str
    fit_as_of: datetime
    trained_rows: int
    coefficients: tuple[float, ...]
    means: tuple[float, ...]
    scales: tuple[float, ...]
    reason: str | None
    evidence_kind: str
    contract_version: str = "ml-intraday-baselines-v1"

    def __post_init__(self) -> None:
        if (
            self.contract_version != "ml-intraday-baselines-v1"
            or self.kind not in {"persistence", "training_mean", "intraday_har_ols"}
            or type(self.horizon) is not int
            or self.horizon not in HORIZONS
            or not utc(self.fit_as_of)
            or any(not _sha(v) for v in (self.dataset_id, self.split_id, self.training_fingerprint))
            or type(self.trained_rows) is not int
            or self.trained_rows < 0
            or self.evidence_kind
            not in {"synthetic_fixture", "unspecified", "real_market_observations"}
            or any(type(v) is not tuple for v in (self.coefficients, self.means, self.scales))
            or any(
                type(v) is not float or not isfinite(v)
                for group in (self.coefficients, self.means, self.scales)
                for v in group
            )
            or (self.reason is not None and (not self.reason or bool(self.coefficients)))
            or (
                self.reason is None
                and (
                    self.evidence_kind != "synthetic_fixture"
                    or self.trained_rows < 20
                    or (self.kind == "training_mean" and len(self.coefficients) != 1)
                    or (self.kind == "persistence" and bool(self.coefficients))
                    or (
                        self.kind == "intraday_har_ols"
                        and (
                            len(self.coefficients) != 5
                            or len(self.means) != 4
                            or len(self.scales) != 4
                            or any(v <= 0 for v in self.scales)
                        )
                    )
                )
            )
        ):
            raise ValueError("ml: invalid or unsupported fitted baseline")

    @property
    def model_id(self) -> str:
        return _digest(asdict(self))


def _ols(x: list[list[float]], y: list[float]) -> tuple[float, ...] | None:
    """Twice-reorthogonalized QR on train-standardized columns; no normal equations."""
    size = len(x[0])
    q: list[list[float]] = []
    upper = [[0.0] * size for _ in range(size)]
    for col in range(size):
        vector = [row[col] for row in x]
        for _ in range(2):
            for i, previous in enumerate(q):
                projection = fsum(a * b for a, b in zip(previous, vector, strict=True))
                upper[i][col] += projection
                vector = [a - projection * b for a, b in zip(vector, previous, strict=True)]
        norm = sqrt(fsum(v * v for v in vector))
        if norm <= 1e-12 * sqrt(len(x)):
            return None
        upper[col][col] = norm
        q.append([v / norm for v in vector])
    rhs = [fsum(a * b for a, b in zip(col, y, strict=True)) for col in q]
    beta = [0.0] * size
    for i in reversed(range(size)):
        beta[i] = (rhs[i] - fsum(upper[i][j] * beta[j] for j in range(i + 1, size))) / upper[i][i]
    return tuple(beta) if all(isfinite(v) for v in beta) else None


def fit_baseline(split: SplitResult, kind: str, horizon: int) -> Baseline:
    if (
        kind not in {"persistence", "training_mean", "intraday_har_ols"}
        or type(horizon) is not int
        or horizon not in HORIZONS
    ):
        raise ValueError("ml: unknown model or horizon")
    part = split.train
    rows = _fit_rows(part, horizon)
    reason = (
        "insufficient_independent_sessions"
        if not split.sufficient
        else "real_training_not_authorized_milestone15"
        if any(
            r.lineage.input_authority != "synthetic_fixture"
            or r.lineage.evidence_kind != "synthetic_fixture"
            for r in part.rows
        )
        else "insufficient_eligible_training_rows"
        if len(rows) < 20 or len({r.session_id for r in rows}) < 2
        else None
    )
    coefficients: tuple[float, ...] = ()
    means: tuple[float, ...] = ()
    scales: tuple[float, ...] = ()
    if reason is None:
        y = [float(r.target) for r in rows if r.target is not None]
        if kind == "training_mean":
            coefficients = (fsum(y) / len(y),)
        elif kind == "intraday_har_ols":
            raw = [[float(v) for v in r.features[1:5] if v is not None] for r in rows]
            means = tuple(fsum(r[j] for r in raw) / len(raw) for j in range(4))
            scales = tuple(
                sqrt(fsum((r[j] - means[j]) ** 2 for r in raw) / len(raw)) for j in range(4)
            )
            if any(v == 0 for v in scales):
                reason = "rank_deficient_training_features"
            else:
                design = [[1.0, *((r[j] - means[j]) / scales[j] for j in range(4))] for r in raw]
                beta = _ols(design, y)
                if beta is None:
                    reason = "rank_deficient_training_features"
                else:
                    coefficients = beta
    return Baseline(
        kind,
        horizon,
        part.dataset_id,
        part.split_id,
        part.fingerprint,
        part.cutoff,
        len(rows),
        coefficients,
        means,
        scales,
        reason,
        next(
            (
                r.lineage.evidence_kind
                for p in (split.train, split.validation, split.test)
                for r in p.rows
            ),
            "unspecified",
        ),
    )


@dataclass(frozen=True, slots=True)
class Forecast:
    sample_id: str
    dataset_id: str
    split_id: str
    model_id: str
    origin: datetime
    horizon: int
    target_end: datetime
    target_version: str
    value: float | None
    reason: str | None

    def __post_init__(self) -> None:
        if (
            type(self.horizon) is not int
            or self.horizon not in HORIZONS
            or any(
                not _sha(v) for v in (self.sample_id, self.dataset_id, self.split_id, self.model_id)
            )
            or not utc(self.target_end)
            or self.target_end != self.origin + timedelta(minutes=self.horizon)
            or self.target_version != TARGET_VERSION
            or not utc(self.origin)
        ):
            raise ValueError("ml: invalid forecast identity")
        if (self.value is None) != (self.reason is not None) or (
            self.value is not None
            and (type(self.value) is not float or not isfinite(self.value) or self.value < 0)
        ):
            raise ValueError("ml: invalid forecast value")
        if self.reason is not None and (type(self.reason) is not str or not self.reason.strip()):
            raise ValueError("ml: invalid forecast reason")


def forecast(model: Baseline, part: Partition) -> tuple[Forecast, ...]:
    if (
        part.role not in {"validation", "test"}
        or model.dataset_id != part.dataset_id
        or model.split_id != part.split_id
        or part.start < model.fit_as_of
    ):
        raise ValueError("ml: model/source/split or prediction-time mismatch")
    results = []
    for row in part.rows:
        if row.horizon != model.horizon:
            continue
        reason = (
            model.reason
            or row.feature_reason
            or ("target_crosses_session" if row.target_end > row.session_close else None)
        )
        value = None
        if reason is None:
            if model.kind == "persistence":
                value = row.features[FEATURE_NAMES.index(f"lag_rv_{model.horizon}")]
            elif model.kind == "training_mean":
                value = model.coefficients[0]
            else:
                raw = [float(v) for v in row.features[1:5] if v is not None]
                value = model.coefficients[0] + fsum(
                    model.coefficients[j + 1] * (raw[j] - model.means[j]) / model.scales[j]
                    for j in range(4)
                )
            if value is None or not isfinite(value) or value < 0:
                value = None
                reason = "invalid_or_negative_forecast"
        results.append(
            Forecast(
                row.sample_id,
                part.dataset_id,
                part.split_id,
                model.model_id,
                row.origin,
                row.horizon,
                row.target_end,
                row.target_version,
                value,
                reason,
            )
        )
    return tuple(results)


@dataclass(frozen=True, slots=True)
class Evaluation:
    horizon: int
    split_id: str
    model_id: str
    dataset_id: str
    eligible_forecasts: int
    missing_targets: int
    unavailable_labels: int
    missing_forecasts: int
    mae: float | None
    rmse: float | None
    reason: str | None
    evidence_kind: str = "synthetic_fixture"
    contract_version: str = "ml-regression-evaluation-v1"


def evaluate(model: Baseline, part: Partition, predictions: tuple[Forecast, ...]) -> Evaluation:
    rows = {r.sample_id: r for r in part.rows if r.horizon == model.horizon}
    if (
        part.role not in {"validation", "test"}
        or part.dataset_id != model.dataset_id
        or part.split_id != model.split_id
        or part.start < model.fit_as_of
        or len(predictions) != len(rows)
        or len({p.sample_id for p in predictions}) != len(predictions)
        or {p.sample_id for p in predictions} != set(rows)
    ):
        raise ValueError("ml: evaluation requires exact forecast/sample inventory")
    errors = []
    missing = unavailable = no_prediction = 0
    for p in predictions:
        r = rows[p.sample_id]
        if p.value is not None and (
            model.reason is not None or not r.feature_eligible or r.target_end > r.session_close
        ):
            raise ValueError("ml: forecast claims unavailable model/features/session")
        if (
            p.origin,
            p.horizon,
            p.target_end,
            p.target_version,
            p.dataset_id,
            p.split_id,
            p.model_id,
        ) != (
            r.origin,
            r.horizon,
            r.target_end,
            r.target_version,
            part.dataset_id,
            part.split_id,
            model.model_id,
        ):
            raise ValueError("ml: misaligned origin/target/source/model")
        if not r.target_eligible:
            missing += 1
        elif r.target_available_at is None or r.target_available_at > part.cutoff:
            unavailable += 1
        if p.value is None:
            no_prediction += 1
        if (
            p.value is not None
            and r.target is not None
            and r.target_available_at is not None
            and r.target_available_at <= part.cutoff
        ):
            errors.append(p.value - r.target)
    reason = model.reason or (None if errors else "no_eligible_forecasts")
    mae = rmse = None
    if errors and reason is None:
        # Scale before summing/squaring: finite tiny/large errors retain their norm.
        scale = max(abs(e) for e in errors)
        mae = scale * (fsum(abs(e) / scale for e in errors) / len(errors)) if scale else 0.0
        rmse = scale * sqrt(fsum((e / scale) ** 2 for e in errors) / len(errors)) if scale else 0.0
    return Evaluation(
        model.horizon,
        part.split_id,
        model.model_id,
        part.dataset_id,
        len(errors),
        missing,
        unavailable,
        no_prediction,
        mae,
        rmse,
        reason,
        model.evidence_kind,
    )


@dataclass(frozen=True, slots=True)
class RegimeThresholds:
    horizon: int
    lower: float
    upper: float
    training_fingerprint: str
    contract_version: str = "ml-train-quantile-regimes-v1"

    def __post_init__(self) -> None:
        if (
            self.contract_version != "ml-train-quantile-regimes-v1"
            or type(self.horizon) is not int
            or self.horizon not in HORIZONS
            or not _sha(self.training_fingerprint)
            or any(type(v) is not float or not isfinite(v) for v in (self.lower, self.upper))
            or not 0 <= self.lower <= self.upper
        ):
            raise ValueError("ml: invalid training-only regime thresholds")

    def classify(self, value: float) -> str:
        if type(value) is not float or not isfinite(value) or value < 0:
            raise ValueError("ml: invalid regime target")
        return "LOW" if value < self.lower else "HIGH" if value > self.upper else "NORMAL"


def fit_regime_thresholds(train: Partition, horizon: int) -> RegimeThresholds:
    rows = _fit_rows(train, horizon)
    if any(
        r.lineage.input_authority != "synthetic_fixture"
        or r.lineage.evidence_kind != "synthetic_fixture"
        for r in train.rows
    ):
        raise ValueError("ml: real regime fitting not authorized")
    if len(rows) < 20 or len({r.session_id for r in rows}) < 2:
        raise ValueError("ml: insufficient training-only regime evidence")
    values = sorted(float(r.target) for r in rows if r.target is not None)

    def quantile(p: float) -> float:
        index = (len(values) - 1) * p
        low = int(index)
        return values[low] + (values[min(low + 1, len(values) - 1)] - values[low]) * (index - low)

    return RegimeThresholds(horizon, quantile(1 / 3), quantile(2 / 3), train.fingerprint)


def expanding_backtests(
    rows: tuple[MLRow, ...], definitions: tuple[SplitDefinition, ...]
) -> tuple[SplitResult, ...]:
    if not definitions or any(d.train_start != definitions[0].train_start for d in definitions):
        raise ValueError("ml: expanding folds require a fixed training start")
    for previous, current in zip(definitions, definitions[1:], strict=False):
        if (
            current.train_end <= previous.train_end
            or current.validation_end + timedelta(minutes=current.embargo_minutes)
            < previous.test_end
        ):
            raise ValueError("ml: folds do not expand or holdout periods overlap")
    return tuple(chronological_split(rows, d) for d in definitions)
