"""Shared bounded capture engine; production trust is supplied only by reviewed orchestration."""

import hashlib
import json
import math
import os
import shutil
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import BinaryIO, Protocol, cast
from uuid import UUID, uuid5

from labgdd.adapters.alpaca import AcquisitionError, AlpacaREST, Credentials, HttpResponse
from labgdd.adapters.bronze import BronzeAcquisition, sha256
from labgdd.config import load_settings
from labgdd.ml.acquisition_evidence import ERRORS, inspect_completed_manifest
from labgdd.ml.acquisition_pilot import PilotPlan, PilotRequest
from labgdd.ml.volatility import utc
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.historical import acquire_historical, parse_page
from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import _canonical, _sha

VERSION = "ml-acquisition-execution-evidence-v1"
STOP_CODES = {
    "authorization_invalid",
    "logical_request_budget",
    "attempt_budget",
    "page_budget",
    "received_byte_budget",
    "written_byte_budget",
    "response_too_large",
    "duration_budget",
    "cancelled",
    "insufficient_disk",
    "transport_protocol_error",
    "source_mismatch",
    "configuration_mismatch",
    "clock_error",
    "interrupted",
    "storage_failed_uncommitted",
    "diagnostic_write_failed",
    "response_length_mismatch",
    "invalid_response_length",
    "unsupported_response_encoding",
}


class Clock(Protocol):
    def utc(self) -> datetime: ...
    def monotonic(self) -> float: ...
    def sleep(self, seconds: float) -> None: ...


class ResponseStream(Protocol):
    status: int
    headers: Mapping[str, str]
    complete: bool

    def read(self, maximum_bytes: int) -> bytes: ...
    def close(self) -> None: ...


class CaptureTransport(Protocol):
    """Cooperative bounded stream; evidence domain and authority are separate."""

    def open(self, parameters: Mapping[str, str], timeout: float) -> ResponseStream: ...


SyntheticTransport = CaptureTransport  # Compatibility for existing offline fixtures.


@dataclass(frozen=True, slots=True)
class _CaptureContext:
    kind: str = "synthetic_fixture"
    authorization_json: str | None = None

    def __post_init__(self) -> None:
        if self.kind == "synthetic_fixture":
            if self.authorization_json is not None:
                raise ValueError("capture: legacy fixture cannot carry execution approval")
        elif self.kind not in {"production_equivalent_fixture", "provider_capture"} or (
            self.authorization_json is None or type(json.loads(self.authorization_json)) is not dict
        ):
            raise ValueError("capture: invalid evidence context")

    @property
    def authorized(self) -> bool:
        return self.kind == "provider_capture"

    @property
    def stamp(self) -> dict[str, object]:
        if self.kind == "synthetic_fixture":
            return {"schema_version": VERSION, "evidence_kind": self.kind}
        return {
            "schema_version": "ml-authorized-acquisition-execution-evidence-v1",
            "evidence_kind": self.kind,
            "authorization": json.loads(self.authorization_json or "{}"),
        }


_LEGACY_CONTEXT = _CaptureContext()


@dataclass(frozen=True, slots=True)
class RuntimeLimits:
    max_logical_requests: int = 2
    max_attempts: int = 30
    max_pages: int = 10
    max_received_bytes: int = 32 * 1024 * 1024
    max_written_bytes: int = 128 * 1024 * 1024
    max_response_bytes: int = 16 * 1024 * 1024
    max_duration_seconds: int = 1200
    diagnostic_reserve_bytes: int = 65536
    min_free_bytes: int = 64 * 1024 * 1024

    def __post_init__(self) -> None:
        if (
            any(type(v) is not int or not 0 < v <= 2**63 - 1 for v in asdict(self).values())
            or self.max_response_bytes > 16 * 1024 * 1024
            or self.max_response_bytes > self.max_received_bytes
            or not 4096 <= self.diagnostic_reserve_bytes < self.max_written_bytes
            or self.max_logical_requests > 2
            or self.max_pages > 10
            or self.max_attempts > 30
        ):
            raise ValueError("execution: invalid bounded runtime limits")

    @property
    def fingerprint(self) -> str:
        return _digest(("ml-acquisition-runtime-limits-v1", asdict(self)))


