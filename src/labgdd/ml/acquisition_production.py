"""Disabled deployment gate and shared-engine orchestration; no production trust root."""

from __future__ import annotations

import os
import re
import shutil
import time
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Protocol
from uuid import UUID

from labgdd.adapters.alpaca import AcquisitionError, Credentials
from labgdd.adapters.alpaca_stream import AlpacaStreamTransport
from labgdd.adapters.bronze import sha256
from labgdd.adapters.calendar import xnys_snapshot
from labgdd.ml.acquisition_execution import (
    CaptureTransport,
    Clock,
    ExecutionResult,
    RuntimeLimits,
    _CaptureContext,
    _execute_capture,
    inspect_execution,
)
from labgdd.ml.acquisition_pilot import REQUIREMENTS, PilotPlan, PilotSelection, load_pilot
from labgdd.ml.acquisition_plan import build_acquisition_plan
from labgdd.ml.volatility import utc
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import _canonical

_SELECTION = PilotSelection(("2026-09-15", "2026-10-30"), ("AAPL", "MSFT"))
_CONFIGS = (
    "project.toml",
    "ml_historical_protocol.proposed.toml",
    "research_scope.expanded.proposed.toml",
    "ml_acquisition_resources.proposed.toml",
    "research_universe.toml",
    "ml_experiment_preregistration.proposed.toml",
    "ml_acquisition_pilot.proposed.toml",
)


def _identifier(value: object) -> bool:
    return (
        type(value) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", value) is not None
    )


@dataclass(frozen=True, slots=True)
class ExecutionIntent:
    settings_path: Path
    output_root: Path
    operator: str
    approval_reference: str | None = None
    limits: RuntimeLimits = RuntimeLimits()


@dataclass(frozen=True, slots=True)
class Authorization:
    """Audit receipt from a trusted verifier, never a self-authenticating capability."""

    issuer: str
    provenance: str
    reference: str
    operator: str
    binding_sha256: str
    issued_at: datetime
    expires_at: datetime
    approvals: tuple[str, ...]


class Authority(Protocol):
    """External authenticated issuer + durable atomic single-use/revocation ledger.

    verify must authenticate independently, reject foreign/forged/revoked/expired grants,
    and permit a consumed grant only for its previously assigned execution_id.
    consume must atomically consume once and assign a globally unique UUID, never replay.
    The optional Linux broker requires separately provisioned protected trust and state.
    """

    def verify(
        self, reference: str, *, execution_id: UUID | None, at: datetime
    ) -> Authorization: ...

    def consume(self, authorization: Authorization, *, at: datetime) -> UUID: ...


class _SystemClock:
    def utc(self) -> datetime:
        return datetime.now(UTC)

    def monotonic(self) -> float:
        return time.monotonic()

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)


def _transport(
    pilot: PilotPlan, credentials: Credentials, clock: Clock, cancelled: Callable[[], bool]
) -> CaptureTransport:
    return AlpacaStreamTransport(
        tuple(u.request for u in pilot.requests),
        credentials,
        monotonic=clock.monotonic,
        cancelled=cancelled,
    )


@dataclass(frozen=True, slots=True)
class _Services:
    """Trusted deployment dependencies; private injection is solely an offline test seam."""

    authority: Authority
    issuer: str
    clock: Clock
    credentials: Callable[[], Credentials] = Credentials.from_environment
    transport: Callable[[PilotPlan, Credentials, Clock, Callable[[], bool]], CaptureTransport] = (
        _transport
    )
    kind: str = "provider_capture"


def _deployment() -> _Services | None:
    # Only independently provisioned root-owned Linux trust assets can configure it.
    # This task installs none. Caller objects, environment flags and local JSON cannot.
    if os.name != "posix":
        return None
    try:
        from labgdd.ml.pilot_release import (
            BROKER,
            SUDO,
            BrokerAuthority,
            effective_uid,
            load_config,
            protected,
        )

        config = load_config()
        if effective_uid() != config.operator_uid:
            return None
        protected(BROKER)
        protected(SUDO)
        if not os.access(BROKER, os.X_OK) or not os.access(SUDO, os.X_OK):
            return None
        return _Services(BrokerAuthority(config), config.issuer, _SystemClock())
    except Exception:
        return None


def _entry(args: tuple[object, ...], kwargs: Mapping[str, object]) -> ProductionResult:
    services = _deployment()
    if services is None:
        raise PermissionError(
            "pilot: trusted provider and independent execution authorization unavailable"
        )
    if len(args) != 1 or kwargs or type(args[0]) is not ExecutionIntent:
        raise PermissionError("pilot: exact execution intent required")
    return _execute_authorized(args[0], services)


