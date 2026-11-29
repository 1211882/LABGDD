"""Deterministic synthetic timing; no record is authenticated historical availability."""

from dataclasses import replace
from datetime import timedelta
from typing import Any

import pytest

from labgdd.ml.availability import (
    AvailabilityEvidence,
    ReturnVintage,
    assess_availability,
    return_payload_sha256,
    select_vintage,
    vintage_inventory,
)
from labgdd.ml.decision_time import DecisionPolicy, simulate_decisions
from labgdd.ml.volatility import (
    HORIZONS,
    MINUTE,
    MLLineage,
    MLReturn,
    MLSession,
    build_synthetic_dataset,
)
from labgdd.processing.sector_execution import _digest
from tests.unit import test_ml_volatility as reference


def vintage(
    row: MLReturn,
    lineage: MLLineage,
    *,
    delay: int = 0,
    persist: int = 0,
    parent: str | None = None,
    nonce: str = "original",
) -> ReturnVintage:
    receipt = row.return_end + timedelta(seconds=delay)
    committed = receipt + timedelta(seconds=persist)
    row = replace(row, captured_at=receipt, available_at=committed)
    identity = _digest(
        (
            lineage.source.dataset_version,
            row.symbol,
            row.session_id,
            row.return_end,
            row.value,
            nonce,
            parent,
        )
    )
    evidence = AvailabilityEvidence(
        lineage.source,
        row.symbol,
        row.session_id,
        row.return_end - MINUTE,
        row.return_end,
        identity,
        return_payload_sha256(row),
        "synthetic_fixture",
        "iex",
        "derived_adjacent_return",
        (_digest((row.symbol, row.return_end - MINUTE)), _digest((row.symbol, row.return_end))),
        "original" if parent is None else "revised",
        parent,
        "simulated_latency",
        "synthetic_verified",
        "fixture://assumed-receipt-and-commit",
        _digest((identity, receipt, committed)),
        None,
        receipt,
        committed,
        committed,
        0,
        ("assumed latency; not historical evidence",),
    )
    return ReturnVintage(row, evidence)


def observation_set(s: MLSession, lineage: MLLineage, delay: int = 0) -> tuple[ReturnVintage, ...]:
    return tuple(vintage(r, lineage, delay=delay) for r in reference.returns(s))


def run(policy: DecisionPolicy, delay: int = 0) -> tuple[Any, ...]:
    s = reference.session()
    lineage = reference.lineage()
    return simulate_decisions(
        lineage,
        (s,),
        observation_set(s, lineage, delay),
        policy,
        label_snapshot_at=s.session_close + 10 * MINUTE,
        bar_evidence=raw_bars(s, lineage, delay),
    )


def find(rows: tuple[Any, ...], minute: int = 65, h: int = 5) -> Any:
    return next(
        r
        for r in rows
        if r.nominal_close == r.session.session_open + minute * MINUTE and r.horizon == h
    )


def test_zero_latency_policy_a_preserves_v1_finance_and_eligibility() -> None:
    s = reference.session()
    lineage = reference.lineage()
    obs = observation_set(s, lineage)
    rows = simulate_decisions(
        lineage,
        (s,),
        obs,
        DecisionPolicy("bar_close", 0, 0, 0, "fixture://zero"),
        label_snapshot_at=s.session_close + MINUTE,
    )
    baseline = build_synthetic_dataset(lineage, (s,), tuple(v.observation for v in obs))
    assert len(rows) == len(baseline) == 520
    for a, b in zip(rows, baseline, strict=True):
        assert a.features == b.features and a.target == b.target
        assert a.simulation_feature_eligible == b.feature_eligible
        assert (
            a.target_origin == b.origin
            and a.target_start == b.target_start
            and a.target_end == b.target_end
        )
        assert not a.strict_real_pit_eligible
        assert a.publication_status == "synthetic_experiment_not_published"


