"""Internal Alpaca HTTPS streaming integration; production orchestration remains denied."""

import math
import time
from collections.abc import Callable, Mapping
from dataclasses import replace
from http.client import HTTPException, HTTPResponse, HTTPSConnection, IncompleteRead
from typing import Protocol, cast
from urllib.parse import urlencode

from labgdd.adapters.alpaca import AcquisitionError, Credentials
from labgdd.historical_config import HistoricalRequest

_HOST = "data.alpaca.markets"
_PATH = "/v2/stocks/bars"
_HEADERS = {
    "content-length",
    "content-encoding",
    "content-type",
    "date",
    "retry-after",
    "x-request-id",
}


class _Socket(Protocol):
    def settimeout(self, value: float) -> None: ...


class _Connection(Protocol):
    sock: _Socket | None

    def request(self, method: str, url: str, *, headers: Mapping[str, str]) -> None: ...
    def getresponse(self) -> HTTPResponse: ...
    def close(self) -> None: ...


def _https(timeout: float) -> _Connection:
    # HTTPSConnection uses the standard verified TLS context. No redirects/proxies,
    # endpoint overrides, environment credentials, retries or eager connection.
    return cast(_Connection, HTTPSConnection(_HOST, timeout=timeout))


class _Stream:
    def __init__(
        self,
        response: HTTPResponse,
        connection: _Connection,
        sock: _Socket | None,
        timeout: float,
        deadline: float,
        minimum_tick: float,
        monotonic: Callable[[], float],
        cancelled: Callable[[], bool],
        redact: Callable[[str], str],
    ) -> None:
        self._response, self._connection, self._socket = response, connection, sock
        self._timeout, self._deadline = timeout, deadline
        self._monotonic, self._cancelled = monotonic, cancelled
        self._last = monotonic()
        if not math.isfinite(self._last) or self._last < minimum_tick:
            raise AcquisitionError("clock_error")
        if cancelled():
            raise AcquisitionError("cancelled")
        if self._last >= deadline:
            raise AcquisitionError("duration_budget")
        framing: dict[str, str] = {}
        for key, value in response.getheaders():
            name = key.lower()
            if name in framing and name in _HEADERS | {"transfer-encoding"}:
                raise AcquisitionError("transport_protocol_error")
            framing[name] = value
        if "transfer-encoding" in framing and (
            framing["transfer-encoding"].lower() != "chunked" or "content-length" in framing
        ):
            raise AcquisitionError("transport_protocol_error")
        self._closed = False
        self._failure: str | None = None
        self.status = response.status
        headers: dict[str, str] = {}
        for key, value in response.getheaders():
            name = key.lower()
            if name in headers:
                raise AcquisitionError("transport_protocol_error")
            if name in _HEADERS:
                headers[name] = redact(value)
        self.headers: Mapping[str, str] = headers
        # HTTP framing, not JSON/schema completion. Executor checks declared length.
        self.complete = response.length == 0

    def read(self, maximum_bytes: int) -> bytes:
        if type(maximum_bytes) is not int or not 1 <= maximum_bytes <= 65536:
            raise AcquisitionError("transport_protocol_error")
        if self._closed:
            raise AcquisitionError("transport_protocol_error")
        if self._cancelled():
            raise AcquisitionError("cancelled")
        if self._failure is not None:
            raise AcquisitionError(self._failure)
        now = self._monotonic()
        if not math.isfinite(now) or now < self._last:
            raise AcquisitionError("clock_error")
        self._last = now
        if now >= self._deadline:
            raise AcquisitionError("duration_budget")
        if self.complete:
            return b""
        try:
            if self._socket is not None:
                self._socket.settimeout(min(self._timeout, self._deadline - now))
            chunk = self._response.read1(maximum_bytes)
        except IncompleteRead as error:
            # Keep any prefix that crossed the boundary; report failure on next read.
            chunk = error.partial
            self._failure = "transport_unavailable"
            if not chunk:
                raise AcquisitionError("transport_unavailable") from None
        except (OSError, HTTPException):
            raise AcquisitionError("transport_unavailable") from None
        if type(chunk) is not bytes or len(chunk) > maximum_bytes:
            raise AcquisitionError("transport_protocol_error")
        after = self._monotonic()
        if not math.isfinite(after) or after < self._last:
            self._failure = "clock_error"
        else:
            self._last = after
            if self._cancelled():
                self._failure = "cancelled"
            elif after >= self._deadline:
                self._failure = "duration_budget"
        # Return admitted bytes for forensic capture, but force another read to surface
        # a late/cancelled/invalid attempt before framing can be declared complete.
        self.complete = self._failure is None and (not chunk or self._response.length == 0)
        if not chunk and self._failure is not None:
            raise AcquisitionError(self._failure)
        return chunk

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            try:
                try:
                    self._response.close()
                finally:
                    self._connection.close()
            except Exception:
                raise AcquisitionError("transport_protocol_error") from None