def _paths(intent: ExecutionIntent) -> tuple[Path, Path, tuple[Path, ...]]:
    if not isinstance(intent.settings_path, Path) or not isinstance(intent.output_root, Path):
        raise ValueError("pilot: explicit configuration/output paths required")
    settings = intent.settings_path.absolute()
    project = settings.parent.parent
    output = intent.output_root.absolute()
    if (
        settings.name != "project.toml"
        or settings.parent.name != "config"
        or not output.resolve().is_relative_to(project.resolve() / "data/historical_pilots")
        or any(p.is_symlink() for p in (output, *output.parents, settings, *settings.parents))
    ):
        raise ValueError("pilot: unsafe owned configuration/output path")
    paths = tuple(settings.parent / name for name in _CONFIGS)
    if any(p.is_symlink() or not p.is_file() for p in paths):
        raise ValueError("pilot: missing or unsafe configuration")
    return settings.resolve(), output.resolve(), paths


def _prepare(intent: ExecutionIntent) -> tuple[PilotPlan, dict[str, object], Callable[[], None]]:
    if type(intent) is not ExecutionIntent or not _identifier(intent.operator):
        raise ValueError("pilot: invalid operator/intent")
    if type(intent.limits) is not RuntimeLimits:
        raise ValueError("pilot: invalid runtime limits")
    ceilings = asdict(RuntimeLimits())
    if any(
        value > ceilings[name] if name.startswith("max_") else value < ceilings[name]
        for name, value in asdict(intent.limits).items()
    ):
        raise ValueError("pilot: runtime ceilings may only be tightened")
    settings, output, paths = _paths(intent)
    pins = tuple(sha256(p) for p in paths)
    c = settings.parent
    parent = build_acquisition_plan(
        c / _CONFIGS[1],
        c / _CONFIGS[2],
        c / _CONFIGS[3],
        settings_path=settings,
        research_reference=c / _CONFIGS[4],
        experiment_path=c / _CONFIGS[5],
    )
    pilot = load_pilot(c / _CONFIGS[6], parent)
    if pilot.selection != _SELECTION or sum(u.expected_slots for u in pilot.requests) != 1560:
        raise ValueError("pilot: exact two-session pilot required")
    calendars = tuple(
        _canonical(xnys_snapshot(u.request.start.date(), u.request.end.date()).metadata)
        for u in pilot.requests
    )
    binding: dict[str, object] = {
        "schema_version": "ml-pilot-execution-binding-v1",
        "pilot": pilot.document(),
        "source_sha256": parent.study.processing_source_sha256,
        "configuration": dict(zip(_CONFIGS, pins, strict=True)),
        "calendars": calendars,
        "provider": "alpaca",
        "feed": "iex",
        "timeframe": "1Min",
        "adjustment": "raw",
        "limits": asdict(intent.limits),
        "output_root": str(output),
        "operator": intent.operator,
        "required_approvals": REQUIREMENTS,
        "recovery": "new_authorization_and_uuid_no_resume",
        "publication_authorized": False,
        "strict_pit_ready": False,
    }

    def unchanged() -> None:
        if (
            _paths(intent)[:2] != (settings, output)
            or tuple(sha256(p) for p in paths) != pins
            or _source_sha256() != parent.study.processing_source_sha256
            or tuple(
                _canonical(xnys_snapshot(u.request.start.date(), u.request.end.date()).metadata)
                for u in pilot.requests
            )
            != calendars
        ):
            raise AcquisitionError("authorization_invalid")

    unchanged()
    return pilot, binding, unchanged


@dataclass(frozen=True, slots=True)
class ProductionResult:
    execution: ExecutionResult
    inspection: Mapping[str, object] | None
    error: str | None

    @property
    def status(self) -> str:
        return (
            "complete"
            if self.execution.status == "complete"
            and self.inspection is not None
            and self.error is None
            else "partial"
        )


