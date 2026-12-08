"""Bounded exploratory minute-bar streaming; never grants publication authority."""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, Protocol

from labgdd.adapters.alpaca import Credentials
from labgdd.config import Settings
from labgdd.domain.market_bar import ContractError, valid_symbol
from labgdd.processing.historical import normalize_observation

ENDPOINT = "wss://stream.data.alpaca.markets/v2/iex"


class StreamError(RuntimeError):
    """Only fixed safe error codes may cross the adapter boundary."""


class Socket(Protocol):
    async def send(self, message: str) -> None: ...
    async def recv(self) -> str | bytes: ...
    async def close(self) -> None: ...


Factory = Callable[[], Awaitable[Socket]]
Sink = Callable[[dict[str, Any]], None]


@dataclass(frozen=True)
class StreamScope:
    symbols: tuple[str, ...] = ("AAPL", "MSFT")
    seconds: float = 300
    connections: int = 2
    frames: int = 1000
    events: int = 1000
    capacity: int = 64
    queue_timeout: float = 2
    consumer_delay: float = 0
    allowed_symbols: tuple[str, ...] = ("AAPL", "MSFT")

    @classmethod
    def from_settings(cls, settings: Settings, symbols: tuple[str, ...]) -> StreamScope:
        allowed = tuple(sorted(s for group in settings.universe.values() for s in group))
        return cls(symbols=tuple(sorted(symbols)), allowed_symbols=allowed)

    def __post_init__(self) -> None:
        if (
            any(
                type(value) is not int
                for value in (self.connections, self.frames, self.events, self.capacity)
            )
            or not isinstance(self.symbols, tuple)
            or not all(isinstance(value, str) for value in self.symbols)
            or not self.symbols
            or len(set(self.symbols)) != len(self.symbols)
            or not self.allowed_symbols
            or not all(valid_symbol(s) for s in self.allowed_symbols)
            or not set(self.symbols) <= set(self.allowed_symbols)
            or not 0 < self.seconds <= 300
            or not 1 <= self.connections <= 2
            or not 1 <= self.frames <= 1000
            or not 1 <= self.events <= 1000
            or not 1 <= self.capacity <= 64
            or not 0 < self.queue_timeout <= 2
            or not 0 <= self.consumer_delay <= 1
        ):
            raise StreamError("invalid_stream_scope")


async def iex_connection() -> Socket:
    # No credential-bearing library debug logs; credentials are sent after TLS.
    from websockets.asyncio.client import connect

    logger = logging.Logger("labgdd.websocket.private", level=logging.CRITICAL + 1)
    logger.addHandler(logging.NullHandler())

    class FixedEndpointConnect(connect):
        def process_redirect(self, exc: Exception) -> Exception:
            # Never send message-based credentials to a redirected endpoint.
            return exc

    return await FixedEndpointConnect(
        ENDPOINT,
        proxy=None,
        compression=None,
        open_timeout=5,
        close_timeout=1,
        ping_interval=20,
        ping_timeout=5,
        max_size=65536,
        max_queue=8,
        logger=logger,
    )


