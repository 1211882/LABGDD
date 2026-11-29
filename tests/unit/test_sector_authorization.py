"""Invented authenticated issuer fixtures only; no production trust/key adapter."""

import hashlib
import hmac
import json
from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from labgdd import sector_authorization as auth
from labgdd.processing.sector_execution import SectorExecutionPreflight, require_real_staging
from labgdd.sector_policy import PublicationSourceIdentity
from tests.unit.test_sector_execution import fixture

AT = datetime(2026, 11, 29, 12, tzinfo=UTC)
# Public, deterministic, nonproduction MAC material. No real signing credential.
MATERIAL = b"public-synthetic-mac-fixture-not-production"


def claims_fixture() -> tuple[SectorExecutionPreflight, auth.AuthorizationEvidence]:
    _, readiness, assessment, plan = fixture()
    checked = SectorExecutionPreflight(
        plan,
        readiness,
        assessment,
        ("execution_authorization_missing", "independently_verifiable_authorization_unavailable"),
        None,
    )
    claims = auth.AuthorizationEvidence(
        UUID(int=101),
        plan.fingerprint,
        plan.source,
        plan.policy_id,
        plan.policy_sha256,
        plan.intended_use,
        plan.research_universe_version,
        plan.research_reference_sha256,
        plan.expected_plan_sha256,
        plan.eligibility_policy,
        auth.sector_session_scope(plan),
        auth.ACTION,
        "synthetic-issuer",
        "synthetic-reviewer",
        "independent_scientific_review",
        "synthetic-requester",
        "synthetic-owner",
        AT - timedelta(minutes=1),
        AT + timedelta(minutes=2),
        "urn:synthetic:authority",
        "urn:synthetic:revocation",
    )
    return checked, claims


def revoke(claims: auth.AuthorizationEvidence, **change: Any) -> auth.RevocationEvidence:
    return replace(
        auth.RevocationEvidence(
            claims.authorization_id,
            claims.issuer_id,
            claims.revocation_reference,
            "active",
            AT - timedelta(seconds=30),
            AT,
            UUID(int=102),
            "urn:synthetic:status",
        ),
        **change,
    )


def sign(evidence: auth.AuthorizationEvidence | auth.RevocationEvidence) -> auth.IssuerProof:
    value = hmac.new(MATERIAL, evidence.canonical_json().encode(), hashlib.sha256).hexdigest()
    return auth.IssuerProof("synthetic-issuer", "synthetic-key", "test-hmac-sha256", value)


class FixtureAuthority:
    """Test-only MAC verification plus independently configured fixture grants/inventory.

    Symmetric HMAC proves fixture byte authentication, not asymmetric signing or any
    real organizational identity. Never packaged or accepted by the public API.
    """

    def __init__(self, claims: auth.AuthorizationEvidence) -> None:
        self.inventory: dict[UUID, tuple[str, ...]] = {
            claims.authorization_id: (claims.fingerprint,)
        }
        self.actor = "synthetic-reviewer"
        self.roles: tuple[str, ...] = ("independent_scientific_review",)
        self.requester = "synthetic-requester"
        self.owner = "synthetic-owner"
        self.research = claims.research_reference_sha256

    def verify(
        self,
        claims: auth.AuthorizationEvidence,
        proof: auth.IssuerProof | None,
        revocation: auth.RevocationEvidence | None,
        revocation_proof: auth.IssuerProof | None,
        verification_at: datetime,
    ) -> auth.AuthorityVerification:
        def valid(
            e: auth.AuthorizationEvidence | auth.RevocationEvidence, p: auth.IssuerProof | None
        ) -> bool:
            return (
                p is not None
                and p.issuer_id == "synthetic-issuer"
                and (
                    p.key_id == "synthetic-key"
                    and p.algorithm == "test-hmac-sha256"
                    and hmac.compare_digest(p.signature, sign(e).signature)
                )
            )

        return auth.AuthorityVerification(
            claims.fingerprint,
            revocation.fingerprint if revocation else None,
            verification_at,
            "test_only_fixture_authority",
            auth._proof_fingerprint(proof, revocation_proof),
            "1" * 64,
            trust_domain="synthetic_test",
            verification_status="evaluated",
            signature_valid=valid(claims, proof),
            issuer_trusted=claims.issuer_id == "synthetic-issuer",
            key_trusted=proof is not None and proof.key_id == "synthetic-key",
            issuer_id="synthetic-issuer",
            signer_id=self.actor,
            requester_id=self.requester,
            owner_id=self.owner,
            roles=self.roles,
            actions=(auth.ACTION,),
            intended_uses=("diagnostic_research",),
            research_references=(self.research,),
            revocation_authenticated=revocation is not None and valid(revocation, revocation_proof),
            authorization_id_unique=self.inventory.get(claims.authorization_id)
            == (claims.fingerprint,),
        )