def _execute_authorized(
    intent: ExecutionIntent, services: _Services, *, cancelled: Callable[[], bool] = lambda: False
) -> ProductionResult:
    """Production-equivalent orchestration; caller-supplied services are TEST ONLY.

    The public entry obtains services solely from _deployment, which is unconfigured.
    Private Python functions are trusted interfaces, not hostile in-process sandboxes.
    """
    pilot, binding, unchanged = _prepare(intent)
    reference = intent.approval_reference
    if (
        not _identifier(reference)
        or not _identifier(services.issuer)
        or intent.operator == "unassigned"
    ):
        raise PermissionError("pilot: trusted authorization required")
    if services.kind not in {"provider_capture", "production_equivalent_fixture"}:
        raise PermissionError("pilot: invalid capture domain")
    execution_id: UUID | None = None
    original: Authorization | None = None

    def verified() -> Authorization:
        try:
            unchanged()
            if cancelled():
                raise AcquisitionError("cancelled")
            before = services.clock.utc()
            grant = services.authority.verify(str(reference), execution_id=execution_id, at=before)
            unchanged()
            now = services.clock.utc()
            if (
                type(grant) is not Authorization
                or not utc(before)
                or not utc(now)
                or now < before
                or cancelled()
                or not utc(grant.issued_at)
                or not utc(grant.expires_at)
                or not grant.issued_at <= now < grant.expires_at
                or not timedelta(0) < grant.expires_at - grant.issued_at <= timedelta(hours=1)
                or grant.issuer != services.issuer
                or not _identifier(grant.provenance)
                or grant.reference != reference
                or grant.operator != intent.operator
                or grant.binding_sha256 != _digest(binding)
                or grant.approvals != REQUIREMENTS
                or (original is not None and grant != original)
            ):
                raise ValueError
            return grant
        except AcquisitionError:
            raise
        except Exception:
            raise AcquisitionError("authorization_invalid") from None

    try:
        original = verified()  # No credentials, UUIDs, output or transport before verification.
        execution_id = services.authority.consume(original, at=services.clock.utc())
        if type(execution_id) is not UUID:
            raise ValueError
        verified()  # Recheck consumption, expiry/revocation and exact execution binding.
    except Exception:
        raise PermissionError("pilot: authorization denied") from None
    output = intent.output_root.resolve()
    target = output / ("execution=" + str(execution_id))
    if target.exists() or target.is_symlink():
        raise PermissionError("pilot: immutable execution collision")
    try:
        credentials = services.credentials()
        verified()
        transport = services.transport(pilot, credentials, services.clock, cancelled)
    except Exception:
        raise PermissionError("pilot: credential or transport initialization failed") from None
    context = _CaptureContext(services.kind, _canonical(asdict(original)))
    verified()
    output.mkdir(parents=True, exist_ok=True)

    def revalidate() -> None:
        verified()

    result = _execute_capture(
        pilot,
        execution_id=execution_id,
        output_root=output,
        settings_path=intent.settings_path,
        limits=intent.limits,
        credentials=credentials,
        transport=transport,
        clock=services.clock,
        context=context,
        revalidate=revalidate,
        cancelled=cancelled,
    )
    inspection = None
    error = result.error
    try:
        verified()
        if result.manifest is None:
            raise ValueError
        inspection = inspect_execution(
            result.manifest,
            sha256(result.manifest),
            pilot,
            intent.limits,
            inspected_at=services.clock.utc(),
            context=context,
        )
        if (
            inspection.get("status") != result.status
            or inspection.get("evidence_kind") != context.kind
            or inspection.get("publication_authorized") is not False
            or inspection.get("strict_pit_ready") is not False
        ):
            raise ValueError
        verified()
    except Exception:
        inspection = None
        error = "inspection_or_authorization_failed"
    return ProductionResult(result, inspection, error)


def operational_preflight(intent: ExecutionIntent) -> dict[str, object]:
    """Read-only; environment key names only, never values, UUID allocation or activation."""
    pilot, binding, _ = _prepare(intent)
    _, output, _ = _paths(intent)
    ancestor = output
    while not ancestor.exists():
        ancestor = ancestor.parent
    free = shutil.disk_usage(ancestor).free
    names = set(os.environ)  # Iterating _Environ decodes keys, not secret values.
    services = _deployment()
    approval = "missing"
    validation = "not_attested_by_trusted_configuration"
    configuration = "unconfigured_or_untrusted"
    if services is not None:
        configuration = "protected_linux_broker_configured"
        validation = "current_source_attested_in_protected_configuration"
        if intent.approval_reference is not None:
            try:
                grant = services.authority.verify(
                    intent.approval_reference, execution_id=None, at=services.clock.utc()
                )
                if grant.binding_sha256 != _digest(binding) or grant.operator != intent.operator:
                    raise ValueError
                approval = "signature_scope_expiry_operator_revocation_unused_verified"
            except Exception:
                approval = "invalid_expired_revoked_consumed_or_unavailable"
    return {
        "status": "blocked",
        "pilot_sha256": pilot.fingerprint,
        "binding_sha256": _digest(binding),
        "binding": binding,
        "expected_slots": sum(u.expected_slots for u in pilot.requests),
        "approval_status": "trusted_deployment_unconfigured" if services is None else approval,
        "blockers": REQUIREMENTS
        if not approval.endswith("unused_verified")
        else ("credential_validation_and_explicit_execution_pending",),
        "production_enabled": False,
        "credential_environment_names_present": sorted(
            names & {"ALPACA_API_KEY", "ALPACA_API_SECRET"}
        ),
        "credential_values": "unread_nonemptiness_and_validity_unverified",
        "output_exists": output.is_dir(),
        "filesystem_free_bytes": free,
        "required_free_bytes": intent.limits.max_written_bytes + intent.limits.min_free_bytes,
        "capacity_sufficient": free
        >= intent.limits.max_written_bytes + intent.limits.min_free_bytes,
        "ancestor_write_access_reported": os.access(ancestor, os.W_OK),
        "write_probe_performed": False,
        "execution_collisions": sorted(p.name for p in output.glob("execution=*")),
        "execution_authorized": False,
        "publication_authorized": False,
        "release_stages": {
            "technically_implemented": True,
            "independent_validation": validation,
            "operational_configuration": configuration,
            "external_approval": approval,
            "ready_to_execute": False,
            "credential_validation": "deferred_until_authorized_execution_values_unread",
        },
        "approval_requirements": {
            name: "externally_attested" if approval.endswith("unused_verified") else "unverified"
            for name in REQUIREMENTS
        },
        "single_use_revocation_status": approval,
    }
