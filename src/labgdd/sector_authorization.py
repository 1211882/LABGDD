"""Read-only authorization contracts; production trust and execution are denied."""

import json
from dataclasses import asdict, dataclass, replace
from datetime import date, datetime, timedelta
from typing import Literal, Protocol
from uuid import UUID

from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.sector_execution import (
    SectorExecutionPlan,
    SectorExecutionPreflight,
    _digest,
)
from labgdd.sector_policy import ROLES, PublicationSourceIdentity, _canonical, _sha

AUTHORIZATION_VERSION = "sector-execution-authorization-v1"
REVOCATION_VERSION = "sector-execution-revocation-v1"
ASSESSMENT_VERSION = "sector-execution-authorization-assessment-v1"
ACTION = "real_sector_candidate_staging"
DISABLED = "real_sector_execution_disabled"
USES = ("diagnostic_research", "eligible_sector_analytics")


def _utc(value: object) -> bool:
    return type(value) is datetime and value.utcoffset() == timedelta(0)


def _identity(value: object) -> bool:
    if type(value) is not str or not value or value != value.strip():
        return False
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeError:
        return False
    return not any(ord(c) < 32 or ord(c) == 127 for c in value)


def _strings(value: object) -> bool:
    return type(value) is tuple and all(_identity(v) and v == v.strip() for v in value)


@dataclass(frozen=True, slots=True)
class AuthorizationEvidence:
    """Parsed claims only. No approved/verified field or implicit clock/UUID generation."""

    authorization_id: UUID
    plan_sha256: str
    source: PublicationSourceIdentity
    policy_id: str
    policy_sha256: str
    intended_use: str
    research_universe_version: str
    research_reference_sha256: str
    expected_plan_sha256: str
    eligibility_policy: str
    sector_sessions: tuple[tuple[str, str], ...]
    action: str
    issuer_id: str
    approver_id: str
    approval_role: str
    requester_id: str
    owner_id: str
    issued_at: datetime
    expires_at: datetime
    evidence_source: str
    revocation_reference: str
    contract_version: str = AUTHORIZATION_VERSION

    def __post_init__(self) -> None:
        if (
            self.contract_version != AUTHORIZATION_VERSION
            or type(self.authorization_id) is not UUID
            or type(self.source) is not PublicationSourceIdentity
            or self.intended_use not in USES
            or self.policy_id != "sector-" + self.intended_use.replace("_", "-") + "-v1"
            or self.action != ACTION
            or self.approval_role not in ROLES
            or type(self.eligibility_policy) is not str
            or self.eligibility_policy
            not in {"declared_research", "verified_historical_applicability"}
            or not all(
                _sha(v)
                for v in (
                    self.plan_sha256,
                    self.policy_sha256,
                    self.research_reference_sha256,
                    self.expected_plan_sha256,
                )
            )
            or not all(
                _identity(v) and v == v.strip()
                for v in (
                    self.research_universe_version,
                    self.issuer_id,
                    self.approver_id,
                    self.requester_id,
                    self.owner_id,
                    self.evidence_source,
                    self.revocation_reference,
                )
            )
            or not _utc(self.issued_at)
            or not _utc(self.expires_at)
            or self.expires_at <= self.issued_at
            or type(self.sector_sessions) is not tuple
            or not self.sector_sessions
            or len(self.sector_sessions) > 1000
        ):
            raise ValueError("sector authorization: invalid claims")
        for item in self.sector_sessions:
            if (
                type(item) is not tuple
                or len(item) != 2
                or not all(_identity(v) and v == v.strip() for v in item)
                or date.fromisoformat(item[1]).isoformat() != item[1]
            ):
                raise ValueError("sector authorization: invalid sector/session scope")
        if self.sector_sessions != tuple(sorted(set(self.sector_sessions))):
            raise ValueError("sector authorization: duplicate or unordered scope")

    def canonical_json(self) -> str:
        return _canonical(asdict(self))

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


