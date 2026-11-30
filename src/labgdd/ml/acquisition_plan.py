"""Executable offline acquisition inventory; no credentials, transport, writer or approval."""

import hashlib
import json
import tomllib
from dataclasses import asdict, dataclass, fields
from datetime import date, datetime
from pathlib import Path
from typing import cast

from labgdd.adapters.bronze import sha256
from labgdd.adapters.calendar import xnys_snapshot
from labgdd.config import load_settings
from labgdd.historical_config import HistoricalRequest
from labgdd.ml.research_protocol import HistoricalStudyProposal, load_study_proposal
from labgdd.ml.volatility import utc
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.expected_series import generate_xnys_expected_series
from labgdd.processing.sector_execution import _digest
from labgdd.research.universe import ResearchMembership, ResearchUniverse, validate_memberships
from labgdd.sector_policy import _sha

PLAN_VERSION = "ml-acquisition-plan-v1"
MAX_RESOURCE_INTEGER = 2**63 - 1
BLOCKERS = (
    "acquisition_execution_not_authorized",
    "expanded_membership_not_approved",
    "provider_entitlement_rate_limits_licensing_costs_unverified",
    "calendar_entity_listing_applicability_unverified",
    "corporate_action_revision_review_required",
    "historical_backfill_cannot_prove_original_receipts",
    "empirical_decision_clock_not_selected",
    "scientific_adequacy_and_inference_not_approved",
    "independent_preregistration_holdout_custody_missing",
    "downstream_multisession_integration_requires_review",
    "disk_permissions_capacity_and_runtime_byte_enforcement_unverified",
)


@dataclass(frozen=True, slots=True)
class ExpandedScope:
    universe: ResearchUniverse
    entity_references: tuple[tuple[str, str], ...]
    definition_sha256: str

    def __post_init__(self) -> None:
        u = self.universe
        if (
            type(u) is not ResearchUniverse
            or type(u.memberships) is not tuple
            or u.contract_version != "1.0.0"
            or type(u.universe_version) is not str
            or not u.universe_version.startswith("study-cohort-expanded-proposed-")
            or u.membership_version != u.universe_version
            or any(
                type(m) is not ResearchMembership
                or type(m.exclusions) is not tuple
                or type(m.limitations) is not tuple
                or m.membership_version != u.membership_version
                for m in u.memberships
            )
        ):
            raise ValueError("acquisition plan: immutable distinct proposed scope required")
        validate_memberships(self.universe.memberships)
        ms = self.universe.memberships
        if (
            not _sha(self.definition_sha256)
            or len(ms) != 30
            or len({m.symbol for m in ms}) != 30
            or len({m.sector for m in ms}) != 6
            or type(self.entity_references) is not tuple
            or self.entity_references
            != tuple(sorted((m.symbol, "unresolved:" + m.symbol) for m in ms))
            or any(
                (
                    m.evidence_status,
                    m.historical_listing_status,
                    m.entity_identity_status,
                    m.sector_classification_status,
                )
                != (
                    "declared_research_assumption",
                    "unverified",
                    "unverified",
                    "project_defined_unverified",
                )
                for m in ms
            )
        ):
            raise ValueError("acquisition plan: invalid unapproved scope")

    @property
    def status(self) -> str:
        return "proposed_not_approved"

    @property
    def fingerprint(self) -> str:
        return _digest(("ml-expanded-research-scope-v1", asdict(self), self.status))

    def membership_inventory(self) -> tuple[dict[str, object], ...]:
        return tuple(
            {
                **asdict(m),
                "entity_reference": "unresolved:" + m.symbol,
                "historical_entity_id": None,
                "status": self.status,
                "membership_id": _digest((self.fingerprint, asdict(m), "unresolved:" + m.symbol)),
            }
            for m in self.universe.memberships
        )


