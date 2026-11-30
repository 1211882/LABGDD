"""Independent adversarial review; synthetic fixtures and temporary files only."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid5

import pytest

import labgdd.ml.acquisition_execution as engine
from labgdd.adapters.alpaca import AcquisitionError
from labgdd.adapters.bronze import sha256
from labgdd.ml.acquisition_evidence import inspect_completed_manifest
from labgdd.ml.acquisition_execution import ExecutionResult, RuntimeLimits, inspect_execution
from labgdd.ml.acquisition_pilot import PilotPlan, execute_production
from labgdd.processing.historical import parse_page
from tests.integration import test_acquisition_execution as base

pilot = base.pilot


def reseal(result: ExecutionResult, doc: dict[str, Any]) -> None:
    assert result.manifest is not None
    doc["artifacts"] = [
        {
            "path": p.relative_to(result.root).as_posix(),
            "bytes": p.stat().st_size,
            "sha256": sha256(p),
        }
        for p in sorted(result.root.rglob("*"))
        if p.is_file() and p != result.manifest
    ]
    doc["written_bytes_before_terminal"] = sum(a["bytes"] for a in doc["artifacts"]) + 2048
    result.manifest.write_text(json.dumps(doc))


@pytest.mark.parametrize(
    "case", ["missing_commits", "no_dispatch", "initial_config", "availability"]
)
def test_complete_claim_requires_all_evidence(tmp_path: Path, pilot: PilotPlan, case: str) -> None:
    result, _, clock = base.run(tmp_path, pilot, [base.response(pilot)])
    assert result.manifest is not None and result.status == "complete"
    doc = json.loads(result.manifest.read_text())
    if case == "missing_commits":
        for path in result.root.glob("commit-*.json"):
            path.unlink()
    elif case == "no_dispatch":
        path = result.root / "attempt-000001.json"
        receipt = json.loads(path.read_text())
        receipt["transport_dispatched"] = False
        path.write_text(json.dumps(receipt))
        doc["transport_dispatches"] = 0
    elif case == "initial_config":
        path = result.root / "execution.json"
        initial = json.loads(path.read_text())
        initial["configuration_sha256"] = "f" * 64
        path.write_text(json.dumps(initial))
    else:
        doc["original_historical_availability"] = "independently_verified"
    reseal(result, doc)
    with pytest.raises(ValueError):
        inspect_execution(
            result.manifest,
            sha256(result.manifest),
            pilot,
            RuntimeLimits(),
            inspected_at=clock.utc(),
        )


def test_receipt_clock_precedes_parsing(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = base.FakeClock()
    entered = []
    original = parse_page

    def slow(body: bytes) -> Any:
        entered.append(clock.utc())
        clock.tick += 2
        return original(body)

    monkeypatch.setattr(engine, "parse_page", slow)
    result, _, _ = base.run(tmp_path, pilot, [base.response(pilot)], clock=clock)
    assert result.status == "complete"
    r = json.loads((result.root / "attempt-000001.json").read_text())
    assert datetime.fromisoformat(r["received_at"]) <= entered[0]


def test_known_write_budget_bounds_admitted_stream(tmp_path: Path, pilot: PilotPlan) -> None:
    limits = RuntimeLimits()
    clock = base.FakeClock()
    budget = engine._Budget(limits, clock, lambda: False, tmp_path)
    budget.written = limits.max_written_bytes - limits.diagnostic_reserve_bytes - 3
    unit = pilot.requests[0]
    transport = base.Transport([base.response(pilot)])
    fetch = engine._Fetcher(
        unit,
        uuid5(base.EXECUTION, unit.request_id),
        budget,
        transport,
        pilot.parent.study.processing_source_sha256,
        pilot.parent.study.settings_sha256,
    )
    with pytest.raises(AcquisitionError):
        fetch(unit.request.parameters(), {}, 15)
    assert budget.received <= 3
    assert (tmp_path / "pending-attempt-000001.bin").stat().st_size == budget.received


def test_terminal_alias_cleanup_does_not_unpublish(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = Path.unlink

    def fail(path: Path, missing_ok: bool = False) -> None:
        if path.name == "pending-manifest.json" and path.parent == tmp_path / (
            "execution=" + str(base.EXECUTION)
        ):
            raise OSError("synthetic terminal alias cleanup failure")
        original(path, missing_ok=missing_ok)

    monkeypatch.setattr(Path, "unlink", fail)
    result, _, clock = base.run(tmp_path, pilot, [base.response(pilot)])
    assert result.status == "complete" and result.manifest is not None
    assert (
        inspect_execution(
            result.manifest,
            sha256(result.manifest),
            pilot,
            RuntimeLimits(),
            inspected_at=clock.utc(),
        )["status"]
        == "complete"
    )


def test_declared_short_body_cannot_complete(tmp_path: Path, pilot: PilotPlan) -> None:
    stream = base.response(pilot)
    stream.headers = {"Content-Length": "1"}
    result, transport, _ = base.run(tmp_path, pilot, [stream])
    assert result.status == "partial" and len(transport.calls) == 1


def test_bad_clock_returns_partial_without_inventing_time(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = base.FakeClock()
    stream = base.response(pilot)
    read = stream.read

    def backwards(n: int) -> bytes:
        data = read(n)
        clock.tick = -100
        return data

    monkeypatch.setattr(stream, "read", backwards)
    result, _, _ = base.run(tmp_path, pilot, [stream], clock=clock)
    assert result.status == "partial" and result.error == "clock_error" and result.manifest is None


def test_inspection_rechecks_artifacts_after_bronze_read(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    result, _, clock = base.run(tmp_path, pilot, [base.response(pilot)])
    assert result.manifest is not None
    original = inspect_completed_manifest

    def changed(*args: Any, **kwargs: Any) -> str:
        pin = original(*args, **kwargs)
        path = result.root / "attempt-000001.bin"
        path.write_bytes(path.read_bytes() + b"changed")
        return pin

    monkeypatch.setattr(engine, "inspect_completed_manifest", changed)
    with pytest.raises(ValueError):
        inspect_execution(
            result.manifest,
            sha256(result.manifest),
            pilot,
            RuntimeLimits(),
            inspected_at=clock.utc(),
        )


def test_partial_write_exception_is_charged(tmp_path: Path) -> None:
    limits = RuntimeLimits()
    budget = engine._Budget(limits, base.FakeClock(), lambda: False, tmp_path)
    with (tmp_path / "short.bin").open("wb", buffering=0) as raw:

        class Partial:
            def tell(self) -> int:
                return raw.tell()

            def write(self, data: bytes) -> int:
                raw.write(data[:2])
                raise OSError("synthetic partial failure")

        from typing import BinaryIO, cast

        stream = engine._LimitedFile(cast(BinaryIO, Partial()), budget, False, False)
        with pytest.raises(OSError):
            stream.write(b"abcd")
        assert budget.written == 2


@pytest.mark.parametrize(
    "claims",
    [
        {"approved": True},
        {"entitlement": "approved", "authorization": {"valid": True}},
        {"plan": object(), "transport": object(), "synthetic": True},
    ],
)
def test_production_denies_before_any_side_effect(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, claims: dict[str, Any]
) -> None:
    import os
    import socket
    import uuid

    from labgdd.adapters.alpaca import Credentials

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("production side effect reached")

    with monkeypatch.context() as guard:
        guard.setattr(Credentials, "from_environment", forbidden)
        guard.setattr(os, "getenv", forbidden)
        guard.setattr(socket.socket, "connect", forbidden)
        guard.setattr(Path, "mkdir", forbidden)
        guard.setattr(Path, "open", forbidden)
        guard.setattr(uuid, "uuid4", forbidden)
        with pytest.raises(PermissionError):
            execute_production(output_root=tmp_path, **claims)


@pytest.mark.parametrize("stage", ["flush", "fsync", "link", "open"])
def test_atomic_failure_cannot_publish(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stage: str
) -> None:
    import os

    budget = engine._Budget(RuntimeLimits(), base.FakeClock(), lambda: False, tmp_path)
    target = tmp_path / "artifact.bin"

    def failed(*args: Any, **kwargs: Any) -> Any:
        raise OSError("synthetic physical failure")

    if stage == "flush":
        monkeypatch.setattr(engine._LimitedFile, "flush", failed)
    elif stage in {"fsync", "link"}:
        monkeypatch.setattr(os, stage, failed)
    else:
        monkeypatch.setattr(Path, "open", failed)
    with pytest.raises(OSError), engine._atomic(target, budget) as stream:
        stream.write(b"evidence")
    assert not target.exists()


@pytest.mark.parametrize("kind", ["exact", "above", "short", "negative", "encoding"])
def test_declared_response_length(tmp_path: Path, pilot: PilotPlan, kind: str) -> None:
    reply = base.response(pilot)
    reply.headers = {"Content-Length": str(len(reply.body))}
    if kind == "above":
        reply.headers = {"Content-Length": str(len(reply.body) - 1)}
    elif kind == "short":
        reply.headers = {"Content-Length": str(len(reply.body) + 1)}
    elif kind == "negative":
        reply.headers = {"Content-Length": "-1"}
    elif kind == "encoding":
        reply.headers = {"Content-Encoding": "gzip"}
    result, transport, _ = base.run(tmp_path, pilot, [reply])
    assert result.status == ("complete" if kind == "exact" else "partial")
    assert len(transport.calls) == 1


def test_cancellation_during_retry_no_second_open(tmp_path: Path, pilot: PilotPlan) -> None:
    clock = base.FakeClock()
    cancelled = [False]
    sleep = clock.sleep

    def cancel(seconds: float) -> None:
        sleep(seconds)
        cancelled[0] = True

    clock.sleep = cancel  # type: ignore[method-assign]
    result, transport, _ = base.run(
        tmp_path,
        pilot,
        [base.response(pilot, status=429), base.response(pilot)],
        clock=clock,
        cancelled=lambda: cancelled[0],
    )
    assert result.status == "partial" and result.error == "cancelled"
    assert len(transport.calls) == 1


def test_secret_headers_and_exception_text_not_persisted(tmp_path: Path, pilot: PilotPlan) -> None:
    sentinel = "synthetic-sensitive-sentinel"
    reply = base.response(pilot, status=429)
    reply.headers = {
        "Authorization": sentinel,
        "Set-Cookie": sentinel,
        "APCA-API-KEY-ID": sentinel,
        "Retry-After": "0",
    }
    result, _, _ = base.run(tmp_path, pilot, [reply, OSError(sentinel), base.response(pilot)])
    assert result.status == "complete"
    for path in result.root.rglob("*.json"):
        assert sentinel not in path.read_text()


def test_repeated_commit_receipt_rejected(tmp_path: Path, pilot: PilotPlan) -> None:
    result, _, clock = base.run(tmp_path, pilot, [base.response(pilot)])
    assert result.manifest is not None
    commits = sorted(result.root.glob("commit-*.json"))
    commits[-1].write_bytes(commits[0].read_bytes())
    doc = json.loads(result.manifest.read_text())
    reseal(result, doc)
    with pytest.raises(ValueError):
        inspect_execution(
            result.manifest,
            sha256(result.manifest),
            pilot,
            RuntimeLimits(),
            inspected_at=clock.utc(),
        )


def test_clock_failure_before_open_is_not_dispatch(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = base.FakeClock()
    budget = engine._Budget(RuntimeLimits(), clock, lambda: False, tmp_path)
    transport = base.Transport([base.response(pilot)])
    original = budget.now
    calls = [0]

    def clock_failure() -> datetime:
        calls[0] += 1
        if calls[0] == 2:
            raise AcquisitionError("clock_error")
        return original()

    monkeypatch.setattr(budget, "now", clock_failure)
    unit = pilot.requests[0]
    fetcher = engine._Fetcher(
        unit,
        uuid5(base.EXECUTION, unit.request_id),
        budget,
        transport,
        pilot.parent.study.processing_source_sha256,
        pilot.parent.study.settings_sha256,
    )
    with pytest.raises(AcquisitionError, match="clock_error"):
        fetcher(unit.request.parameters(), {}, 15)
    assert budget.attempts == 1 and budget.dispatches == len(transport.calls) == 0
