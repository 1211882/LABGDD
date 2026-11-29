"""Read-only execution planning. Real staging is deliberately unavailable."""

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, NoReturn
from uuid import UUID

from labgdd.adapters.bronze import sha256
from labgdd.adapters.gold import resolve_approved_gold
from labgdd.adapters.silver import resolve_approved_silver
from labgdd.analytics.sector import ELIGIBILITY_POLICIES
from labgdd.config import Settings
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.sector_readiness import SectorReadinessReport, preflight_real_sector_gold
from labgdd.sector_policy import (
    HistoricalApplicabilityEvidence,
    PolicyAssessment,
    PublicationPolicy,
    PublicationSourceIdentity,
    SnapshotCorrectionEvidence,
    _canonical,
    _sha,
    _text,
    evaluate_publication_policy,
)

if TYPE_CHECKING:
    from pyspark.sql import SparkSession

VERSION = "sector-publication-execution-plan-v1"
UNAVAILABLE = "independently_verifiable_authorization_unavailable"
SCOPE = ("real_sector_candidate_staging",)
IDENTITIES = ("sector-output-identity-v1", "sector-approved-input-v1", "sector-pair-identity-v1")
VALIDATION = (
    "fresh_gold_silver_authority_and_supersession",
    "manifest_inventory_sizes_and_sha256",
    "research_calendar_and_plan_fingerprints",
    "independent_evidence_bytes_and_reviewer_authority",
    "complete_expected_grid_and_pair_inventory",
    "financial_eligibility_nullability_and_reason_precedence",
    "independent_scalar_native_parity_abs_1e-12_rel_1e-10",
    "utc_microsecond_physical_schema_no_int96",
    "native_readback_logical_multiset_equality",
    "validated_artifact_inventory_bound_to_finalization",
    "fresh_authority_and_source_recheck_before_finalization",
    "independent_inspection_then_external_approval",
)
LIMITS = (
    "real_execution_disabled",
    "no_network_or_market_acquisition",
    "maximum_1000_reference_rows_and_256_mib_verified_returns",
    "trusted_code_registry_reference_and_staging_ownership",
    "local_shared_filesystem_and_same_filesystem_atomic_visibility_only",
    "no_power_loss_object_store_or_hostile_process_guarantee",
    "new_uuid_for_future_candidate_failed_ids_not_reusable",
    "no_registry_activation_or_automatic_latest_selection",
)


def _digest(value: object) -> str:
    return hashlib.sha256(_canonical(value).encode()).hexdigest()


@dataclass(frozen=True, slots=True)
class SectorExecutionRequest:
    source: PublicationSourceIdentity
    gold_registry: Path
    silver_registry: Path
    research_reference: Path
    policy: PublicationPolicy
    policy_sha256: str
    eligibility_policy: str = "declared_research"
    historical_evidence: tuple[HistoricalApplicabilityEvidence, ...] = ()
    correction_evidence: SnapshotCorrectionEvidence | None = None
    requested_claims: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if (
            type(self.source) is not PublicationSourceIdentity
            or type(self.policy) is not PublicationPolicy
            or self.policy_sha256 != self.policy.fingerprint
            or self.eligibility_policy not in ELIGIBILITY_POLICIES
            or type(self.historical_evidence) is not tuple
            or any(type(e) is not HistoricalApplicabilityEvidence for e in self.historical_evidence)
            or (
                self.correction_evidence is not None
                and type(self.correction_evidence) is not SnapshotCorrectionEvidence
            )
            or type(self.requested_claims) is not tuple
            or any(type(claim) is not str for claim in self.requested_claims)
            or any(
                not isinstance(p, Path)
                for p in (self.gold_registry, self.silver_registry, self.research_reference)
            )
        ):
            raise ValueError("sector execution: invalid request or policy fingerprint")