def parse_authorization(value: str) -> AuthorizationEvidence:
    """Reject extra/missing fields, duplicate keys and noncanonical wire representations."""

    def unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, item in pairs:
            if key in result:
                raise ValueError("sector authorization: duplicate JSON key")
            result[key] = item
        return result

    if type(value) is not str:
        raise ValueError("sector authorization: canonical text required")
    try:
        d = json.loads(value, object_pairs_hook=unique)
        source = d["source"]
        d["source"] = PublicationSourceIdentity(
            source["dataset_version"], UUID(source["run_id"]), source["manifest_sha256"]
        )
        if set(source) != {"dataset_version", "run_id", "manifest_sha256"}:
            raise ValueError("invalid source fields")
        d["authorization_id"] = UUID(d["authorization_id"])
        d["issued_at"] = datetime.fromisoformat(d["issued_at"])
        d["expires_at"] = datetime.fromisoformat(d["expires_at"])
        if not isinstance(d["sector_sessions"], list) or any(
            not isinstance(row, list) for row in d["sector_sessions"]
        ):
            raise ValueError("invalid scope rows")
        d["sector_sessions"] = tuple(tuple(row) for row in d["sector_sessions"])
        evidence = AuthorizationEvidence(**d)
        if evidence.canonical_json() != value:
            raise ValueError("noncanonical representation")
        return evidence
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError) as exc:
        raise ValueError("sector authorization: invalid or noncanonical evidence") from exc


@dataclass(frozen=True, slots=True)
class RevocationEvidence:
    authorization_id: UUID
    issuer_id: str
    revocation_reference: str
    status: str
    effective_at: datetime
    checked_at: datetime
    evidence_id: UUID
    evidence_source: str
    contract_version: str = REVOCATION_VERSION

    def __post_init__(self) -> None:
        if (
            self.contract_version != REVOCATION_VERSION
            or type(self.authorization_id) is not UUID
            or type(self.evidence_id) is not UUID
            or type(self.status) is not str
            or self.status not in {"active", "revoked"}
            or not all(
                _identity(v) and v == v.strip()
                for v in (self.issuer_id, self.revocation_reference, self.evidence_source)
            )
            or not _utc(self.effective_at)
            or not _utc(self.checked_at)
            or self.effective_at > self.checked_at
        ):
            raise ValueError("sector authorization: invalid revocation evidence")

    def canonical_json(self) -> str:
        return _canonical(asdict(self))

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


@dataclass(frozen=True, slots=True)
class IssuerProof:
    """Untrusted detached envelope. A signature string is not verification."""

    issuer_id: str
    key_id: str
    algorithm: str
    signature: str

    def __post_init__(self) -> None:
        if not all(_identity(v) for v in asdict(self).values()) or len(self.signature) > 16384:
            raise ValueError("sector authorization: invalid proof envelope")


def _proof_fingerprint(proof: IssuerProof | None, revocation_proof: IssuerProof | None) -> str:
    return _digest(
        {
            "claims": asdict(proof) if proof else None,
            "revocation": asdict(revocation_proof) if revocation_proof else None,
        }
    )


@dataclass(frozen=True, slots=True)
class AuthorizationPolicy:
    """Separate authorization policy, not a replacement for the publication policy."""

    max_revocation_age_seconds: int = 300
    separate_requester_approver: bool = True
    required_roles: tuple[str, ...] = ROLES
    contract_version: str = "sector-execution-authorization-policy-v1"

    def __post_init__(self) -> None:
        if (
            self.contract_version != "sector-execution-authorization-policy-v1"
            or type(self.max_revocation_age_seconds) is not int
            or not 0 < self.max_revocation_age_seconds <= 300
            or self.separate_requester_approver is not True
            or self.required_roles != ROLES
        ):
            raise ValueError("sector authorization: unsupported or weakened policy")

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


DEFAULT_POLICY = AuthorizationPolicy()