def load_expanded_scope(path: Path, study: HistoricalStudyProposal) -> ExpandedScope:
    raw = path.read_bytes()
    d = tomllib.loads(raw.decode("utf-8"))
    if (
        set(d)
        != {
            "schema_version",
            "status",
            "version",
            "valid_from",
            "valid_to",
            "classification_source",
            "limitations",
            "members",
        }
        or d["schema_version"] != "ml-expanded-research-scope-v1"
        or d["status"] != "proposed_not_approved"
        or type(d["version"]) is not str
        or not d["version"].strip()
        or type(d["classification_source"]) is not str
        or not d["classification_source"].strip()
        or type(d["limitations"]) is not list
        or not d["limitations"]
        or any(type(v) is not str or not v.strip() for v in d["limitations"])
        or type(d["members"]) is not list
    ):
        raise ValueError("acquisition plan: malformed proposed scope")
    start, end = (datetime.fromisoformat(d[k]) for k in ("valid_from", "valid_to"))
    if not utc(start) or not utc(end):
        raise ValueError("acquisition plan: UTC scope required")
    memberships = []
    entities = []
    for r in d["members"]:
        if (
            not isinstance(r, dict)
            or set(r) != {"symbol", "sector", "entity_reference"}
            or r["entity_reference"] != "unresolved:" + r["symbol"]
        ):
            raise ValueError("acquisition plan: entity assertions are unverified only")
        memberships.append(
            ResearchMembership(
                r["symbol"],
                r["sector"],
                d["version"],
                start,
                end,
                "proposed_fixed_research_classification_not_verified_history",
                d["classification_source"],
                "declared_research_assumption",
                "unverified",
                "unverified",
                "project_defined_unverified",
                ("extended_hours", "symbols_outside_cohort"),
                tuple(d["limitations"]),
            )
        )
        entities.append((r["symbol"], r["entity_reference"]))
    expected = {(symbol, sector) for sector, symbols in study.population for symbol in symbols}
    if {(m.symbol, m.sector) for m in memberships} != expected:
        raise ValueError("acquisition plan: original population changed")
    scope = ExpandedScope(
        ResearchUniverse(
            "1.0.0", d["version"], d["version"], tuple(sorted(memberships, key=lambda m: m.symbol))
        ),
        tuple(sorted(entities)),
        hashlib.sha256(raw).hexdigest(),
    )
    cal = xnys_snapshot(
        date.fromisoformat(study.sessions[0][0]), date.fromisoformat(study.sessions[-1][0])
    )
    expected_plan = generate_xnys_expected_series(
        scope.universe, cal, tuple(r[0] for r in study.sessions)
    )
    if (
        len(expected_plan.rows) != len(study.sessions) * 30
        or any(r.session_membership_status != "full_session" for r in expected_plan.rows)
        or path.read_bytes() != raw
    ):
        raise ValueError("acquisition plan: incomplete proposed membership coverage")
    return scope


@dataclass(frozen=True, slots=True)
class ResourceLimits:
    max_logical_requests: int
    max_http_attempts: int
    max_symbol_minutes: int
    max_estimated_total_bytes: int
    max_response_budget_bytes: int
    max_capture_working_budget_bytes: int
    raw_bytes_per_slot_min: int
    raw_bytes_per_slot_max: int
    working_multiplier: int

    def __post_init__(self) -> None:
        if (
            any(
                type(getattr(self, f.name)) is not int
                or not 0 < getattr(self, f.name) <= MAX_RESOURCE_INTEGER
                for f in fields(self)
            )
            or self.raw_bytes_per_slot_max < self.raw_bytes_per_slot_min
            or self.working_multiplier < 2
        ):
            raise ValueError("acquisition plan: invalid explicit resource limits")


def load_resource_limits(path: Path) -> ResourceLimits:
    d = tomllib.loads(path.read_text(encoding="utf-8"))
    if (
        set(d) != {f.name for f in fields(ResourceLimits)} | {"schema_version", "status"}
        or d.pop("schema_version", None) != "ml-acquisition-resources-v1"
        or d.pop("status", None) != "proposed_not_authorized"
    ):
        raise ValueError("acquisition plan: malformed resource configuration")
    return ResourceLimits(**cast(dict[str, int], d))