def evaluate(
    claims: auth.AuthorizationEvidence | None = None,
    *,
    at: datetime = AT,
    status: auth.RevocationEvidence | None = None,
    missing: bool = False,
    provider: Any = None,
    proof: auth.IssuerProof | None = None,
) -> auth.AuthorizationAssessment:
    preflight, original = claims_fixture()
    c = claims or original
    r = None if missing else status or revoke(c)
    return auth._assess_authorization(
        preflight,
        c,
        verification_at=at,
        verifier=provider or FixtureAuthority(c),
        proof=proof or sign(c),
        revocation=r,
        revocation_proof=sign(r) if r else None,
    )


def test_authenticated_fixture_is_deterministic_but_never_execution(
    tmp_path: Path, monkeypatch: Any
) -> None:
    monkeypatch.chdir(tmp_path)
    first = evaluate()
    assert first == evaluate()
    assert first.fingerprint == evaluate().fingerprint
    assert first.evidence_verified and first.role_verified
    assert first.outstanding_approvals == ("data_ownership_review",)
    assert not first.production_execution
    preflight, _ = claims_fixture()
    with pytest.raises(PermissionError):
        require_real_staging(preflight, preflight.plan.fingerprint)
    assert list(tmp_path.iterdir()) == []
    with pytest.raises(ValueError):
        replace(first, **dict[str, Any](production_execution=True))


@pytest.mark.parametrize(
    "change",
    [
        {"signature": "0" * 64},
        {"issuer_id": "unknown"},
        {"key_id": "untrusted"},
        {"algorithm": "unknown"},
    ],
)
def test_invalid_untrusted_proof(change: dict[str, str]) -> None:
    _, c = claims_fixture()
    result = evaluate(proof=replace(sign(c), **change))
    assert not result.evidence_verified
    assert "unverified_authority" in result.blockers


@pytest.mark.parametrize(
    "change",
    [
        {"source": PublicationSourceIdentity("other", UUID(int=3), "0" * 64)},
        {"plan_sha256": "0" * 64},
        {"policy_sha256": "0" * 64},
        {
            "intended_use": "eligible_sector_analytics",
            "policy_id": "sector-eligible-sector-analytics-v1",
        },
        {"research_reference_sha256": "0" * 64},
        {"research_universe_version": "other"},
        {"expected_plan_sha256": "0" * 64},
        {"eligibility_policy": "verified_historical_applicability"},
        {"sector_sessions": (("other-sector", "2026-09-14"),)},
    ],
)
def test_scope_replay_even_with_valid_fixture_mac(change: dict[str, Any]) -> None:
    _, c = claims_fixture()
    result = evaluate(replace(c, **change))
    assert "authorization_scope_mismatch" in result.blockers
    assert not result.evidence_verified


@pytest.mark.parametrize(
    "change",
    [
        {"approver_id": "synthetic-requester"},
        {"approver_id": "forged-reviewer"},
        {"requester_id": "forged-requester"},
        {"owner_id": "forged-owner"},
        {"issuer_id": "unknown-issuer"},
    ],
)
def test_signed_identity_claims_do_not_assign_authority(change: dict[str, Any]) -> None:
    _, c = claims_fixture()
    result = evaluate(replace(c, **change))
    assert not result.evidence_verified and not result.production_execution


