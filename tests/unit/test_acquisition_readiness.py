"""Synthetic offline acquisition readiness; no credentials, network or production writes."""

import hashlib
import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from labgdd.ml.acquisition_evidence import PageAudit, PageEvidence, Transition, validate_lifecycle
from labgdd.ml.acquisition_plan import AcquisitionPlan, build_acquisition_plan
from labgdd.runners.acquisition_plan import main

ROOT = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 11, 30, tzinfo=UTC)
ATTEMPT = UUID("d61f98d4-5dad-4d4a-8af7-77f949aee101")


def build(**changes: Path) -> AcquisitionPlan:
    args = dict(
        study_path=ROOT / "config/ml_historical_protocol.proposed.toml",
        scope_path=ROOT / "config/research_scope.expanded.proposed.toml",
        resources_path=ROOT / "config/ml_acquisition_resources.proposed.toml",
        settings_path=ROOT / "config/project.toml",
        research_reference=ROOT / "config/research_universe.toml",
        experiment_path=ROOT / "config/ml_experiment_preregistration.proposed.toml",
    )
    args.update(changes)
    return build_acquisition_plan(**args)


@pytest.fixture(scope="module")
def plan() -> AcquisitionPlan:
    return build()


def payload(
    symbols: tuple[str, ...], start: datetime, minutes: int
) -> dict[str, list[dict[str, object]]]:
    return {
        s: [
            {
                "t": (start + i * timedelta(minutes=1)).isoformat(),
                "o": 100,
                "h": 101,
                "l": 99,
                "c": 100,
                "v": 1,
            }
            for i in range(minutes)
        ]
        for s in symbols
    }


def page(
    plan: AcquisitionPlan,
    bars: object,
    ordinal: int = 1,
    token: str | None = None,
    next_token: str | None = None,
) -> PageEvidence:
    body = json.dumps({"bars": bars, "next_page_token": next_token}).encode()
    return PageEvidence(
        plan.requests[0].request_id,
        ordinal,
        token,
        body,
        hashlib.sha256(body).hexdigest(),
        NOW,
        NOW,
        1,
    )


def audit(plan: AcquisitionPlan) -> PageAudit:
    u = plan.requests[0]
    return PageAudit(
        u,
        ATTEMPT,
        (page(plan, payload(("AAPL",), u.request.start, 2)),),
        inspected_at=NOW + timedelta(minutes=1),
    )


def test_exact_plan_expanded_scope_and_resource_bounds(plan: AcquisitionPlan) -> None:
    assert len(plan.requests) == 62 and len(plan.scope.membership_inventory()) == 30
    assert plan.document()["proposed_membership_pairs"] == 1860
    assert plan.document()["existing_approved_membership_pairs"] == 30
    assert plan.scope.status == "proposed_not_approved" and not plan.execution_authorized
    e = plan.estimates()
    assert e["expected_symbol_minutes"] == 720000 and e["maximum_http_attempts"] == 930
    assert e["nominal_full_grid_pages"] == 123 and e["maximum_pages"] == 310
    assert e["bronze_response_and_observation_files_nominal"] == 246
    assert e["bronze_response_and_observation_files_max"] == 620
    assert e["bronze_total_files_nominal"] == 432 and e["bronze_total_files_max"] == 806
    assert e["raw_bytes_upper_assumed"] == 1474560000
    assert e["estimated_total_bytes_upper"] == 4423680000
    assert e["response_payload_budget_bytes"] == 5200936960
    assert all(m["historical_entity_id"] is None for m in plan.scope.membership_inventory())
    assert plan.fingerprint == build().fingerprint
    assert all(
        u.request.parameters()["end"] == (u.request.end - timedelta(microseconds=1)).isoformat()
        for u in plan.requests
    )
    assert plan.requests[-1].expected_slots == 30 * 210
    november = next(u for u in plan.requests if u.session_id == "2026-11-02")
    assert november.request.start.hour == 14


@pytest.mark.parametrize(
    "field",
    [
        "max_http_attempts",
        "max_symbol_minutes",
        "max_logical_requests",
        "max_estimated_total_bytes",
        "max_response_budget_bytes",
        "max_capture_working_budget_bytes",
    ],
)
def test_exceeded_resource_ceiling_fails(plan: AcquisitionPlan, field: str) -> None:
    with pytest.raises(ValueError):
        replace(plan, limits=replace(plan.limits, **{field: 1}))