@pytest.mark.parametrize("h", HORIZONS)
def test_positive_latency_delayed_and_last_confirmed_have_distinct_clocks(h: int) -> None:
    a = find(run(DecisionPolicy("bar_close", 0, 0, 0, "fixture://20sec"), 20), h=h)
    b = find(run(DecisionPolicy("delayed", 30, 5, 0, "fixture://20sec"), 20), h=h)
    c = find(run(DecisionPolicy("last_confirmed", 0, 0, 2, "fixture://20sec"), 20), h=h)
    assert not a.simulation_feature_eligible
    assert b.simulation_feature_eligible and c.simulation_feature_eligible
    assert b.decision_at == b.nominal_close + timedelta(seconds=30)
    assert b.feature_event_end == b.nominal_close and b.target_origin == b.nominal_close + MINUTE
    assert c.feature_event_end == c.nominal_close - MINUTE and c.target_origin == c.nominal_close
    assert b.target_start > b.decision_at and c.target_start > c.decision_at
    assert b.feature_materialized_at <= b.decision_at
    assert b.target_end == b.target_origin + h * MINUTE
    assert a.sample_id != b.sample_id != c.sample_id


def test_out_of_order_and_variable_latency_preserve_deterministic_replay() -> None:
    s = reference.session()
    lineage = reference.lineage()
    obs = tuple(
        vintage(r, lineage, delay=120 if r.return_end == s.session_open + 67 * MINUTE else 0)
        for r in reference.returns(s)
    )
    policy = DecisionPolicy("bar_close", 0, 0, 0, "fixture://variable")
    a = simulate_decisions(
        lineage, (s,), obs, policy, label_snapshot_at=s.session_close + 10 * MINUTE
    )
    b = simulate_decisions(
        lineage, (s,), tuple(reversed(obs)), policy, label_snapshot_at=s.session_close + 10 * MINUTE
    )
    assert a == b
    assert not find(a, 68).simulation_feature_eligible
    assert find(a, 70).simulation_feature_eligible


def test_revision_selection_uses_explicit_known_chain_not_latest_capture() -> None:
    s = reference.session()
    lineage = reference.lineage()
    original = vintage(reference.returns(s)[59], lineage)
    revised = vintage(
        replace(original.observation, value=0.1),
        lineage,
        delay=600,
        parent=original.evidence.observation_id,
        nonce="correction",
    )
    assert select_vintage((revised, original), s.session_open + 65 * MINUTE) == original
    assert select_vintage((original, revised), s.session_open + 75 * MINUTE) == revised
    fork = vintage(
        replace(original.observation, value=0.2),
        lineage,
        delay=660,
        parent=original.evidence.observation_id,
        nonce="fork",
    )
    assert select_vintage((fork, original, revised), s.session_open + 80 * MINUTE) is None
    assert vintage_inventory((original, original)) == (original,)
    with pytest.raises(ValueError):
        vintage_inventory((revised,))
    cyclic = replace(
        revised,
        evidence=replace(
            revised.evidence, supersedes_observation_id=revised.evidence.observation_id
        ),
    )
    with pytest.raises(ValueError):
        vintage_inventory((original, cyclic))


def test_future_correction_changes_label_snapshot_but_not_historical_features() -> None:
    s = reference.session()
    lineage = reference.lineage()
    originals = observation_set(s, lineage)
    old = originals[69]
    correction = vintage(
        replace(old.observation, value=0.1),
        lineage,
        delay=1200,
        parent=old.evidence.observation_id,
        nonce="late-correction",
    )
    policy = DecisionPolicy("bar_close", 0, 0, 0, "fixture://correction")
    before = simulate_decisions(
        lineage,
        (s,),
        (*originals, correction),
        policy,
        label_snapshot_at=s.session_open + 85 * MINUTE,
    )
    after = simulate_decisions(
        lineage,
        (s,),
        (*originals, correction),
        policy,
        label_snapshot_at=s.session_open + 100 * MINUTE,
    )
    a, b = find(before, h=15), find(after, h=15)
    assert (
        a.features == b.features
        and a.feature_evidence_fingerprints == b.feature_evidence_fingerprints
    )
    assert a.target != b.target and a.target_available_at <= a.label_snapshot_at
    assert a.sample_id != b.sample_id


