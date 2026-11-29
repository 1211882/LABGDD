"""Invented metadata exercises denied plans; none is authenticated approval."""

import json
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast
from uuid import UUID

import pytest

from labgdd.processing import sector_execution as execution
from labgdd.processing.expected_gold import _source_sha256
from labgdd.sector_policy import (
    PublicationPolicy,
    PublicationSourceIdentity,
    _canonical,
    evaluate_publication_policy,
)
from tests.unit.test_sector_policy import correction, history, report


def fixture(use: str = "diagnostic_research") -> Any:
    r = report()
    d = r.evidence()
    d["processing_source_sha256"] = _source_sha256()
    r = replace(r, evidence_json=json.dumps(d, sort_keys=True))
    p = PublicationPolicy(use)
    source = PublicationSourceIdentity(r.dataset_version, UUID(r.run_id), r.manifest_sha256)
    request = execution.SectorExecutionRequest(
        source, Path("gold.toml"), Path("silver.toml"), Path("research.toml"), p, p.fingerprint
    )
    a = evaluate_publication_policy(r, p, policy_sha256=p.fingerprint, expected_source=source)
    plan = execution._build_plan(request, r, a, "1" * 64, "2" * 64)
    return request, r, a, plan


def reference(plan: execution.SectorExecutionPlan) -> execution.ExecutionAuthorizationEvidence:
    return execution.ExecutionAuthorizationEvidence(
        plan.source,
        plan.policy_sha256,
        plan.intended_use,
        plan.fingerprint,
        "invented-owner",
        "invented-reviewer",
        "urn:synthetic:approval",
        "3" * 64,
    )