@dataclass(frozen=True, slots=True)
class PlannedRequest:
    session_id: str
    request: HistoricalRequest
    scope_sha256: str
    study_sha256: str
    calendar_sha256: str

    def __post_init__(self) -> None:
        r = self.request
        if (
            not all(_sha(v) for v in (self.scope_sha256, self.study_sha256, self.calendar_sha256))
            or r.symbols != tuple(sorted(set(r.symbols)))
            or len(r.symbols) != 30
            or self.session_id != r.start.date().isoformat()
            or r.end.date() != r.start.date()
            or r.symbol_asof != r.start.date()
            or r.max_pages > 5
            or r.max_attempts > 3
        ):
            raise ValueError("acquisition plan: invalid request unit")

    @property
    def request_id(self) -> str:
        return _digest(
            (
                PLAN_VERSION,
                self.session_id,
                asdict(self.request),
                self.scope_sha256,
                self.study_sha256,
                self.calendar_sha256,
            )
        )

    @property
    def expected_slots(self) -> int:
        return int((self.request.end - self.request.start).total_seconds() / 60) * len(
            self.request.symbols
        )

    @property
    def session_calendar_sha256(self) -> str:
        return _digest(
            [
                {
                    "session": self.session_id,
                    "open": self.request.start.isoformat(),
                    "close": self.request.end.isoformat(),
                }
            ]
        )

    def document(self) -> dict[str, object]:
        return {
            "session_schedule_sha256": self.session_calendar_sha256,
            "request_id": self.request_id,
            "session": self.session_id,
            "parameters": self.request.parameters(),
            "project_start_inclusive": self.request.start,
            "project_end_exclusive": self.request.end,
            "symbols": self.request.symbols,
            "expected_slots": self.expected_slots,
            "max_pages": self.request.max_pages,
            "max_attempts_per_page": self.request.max_attempts,
            "timeout_seconds": self.request.timeout_seconds,
            "dataset_version": self.request.dataset_version,
            "acquisition_id": None,
            "expected_output": "bronze/dataset="
            + self.request.dataset_version
            + "/acquisition=<new-explicit-UUID>",
            "status": "planned_not_authorized",
            "revision_order": "unproven",
        }


