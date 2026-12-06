"""Production-equivalent orchestration: isolated authority ledger and HTTP socket bytes."""

import json
import os
import shutil
from collections.abc import Callable, Iterator, Mapping
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest

from labgdd.adapters.alpaca import AcquisitionError, Credentials
from labgdd.adapters.alpaca_stream import AlpacaStreamTransport
from labgdd.adapters.bronze import sha256
from labgdd.ml import acquisition_production as prod
from labgdd.ml.acquisition_execution import (
    CaptureTransport,
    Clock,
    RuntimeLimits,
    _CaptureContext,
    inspect_execution,
)
from labgdd.ml.acquisition_pilot import REQUIREMENTS, PilotPlan, execute_production
from labgdd.processing.sector_execution import _digest
from labgdd.runners.acquisition_preflight import main
from labgdd.sector_policy import _canonical
from tests.integration import test_acquisition_execution as base
from tests.integration import test_alpaca_stream as provider
from tests.unit.test_acquisition_readiness import ROOT, payload

IDENTITY = UUID("df200000-0000-4000-8000-000000000001")


class TestAuthority:
    __test__ = False

    def __init__(self, grant: prod.Authorization):
        self.grant = grant
        self.claimed: UUID | None = None
        self.revoked = False
        self.calls = 0
        self.hook: Callable[[int], None] = lambda _: None

    def verify(
        self, reference: str, *, execution_id: UUID | None, at: datetime
    ) -> prod.Authorization:
        self.calls += 1
        self.hook(self.calls)
        if (
            reference != self.grant.reference
            or self.revoked
            or self.claimed is not None
            and execution_id != self.claimed
        ):
            raise PermissionError("fixture authority denies")
        return self.grant

    def consume(self, authorization: prod.Authorization, *, at: datetime) -> UUID:
        if self.claimed is not None or authorization != self.grant or self.revoked:
            raise PermissionError("fixture replay")
        self.claimed = IDENTITY
        return self.claimed


@dataclass
class Harness:
    intent: prod.ExecutionIntent
    pilot: PilotPlan
    binding: dict[str, object]
    authority: TestAuthority
    clock: base.FakeClock
    factory: provider.Factory
    effects: list[str]

    def services(self) -> prod._Services:
        def credentials() -> Credentials:
            assert self.authority.claimed is not None
            self.effects.append("credentials")
            return Credentials("dummy-key", "dummy-secret")

        def transport(
            pilot: PilotPlan, credentials: Credentials, clock: Clock, cancelled: Callable[[], bool]
        ) -> CaptureTransport:
            self.effects.append("transport")
            return AlpacaStreamTransport(
                tuple(u.request for u in pilot.requests),
                credentials,
                monotonic=clock.monotonic,
                cancelled=cancelled,
                _connection_factory=self.factory,
            )

        return prod._Services(
            self.authority,
            "fixture-issuer",
            self.clock,
            credentials,
            transport,
            "production_equivalent_fixture",
        )

    def bodies(self, token: str | None = None) -> list[bytes]:
        return [
            json.dumps(
                {"bars": payload(u.request.symbols, u.request.start, 2), "next_page_token": token}
            ).encode()
            for u in self.pilot.requests
        ]


@pytest.fixture
def h(tmp_path: Path) -> Harness:
    shutil.copytree(ROOT / "config", tmp_path / "config")
    intent = prod.ExecutionIntent(
        tmp_path / "config/project.toml",
        tmp_path / "data/historical_pilots",
        "fixture-operator",
        "fixture-approval",
    )
    pilot, binding, _ = prod._prepare(intent)
    clock = base.FakeClock()
    grant = prod.Authorization(
        "fixture-issuer",
        "fixture-review",
        "fixture-approval",
        "fixture-operator",
        _digest(binding),
        clock.base - timedelta(seconds=1),
        clock.base + timedelta(minutes=30),
        REQUIREMENTS,
    )
    harness = Harness(intent, pilot, binding, TestAuthority(grant), clock, provider.Factory([]), [])
    harness.factory = provider.Factory([provider.wire(b) for b in harness.bodies()])
    return harness