def test_valid_mac_from_unauthorized_actor_and_duplicate_id() -> None:
    _, c = claims_fixture()
    provider = FixtureAuthority(c)
    provider.roles = ()
    assert not evaluate(provider=provider).evidence_verified
    provider = FixtureAuthority(c)
    provider.inventory[c.authorization_id] = (c.fingerprint, "0" * 64)
    assert "authorization_id_not_independently_unique" in evaluate(provider=provider).blockers
    # Tampering after signing fails authentication, even if the changed record is well formed.
    changed = replace(c, owner_id="forged-owner")
    assert not evaluate(changed, proof=sign(c)).verification.signature_valid


@pytest.mark.parametrize(
    "at,state",
    [
        (AT - timedelta(minutes=2), "not_yet_valid"),
        (AT + timedelta(minutes=2), "expired"),
        (AT + timedelta(minutes=3), "expired"),
    ],
)
def test_expiry_injected_clock(at: datetime, state: str) -> None:
    result = evaluate(at=at)
    assert result.expiration_state == state and not result.evidence_verified


@pytest.mark.parametrize(
    "change,state",
    [
        ({"status": "revoked"}, "revoked"),
        (
            {
                "checked_at": AT - timedelta(seconds=301),
                "effective_at": AT - timedelta(seconds=302),
            },
            "stale",
        ),
        ({"checked_at": AT + timedelta(seconds=1)}, "future"),
        (
            {"checked_at": AT - timedelta(seconds=61), "effective_at": AT - timedelta(seconds=62)},
            "predates_authorization",
        ),
        ({"authorization_id": UUID(int=99)}, "scope_mismatch"),
        ({"issuer_id": "other"}, "scope_mismatch"),
        ({"revocation_reference": "urn:other"}, "scope_mismatch"),
    ],
)
def test_revocation_conditions(change: dict[str, Any], state: str) -> None:
    _, c = claims_fixture()
    result = evaluate(status=revoke(c, **change))
    assert result.revocation_state == state and not result.evidence_verified


def test_missing_and_unverifiable_revocation() -> None:
    assert evaluate(missing=True).revocation_state == "missing"
    preflight, c = claims_fixture()
    r = revoke(c)
    result = auth._assess_authorization(
        preflight,
        c,
        verification_at=AT,
        verifier=FixtureAuthority(c),
        proof=sign(c),
        revocation=r,
        revocation_proof=replace(sign(r), signature="0" * 64),
    )
    assert result.revocation_state == "unverified" and not result.evidence_verified


def test_canonical_parser_and_every_field_bound() -> None:
    _, c = claims_fixture()
    assert auth.parse_authorization(c.canonical_json()) == c
    for value in (
        " " + c.canonical_json(),
        json.dumps(asdict(c), default=str, indent=2),
        c.canonical_json().replace('"action":', '"action":"bad", "action":', 1),
        c.canonical_json().replace(auth.AUTHORIZATION_VERSION, "v999"),
        c.canonical_json().replace(auth.ACTION, "registry_activation"),
        c.canonical_json().replace(
            '"approval_role": "independent_scientific_review"', '"approval_role": "invented"'
        ),
        c.canonical_json().replace('"owner_id":', '"approved":true, "owner_id":'),
    ):
        with pytest.raises(ValueError):
            auth.parse_authorization(value)
    assert replace(c, evidence_source="urn:other").fingerprint != c.fingerprint
    assert replace(c, expires_at=c.expires_at + timedelta(seconds=1)).fingerprint != c.fingerprint


def test_public_production_has_no_trust_adapter_injection() -> None:
    preflight, c = claims_fixture()
    r = revoke(c)
    result = auth.assess_execution_authorization(
        preflight,
        c,
        verification_at=AT,
        proof=sign(c),
        revocation=r,
        revocation_proof=sign(r),
    )
    assert "unverified_authority" in result.blockers
    assert not result.evidence_verified and not result.production_execution
    call: Any = auth.assess_execution_authorization
    with pytest.raises(TypeError):
        call(preflight, c, verification_at=AT, verifier=FixtureAuthority(c))


def test_provider_failure_or_unbound_result_is_closed() -> None:
    _, c = claims_fixture()

    class Broken(FixtureAuthority):
        def verify(self, *args: Any, **kwargs: Any) -> auth.AuthorityVerification:
            raise RuntimeError("private provider text must never reach assessment")

    result = evaluate(provider=Broken(c))
    assert "authority_verifier_unavailable" in result.blockers
    assert "private provider text" not in result.canonical_json()

    class Unbound(FixtureAuthority):
        def verify(self, *args: Any, **kwargs: Any) -> auth.AuthorityVerification:
            return replace(super().verify(*args, **kwargs), claims_sha256="0" * 64)

    assert "authority_verifier_unavailable" in evaluate(provider=Unbound(c)).blockers