@pytest.mark.parametrize(
    "kind", ["historically_observed", "independently_attested", "provider_reported", "unknown"]
)
def test_claimed_verification_never_becomes_production_trust(kind: str) -> None:
    e = observation_set(reference.session(), reference.lineage())[65].evidence
    claim = replace(e, evidence_kind=kind, claimed_verification="claimed_verified")
    assessment = assess_availability(claim, e.bar_close + MINUTE)
    assert not assessment.simulation_eligible and not assessment.strict_real_pit_eligible
    assert assessment.reason == "independent_verification_mechanism_unavailable"
    with pytest.raises(ValueError):
        replace(assessment, simulation_eligible=True, reason=None)
    with pytest.raises(ValueError):
        replace(claim, claimed_verification="synthetic_verified")


def test_missing_provider_timestamp_is_not_missing_client_receipt_evidence() -> None:
    v = observation_set(reference.session(), reference.lineage())[65]
    assert v.evidence.provider_published_at is None
    assert assess_availability(v.evidence, v.evidence.bar_close).simulation_eligible
    unknown = replace(
        v.evidence, client_received_at=None, persisted_at=None, observation_available_at=None
    )
    assert not assess_availability(unknown, v.evidence.bar_close + MINUTE).simulation_eligible
    assert not assess_availability(v.evidence, v.evidence.bar_close).strict_real_pit_eligible


def test_materialization_and_uncertainty_are_explicit_assumptions() -> None:
    s = reference.session()
    lineage = reference.lineage()
    obs = tuple(
        replace(v, evidence=replace(v.evidence, uncertainty_seconds=10))
        for v in observation_set(s, lineage, 20)
    )
    a = simulate_decisions(
        lineage,
        (s,),
        obs,
        DecisionPolicy("delayed", 30, 5, 0, "fixture://uncertainty"),
        label_snapshot_at=s.session_close + MINUTE,
    )
    b = simulate_decisions(
        lineage,
        (s,),
        obs,
        DecisionPolicy("delayed", 35, 5, 0, "fixture://uncertainty"),
        label_snapshot_at=s.session_close + MINUTE,
    )
    assert find(a).feature_reason == "feature_materialization_after_decision"
    assert find(b).simulation_feature_eligible
    assert find(b).feature_materialized_at == find(b).decision_at


def test_missing_observation_and_staleness_never_fill_values() -> None:
    s = reference.session()
    lineage = reference.lineage()
    obs = tuple(
        v
        for v in observation_set(s, lineage)
        if v.observation.return_end != s.session_open + 65 * MINUTE
    )
    policy = DecisionPolicy("bar_close", 0, 0, 0, "fixture://missing")
    rows = simulate_decisions(
        lineage, (s,), obs, policy, label_snapshot_at=s.session_close + MINUTE
    )
    assert len(rows) == 520 and find(rows).features == (None,) * 12
    stale = find(run(DecisionPolicy("last_confirmed", 0, 0, 0, "fixture://no-staleness"), 20))
    assert stale.feature_event_end is None and not stale.simulation_feature_eligible


@pytest.mark.parametrize(
    "change",
    [
        {"horizon": 5.0},
        {"target_version": "old"},
        {"schema_version": "old"},
        {"features": (0.0,) * 12, "feature_reason": "missing"},
    ],
)
def test_candidate_records_cannot_substitute_contracts(change: dict[str, Any]) -> None:
    row = find(run(DecisionPolicy("bar_close", 0, 0, 0, "fixture://zero")))
    with pytest.raises(ValueError):
        replace(row, **change)