class _Budget:
    def __init__(
        self, limits: RuntimeLimits, clock: Clock, cancelled: Callable[[], bool], root: Path
    ):
        self.limits, self.clock, self.cancelled, self.root = limits, clock, cancelled, root
        self.started = self.last_tick = float(clock.monotonic())
        self.last_utc = clock.utc()
        self.requests = self.attempts = self.pages = self.received = self.written = 0
        self.dispatches = 0
        self.commits = 0
        if not math.isfinite(self.started) or not utc(self.last_utc):
            raise AcquisitionError("clock_error")

    def now(self) -> datetime:
        value = self.clock.utc()
        if not utc(value) or value < self.last_utc:
            raise AcquisitionError("clock_error")
        self.last_utc = value
        return value

    def check(self) -> float:
        value = float(self.clock.monotonic())
        if not math.isfinite(value) or value < self.last_tick:
            raise AcquisitionError("clock_error")
        self.last_tick = value
        if self.cancelled():
            raise AcquisitionError("cancelled")
        remaining = self.limits.max_duration_seconds - (value - self.started)
        if remaining <= 0:
            raise AcquisitionError("duration_budget")
        return remaining

    def write_allowance(self, count: int, diagnostic: bool, capture: bool) -> None:
        if not diagnostic:
            if not capture:
                self.check()
            if shutil.disk_usage(self.root).free < self.limits.min_free_bytes + count:
                raise AcquisitionError("insufficient_disk")
        ceiling = self.limits.max_written_bytes - (
            0 if diagnostic else self.limits.diagnostic_reserve_bytes
        )
        if self.written + count > ceiling:
            raise AcquisitionError("written_byte_budget")

    def dispatch_ready(self) -> float:
        remaining = self.check()
        if self.received >= self.limits.max_received_bytes:
            raise AcquisitionError("received_byte_budget")
        self.write_allowance(1, False, False)
        return remaining

    def sleep(self, seconds: float) -> None:
        if not math.isfinite(seconds) or seconds < 0 or seconds >= self.check():
            raise AcquisitionError("duration_budget")
        self.clock.sleep(seconds)
        self.check()


class _LimitedFile:
    def __init__(self, stream: BinaryIO, budget: _Budget, diagnostic: bool, capture: bool):
        self.stream, self.budget, self.diagnostic, self.capture = (
            stream,
            budget,
            diagnostic,
            capture,
        )

    @property
    def closed(self) -> bool:
        return self.stream.closed

    def writable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.stream.tell()

    def seek(self, offset: int, whence: int = 0) -> int:
        return self.stream.seek(offset, whence)

    def write(self, data: bytes) -> int:
        self.budget.write_allowance(len(data), self.diagnostic, self.capture)
        position = self.stream.tell()
        try:
            count = self.stream.write(data)
        except BaseException:
            try:
                charged = max(0, self.stream.tell() - position)
            except (OSError, ValueError):
                charged = len(data)
            self.budget.written += charged
            raise
        self.budget.written += count
        if count != len(data):
            raise OSError("short bounded write")
        return count

    def flush(self) -> None:
        self.stream.flush()

    def fileno(self) -> int:
        return self.stream.fileno()


@contextmanager
def _atomic(
    path: Path, budget: _Budget, *, diagnostic: bool = False, capture: bool = False
) -> Iterator[BinaryIO]:
    pending = path.with_name("pending-" + path.name)
    if path.exists():
        raise FileExistsError("execution: immutable artifact exists")
    with pending.open("xb", buffering=0) as raw:
        stream = _LimitedFile(raw, budget, diagnostic, capture)
        yield cast(BinaryIO, stream)
        stream.flush()
        os.fsync(stream.fileno())
    if not capture:
        budget.check()
    os.link(pending, path)  # Exclusive atomic visibility; never replaces existing bytes.
    try:
        pending.unlink()
    except OSError:
        # The terminal link is already published. Its same-file alias is harmless.
        if path != budget.root / "manifest.json":
            raise


def _json(
    path: Path, value: object, budget: _Budget, *, diagnostic: bool = False, capture: bool = False
) -> None:
    with _atomic(path, budget, diagnostic=diagnostic, capture=capture) as stream:
        stream.write((_canonical(value) + "\n").encode())


class _Storage(BronzeAcquisition):
    def __init__(
        self,
        root: Path,
        dataset: str,
        identity: UUID,
        metadata: Mapping[str, object],
        budget: _Budget,
    ):
        self.budget = budget
        super().__init__(root, dataset, identity, metadata)

    @contextmanager
    def _open(self, name: str) -> Iterator[BinaryIO]:
        path = self._target(name)
        with _atomic(path, self.budget) as stream:
            yield stream
        committed = self.budget.now()
        self.budget.commits += 1
        _json(
            self.budget.root / f"commit-{self.budget.commits:06d}.json",
            {
                "path": (path.with_name("manifest.json") if name == "manifest.pending" else path)
                .relative_to(self.budget.root)
                .as_posix(),
                "sha256": sha256(path),
                "bytes": path.stat().st_size,
                "file_synced_at": committed,
                "power_loss_durability_proven": False,
            },
            self.budget,
        )

    def finish(
        self, status: str, summary: Mapping[str, object], *, finished_at: datetime | None = None
    ) -> Path:
        return super().finish(status, summary, finished_at=self.budget.now())


