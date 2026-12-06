"""Synthetic streamed pilot execution; no credentials or real transport."""

import json
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from labgdd.adapters.bronze import sha256
from labgdd.ml.acquisition_execution import RuntimeLimits, _execute_synthetic, inspect_execution
from labgdd.ml.acquisition_pilot import (
    PilotPlan,
    PilotSelection,
    approval_checklist,
    execute_production,
    load_pilot,
)
from tests.unit.test_acquisition_readiness import ROOT, build, payload

EXECUTION = UUID("5acdfd16-968c-42c9-b9a6-085f63464c18")


class FakeClock:
    def __init__(self) -> None:
        self.base = datetime.now(UTC)
        self.tick = 0.0

    def utc(self) -> datetime:
        self.tick += 0.00001
        return self.base + timedelta(seconds=self.tick)

    def monotonic(self) -> float:
        return self.tick

    def sleep(self, seconds: float) -> None:
        self.tick += seconds


class Stream:
    def __init__(self, body: bytes, status: int = 200, headers: Mapping[str, str] | None = None):
        self.body, self.status, self.headers = body, status, headers or {}
        self.position = 0
        self.complete = False
        self.closed = False

    def read(self, maximum_bytes: int) -> bytes:
        result = self.body[self.position : self.position + maximum_bytes]
        self.position += len(result)
        self.complete = self.position == len(self.body)
        return result

    def close(self) -> None:
        self.closed = True


class Transport:
    def __init__(self, replies: Sequence[Stream | Exception]):
        self.replies = iter(replies)
        self.calls: list[dict[str, str]] = []
        self.timeouts: list[float] = []

    def open(self, parameters: Mapping[str, str], timeout: float) -> Stream:
        self.calls.append(dict(parameters))
        self.timeouts.append(timeout)
        reply = next(self.replies)
        if isinstance(reply, Exception):
            raise reply
        return reply


@pytest.fixture(scope="module")
def pilot() -> PilotPlan:
    return PilotPlan(build(), PilotSelection(("2026-09-15",), ("AAPL", "MSFT")))


def response(
    pilot: PilotPlan, token: str | None = None, *, minutes: int = 2, status: int = 200
) -> Stream:
    u = pilot.requests[0]
    return Stream(
        json.dumps(
            {"bars": payload(u.request.symbols, u.request.start, minutes), "next_page_token": token}
        ).encode(),
        status,
    )


def run(
    tmp_path: Path, pilot: PilotPlan, replies: Sequence[Stream | Exception], **changes: Any
) -> tuple[Any, Transport, FakeClock]:
    transport, clock = Transport(replies), FakeClock()
    args: dict[str, Any] = dict(
        execution_id=EXECUTION,
        output_root=tmp_path,
        settings_path=ROOT / "config/project.toml",
        limits=RuntimeLimits(),
        transport=transport,
        clock=clock,
    )
    args.update(changes)
    return _execute_synthetic(pilot, **args), transport, clock


def test_complete_raw_capture_and_inspection(tmp_path: Path, pilot: PilotPlan) -> None:
    result, transport, clock = run(tmp_path, pilot, [response(pilot)])
    assert result.status == "complete", result.error
    assert result.attempts == 1 and result.transport_dispatches == len(transport.calls) == 1
    assert result.manifest is not None
    report = inspect_execution(
        result.manifest, sha256(result.manifest), pilot, RuntimeLimits(), inspected_at=clock.utc()
    )
    assert report["status"] == "complete" and not report["publication_authorized"]
    d = json.loads(result.manifest.read_text())
    bronze = result.root / d["results"][0]["manifest"]
    b = json.loads(bronze.read_text())
    assert b["observations"] == 4 and b["missing_regular_symbol_minutes"] == 776
    attempt = json.loads((result.root / "attempt-000001.json").read_text())
    assert attempt["original_historical_availability"] == "unknown"
    assert datetime.fromisoformat(attempt["payload_committed_at"]) >= datetime.fromisoformat(
        attempt["received_at"]
    )