@pytest.mark.parametrize("use", ["diagnostic_research", "eligible_sector_analytics"])
def test_plan_replay_and_both_purposes_never_execute(
    use: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    request, r, a, plan = fixture(use)
    assert plan == execution._build_plan(request, r, a, "1" * 64, "2" * 64)
    assert plan.canonical_json() == _canonical(json.loads(plan.canonical_json()))
    assert not plan.executable and not plan.staging_eligible
    assert execution.UNAVAILABLE in plan.blockers
    assert len(json.loads(plan.expected_coverage_json)["coverage"]) == 30
    assert plan.required_validation and plan.required_authorizations
    result = execution.SectorExecutionPreflight(
        plan, r, a, execution._authorization_blockers(plan, None), None
    )
    monkeypatch.chdir(tmp_path)
    with pytest.raises(PermissionError):
        execution.require_real_staging(result, plan.fingerprint)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    "change",
    [
        {"contract_version": "v99"},
        {"policy_id": "unknown-policy"},
        {"designated_owner": " "},
        {"executable": True},
        {"staging_eligible": True},
        {"required_authorizations": ()},
        {"blockers": ()},
        {"approval_scope": ("registry_activation",)},
        {"required_validation": ()},
        {"execution_limitations": ()},
        {"output_identities": ()},
        {"measurement_version": "3.0.0"},
        {"sector_schema_version": "2.0.0"},
        {"intended_use": "unknown"},
        {"execution_source_sha256": "bad"},
        {"expected_coverage_json": "{  }"},
    ],
)
def test_forged_or_weakened_plan_rejected(change: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        replace(fixture()[3], **change)


@pytest.mark.parametrize(
    "change",
    [
        {"verification_status": "independently_verified"},
        {"verification_status": "approved"},
        {"owner_reference": ""},
        {"owner_reference": " "},
        {"reviewer_reference": " "},
        {"reviewer_reference": "invented-owner"},
        {"evidence_uri": " "},
        {"evidence_sha256": "bad"},
        {"contract_version": "v99"},
        {"approval_scope": ("registry_activation",)},
    ],
)
def test_self_reported_verified_approval_and_missing_ownership_rejected(
    change: dict[str, Any],
) -> None:
    with pytest.raises(ValueError):
        replace(reference(fixture()[3]), **change)


@pytest.mark.parametrize("field", ["source", "policy_sha256", "intended_use", "plan_sha256"])
def test_authorization_replay_rejected(field: str) -> None:
    plan = fixture()[3]
    changes: dict[str, Any] = {
        "source": PublicationSourceIdentity("another-dataset", UUID(int=99), "0" * 64),
        "policy_sha256": "0" * 64,
        "intended_use": "eligible_sector_analytics",
        "plan_sha256": "0" * 64,
    }
    with pytest.raises(ValueError):
        execution._authorization_blockers(plan, replace(reference(plan), **{field: changes[field]}))


def test_even_exact_approval_reference_is_unverified_and_denied() -> None:
    _, r, a, plan = fixture()
    e = reference(plan)
    blockers = execution._authorization_blockers(plan, e)
    assert "execution_authorization_unverified" in blockers
    result = execution.SectorExecutionPreflight(plan, r, a, blockers, execution._digest(asdict(e)))
    with pytest.raises(PermissionError):
        execution.require_real_staging(result, plan.fingerprint)
    for name in ("executable", "staging_eligible"):
        changes: dict[str, Any] = {name: True}
        with pytest.raises(ValueError):
            replace(result, **changes)
    with pytest.raises(ValueError):
        execution.require_real_staging(result, "0" * 64)


def test_policy_and_registry_changes_change_plan_identity() -> None:
    request, r, a, plan = fixture()
    assert plan.fingerprint != fixture("eligible_sector_analytics")[3].fingerprint
    assert plan.fingerprint != execution._build_plan(request, r, a, "0" * 64, "2" * 64).fingerprint
    with pytest.raises(ValueError):
        replace(request, policy_sha256="0" * 64)


@pytest.fixture
def mocked_boundary(monkeypatch: pytest.MonkeyPatch) -> Any:
    request, r, _, _ = fixture()
    d = r.evidence()
    d["processing_source_sha256"] = _source_sha256()
    r = replace(r, evidence_json=json.dumps(d, sort_keys=True))
    calls: list[dict[str, Any]] = []

    def fresh(*args: Any, **kwargs: Any) -> Any:
        calls.append(kwargs)
        return r

    monkeypatch.setattr(execution, "preflight_real_sector_gold", fresh)
    digests = {
        request.gold_registry: "1" * 64,
        request.silver_registry: "2" * 64,
        request.research_reference: "d" * 64,
    }
    monkeypatch.setattr(execution, "sha256", lambda path: digests[path])
    monkeypatch.setattr(
        execution,
        "resolve_approved_gold",
        lambda *args: SimpleNamespace(manifest_sha256=r.manifest_sha256),
    )
    monkeypatch.setattr(
        execution,
        "resolve_approved_silver",
        lambda *args: SimpleNamespace(manifest_sha256="c" * 64),
    )
    return request, SimpleNamespace(data_root=Path("data")), calls, r


def test_preflight_always_creates_fresh_readiness_and_checks_plan_pin(mocked_boundary: Any) -> None:
    request, settings, calls, _ = mocked_boundary
    first = execution.preflight_sector_execution(cast(Any, None), settings, request)
    second = execution.preflight_sector_execution(
        cast(Any, None),
        settings,
        request,
        expected_plan_sha256=first.plan.fingerprint,
        authorization_evidence=reference(first.plan),
    )
    assert first.plan == second.plan and len(calls) == 2
    assert calls[0]["manifest_sha256"] == request.source.manifest_sha256
    assert not second.executable and not second.staging_eligible
    with pytest.raises(ValueError, match="stale"):
        execution.preflight_sector_execution(
            cast(Any, None), settings, request, expected_plan_sha256="0" * 64
        )


@pytest.mark.parametrize("change", ["gold", "silver", "registry", "source", "stale_readiness"])
def test_authority_or_source_changes_fail_closed(
    mocked_boundary: Any, monkeypatch: pytest.MonkeyPatch, change: str
) -> None:
    request, settings, _, r = mocked_boundary
    if change in {"gold", "silver"}:
        monkeypatch.setattr(
            execution,
            "resolve_approved_" + change,
            lambda *args: SimpleNamespace(manifest_sha256="0" * 64),
        )
    elif change == "registry":
        original = {
            request.gold_registry: "1" * 64,
            request.silver_registry: "2" * 64,
            request.research_reference: "d" * 64,
        }
        count = 0

        def changed(path: Path) -> str:
            nonlocal count
            count += 1
            return "0" * 64 if count > 3 else original[path]

        monkeypatch.setattr(execution, "sha256", changed)
    elif change == "source":
        values = iter((_source_sha256(), "0" * 64))
        monkeypatch.setattr(execution, "_source_sha256", lambda: next(values))
    else:
        d = r.evidence()
        d["processing_source_sha256"] = "0" * 64
        monkeypatch.setattr(
            execution,
            "preflight_real_sector_gold",
            lambda *args, **kwargs: replace(r, evidence_json=json.dumps(d, sort_keys=True)),
        )
    with pytest.raises(ValueError):
        execution.preflight_sector_execution(cast(Any, None), settings, request)


@pytest.mark.parametrize("kind", ["historical", "correction"])
def test_supporting_evidence_scope_checked_in_fresh_preflight(
    mocked_boundary: Any, kind: str
) -> None:
    request, settings, _, _ = mocked_boundary
    if kind == "historical":
        request = replace(request, historical_evidence=(history("UNKNOWN"),))
    else:
        request = replace(request, correction_evidence=replace(correction(), run_id=UUID(int=99)))
    with pytest.raises(ValueError):
        execution.preflight_sector_execution(cast(Any, None), settings, request)


def test_plan_binds_full_historical_and_correction_references() -> None:
    request, r, _, _ = fixture()
    request = replace(request, historical_evidence=(history(),), correction_evidence=correction())
    a = evaluate_publication_policy(
        r,
        request.policy,
        policy_sha256=request.policy_sha256,
        expected_source=request.source,
        historical_evidence=request.historical_evidence,
        correction_evidence=request.correction_evidence,
    )
    plan = execution._build_plan(request, r, a, "1" * 64, "2" * 64)
    refs = json.loads(plan.supporting_evidence_json)
    assert refs["historical"][0]["evidence_uri"] == "urn:synthetic:history"
    assert refs["correction"]["evidence_uri"] == "urn:synthetic:correction"
    assert plan.correction_evidence_sha256 and plan.historical_evidence_sha256


def test_authorization_owner_cannot_contradict_designated_policy_owner() -> None:
    plan = replace(fixture()[3], designated_owner="another-proposed-owner")
    with pytest.raises(ValueError, match="owner"):
        execution._authorization_blockers(plan, reference(plan))


def test_stale_readiness_from_different_eligibility_policy_rejected() -> None:
    request, r, a, _ = fixture()
    request = replace(request, eligibility_policy="verified_historical_applicability")
    with pytest.raises(ValueError, match="eligibility policy"):
        execution._build_plan(request, r, a, "1" * 64, "2" * 64)