async def capture(
    credentials: Credentials,
    factory: Factory,
    sink: Sink,
    scope: StreamScope | None = None,
    *,
    mode: str = "simulated_websocket",
    cancelled: asyncio.Event | None = None,
) -> dict[str, Any]:
    if not credentials.key.strip() or not credentials.secret.strip():
        raise StreamError("missing_stream_credentials")
    scope = scope or StreamScope()
    if mode not in {"simulated_websocket", "authenticated_live_iex"}:
        raise StreamError("invalid_stream_mode")
    loop = asyncio.get_running_loop()
    started = loop.time()
    deadline = started + scope.seconds
    queue: asyncio.Queue[tuple[dict[str, Any], datetime, float] | None] = asyncio.Queue(
        scope.capacity
    )
    stats: dict[str, Any] = dict(
        mode=mode,
        source="alpaca",
        feed="iex",
        timeframe="1Min",
        symbols=list(scope.symbols),
        connections=0,
        reconnects=0,
        frames=0,
        authenticated=0,
        subscribed=0,
        received=0,
        valid=0,
        invalid=0,
        duplicates=0,
        conflicts=0,
        out_of_order=0,
        backpressure=0,
        queue_peak=0,
        queue_overflow=0,
        malformed=0,
        failures=0,
        queue_wait_sum=0.0,
        queue_wait_count=0,
        processing_sum=0.0,
        processing_count=0,
        event_age_sum=0.0,
        event_age_count=0,
        publication_authorized=False,
    )
    seen: dict[tuple[str, str], str] = {}
    latest: dict[str, datetime] = {}

    async def receive(ws: Socket) -> list[dict[str, Any]]:
        if stats["frames"] >= scope.frames:
            raise StreamError("frame_budget_exhausted")
        message = await asyncio.wait_for(
            ws.recv(), timeout=min(5, max(0.001, deadline - loop.time()))
        )
        stats["frames"] += 1
        try:
            if len(message.encode("utf-8") if isinstance(message, str) else message) > 65536:
                raise ValueError

            def no_constant(value: str) -> None:
                raise ValueError

            def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
                obj: dict[str, Any] = {}
                for key, value in pairs:
                    if key in obj:
                        raise ValueError
                    obj[key] = value
                return obj

            rows = json.loads(
                message, parse_float=Decimal, parse_constant=no_constant, object_pairs_hook=unique
            )
            if not isinstance(rows, list) or not 1 <= len(rows) <= 256:
                raise ValueError
            if not all(isinstance(row, dict) for row in rows):
                raise ValueError
        except (ValueError, TypeError, UnicodeError):
            stats["malformed"] += 1
            raise StreamError("malformed_stream_frame") from None
        if any(row.get("T") == "error" for row in rows):
            raise StreamError("provider_stream_rejected")
        return rows

    async def consumer() -> None:
        while True:
            item = await queue.get()
            if item is None:
                return
            raw, arrival, receipt = item
            processing = loop.time()
            stats["queue_wait_sum"] += processing - receipt
            stats["queue_wait_count"] += 1
            symbol = raw["S"]
            valid, duplicate, conflict, late = True, False, False, False
            canonical_time: str | None = None
            try:
                identifier = hashlib.sha256(
                    (json.dumps(raw, default=str, sort_keys=True) + arrival.isoformat()).encode()
                ).hexdigest()
                bar = normalize_observation(raw, symbol, arrival, identifier)
                canonical_time = bar.event_time.isoformat()
                key = (symbol, canonical_time)
                # Provider counters/VWAP do not alter the canonical OHLCV key.
                digest = hashlib.sha256(
                    json.dumps(
                        [
                            (
                                format(getattr(bar, field).normalize(), "f")
                                if isinstance(getattr(bar, field), Decimal)
                                else str(getattr(bar, field))
                            )
                            for field in ("open", "high", "low", "close", "volume")
                        ]
                    ).encode()
                ).hexdigest()
                duplicate = seen.get(key) == digest
                conflict = key in seen and not duplicate
                late = symbol in latest and bar.event_time < latest[symbol]
                if key not in seen:
                    seen[key] = digest
                latest[symbol] = max(bar.event_time, latest.get(symbol, bar.event_time))
                stats["event_age_sum"] += (arrival - bar.event_time).total_seconds()
                stats["event_age_count"] += 1
            except ContractError:
                valid = False
            stats["valid" if valid else "invalid"] += 1
            stats["duplicates"] += int(duplicate)
            stats["conflicts"] += int(conflict)
            stats["out_of_order"] += int(late)
            # Only documented bar fields survive; arbitrary provider text never does.
            safe_raw = {
                key: raw[key]
                for key in ("T", "S", "t", "o", "h", "l", "c", "v", "n", "vw")
                if key in raw
            }
            encoded = json.dumps(safe_raw, default=str)
            for value in (credentials.key, credentials.secret):
                if value:
                    encoded = encoded.replace(value, "[REDACTED]")
            sink(
                dict(
                    raw=json.loads(encoded),
                    event_time=canonical_time,
                    arrived_at=arrival.isoformat(),
                    source="alpaca",
                    feed="iex",
                    mode=mode,
                    valid=valid,
                    duplicate=duplicate,
                    conflicting_revision=conflict,
                    out_of_order=late,
                    publication_authorized=False,
                )
            )
            if scope.consumer_delay:
                await asyncio.sleep(scope.consumer_delay)
            stats["processing_sum"] += loop.time() - processing
            stats["processing_count"] += 1

    async def producer() -> None:
        while loop.time() < deadline and stats["received"] < scope.events:
            if cancelled is not None and cancelled.is_set():
                raise StreamError("stream_cancelled")
            if stats["connections"] >= scope.connections:
                raise StreamError("connection_budget_exhausted")
            stats["connections"] += 1
            ws: Socket | None = None
            try:
                ws = await asyncio.wait_for(factory(), timeout=min(5, deadline - loop.time()))
                welcome = await receive(ws)
                if welcome != [{"T": "success", "msg": "connected"}]:
                    raise StreamError("unexpected_stream_welcome")
                await asyncio.wait_for(
                    ws.send(
                        json.dumps(
                            dict(action="auth", key=credentials.key, secret=credentials.secret)
                        )
                    ),
                    2,
                )
                if await receive(ws) != [{"T": "success", "msg": "authenticated"}]:
                    raise StreamError("authentication_not_confirmed")
                stats["authenticated"] += 1
                await asyncio.wait_for(
                    ws.send(json.dumps(dict(action="subscribe", bars=list(scope.symbols)))), 2
                )
                rows = await receive(ws)
                if (
                    len(rows) != 1
                    or rows[0].get("T") != "subscription"
                    or set(rows[0].get("bars", [])) != set(scope.symbols)
                ):
                    raise StreamError("subscription_not_confirmed")
                if any(value for key, value in rows[0].items() if key not in {"T", "bars"}):
                    raise StreamError("unexpected_stream_subscription")
                stats["subscribed"] += 1
                while loop.time() < deadline and stats["received"] < scope.events:
                    if cancelled is not None and cancelled.is_set():
                        raise StreamError("stream_cancelled")
                    try:
                        rows = await receive(ws)
                    except TimeoutError:
                        continue
                    for raw in rows:
                        if stats["received"] >= scope.events:
                            break
                        if raw.get("T") != "b" or raw.get("S") not in scope.symbols:
                            raise StreamError("unapproved_stream_event")
                        stats["received"] += 1
                        if queue.full():
                            stats["backpressure"] += 1
                        try:
                            await asyncio.wait_for(
                                queue.put((raw, datetime.now(UTC), loop.time())),
                                scope.queue_timeout,
                            )
                        except TimeoutError:
                            stats["queue_overflow"] += 1
                            raise StreamError("stream_queue_overflow") from None
                        stats["queue_peak"] = max(stats["queue_peak"], queue.qsize())
            except StreamError:
                raise
            except Exception:
                if stats["connections"] >= scope.connections:
                    raise StreamError("connection_budget_exhausted") from None
                stats["reconnects"] += 1
                await asyncio.sleep(
                    min(0.25 * stats["connections"], max(0, deadline - loop.time()))
                )
            finally:
                if ws is not None:
                    try:
                        await asyncio.wait_for(ws.close(), 1)
                    except Exception:
                        pass
        await queue.put(None)

    tasks = [asyncio.create_task(producer()), asyncio.create_task(consumer())]
    try:
        async with asyncio.timeout(scope.seconds + 3):
            await asyncio.gather(*tasks)
        stats["status"] = "completed_scope"
    except asyncio.CancelledError:
        stats["status"] = "cancelled"
        stats["error"] = "stream_cancelled"
        stats["failures"] += 1
    except Exception as error:
        stats["status"] = "failed"
        stats["error"] = str(error) if isinstance(error, StreamError) else "stream_execution_failed"
        stats["failures"] += 1
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
    stats["duration_seconds"] = loop.time() - started
    stats["live_observations_verified"] = (
        mode == "authenticated_live_iex" and stats["subscribed"] > 0 and stats["valid"] > 0
    )
    return stats


def metrics(stats: dict[str, Any]) -> str:
    mode = stats.get("mode")
    if mode not in {"simulated_websocket", "authenticated_live_iex"}:
        raise StreamError("invalid_stream_mode")
    names = (
        "connections",
        "reconnects",
        "frames",
        "authenticated",
        "subscribed",
        "received",
        "valid",
        "invalid",
        "duplicates",
        "conflicts",
        "out_of_order",
        "backpressure",
        "queue_peak",
        "queue_overflow",
        "malformed",
        "failures",
        "queue_wait_sum",
        "queue_wait_count",
        "processing_sum",
        "processing_count",
        "event_age_sum",
        "event_age_count",
    )
    return "".join(
        f'labgdd_stream_{name}{{mode="{mode}"}} {float(stats.get(name, 0))}\n' for name in names
    )