@dataclass(frozen=True, slots=True)
class SectorExecutionPlan:
    source: PublicationSourceIdentity
    upstream_silver: PublicationSourceIdentity
    policy_id: str
    policy_sha256: str
    intended_use: str
    readiness_report_sha256: str
    policy_assessment_sha256: str
    research_universe_version: str
    research_reference_sha256: str
    expected_plan_sha256: str
    input_processing_source_sha256: str
    input_configuration_sha256: str
    execution_source_sha256: str
    gold_registry_sha256: str
    silver_registry_sha256: str
    eligibility_policy: str
    expected_coverage_json: str
    supporting_evidence_json: str
    historical_evidence_sha256: tuple[str, ...]
    correction_evidence_sha256: str | None
    required_authorizations: tuple[str, ...]
    scientific_blockers: tuple[str, ...]
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    designated_owner: str | None = None
    contract_version: str = VERSION
    measurement_version: str = "2.0.0"
    sector_schema_version: str = "1.0.0"
    calculation_version: str = "sector-calculation-v1"
    population_policy_version: str = "sector-complete-population-v1"
    eligibility_policy_version: str = "sector-eligibility-policy-v1"
    output_identities: tuple[str, ...] = IDENTITIES
    required_validation: tuple[str, ...] = VALIDATION
    execution_limitations: tuple[str, ...] = LIMITS
    approval_scope: tuple[str, ...] = SCOPE
    executable: Literal[False] = False
    staging_eligible: Literal[False] = False

    def __post_init__(self) -> None:
        if (
            self.contract_version != VERSION
            or type(self.source) is not PublicationSourceIdentity
            or type(self.upstream_silver) is not PublicationSourceIdentity
            or self.policy_id != "sector-" + self.intended_use.replace("_", "-") + "-v1"
            or (self.designated_owner is not None and not _text(self.designated_owner))
            or self.executable is not False
            or self.staging_eligible is not False
            or UNAVAILABLE not in self.blockers
            or not self.required_authorizations
            or self.approval_scope != SCOPE
            or self.output_identities != IDENTITIES
            or self.required_validation != VALIDATION
            or self.execution_limitations != LIMITS
            or self.measurement_version != "2.0.0"
            or self.sector_schema_version != "1.0.0"
            or self.calculation_version != "sector-calculation-v1"
            or self.population_policy_version != "sector-complete-population-v1"
            or self.eligibility_policy_version != "sector-eligibility-policy-v1"
            or self.intended_use not in {"diagnostic_research", "eligible_sector_analytics"}
            or self.eligibility_policy not in ELIGIBILITY_POLICIES
            or not _text(self.research_universe_version)
            or any(
                not _sha(getattr(self, name))
                for name in (
                    "policy_sha256",
                    "readiness_report_sha256",
                    "policy_assessment_sha256",
                    "research_reference_sha256",
                    "expected_plan_sha256",
                    "input_processing_source_sha256",
                    "input_configuration_sha256",
                    "execution_source_sha256",
                    "gold_registry_sha256",
                    "silver_registry_sha256",
                )
            )
            or any(not _sha(v) for v in self.historical_evidence_sha256)
            or (
                self.correction_evidence_sha256 is not None
                and not _sha(self.correction_evidence_sha256)
            )
        ):
            raise ValueError("sector execution: invalid or executable plan is unsupported")
        if any(
            _canonical(json.loads(value)) != value
            for value in (self.expected_coverage_json, self.supporting_evidence_json)
        ):
            raise ValueError("sector execution: noncanonical expected coverage")
        refs = json.loads(self.supporting_evidence_json)
        if (
            not isinstance(refs, dict)
            or set(refs) != {"historical", "correction"}
            or not isinstance(refs["historical"], list)
            or any(not isinstance(record, dict) for record in refs["historical"])
            or tuple(sorted(_digest(record) for record in refs["historical"]))
            != self.historical_evidence_sha256
            or (refs["correction"] is not None and not isinstance(refs["correction"], dict))
            or (_digest(refs["correction"]) if refs["correction"] is not None else None)
            != self.correction_evidence_sha256
        ):
            raise ValueError("sector execution: supporting references contradict fingerprints")

    def canonical_json(self) -> str:
        return _canonical(asdict(self))

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


