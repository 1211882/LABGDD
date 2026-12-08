"""Offline fixtures for delivery; no new provider requests or approved authority."""

import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from labgdd.adapters.alpaca import Credentials
from labgdd.ml.volatility import HORIZONS
from scripts import acquire_delivery_inventory as acquisition
from scripts import delivery_sprint as delivery
from tests.integration.test_acquisition_execution import Stream, Transport


def test_inventory_excludes_existing_and_holdout() -> None:
    requests = acquisition.inventory_requests(
        acquisition.ROOT / "docs/delivery/ACQUISITION_INVENTORY.proposed.json"
    )
    assert len(requests) == 40
    assert all(r.symbols == ("AAPL", "MSFT") and r.start.month < 11 for r in requests)
    assert not {r.start.date().isoformat() for r in requests} & {
        "2026-09-14",
        "2026-09-15",
        "2026-10-30",
    }


def test_no_live_effect_without_execution_confirmation() -> None:
    with pytest.raises(PermissionError):
        acquisition.run()


def test_tampered_inventory_rejected(tmp_path: Path) -> None:
    path = tmp_path / "inventory.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="hash_mismatch"):
        acquisition.inventory_requests(path)


def test_provider_failure_stops_inventory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = acquisition.ROOT
    shutil.copytree(source / "config", tmp_path / "config")
    (tmp_path / "docs/delivery").mkdir(parents=True)
    shutil.copyfile(
        source / "docs/delivery/ACQUISITION_INVENTORY.proposed.json",
        tmp_path / "docs/delivery/ACQUISITION_INVENTORY.proposed.json",
    )
    monkeypatch.setattr(acquisition, "ROOT", tmp_path)
    monkeypatch.setattr(acquisition, "load_credentials", lambda _: Credentials("dummy", "dummy"))
    transport = Transport([Stream(b'{"error":"fixture-forbidden"}', 403)])
    monkeypatch.setattr(acquisition, "AlpacaStreamTransport", lambda *args: transport)
    result = acquisition.run(authorized=True)
    assert result["status"] == "partial" and result["http_attempts"] == 1
    document = json.loads((Path(str(result["root"])) / "manifest.json").read_text())
    assert document["error"] == "http_403" and document["logical_requests"] == 1
    assert len(transport.calls) == 1


def fixture_returns(session: str = "2026-09-15") -> list[dict[str, object]]:
    opening = datetime.fromisoformat(session + "T13:30:00+00:00")
    return [
        {
            "symbol": "AAPL",
            "sector": "Technology",
            "session_id": session,
            "session_open": opening,
            "session_close": opening + timedelta(minutes=390),
            "return_end": opening + timedelta(minutes=i),
            "eligible": i > 1,
            "close_to_close_log_return": (0.001 + i * 0.000001 if i > 1 else None),
        }
        for i in range(1, 391)
    ]


def test_features_keep_unknown_availability_and_future_separate() -> None:
    rows = delivery.feature_candidates(fixture_returns())
    assert len(rows) == 1560 and sum(r["retrospective_eligible"] for r in rows) == 1210
    assert not any(r["strict_pit_eligible"] for r in rows)
    assert all(r["feature_available_at"] is None for r in rows)
    row = next(r for r in rows if r["retrospective_eligible"])
    assert row["feature_window_end"] == row["origin"] < row["target_start"] <= row["target_end"]


def test_no_fit_on_single_training_session_or_unknown_assumption() -> None:
    rows = delivery.feature_candidates(fixture_returns() + fixture_returns("2026-10-30"))
    models, predictions, metrics = delivery.evaluate_development(rows, counterfactual=True)
    assert not predictions and not metrics and all(m["status"] == "BLOCKED" for m in models)
    models, _, _ = delivery.evaluate_development(rows)
    assert all(m["reason"] == "retrospective_assumption_not_enabled" for m in models)


def test_final_holdout_not_read_as_candidates() -> None:
    with pytest.raises(ValueError, match="final_holdout"):
        delivery.feature_candidates(fixture_returns("2026-11-02"))


