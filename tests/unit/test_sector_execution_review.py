"""Independent execution audit: contradictions must fail, not grant authority."""

import json
from dataclasses import replace
from typing import Any
from uuid import UUID

import pytest

from labgdd.processing import sector_execution as execution
from labgdd.sector_policy import PublicationSourceIdentity, evaluate_publication_policy
from tests.unit.test_sector_execution import fixture
from tests.unit.test_sector_policy import history


def result(plan: Any, readiness: Any, assessment: Any) -> Any:
    return execution.SectorExecutionPreflight(
        plan, readiness, assessment, execution._authorization_blockers(plan, None), None
    )


@pytest.mark.parametrize(
    "change",
    [
        {"historical_evidence": [history()]},
        {"historical_evidence": ({"claim": "verified"},)},
        {"requested_claims": ["diagnostic_research"]},
        {"correction_evidence": {}},
    ],
)
def test_request_rejects_mutable_or_untyped_evidence(change: dict[str, Any]) -> None:
    request = fixture()[0]
    with pytest.raises(ValueError):
        replace(request, **change)


@pytest.mark.parametrize(
    "field",
    [
        "source",
        "upstream_silver",
        "policy_sha256",
        "research_reference_sha256",
        "expected_plan_sha256",
        "input_processing_source_sha256",
        "input_configuration_sha256",
        "execution_source_sha256",
        "expected_coverage_json",
        "supporting_evidence_json",
        "required_authorizations",
        "blockers",
        "warnings",
    ],
)
def test_preflight_rejects_relabelled_plan(field: str) -> None:
    _, r, a, plan = fixture("eligible_sector_analytics")
    changes: dict[str, Any] = {
        "source": PublicationSourceIdentity("another-source", UUID(int=99), "0" * 64),
        "upstream_silver": PublicationSourceIdentity("another-silver", UUID(int=98), "0" * 64),
        "expected_coverage_json": "{}",
        "supporting_evidence_json": "{}",
        "required_authorizations": ("invented-role",),
        "blockers": (execution.UNAVAILABLE,),
        "warnings": (),
    }
    value = changes.get(field, "0" * 64)
    with pytest.raises(ValueError):
        changed = replace(plan, **{field: value})
        assert changed.fingerprint != plan.fingerprint
        result(changed, r, a)


@pytest.mark.parametrize(
    "digest,blockers",
    [
        (None, ("execution_authorization_unverified", execution.UNAVAILABLE)),
        ("0" * 64, ("execution_authorization_missing", execution.UNAVAILABLE)),
        ("bad", ("execution_authorization_unverified", execution.UNAVAILABLE)),
    ],
)
def test_authorization_reference_state_cannot_contradict_digest(
    digest: str | None, blockers: tuple[str, ...]
) -> None:
    _, r, a, plan = fixture()
    with pytest.raises(ValueError):
        execution.SectorExecutionPreflight(plan, r, a, blockers, digest)


@pytest.mark.parametrize(
    "field",
    [
        "calendar_version",
        "schedule_sha256",
        "research_reference_sha256",
        "approved_expected_plan_sha256",
        "configuration_sha256",
    ],
)
def test_calendar_and_provenance_claim_changes_change_plan_fingerprint(field: str) -> None:
    request, r, _, original = fixture()
    d = r.evidence()
    d["input_metadata"][field] = "0" * 64
    changed = replace(r, evidence_json=json.dumps(d, sort_keys=True))
    a = evaluate_publication_policy(
        changed, request.policy, policy_sha256=request.policy_sha256, expected_source=request.source
    )
    plan = execution._build_plan(request, changed, a, "1" * 64, "2" * 64)
    assert plan.fingerprint != original.fingerprint
    assert not plan.executable and not plan.staging_eligible
    # These are invented coherent claims, not authenticated source evidence.


def test_cached_report_or_frame_not_accepted_by_public_preflight() -> None:
    request, r, _, _ = fixture()
    call: Any = execution.preflight_sector_execution
    with pytest.raises(TypeError):
        call(None, None, request, readiness=r)
    with pytest.raises(TypeError):
        call(None, None, request, frame={"input_authority": "approved"})


def test_matching_reference_fingerprint_is_deterministic_but_not_permission() -> None:
    from dataclasses import asdict

    from tests.unit.test_sector_execution import reference

    _, r, a, plan = fixture()
    evidence = reference(plan)
    fingerprint = execution._digest(asdict(evidence))
    assert fingerprint == execution._digest(asdict(reference(plan)))
    checked = execution.SectorExecutionPreflight(
        plan, r, a, execution._authorization_blockers(plan, evidence), fingerprint
    )
    with pytest.raises(PermissionError):
        execution.require_real_staging(checked, plan.fingerprint)


@pytest.mark.parametrize("field", ["plan", "readiness", "assessment"])
def test_untyped_preflight_records_rejected(field: str) -> None:
    _, r, a, plan = fixture()
    checked = result(plan, r, a)
    with pytest.raises(ValueError):
        replace(checked, **{field: {}})