@pytest.mark.parametrize(
    "mutation", ["duplicate", "missing", "wrong_scope", "wrong_dataset", "sip"]
)
def test_changed_request_inventory_fails(plan: AcquisitionPlan, mutation: str) -> None:
    with pytest.raises(ValueError):
        if mutation == "duplicate":
            replace(plan, requests=(plan.requests[0], *plan.requests[1:-1], plan.requests[0]))
        elif mutation == "missing":
            replace(plan, requests=plan.requests[:-1])
        else:
            r = plan.requests[0]
            changed = (
                replace(r.request, symbols=r.request.symbols[:-1])
                if mutation == "wrong_scope"
                else replace(r.request, dataset_version="substituted")
                if mutation == "wrong_dataset"
                else replace(r.request, feed="sip")
            )
            replace(plan, requests=(replace(r, request=changed), *plan.requests[1:]))


@pytest.mark.parametrize(
    "case",
    ["membership_missing", "membership_verified", "range", "holdout", "power", "entitlement"],
)
def test_invalid_or_claimed_approved_configuration_rejected(tmp_path: Path, case: str) -> None:
    if case.startswith("membership"):
        source = ROOT / "config/research_scope.expanded.proposed.toml"
        text = source.read_text(encoding="utf-8")
        text = (
            text[: text.rfind("[[members]]")]
            if case == "membership_missing"
            else text.replace("proposed_not_approved", "approved")
        )
        key = "scope_path"
    elif case == "range":
        source = ROOT / "config/ml_historical_protocol.proposed.toml"
        text = source.read_text(encoding="utf-8").replace(
            'start = "2026-09-01"', 'start = "2026-12-01"'
        )
        key = "study_path"
    else:
        source = ROOT / "config/ml_experiment_preregistration.proposed.toml"
        text = source.read_text(encoding="utf-8")
        text = (
            text.replace('evaluation_end = "2026-10-30"', 'evaluation_end = "2026-11-02"')
            if case == "holdout"
            else text.replace(
                "prospective_power_precision_regime_coverage_not_established", "power_verified"
            )
            if case == "power"
            else text + '\nprovider_entitlement = "approved"\n'
        )
        key = "experiment_path"
    changed = tmp_path / "changed.toml"
    changed.write_text(text, encoding="utf-8")
    with pytest.raises((ValueError, TypeError, KeyError)):
        build(**{key: changed})


def test_complete_synthetic_pages_and_separate_coverage(plan: AcquisitionPlan) -> None:
    u = plan.requests[0]
    a = page(plan, payload(u.request.symbols, u.request.start, 300), next_token="next")
    b = page(
        plan,
        payload(u.request.symbols, u.request.start + timedelta(minutes=300), 90),
        ordinal=2,
        token="next",
    )
    result = PageAudit(u, ATTEMPT, (a, b), inspected_at=NOW + timedelta(minutes=1)).summary()
    assert result["transport_complete"] and result["valid_unique_slots"] == 11700
    assert result["missing_requested_slots"] == 0 and result["invalid_observations"] == 0
    assert not result["strict_pit_ready"] and not result["publication_authorized"]
    small = audit(plan).summary()
    assert small["transport_complete"] and small["missing_requested_slots"] == 11698
    missing = small["missing_requested_symbols"]
    assert isinstance(missing, tuple) and len(missing) == 29


def test_invalid_duplicates_conflicts_and_out_of_order_are_preserved(plan: AcquisitionPlan) -> None:
    u = plan.requests[0]
    bars = payload(("AAPL",), u.request.start, 2)
    first = bars["AAPL"][0]
    bars["AAPL"] += [first, {**first, "c": 100.5}, {**first, "c": -1}]
    result = PageAudit(
        u, ATTEMPT, (page(plan, bars),), inspected_at=NOW + timedelta(minutes=1)
    ).summary()
    assert result["observations"] == 5 and result["invalid_observations"] == 1
    assert result["duplicate_observations"] == 2 and result["conflicting_logical_keys"] == 1
    assert result["out_of_order_observations"] == 1
    assert result["revision_order"] == "unresolved_no_order_inferred"