@pytest.mark.parametrize(
    "case",
    [
        "missing",
        "expired",
        "future",
        "issuer",
        "operator",
        "forged",
        "unknown",
        "missing_item",
        "duplicate_item",
        "unknown_item",
        "provenance",
        "long_validity",
        "limits",
        "output",
        "inventory",
        "source",
        "feed",
        "provider",
        "revoked",
    ],
)
def test_authorization_denies_before_any_effect(
    h: Harness, case: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    intent = h.intent
    g = h.authority.grant
    if case == "missing":
        intent = replace(intent, approval_reference=None)
    elif case == "expired":
        g = replace(g, expires_at=h.clock.base - timedelta(seconds=1))
    elif case == "future":
        g = replace(g, issued_at=h.clock.base + timedelta(seconds=1))
    elif case == "issuer":
        g = replace(g, issuer="foreign-issuer")
    elif case == "operator":
        g = replace(g, operator="foreign-operator")
    elif case == "forged":
        g = replace(g, binding_sha256="0" * 64)
    elif case == "unknown":
        intent = replace(intent, approval_reference="unknown-reference")
    elif case == "missing_item":
        g = replace(g, approvals=REQUIREMENTS[:-1])
    elif case == "duplicate_item":
        g = replace(g, approvals=(*REQUIREMENTS, REQUIREMENTS[0]))
    elif case == "unknown_item":
        g = replace(g, approvals=(*REQUIREMENTS[:-1], "unknown"))
    elif case == "provenance":
        g = replace(g, provenance="untrusted\ntext")
    elif case == "long_validity":
        g = replace(g, expires_at=h.clock.base + timedelta(hours=2))
    elif case == "limits":
        intent = replace(intent, limits=replace(intent.limits, max_attempts=1))
    elif case == "output":
        intent = replace(intent, output_root=intent.output_root / "foreign")
    elif case == "inventory":
        p = intent.settings_path.parent / "ml_acquisition_pilot.proposed.toml"
        p.write_bytes(p.read_bytes().replace(b'"MSFT"', b'"NVDA"'))
    elif case == "source":
        monkeypatch.setattr(prod, "_source_sha256", lambda: "0" * 64)
    elif case in {"feed", "provider"}:
        g = replace(g, binding_sha256=_digest({**h.binding, case: "foreign"}))
    else:
        h.authority.revoked = True
    h.authority.grant = g
    with pytest.raises((PermissionError, ValueError, AcquisitionError)):
        prod._execute_authorized(intent, h.services())
    assert h.effects == [] and h.factory.connections == []
    assert h.authority.claimed is None and not h.intent.output_root.exists()


def test_complete_real_orchestration_with_fixture_authority_and_http(h: Harness) -> None:
    result = prod._execute_authorized(h.intent, h.services())
    assert result.status == "complete", result.error
    assert result.inspection is not None
    assert result.inspection["evidence_kind"] == "production_equivalent_fixture"
    assert len(h.factory.connections) == result.execution.transport_dispatches == 2
    assert h.effects == ["credentials", "transport"]
    manifest = result.execution.manifest
    assert manifest is not None
    d = json.loads(manifest.read_text())
    assert d["execution_authorized"] is False and d["publication_authorized"] is False
    assert d["strict_pit_ready"] is False and d["original_historical_availability"] == "unknown"
    assert len(d["results"]) == 2 and d["authorization"]["binding_sha256"] == _digest(h.binding)
    for r in d["results"]:
        b = json.loads((result.execution.root / r["manifest"]).read_text())
        assert b["observations"] == 4 and b["missing_regular_symbol_minutes"] == 776
    with pytest.raises(ValueError):
        inspect_execution(
            manifest, sha256(manifest), h.pilot, h.intent.limits, inspected_at=h.clock.utc()
        )  # Legacy domain cannot relabel new evidence.


def test_replay_does_not_change_existing_evidence(h: Harness) -> None:
    result = prod._execute_authorized(h.intent, h.services())
    assert result.execution.manifest is not None
    pin = sha256(result.execution.manifest)
    with pytest.raises(PermissionError):
        prod._execute_authorized(h.intent, h.services())
    assert len(h.factory.connections) == 2 and h.effects == ["credentials", "transport"]
    assert sha256(result.execution.manifest) == pin


@pytest.mark.parametrize(
    "case",
    [
        "401",
        "403",
        "429",
        "503",
        "retry429",
        "retry503",
        "partial",
        "timeout",
        "interrupted",
        "bytes",
        "pages",
    ],
)
def test_provider_failures_pagination_and_budgets(h: Harness, case: str) -> None:
    one, two = h.bodies()
    replies: list[bytes | Exception]
    if case in {"401", "403", "429", "503"}:
        replies = [provider.wire(b"fixture-error", int(case))] * 3
    elif case.startswith("retry"):
        replies = [
            provider.wire(b"rate", int(case[5:]), {"Retry-After": "1"}),
            provider.wire(one),
            provider.wire(two),
        ]
    elif case == "partial":
        replies = [provider.wire(one), provider.wire(b"fixture-error", 403)]
    elif case == "timeout":
        replies = [TimeoutError("fixture-sensitive-error")] * 3
    elif case == "interrupted":
        replies = [provider.wire(one)[:-5]] * 3
    elif case == "bytes":
        replies = [provider.wire(one)]
        h.intent = replace(h.intent, limits=replace(h.intent.limits, max_response_bytes=32))
    else:
        replies = [provider.wire(h.bodies("next")[0]), provider.wire(one), provider.wire(two)]
        if case == "pages":
            h.intent = replace(h.intent, limits=replace(h.intent.limits, max_pages=1))
    h.factory = provider.Factory(replies)
    _, binding, _ = prod._prepare(h.intent)
    h.authority.grant = replace(h.authority.grant, binding_sha256=_digest(binding))
    result = prod._execute_authorized(h.intent, h.services())
    if case.startswith("retry"):
        assert result.status == "complete" and len(h.factory.connections) == 3
    else:
        assert result.status == "partial"
        assert result.execution.error is not None
        assert len(h.factory.connections) <= 3
    assert all(c.closed for c in h.factory.connections)


def test_multiple_pages_are_independently_inspected(h: Harness) -> None:
    first = h.bodies("next")[0]
    unit = h.pilot.requests[0]
    bars = payload(unit.request.symbols, unit.request.start + timedelta(minutes=2), 1)
    second = json.dumps({"bars": bars, "next_page_token": None}).encode()
    h.factory = provider.Factory(
        [provider.wire(first), provider.wire(second), provider.wire(h.bodies()[1])]
    )
    result = prod._execute_authorized(h.intent, h.services())
    assert result.status == "complete", result.error
    assert len(h.factory.connections) == 3


def test_collision_denies_before_credentials_or_transport(h: Harness) -> None:
    target = h.intent.output_root / ("execution=" + str(IDENTITY))
    target.mkdir(parents=True)
    sentinel = target / "original"
    sentinel.write_bytes(b"immutable-fixture")
    with pytest.raises(PermissionError):
        prod._execute_authorized(h.intent, h.services())
    assert sentinel.read_bytes() == b"immutable-fixture"
    assert h.effects == [] and h.factory.connections == []


@pytest.mark.parametrize("case", ["revocation", "expiry", "cancel", "deadline"])
def test_revalidation_prevents_dispatch(h: Harness, case: str) -> None:
    cancelled = [False]

    def hook(n: int) -> None:
        if n == 7:  # Engine's first pre-open check, after authorization and claim.
            if case == "revocation":
                h.authority.revoked = True
            elif case == "expiry":
                h.clock.tick += 3600
            elif case == "cancel":
                cancelled[0] = True
            else:
                h.clock.tick += 1201

    h.authority.hook = hook
    result = prod._execute_authorized(h.intent, h.services(), cancelled=lambda: cancelled[0])
    assert result.status == "partial" and h.factory.connections == []
    assert result.execution.transport_dispatches == 0


@pytest.mark.parametrize("case", ["raise", "false_report", "corruption"])
def test_independent_inspection_failure_is_never_success(
    h: Harness, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    real = inspect_execution

    def inspect(
        manifest: Path,
        expected_sha256: str,
        pilot: PilotPlan,
        limits: RuntimeLimits,
        *,
        inspected_at: datetime,
        context: _CaptureContext,
    ) -> dict[str, object]:
        if case == "raise":
            raise ValueError("fixture-sensitive-inspection-error")
        if case == "false_report":
            return {"status": "complete", "publication_authorized": True}
        (manifest.parent / "attempt-000001.bin").write_bytes(b"tampered-fixture")
        return real(
            manifest, expected_sha256, pilot, limits, inspected_at=inspected_at, context=context
        )

    monkeypatch.setattr(prod, "inspect_execution", inspect)
    result = prod._execute_authorized(h.intent, h.services())
    assert result.status == "partial" and result.error == "inspection_or_authorization_failed"
    assert result.inspection is None
    assert result.execution.manifest is not None
    d = json.loads(result.execution.manifest.read_text())
    assert d["publication_authorized"] is False


def test_public_gate_never_trusts_caller_objects(h: Harness) -> None:
    with pytest.raises(PermissionError):
        execute_production(
            h.intent, approved=True, services=h.services(), authorization=h.authority.grant
        )
    assert h.authority.calls == 0 and h.effects == [] and h.factory.connections == []


class KeysOnly(Mapping[str, str]):
    def __iter__(self) -> Iterator[str]:
        return iter(("ALPACA_API_KEY", "ALPACA_API_SECRET"))

    def __len__(self) -> int:
        return 2

    def __getitem__(self, key: str) -> str:
        raise AssertionError("secret value read")


def test_preflight_reads_names_only_and_creates_nothing(
    h: Harness, monkeypatch: pytest.MonkeyPatch
) -> None:
    prepared = prod._prepare(h.intent)
    monkeypatch.setattr(prod, "_prepare", lambda _: prepared)
    with monkeypatch.context() as patch:
        patch.setattr(os, "environ", KeysOnly())
        report = prod.operational_preflight(h.intent)
    assert report["status"] == "blocked" and report["blockers"] == REQUIREMENTS
    assert report["credential_environment_names_present"] == ["ALPACA_API_KEY", "ALPACA_API_SECRET"]
    assert not h.intent.output_root.exists()
    assert h.authority.calls == 0 and h.effects == [] and h.factory.connections == []


def test_preflight_cli_is_blocked_and_read_only(
    h: Harness, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--config", str(h.intent.settings_path), "--operator", h.intent.operator]) == 2
    d = json.loads(capsys.readouterr().out)
    assert d["expected_slots"] == 1560 and not d["execution_authorized"]
    assert not h.intent.output_root.exists()


def test_context_cannot_relabel_authorized_capture_as_legacy(h: Harness) -> None:
    with pytest.raises(ValueError):
        _CaptureContext("synthetic_fixture", _canonical(asdict(h.authority.grant)))


@pytest.mark.parametrize("case", ["expiry", "cancel", "configuration", "source"])
def test_authority_call_cannot_hide_expiry_or_substitution(
    h: Harness, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    cancelled = [False]

    def hook(n: int) -> None:
        if n == 1:
            if case == "expiry":
                h.clock.tick += 1801
            elif case == "cancel":
                cancelled[0] = True
            elif case == "configuration":
                h.intent.settings_path.write_bytes(h.intent.settings_path.read_bytes() + b"\n")
            else:
                monkeypatch.setattr(prod, "_source_sha256", lambda: "0" * 64)

    h.authority.hook = hook
    with pytest.raises(PermissionError):
        prod._execute_authorized(h.intent, h.services(), cancelled=lambda: cancelled[0])
    assert h.authority.claimed is None and h.factory.connections == [] and h.effects == []
    assert not h.intent.output_root.exists()


@pytest.mark.parametrize("case", ["unassigned", "duration", "received", "output_escape"])
def test_production_scope_cannot_expand(h: Harness, case: str) -> None:
    if case == "unassigned":
        h.intent = replace(h.intent, operator="unassigned")
    elif case == "duration":
        h.intent = replace(h.intent, limits=replace(h.intent.limits, max_duration_seconds=2400))
    elif case == "received":
        h.intent = replace(h.intent, limits=replace(h.intent.limits, max_received_bytes=2**30))
    else:
        h.intent = replace(h.intent, output_root=h.intent.settings_path.parent / "foreign")
    with pytest.raises((ValueError, PermissionError)):
        prod._execute_authorized(h.intent, h.services())
    assert h.effects == [] and h.factory.connections == [] and h.authority.claimed is None


def test_public_entry_uses_only_independently_controlled_test_deployment(
    h: Harness, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(prod, "_deployment", h.services)
    result = execute_production(h.intent)
    assert result.status == "complete", result.error
    assert result.inspection is not None
    assert result.inspection["evidence_kind"] == "production_equivalent_fixture"
    assert len(h.factory.connections) == 2


def test_failed_credential_initialization_consumes_grant_without_output(h: Harness) -> None:
    def fail() -> Credentials:
        raise RuntimeError("fixture-sensitive-credential-error")

    with pytest.raises(PermissionError, match="initialization failed"):
        prod._execute_authorized(h.intent, replace(h.services(), credentials=fail))
    assert h.authority.claimed is not None
    assert not h.intent.output_root.exists() and h.factory.connections == []
    with pytest.raises(PermissionError, match="authorization denied"):
        prod._execute_authorized(h.intent, h.services())


def test_physical_output_escape_cannot_move_the_allowlist(
    h: Harness, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Emulate a Windows junction: resolve follows it, while is_symlink is false.
    # This also makes the regression executable under Linux without platform skips.
    output = h.intent.output_root
    outside = h.intent.settings_path.parent.parent.parent / "foreign"
    real = Path.resolve

    def resolve(path: Path, strict: bool = False) -> Path:
        return outside if path == output else real(path, strict=strict)

    monkeypatch.setattr(Path, "resolve", resolve)
    with pytest.raises(ValueError, match="unsafe owned"):
        prod._paths(h.intent)
    assert h.effects == [] and h.factory.connections == []