class _Fetcher:
    def __init__(
        self,
        unit: PilotRequest,
        identity: UUID,
        budget: _Budget,
        transport: SyntheticTransport,
        source_sha256: str,
        configuration_sha256: str,
        context: _CaptureContext = _LEGACY_CONTEXT,
        revalidate: Callable[[], None] = lambda: None,
    ):
        self.unit, self.identity, self.budget, self.transport = unit, identity, budget, transport
        self.unit_source, self.configuration_sha256 = source_sha256, configuration_sha256
        self.context, self.revalidate = context, revalidate
        self.page = self.page_attempt = 0
        self.next_page = True
        self.seen_bodies: set[str] = set()
        self.seen_tokens: set[str] = set()

    def __call__(
        self, parameters: Mapping[str, str], headers: Mapping[str, str], timeout: float
    ) -> HttpResponse:
        b = self.budget
        remaining = b.dispatch_ready()
        if _source_sha256() != self.unit_source:
            raise AcquisitionError("source_mismatch")
        expected = self.unit.request.parameters()
        if {k: v for k, v in parameters.items() if k != "page_token"} != expected:
            raise AcquisitionError("transport_protocol_error")
        if b.attempts >= b.limits.max_attempts:
            raise AcquisitionError("attempt_budget")
        if self.next_page:
            if b.pages >= b.limits.max_pages:
                raise AcquisitionError("page_budget")
            b.pages += 1
            self.page += 1
            self.page_attempt = 0
            self.next_page = False
        b.attempts += 1
        self.page_attempt += 1
        remaining = b.check()
        started = b.now()
        payload = bytearray()
        dispatched = False
        response: ResponseStream | None = None
        error: str | None = None
        status: int | None = None
        received: datetime | None = None
        declared_length: int | None = None
        response_headers: dict[str, str] = {}
        next_token = None
        name = f"attempt-{b.attempts:06d}"
        with _atomic(b.root / (name + ".bin"), b, capture=True) as body_stream:
            try:
                try:
                    remaining = b.dispatch_ready()
                    started = b.now()
                    self.revalidate()
                    remaining = b.dispatch_ready()
                    b.dispatches += 1
                    dispatched = True
                    response = self.transport.open(parameters, min(timeout, remaining))
                    received = b.now()
                except (TimeoutError, OSError):
                    raise AcquisitionError("transport_unavailable") from None
                status = response.status
                if type(status) is not int or not 100 <= status <= 599:
                    raise AcquisitionError("transport_protocol_error")
                normalized: dict[str, str] = {}
                for key, value in response.headers.items():
                    if type(key) is not str or type(value) is not str or key.lower() in normalized:
                        raise AcquisitionError("transport_protocol_error")
                    normalized[key.lower()] = value
                if normalized.get("content-encoding", "identity").lower() != "identity":
                    raise AcquisitionError("unsupported_response_encoding")
                if "content-length" in normalized:
                    raw_length = normalized["content-length"]
                    if (
                        not raw_length.isascii()
                        or not raw_length.isdecimal()
                        or len(raw_length) > 19
                    ):
                        raise AcquisitionError("invalid_response_length")
                    declared_length = int(raw_length)
                    if declared_length > b.limits.max_response_bytes:
                        raise AcquisitionError("response_too_large")
                response_headers = {
                    k.lower(): v
                    for k, v in response.headers.items()
                    if k.lower() in {"retry-after", "date", "content-type", "x-request-id"}
                }
                while not response.complete:
                    b.check()
                    size = min(
                        65536,
                        b.limits.max_received_bytes - b.received,
                        b.limits.max_response_bytes - len(payload),
                        b.limits.max_written_bytes - b.limits.diagnostic_reserve_bytes - b.written,
                        declared_length - len(payload) + 1
                        if declared_length is not None
                        else 65536,
                    )
                    if size <= 0:
                        b.write_allowance(1, False, True)
                        raise AcquisitionError(
                            "received_byte_budget"
                            if b.received >= b.limits.max_received_bytes
                            else "response_too_large"
                        )
                    try:
                        chunk = response.read(size)
                    except (TimeoutError, OSError):
                        raise AcquisitionError("transport_unavailable") from None
                    if (
                        type(chunk) is not bytes
                        or len(chunk) > size
                        or not chunk
                        and not response.complete
                    ):
                        raise AcquisitionError("transport_protocol_error")
                    b.received += len(chunk)
                    payload.extend(chunk)
                    try:
                        received = b.now()
                    finally:
                        body_stream.write(chunk)  # Retain admitted bytes even on a clock failure.
                    if declared_length is not None and len(payload) > declared_length:
                        raise AcquisitionError("response_length_mismatch")
                    b.check()
                if declared_length is not None and len(payload) != declared_length:
                    raise AcquisitionError("response_length_mismatch")
                if status == 200:
                    bars, next_token = parse_page(bytes(payload))
                    if sum(map(len, bars.values())) > 10000:
                        raise AcquisitionError("response_page_limit_exceeded")
                    digest = hashlib.sha256(payload).hexdigest()
                    if digest in self.seen_bodies:
                        raise AcquisitionError("repeated_response_page")
                    if next_token is not None and next_token in self.seen_tokens:
                        raise AcquisitionError("repeated_page_token")
                    self.seen_bodies.add(digest)
                    if next_token is not None:
                        self.seen_tokens.add(next_token)
                    self.next_page = True
            except KeyboardInterrupt:
                error = "interrupted"
            except AcquisitionError as failure:
                code = str(failure)
                if code in {"written_byte_budget", "insufficient_disk"}:
                    raise
                error = (
                    code
                    if code in ERRORS | STOP_CODES | {"transport_unavailable"}
                    else "transport_protocol_error"
                )
            except OSError:
                raise
            except Exception:
                error = "transport_protocol_error"
            finally:
                if response is not None:
                    try:
                        response.close()
                    except Exception:
                        error = "transport_protocol_error"
        ended = b.now()
        record = {
            **self.context.stamp,
            "request_id": self.unit.request_id,
            "acquisition_id": str(self.identity),
            "page": self.page,
            "attempt": self.page_attempt,
            "parameters": dict(parameters),
            "source_sha256": self.unit_source,
            "configuration_sha256": self.configuration_sha256,
            "pilot_sha256": self.unit.pilot_sha256,
            "request_started_at": started,
            "received_at": received,
            "attempt_ended_at": ended,
            "declared_payload_bytes": declared_length,
            "status": status,
            "transport_dispatched": dispatched,
            "provider_metadata": response_headers,
            "payload_bytes": len(payload),
            "payload_sha256": hashlib.sha256(payload).hexdigest(),
            "next_page_token": next_token,
            "parsing_status": "parsed" if status == 200 and error is None else "not_accepted",
            "error": error,
            "original_historical_availability": "unknown",
        }
        record["payload_committed_at"] = b.now()
        _json(b.root / (name + ".json"), record, b, capture=True)
        if error is not None and error != "transport_unavailable":
            raise AcquisitionError(error)
        return HttpResponse(
            503 if error == "transport_unavailable" else status if status is not None else 503,
            response_headers,
            bytes(payload),
        )