@dataclass(frozen=True, slots=True)
class AuthorityVerification:
    """Trusted adapter output, never accepted from public assessment callers.

    A future adapter must authenticate BOTH documents, organizational grants,
    requester/owner identities and unique-ID inventory from independently owned trust.
    """

    claims_sha256: str
    revocation_sha256: str | None
    verified_at: datetime
    provenance: str
    proof_sha256: str
    trust_configuration_sha256: str | None = None
    signature_valid: bool = False
    issuer_trusted: bool = False
    key_trusted: bool = False
    issuer_id: str | None = None
    signer_id: str | None = None
    requester_id: str | None = None
    owner_id: str | None = None
    roles: tuple[str, ...] = ()
    actions: tuple[str, ...] = ()
    intended_uses: tuple[str, ...] = ()
    research_references: tuple[str, ...] = ()
    revocation_authenticated: bool = False
    authorization_id_unique: bool = False
    trust_domain: str = "unconfigured"
    verification_status: str = "unconfigured"

    def __post_init__(self) -> None:
        if (
            not _sha(self.claims_sha256)
            or not _sha(self.proof_sha256)
            or type(self.trust_domain) is not str
            or self.trust_domain not in {"unconfigured", "synthetic_test"}
            or type(self.verification_status) is not str
            or self.verification_status not in {"unconfigured", "unavailable", "evaluated"}
            or (self.trust_domain == "synthetic_test") != (self.verification_status == "evaluated")
            or (
                self.trust_domain == "unconfigured"
                and (
                    any(
                        (
                            self.signature_valid,
                            self.issuer_trusted,
                            self.key_trusted,
                            self.revocation_authenticated,
                            self.authorization_id_unique,
                        )
                    )
                    or self.trust_configuration_sha256 is not None
                    or any(
                        v is not None
                        for v in (self.issuer_id, self.signer_id, self.requester_id, self.owner_id)
                    )
                    or any((self.roles, self.actions, self.intended_uses, self.research_references))
                )
            )
            or (self.revocation_authenticated and self.revocation_sha256 is None)
            or (self.revocation_sha256 is not None and not _sha(self.revocation_sha256))
            or not _utc(self.verified_at)
            or not _identity(self.provenance)
            or (
                self.trust_configuration_sha256 is not None
                and not _sha(self.trust_configuration_sha256)
            )
            or any(
                type(v) is not bool
                for v in (
                    self.signature_valid,
                    self.issuer_trusted,
                    self.key_trusted,
                    self.revocation_authenticated,
                    self.authorization_id_unique,
                )
            )
            or any(
                not _strings(v)
                for v in (self.roles, self.actions, self.intended_uses, self.research_references)
            )
            or any(
                v is not None and not _identity(v)
                for v in (self.issuer_id, self.signer_id, self.requester_id, self.owner_id)
            )
        ):
            raise ValueError("sector authorization: invalid verifier result")


class AuthorityVerifier(Protocol):
    """Internal trusted-adapter boundary; there is no configured production adapter."""

    def verify(
        self,
        claims: AuthorizationEvidence,
        proof: IssuerProof | None,
        revocation: RevocationEvidence | None,
        revocation_proof: IssuerProof | None,
        verification_at: datetime,
    ) -> AuthorityVerification: ...


class _UnavailableAuthority:
    def verify(
        self,
        claims: AuthorizationEvidence,
        proof: IssuerProof | None,
        revocation: RevocationEvidence | None,
        revocation_proof: IssuerProof | None,
        verification_at: datetime,
    ) -> AuthorityVerification:
        return AuthorityVerification(
            claims.fingerprint,
            revocation.fingerprint if revocation else None,
            verification_at,
            "production_trust_not_configured",
            _proof_fingerprint(proof, revocation_proof),
        )