@dataclass(frozen=True, slots=True)
class ExecutionAuthorizationEvidence:
    """Unverified reference for future review; never an execution capability."""

    source: PublicationSourceIdentity
    policy_sha256: str
    intended_use: str
    plan_sha256: str
    owner_reference: str
    reviewer_reference: str
    evidence_uri: str
    evidence_sha256: str
    approval_scope: tuple[str, ...] = SCOPE
    verification_status: str = "unverified"
    contract_version: str = "sector-execution-authorization-reference-v1"

    def __post_init__(self) -> None:
        if (
            type(self.source) is not PublicationSourceIdentity
            or self.contract_version != "sector-execution-authorization-reference-v1"
            or self.verification_status != "unverified"
            or self.approval_scope != SCOPE
            or self.intended_use not in {"diagnostic_research", "eligible_sector_analytics"}
            or not all(
                _text(v) for v in (self.owner_reference, self.reviewer_reference, self.evidence_uri)
            )
            or not all(
                _sha(v) for v in (self.policy_sha256, self.plan_sha256, self.evidence_sha256)
            )
            or self.owner_reference.strip() == self.reviewer_reference.strip()
        ):
            raise ValueError(
                "sector execution: invalid or falsely verified authorization reference"
            )


@dataclass(frozen=True, slots=True)
class SectorExecutionPreflight:
    plan: SectorExecutionPlan
    readiness: SectorReadinessReport
    assessment: PolicyAssessment
    authorization_blockers: tuple[str, ...]
    authorization_reference_sha256: str | None
    executable: Literal[False] = False
    staging_eligible: Literal[False] = False

    def __post_init__(self) -> None:
        if (
            type(self.plan) is not SectorExecutionPlan
            or type(self.readiness) is not SectorReadinessReport
            or type(self.assessment) is not PolicyAssessment
            or self.executable is not False
            or self.staging_eligible is not False
            or UNAVAILABLE not in self.authorization_blockers
            or self.plan.readiness_report_sha256 != _digest(asdict(self.readiness))
            or self.plan.policy_assessment_sha256 != _digest(asdict(self.assessment))
        ):
            raise ValueError("sector execution: contradictory preflight or execution permission")
        expected_authorization = (
            "execution_authorization_missing"
            if self.authorization_reference_sha256 is None
            else "execution_authorization_unverified",
            UNAVAILABLE,
        )
        if self.authorization_blockers != expected_authorization or (
            self.authorization_reference_sha256 is not None
            and not _sha(self.authorization_reference_sha256)
        ):
            raise ValueError("sector execution: authorization reference state contradicts digest")
        _validate_preflight_binding(self)


def _coverage_json(evidence: dict[str, Any]) -> str:
    return _canonical(
        {
            key: evidence[key]
            for key in (
                "scope",
                "coverage",
                "session_bounds",
                "expected_slots",
                "observed_slots",
                "outside_acquisition_slots",
                "requested_missing_slots",
            )
        }
    )