@pytest.mark.parametrize(
    "change",
    [
        {"contract_version": "unknown"},
        {"issued_at": AT.replace(tzinfo=None)},
        {"sector_sessions": (("s", "2026-09-14"), ("s", "2026-09-14"))},
        {"sector_sessions": [["s", "2026-09-14"]]},
        {"action": "registry_activation"},
        {"approval_role": "unknown"},
        {"expires_at": AT - timedelta(minutes=1)},
    ],
)
def test_structural_fail_closed(change: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        replace(claims_fixture()[1], **change)


@pytest.mark.parametrize(
    "change",
    [
        {"max_revocation_age_seconds": 301},
        {"max_revocation_age_seconds": True},
        {"separate_requester_approver": False},
        {"required_roles": ()},
    ],
)
def test_no_weakened_authorization_policy(change: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        auth.AuthorizationPolicy(**change)


def test_authenticated_owner_cannot_be_independent_scientific_approver() -> None:
    _, c = claims_fixture()
    c = replace(c, approver_id=c.owner_id)
    provider = FixtureAuthority(c)
    provider.actor = c.owner_id
    assert not evaluate(c, provider=provider).role_verified


def test_exact_revocation_freshness_boundary_and_later_revocation() -> None:
    _, c = claims_fixture()
    c = replace(c, issued_at=AT - timedelta(minutes=10))
    active = revoke(
        c, checked_at=AT - timedelta(seconds=300), effective_at=AT - timedelta(seconds=301)
    )
    assert evaluate(c, status=active).evidence_verified
    assert evaluate(c, status=active, at=AT + timedelta(seconds=1)).revocation_state == "stale"
    assert evaluate(c, status=replace(active, status="revoked")).revocation_state == "revoked"
    assert evaluate(c, at=c.expires_at).expiration_state == "expired"


def test_revocation_schema_and_time_validation() -> None:
    _, c = claims_fixture()
    for change in (
        {"contract_version": "v99"},
        {"status": "unknown"},
        {"checked_at": AT.replace(tzinfo=None)},
        {"effective_at": AT + timedelta(seconds=1)},
    ):
        with pytest.raises(ValueError):
            replace(revoke(c), **change)
    with pytest.raises(ValueError):
        auth.assess_execution_authorization(
            claims_fixture()[0], c, verification_at=AT.replace(tzinfo=None)
        )


def test_verifier_scope_and_grants_are_independent_of_signed_claims() -> None:
    _, c = claims_fixture()

    class Restricted(FixtureAuthority):
        def verify(self, *args: Any, **kwargs: Any) -> auth.AuthorityVerification:
            return replace(super().verify(*args, **kwargs), intended_uses=())

    assert not evaluate(provider=Restricted(c)).role_verified
    preflight, _ = claims_fixture()
    result = auth._assess_authorization(
        preflight, c, verification_at=AT, verifier=FixtureAuthority(c)
    )
    assert not result.evidence_verified


@pytest.mark.parametrize(
    "change",
    [
        {"role_verified": False},
        {"scope_compatible": False},
        {"expiration_state": "expired"},
        {"revocation_state": "revoked"},
        {"outstanding_approvals": ()},
    ],
)
def test_assessment_rejects_contradictory_verified_states(change: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        replace(evaluate(), **change)


def test_stale_execution_code_produces_blocked_assessment(monkeypatch: Any) -> None:
    preflight, c = claims_fixture()
    r = revoke(c)
    monkeypatch.setattr(auth, "_source_sha256", lambda: "0" * 64)
    result = auth._assess_authorization(
        preflight,
        c,
        verification_at=AT,
        verifier=FixtureAuthority(c),
        proof=sign(c),
        revocation=r,
        revocation_proof=sign(r),
    )
    assert "stale_execution_source" in result.blockers
    assert not result.evidence_verified and not result.production_execution