@dataclass(frozen=True, slots=True)
class AuthorizationAssessment:
    plan: SectorExecutionPlan
    authorization: AuthorizationEvidence
    proof: IssuerProof | None
    revocation: RevocationEvidence | None
    revocation_proof: IssuerProof | None
    authorization_policy: AuthorizationPolicy
    source: PublicationSourceIdentity
    plan_sha256: str
    authorization_id: UUID
    authorization_sha256: str
    revocation_sha256: str | None
    proof_sha256: str
    authorization_policy_sha256: str
    policy_id: str
    policy_sha256: str
    intended_use: str
    approval_role: str
    verification_implementation_sha256: str
    verification_at: datetime
    verification: AuthorityVerification
    scope_compatible: bool
    role_verified: bool
    expiration_state: str
    revocation_state: str
    evidence_verified: bool
    outstanding_approvals: tuple[str, ...]
    blockers: tuple[str, ...]
    production_execution: Literal[False] = False
    contract_version: str = ASSESSMENT_VERSION

    def __post_init__(self) -> None:
        if (
            type(self.plan) is not SectorExecutionPlan
            or type(self.authorization) is not AuthorizationEvidence
            or type(self.authorization_policy) is not AuthorizationPolicy
            or type(self.verification) is not AuthorityVerification
            or (self.proof is not None and type(self.proof) is not IssuerProof)
            or (self.revocation is not None and type(self.revocation) is not RevocationEvidence)
            or (
                self.revocation_proof is not None and type(self.revocation_proof) is not IssuerProof
            )
            or self.contract_version != ASSESSMENT_VERSION
            or self.production_execution is not False
            or type(self.source) is not PublicationSourceIdentity
            or type(self.authorization_id) is not UUID
            or any(
                not _sha(v)
                for v in (
                    self.plan_sha256,
                    self.authorization_sha256,
                    self.proof_sha256,
                    self.authorization_policy_sha256,
                    self.policy_sha256,
                )
            )
            or (self.revocation_sha256 is not None and not _sha(self.revocation_sha256))
            or any(
                not _identity(v)
                for v in (
                    self.policy_id,
                    self.intended_use,
                    self.approval_role,
                    self.expiration_state,
                    self.revocation_state,
                )
            )
            or not _utc(self.verification_at)
            or not _sha(self.verification_implementation_sha256)
            or any(
                type(v) is not bool
                for v in (
                    self.scope_compatible,
                    self.role_verified,
                    self.evidence_verified,
                )
            )
            or not _strings(self.blockers)
            or not _strings(self.outstanding_approvals)
        ):
            raise ValueError("sector authorization: invalid assessment records")
        c, v = self.authorization, self.verification
        expected: dict[str, object] = {
            "source": self.plan.source,
            "plan_sha256": self.plan.fingerprint,
            "authorization_id": c.authorization_id,
            "authorization_sha256": c.fingerprint,
            "revocation_sha256": self.revocation.fingerprint if self.revocation else None,
            "proof_sha256": _proof_fingerprint(self.proof, self.revocation_proof),
            "authorization_policy_sha256": self.authorization_policy.fingerprint,
            "policy_id": c.policy_id,
            "policy_sha256": c.policy_sha256,
            "intended_use": c.intended_use,
            "approval_role": c.approval_role,
        }
        if (
            any(getattr(self, name) != value for name, value in expected.items())
            or v.claims_sha256 != c.fingerprint
            or v.revocation_sha256 != expected["revocation_sha256"]
            or v.proof_sha256 != expected["proof_sha256"]
            or v.verified_at != self.verification_at
            or (
                self.scope_compatible,
                self.role_verified,
                self.expiration_state,
                self.revocation_state,
                self.evidence_verified,
                self.outstanding_approvals,
                self.blockers,
            )
            != _decision(
                self.plan,
                c,
                self.proof,
                self.revocation,
                self.authorization_policy,
                v,
                self.verification_at,
                self.verification_implementation_sha256,
            )
        ):
            raise ValueError("sector authorization: assessment contradicts bound evidence")

    def canonical_json(self) -> str:
        return _canonical(asdict(self))

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


def sector_session_scope(plan: SectorExecutionPlan) -> tuple[tuple[str, str], ...]:
    d = json.loads(plan.expected_coverage_json)
    return tuple(sorted((row["sector"], row["session_id"]) for row in d["scope"]))