@dataclass(frozen=True, slots=True)
class ExecutionResult:
    root: Path
    manifest: Path | None
    status: str
    error: str | None
    attempts: int
    transport_dispatches: int
    received_bytes: int
    written_bytes: int


def _execute_synthetic(
    pilot: PilotPlan,
    *,
    execution_id: UUID,
    output_root: Path,
    settings_path: Path,
    limits: RuntimeLimits,
    transport: SyntheticTransport,
    clock: Clock,
    cancelled: Callable[[], bool] = lambda: False,
) -> ExecutionResult:
    """Legacy offline seam; never used by production orchestration."""
    return _execute_capture(
        pilot,
        execution_id=execution_id,
        output_root=output_root,
        settings_path=settings_path,
        limits=limits,
        transport=transport,
        clock=clock,
        credentials=Credentials("synthetic-fixture", "synthetic-fixture"),
        context=_CaptureContext(),
        revalidate=lambda: None,
        cancelled=cancelled,
    )


def _execute_capture(
    pilot: PilotPlan,
    *,
    execution_id: UUID,
    output_root: Path,
    settings_path: Path,
    limits: RuntimeLimits,
    transport: CaptureTransport,
    credentials: Credentials,
    context: _CaptureContext,
    revalidate: Callable[[], None],
    clock: Clock,
    cancelled: Callable[[], bool] = lambda: False,
) -> ExecutionResult:
    """Single capture implementation shared by fixture and gated provider orchestration."""
    revalidate()
    replace(pilot)  # Revalidate source, selection and holdout boundaries.
    if type(execution_id) is not UUID or output_root.is_symlink() or not output_root.is_dir():
        raise ValueError("execution: explicit UUID and existing owned output root required")
    if sha256(settings_path) != pilot.parent.study.settings_sha256:
        raise ValueError("execution: substituted configuration")
    root = output_root.resolve() / ("execution=" + str(execution_id))
    root.mkdir(exist_ok=False)
    b = _Budget(limits, clock, cancelled, root)
    results: list[dict[str, object]] = []
    error = None
    try:
        _json(
            root / "execution.json",
            {
                **context.stamp,
                "execution_id": str(execution_id),
                "pilot": pilot.document(),
                "source_sha256": pilot.parent.study.processing_source_sha256,
                "configuration_sha256": pilot.parent.study.settings_sha256,
                "publication_status": "pending_independent_review",
                "limits": asdict(limits),
                "status": "running",
                "execution_authorized": context.authorized,
            },
            b,
        )
        if shutil.disk_usage(root).free < limits.max_written_bytes + limits.min_free_bytes:
            raise AcquisitionError("insufficient_disk")
        settings = replace(load_settings(settings_path), data_root=root / "capture")
        if sha256(settings_path) != pilot.parent.study.settings_sha256:
            raise AcquisitionError("configuration_mismatch")
        for unit in pilot.requests:
            b.check()
            revalidate()
            if sha256(settings_path) != pilot.parent.study.settings_sha256:
                raise AcquisitionError("configuration_mismatch")
            if b.requests >= limits.max_logical_requests:
                raise AcquisitionError("logical_request_budget")
            b.requests += 1
            identity = uuid5(execution_id, unit.request_id)
            fetcher = _Fetcher(
                unit,
                identity,
                b,
                transport,
                pilot.parent.study.processing_source_sha256,
                pilot.parent.study.settings_sha256,
                context,
                revalidate,
            )
            client = AlpacaREST(credentials, fetcher, b.sleep)
            result = acquire_historical(
                settings,
                unit.request,
                client,
                acquisition_id=identity,
                clock=b.now,
                storage_factory=lambda r, d, i, m: _Storage(r, d, i, m, b),
            )
            if result.status != "complete":
                raise AcquisitionError(result.error or "transport_protocol_error")
            b.check()
            pin = sha256(result.manifest)
            inspect_completed_manifest(
                unit, result.manifest, pin, expected_attempt_id=identity, inspected_at=b.now()
            )
            results.append(
                {
                    "request_id": unit.request_id,
                    "acquisition_id": str(identity),
                    "manifest": result.manifest.relative_to(root).as_posix(),
                    "manifest_sha256": pin,
                }
            )
        b.check()
        revalidate()
        b.check()
        if _source_sha256() != pilot.parent.study.processing_source_sha256:
            raise AcquisitionError("source_mismatch")
    except KeyboardInterrupt:
        error = "interrupted"
    except AcquisitionError as failure:
        error = str(failure) if str(failure) in ERRORS | STOP_CODES else "transport_protocol_error"
    except (OSError, ValueError):
        error = "storage_failed_uncommitted"
    status = "complete" if error is None else "partial"
    artifacts = [
        {"path": p.relative_to(root).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)}
        for p in sorted(root.rglob("*"))
        if p.is_file()
    ]
    if status == "complete":
        try:
            b.check()
            revalidate()
            b.check()
            if _source_sha256() != pilot.parent.study.processing_source_sha256:
                raise AcquisitionError("source_mismatch")
            if sha256(settings_path) != pilot.parent.study.settings_sha256:
                raise AcquisitionError("configuration_mismatch")
        except AcquisitionError as failure:
            status, error = "partial", str(failure)
    try:
        finished = b.now()
    except AcquisitionError:
        return ExecutionResult(
            root, None, "partial", "clock_error", b.attempts, b.dispatches, b.received, b.written
        )
    document = {
        **context.stamp,
        "execution_id": str(execution_id),
        "pilot_sha256": pilot.fingerprint,
        "source_sha256": pilot.parent.study.processing_source_sha256,
        "configuration_sha256": pilot.parent.study.settings_sha256,
        "publication_status": "pending_independent_review",
        "limits": asdict(limits),
        "limits_sha256": limits.fingerprint,
        "status": status,
        "error": error,
        "results": results,
        "artifacts": artifacts,
        "logical_requests": b.requests,
        "attempts": b.attempts,
        "transport_dispatches": b.dispatches,
        "pages": b.pages,
        "received_bytes": b.received,
        "written_bytes_before_terminal": b.written,
        "elapsed_seconds": b.last_tick - b.started,
        "finished_at": finished,
        "execution_authorized": context.authorized,
        "publication_authorized": False,
        "strict_pit_ready": False,
        "original_historical_availability": "unknown",
    }
    manifest: Path | None = root / "manifest.json"
    try:
        _json(root / "manifest.json", document, b, diagnostic=True, capture=status != "complete")
    except AcquisitionError as failure:
        manifest, status, error = None, "partial", str(failure)
    except OSError:
        manifest, status, error = None, "partial", "diagnostic_write_failed"
    return ExecutionResult(
        root, manifest, status, error, b.attempts, b.dispatches, b.received, b.written
    )


