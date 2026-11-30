"""Independent causal and financial adversaries; no real market evidence or models."""

from dataclasses import replace
from datetime import timedelta, timezone

import pytest

from labgdd.ml.decision_time import DecisionPolicy, simulate_decisions
from labgdd.ml.volatility import MINUTE, MLLineage, MLReturn, MLSession
from labgdd.processing.sector_execution import _digest
from tests.unit import test_ml_evidence as fixtures
from tests.unit import test_ml_volatility as reference


def test_latest_raw_fork_cannot_recover_an_older_complete_window() -> None:
    s, lineage = reference.session(), reference.lineage()
    raw = fixtures.raw_bars(s, lineage)
    root = raw[64]
    fork = replace(root, observation_id=_digest(("independent-root", root.observation_id)))
    rows = simulate_decisions(
        lineage,
        (s,),
        fixtures.observation_set(s, lineage),
        DecisionPolicy("last_confirmed", 0, 0, 5, "fixture://raw-fork-review"),
        label_snapshot_at=s.session_close + MINUTE,
        bar_evidence=(*raw, fork),
    )
    row = fixtures.find(rows)
    assert row.feature_event_end == root.bar_close
    assert not row.simulation_feature_eligible


@pytest.mark.parametrize("bad", ["dangling", "cycle"])
def test_raw_revision_graph_must_be_validated(bad: str) -> None:
    s, lineage = reference.session(), reference.lineage()
    raw = fixtures.raw_bars(s, lineage)
    root = raw[64]
    revised = replace(
        root,
        revision_kind="revised",
        supersedes_observation_id=(root.observation_id if bad == "cycle" else "f" * 64),
    )
    with pytest.raises(ValueError):
        simulate_decisions(
            lineage,
            (s,),
            fixtures.observation_set(s, lineage),
            DecisionPolicy("last_confirmed", 0, 0, 5, "fixture://raw-graph-review"),
            label_snapshot_at=s.session_close + MINUTE,
            bar_evidence=(*raw[:64], revised, *raw[65:]),
        )


def test_confirmation_itself_must_precede_feature_materialization() -> None:
    s, lineage = reference.session(), reference.lineage()
    raw = fixtures.raw_bars(s, lineage)
    latest = raw[64]
    received = latest.bar_close + timedelta(seconds=20)
    latest = replace(
        latest,
        client_received_at=received,
        persisted_at=received,
        observation_available_at=received,
    )
    rows = simulate_decisions(
        lineage,
        (s,),
        fixtures.observation_set(s, lineage),
        DecisionPolicy("last_confirmed", 20, 5, 0, "fixture://confirmation-compute"),
        label_snapshot_at=s.session_close + MINUTE,
        bar_evidence=(*raw[:64], latest, *raw[65:]),
    )
    row = fixtures.find(rows)
    assert row.feature_event_end == latest.bar_close
    assert not row.simulation_feature_eligible
    assert row.feature_reason == "feature_materialization_after_decision"


@pytest.mark.parametrize("field", ["decision_at", "target_origin"])
def test_equal_instant_with_non_utc_representation_is_rejected(field: str) -> None:
    row = fixtures.find(fixtures.run(DecisionPolicy("bar_close", 0, 0, 0, "fixture://utc")))
    with pytest.raises(ValueError):
        replace(row, **{field: getattr(row, field).astimezone(timezone(timedelta(hours=1)))})


def test_ineligible_candidate_cannot_hide_malformed_materialization_time() -> None:
    row = fixtures.find(fixtures.run(DecisionPolicy("bar_close", 0, 0, 0, "fixture://late"), 20))
    assert not row.simulation_feature_eligible
    with pytest.raises(ValueError):
        replace(row, feature_materialized_at="malformed")


@pytest.mark.parametrize("field", ["provider", "feed"])
def test_revision_cannot_change_provider_or_feed(field: str) -> None:
    from labgdd.ml.availability import vintage_inventory

    s, lineage = reference.session(), reference.lineage()
    root = fixtures.observation_set(s, lineage)[64]
    child = fixtures.vintage(
        replace(root.observation, value=0.004),
        lineage,
        parent=root.evidence.observation_id,
        nonce="review-child",
    )
    changed = (
        replace(child.evidence, provider="substituted")
        if field == "provider"
        else replace(child.evidence, feed="substituted")
    )
    child = replace(child, evidence=changed)
    with pytest.raises(ValueError):
        vintage_inventory((root, child))


def close_path_fixture() -> tuple[MLSession, MLLineage, tuple[MLReturn, ...], dict[int, float]]:
    # Returns are independently derived from positive prices, not production feature helpers.
    from math import exp, log, sin

    s, lineage = reference.session(), reference.lineage()
    closes = {i: 100.0 * exp(0.000002 * i * i + 0.002 * sin(i / 4)) for i in range(1, 131)}
    rows = tuple(
        MLReturn(
            s.symbol,
            s.session_id,
            s.session_open + i * MINUTE,
            log(closes[i] / closes[i - 1]) if i > 1 else None,
            i > 1,
            None,
            None,
            None if i > 1 else "missing_previous_bar",
        )
        for i in range(1, 131)
    )
    return s, lineage, rows, closes