@pytest.mark.parametrize(
    "case", ["unterminated", "token", "retry", "interrupted", "checksum", "scope"]
)
def test_failed_partial_or_substituted_evidence(plan: AcquisitionPlan, case: str) -> None:
    p = page(plan, {}, next_token="again")
    if case in {"checksum", "scope"}:
        with pytest.raises(ValueError):
            if case == "checksum":
                replace(p, payload_sha256="f" * 64)
            else:
                PageAudit(plan.requests[1], ATTEMPT, (p,), inspected_at=NOW + timedelta(minutes=1))
    else:
        ps = (p, replace(p, ordinal=2, request_token="again")) if case == "token" else (p,)
        err = (
            "retry_exhausted"
            if case == "retry"
            else "interrupted"
            if case == "interrupted"
            else None
        )
        a = PageAudit(
            plan.requests[0],
            ATTEMPT,
            ps,
            inspected_at=NOW + timedelta(minutes=1),
            final_error=err,
            failed_page_attempts=3 if case == "retry" else 0,
        )
        assert not a.summary()["transport_complete"]
        events = (
            Transition("planned", NOW),
            Transition("running", NOW),
            Transition("completed", NOW, "a" * 64, a.fingerprint),
        )
        with pytest.raises(ValueError):
            validate_lifecycle(a, events)


def test_lifecycle_idempotent_and_new_attempt_recovery_only(plan: AcquisitionPlan) -> None:
    a = audit(plan)
    events = (
        Transition("planned", NOW),
        Transition("running", NOW),
        Transition("completed", NOW, "a" * 64, a.fingerprint),
        Transition("validated", NOW, "a" * 64, a.fingerprint),
        Transition("publication_candidate", NOW, "a" * 64, a.fingerprint),
    )
    assert validate_lifecycle(a, events) == validate_lifecycle(a, events)
    assert not validate_lifecycle(a, events)["publication_authorized"]
    with pytest.raises(PermissionError):
        validate_lifecycle(a, (*events, Transition("independently_approved", NOW)))
    with pytest.raises(ValueError):
        validate_lifecycle(a, (*events[:3], replace(events[3], manifest_sha256="b" * 64)))
    assert validate_lifecycle(a, events[:2])["simulated_state"] == "interrupted"
    with pytest.raises(ValueError):
        validate_lifecycle(a, events, previous_attempt_id=a.attempt_id, previous_terminal="partial")
    prior = UUID("d61f98d4-5dad-4d4a-8af7-77f949aee102")
    assert validate_lifecycle(a, events, previous_attempt_id=prior, previous_terminal="partial")[
        "resume_requires_new_attempt_uuid"
    ]
    partial = (
        Transition("planned", NOW),
        Transition("running", NOW),
        Transition("partial", NOW, error="interrupted"),
    )
    with pytest.raises(ValueError):
        validate_lifecycle(a, (*partial, Transition("running", NOW)))


