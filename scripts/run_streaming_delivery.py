"""Explicit bounded WebSocket demonstration; no publication or historical acquisition."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from labgdd.adapters.alpaca import Credentials
from labgdd.adapters.alpaca_websocket import StreamScope, capture, iex_connection, metrics
from scripts.acquire_exploratory_pilot import load_credentials

ROOT = Path(__file__).resolve().parents[1]


async def execute(*, live_authorized: bool, seconds: float = 120) -> Path:
    scope = StreamScope(seconds=seconds)
    mode = "authenticated_live_iex" if live_authorized else "simulated_websocket"
    parent = ROOT / "data/exploratory/streaming_delivery"
    if any(path.is_symlink() for path in (parent, *parent.parents)):
        raise ValueError("unsafe_stream_storage")
    run = parent / f"run={uuid4()}"
    run.mkdir(parents=True, exist_ok=False)
    started = datetime.now(UTC).isoformat()
    raw_path = run / "observations.jsonl"
    credentials = load_credentials(ROOT) if live_authorized else Credentials("fixture", "dummy")
    if live_authorized:
        factory = iex_connection
    else:
        from websockets.asyncio.client import connect
        from websockets.asyncio.server import ServerConnection, serve

        async def handler(ws: ServerConnection) -> None:
            await ws.send(json.dumps([dict(T="success", msg="connected")]))
            await ws.recv()
            await ws.send(json.dumps([dict(T="success", msg="authenticated")]))
            await ws.recv()
            await ws.send(json.dumps([dict(T="subscription", bars=["AAPL", "MSFT"])]))
            row = dict(T="b", S="AAPL", t="2026-09-15T13:30:00Z", o=100, h=101, l=99, c=100, v=10)
            await ws.send(json.dumps([row, row, dict(row, t="2026-09-15T13:29:00Z")]))
            await ws.wait_closed()

        server = await serve(handler, "127.0.0.1", 0)
        port = next(iter(server.sockets)).getsockname()[1]

        async def factory() -> Any:
            return await connect(f"ws://127.0.0.1:{port}", proxy=None)

        scope = StreamScope(seconds=seconds, events=3)
    written = 0

    def persist(row: dict[str, Any]) -> None:
        nonlocal written
        encoded = (json.dumps(row, sort_keys=True) + "\n").encode()
        written += len(encoded)
        if written > 128 * 1024 * 1024:
            raise ValueError("stream_storage_budget")
        raw.write(encoded)

    try:
        with raw_path.open("xb") as raw:
            result = await capture(credentials, factory, persist, scope, mode=mode)
            raw.flush()
            os.fsync(raw.fileno())
    finally:
        if not live_authorized:
            server.close()
            await server.wait_closed()
    result.update(
        started_at=started,
        ended_at=datetime.now(UTC).isoformat(),
        schema_version="exploratory-websocket-evidence-v1",
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        adapter_sha256=hashlib.sha256(
            (ROOT / "src/labgdd/adapters/alpaca_websocket.py").read_bytes()
        ).hexdigest(),
        scope=dict(
            symbols=list(scope.symbols),
            seconds=scope.seconds,
            max_connections=scope.connections,
            max_frames=scope.frames,
            max_events=scope.events,
            queue_capacity=scope.capacity,
        ),
        observations_sha256=hashlib.sha256(raw_path.read_bytes()).hexdigest(),
    )
    (run / "manifest.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (run / "metrics.prom").write_text(metrics(result), encoding="utf-8")
    # Mutable monitoring pointer; immutable run artifacts above remain unchanged.
    runtime = ROOT / "data/delivery/runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    temp = runtime / f"streaming-{uuid4()}.tmp"
    temp.write_text(json.dumps(result, sort_keys=True), encoding="utf-8")
    temp.replace(runtime / f"streaming-{mode}.json")
    print(
        json.dumps(
            dict(
                run=str(run),
                mode=mode,
                status=result["status"],
                valid=result["valid"],
                received=result["received"],
                live_observations_verified=result["live_observations_verified"],
            )
        )
    )
    return run


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live-authorized",
        action="store_true",
        help="Only after separate explicit live-session authorization",
    )
    parser.add_argument("--seconds", type=float, default=120)
    args = parser.parse_args()
    asyncio.run(execute(live_authorized=args.live_authorized, seconds=args.seconds))


if __name__ == "__main__":
    main()