def test_evidence_substitution_and_real_input_fail_closed() -> None:
    s = reference.session()
    lineage = reference.lineage()
    v = observation_set(s, lineage)[65]
    with pytest.raises(ValueError):
        ReturnVintage(v.observation, replace(v.evidence, symbol="MSFT"))
    with pytest.raises(ValueError):
        ReturnVintage(replace(v.observation, value=0.1), v.evidence)
    with pytest.raises(ValueError):
        simulate_decisions(
            replace(lineage, input_authority="approved_expected_gold"),
            (s,),
            (v,),
            DecisionPolicy("bar_close", 0, 0, 0, "fixture://zero"),
            label_snapshot_at=s.session_close,
        )
    other = replace(
        v, evidence=replace(v.evidence, source=replace(lineage.source, dataset_version="other"))
    )
    with pytest.raises(ValueError):
        simulate_decisions(
            lineage,
            (s,),
            (other,),
            DecisionPolicy("bar_close", 0, 0, 0, "fixture://zero"),
            label_snapshot_at=s.session_close,
        )


@pytest.mark.parametrize(
    "kind,delay,stale",
    [
        ("bar_close", 1, 0),
        ("delayed", 0, 0),
        ("delayed", 60, 0),
        ("last_confirmed", 0, -1),
        ("unknown", 0, 0),
    ],
)
def test_unknown_or_unbounded_policy_fails(kind: str, delay: int, stale: int) -> None:
    with pytest.raises(ValueError):
        DecisionPolicy(kind, delay, 0, stale, "fixture://assumed")


def test_calendar_dst_early_close_and_all_horizon_boundaries() -> None:
    from datetime import date

    from labgdd.adapters.calendar import xnys_snapshot

    labels = {"2026-03-06", "2026-03-09", "2026-10-30", "2026-11-02", "2026-11-27"}
    calendar = xnys_snapshot(date(2026, 3, 6), date(2026, 11, 27))
    sessions = tuple(
        MLSession("AAPL", s.label, s.open, s.close) for s in calendar.sessions if s.label in labels
    )
    assert [s.session_open.hour for s in sessions] == [14, 13, 13, 14, 14]
    assert (sessions[-1].session_close - sessions[-1].session_open) / MINUTE == 210
    from labgdd.sector_policy import _canonical

    fields = ("provider", "version", "calendar", "timezone", "tzdata_version", "schedule_sha256")
    lineage = replace(
        reference.lineage(), calendar_json=_canonical({k: calendar.metadata[k] for k in fields})
    )
    obs = tuple(
        vintage(r, lineage, delay=20) for s in sessions for r in reference.returns(s)[-130:]
    )
    rows = simulate_decisions(
        lineage,
        sessions,
        obs,
        DecisionPolicy("delayed", 30, 0, 0, "fixture://calendar"),
        label_snapshot_at=sessions[-1].session_close + MINUTE,
    )
    for s in sessions:
        for h in HORIZONS:
            valid = next(
                r
                for r in rows
                if r.session == s
                and r.horizon == h
                and r.nominal_close == s.session_close - (h + 1) * MINUTE
            )
            assert (
                valid.target_origin == s.session_close - h * MINUTE
                and valid.target_end == s.session_close
            )
            assert valid.simulation_feature_eligible and valid.target is not None
            crossing = next(
                r
                for r in rows
                if r.session == s
                and r.horizon == h
                and r.nominal_close == s.session_close - h * MINUTE
            )
            assert crossing.target is None
        closing = next(r for r in rows if r.session == s and r.nominal_close == s.session_close)
        assert closing.feature_reason == "decision_after_session"


@pytest.mark.parametrize(
    "change",
    [
        {"feature_materialized_at": "invalid"},
        {"feature_materialized_at": reference.session().session_open},
        {"decision_at": reference.session().session_close},
        {"target_origin": reference.session().session_open},
        {"inventory_sha256": "invalid"},
        {"feature_event_end": reference.session().session_close},
    ],
)
def test_forged_temporal_provenance_is_rejected(change: dict[str, Any]) -> None:
    row = find(run(DecisionPolicy("bar_close", 0, 0, 0, "fixture://zero")))
    with pytest.raises(ValueError):
        replace(row, **change)