@pytest.mark.parametrize("kind", ["bar_close", "delayed", "last_confirmed"])
def test_independent_close_path_oracle_all_horizons_and_boundaries(kind: str) -> None:
    from math import fsum, log, sqrt

    from labgdd.ml.volatility import HORIZONS

    s, lineage, observations, closes = close_path_fixture()
    latency = 0 if kind == "bar_close" else 20
    policy = DecisionPolicy(
        kind,
        30 if kind == "delayed" else 0,
        5 if kind == "delayed" else 0,
        1 if kind == "last_confirmed" else 0,
        "fixture://independent-closes",
    )
    vs = tuple(fixtures.vintage(r, lineage, delay=latency) for r in observations)
    bars = fixtures.raw_bars(s, lineage, latency)
    before = simulate_decisions(
        lineage, (s,), vs, policy, label_snapshot_at=s.session_close + MINUTE, bar_evidence=bars
    )
    replay = simulate_decisions(
        lineage,
        (s,),
        tuple(reversed(vs)),
        policy,
        label_snapshot_at=s.session_close + MINUTE,
        bar_evidence=tuple(reversed(bars)),
    )
    assert before == replay and len(before) == 130 * 4
    for row in before:
        i = int((row.nominal_close - s.session_open) / MINUTE)
        f = i - (kind == "last_confirmed")
        a = i + (kind == "delayed")
        assert row.target_origin == s.session_open + a * MINUTE
        assert row.target_start >= row.decision_at + MINUTE - timedelta(
            seconds=policy.delay_seconds
        )
        feature_ok = f >= 61 and row.decision_at <= s.session_close
        assert row.simulation_feature_eligible == feature_ok
        if feature_ok:
            returns = [log(closes[j] / closes[j - 1]) for j in range(f - 59, f + 1)]
            variance = [fsum(v * v for v in returns[-h:]) for h in HORIZONS]
            mean = fsum(returns[-5:]) / 5
            expected = (
                returns[-1],
                *(sqrt(v) for v in variance),
                *variance,
                mean,
                sqrt(fsum((v - mean) ** 2 for v in returns[-5:]) / 4),
                f / 130,
            )
            assert row.features == pytest.approx(expected, abs=1e-12, rel=1e-10)
        else:
            assert row.features == (None,) * 12
        if a + row.horizon <= 130:
            expected_target = sqrt(
                fsum(log(closes[j] / closes[j - 1]) ** 2 for j in range(a + 1, a + row.horizon + 1))
            )
            assert row.target == pytest.approx(expected_target, abs=1e-12, rel=1e-10)
            assert row.simulation_label_eligible
        else:
            assert row.target is None and not row.simulation_label_eligible
        assert not row.strict_real_pit_eligible


@pytest.mark.parametrize("after_us", [0, 1])
@pytest.mark.parametrize("kind", ["bar_close", "delayed"])
def test_availability_decision_boundary_at_one_microsecond(kind: str, after_us: int) -> None:
    s, lineage = reference.session(), reference.lineage()
    policy = DecisionPolicy(kind, 30 if kind == "delayed" else 0, 0, 0, "fixture://microsecond")
    vs = fixtures.observation_set(s, lineage)
    root = vs[64]
    receipt = policy.decision_at(root.observation.return_end) + timedelta(microseconds=after_us)
    revised = replace(
        root,
        observation=replace(root.observation, captured_at=receipt, available_at=receipt),
        evidence=replace(
            root.evidence,
            client_received_at=receipt,
            persisted_at=receipt,
            observation_available_at=receipt,
        ),
    )
    rows = simulate_decisions(
        lineage,
        (s,),
        (*vs[:64], revised, *vs[65:]),
        policy,
        label_snapshot_at=s.session_close + MINUTE,
    )
    assert fixtures.find(rows).simulation_feature_eligible == (after_us == 0)


def test_raw_child_arriving_before_parent_cannot_select_an_easier_window() -> None:
    s, lineage = reference.session(), reference.lineage()
    raw = fixtures.raw_bars(s, lineage)
    root = raw[64]
    later = root.bar_close + MINUTE
    parent = replace(
        root, client_received_at=later, persisted_at=later, observation_available_at=later
    )
    child = replace(
        root,
        observation_id=_digest(("child", root.observation_id)),
        revision_kind="revised",
        supersedes_observation_id=root.observation_id,
    )
    vs = fixtures.observation_set(s, lineage)
    policy = DecisionPolicy("last_confirmed", 0, 0, 5, "fixture://raw-parent-late")
    rows = simulate_decisions(
        lineage,
        (s,),
        vs,
        policy,
        label_snapshot_at=s.session_close + MINUTE,
        bar_evidence=(*raw[:64], parent, child, *raw[65:]),
    )
    row = fixtures.find(rows)
    assert row.feature_event_end == root.bar_close and not row.simulation_feature_eligible
    assert row.feature_reason == "ambiguous_or_unconfirmed_raw_bar"