def _validate_preflight_binding(result: SectorExecutionPreflight) -> None:
    """Reject contradictory records; this does not authenticate manually built claims."""
    p, r, a = result.plan, result.readiness, result.assessment
    d = r.evidence()
    m = d["input_metadata"]
    source = PublicationSourceIdentity(r.dataset_version, UUID(r.run_id), r.manifest_sha256)
    policy = PublicationPolicy(p.intended_use, designated_owner=p.designated_owner)
    expected: dict[str, object] = {
        "source": source,
        "upstream_silver": PublicationSourceIdentity(
            m["silver_dataset_version"], UUID(m["silver_run_id"]), m["silver_manifest_sha256"]
        ),
        "policy_id": a.policy_id,
        "policy_sha256": a.policy_sha256,
        "intended_use": a.intended_use,
        "readiness_report_sha256": a.readiness_report_sha256,
        "research_universe_version": m["research_universe_version"],
        "research_reference_sha256": m["research_reference_sha256"],
        "expected_plan_sha256": m["approved_expected_plan_sha256"],
        "input_processing_source_sha256": m["processing_source_sha256"],
        "input_configuration_sha256": m["configuration_sha256"],
        "execution_source_sha256": d["processing_source_sha256"],
        "eligibility_policy": d["eligibility_policy"],
        "expected_coverage_json": _coverage_json(d),
        "historical_evidence_sha256": a.historical_attestation_sha256,
        "correction_evidence_sha256": a.correction_attestation_sha256,
        "required_authorizations": a.missing_approval_requirements,
        "scientific_blockers": tuple(
            b for b in r.blockers if b != "blocked_unsupported_publication_policy"
        ),
        "blockers": (*a.blocking_reasons, UNAVAILABLE),
        "warnings": a.evidence_limitations,
    }
    if (
        any(getattr(p, field) != value for field, value in expected.items())
        or policy.fingerprint != p.policy_sha256
        or p.execution_source_sha256 != a.evaluation_source_sha256
        or (a.input_dataset, a.input_run, a.input_manifest_sha256)
        != (source.dataset_version, str(source.run_id), source.manifest_sha256)
    ):
        raise ValueError("sector execution: plan contradicts readiness or policy assessment")


def _build_plan(
    request: SectorExecutionRequest,
    readiness: SectorReadinessReport,
    assessment: PolicyAssessment,
    gold_registry_sha256: str,
    silver_registry_sha256: str,
) -> SectorExecutionPlan:
    d = readiness.evidence()
    m = d["input_metadata"]
    if d["eligibility_policy"] != request.eligibility_policy:
        raise ValueError("sector execution: readiness eligibility policy mismatch")
    return SectorExecutionPlan(
        source=request.source,
        upstream_silver=PublicationSourceIdentity(
            m["silver_dataset_version"], UUID(m["silver_run_id"]), m["silver_manifest_sha256"]
        ),
        policy_id=assessment.policy_id,
        policy_sha256=assessment.policy_sha256,
        intended_use=request.policy.intended_use,
        readiness_report_sha256=assessment.readiness_report_sha256,
        policy_assessment_sha256=_digest(asdict(assessment)),
        research_universe_version=m["research_universe_version"],
        research_reference_sha256=m["research_reference_sha256"],
        expected_plan_sha256=m["approved_expected_plan_sha256"],
        input_processing_source_sha256=m["processing_source_sha256"],
        input_configuration_sha256=m["configuration_sha256"],
        execution_source_sha256=d["processing_source_sha256"],
        gold_registry_sha256=gold_registry_sha256,
        silver_registry_sha256=silver_registry_sha256,
        eligibility_policy=request.eligibility_policy,
        expected_coverage_json=_coverage_json(d),
        supporting_evidence_json=_canonical(
            {
                "historical": sorted(
                    (asdict(e) for e in request.historical_evidence),
                    key=lambda e: (e["sector"], e["session_id"], e["symbol"]),
                ),
                "correction": asdict(request.correction_evidence)
                if request.correction_evidence is not None
                else None,
            }
        ),
        historical_evidence_sha256=assessment.historical_attestation_sha256,
        correction_evidence_sha256=assessment.correction_attestation_sha256,
        required_authorizations=assessment.missing_approval_requirements,
        scientific_blockers=tuple(
            b for b in readiness.blockers if b != "blocked_unsupported_publication_policy"
        ),
        blockers=(*assessment.blocking_reasons, UNAVAILABLE),
        warnings=assessment.evidence_limitations,
        designated_owner=request.policy.designated_owner,
    )