def _inspect_execution(
    manifest: Path,
    expected_sha256: str,
    pilot: PilotPlan,
    limits: RuntimeLimits,
    *,
    inspected_at: datetime,
    context: _CaptureContext = _LEGACY_CONTEXT,
) -> dict[str, object]:
    """Inspect capture evidence mechanically; does not authenticate or approve it."""
    if (
        manifest.name != "manifest.json"
        or not utc(inspected_at)
        or not _sha(expected_sha256)
        or sha256(manifest) != expected_sha256
    ):
        raise ValueError("execution inspection: manifest identity")
    d = json.loads(manifest.read_text(encoding="utf-8"))
    identity = UUID(d["execution_id"])
    if (
        any(d.get(k) != v for k, v in context.stamp.items())
        or d.get("pilot_sha256") != pilot.fingerprint
        or d.get("source_sha256") != pilot.parent.study.processing_source_sha256
        or d.get("configuration_sha256") != pilot.parent.study.settings_sha256
        or d.get("publication_status") != "pending_independent_review"
        or d.get("limits") != asdict(limits)
        or d.get("limits_sha256") != limits.fingerprint
        or d.get("execution_authorized") is not context.authorized
        or d.get("original_historical_availability") != "unknown"
        or d.get("status") not in {"partial", "complete"}
        or any(d.get(k) is not False for k in ("publication_authorized", "strict_pit_ready"))
    ):
        raise ValueError("execution inspection: inconsistent authority/scope")
    root = manifest.parent
    alias = root / "pending-manifest.json"
    if alias.exists() and (alias.is_symlink() or not alias.samefile(manifest)):
        raise ValueError("execution inspection: invalid terminal alias")
    inventory = d["artifacts"]
    names = []
    for item in inventory:
        path = root / item["path"]
        if (
            path.is_symlink()
            or not path.resolve().is_relative_to(root.resolve())
            or path in {manifest, alias}
        ):
            raise ValueError("execution inspection: unsafe inventory")
        if path.stat().st_size != item["bytes"] or sha256(path) != item["sha256"]:
            raise ValueError("execution inspection: artifact substitution")
        names.append(item["path"])
    if len(names) != len(set(names)) or set(names) != {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p not in {manifest, alias}
    }:
        raise ValueError("execution inspection: inventory mismatch")
    if (
        d["attempts"] > limits.max_attempts
        or d["pages"] > limits.max_pages
        or d["received_bytes"] > limits.max_received_bytes
        or d["written_bytes_before_terminal"] + manifest.stat().st_size > limits.max_written_bytes
    ):
        raise ValueError("execution inspection: quota contradiction")
    initial = (
        json.loads((root / "execution.json").read_text(encoding="utf-8"))
        if (root / "execution.json").is_file()
        else None
    )
    if d["status"] == "complete" and initial != json.loads(
        _canonical(
            {
                **context.stamp,
                "execution_id": str(identity),
                "pilot": pilot.document(),
                "source_sha256": d["source_sha256"],
                "configuration_sha256": d["configuration_sha256"],
                "publication_status": "pending_independent_review",
                "limits": asdict(limits),
                "status": "running",
                "execution_authorized": context.authorized,
            }
        )
    ):
        raise ValueError("execution inspection: substituted initial evidence")
    if root.name != "execution=" + str(identity) or _source_sha256() != d["source_sha256"]:
        raise ValueError("execution inspection: source/root identity")
    finished = datetime.fromisoformat(d["finished_at"])
    if not utc(finished) or finished > inspected_at:
        raise ValueError("execution inspection: future/non-UTC completion")
    for key, ceiling in (
        ("attempts", limits.max_attempts),
        ("pages", limits.max_pages),
        ("logical_requests", limits.max_logical_requests),
        ("received_bytes", limits.max_received_bytes),
        ("written_bytes_before_terminal", limits.max_written_bytes),
    ):
        if type(d.get(key)) is not int or not 0 <= d[key] <= ceiling:
            raise ValueError("execution inspection: malformed runtime counters")
    if (
        type(d.get("elapsed_seconds")) not in (int, float)
        or not math.isfinite(d["elapsed_seconds"])
        or d["elapsed_seconds"] < 0
        or (d["status"] == "complete" and d["elapsed_seconds"] >= limits.max_duration_seconds)
    ):
        raise ValueError("execution inspection: deadline contradiction")
    if (
        d["status"] == "complete"
        and sum(item["bytes"] for item in inventory) > d["written_bytes_before_terminal"]
    ):
        raise ValueError("execution inspection: written-byte accounting")
    units = {u.request_id: u for u in pilot.requests}
    receipts = sorted(root.glob("attempt-*.json"))
    if len(receipts) > d["attempts"] or (
        d["status"] == "complete" and len(receipts) != d["attempts"]
    ):
        raise ValueError("execution inspection: missing attempt evidence")
    if (
        type(d.get("transport_dispatches")) is not int
        or not 0 <= d["transport_dispatches"] <= d["attempts"]
    ):
        raise ValueError("execution inspection: invalid dispatch accounting")
    receipt_dispatches = 0
    histories: dict[str, tuple[int, int, str | None, bool]] = {}
    last_payload_commit: datetime | None = None
    received_bytes = 0
    page_keys: set[tuple[str, int]] = set()
    for ordinal, receipt in enumerate(receipts, 1):
        r = json.loads(receipt.read_text(encoding="utf-8"))
        if receipt.name != f"attempt-{ordinal:06d}.json" or r.get("request_id") not in units:
            raise ValueError("execution inspection: attempt sequence/request identity")
        u = units[r["request_id"]]
        if (
            r.get("acquisition_id") != str(uuid5(identity, u.request_id))
            or r.get("source_sha256") != d["source_sha256"]
            or r.get("configuration_sha256") != d["configuration_sha256"]
            or r.get("pilot_sha256") != pilot.fingerprint
            or any(r.get(k) != v for k, v in context.stamp.items())
            or r.get("original_historical_availability") != "unknown"
        ):
            raise ValueError("execution inspection: attempt provenance")
        if type(r.get("transport_dispatched")) is not bool:
            raise ValueError("execution inspection: missing dispatch evidence")
        receipt_dispatches += int(r["transport_dispatched"])
        before = histories.get(u.request_id)
        expected_page, expected_attempt, expected_token = (
            (1, 1, None)
            if before is None
            else (before[0] + 1, 1, before[2])
            if before[3]
            else (before[0], before[1] + 1, before[2])
        )
        parameters = u.request.parameters()
        if expected_token is not None:
            parameters["page_token"] = expected_token
        if (
            r.get("page") != expected_page
            or r.get("attempt") != expected_attempt
            or type(r.get("page")) is not int
            or type(r.get("attempt")) is not int
            or expected_page > u.request.max_pages
            or expected_attempt > u.request.max_attempts
            or r.get("parameters") != parameters
        ):
            raise ValueError("execution inspection: contradictory retry/page scope")
        times = [
            datetime.fromisoformat(r[k])
            for k in ("request_started_at", "attempt_ended_at", "payload_committed_at")
        ]
        received_at = datetime.fromisoformat(r["received_at"]) if r.get("received_at") else None
        if (
            any(not utc(t) for t in times)
            or not u.request.end <= times[0] <= times[1] <= times[2] <= finished
            or (
                received_at is not None
                and (not utc(received_at) or not times[0] <= received_at <= times[1])
            )
            or (
                r.get("status") is not None
                and (not r["transport_dispatched"] or received_at is None)
            )
            or (r.get("status") is None and received_at is not None)
        ):
            raise ValueError("execution inspection: impossible receipt/commit chronology")
        if last_payload_commit is not None and times[0] < last_payload_commit:
            raise ValueError("execution inspection: overlapping sequential attempts")
        last_payload_commit = times[2]
        body = receipt.with_suffix(".bin").read_bytes()
        if (
            type(r.get("payload_bytes")) is not int
            or len(body) != r.get("payload_bytes")
            or (
                r.get("declared_payload_bytes") is not None
                and (
                    type(r["declared_payload_bytes"]) is not int
                    or r["declared_payload_bytes"] < 0
                    or (r.get("error") is None and len(body) != r["declared_payload_bytes"])
                )
            )
            or len(body) > limits.max_response_bytes
            or hashlib.sha256(body).hexdigest() != r.get("payload_sha256")
        ):
            raise ValueError("execution inspection: captured payload mismatch")
        received_bytes += len(body)
        page_keys.add((u.request_id, expected_page))
        accepted = r.get("status") == 200 and r.get("error") is None
        if accepted:
            _, token = parse_page(body)
            if token != r.get("next_page_token") or r.get("parsing_status") != "parsed":
                raise ValueError("execution inspection: pagination result mismatch")
            histories[u.request_id] = (expected_page, expected_attempt, token, True)
        else:
            if (
                d["status"] == "complete"
                and r.get("status") not in {429, 500, 502, 503, 504}
                and r.get("error") != "transport_unavailable"
            ):
                raise ValueError("execution inspection: nonretryable completed attempt")
            histories[u.request_id] = (expected_page, expected_attempt, expected_token, False)
    if (
        received_bytes > d["received_bytes"]
        or len(page_keys) > d["pages"]
        or (
            d["status"] == "complete"
            and (
                received_bytes != d["received_bytes"]
                or len(page_keys) != d["pages"]
                or len(histories) != d["logical_requests"]
                or any(not h[3] or h[2] is not None for h in histories.values())
            )
        )
    ):
        raise ValueError("execution inspection: attempt accounting/termination")
    if receipt_dispatches > d["transport_dispatches"] or (
        d["status"] == "complete" and receipt_dispatches != d["transport_dispatches"]
    ):
        raise ValueError("execution inspection: dispatch evidence mismatch")
    commit_targets: set[str] = set()
    required_commits: set[str] = set()
    previous_commit: datetime | None = None
    for ordinal, receipt in enumerate(sorted(root.glob("commit-*.json")), 1):
        r = json.loads(receipt.read_text(encoding="utf-8"))
        if r["path"] in commit_targets:
            raise ValueError("execution inspection: repeated commit receipt")
        commit_targets.add(r["path"])
        target = root / r["path"]
        at = datetime.fromisoformat(r["file_synced_at"])
        if receipt.name != f"commit-{ordinal:06d}.json" or (
            previous_commit is not None and at < previous_commit
        ):
            raise ValueError("execution inspection: unordered commit evidence")
        previous_commit = at
        if not target.resolve().is_relative_to(root.resolve()) or not utc(at) or at > finished:
            raise ValueError("execution inspection: invalid commit receipt")
        if d["status"] == "complete" and (
            target.stat().st_size != r["bytes"] or sha256(target) != r["sha256"]
        ):
            raise ValueError("execution inspection: commit receipt substitution")
    if d["status"] == "complete":
        if (
            d["error"] is not None
            or len(d["results"]) != len(units)
            or {r["request_id"] for r in d["results"]} != set(units)
        ):
            raise ValueError("execution inspection: incomplete request coverage")
        for result in d["results"]:
            u = units[result["request_id"]]
            expected_id = uuid5(identity, u.request_id)
            if result["acquisition_id"] != str(expected_id):
                raise ValueError("execution inspection: wrong attempt identity")
            expected_manifest = (
                f"capture/bronze/dataset={u.request.dataset_version}/"
                f"acquisition={expected_id}/manifest.json"
            )
            if result["manifest"] != expected_manifest or result["manifest"] not in names:
                raise ValueError("execution inspection: unexpected Bronze path")
            inspect_completed_manifest(
                u,
                root / result["manifest"],
                result["manifest_sha256"],
                expected_attempt_id=expected_id,
                inspected_at=inspected_at,
            )
            import pyarrow.parquet as pq

            accepted = [json.loads(p.read_text(encoding="utf-8")) for p in receipts]
            accepted = [
                r
                for r in accepted
                if r["request_id"] == u.request_id and r["status"] == 200 and r["error"] is None
            ]
            bronze = root / result["manifest"]
            bdoc = json.loads(bronze.read_text(encoding="utf-8"))
            required_commits.add(result["manifest"])
            for item in bdoc["artifacts"]:
                required_commits.add((bronze.parent / item["path"]).relative_to(root).as_posix())
            if len(accepted) != bdoc["pages"]:
                raise ValueError("execution inspection: attempt/Bronze page count mismatch")
            for r in accepted:
                page = (
                    pq.ParquetFile(bronze.parent / f"response-{r['page']:06d}.parquet")
                    .read()
                    .to_pylist()[0]
                )
                if (
                    page["body_sha256"] != r["payload_sha256"]
                    or page["request_token"] != r["parameters"].get("page_token")
                    or not datetime.fromisoformat(r["payload_committed_at"])
                    <= page["received_at"]
                    <= finished
                ):
                    raise ValueError(
                        "execution inspection: attempt/Bronze payload or clock mismatch"
                    )
        if commit_targets != required_commits:
            raise ValueError("execution inspection: missing synchronization evidence")
    elif not d["error"]:
        raise ValueError("execution inspection: partial without error")
    for item in inventory:
        path = root / item["path"]
        if path.stat().st_size != item["bytes"] or sha256(path) != item["sha256"]:
            raise ValueError("execution inspection: concurrent artifact change")
    if set(names) != {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p not in {manifest, alias}
    }:
        raise ValueError("execution inspection: concurrent inventory change")
    if sha256(manifest) != expected_sha256:
        raise ValueError("execution inspection: concurrent manifest change")
    return {
        "status": d["status"],
        "evidence_kind": context.kind,
        "publication_authorized": False,
        "strict_pit_ready": False,
        "manifest_sha256": expected_sha256,
    }


def inspect_execution(
    manifest: Path,
    expected_sha256: str,
    pilot: PilotPlan,
    limits: RuntimeLimits,
    *,
    inspected_at: datetime,
    context: _CaptureContext = _LEGACY_CONTEXT,
) -> dict[str, object]:
    """Controlled read-only inspection; untrusted malformed claims never grant authority."""
    try:
        return _inspect_execution(
            manifest, expected_sha256, pilot, limits, inspected_at=inspected_at, context=context
        )
    except (ValueError, TypeError, KeyError, OSError, OverflowError, AcquisitionError):
        raise ValueError("execution inspection: invalid or substituted evidence") from None