def test_dry_run_no_network_credentials_or_writes(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import socket

    from labgdd.adapters.alpaca import Credentials

    def denied(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("forbidden dry-run side effect")

    monkeypatch.setattr(Credentials, "from_environment", denied)
    monkeypatch.setattr(socket.socket, "connect", denied)
    monkeypatch.setattr(Path, "write_text", denied)
    monkeypatch.setattr(Path, "write_bytes", denied)
    monkeypatch.setattr(Path, "mkdir", denied)
    assert main(["--dry-run"]) == 0
    document = json.loads(capsys.readouterr().out)
    assert document["execution_authorized"] is False and len(document["requests"]) == 62
    assert "provider_entitlement_rate_limits_licensing_costs_unverified" in document["blockers"]


def test_historical_availability_cannot_be_promoted(plan: AcquisitionPlan) -> None:
    a = replace(audit(plan), evidence_kind="retrospective_observations")
    assert a.summary()["availability_classification"] == "unknown_original_availability"
    assert not a.summary()["strict_pit_ready"]
    with pytest.raises(ValueError):
        replace(a, evidence_kind="independently_attested")


def test_per_session_calendar_fingerprint_uses_existing_provider(plan: AcquisitionPlan) -> None:
    from labgdd.adapters.calendar import xnys_snapshot

    for unit in (plan.requests[0], plan.requests[-1]):
        d = unit.request.start.date()
        assert unit.session_calendar_sha256 == xnys_snapshot(d, d).metadata["schedule_sha256"]


def test_explicit_edited_horizon_does_not_change_baseline(tmp_path: Path) -> None:
    from datetime import date

    from labgdd.adapters.calendar import xnys_snapshot

    study_path = ROOT / "config/ml_historical_protocol.proposed.toml"
    baseline = study_path.read_bytes()
    study = study_path.read_text(encoding="utf-8").replace(
        'start = "2026-09-01"', 'start = "2026-09-02"'
    )
    old_sha = "edbd70ec1d64a3a788450f96d4d185072ea32b9ad945d4cf05f4ee0df1289c2c"
    schedule = xnys_snapshot(date(2026, 9, 2), date(2026, 11, 27))
    study = study.replace(old_sha, str(schedule.metadata["schedule_sha256"]))
    changed = tmp_path / "study.toml"
    changed.write_text(study, encoding="utf-8")
    experiment = tmp_path / "experiment.toml"
    experiment.write_text(
        (ROOT / "config/ml_experiment_preregistration.proposed.toml")
        .read_text(encoding="utf-8")
        .replace('train_start = "2026-09-01"', 'train_start = "2026-09-02"'),
        encoding="utf-8",
    )
    p = build(study_path=changed, experiment_path=experiment)
    assert len(p.requests) == 61 and p.requests[0].session_id == "2026-09-02"
    assert study_path.read_bytes() == baseline and not p.execution_authorized


def test_retry_and_receipt_accounting_cannot_be_forged(plan: AcquisitionPlan) -> None:
    a = audit(plan)
    with pytest.raises(ValueError):
        replace(a, final_error="retry_exhausted", failed_page_attempts=0)
    p = page(plan, {}, next_token="next")
    p = replace(p, persisted_at=NOW + timedelta(seconds=1))
    second = page(plan, {}, ordinal=2, token="next")
    with pytest.raises(ValueError):
        PageAudit(plan.requests[0], ATTEMPT, (p, second), inspected_at=NOW + timedelta(minutes=1))


@pytest.mark.parametrize("case", ["mutable_memberships", "mutable_limitations", "reused_version"])
def test_scope_candidate_requires_immutable_distinct_version(
    plan: AcquisitionPlan, case: str
) -> None:
    from typing import cast

    u = plan.scope.universe
    if case == "mutable_memberships":
        changed = replace(u, memberships=cast(Any, list(u.memberships)))
    elif case == "mutable_limitations":
        m = replace(u.memberships[0], limitations=cast(Any, list(u.memberships[0].limitations)))
        changed = replace(u, memberships=(m, *u.memberships[1:]))
    else:
        changed = replace(
            u, universe_version="study-cohort-v1", membership_version="study-cohort-v1"
        )
    with pytest.raises(ValueError):
        replace(plan.scope, universe=changed)


@pytest.mark.parametrize("case", ["running_after_receipt", "unsupported_partial_reason"])
def test_lifecycle_clock_and_error_must_match_page_evidence(
    plan: AcquisitionPlan, case: str
) -> None:
    a = audit(plan)
    if case == "running_after_receipt":
        events = (
            Transition("planned", NOW),
            Transition("running", NOW + timedelta(seconds=1)),
            Transition("completed", NOW + timedelta(seconds=2), "a" * 64, a.fingerprint),
        )
    else:
        events = (
            Transition("planned", NOW),
            Transition("running", NOW),
            Transition("partial", NOW, error="retry_exhausted"),
        )
    with pytest.raises(ValueError):
        validate_lifecycle(a, events)


@pytest.mark.parametrize("case", ["resource_overflow", "future_receipt", "failure_after_terminal"])
def test_independent_review_rejections(plan: AcquisitionPlan, case: str) -> None:
    with pytest.raises(ValueError):
        if case == "resource_overflow":
            replace(plan.limits, max_http_attempts=2**63)
        elif case == "future_receipt":
            a = audit(plan)
            replace(
                a,
                pages=(
                    replace(
                        a.pages[0],
                        received_at=NOW + timedelta(days=1),
                        persisted_at=NOW + timedelta(days=1),
                    ),
                ),
            )
        elif case == "failure_after_terminal":
            replace(audit(plan), final_error="retry_exhausted", failed_page_attempts=3)


def test_resource_ceilings_are_explicit_identity_inputs(plan: AcquisitionPlan) -> None:
    changed = replace(plan, limits=replace(plan.limits, max_http_attempts=931))
    assert changed.fingerprint != plan.fingerprint
    limits = changed.document()["resource_limits"]
    assert isinstance(limits, dict) and limits["max_http_attempts"] == 931


def test_every_pagination_failure_has_a_partial_trace(plan: AcquisitionPlan) -> None:
    a = PageAudit(
        plan.requests[0],
        ATTEMPT,
        (page(plan, {}, token="unexpected"),),
        inspected_at=NOW + timedelta(minutes=1),
    )
    events = (
        Transition("planned", NOW),
        Transition("running", NOW),
        Transition("partial", NOW, error="invalid_pagination_chain"),
    )
    assert validate_lifecycle(a, events)["simulated_state"] == "partial"


@pytest.mark.parametrize("value", [0, -1, True, 1.5, float("nan"), 2**63])
def test_resource_integer_domain(plan: AcquisitionPlan, value: Any) -> None:
    with pytest.raises(ValueError):
        replace(plan.limits, max_http_attempts=value)


def test_derived_resource_overflow_is_rejected(plan: AcquisitionPlan) -> None:
    with pytest.raises(ValueError):
        replace(plan, limits=replace(plan.limits, raw_bytes_per_slot_max=2**63 - 1))


@pytest.mark.parametrize("case", ["planned_with_evidence", "future_transition", "future_commit"])
def test_inspection_cutoff_and_lifecycle_inventory(plan: AcquisitionPlan, case: str) -> None:
    a = audit(plan)
    with pytest.raises(ValueError):
        if case == "planned_with_evidence":
            validate_lifecycle(a, (Transition("planned", NOW),))
        elif case == "future_transition":
            validate_lifecycle(
                a,
                (
                    Transition("planned", NOW),
                    Transition("running", NOW),
                    Transition("partial", NOW + timedelta(days=1), error="interrupted"),
                ),
            )
        else:
            replace(a, pages=(replace(a.pages[0], persisted_at=NOW + timedelta(days=1)),))


def test_overlapping_pages_and_truncated_envelopes(plan: AcquisitionPlan) -> None:
    u = plan.requests[0]
    first = page(plan, payload(("AAPL",), u.request.start, 2), next_token="next")
    second = page(
        plan, payload(("AAPL",), u.request.start + timedelta(minutes=1), 2), ordinal=2, token="next"
    )
    result = PageAudit(u, ATTEMPT, (first, second), inspected_at=NOW).summary()
    assert result["transport_complete"] and result["valid_unique_slots"] == 3
    assert result["duplicate_observations"] == 1
    raw = b'{"bars":'
    broken = replace(first, payload=raw, payload_sha256=hashlib.sha256(raw).hexdigest())
    a = PageAudit(u, ATTEMPT, (broken,), inspected_at=NOW)
    assert not a.summary()["transport_complete"]
    events = (
        Transition("planned", NOW),
        Transition("running", NOW),
        Transition("partial", NOW, error="invalid_response_envelope"),
    )
    assert validate_lifecycle(a, events)["simulated_state"] == "partial"


def test_independent_calendar_partition_and_request_inventory(plan: AcquisitionPlan) -> None:
    # Independent civil-date expectations supplement the provider's schedule regeneration.
    sessions = {r.session_id: r for r in plan.requests}
    assert "2026-09-07" not in sessions and "2026-11-26" not in sessions
    assert sessions["2026-10-30"].request.start.hour == 13
    assert sessions["2026-11-02"].request.start.hour == 14
    assert sessions["2026-11-27"].request.end.hour == 18
    assert sum(r.expected_slots for r in plan.requests) == 720000
    assert sum(r.expected_slots == 11700 for r in plan.requests) == 61
    assert sum(r.expected_slots == 6300 for r in plan.requests) == 1
    assert [
        sum(s[3] == role for s in plan.study.sessions) for role in ("train", "validation", "test")
    ] == [33, 10, 19]
    for u in plan.requests:
        assert u.request.start <= NOW and u.request.end <= NOW
        assert (
            datetime.fromisoformat(u.request.parameters()["end"]) + timedelta(microseconds=1)
            == u.request.end
        )


@pytest.mark.parametrize(
    "error",
    [
        "http_401",
        "http_403",
        "redirect_rejected",
        "response_too_large",
        "invalid_retry_after",
        "retry_after_exceeds_budget",
        "storage_failed_uncommitted",
    ],
)
def test_existing_adapter_failure_codes_are_preserved(plan: AcquisitionPlan, error: str) -> None:
    a = PageAudit(
        plan.requests[0], ATTEMPT, (), inspected_at=NOW, final_error=error, failed_page_attempts=1
    )
    events = (
        Transition("planned", NOW),
        Transition("running", NOW),
        Transition("partial", NOW, error=error),
    )
    assert a.summary()["error"] == error
    assert validate_lifecycle(a, events)["simulated_state"] == "partial"