@pytest.mark.parametrize(
    "case", ["401", "retry", "timeout", "invalid", "loop", "received", "written", "pages", "cancel"]
)
def test_failures_preserve_pending_evidence(tmp_path: Path, pilot: PilotPlan, case: str) -> None:
    limits = RuntimeLimits()
    changes: dict[str, Any] = {}
    replies: Sequence[Stream | Exception] = [response(pilot)]
    if case == "401":
        replies = [response(pilot, status=401)]
    elif case == "retry":
        replies = [response(pilot, status=429) for _ in range(3)]
    elif case == "timeout":
        replies = [TimeoutError() for _ in range(3)]
    elif case == "invalid":
        replies = [Stream(b'{"bars":')]
    elif case == "loop":
        replies = [response(pilot, "loop"), response(pilot, "loop", minutes=3)]
    elif case == "received":
        limits = replace(limits, max_received_bytes=20, max_response_bytes=20)
    elif case == "written":
        limits = replace(limits, max_written_bytes=66500)
    elif case == "pages":
        limits = replace(limits, max_pages=1)
        replies = [response(pilot, "next"), response(pilot)]
    else:
        changes["cancelled"] = lambda: True
    result, transport, clock = run(tmp_path, pilot, replies, limits=limits, **changes)
    assert result.status == "partial", (case, result)
    assert result.written_bytes <= limits.max_written_bytes
    assert result.received_bytes <= limits.max_received_bytes
    assert not (result.root / "approved.json").exists()
    if result.manifest is not None:
        assert (
            inspect_execution(
                result.manifest, sha256(result.manifest), pilot, limits, inspected_at=clock.utc()
            )["status"]
            == "partial"
        )
    if case in {"401", "invalid", "received", "written", "loop", "pages"}:
        assert len(transport.calls) <= 2


def test_production_denial_selection_and_checklist(pilot: PilotPlan, tmp_path: Path) -> None:
    with pytest.raises(PermissionError):
        execute_production(approved=True, transport=object())
    with pytest.raises(ValueError):
        PilotPlan(pilot.parent, PilotSelection(("2026-11-02",), ("AAPL",)))
    with pytest.raises(ValueError):
        PilotPlan(pilot.parent, PilotSelection(("2026-09-15",), ("UNKNOWN",)))
    loaded = load_pilot(ROOT / "config/ml_acquisition_pilot.proposed.toml", pilot.parent)
    assert len(loaded.requests) == 2 and len(loaded.selection.symbols) == 2
    d = approval_checklist(loaded, output_root=tmp_path, limits_sha256=RuntimeLimits().fingerprint)
    blockers = d["blockers"]
    assert isinstance(blockers, tuple) and len(blockers) == 12 and not d["execution_authorized"]


def test_collision_reacquisition_and_corruption(tmp_path: Path, pilot: PilotPlan) -> None:
    first, _, clock = run(tmp_path, pilot, [response(pilot)])
    assert first.status == "complete"
    assert first.manifest is not None
    pin = sha256(first.manifest)
    with pytest.raises(FileExistsError):
        run(tmp_path, pilot, [response(pilot)])
    assert sha256(first.manifest) == pin
    second, _, _ = run(
        tmp_path,
        pilot,
        [response(pilot)],
        execution_id=UUID("5acdfd16-968c-42c9-b9a6-085f63464c19"),
    )
    assert second.status == "complete" and second.root != first.root
    (first.root / "attempt-000001.bin").write_bytes(b"corrupt")
    with pytest.raises(ValueError):
        inspect_execution(first.manifest, pin, pilot, RuntimeLimits(), inspected_at=clock.utc())


@pytest.mark.parametrize(
    "case", ["multi_page", "retry_success", "timeout_success", "invalid_records", "two_requests"]
)
def test_extended_successful_captures(tmp_path: Path, pilot: PilotPlan, case: str) -> None:
    chosen = pilot
    replies: Sequence[Stream | Exception] = [response(pilot)]
    if case == "multi_page":
        replies = [response(pilot, "next", minutes=2), response(pilot, minutes=3)]
    elif case == "retry_success":
        replies = [Stream(b"limited", 429, {"Retry-After": "0.5"}), response(pilot)]
    elif case == "timeout_success":
        replies = [TimeoutError(), response(pilot)]
    elif case == "invalid_records":
        u = pilot.requests[0]
        bars = payload(u.request.symbols, u.request.start, 2)
        bars["AAPL"] += [
            bars["AAPL"][0],
            {**bars["AAPL"][0], "c": -1},
            {**bars["AAPL"][0], "t": "bad"},
        ]
        replies = [Stream(json.dumps({"bars": bars, "next_page_token": None}).encode())]
    elif case == "two_requests":
        chosen = PilotPlan(
            pilot.parent, PilotSelection(("2026-09-15", "2026-10-30"), pilot.selection.symbols)
        )
        replies = [
            Stream(
                json.dumps(
                    {
                        "bars": payload(u.request.symbols, u.request.start, 2),
                        "next_page_token": None,
                    }
                ).encode()
            )
            for u in chosen.requests
        ]
    result, transport, clock = run(tmp_path, chosen, replies)
    assert result.status == "complete", result.error
    assert result.manifest is not None
    inspect_execution(
        result.manifest, sha256(result.manifest), chosen, RuntimeLimits(), inspected_at=clock.utc()
    )
    d = json.loads(result.manifest.read_text())
    doc = json.loads((result.root / d["results"][0]["manifest"]).read_text())
    if case == "multi_page":
        assert len(transport.calls) == 2 and transport.calls[1]["page_token"] == "next"
        assert doc["duplicate_logical_keys"] == 4
    elif case == "invalid_records":
        assert doc["invalid_observations"] == 2 and doc["duplicate_logical_keys"] == 1
    elif case in {"retry_success", "timeout_success"}:
        assert result.attempts == 2


