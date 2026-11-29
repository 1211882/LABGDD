"""Independent review regressions; invented issuer claims never become permission."""

from dataclasses import asdict, fields, replace
from datetime import timedelta
from typing import Any
from uuid import UUID

import pytest

from labgdd import sector_authorization as auth
from labgdd.sector_policy import PublicationSourceIdentity
from tests.unit import test_sector_authorization as base


@pytest.mark.parametrize(
    "change",
    [
        {"source": PublicationSourceIdentity("another-source", UUID(int=9), "0" * 64)},
        {"plan_sha256": "0" * 64},
        {"authorization_id": UUID(int=99)},
        {"policy_sha256": "0" * 64},
        {"proof_sha256": "0" * 64},
        {"authorization_policy_sha256": "0" * 64},
        {"verification_implementation_sha256": "0" * 64},
        {"blockers": (auth.DISABLED,)},
    ],
)
def test_relabelled_assessment_rejected(change: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        replace(base.evaluate(), **change)


@pytest.mark.parametrize(
    "change",
    [
        {"roles": ()},
        {"actions": ()},
        {"intended_uses": ()},
        {"research_references": ()},
        {"revocation_authenticated": False},
        {"signer_id": "unknown-signer"},
        {"issuer_id": "unknown-issuer"},
        {"requester_id": "another-requester"},
        {"owner_id": "another-owner"},
    ],
)
def test_assessment_cannot_keep_verified_role_after_grant_substitution(
    change: dict[str, Any],
) -> None:
    result = base.evaluate()
    with pytest.raises(ValueError):
        replace(result, verification=replace(result.verification, **change))


def test_blocked_result_cannot_claim_verified_role_or_invent_blockers() -> None:
    preflight, claims = base.claims_fixture()
    result = auth.assess_execution_authorization(preflight, claims, verification_at=base.AT)
    with pytest.raises(ValueError):
        replace(result, role_verified=True)
    with pytest.raises(ValueError):
        replace(result, blockers=("authorization_scope_mismatch", auth.DISABLED))


def test_cached_verifier_output_cannot_authenticate_another_proof() -> None:
    _, claims = base.claims_fixture()
    r = base.revoke(claims)
    saved = base.FixtureAuthority(claims).verify(
        claims, base.sign(claims), r, base.sign(r), base.AT
    )

    class Cached:
        def verify(self, *args: Any, **kwargs: Any) -> auth.AuthorityVerification:
            return saved

    result = base.evaluate(provider=Cached(), proof=replace(base.sign(claims), signature="0" * 64))
    assert not result.evidence_verified
    assert "authority_verifier_unavailable" in result.blockers


def test_utf16_surrogate_pair_cannot_collide_with_unicode_scalar_claim() -> None:
    _, claims = base.claims_fixture()
    legitimate = replace(claims, evidence_source="urn:" + chr(0x10000))
    assert auth.parse_authorization(legitimate.canonical_json()) == legitimate
    with pytest.raises(ValueError):
        replace(claims, evidence_source="urn:" + chr(0xD800) + chr(0xDC00))


CLAIM_CHANGES: dict[str, Any] = {
    "authorization_id": UUID(int=999),
    "plan_sha256": "0" * 64,
    "source": PublicationSourceIdentity("different", UUID(int=3), "0" * 64),
    "policy_id": "unknown-policy",
    "policy_sha256": "0" * 64,
    "intended_use": "eligible_sector_analytics",
    "research_universe_version": "other",
    "research_reference_sha256": "0" * 64,
    "expected_plan_sha256": "0" * 64,
    "eligibility_policy": "verified_historical_applicability",
    "sector_sessions": (("another-sector", "2026-09-15"),),
    "action": "registry_activation",
    "issuer_id": "unknown-issuer",
    "approver_id": "unknown-signer",
    "approval_role": "data_ownership_review",
    "requester_id": "someone-else",
    "owner_id": "another-owner",
    "issued_at": base.AT - timedelta(minutes=2),
    "expires_at": base.AT + timedelta(minutes=3),
    "evidence_source": "urn:other",
    "revocation_reference": "urn:another-status",
    "contract_version": "v99",
}


@pytest.mark.parametrize("field", sorted(CLAIM_CHANGES))
def test_mutation_of_every_authorization_field_cannot_reuse_authentication(field: str) -> None:
    assert set(CLAIM_CHANGES) == {f.name for f in fields(auth.AuthorizationEvidence)}
    preflight, c = base.claims_fixture()
    provider = base.FixtureAuthority(c)
    try:
        changed = replace(c, **{field: CLAIM_CHANGES[field]})
    except ValueError:
        return
    r = base.revoke(c)
    result = auth._assess_authorization(
        preflight,
        changed,
        verification_at=base.AT,
        verifier=provider,
        proof=base.sign(c),
        revocation=r,
        revocation_proof=base.sign(r),
    )
    assert not result.evidence_verified and not result.production_execution


@pytest.mark.parametrize(
    "field,value",
    [
        ("dataset_version", "another-source"),
        ("run_id", UUID(int=987)),
        ("manifest_sha256", "0" * 64),
    ],
)
def test_each_gold_identity_component_is_bound(field: str, value: Any) -> None:
    _, c = base.claims_fixture()
    result = base.evaluate(replace(c, source=replace(c.source, **{field: value})))
    assert "authorization_scope_mismatch" in result.blockers
    assert not result.evidence_verified


@pytest.mark.parametrize(
    "field,value",
    [
        ("authorization_id", UUID(int=9)),
        ("issuer_id", "another-issuer"),
        ("revocation_reference", "urn:other"),
        ("status", "revoked"),
        ("effective_at", base.AT - timedelta(seconds=20)),
        ("checked_at", base.AT - timedelta(seconds=1)),
        ("evidence_id", UUID(int=999)),
        ("evidence_source", "urn:other-source"),
        ("contract_version", "v99"),
    ],
)
def test_every_revocation_field_is_authenticated(field: str, value: Any) -> None:
    preflight, c = base.claims_fixture()
    r = base.revoke(c)
    assert {f.name for f in fields(r)} == {
        "authorization_id",
        "issuer_id",
        "revocation_reference",
        "status",
        "effective_at",
        "checked_at",
        "evidence_id",
        "evidence_source",
        "contract_version",
    }
    try:
        changed = replace(r, **{field: value})
    except ValueError:
        return
    result = auth._assess_authorization(
        preflight,
        c,
        verification_at=base.AT,
        verifier=base.FixtureAuthority(c),
        proof=base.sign(c),
        revocation=changed,
        revocation_proof=base.sign(r),
    )
    assert not result.evidence_verified and not result.production_execution


@pytest.mark.parametrize("offset,state", [(-1, "valid"), (0, "expired"), (1, "expired")])
def test_expiry_microsecond_boundary_does_not_change_evidence_identity(
    offset: int,
    state: str,
) -> None:
    _, c = base.claims_fixture()
    fp = c.fingerprint
    result = base.evaluate(at=c.expires_at + timedelta(microseconds=offset))
    assert result.expiration_state == state
    assert c.fingerprint == fp
    assert result.authorization_sha256 == fp


def test_exact_issuance_and_revocation_effective_instants() -> None:
    _, c = base.claims_fixture()
    c = replace(c, issued_at=base.AT)
    r = base.revoke(c, effective_at=base.AT)
    valid = base.evaluate(c, status=r)
    assert valid.evidence_verified
    assert not base.evaluate(c, status=r, at=base.AT - timedelta(microseconds=1)).evidence_verified
    revoked = base.evaluate(c, status=replace(r, status="revoked"))
    assert revoked.revocation_state == "revoked" and not revoked.evidence_verified
    with pytest.raises(ValueError):
        replace(r, effective_at=base.AT + timedelta(microseconds=1))


@pytest.mark.parametrize("maximum", [60, 300])
def test_revocation_freshness_exact_inclusive_boundary(maximum: int) -> None:
    preflight, c = base.claims_fixture()
    c = replace(c, issued_at=base.AT - timedelta(minutes=10))
    r = base.revoke(
        c,
        checked_at=base.AT - timedelta(seconds=maximum),
        effective_at=base.AT - timedelta(seconds=maximum + 1),
    )
    policy = auth.AuthorizationPolicy(max_revocation_age_seconds=maximum)

    def assess(at: Any) -> auth.AuthorizationAssessment:
        return auth._assess_authorization(
            preflight,
            c,
            verification_at=at,
            verifier=base.FixtureAuthority(c),
            proof=base.sign(c),
            revocation=r,
            revocation_proof=base.sign(r),
            policy=policy,
        )

    first = assess(base.AT)
    second = assess(base.AT + timedelta(microseconds=1))
    assert first.revocation_state == "active" and first.evidence_verified
    assert second.revocation_state == "stale" and not second.evidence_verified
    assert first.authorization_sha256 == second.authorization_sha256
    assert first.fingerprint != second.fingerprint


@pytest.mark.parametrize(
    "field",
    [
        "plan",
        "authorization",
        "proof",
        "revocation",
        "revocation_proof",
        "authorization_policy",
        "verification",
    ],
)
def test_assessment_rejects_unknown_record_types(field: str) -> None:
    with pytest.raises(ValueError):
        invalid: dict[str, Any] = {field: {}}
        replace(base.evaluate(), **invalid)


@pytest.mark.parametrize("field", ["trust_domain", "verification_status"])
def test_verifier_rejects_unknown_or_untyped_trust_labels(field: str) -> None:
    values: list[Any] = ["production_authorized", []]
    for value in values:
        with pytest.raises(ValueError):
            replace(base.evaluate().verification, **{field: value})


def test_crypto_validity_does_not_establish_issuer_or_role_authority() -> None:
    _, c = base.claims_fixture()

    class Unknown(base.FixtureAuthority):
        def verify(self, *args: Any, **kwargs: Any) -> auth.AuthorityVerification:
            return replace(super().verify(*args, **kwargs), issuer_trusted=False)

    result = base.evaluate(provider=Unknown(c))
    assert result.verification.signature_valid
    assert not result.role_verified and not result.evidence_verified
    assert result.verification.trust_domain == "synthetic_test"


@pytest.mark.parametrize(
    "payload",
    [
        "null",
        "[]",
        "{}",
        "{",
        "\ufeff{}",
        b"\xff",
        "[" * 1100 + "0" + "]" * 1100,
    ],
)
def test_malformed_json_is_controlled(payload: Any) -> None:
    with pytest.raises(ValueError):
        auth.parse_authorization(payload)


def test_duplicate_nested_keys_and_alternative_unicode_encoding_rejected() -> None:
    _, c = base.claims_fixture()
    wire = c.canonical_json()
    duplicate = wire.replace(
        '"dataset_version":', '"dataset_version":"fake", "dataset_version":', 1
    )
    escaped = wire.replace("synthetic-issuer", r"\u0073ynthetic-issuer")
    for payload in (duplicate, escaped, wire + "\n"):
        with pytest.raises(ValueError):
            auth.parse_authorization(payload)
    with pytest.raises(ValueError):
        replace(base.sign(c), issuer_id=chr(0xD800))
    with pytest.raises(ValueError):
        replace(base.revoke(c), evidence_source="urn:bad\nsource")


def test_public_and_synthetic_results_remain_separate_and_never_stage(
    tmp_path: Any,
    monkeypatch: Any,
) -> None:
    from labgdd.processing import sector_execution as execution
    from tests.unit.test_sector_execution import reference

    before_files = {"gold.toml": b"unchanged-gold-authority", "silver.toml": b"unchanged-silver"}
    for name, data in before_files.items():
        (tmp_path / name).write_bytes(data)
    monkeypatch.chdir(tmp_path)
    preflight, c = base.claims_fixture()
    synthetic = base.evaluate()
    production = auth.assess_execution_authorization(
        preflight,
        c,
        verification_at=base.AT,
        proof=base.sign(c),
        revocation=base.revoke(c),
        revocation_proof=base.sign(base.revoke(c)),
    )
    assert synthetic.verification.trust_domain == "synthetic_test"
    assert production.verification.trust_domain == "unconfigured"
    assert "unverified_authority" in production.blockers
    assert not production.production_execution and not synthetic.production_execution
    ref = reference(preflight.plan)
    matching = replace(
        preflight,
        authorization_reference_sha256=execution._digest(asdict(ref)),
        authorization_blockers=execution._authorization_blockers(preflight.plan, ref),
    )
    with pytest.raises(PermissionError):
        execution.require_real_staging(matching, matching.plan.fingerprint)
    call: Any = execution.require_real_staging
    for forged in (synthetic, {"production_execution": True}):
        with pytest.raises((ValueError, PermissionError)):
            call(forged, preflight.plan.fingerprint)
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before_files