@dataclass(frozen=True, slots=True)
class AcquisitionPlan:
    study: HistoricalStudyProposal
    scope: ExpandedScope
    limits: ResourceLimits
    requests: tuple[PlannedRequest, ...]
    resource_configuration_sha256: str
    experiment_json: str
    experiment_sha256: str

    def __post_init__(self) -> None:
        symbols = tuple(sorted(s for _, ss in self.study.population for s in ss))
        if (
            type(self.requests) is not tuple
            or len(self.requests) != len(self.study.sessions)
            or not _sha(self.resource_configuration_sha256)
            or not _sha(self.experiment_sha256)
            or self.experiment_json
            != validate_experiment(json.loads(self.experiment_json), self.study)
            or len({r.request_id for r in self.requests}) != len(self.requests)
        ):
            raise ValueError("acquisition plan: duplicate/missing requests")
        expected_population = {
            (symbol, sector) for sector, ss in self.study.population for symbol in ss
        }
        if {
            (m.symbol, m.sector) for m in self.scope.universe.memberships
        } != expected_population or any(
            m.valid_from > datetime.fromisoformat(self.study.sessions[0][1])
            or m.valid_to < datetime.fromisoformat(self.study.sessions[-1][2])
            for m in self.scope.universe.memberships
        ):
            raise ValueError("acquisition plan: proposed scope does not cover the study")
        spec = json.loads(self.study.definition_json)
        for unit, session in zip(self.requests, self.study.sessions, strict=True):
            r = unit.request
            if (
                r.dataset_version
                != "mlhist-" + session[0].replace("-", "") + "-" + self.scope.fingerprint[:12]
                or unit.session_id != session[0]
                or r.symbols != symbols
                or r.start != datetime.fromisoformat(session[1])
                or r.end != datetime.fromisoformat(session[2])
                or (r.feed, r.timeframe, r.adjustment) != ("iex", "1Min", "raw")
                or unit.scope_sha256 != self.scope.fingerprint
                or unit.study_sha256 != self.study.fingerprint
                or unit.calendar_sha256 != spec["schedule_sha256"]
                or (r.max_pages, r.max_attempts, r.timeout_seconds)
                != (
                    spec["max_pages_per_session"],
                    spec["max_attempts_per_page"],
                    spec["timeout_seconds"],
                )
            ):
                raise ValueError("acquisition plan: substituted request inventory")
        e = self.estimates()
        ceilings = (
            (len(self.requests), self.limits.max_logical_requests),
            (int(e["maximum_http_attempts"]), self.limits.max_http_attempts),
            (self.study.proposed_symbol_minutes, self.limits.max_symbol_minutes),
            (int(e["estimated_total_bytes_upper"]), self.limits.max_estimated_total_bytes),
            (int(e["response_payload_budget_bytes"]), self.limits.max_response_budget_bytes),
            (
                int(e["response_capture_working_budget_assumed"]),
                self.limits.max_capture_working_budget_bytes,
            ),
        )
        if any(value > MAX_RESOURCE_INTEGER or value > ceiling for value, ceiling in ceilings):
            raise ValueError("acquisition plan: resource ceiling exceeded")

    @property
    def execution_authorized(self) -> bool:
        return False

    def estimates(self) -> dict[str, int | str]:
        n = self.study.proposed_symbol_minutes
        pages = sum(r.request.max_pages for r in self.requests)
        nominal_pages = sum((r.expected_slots + 9999) // 10000 for r in self.requests)
        return {
            "logical_requests": len(self.requests),
            "maximum_pages": pages,
            "maximum_http_attempts": sum(
                r.request.max_pages * r.request.max_attempts for r in self.requests
            ),
            "nominal_full_grid_pages": nominal_pages,
            "expected_symbol_minutes": n,
            "raw_bytes_lower_assumed": n * self.limits.raw_bytes_per_slot_min,
            "raw_bytes_upper_assumed": n * self.limits.raw_bytes_per_slot_max,
            "estimated_total_bytes_upper": n
            * self.limits.raw_bytes_per_slot_max
            * self.limits.working_multiplier,
            "response_payload_budget_bytes": pages * 16 * 1024 * 1024,
            "response_capture_working_budget_assumed": pages
            * 16
            * 1024
            * 1024
            * self.limits.working_multiplier,
            "maximum_retry_sleep_seconds": sum(
                r.request.max_pages * (r.request.max_attempts - 1) * 30 for r in self.requests
            ),
            "summed_socket_timeout_allowances_seconds": sum(
                r.request.max_pages * r.request.max_attempts * int(r.request.timeout_seconds)
                for r in self.requests
            ),
            "bronze_terminal_manifests_per_attempt_inventory": len(self.requests),
            "bronze_response_and_observation_files_max": 2 * pages,
            "bronze_response_and_observation_files_nominal": 2 * nominal_pages,
            "bronze_total_files_nominal": 2 * nominal_pages + 3 * len(self.requests),
            "bronze_total_files_max": 2 * pages + 3 * len(self.requests),
            "logical_session_partitions": len(self.requests),
            "additional_reacquisition_attempts_authorized": 0,
            "spark_assumption": "session_bounded_native_local2_no_driver_financial_collection",
            "provider_price_and_rate_limits": "unverified_not_a_quote",
        }

    def document(self) -> dict[str, object]:
        return {
            "schema_version": PLAN_VERSION,
            "status": "proposed_not_authorized",
            "execution_authorized": False,
            "study_fingerprint": self.study.fingerprint,
            "source_sha256": self.study.processing_source_sha256,
            "scope_sha256": self.scope.fingerprint,
            "resource_configuration_sha256": self.resource_configuration_sha256,
            "resource_limits": asdict(self.limits),
            "memberships": self.scope.membership_inventory(),
            "requests": tuple(r.document() for r in self.requests),
            "estimates": self.estimates(),
            "blockers": BLOCKERS,
            "existing_approved_membership_pairs": (
                self.study.current_declared_membership_symbol_sessions
            ),
            "proposed_membership_pairs": 30 * len(self.study.sessions),
            "strict_historical_pit_ready": False,
            "retrospective_mode": "counterfactual_availability_only_no_original_receipt_claim",
            "prospective_mode": "independent_original_capture_and_clock_verification_required",
            "experiment": json.loads(self.experiment_json),
            "experiment_definition_sha256": self.experiment_sha256,
        }

    @property
    def fingerprint(self) -> str:
        return _digest(self.document())


def build_acquisition_plan(
    study_path: Path,
    scope_path: Path,
    resources_path: Path,
    *,
    settings_path: Path,
    research_reference: Path,
    experiment_path: Path,
) -> AcquisitionPlan:
    before = tuple(
        sha256(p)
        for p in (
            study_path,
            scope_path,
            resources_path,
            settings_path,
            research_reference,
            experiment_path,
        )
    )
    study = load_study_proposal(
        study_path, settings_path=settings_path, research_reference=research_reference
    )
    scope = load_expanded_scope(scope_path, study)
    limits = load_resource_limits(resources_path)
    spec = json.loads(study.definition_json)
    symbols = tuple(sorted(s for _, ss in study.population for s in ss))
    units = tuple(
        PlannedRequest(
            label,
            HistoricalRequest(
                "mlhist-" + label.replace("-", "") + "-" + scope.fingerprint[:12],
                symbols,
                datetime.fromisoformat(opening),
                datetime.fromisoformat(closing),
                date.fromisoformat(label),
                timeout_seconds=spec["timeout_seconds"],
                max_attempts=spec["max_attempts_per_page"],
                max_pages=spec["max_pages_per_session"],
            ),
            scope.fingerprint,
            study.fingerprint,
            spec["schedule_sha256"],
        )
        for label, opening, closing, _ in study.sessions
    )
    experiment = tomllib.loads(experiment_path.read_text(encoding="utf-8"))
    result = AcquisitionPlan(
        study, scope, limits, units, before[2], validate_experiment(experiment, study), before[5]
    )
    settings = load_settings(settings_path)
    for u in result.requests:
        u.request.validate_universe(settings)
    if (
        before
        != tuple(
            sha256(p)
            for p in (
                study_path,
                scope_path,
                resources_path,
                settings_path,
                research_reference,
                experiment_path,
            )
        )
        or study.processing_source_sha256 != _source_sha256()
    ):
        raise ValueError("acquisition plan: changed input or executing source")
    return result


def validate_experiment(d: dict[str, object], study: HistoricalStudyProposal) -> str:
    """Validate a reviewable proposal, never registration, training permission or power."""
    from labgdd.sector_policy import _canonical

    fixed: dict[str, object] = {
        "schema_version": "ml-experiment-preregistration-proposal-v1",
        "status": "proposed_not_registered",
        "research_mode": "retrospective_counterfactual",
        "decision_policy": "unselected_requires_empirical_evidence_and_review",
        "strict_pit_ready": False,
        "models": ["persistence", "training_mean", "intraday_har_ols"],
        "horizons": [5, 15, 30, 60],
        "primary": "paired_MAE_HAR_minus_persistence_negative_favors_HAR",
        "secondary": ["RMSE", "training_mean", "coverage_attrition", "per_symbol_session_horizon"],
        "common_samples": "same_eligible_symbol_session_origin_horizon_target_and_label_vintage",
        "selection": "development_validation_MAE_only_no_holdout_selection",
        "preprocessing": "training_only_per_fold_no_implicit_validation_refit",
        "purge": "actual_target_end_by_partition_cutoff",
        "embargo": "at_least_60_plus_maximum_staleness_minutes_session_resets",
        "resampling": "proposed_joint_all_symbol_session_blocks_with_multisession_sensitivity",
        "block_length": "training_only_choice_pending_independent_review",
        "multiplicity": "proposed_Holm_FWER_0.05_four_primary_horizons",
        "adequacy": "prospective_power_precision_regime_coverage_not_established",
        "holdout": "one_use_after_frozen_selection_independent_custody_unassigned",
        "holdout_access_status": "unverified_no_access_ledger",
    }
    dates = {
        "train_start",
        "train_end",
        "validation_start",
        "validation_end",
        "test_start",
        "test_end",
    }
    spec = json.loads(study.definition_json)
    if (
        set(d) != set(fixed) | dates | {"folds"}
        or any(type(d[k]) is not type(v) or d[k] != v for k, v in fixed.items())
        or any(d[k] != spec[{"train_start": "start", "test_end": "end"}.get(k, k)] for k in dates)
    ):
        raise ValueError("experiment proposal: invalid or relaxed scientific contract")
    folds = d["folds"]
    if type(folds) is not list or not folds:
        raise ValueError("experiment proposal: explicit development folds required")
    previous_end = str(d["train_start"])
    previous_train = previous_end
    sessions = {r[0] for r in study.sessions}
    for f in folds:
        if (
            not isinstance(f, dict)
            or set(f) != {"train_end", "evaluation_start", "evaluation_end"}
            or any(type(v) is not str or v not in sessions for v in f.values())
            or not previous_train
            < f["train_end"]
            < f["evaluation_start"]
            <= f["evaluation_end"]
            < d["test_start"]
            or f["evaluation_start"] <= previous_end
        ):
            raise ValueError("experiment proposal: overlapping or held-out development fold")
        previous_train, previous_end = f["train_end"], f["evaluation_end"]
    return _canonical(d)