def test_embargo_bound_is_no_shared_return_bound_for_every_staleness_and_delay() -> None:
    for staleness in range(61):
        for delay in range(60):
            # Seconds relative to a training cutoff at zero. Latest allowed stale F.
            decision = (60 + staleness) * 60
            first_return_end = decision - delay - staleness * 60 - 59 * 60
            assert first_return_end > 0
    # A blanket sixty-minute bound does not work for a stale clock.
    assert 60 * 60 - 59 - 2 * 60 - 59 * 60 <= 0


@pytest.mark.parametrize(
    "mode", ["same_time", "unknown_parent", "manifest", "cycle", "conflicting_identity"]
)
def test_independent_revision_graph_adversaries(mode: str) -> None:
    from labgdd.ml.availability import select_vintage, vintage_inventory

    s, lineage = reference.session(), reference.lineage()
    root = fixtures.observation_set(s, lineage)[64]
    child = fixtures.vintage(
        replace(root.observation, value=0.004),
        lineage,
        parent=root.evidence.observation_id,
        nonce="independent-child",
    )
    decision = root.observation.return_end
    if mode == "same_time":
        assert select_vintage((child, root), decision) == child
        assert select_vintage((root, child), decision) == child
    elif mode == "unknown_parent":
        root = replace(
            root,
            observation=replace(root.observation, captured_at=None, available_at=None),
            evidence=replace(
                root.evidence,
                client_received_at=None,
                persisted_at=None,
                observation_available_at=None,
            ),
        )
        assert select_vintage((child, root), decision) is None
    else:
        if mode == "manifest":
            child = replace(
                child,
                evidence=replace(
                    child.evidence, source=replace(child.evidence.source, manifest_sha256="f" * 64)
                ),
            )
        elif mode == "cycle":
            root = replace(
                root,
                evidence=replace(
                    root.evidence,
                    revision_kind="revised",
                    supersedes_observation_id=child.evidence.observation_id,
                ),
            )
        else:
            child = replace(
                child, evidence=replace(child.evidence, observation_id=root.evidence.observation_id)
            )
        with pytest.raises(ValueError):
            vintage_inventory((root, child))


@pytest.mark.parametrize("delay", [0, 59])
@pytest.mark.parametrize("after_us", [0, 1])
def test_raw_confirmation_exact_boundary(delay: int, after_us: int) -> None:
    s, lineage = reference.session(), reference.lineage()
    raw = fixtures.raw_bars(s, lineage)
    e = raw[64]
    policy = DecisionPolicy("last_confirmed", delay, 0, 0, "fixture://raw-boundary")
    receipt = policy.decision_at(e.bar_close) + timedelta(microseconds=after_us)
    e = replace(
        e, client_received_at=receipt, persisted_at=receipt, observation_available_at=receipt
    )
    rows = simulate_decisions(
        lineage,
        (s,),
        fixtures.observation_set(s, lineage),
        policy,
        label_snapshot_at=s.session_close + MINUTE,
        bar_evidence=(*raw[:64], e, *raw[65:]),
    )
    assert fixtures.find(rows).simulation_feature_eligible == (after_us == 0)


@pytest.mark.parametrize("raw_chain", [False, True])
def test_materialization_waits_for_revision_parent_evidence(raw_chain: bool) -> None:
    s, lineage = reference.session(), reference.lineage()
    vs = fixtures.observation_set(s, lineage)
    raw = fixtures.raw_bars(s, lineage)
    later = s.session_open + 65 * MINUTE + timedelta(seconds=20)
    if raw_chain:
        root = raw[64]
        parent = replace(
            root, client_received_at=later, persisted_at=later, observation_available_at=later
        )
        child = replace(
            root,
            observation_id=_digest(("raw-child-time", root.observation_id)),
            revision_kind="revised",
            supersedes_observation_id=root.observation_id,
        )
        raw = (*raw[:64], parent, child, *raw[65:])
    else:
        root_return = vs[64]
        child_return = fixtures.vintage(
            replace(root_return.observation, value=0.004),
            lineage,
            parent=root_return.evidence.observation_id,
            nonce="child-compute",
        )
        parent_return = replace(
            root_return,
            observation=replace(root_return.observation, captured_at=later, available_at=later),
            evidence=replace(
                root_return.evidence,
                client_received_at=later,
                persisted_at=later,
                observation_available_at=later,
            ),
        )
        vs = (*vs[:64], parent_return, child_return, *vs[65:])
    policy = DecisionPolicy(
        "last_confirmed" if raw_chain else "delayed", 20, 5, 0, "fixture://revision-closure-compute"
    )
    rows = simulate_decisions(
        lineage, (s,), vs, policy, label_snapshot_at=s.session_close + MINUTE, bar_evidence=raw
    )
    row = fixtures.find(rows)
    assert not row.simulation_feature_eligible
    assert row.feature_materialized_at == later + timedelta(seconds=5)