@pytest.mark.parametrize(
    "case",
    [
        "duration",
        "cancel_during_read",
        "attempts",
        "logical",
        "disk",
        "write",
        "interrupt",
        "source",
    ],
)
def test_hard_stops_no_further_dispatch(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    import shutil

    import labgdd.ml.acquisition_execution as engine
    from labgdd.processing.expected_gold import _source_sha256

    clock = FakeClock()
    stream = response(pilot)
    chosen = pilot
    limits = RuntimeLimits()
    cancelled = [False]
    original = stream.read
    if case in {"duration", "cancel_during_read"}:

        def read(size: int) -> bytes:
            data = original(min(size, 20))
            if case == "duration":
                clock.tick += 1201
            else:
                cancelled[0] = True
            return data

        monkeypatch.setattr(stream, "read", read)
    elif case == "disk":
        usage = shutil.disk_usage(tmp_path)
        monkeypatch.setattr(shutil, "disk_usage", lambda _: type(usage)(usage.total, usage.used, 0))
    elif case == "write":

        def broken(self: Any, data: bytes) -> int:
            raise OSError("synthetic disk failure")

        monkeypatch.setattr(engine._LimitedFile, "write", broken)
    elif case == "interrupt":

        def interrupted(size: int) -> bytes:
            raise KeyboardInterrupt()

        monkeypatch.setattr(stream, "read", interrupted)
    elif case == "source":
        original_source = _source_sha256
        calls = [0]

        def source() -> str:
            calls[0] += 1
            return original_source() if calls[0] == 1 else "f" * 64

        monkeypatch.setattr(engine, "_source_sha256", source)
    elif case == "attempts":
        stream = response(pilot, status=429)
        limits = replace(limits, max_attempts=1)
    else:
        chosen = PilotPlan(
            pilot.parent, PilotSelection(("2026-09-15", "2026-10-30"), pilot.selection.symbols)
        )
        limits = replace(limits, max_logical_requests=1)
    transport = Transport([stream, response(pilot)])
    result = _execute_synthetic(
        chosen,
        execution_id=EXECUTION,
        output_root=tmp_path,
        settings_path=ROOT / "config/project.toml",
        limits=limits,
        transport=transport,
        clock=clock,
        cancelled=lambda: cancelled[0],
    )
    assert result.status == "partial", (case, result)
    assert len(transport.calls) <= 1
    assert result.written_bytes <= limits.max_written_bytes
    if case in {"duration", "cancel_during_read"}:
        assert (result.root / "attempt-000001.bin").read_bytes() == stream.body[:20]
    if case == "interrupt":
        assert result.error == "interrupted"


@pytest.mark.parametrize(
    "case",
    [
        "attempt_count",
        "received_count",
        "future",
        "scope",
        "initial",
        "attempt_identity",
        "attempt_time",
        "attempt_hash",
        "attempt_sequence",
        "commit",
        "result_path",
        "approval",
    ],
)
def test_resealed_execution_claims_fail(tmp_path: Path, pilot: PilotPlan, case: str) -> None:
    result, _, clock = run(tmp_path, pilot, [response(pilot)])
    assert result.manifest is not None and result.status == "complete"
    doc = json.loads(result.manifest.read_text())
    if case == "attempt_count":
        doc["attempts"] += 1
    elif case == "received_count":
        doc["received_bytes"] += 1
    elif case == "future":
        doc["finished_at"] = "2099-01-01T00:00:00+00:00"
    elif case == "scope":
        doc["pilot_sha256"] = "f" * 64
    elif case == "approval":
        doc["publication_authorized"] = True
    elif case == "result_path":
        doc["results"][0]["manifest"] = "../outside.json"
    else:
        path = result.root / (
            "execution.json"
            if case == "initial"
            else "commit-000001.json"
            if case == "commit"
            else "attempt-000001.json"
        )
        value = json.loads(path.read_text())
        if case == "initial":
            value["pilot"]["execution_authorized"] = True
        elif case == "attempt_identity":
            value["acquisition_id"] = str(UUID(int=0))
        elif case == "attempt_time":
            value["payload_committed_at"] = "2026-01-01T00:00:00+00:00"
        elif case == "attempt_hash":
            value["payload_sha256"] = "f" * 64
        elif case == "attempt_sequence":
            value["attempt"] = 2
        else:
            value["sha256"] = "f" * 64
        path.write_text(json.dumps(value))
        for item in doc["artifacts"]:
            target = result.root / item["path"]
            item.update(bytes=target.stat().st_size, sha256=sha256(target))
    doc["written_bytes_before_terminal"] = sum(item["bytes"] for item in doc["artifacts"]) + 1024
    result.manifest.write_text(json.dumps(doc))
    with pytest.raises(ValueError):
        inspect_execution(
            result.manifest,
            sha256(result.manifest),
            pilot,
            RuntimeLimits(),
            inspected_at=clock.utc(),
        )


def test_no_credentials_network_and_deterministic_scope(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    import socket

    from labgdd.adapters.alpaca import Credentials

    def denied(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("forbidden production side effect")

    monkeypatch.setattr(Credentials, "from_environment", denied)
    monkeypatch.setattr(socket.socket, "connect", denied)
    assert PilotPlan(build(), pilot.selection).fingerprint == pilot.fingerprint
    one, _, _ = run(tmp_path, pilot, [response(pilot)])
    other = tmp_path / "other"
    other.mkdir()
    two, _, _ = run(other, pilot, [response(pilot)])
    assert one.status == two.status == "complete"
    assert one.manifest is not None and two.manifest is not None
    assert (one.root / "attempt-000001.bin").read_bytes() == (
        two.root / "attempt-000001.bin"
    ).read_bytes()
    assert sha256(one.root / "attempt-000001.json") != sha256(two.root / "attempt-000001.json")
    with pytest.raises(PermissionError):
        execute_production(approved=True)


def test_partial_stream_timeout_preserves_prefix_and_retries(
    tmp_path: Path, pilot: PilotPlan
) -> None:
    class InterruptedStream(Stream):
        def read(self, maximum_bytes: int) -> bytes:
            if self.position:
                raise TimeoutError()
            return super().read(min(maximum_bytes, 10))

    partial = InterruptedStream(response(pilot).body)
    result, transport, clock = run(tmp_path, pilot, [partial, response(pilot)])
    assert result.status == "complete", result.error
    assert len(transport.calls) == 2 and result.manifest is not None
    assert (result.root / "attempt-000001.bin").read_bytes() == partial.body[:10]
    r = json.loads((result.root / "attempt-000001.json").read_text())
    assert r["status"] == 200 and r["error"] == "transport_unavailable"
    inspect_execution(
        result.manifest, sha256(result.manifest), pilot, RuntimeLimits(), inspected_at=clock.utc()
    )


@pytest.mark.parametrize("value", [0, -1, True, 1.5, float("nan"), 2**63])
def test_malformed_runtime_limits(value: Any) -> None:
    with pytest.raises(ValueError):
        replace(RuntimeLimits(), max_attempts=value)


def test_exact_duplicate_page_not_published_twice(tmp_path: Path, pilot: PilotPlan) -> None:
    result, transport, _ = run(tmp_path, pilot, [response(pilot, "next"), response(pilot, "next")])
    assert result.status == "partial" and result.error == "repeated_response_page"
    assert len(transport.calls) == 2
    assert len(list(result.root.glob("capture/bronze/*/*/response-*.parquet"))) == 1
    assert len(list(result.root.glob("attempt-*.bin"))) == 2


def test_empty_response_is_snapshot_complete_with_gaps(tmp_path: Path, pilot: PilotPlan) -> None:
    result, _, clock = run(tmp_path, pilot, [Stream(b'{"bars":null,"next_page_token":null}')])
    assert result.status == "complete" and result.manifest is not None
    inspect_execution(
        result.manifest, sha256(result.manifest), pilot, RuntimeLimits(), inspected_at=clock.utc()
    )
    d = json.loads(result.manifest.read_text())
    b = json.loads((result.root / d["results"][0]["manifest"]).read_text())
    assert b["observations"] == 0 and b["missing_regular_symbol_minutes"] == 780


@pytest.mark.parametrize("line_ending", ["\n", "\r\n"], ids=["lf", "crlf"])
def test_early_close_and_winter_capture_with_explicit_synthetic_proposal(
    tmp_path: Path, line_ending: str
) -> None:
    from datetime import date

    from labgdd.adapters.calendar import xnys_snapshot

    # Alternate fixtures only: actual study/pilot/holdout configuration is never edited.
    original = (ROOT / "config/ml_historical_protocol.proposed.toml").read_bytes()
    mapping = {
        'end = "2026-11-27"': 'end = "2026-12-01"',
        'train_end = "2026-10-16"': 'train_end = "2026-10-30"',
        'validation_start = "2026-10-19"': 'validation_start = "2026-11-02"',
        'validation_end = "2026-10-30"': 'validation_end = "2026-11-27"',
        'test_start = "2026-11-02"': 'test_start = "2026-11-30"',
    }
    text = original.decode("utf-8").replace("\r\n", "\n").replace("\n", line_ending)
    for a, b in mapping.items():
        text = text.replace(a, b, 1)
    calendar = xnys_snapshot(date(2026, 9, 1), date(2026, 12, 1))
    text = text.replace(
        "edbd70ec1d64a3a788450f96d4d185072ea32b9ad945d4cf05f4ee0df1289c2c",
        str(calendar.metadata["schedule_sha256"]),
    )
    study = tmp_path / "study.toml"
    study.write_bytes(text.encode("utf-8"))
    assert study.read_bytes() == text.encode("utf-8")
    scope = tmp_path / "scope.toml"
    scope.write_text(
        (ROOT / "config/research_scope.expanded.proposed.toml")
        .read_text()
        .replace("2026-11-28", "2026-12-02")
    )
    resources = tmp_path / "resources.toml"
    resources.write_text(
        (ROOT / "config/ml_acquisition_resources.proposed.toml")
        .read_text()
        .replace("= 62", "= 64")
        .replace("= 930", "= 960")
        .replace("= 720000", "= 1000000")
    )
    experiment = tmp_path / "experiment.toml"
    value = (ROOT / "config/ml_experiment_preregistration.proposed.toml").read_text()
    for a, b in mapping.items():
        value = value.replace(
            a.replace('end = "2026-11-27"', 'test_end = "2026-11-27"'),
            b.replace('end = "2026-12-01"', 'test_end = "2026-12-01"'),
            1,
        )
    experiment.write_text(value)
    parent = build(
        study_path=study, scope_path=scope, resources_path=resources, experiment_path=experiment
    )
    selected = PilotPlan(parent, PilotSelection(("2026-11-02", "2026-11-27"), ("AAPL", "MSFT")))
    replies = [
        Stream(
            json.dumps(
                {"bars": payload(u.request.symbols, u.request.start, 1), "next_page_token": None}
            ).encode()
        )
        for u in selected.requests
    ]
    result, transport, clock = run(tmp_path, selected, replies)
    assert result.status == "complete", result.error
    assert result.manifest is not None
    inspect_execution(
        result.manifest,
        sha256(result.manifest),
        selected,
        RuntimeLimits(),
        inspected_at=clock.utc(),
    )
    assert all(c["start"].endswith("14:30:00+00:00") for c in transport.calls)
    assert transport.calls[-1]["end"] == "2026-11-27T17:59:59.999999+00:00"
    assert [u.expected_slots for u in selected.requests] == [780, 420]
    assert (ROOT / "config/ml_historical_protocol.proposed.toml").read_bytes() == original


def test_deadline_before_terminal_visibility_is_not_complete(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    import labgdd.ml.acquisition_execution as engine

    clock = FakeClock()
    original = engine._json

    def publish(path: Path, value: object, budget: Any, **kwargs: Any) -> None:
        if path.name == "manifest.json":
            clock.tick += 1201
        original(path, value, budget, **kwargs)

    monkeypatch.setattr(engine, "_json", publish)
    result, _, _ = run(tmp_path, pilot, [response(pilot)], clock=clock)
    assert result.status == "partial" and result.manifest is None
    assert not (result.root / "manifest.json").exists()
    pending = result.root / "pending-manifest.json"
    assert pending.exists()
    with pytest.raises(ValueError):
        inspect_execution(
            pending, sha256(pending), pilot, RuntimeLimits(), inspected_at=clock.utc()
        )


@pytest.mark.parametrize("case", ["naive_clock", "wrong_settings", "wrong_feed", "wrong_range"])
def test_new_input_boundaries_fail_closed(tmp_path: Path, pilot: PilotPlan, case: str) -> None:
    from labgdd.adapters.bronze import BronzeAcquisition

    if case == "naive_clock":
        storage = BronzeAcquisition(tmp_path, "synthetic-clock-v1", EXECUTION, {})
        with pytest.raises(ValueError):
            storage.finish("complete", {}, finished_at=datetime(2026, 11, 30))
        assert not (storage.path / "manifest.json").exists()
    elif case == "wrong_settings":
        changed = tmp_path / "settings.toml"
        changed.write_bytes((ROOT / "config/project.toml").read_bytes() + b"\n# changed\n")
        with pytest.raises(ValueError):
            run(tmp_path, pilot, [response(pilot)], settings_path=changed)
    else:
        u = pilot.parent.requests[0]
        with pytest.raises(ValueError):
            bad = (
                replace(u.request, feed="sip")
                if case == "wrong_feed"
                else replace(u.request, start=u.request.start + timedelta(minutes=1))
            )
            replace(pilot.parent, requests=(replace(u, request=bad), *pilot.parent.requests[1:]))


def test_exact_received_budget_stops_before_next_dispatch(tmp_path: Path, pilot: PilotPlan) -> None:
    first = response(pilot, "next")
    limits = replace(
        RuntimeLimits(), max_received_bytes=len(first.body), max_response_bytes=len(first.body)
    )
    result, transport, _ = run(tmp_path, pilot, [first, response(pilot)], limits=limits)
    assert result.status == "partial" and result.error == "received_byte_budget"
    assert len(transport.calls) == 1
    assert result.manifest is not None
    assert json.loads(result.manifest.read_text())["transport_dispatches"] == 1


def test_configuration_change_cannot_complete(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = tmp_path / "project.toml"
    config.write_bytes((ROOT / "config/project.toml").read_bytes())
    transport = Transport([response(pilot)])
    original = transport.open

    def changed(parameters: Mapping[str, str], timeout: float) -> Stream:
        reply = original(parameters, timeout)
        config.write_bytes(config.read_bytes() + b"\n# changed during capture\n")
        return reply

    monkeypatch.setattr(transport, "open", changed)
    result, _, _ = run(tmp_path, pilot, [], settings_path=config, transport=transport)
    assert result.status == "partial" and result.error == "configuration_mismatch"
    assert result.transport_dispatches == len(transport.calls) == 1


def test_resealed_cross_attempt_clock_overlap_is_rejected(tmp_path: Path, pilot: PilotPlan) -> None:
    result, _, clock = run(
        tmp_path, pilot, [response(pilot, "next", minutes=2), response(pilot, minutes=3)]
    )
    assert result.manifest is not None and result.status == "complete"
    first = json.loads((result.root / "attempt-000001.json").read_text())
    second_path = result.root / "attempt-000002.json"
    second = json.loads(second_path.read_text())
    anchor = datetime.fromisoformat(first["request_started_at"])
    for key, delta in [("request_started_at", 3), ("received_at", 2), ("payload_committed_at", 1)]:
        second[key] = (anchor - timedelta(seconds=delta)).isoformat()
    second_path.write_text(json.dumps(second))
    doc = json.loads(result.manifest.read_text())
    for item in doc["artifacts"]:
        path = result.root / item["path"]
        item.update(bytes=path.stat().st_size, sha256=sha256(path))
    doc["written_bytes_before_terminal"] = sum(item["bytes"] for item in doc["artifacts"]) + 1024
    result.manifest.write_text(json.dumps(doc))
    with pytest.raises(ValueError):
        inspect_execution(
            result.manifest,
            sha256(result.manifest),
            pilot,
            RuntimeLimits(),
            inspected_at=clock.utc(),
        )