@pytest.mark.parametrize(
    "change",
    [
        {"provider_published_at": reference.session().session_close},
        {"client_received_at": reference.session().session_close},
        {"persisted_at": reference.session().session_close},
        {"observation_available_at": reference.session().session_open},
        {"uncertainty_seconds": True},
        {"uncertainty_seconds": -1},
        {"payload_sha256": "invalid"},
        {"schema_version": "unknown"},
        {"evidence_kind": "unknown-kind"},
    ],
)
def test_evidence_chronology_and_types_fail_closed(change: dict[str, Any]) -> None:
    e = observation_set(reference.session(), reference.lineage())[65].evidence
    with pytest.raises(ValueError):
        replace(e, **change)


def test_out_of_order_revision_requires_known_predecessor() -> None:
    s = reference.session()
    lineage = reference.lineage()
    base = reference.returns(s)[65]
    parent = vintage(base, lineage, delay=20)
    child = vintage(
        replace(base, value=0.1),
        lineage,
        delay=10,
        parent=parent.evidence.observation_id,
        nonce="earlier-receipt",
    )
    assert select_vintage((parent, child), base.return_end + timedelta(seconds=15)) is None
    assert select_vintage((child, parent), base.return_end + timedelta(seconds=30)) == child


def test_label_financial_value_does_not_prove_materialization_by_cutoff() -> None:
    s = reference.session()
    lineage = reference.lineage()
    row = find(
        simulate_decisions(
            lineage,
            (s,),
            observation_set(s, lineage, 20),
            DecisionPolicy("delayed", 30, 5, 0, "fixture://label-time"),
            label_snapshot_at=s.session_open + 71 * MINUTE + timedelta(seconds=20),
        )
    )
    assert row.target is not None and row.target_available_at > row.label_snapshot_at
    assert not row.simulation_label_eligible


def test_completely_absent_symbol_stays_in_expected_grid() -> None:
    s = reference.session()
    other = replace(s, symbol="MSFT")
    lineage = reference.lineage()
    rows = simulate_decisions(
        lineage,
        (s, other),
        observation_set(s, lineage),
        DecisionPolicy("bar_close", 0, 0, 0, "fixture://absent"),
        label_snapshot_at=s.session_close + MINUTE,
    )
    absent = [r for r in rows if r.session.symbol == "MSFT"]
    assert len(rows) == 1040 and len(absent) == 520
    assert all(not r.simulation_feature_eligible and r.target is None for r in absent)


def test_new_clocks_preserve_explicit_history_warmup() -> None:
    a = run(DecisionPolicy("bar_close", 0, 0, 0, "fixture://warmup"))
    b = run(DecisionPolicy("delayed", 30, 0, 0, "fixture://warmup"), 20)
    c = run(DecisionPolicy("last_confirmed", 0, 0, 2, "fixture://warmup"), 20)
    assert (
        min(r.nominal_close for r in a if r.simulation_feature_eligible)
        == a[0].session.session_open + 61 * MINUTE
    )
    assert (
        min(r.nominal_close for r in b if r.simulation_feature_eligible)
        == b[0].session.session_open + 61 * MINUTE
    )
    assert (
        min(r.nominal_close for r in c if r.simulation_feature_eligible)
        == c[0].session.session_open + 62 * MINUTE
    )


@pytest.mark.parametrize("bad", ["feed", "opening_return"])
def test_scope_and_opening_contract_cannot_be_hidden_by_label_cutoff(bad: str) -> None:
    s = reference.session()
    lineage = reference.lineage()
    r = reference.returns(s)[0]
    if bad == "opening_return":
        r = replace(r, value=0.01, eligible=True, reason=None)
    v = vintage(r, lineage)
    if bad == "feed":
        v = replace(v, evidence=replace(v.evidence, feed="sip"))
    with pytest.raises(ValueError):
        simulate_decisions(
            lineage,
            (s,),
            (v,),
            DecisionPolicy("bar_close", 0, 0, 0, "fixture://invalid"),
            label_snapshot_at=s.session_open,
        )


