"""Real stdlib HTTP parser over deterministic socket bytes; no external connections."""

import io
import json
from collections.abc import Mapping, Sequence
from dataclasses import replace
from http.client import HTTPResponse
from pathlib import Path
from typing import Any, cast
from urllib.parse import parse_qs, urlsplit

import pytest

from labgdd.adapters.alpaca import AcquisitionError, Credentials
from labgdd.adapters.alpaca_stream import AlpacaStreamTransport, _Connection
from labgdd.adapters.bronze import sha256
from labgdd.ml.acquisition_execution import RuntimeLimits, inspect_execution
from labgdd.ml.acquisition_pilot import PilotPlan, execute_production
from tests.integration import test_acquisition_execution as base

pilot = base.pilot


class WireSocket:
    def __init__(self, wire: bytes):
        self.wire = wire
        self.timeouts: list[float] = []

    def makefile(self, mode: str) -> io.BytesIO:
        return io.BytesIO(self.wire)

    def settimeout(self, value: float) -> None:
        self.timeouts.append(value)


class Connection:
    def __init__(self, wire: bytes | Exception):
        self.wire = wire
        self.sock = WireSocket(wire if isinstance(wire, bytes) else b"")
        self.closed = False
        self.requested: tuple[str, str, Mapping[str, str]] | None = None
        self.response: HTTPResponse | None = None

    def request(self, method: str, url: str, *, headers: Mapping[str, str]) -> None:
        self.requested = method, url, dict(headers)
        if isinstance(self.wire, Exception):
            raise self.wire

    def getresponse(self) -> HTTPResponse:
        self.response = HTTPResponse(self.sock)  # type: ignore[arg-type]
        self.response.begin()
        return self.response

    def close(self) -> None:
        self.closed = True


class Factory:
    def __init__(self, replies: Sequence[bytes | Exception]):
        self.replies = iter(replies)
        self.connections: list[Connection] = []
        self.timeouts: list[float] = []

    def __call__(self, timeout: float) -> _Connection:
        connection = Connection(next(self.replies))
        self.connections.append(connection)
        self.timeouts.append(timeout)
        return cast(_Connection, connection)


def wire(body: bytes, status: int = 200, headers: Mapping[str, str] | None = None) -> bytes:
    fields = {"Content-Length": str(len(body)), **(headers or {})}
    return (
        f"HTTP/1.1 {status} Fixture\r\n"
        + "".join(f"{k}: {v}\r\n" for k, v in fields.items())
        + "\r\n"
    ).encode() + body


def adapter(
    pilot: PilotPlan, factory: Factory, clock: base.FakeClock, **kwargs: Any
) -> AlpacaStreamTransport:
    return AlpacaStreamTransport(
        tuple(u.request for u in pilot.requests),
        Credentials("synthetic-key", "synthetic-secret"),
        monotonic=clock.monotonic,
        _connection_factory=factory,
        **kwargs,
    )


def test_exact_request_headers_and_deferred_construction(pilot: PilotPlan) -> None:
    clock = base.FakeClock()
    factory = Factory([wire(b"{}")])
    transport = adapter(pilot, factory, clock)
    assert not factory.connections
    params = {**pilot.requests[0].request.parameters(), "page_token": "a+b/=="}
    response = transport.open(params, 7)
    requested = factory.connections[0].requested
    assert requested is not None
    method, url, headers = requested
    assert method == "GET" and urlsplit(url).path == "/v2/stocks/bars"
    assert {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()} == params
    assert headers == Credentials("synthetic-key", "synthetic-secret").headers()
    assert factory.timeouts == [7]
    assert response.read(2) == b"{}" and response.complete
    response.close()
    assert factory.connections[0].closed
    assert "synthetic-secret" not in repr(transport)


