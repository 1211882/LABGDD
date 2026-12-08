"""Synthetic protocol evidence, including actual loopback WebSocket framing."""

import asyncio
import json
from typing import Any

import pytest

from labgdd.adapters.alpaca import Credentials
from labgdd.adapters.alpaca_websocket import StreamError, StreamScope, capture, metrics


def bar(minute: int = 0, close: int = 100) -> dict[str, Any]:
    return dict(
        T="b", S="AAPL", t=f"2026-12-08T15:{minute:02d}:00Z", o=100, h=101, l=99, c=close, v=10
    )


class Fake:
    def __init__(self, rows: list[Any]) -> None:
        self.rows = iter(
            [
                [dict(T="success", msg="connected")],
                [dict(T="success", msg="authenticated")],
                [dict(T="subscription", bars=["AAPL", "MSFT"], trades=[], quotes=[])],
                *rows,
            ]
        )
        self.closed = False
        self.sent: list[str] = []

    async def send(self, message: str) -> None:
        self.sent.append(message)

    async def recv(self) -> str:
        row = next(self.rows)
        if isinstance(row, Exception):
            raise row
        return row if isinstance(row, str) else json.dumps(row)

    async def close(self) -> None:
        self.closed = True


def run(rows: list[Any], **kwargs: Any) -> tuple[dict[str, Any], list[dict[str, Any]], Fake]:
    ws = Fake(rows)
    output: list[dict[str, Any]] = []

    async def factory() -> Fake:
        return ws

    result = asyncio.run(
        capture(
            Credentials("fixture-key", "fixture-secret"),
            factory,
            output.append,
            StreamScope(seconds=2, **kwargs),
        )
    )
    return result, output, ws


def test_duplicate_revision_order_and_invalid() -> None:
    rows = [bar(1), bar(1), bar(0), bar(1, 101), dict(bar(2), v=-1)]
    result, output, ws = run([rows], events=5)
    assert result["status"] == "completed_scope" and ws.closed
    assert (
        result["valid"],
        result["invalid"],
        result["duplicates"],
        result["conflicts"],
        result["out_of_order"],
    ) == (4, 1, 1, 1, 1)
    assert len(output) == 5 and output[-1]["raw"]["v"] == -1
    assert not result["live_observations_verified"]
    assert all(not row["publication_authorized"] for row in output)
    assert 'mode="simulated_websocket"' in metrics(result)


@pytest.mark.parametrize(
    "message", ["not-json", "[]", '{"T":"b"}', '[{"T":"b","T":"b"}]', '[{"T":"b","c":NaN}]']
)
def test_malformed(message: str) -> None:
    result, _, ws = run([message])
    assert result["error"] == "malformed_stream_frame" and ws.closed


@pytest.mark.parametrize("code", [401, 402, 403, 405, 406, 407, 409])
def test_provider_rejection_never_leaks(code: int, caplog: pytest.LogCaptureFixture) -> None:
    ws = Fake([])
    ws.rows = iter(
        [[dict(T="success", msg="connected")], [dict(T="error", code=code, msg="fixture-secret")]]
    )

    async def factory() -> Fake:
        return ws

    result = asyncio.run(
        capture(
            Credentials("fixture-key", "fixture-secret"),
            factory,
            lambda row: None,
            StreamScope(seconds=1),
        )
    )
    assert result["error"] == "provider_stream_rejected" and result["connections"] == 1
    assert "fixture-secret" not in json.dumps(result) + caplog.text
    assert ws.closed


def test_reconnection_resubscribes_and_deduplicates() -> None:
    sockets = [Fake([[bar()], OSError("private exception")]), Fake([[bar(), bar(1)]])]
    pending = iter(sockets)

    async def factory() -> Fake:
        return next(pending)

    result = asyncio.run(
        capture(
            Credentials("fixture-key", "fixture-secret"),
            factory,
            lambda row: None,
            StreamScope(seconds=2, events=3),
        )
    )
    assert result["status"] == "completed_scope"
    assert result["reconnects"] == 1 and result["subscribed"] == 2
    assert result["duplicates"] == 1 and all(ws.closed for ws in sockets)


def test_backpressure_and_overflow() -> None:
    result, output, _ = run(
        [[bar(i) for i in range(10)]], events=10, capacity=1, consumer_delay=0.02
    )
    assert result["status"] == "completed_scope" and result["backpressure"] > 0
    assert result["queue_peak"] <= 1 and len(output) == 10
    result, _, _ = run(
        [[bar(i) for i in range(10)]],
        events=10,
        capacity=1,
        consumer_delay=0.1,
        queue_timeout=0.001,
    )
    assert result["error"] == "stream_queue_overflow" and result["queue_overflow"] == 1


def test_cancel_before_connection() -> None:
    async def scenario() -> dict[str, Any]:
        event = asyncio.Event()
        event.set()

        async def factory() -> Fake:
            raise AssertionError("must not connect")

        return await capture(
            Credentials("fixture-key", "fixture-secret"), factory, lambda row: None, cancelled=event
        )

    result = asyncio.run(scenario())
    assert result["error"] == "stream_cancelled" and result["connections"] == 0