def test_missing_snapshot_is_not_zero_records(tmp_path: Path) -> None:
    text = delivery.metrics_text(tmp_path / "absent.json")
    assert "snapshot_available 0" in text and "records_processed_total" not in text


def test_replay_duplicates_are_transport_copies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    opening = datetime(2026, 9, 15, 13, 30, tzinfo=UTC)
    bars = [
        {
            "symbol": "AAPL",
            "event_time": opening + timedelta(minutes=i),
            "selected_observation_id": str(i),
            "open": 100,
            "high": 101,
            "low": 99,
            "close": 100,
            "volume": 1,
        }
        for i in range(20)
    ]
    monkeypatch.setattr(delivery, "load_evidence", lambda *args: (bars, [], {}))
    state = delivery.replay(
        tmp_path / "metrics.json", capacity=2, duplicate_every=5, consumer_delay=0
    )
    assert state["processed"] == 20 and state["received"] == 24 and state["duplicates"] == 4
    assert state["queue_peak"] <= 2 and state["success"]
    events = [json.loads(line) for line in Path(state["event_log"]).read_text().splitlines()]
    assert all(
        datetime.fromisoformat(r["replay_received_at"]) > datetime.fromisoformat(r["event_time"])
        for r in events
    )


def test_training_statistics_ignore_validation_targets_and_use_paired_samples() -> None:
    rows = delivery.feature_candidates(
        fixture_returns("2026-09-15")
        + fixture_returns("2026-09-16")
        + fixture_returns("2026-10-30")
    )
    models, predictions, metrics = delivery.evaluate_development(rows, counterfactual=True)
    changed = [
        dict(r, target=r["target"] * 10)
        if r["target"] is not None and r["session_id"] == "2026-10-30"
        else r
        for r in rows
    ]
    models2, _, _ = delivery.evaluate_development(changed, counterfactual=True)
    assert [(m.get("training_mean"), m.get("means"), m.get("coefficients")) for m in models] == [
        (m.get("training_mean"), m.get("means"), m.get("coefficients")) for m in models2
    ]
    for h in HORIZONS:
        paired = [r for r in predictions if r["horizon"] == h and r["paired_evaluation_eligible"]]
        sets = [
            {r["sample_id"] for r in paired if r["model"] == k}
            for k in ("persistence", "training_mean", "intraday_har_ols")
        ]
        assert sets[0] == sets[1] == sets[2]
        counts = {m["samples"] for m in metrics if m["horizon"] == h and m["symbol"] == "ALL"}
        assert len(counts) <= 1
    assert not any(m["final_test_evaluated"] for m in models)


def test_replay_conflict_fails_closed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    time = datetime(2026, 9, 15, 13, 30, tzinfo=UTC)
    bar = dict(
        symbol="AAPL",
        event_time=time,
        selected_observation_id="fixture",
        open=100,
        high=101,
        low=99,
        close=100,
        volume=1,
    )
    monkeypatch.setattr(delivery, "load_evidence", lambda *a: ([bar, dict(bar, close=101)], [], {}))
    with pytest.raises(ValueError, match="conflicting_replay"):
        delivery.replay(tmp_path / "snapshot.json", consumer_delay=0)
    result = json.loads((tmp_path / "snapshot.json").read_text())
    assert result["success"] is False and result["failures"] > 0 and result["running"] is False


def test_replay_zero_duration_preserves_conflict(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    time = datetime(2026, 9, 15, 13, 30, tzinfo=UTC)
    bar = dict(
        symbol="AAPL",
        event_time=time,
        selected_observation_id="fixture",
        open=100,
        high=101,
        low=99,
        close=100,
        volume=1,
    )
    monkeypatch.setattr(delivery, "load_evidence", lambda *a: ([bar, dict(bar, close=101)], [], {}))
    monkeypatch.setattr("time.monotonic", lambda: 1.0)
    with pytest.raises(ValueError, match="conflicting_replay_observation"):
        delivery.replay(tmp_path / "snapshot.json", consumer_delay=0)
    result = json.loads((tmp_path / "snapshot.json").read_text())
    assert result["success"] is False and result["failures"] > 0
    assert result["duration_seconds"] == 0 and result["records_per_second"] is None
