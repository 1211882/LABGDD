"""Explicit exploratory-only pilot using public ingestion and existing mechanical budgets.

Never invokes production execution, private fixture execution, or a signing authority.
The shared budget/storage helpers are implementation reuse, not execution/approval seams.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
from collections.abc import Callable, Mapping
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

from labgdd.adapters.alpaca import AcquisitionError, AlpacaREST, Credentials, HttpResponse
from labgdd.adapters.alpaca_stream import AlpacaStreamTransport
from labgdd.adapters.bronze import BronzeAcquisition, sha256
from labgdd.config import load_settings
from labgdd.ml.acquisition_execution import (
    CaptureTransport,
    RuntimeLimits,
    _atomic,
    _Budget,
    _json,
    _Storage,
)
from labgdd.ml.acquisition_pilot import load_pilot
from labgdd.ml.acquisition_plan import build_acquisition_plan
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.historical import acquire_historical
from labgdd.sector_policy import _canonical


class Clock:
    def utc(self) -> datetime:
        return datetime.now(UTC)

    def monotonic(self) -> float:
        return time.monotonic()

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)


def load_credentials(project: Path) -> Credentials:
    """Use existing environment convention; local .env only, no expansion or logging."""
    names = ("ALPACA_API_KEY", "ALPACA_API_SECRET")
    if not all(os.environ.get(name, "").strip() for name in names):
        values: dict[str, str] = {}
        for line in (project / ".env").read_text(encoding="utf-8-sig").splitlines():
            match = re.fullmatch(
                r"[ \t]*(?:export[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)[ \t]*=[ \t]*(.*)", line
            )
            if match is None or match[1] not in names:
                continue
            name, value = match[1], match[2].strip()
            if name in values:
                raise ValueError("duplicate_credential_assignment")
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            if not value or any(not 33 <= ord(c) <= 126 for c in value):
                raise ValueError("invalid_credential_assignment")
            values[name] = value
        if set(values) != set(names):
            raise ValueError("credential_pair_unavailable")
        os.environ.update(values)  # This acquisition process only; never a shell profile.
    return Credentials.from_environment()


class BoundedHTTP:
    """One attempt adapter; AlpacaREST alone owns retries and Retry-After."""

    def __init__(
        self,
        transport: CaptureTransport,
        budget: _Budget,
        revalidate: Callable[[], None] = lambda: None,
    ):
        self.transport, self.budget = transport, budget
        self.revalidate = revalidate
        self.last_dispatch: float | None = None

    def __call__(
        self, params: Mapping[str, str], headers: Mapping[str, str], timeout: float
    ) -> HttpResponse:
        b = self.budget
        self.revalidate()
        if b.attempts >= b.limits.max_attempts or b.pages >= b.limits.max_pages:
            raise AcquisitionError("attempt_or_page_budget")
        if self.last_dispatch is not None:
            delay = 1.0 - (b.clock.monotonic() - self.last_dispatch)
            if delay > 0:
                b.sleep(delay)  # Conservative <=60/min; 429 still follows existing policy.
        remaining = b.dispatch_ready()
        b.attempts += 1
        b.dispatches += 1
        self.last_dispatch = b.clock.monotonic()
        body = bytearray()
        response = None
        status: int | None = None
        response_headers: Mapping[str, str] = {}
        started = b.now()
        try:
            response = self.transport.open(params, min(timeout, remaining))
            status, response_headers = response.status, response.headers
            with _atomic(b.root / f"attempt-{b.attempts:03d}.body", b, capture=True) as out:
                while not response.complete:
                    b.check()
                    allowance = min(
                        65536,
                        b.limits.max_received_bytes - b.received,
                        b.limits.max_response_bytes - len(body),
                    )
                    if allowance <= 0:
                        raise AcquisitionError("received_byte_budget")
                    chunk = response.read(allowance)
                    if not isinstance(chunk, bytes) or len(chunk) > allowance:
                        raise AcquisitionError("transport_protocol_error")
                    b.received += len(chunk)
                    out.write(chunk)  # Preserve admitted bytes before the next clock check.
                    body.extend(chunk)
                    if not chunk and not response.complete:
                        raise AcquisitionError("transport_unavailable")
                b.check()
            if status == 200:
                b.pages += 1
            return HttpResponse(status, response_headers, bytes(body))
        except AcquisitionError as failure:
            if str(failure) == "transport_unavailable":
                raise OSError("transport_unavailable") from None
            raise
        finally:
            if response is not None:
                response.close()
            _json(
                b.root / f"attempt-{b.attempts:03d}.json",
                {
                    "parameters": dict(params),
                    "started_at": started,
                    "finished_at": b.now(),
                    "http_status": status,
                    "response_headers": dict(response_headers),
                    "received_bytes": len(body),
                    "body_sha256": hashlib.sha256(body).hexdigest(),
                },
                b,
                diagnostic=True,
                capture=True,
            )


def run(
    project: Path,
    operator: str,
    reference: str,
    *,
    authorized: bool = False,
    account_rights_confirmed: bool = False,
) -> dict[str, object]:
    if authorized is not True or account_rights_confirmed is not True:
        raise PermissionError("explicit_exploratory_confirmation_required")
    if not operator.strip() or not reference.strip():
        raise ValueError("operator_and_reference_required")
    config = project / "config"
    parent = build_acquisition_plan(
        config / "ml_historical_protocol.proposed.toml",
        config / "research_scope.expanded.proposed.toml",
        config / "ml_acquisition_resources.proposed.toml",
        settings_path=config / "project.toml",
        research_reference=config / "research_universe.toml",
        experiment_path=config / "ml_experiment_preregistration.proposed.toml",
    )
    pilot = load_pilot(config / "ml_acquisition_pilot.proposed.toml", parent)
    if pilot.selection.symbols != ("AAPL", "MSFT") or pilot.selection.sessions != (
        "2026-09-15",
        "2026-10-30",
    ):
        raise ValueError("unexpected_pilot_scope")
    paths = tuple(
        config / name
        for name in (
            "project.toml",
            "ml_historical_protocol.proposed.toml",
            "research_scope.expanded.proposed.toml",
            "ml_acquisition_resources.proposed.toml",
            "research_universe.toml",
            "ml_experiment_preregistration.proposed.toml",
            "ml_acquisition_pilot.proposed.toml",
        )
    )
    pins = tuple(sha256(path) for path in paths)
    script_pin = sha256(Path(__file__))

    def unchanged() -> None:
        if (
            tuple(sha256(path) for path in paths) != pins
            or _source_sha256() != parent.study.processing_source_sha256
            or sha256(Path(__file__)) != script_pin
        ):
            raise AcquisitionError("configuration_mismatch")

    unchanged()
    credentials = load_credentials(project)
    base = project / "data/exploratory/alpaca_pilot"
    if any(p.is_symlink() for p in (base, *base.parents)):
        raise ValueError("symlink_output_rejected")
    identity = uuid4()
    root = base / f"execution={identity}"
    root.mkdir(parents=True, exist_ok=False)
    limits = RuntimeLimits()
    budget = _Budget(limits, Clock(), lambda: False, root)
    evidence: dict[str, object] = {
        "evidence_kind": "exploratory_provider_capture",
        "exploratory_execution_authorized": True,
        "execution_authorized": False,
        "publication_authorized": False,
        "strict_pit_ready": False,
        "operator": operator,
        "approval_reference": reference,
        "account_rights": "user_confirmed_personal_academic_no_redistribution",
        "additional_cost_ceiling_usd": 0,
        "source_sha256": parent.study.processing_source_sha256,
        "operational_script_sha256": sha256(Path(__file__)),
        "configuration": dict(zip((p.name for p in paths), pins, strict=True)),
        "started_at": budget.last_utc,
        "pilot": pilot.document(),
        "limits": asdict(limits),
    }
    evidence = json.loads(_canonical(evidence))
    _json(root / "exploratory-authorization.json", evidence, budget)
    transport = AlpacaStreamTransport(tuple(u.request for u in pilot.requests), credentials)
    client = AlpacaREST(credentials, BoundedHTTP(transport, budget, unchanged), budget.sleep)
    settings = replace(load_settings(config / "project.toml"), data_root=root)

    def storage(
        data_root: Path, dataset: str, acquisition_id: UUID, metadata: Mapping[str, object]
    ) -> BronzeAcquisition:
        return _Storage(data_root, dataset, acquisition_id, {**metadata, **evidence}, budget)

    manifests = []
    error: str | None = None
    try:
        for unit in pilot.requests:
            budget.check()
            if budget.requests >= limits.max_logical_requests:
                raise AcquisitionError("request_budget")
            budget.requests += 1
            result = acquire_historical(
                settings, unit.request, client, clock=budget.now, storage_factory=storage
            )
            manifests.append(
                {"path": str(result.manifest.relative_to(root)), "sha256": sha256(result.manifest)}
            )
            if result.status != "complete":
                error = result.error
                break
        budget.check()
        unchanged()
    except (AcquisitionError, OSError, ValueError, TypeError) as failure:
        error = type(failure).__name__  # No exception payload/credential value in reports.
    summary: dict[str, object] = {
        **evidence,
        "execution_id": str(identity),
        "status": "complete" if error is None and len(manifests) == 2 else "partial",
        "error": error,
        "logical_requests": budget.requests,
        "http_attempts": budget.attempts,
        "transport_dispatches": budget.dispatches,
        "pages": budget.pages,
        "received_bytes": budget.received,
        "written_bytes_before_summary": budget.written,
        "finished_at": budget.now(),
        "manifests": manifests,
        "artifacts": [
            {"path": p.relative_to(root).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)}
            for p in sorted(root.rglob("*"))
            if p.is_file()
        ],
    }
    _json(root / "exploratory-manifest.json", summary, budget, diagnostic=True, capture=True)
    return {"root": str(root), "status": summary["status"], "http_attempts": budget.attempts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-exploratory", action="store_true")
    parser.add_argument("--confirm-account-rights", action="store_true")
    parser.add_argument("--operator")
    parser.add_argument("--approval-reference")
    args = parser.parse_args()
    if not all(
        (
            args.execute_exploratory,
            args.confirm_account_rights,
            args.operator,
            args.approval_reference,
        )
    ):
        parser.error(
            "explicit exploratory execution, account confirmation, operator and reference required"
        )
    try:
        result = run(
            Path(__file__).resolve().parents[1],
            args.operator,
            args.approval_reference,
            authorized=True,
            account_rights_confirmed=True,
        )
        print(json.dumps(result, sort_keys=True))
        return 0 if result["status"] == "complete" else 1
    except (AcquisitionError, OSError, ValueError, TypeError):
        print('{"status":"failed_before_terminal_summary"}')
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