def raw_bars(s: MLSession, lineage: MLLineage, delay: int = 0) -> tuple[AvailabilityEvidence, ...]:
    result = []
    for r in reference.returns(s):
        e = vintage(r, lineage, delay=delay).evidence
        result.append(
            replace(
                e,
                observation_kind="minute_bar",
                underlying_observation_ids=(),
                observation_id=_digest(("raw-bar", s.symbol, r.return_end)),
                payload_sha256=_digest(("synthetic-raw-close", s.symbol, r.return_end)),
            )
        )
    return tuple(result)


def test_late_raw_close_blocks_both_returns_without_cherry_picking_older_window() -> None:
    s = reference.session()
    lineage = reference.lineage()
    receipts = {
        s.session_open + i * MINUTE: s.session_open
        + i * MINUTE
        + timedelta(seconds=120 if i == 67 else 0)
        for i in range(131)
    }
    vs = tuple(
        vintage(
            r,
            lineage,
            delay=int(
                (
                    max(receipts[r.return_end - MINUTE], receipts[r.return_end]) - r.return_end
                ).total_seconds()
            ),
        )
        for r in reference.returns(s)
    )
    bars = tuple(
        replace(
            e,
            client_received_at=receipts[e.bar_close],
            persisted_at=receipts[e.bar_close],
            observation_available_at=receipts[e.bar_close],
        )
        for e in raw_bars(s, lineage)
    )
    policy = DecisionPolicy("last_confirmed", 0, 0, 2, "fixture://coupled-raw-close-delay")
    rows = simulate_decisions(
        lineage,
        (s,),
        vs,
        policy,
        label_snapshot_at=s.session_close + 10 * MINUTE,
        bar_evidence=bars,
    )
    at68 = find(rows, 68)
    assert at68.feature_event_end == s.session_open + 68 * MINUTE
    assert not at68.simulation_feature_eligible
    assert find(rows, 70).simulation_feature_eligible
    # Raw confirmations arriving in another physical order cannot change the decision.
    replay = simulate_decisions(
        lineage,
        (s,),
        tuple(reversed(vs)),
        policy,
        label_snapshot_at=s.session_close + 10 * MINUTE,
        bar_evidence=tuple(reversed(bars)),
    )
    assert rows == replay and not at68.strict_real_pit_eligible


def test_return_availability_cannot_stand_in_for_missing_raw_bar_confirmation() -> None:
    s = reference.session()
    lineage = reference.lineage()
    policy = DecisionPolicy("last_confirmed", 0, 0, 2, "fixture://missing-raw-confirmation")
    rows = simulate_decisions(
        lineage,
        (s,),
        observation_set(s, lineage),
        policy,
        label_snapshot_at=s.session_close + MINUTE,
    )
    assert all(not r.simulation_feature_eligible for r in rows)
    assert find(rows).feature_event_end is None


def test_raw_confirmation_source_substitution_and_conflicting_id_are_rejected() -> None:
    s = reference.session()
    lineage = reference.lineage()
    e = raw_bars(s, lineage)[65]
    args = dict(label_snapshot_at=s.session_close + MINUTE)
    policy = DecisionPolicy("last_confirmed", 0, 0, 2, "fixture://bad-raw-confirmation")
    with pytest.raises(ValueError):
        simulate_decisions(
            lineage,
            (s,),
            observation_set(s, lineage),
            policy,
            bar_evidence=(replace(e, source=replace(e.source, dataset_version="other")),),
            **args,
        )
    shifted = replace(
        e,
        client_received_at=e.bar_close + MINUTE,
        persisted_at=e.bar_close + MINUTE,
        observation_available_at=e.bar_close + MINUTE,
    )
    with pytest.raises(ValueError):
        simulate_decisions(
            lineage, (s,), observation_set(s, lineage), policy, bar_evidence=(e, shifted), **args
        )