def _decision(
    plan: SectorExecutionPlan,
    claims: AuthorizationEvidence,
    proof: IssuerProof | None,
    revocation: RevocationEvidence | None,
    policy: AuthorizationPolicy,
    v: AuthorityVerification,
    verification_at: datetime,
    executing_source: str,
) -> tuple[bool, bool, str, str, bool, tuple[str, ...], tuple[str, ...]]:
    """One pure decision definition for producer and immutable result validation."""
    matches = all(
        (
            claims.source == plan.source,
            claims.plan_sha256 == plan.fingerprint,
            claims.policy_id == plan.policy_id,
            claims.policy_sha256 == plan.policy_sha256,
            claims.intended_use == plan.intended_use,
            claims.research_universe_version == plan.research_universe_version,
            claims.research_reference_sha256 == plan.research_reference_sha256,
            claims.expected_plan_sha256 == plan.expected_plan_sha256,
            claims.eligibility_policy == plan.eligibility_policy,
            claims.sector_sessions == sector_session_scope(plan),
        )
    )
    blockers: list[str] = []
    if plan.execution_source_sha256 != executing_source:
        blockers.append("stale_execution_source")
    if v.verification_status == "unavailable":
        blockers.append("authority_verifier_unavailable")
    if not matches:
        blockers.append("authorization_scope_mismatch")
    expiry = (
        "valid"
        if claims.issued_at <= verification_at < claims.expires_at
        else ("not_yet_valid" if verification_at < claims.issued_at else "expired")
    )
    if expiry != "valid":
        blockers.append("authorization_" + expiry)
    authenticated = (
        v.trust_domain == "synthetic_test"
        and v.verification_status == "evaluated"
        and proof is not None
        and proof.issuer_id == claims.issuer_id
        and v.signature_valid
        and v.issuer_trusted
        and v.key_trusted
        and v.trust_configuration_sha256 is not None
        and v.issuer_id == claims.issuer_id
    )
    if not authenticated:
        blockers.append("unverified_authority")
    identity = (
        v.signer_id == claims.approver_id
        and v.requester_id == claims.requester_id
        and v.owner_id == claims.owner_id
        and claims.requester_id != claims.approver_id
        and (
            claims.approval_role != "independent_scientific_review"
            or claims.owner_id != claims.approver_id
        )
        and (plan.designated_owner is None or plan.designated_owner == claims.owner_id)
    )
    role = (
        authenticated
        and identity
        and claims.approval_role in v.roles
        and claims.action in v.actions
        and claims.intended_use in v.intended_uses
        and claims.research_reference_sha256 in v.research_references
    )
    if not role:
        blockers.append("unverified_identity_role_or_grant")
    if not v.authorization_id_unique:
        blockers.append("authorization_id_not_independently_unique")
    rev_state = "missing"
    if revocation is not None:
        if (
            revocation.authorization_id != claims.authorization_id
            or revocation.issuer_id != claims.issuer_id
            or revocation.revocation_reference != claims.revocation_reference
        ):
            rev_state = "scope_mismatch"
        elif not authenticated or not v.revocation_authenticated:
            rev_state = "unverified"
        elif revocation.checked_at > verification_at:
            rev_state = "future"
        elif verification_at - revocation.checked_at > timedelta(
            seconds=policy.max_revocation_age_seconds
        ):
            rev_state = "stale"
        elif revocation.checked_at < claims.issued_at:
            rev_state = "predates_authorization"
        else:
            rev_state = revocation.status
    if rev_state != "active":
        blockers.append("revocation_" + rev_state)
    qualified = not blockers
    outstanding = tuple(
        r for r in policy.required_roles if not (qualified and r == claims.approval_role)
    )
    blockers.extend(("additional_approval_roles_required",) if outstanding else ())
    blockers.append(DISABLED)
    return matches, role, expiry, rev_state, qualified, outstanding, tuple(blockers)