class AlpacaStreamTransport:
    """Exact-request streamed transport; not an execution authorization interface.

    Call only from separately reviewed orchestration. Construction performs no I/O.
    Credentials are explicit existing Credentials; no additional loader is provided.
    The private connection factory is for offline tests, never a production config.
    """

    def __init__(
        self,
        requests: tuple[HistoricalRequest, ...],
        credentials: Credentials,
        *,
        cancelled: Callable[[], bool] = lambda: False,
        monotonic: Callable[[], float] = time.monotonic,
        _connection_factory: Callable[[float], _Connection] = _https,
    ) -> None:
        if type(requests) is not tuple or not 1 <= len(requests) <= 2:
            raise ValueError("stream transport: explicit bounded request inventory required")
        if any(type(r) is not HistoricalRequest or type(r.symbols) is not tuple for r in requests):
            raise ValueError("stream transport: immutable request inventory required")
        self._requests = tuple(replace(r) for r in requests)
        if len({tuple(sorted(r.parameters().items())) for r in requests}) != len(requests):
            raise ValueError("stream transport: repeated request inventory")
        if type(credentials) is not Credentials or any(
            type(v) is not str or not v.strip() or any(ord(c) < 33 or ord(c) > 126 for c in v)
            for v in (credentials.key, credentials.secret)
        ):
            raise ValueError("stream transport: invalid credentials")
        self._credentials = credentials
        self._cancelled, self._monotonic, self._factory = cancelled, monotonic, _connection_factory

    def open(self, parameters: Mapping[str, str], timeout: float) -> _Stream:
        params = dict(parameters)
        if any(type(k) is not str or type(v) is not str for k, v in params.items()):
            raise AcquisitionError("transport_protocol_error")
        token = params.pop("page_token", None)
        matches = [r for r in self._requests if r.parameters() == params]
        if len(matches) != 1 or (
            token is not None
            and (
                type(token) is not str
                or not token
                or len(token) > 4096
                or any(ord(c) < 32 or ord(c) == 127 for c in token)
            )
        ):
            raise AcquisitionError("transport_protocol_error")
        if (
            type(timeout) not in (int, float)
            or not math.isfinite(timeout)
            or not (0 < timeout <= matches[0].timeout_seconds)
        ):
            raise AcquisitionError("transport_protocol_error")
        if self._cancelled():
            raise AcquisitionError("cancelled")
        started = self._monotonic()
        if not math.isfinite(started):
            raise AcquisitionError("clock_error")
        if token is not None:
            params["page_token"] = token
        try:
            target = _PATH + "?" + urlencode(sorted(params.items()))
        except UnicodeError:
            raise AcquisitionError("transport_protocol_error") from None
        connection: _Connection | None = None
        response: HTTPResponse | None = None
        try:
            connection = self._factory(timeout)
            connection.request(
                "GET",
                target,
                headers=self._credentials.headers(),
            )
            sock = connection.sock  # Retain timeout control when HTTP closes/detaches socket.
            now = self._monotonic()
            if not math.isfinite(now) or now < started:
                raise AcquisitionError("clock_error")
            if self._cancelled():
                raise AcquisitionError("cancelled")
            if now >= started + timeout:
                raise AcquisitionError("duration_budget")
            if sock is not None:
                sock.settimeout(started + timeout - now)
            response = connection.getresponse()
            return _Stream(
                response,
                connection,
                sock,
                timeout,
                started + timeout,
                now,
                self._monotonic,
                self._cancelled,
                self._redact,
            )
        except AcquisitionError:
            _cleanup(response, connection)
            raise
        except (OSError, HTTPException):
            _cleanup(response, connection)
            raise AcquisitionError("transport_unavailable") from None

    def _redact(self, value: str) -> str:
        for secret in sorted(
            (self._credentials.key, self._credentials.secret), key=len, reverse=True
        ):
            value = value.replace(secret, "[redacted]")
        return value


def _cleanup(response: HTTPResponse | None, connection: _Connection | None) -> None:
    for resource in (response, connection):
        if resource is not None:
            try:
                resource.close()
            except Exception:
                pass  # Preserve the controlled primary error, never foreign cleanup text.
