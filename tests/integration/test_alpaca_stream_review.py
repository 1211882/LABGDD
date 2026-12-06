"""Independent transport review: synthetic HTTP bytes, no external credentials/network."""

from dataclasses import replace
from http.client import HTTPResponse
from pathlib import Path

import pytest

from labgdd.adapters.alpaca import AcquisitionError, Credentials
from labgdd.adapters.alpaca_stream import AlpacaStreamTransport
from labgdd.ml.acquisition_pilot import PilotPlan
from tests.integration import test_acquisition_execution as executor
from tests.integration import test_alpaca_stream as provider

pilot = executor.pilot


def test_last_body_read_after_attempt_deadline_cannot_complete(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = executor.FakeClock()
    original = HTTPResponse.read1

    def late(response: HTTPResponse, n: int = 0) -> bytes:
        body = original(response, n)
        clock.tick += 16
        return body

    monkeypatch.setattr(HTTPResponse, "read1", late)
    body = executor.response(pilot).body
    factory = provider.Factory([provider.wire(body)])
    transport = provider.adapter(pilot, factory, clock)
    result, _, _ = executor.run(tmp_path, pilot, [], transport=transport, clock=clock)
    assert result.status == "partial" and result.error == "duration_budget"
    assert len(factory.connections) == 1
    assert (result.root / "attempt-000001.bin").read_bytes() == body


@pytest.mark.parametrize("first", ["gzip", "chunked"])
def test_repeated_transfer_encoding_cannot_be_accepted(
    tmp_path: Path, pilot: PilotPlan, first: str
) -> None:
    body = executor.response(pilot).body
    raw = (
        f"HTTP/1.1 200 Fixture\r\nTransfer-Encoding: {first}\r\n"
        "Transfer-Encoding: chunked\r\nConnection: close\r\n\r\n"
    ).encode() + body
    clock = executor.FakeClock()
    factory = provider.Factory([raw])
    result, _, _ = executor.run(
        tmp_path, pilot, [], transport=provider.adapter(pilot, factory, clock), clock=clock
    )
    assert result.status == "partial" and result.error == "transport_protocol_error"
    assert len(factory.connections) == 1 and factory.connections[0].closed


def test_explicit_null_token_is_not_missing(pilot: PilotPlan) -> None:
    factory = provider.Factory([provider.wire(b"{}")])
    clock = executor.FakeClock()
    transport = provider.adapter(pilot, factory, clock)
    with pytest.raises(AcquisitionError):
        transport.open({**pilot.requests[0].request.parameters(), "page_token": None}, 15)  # type: ignore[dict-item]
    assert factory.connections == []


def test_mutable_symbol_inventory_cannot_be_rebound(pilot: PilotPlan) -> None:
    symbols = list(pilot.requests[0].request.symbols)
    malformed = replace(pilot.requests[0].request, symbols=symbols)  # type: ignore[arg-type]
    factory = provider.Factory([])
    with pytest.raises(ValueError):
        AlpacaStreamTransport(
            (malformed,), Credentials("dummy-key", "dummy-secret"), _connection_factory=factory
        )
    assert factory.connections == []


@pytest.mark.parametrize("key", ["host", "endpoint", "url"])
def test_endpoint_override_never_reaches_connection(pilot: PilotPlan, key: str) -> None:
    factory = provider.Factory([])
    transport = provider.adapter(pilot, factory, executor.FakeClock())
    with pytest.raises(AcquisitionError):
        transport.open(
            {**pilot.requests[0].request.parameters(), key: "https://invalid.example/trading"}, 15
        )
    assert factory.connections == []


def test_default_tls_verifies_certificates_without_connecting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import socket
    import ssl
    from http.client import HTTPSConnection
    from typing import cast

    from labgdd.adapters.alpaca_stream import _https

    def forbidden(*args: object, **kwargs: object) -> object:
        raise AssertionError("network effect")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    connection = cast(HTTPSConnection, _https(4))
    try:
        assert connection.host == "data.alpaca.markets" and connection.port == 443
        context = vars(connection)["_context"]
        assert isinstance(context, ssl.SSLContext)
        assert context.verify_mode == ssl.CERT_REQUIRED
        assert context.check_hostname is True and connection.sock is None
    finally:
        connection.close()


@pytest.mark.parametrize("token", ["\ud800", "\udfff"])
def test_unencodable_token_has_controlled_failure(pilot: PilotPlan, token: str) -> None:
    factory = provider.Factory([provider.wire(b"{}")])
    transport = provider.adapter(pilot, factory, executor.FakeClock())
    with pytest.raises(AcquisitionError, match="transport_protocol_error"):
        transport.open({**pilot.requests[0].request.parameters(), "page_token": token}, 15)
    assert factory.connections == []


@pytest.mark.parametrize("header", ["-1", "+12", "1.0", "no-number"])
def test_malformed_content_length_no_body_acceptance(
    tmp_path: Path, pilot: PilotPlan, header: str
) -> None:
    clock = executor.FakeClock()
    body = executor.response(pilot).body
    factory = provider.Factory([provider.wire(body, headers={"Content-Length": header})])
    result, _, _ = executor.run(
        tmp_path, pilot, [], transport=provider.adapter(pilot, factory, clock), clock=clock
    )
    assert result.status == "partial" and result.error == "invalid_response_length"
    assert result.received_bytes == 0 and len(factory.connections) == 1


def test_unknown_length_body_respects_stream_quota(tmp_path: Path, pilot: PilotPlan) -> None:
    from labgdd.ml.acquisition_execution import RuntimeLimits

    body = executor.response(pilot).body
    clock = executor.FakeClock()
    raw = b"HTTP/1.1 200 Fixture\r\nConnection: close\r\n\r\n" + body
    factory = provider.Factory([raw])
    limits = replace(RuntimeLimits(), max_response_bytes=32, max_received_bytes=64)
    result, _, _ = executor.run(
        tmp_path,
        pilot,
        [],
        transport=provider.adapter(pilot, factory, clock),
        clock=clock,
        limits=limits,
    )
    assert result.status == "partial" and result.error == "response_too_large"
    assert result.received_bytes == 32 and len(factory.connections) == 1
    assert (result.root / "attempt-000001.bin").read_bytes() == body[:32]


def test_retry_after_and_exact_attempt_exhaustion(tmp_path: Path, pilot: PilotPlan) -> None:
    from labgdd.ml.acquisition_execution import RuntimeLimits

    clock = executor.FakeClock()
    factory = provider.Factory([provider.wire(b"rate", 429, {"Retry-After": "2"})])
    result, _, _ = executor.run(
        tmp_path,
        pilot,
        [],
        transport=provider.adapter(pilot, factory, clock),
        clock=clock,
        limits=replace(RuntimeLimits(), max_attempts=1),
    )
    assert result.status == "partial" and result.error == "attempt_budget"
    assert result.attempts == result.transport_dispatches == len(factory.connections) == 1
    assert clock.tick >= 2


def test_provider_error_body_is_raw_evidence_not_report_text(
    tmp_path: Path, pilot: PilotPlan
) -> None:
    clock = executor.FakeClock()
    sentinel = b"synthetic-private-provider-content"
    factory = provider.Factory([provider.wire(sentinel, 403)])
    result, _, _ = executor.run(
        tmp_path, pilot, [], transport=provider.adapter(pilot, factory, clock), clock=clock
    )
    assert (
        result.error == "http_403" and (result.root / "attempt-000001.bin").read_bytes() == sentinel
    )
    for path in result.root.rglob("*.json"):
        assert sentinel.decode() not in path.read_text()


def test_missing_chunk_terminator_cannot_complete(tmp_path: Path, pilot: PilotPlan) -> None:
    body = executor.response(pilot).body
    clock = executor.FakeClock()
    raw = (
        b"HTTP/1.1 200 Fixture\r\nTransfer-Encoding: chunked\r\n\r\n"
        + f"{len(body):x}\r\n".encode()
        + body
        + b"\r\n"
    )
    factory = provider.Factory([raw] * 3)
    result, _, _ = executor.run(
        tmp_path, pilot, [], transport=provider.adapter(pilot, factory, clock), clock=clock
    )
    assert result.status == "partial" and result.error == "retry_exhausted"
    assert len(factory.connections) == 3 and result.received_bytes == 3 * len(body)


def test_cancelled_final_read_preserves_prefix_and_stops(
    tmp_path: Path, pilot: PilotPlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    cancelled = [False]
    clock = executor.FakeClock()
    original = HTTPResponse.read1

    def read(response: HTTPResponse, n: int = 0) -> bytes:
        chunk = original(response, n)
        cancelled[0] = True
        return chunk

    monkeypatch.setattr(HTTPResponse, "read1", read)
    body = executor.response(pilot).body
    factory = provider.Factory([provider.wire(body)])
    transport = provider.adapter(pilot, factory, clock, cancelled=lambda: cancelled[0])
    result, _, _ = executor.run(
        tmp_path, pilot, [], transport=transport, clock=clock, cancelled=lambda: cancelled[0]
    )
    assert result.error == "cancelled" and len(factory.connections) == 1
    assert (result.root / "attempt-000001.bin").read_bytes() == body


def test_cyclic_tokens_stop_without_fourth_dispatch(tmp_path: Path, pilot: PilotPlan) -> None:
    clock = executor.FakeClock()
    factory = provider.Factory(
        [
            provider.wire(executor.response(pilot, token, minutes=i).body)
            for i, token in [(2, "a"), (3, "b"), (4, "a")]
        ]
    )
    result, _, _ = executor.run(
        tmp_path, pilot, [], transport=provider.adapter(pilot, factory, clock), clock=clock
    )
    assert result.error == "repeated_page_token" and result.status == "partial"
    assert len(factory.connections) == 3 and result.transport_dispatches == 3


def test_malformed_http_status_is_bounded_and_controlled(tmp_path: Path, pilot: PilotPlan) -> None:
    clock = executor.FakeClock()
    factory = provider.Factory([b"HTTP/1.1 nope Fixture\r\n\r\n"] * 3)
    result, _, _ = executor.run(
        tmp_path, pilot, [], transport=provider.adapter(pilot, factory, clock), clock=clock
    )
    assert result.status == "partial" and result.error == "retry_exhausted"
    assert len(factory.connections) == 3 and all(c.closed for c in factory.connections)