def assess_execution_authorization(
    preflight: SectorExecutionPreflight,
    claims: AuthorizationEvidence,
    *,
    verification_at: datetime,
    proof: IssuerProof | None = None,
    revocation: RevocationEvidence | None = None,
    revocation_proof: IssuerProof | None = None,
    policy: AuthorizationPolicy = DEFAULT_POLICY,
) -> AuthorizationAssessment:
    """Production entry point: no injected verifier/configuration can enable trust."""
    return _assess_authorization(
        preflight,
        claims,
        verification_at=verification_at,
        proof=proof,
        revocation=revocation,
        revocation_proof=revocation_proof,
        policy=policy,
        verifier=_UnavailableAuthority(),
    )


def _assess_authorization(
    preflight: SectorExecutionPreflight,
    claims: AuthorizationEvidence,
    *,
    verification_at: datetime,
    verifier: AuthorityVerifier,
    proof: IssuerProof | None = None,
    revocation: RevocationEvidence | None = None,
    revocation_proof: IssuerProof | None = None,
    policy: AuthorizationPolicy = DEFAULT_POLICY,
) -> AuthorizationAssessment:
    """Pure internal evaluation. Test adapters are defined only under tests/."""
    if (
        type(preflight) is not SectorExecutionPreflight
        or type(claims) is not AuthorizationEvidence
        or type(policy) is not AuthorizationPolicy
        or not _utc(verification_at)
        or (proof is not None and type(proof) is not IssuerProof)
        or (revocation is not None and type(revocation) is not RevocationEvidence)
        or (revocation_proof is not None and type(revocation_proof) is not IssuerProof)
    ):
        raise ValueError("sector authorization: invalid assessment inputs")
    plan = preflight.plan
    # Reconstruct the frozen boundary to reject contradictory manual records.
    SectorExecutionPreflight(
        **{
            name: getattr(preflight, name)
            for name in (
                "plan",
                "readiness",
                "assessment",
                "authorization_blockers",
                "authorization_reference_sha256",
                "executable",
                "staging_eligible",
            )
        }
    )
    try:
        v = verifier.verify(claims, proof, revocation, revocation_proof, verification_at)
        if (
            type(v) is not AuthorityVerification
            or v.claims_sha256 != claims.fingerprint
            or v.revocation_sha256 != (revocation.fingerprint if revocation else None)
            or v.proof_sha256 != _proof_fingerprint(proof, revocation_proof)
            or v.verified_at != verification_at
        ):
            raise ValueError("unbound verifier output")
    except Exception:
        # Provider details are deliberately absent from both provenance and blockers.
        v = replace(
            _UnavailableAuthority().verify(
                claims,
                proof,
                revocation,
                revocation_proof,
                verification_at,
            ),
            verification_status="unavailable",
        )
    executing_source = _source_sha256()
    matches, role, expiry, rev_state, qualified, outstanding, blockers = _decision(
        plan,
        claims,
        proof,
        revocation,
        policy,
        v,
        verification_at,
        executing_source,
    )
    return AuthorizationAssessment(
        plan=plan,
        authorization=claims,
        proof=proof,
        revocation=revocation,
        revocation_proof=revocation_proof,
        authorization_policy=policy,
        source=plan.source,
        plan_sha256=plan.fingerprint,
        authorization_id=claims.authorization_id,
        authorization_sha256=claims.fingerprint,
        revocation_sha256=revocation.fingerprint if revocation else None,
        proof_sha256=_proof_fingerprint(proof, revocation_proof),
        authorization_policy_sha256=policy.fingerprint,
        policy_id=claims.policy_id,
        policy_sha256=claims.policy_sha256,
        intended_use=claims.intended_use,
        approval_role=claims.approval_role,
        verification_implementation_sha256=executing_source,
        verification_at=verification_at,
        verification=v,
        scope_compatible=matches,
        role_verified=role,
        expiration_state=expiry,
        revocation_state=rev_state,
        evidence_verified=qualified,
        outstanding_approvals=outstanding,
        blockers=blockers,
    )