def test_sink_failure_fails_closed() -> None:
    ws = Fake([[bar()]])

    async def factory() -> Fake:
        return ws

    def sink(row: dict[str, Any]) -> None:
        raise OSError("fixture-secret")

    result = asyncio.run(
        capture(
            Credentials("fixture-key", "fixture-secret"),
            factory,
            sink,
            StreamScope(seconds=1, events=1),
        )
    )
    assert result["status"] == "failed" and result["error"] == "stream_execution_failed"
    assert ws.closed


def test_subscription_and_symbol_limits() -> None:
    result, _, _ = run([[dict(bar(), S="JPM")]], events=1)
    assert result["error"] == "unapproved_stream_event"
    with pytest.raises(StreamError):
        StreamScope(symbols=("*",))


def test_real_loopback_websocket() -> None:
    from websockets.asyncio.client import connect
    from websockets.asyncio.server import ServerConnection, serve

    async def scenario() -> dict[str, Any]:
        async def handler(ws: ServerConnection) -> None:
            await ws.send(json.dumps([dict(T="success", msg="connected")]))
            auth = json.loads(await ws.recv())
            assert auth["action"] == "auth" and auth["key"] == "fixture-key"
            await ws.send(json.dumps([dict(T="success", msg="authenticated")]))
            subscription = json.loads(await ws.recv())
            assert subscription == dict(action="subscribe", bars=["AAPL", "MSFT"])
            await ws.send(json.dumps([dict(T="subscription", bars=["AAPL", "MSFT"])]))
            await ws.send(json.dumps([bar(), bar()]))
            await ws.wait_closed()

        async with serve(handler, "127.0.0.1", 0) as server:
            port = next(iter(server.sockets)).getsockname()[1]

            async def factory() -> Any:
                return await connect(f"ws://127.0.0.1:{port}", proxy=None)

            return await capture(
                Credentials("fixture-key", "fixture-secret"),
                factory,
                lambda row: None,
                StreamScope(seconds=2, events=2),
            )

    result = asyncio.run(scenario())
    assert result["status"] == "completed_scope" and result["duplicates"] == 1
    assert result["authenticated"] == result["subscribed"] == 1


def test_cancel_running_connection() -> None:
    async def scenario() -> tuple[dict[str, Any], Fake]:
        ws = Fake([])

        async def receive() -> str:
            await asyncio.sleep(10)
            return "[]"

        ws.recv = receive  # type: ignore[method-assign]

        async def factory() -> Fake:
            return ws

        task = asyncio.create_task(
            capture(Credentials("fixture-key", "fixture-secret"), factory, lambda row: None)
        )
        await asyncio.sleep(0.01)
        task.cancel()
        return await task, ws

    result, ws = asyncio.run(scenario())
    assert result["status"] == "cancelled" and ws.closed


def test_stream_metrics_without_replay_snapshot(tmp_path: Any) -> None:
    from scripts.delivery_sprint import metrics_text

    (tmp_path / "streaming-simulated_websocket.json").write_text(
        json.dumps(dict(mode="simulated_websocket", subscribed=1)), encoding="utf-8"
    )
    output = metrics_text(tmp_path / "absent.json")
    assert 'labgdd_stream_subscribed{mode="simulated_websocket"} 1.0' in output
    assert "labgdd_delivery_snapshot_available 0" in output


def test_decimal_representation_is_not_a_revision() -> None:
    equivalent = dict(bar(), o=100.0, h=101.0, l=99.0, c=100.0)
    result, output, _ = run([[bar(), equivalent]], events=2)
    assert result["duplicates"] == 1 and result["conflicts"] == 0
    assert len(output) == 2


@pytest.mark.parametrize(
    "options",
    [
        dict(capacity=1.5),
        dict(events=True),
        dict(connections=1.5),
        dict(seconds=float("nan")),
        dict(symbols=("AAPL", "AAPL")),
    ],
)
def test_scope_rejects_nonintegral_or_invalid_limits(options: dict[str, Any]) -> None:
    with pytest.raises(StreamError, match="invalid_stream_scope"):
        StreamScope(**options)


def test_live_transport_disables_redirects_and_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    from collections.abc import Generator

    from labgdd.adapters.alpaca_websocket import ENDPOINT, iex_connection

    captured: dict[str, Any] = {}

    class Connect:
        def __init__(self, uri: str, **kwargs: Any) -> None:
            captured.update(uri=uri, **kwargs)
            rejected = RuntimeError("redirect")
            assert self.process_redirect(rejected) is rejected

        def process_redirect(self, exc: Exception) -> Exception | str:
            raise AssertionError("must be overridden")

        def __await__(self) -> Generator[Any, None, Fake]:
            async def ready() -> Fake:
                return Fake([])

            return ready().__await__()

    monkeypatch.setattr("websockets.asyncio.client.connect", Connect)
    asyncio.run(iex_connection())
    assert captured["uri"] == ENDPOINT and captured["proxy"] is None
    assert captured["compression"] is None and captured["max_size"] == 65536
    assert captured["max_queue"] == 8 and "additional_headers" not in captured


def test_missing_credentials_never_connects() -> None:
    async def factory() -> Fake:
        raise AssertionError("must not connect")

    with pytest.raises(StreamError, match="missing_stream_credentials"):
        asyncio.run(capture(Credentials("", ""), factory, lambda row: None))