@pytest.mark.parametrize("case", ["single", "pages", "missing", "empty", "invalid", "duplicate"])
def test_transport_through_existing_executor(tmp_path: Path, pilot: PilotPlan, case: str) -> None:
    clock = base.FakeClock()
    reply = base.response(pilot)
    bodies = [reply.body]
    if case == "pages":
        bodies = [base.response(pilot, "next").body, base.response(pilot, minutes=3).body]
    elif case == "missing":
        value = json.loads(reply.body)
        del value["bars"]["MSFT"]
        bodies = [json.dumps(value).encode()]
    elif case == "empty":
        bodies = [b'{"bars":{},"next_page_token":null}']
    elif case in {"invalid", "duplicate"}:
        value = json.loads(reply.body)
        value["bars"]["AAPL"].append(dict(value["bars"]["AAPL"][0]))
        if case == "invalid":
            value["bars"]["AAPL"][-1]["c"] = -1
        bodies = [json.dumps(value).encode()]
    factory = Factory([wire(b) for b in bodies])
    transport = adapter(pilot, factory, clock)
    result, _, _ = base.run(tmp_path, pilot, [], transport=transport, clock=clock)
    assert result.status == "complete", result.error
    assert result.manifest is not None
    report = inspect_execution(
        result.manifest, sha256(result.manifest), pilot, RuntimeLimits(), inspected_at=clock.utc()
    )
    assert report["evidence_kind"] == "synthetic_fixture" and not report["publication_authorized"]
    doc = json.loads(result.manifest.read_text())
    bronze = json.loads((result.root / doc["results"][0]["manifest"]).read_text())
    assert bronze["observations"] == sum(
        len(v) for b in bodies for v in json.loads(b)["bars"].values()
    )
    if case == "missing":
        assert bronze["missing_regular_symbol_minutes"] == 778
    if case == "invalid":
        assert bronze["invalid_observations"] == 1
    if case == "duplicate":
        assert bronze["duplicate_logical_keys"] == 1
    assert len(factory.connections) == len(bodies)
    assert all(c.closed for c in factory.connections)
    if case == "pages":
        assert factory.connections[1].requested is not None
        assert parse_qs(urlsplit(factory.connections[1].requested[1]).query)["page_token"] == [
            "next"
        ]


@pytest.mark.parametrize("status", [400, 401, 403, 404, 429, 500, 502, 503, 504, 302])
def test_http_classification_retry_owner(tmp_path: Path, pilot: PilotPlan, status: int) -> None:
    clock = base.FakeClock()
    replies = [wire(b"error", status, {"Retry-After": "0"}), wire(base.response(pilot).body)]
    factory = Factory(replies)
    transport = adapter(pilot, factory, clock)
    result, _, _ = base.run(tmp_path, pilot, [], transport=transport, clock=clock)
    retryable = status in {429, 500, 502, 503, 504}
    assert result.status == ("complete" if retryable else "partial")
    assert len(factory.connections) == (2 if retryable else 1)
    assert all(c.closed for c in factory.connections)
    if not retryable:
        assert result.error == f"http_{status}"


@pytest.mark.parametrize(
    "field,value",
    [
        ("feed", "sip"),
        ("symbols", "NVDA"),
        ("start", "2026-09-15T13:31:00+00:00"),
        ("end", "2026-09-15T20:00:00+00:00"),
        ("asof", "2026-09-16"),
        ("sort", "desc"),
        ("limit", "1"),
        ("page_token", ""),
    ],
)
def test_wrong_scope_no_dispatch(pilot: PilotPlan, field: str, value: str) -> None:
    factory = Factory([])
    transport = adapter(pilot, factory, base.FakeClock())
    with pytest.raises(AcquisitionError):
        transport.open({**pilot.requests[0].request.parameters(), field: value}, 15)
    assert not factory.connections


@pytest.mark.parametrize(
    "case", ["timeout", "exhaustion", "oversize", "short_length", "encoding", "loop"]
)
def test_controlled_partial_and_no_unbounded_retry(
    tmp_path: Path, pilot: PilotPlan, case: str
) -> None:
    clock = base.FakeClock()
    body = base.response(pilot).body
    replies: list[bytes | Exception]
    if case == "timeout":
        replies = [TimeoutError("synthetic-private-exception")] * 3
    elif case == "exhaustion":
        replies = [wire(b"rate", 429)] * 3
    elif case == "oversize":
        replies = [wire(body, headers={"Content-Length": str(16 * 1024 * 1024 + 1)})]
    elif case == "short_length":
        replies = [wire(body, headers={"Content-Length": str(len(body) + 1)})]
    elif case == "encoding":
        replies = [wire(body, headers={"Content-Encoding": "gzip"})]
    else:
        replies = [
            wire(base.response(pilot, "loop").body),
            wire(base.response(pilot, "loop", minutes=3).body),
        ]
    factory = Factory(replies)
    transport = adapter(pilot, factory, clock)
    result, _, _ = base.run(tmp_path, pilot, [], transport=transport, clock=clock)
    assert result.status == "partial"
    assert len(factory.connections) == (
        3 if case in {"timeout", "exhaustion"} else 2 if case == "loop" else 1
    )
    assert all(c.closed for c in factory.connections)
    for path in result.root.rglob("*.json"):
        assert "synthetic-private-exception" not in path.read_text()