def _authorization_blockers(
    plan: SectorExecutionPlan,
    evidence: ExecutionAuthorizationEvidence | None,
) -> tuple[str, ...]:
    if evidence is None:
        return ("execution_authorization_missing", UNAVAILABLE)
    if type(evidence) is not ExecutionAuthorizationEvidence or (
        evidence.source,
        evidence.policy_sha256,
        evidence.intended_use,
        evidence.plan_sha256,
        evidence.approval_scope,
    ) != (
        plan.source,
        plan.policy_sha256,
        plan.intended_use,
        plan.fingerprint,
        plan.approval_scope,
    ):
        raise ValueError("sector execution: authorization replay or plan/scope mismatch")
    if plan.designated_owner is not None and evidence.owner_reference != plan.designated_owner:
        raise ValueError("sector execution: authorization owner contradicts policy")
    return ("execution_authorization_unverified", UNAVAILABLE)


def preflight_sector_execution(
    spark: "SparkSession",
    settings: Settings,
    request: SectorExecutionRequest,
    *,
    expected_plan_sha256: str | None = None,
    authorization_evidence: ExecutionAuthorizationEvidence | None = None,
) -> SectorExecutionPreflight:
    """Fresh file-owning preflight; no caller-supplied report or frame is accepted."""
    if type(request) is not SectorExecutionRequest:
        raise ValueError("sector execution: explicit validated request required")
    before = _source_sha256()
    paths = (request.gold_registry, request.silver_registry, request.research_reference)
    initial = tuple(sha256(path) for path in paths)
    readiness = preflight_real_sector_gold(
        spark,
        settings,
        registry=request.gold_registry,
        silver_registry=request.silver_registry,
        research_reference=request.research_reference,
        dataset_version=request.source.dataset_version,
        run_id=request.source.run_id,
        manifest_sha256=request.source.manifest_sha256,
        eligibility_policy=request.eligibility_policy,
    )
    assessment = evaluate_publication_policy(
        readiness,
        request.policy,
        policy_sha256=request.policy_sha256,
        expected_source=request.source,
        historical_evidence=request.historical_evidence,
        correction_evidence=request.correction_evidence,
        requested_claims=request.requested_claims,
    )
    plan = _build_plan(request, readiness, assessment, initial[0], initial[1])
    if expected_plan_sha256 is not None and expected_plan_sha256 != plan.fingerprint:
        raise ValueError("sector execution: stale or mismatched execution plan")
    blockers = _authorization_blockers(plan, authorization_evidence)
    gold = resolve_approved_gold(
        request.gold_registry,
        settings.data_root,
        request.source.dataset_version,
        request.source.run_id,
    )
    silver = resolve_approved_silver(
        request.silver_registry,
        settings.data_root,
        plan.upstream_silver.dataset_version,
        plan.upstream_silver.run_id,
    )
    if (
        gold.manifest_sha256 != request.source.manifest_sha256
        or silver.manifest_sha256 != plan.upstream_silver.manifest_sha256
        or initial != tuple(sha256(path) for path in paths)
        or initial[2] != plan.research_reference_sha256
        or before != _source_sha256()
        or before != plan.execution_source_sha256
        or before != assessment.evaluation_source_sha256
    ):
        raise ValueError("sector execution: authority, research or source changed during preflight")
    return SectorExecutionPreflight(
        plan,
        readiness,
        assessment,
        blockers,
        _digest(asdict(authorization_evidence)) if authorization_evidence is not None else None,
    )


def require_real_staging(
    preflight: SectorExecutionPreflight, expected_plan_sha256: str
) -> NoReturn:
    """Never creates paths or calls a writer, even for matching self-reported approval."""
    if (
        type(preflight) is not SectorExecutionPreflight
        or expected_plan_sha256 != preflight.plan.fingerprint
    ):
        raise ValueError("sector execution: preflight identity mismatch")
    raise PermissionError(
        "sector execution: real staging disabled; independent authorization unavailable"
    )