def test_stream_prefix_and_timeout_preserved(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = HTTPResponse.read1
    calls = [0]

    def interrupted(self: HTTPResponse, n: int = 0) -> bytes:
        calls[0] += 1
        if calls[0] == 1:
            return original(self, min(n, 20))
        if calls[0] == 2:
            raise TimeoutError("synthetic-private-exception")
        return original(self, n)

    monkeypatch.setattr(HTTPResponse, "read1", interrupted)
    clock = base.FakeClock()
    body = base.response(pilot).body
    factory = Factory([wire(body), wire(body)])
    transport = adapter(pilot, factory, clock)
    result, _, _ = base.run(tmp_path, pilot, [], transport=transport, clock=clock)
    assert result.status == "complete" and len(factory.connections) == 2
    assert (result.root / "attempt-000001.bin").read_bytes() == body[:20]
    receipt = json.loads((result.root / "attempt-000001.json").read_text())
    assert receipt["error"] == "transport_unavailable" and receipt["status"] == 200


def test_cancel_and_deadline_before_read_or_open(pilot: PilotPlan) -> None:
    clock = base.FakeClock()
    cancelled = [False]
    factory = Factory([wire(b"abcdef")])
    transport = adapter(pilot, factory, clock, cancelled=lambda: cancelled[0])
    params = pilot.requests[0].request.parameters()
    cancelled[0] = True
    with pytest.raises(AcquisitionError, match="cancelled"):
        transport.open(params, 15)
    assert not factory.connections
    cancelled[0] = False
    response = transport.open(params, 5)
    clock.tick = 4
    assert response.read(1) == b"a"
    assert factory.connections[0].sock.timeouts[-1] == 1
    clock.tick = 5
    with pytest.raises(AcquisitionError, match="duration_budget"):
        response.read(1)
    response.close()


def test_header_redaction_and_production_denial(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    def forbidden(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("production effect")

    monkeypatch.setattr(Credentials, "from_environment", forbidden)
    clock = base.FakeClock()
    sentinel = "synthetic-sensitive-sentinel"
    factory = Factory(
        [
            wire(
                base.response(pilot).body,
                headers={"Authorization": sentinel, "Set-Cookie": sentinel},
            )
        ]
    )
    transport = adapter(pilot, factory, clock)
    with pytest.raises(PermissionError):
        execute_production(pilot, approved=True, transport=transport)
    assert not factory.connections
    result, _, _ = base.run(tmp_path, pilot, [], transport=transport, clock=clock)
    assert result.status == "complete"
    for path in result.root.rglob("*.json"):
        assert sentinel not in path.read_text()
    # Existing immutable/source/manifest inspectors apply unchanged to adapter evidence.
    assert result.manifest is not None
    with pytest.raises(FileExistsError):
        base.run(tmp_path, pilot, [], transport=transport, clock=clock)
    with pytest.raises(ValueError):
        inspect_execution(
            result.manifest, "f" * 64, pilot, RuntimeLimits(), inspected_at=clock.utc()
        )


def test_constructor_and_timeout_validation(pilot: PilotPlan) -> None:
    request = pilot.requests[0].request
    with pytest.raises(ValueError):
        AlpacaStreamTransport((), Credentials("fake", "fake"))
    with pytest.raises(ValueError):
        AlpacaStreamTransport((request, request), Credentials("fake", "fake"))
    with pytest.raises(ValueError):
        AlpacaStreamTransport((request,), Credentials("fake\nkey", "fake"))
    factory = Factory([])
    transport = adapter(pilot, factory, base.FakeClock())
    for timeout in [True, 0, -1, float("nan"), float("inf"), 16]:
        with pytest.raises(AcquisitionError):
            transport.open(request.parameters(), timeout)
    assert not factory.connections


def test_default_https_factory_never_connects_on_construction(
    pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    import socket

    import labgdd.adapters.alpaca_stream as module

    created: list[tuple[str, float]] = []

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("external effect")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(Credentials, "from_environment", forbidden)
    connection = Connection(wire(b"{}"))

    def local(host: str, *, timeout: float) -> _Connection:
        created.append((host, timeout))
        return cast(_Connection, connection)

    monkeypatch.setattr(module, "HTTPSConnection", local)
    transport = AlpacaStreamTransport(
        (pilot.requests[0].request,), Credentials("dummy-key", "dummy-secret")
    )
    assert created == []
    response = transport.open(pilot.requests[0].request.parameters(), 3)
    assert created == [("data.alpaca.markets", 3)]
    assert response.read(2) == b"{}"
    response.close()


@pytest.mark.parametrize(
    "kind", ["chunked", "close", "duplicate_length", "bad_length", "length_and_chunked"]
)
def test_http_framing(tmp_path: Path, pilot: PilotPlan, kind: str) -> None:
    body = base.response(pilot).body
    if kind == "chunked":
        data = (
            b"HTTP/1.1 200 Fixture\r\nTransfer-Encoding: chunked\r\n\r\n"
            + f"{len(body):x}\r\n".encode()
            + body
            + b"\r\n0\r\n\r\n"
        )
    elif kind == "close":
        data = b"HTTP/1.1 200 Fixture\r\nConnection: close\r\n\r\n" + body
    elif kind == "duplicate_length":
        data = wire(body, headers={"content-length": str(len(body) + 1)})
    elif kind == "bad_length":
        data = wire(body, headers={"Content-Length": "-1"})
    else:
        data = (
            b"HTTP/1.1 200 Fixture\r\nContent-Length: 1\r\nTransfer-Encoding: chunked\r\n\r\n"
            + f"{len(body):x}\r\n".encode()
            + body
            + b"\r\n0\r\n\r\n"
        )
    clock = base.FakeClock()
    factory = Factory([data])
    transport = adapter(pilot, factory, clock)
    result, _, _ = base.run(tmp_path, pilot, [], transport=transport, clock=clock)
    assert result.status == ("complete" if kind in {"chunked", "close"} else "partial")
    assert len(factory.connections) == 1 and factory.connections[0].closed


@pytest.mark.parametrize("delta", [0, -1])
def test_exact_payload_allowance(tmp_path: Path, pilot: PilotPlan, delta: int) -> None:
    body = base.response(pilot).body
    clock = base.FakeClock()
    factory = Factory([wire(body)])
    limits = replace(
        RuntimeLimits(), max_response_bytes=len(body) + delta, max_received_bytes=len(body) + delta
    )
    result, _, _ = base.run(
        tmp_path, pilot, [], transport=adapter(pilot, factory, clock), clock=clock, limits=limits
    )
    assert result.status == ("complete" if delta == 0 else "partial")
    assert result.received_bytes <= len(body) + delta and len(factory.connections) == 1


def test_cancellation_after_chunk_preserves_bytes_and_stops_retry(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = base.FakeClock()
    cancel = [False]
    original = HTTPResponse.read1
    reads = [0]

    def read(self: HTTPResponse, n: int = 0) -> bytes:
        reads[0] += 1
        chunk = original(self, min(n, 20))
        cancel[0] = True
        return chunk

    monkeypatch.setattr(HTTPResponse, "read1", read)
    factory = Factory([wire(base.response(pilot).body)])
    transport = adapter(pilot, factory, clock, cancelled=lambda: cancel[0])
    result, _, _ = base.run(
        tmp_path, pilot, [], transport=transport, clock=clock, cancelled=lambda: cancel[0]
    )
    assert result.error == "cancelled" and reads == [1] and len(factory.connections) == 1
    assert (result.root / "attempt-000001.bin").stat().st_size == 20


def test_incomplete_chunk_partial_prefix(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    from http.client import IncompleteRead

    original = HTTPResponse.read1
    calls = [0]

    def read(self: HTTPResponse, n: int = 0) -> bytes:
        calls[0] += 1
        if calls[0] == 1:
            raise IncompleteRead(b"synthetic-prefix", 30)
        return original(self, n)

    monkeypatch.setattr(HTTPResponse, "read1", read)
    clock = base.FakeClock()
    factory = Factory([wire(base.response(pilot).body), wire(base.response(pilot).body)])
    result, _, _ = base.run(
        tmp_path, pilot, [], transport=adapter(pilot, factory, clock), clock=clock
    )
    assert result.status == "complete" and len(factory.connections) == 2
    assert (result.root / "attempt-000001.bin").read_bytes() == b"synthetic-prefix"


def test_provider_header_credential_echo_is_redacted(tmp_path: Path, pilot: PilotPlan) -> None:
    clock = base.FakeClock()
    factory = Factory(
        [
            wire(
                base.response(pilot).body,
                headers={"X-Request-ID": "synthetic-key synthetic-secret"},
            )
        ]
    )
    result, _, _ = base.run(
        tmp_path, pilot, [], transport=adapter(pilot, factory, clock), clock=clock
    )
    assert result.status == "complete"
    for path in result.root.rglob("*.json"):
        assert (
            "synthetic-key" not in path.read_text() and "synthetic-secret" not in path.read_text()
        )


def test_cleanup_exception_does_not_expose_foreign_text(
    pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = base.FakeClock()
    factory = Factory([TimeoutError("synthetic-private-exception")])

    def broken(self: Connection) -> None:
        raise OSError("synthetic-private-exception")

    monkeypatch.setattr(Connection, "close", broken)
    with pytest.raises(AcquisitionError, match="^transport_unavailable$") as failure:
        adapter(pilot, factory, clock).open(pilot.requests[0].request.parameters(), 15)
    assert "synthetic-private" not in str(failure.value)


def test_stable_url_order_and_closed_read(pilot: PilotPlan) -> None:
    factory = Factory([wire(b"{}"), wire(b"{}")])
    clock = base.FakeClock()
    transport = adapter(pilot, factory, clock)
    params = pilot.requests[0].request.parameters()
    for values in (params, dict(reversed(list(params.items())))):
        stream = transport.open(values, 15)
        stream.close()
        with pytest.raises(AcquisitionError):
            stream.read(1)
    assert factory.connections[0].requested == factory.connections[1].requested


def test_source_substitution_denied_before_adapter_dispatch(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    import labgdd.ml.acquisition_execution as execution

    factory = Factory([])
    clock = base.FakeClock()
    transport = adapter(pilot, factory, clock)
    monkeypatch.setattr(execution, "_source_sha256", lambda: "f" * 64)
    result, _, _ = base.run(tmp_path, pilot, [], transport=transport, clock=clock)
    assert result.status == "partial" and result.error == "source_mismatch"
    assert factory.connections == []


def test_delayed_headers_fail_closed_and_close(pilot: PilotPlan) -> None:
    clock = base.FakeClock()
    factory = Factory([wire(b"{}")])
    connection_factory = factory.__call__

    def late(timeout: float) -> _Connection:
        connection = connection_factory(timeout)
        original = connection.getresponse

        def getresponse() -> HTTPResponse:
            value = original()
            clock.tick += 16
            return value

        connection.getresponse = getresponse  # type: ignore[method-assign]
        return connection

    transport = AlpacaStreamTransport(
        (pilot.requests[0].request,),
        Credentials("dummy", "dummy"),
        monotonic=clock.monotonic,
        _connection_factory=late,
    )
    with pytest.raises(AcquisitionError, match="duration_budget"):
        transport.open(pilot.requests[0].request.parameters(), 15)
    assert factory.connections[0].closed


def test_local_http_server_real_socket_framing(tmp_path: Path, pilot: PilotPlan) -> None:
    from http.client import HTTPConnection
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from threading import Thread

    body = base.response(pilot).body
    observed: list[dict[str, str]] = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            pass

        def do_GET(self) -> None:
            observed.append({k: v[0] for k, v in parse_qs(urlsplit(self.path).query).items()})
            assert self.headers["APCA-API-KEY-ID"] == "synthetic-key"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    clock = base.FakeClock()

    def local(timeout: float) -> _Connection:
        return cast(_Connection, HTTPConnection("127.0.0.1", server.server_port, timeout=timeout))

    transport = AlpacaStreamTransport(
        (pilot.requests[0].request,),
        Credentials("synthetic-key", "synthetic-secret"),
        monotonic=clock.monotonic,
        _connection_factory=local,
    )
    try:
        result, _, _ = base.run(tmp_path, pilot, [], transport=transport, clock=clock)
        assert result.status == "complete", result.error
        assert observed == [pilot.requests[0].request.parameters()]
        assert result.manifest is not None
        inspect_execution(
            result.manifest,
            sha256(result.manifest),
            pilot,
            RuntimeLimits(),
            inspected_at=clock.utc(),
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    assert not thread.is_alive()


def test_fractional_monotonic_start_is_not_reconstructed(pilot: PilotPlan) -> None:
    clock = base.FakeClock()
    clock.tick = 0.25003
    assert (clock.tick + 15) - 15 > clock.tick  # The old reconstruction falsely reversed time.
    factory = Factory([wire(b"{}")])
    stream = adapter(pilot, factory, clock).open(pilot.requests[0].request.parameters(), 15)
    assert stream.read(2) == b"{}"
    stream.close()
