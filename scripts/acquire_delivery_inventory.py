"""Execute only the user's exact forty-session exploratory delivery inventory."""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

from labgdd.adapters.alpaca import AcquisitionError, AlpacaREST
from labgdd.adapters.alpaca_stream import AlpacaStreamTransport
from labgdd.adapters.bronze import BronzeAcquisition, sha256
from labgdd.adapters.calendar import xnys_snapshot
from labgdd.config import load_settings
from labgdd.historical_config import HistoricalRequest
from labgdd.ml.acquisition_execution import RuntimeLimits, _Budget, _Storage
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.historical import acquire_historical
from scripts.acquire_exploratory_pilot import BoundedHTTP, Clock, load_credentials

ROOT = Path(__file__).resolve().parents[1]
INVENTORY_PIN = "eec65e0ba7da8ad449b627057c29c313ddcf90a67c146f49b08ff2a6a1c49e27"


def inventory_requests(path: Path) -> tuple[HistoricalRequest, ...]:
    if sha256(path) != INVENTORY_PIN:
        raise ValueError("authorized_inventory_hash_mismatch")
    document = json.loads(path.read_text())
    result = []
    for row in document["requests"]:
        start = datetime.fromisoformat(row["start"])
        snapshot = xnys_snapshot(start.date(), start.date())
        if len(snapshot.sessions) != 1:
            raise ValueError("inventory_not_regular_session")
        session = snapshot.sessions[0]
        request = HistoricalRequest(
            "delivery-" + row["session"].replace("-", "") + "-" + INVENTORY_PIN[:12],
            tuple(row["symbols"]),
            start,
            session.close,
            start.date(),
            timeout_seconds=15,
            max_pages=5,
            max_attempts=3,
        )
        if start != session.open or request.parameters()["end"] != row["end_inclusive"]:
            raise ValueError("calendar_request_mismatch")
        result.append(request)
    if len(result) != 40 or any(r.symbols != ("AAPL", "MSFT") for r in result):
        raise ValueError("unexpected_authorized_scope")
    return tuple(result)


def run(*, authorized: bool = False) -> dict[str, object]:
    if authorized is not True:
        raise PermissionError("explicit_inventory_execution_required")
    inventory = ROOT / "docs/delivery/ACQUISITION_INVENTORY.proposed.json"
    requests = inventory_requests(inventory)
    source = _source_sha256()
    script_pin = sha256(Path(__file__))
    configs = tuple(sorted((ROOT / "config").glob("*.toml")))
    config_pins = tuple(sha256(p) for p in configs)

    def unchanged() -> None:
        if (
            sha256(inventory) != INVENTORY_PIN
            or _source_sha256() != source
            or sha256(Path(__file__)) != script_pin
            or tuple(sha256(p) for p in configs) != config_pins
        ):
            raise AcquisitionError("configuration_mismatch")

    unchanged()
    credentials = load_credentials(ROOT)
    root = ROOT / "data/exploratory/final_delivery_history" / f"execution={uuid4()}"
    if any(p.is_symlink() for p in (root, *root.parents)):
        raise ValueError("symlink_output_rejected")
    root.mkdir(parents=True, exist_ok=False)
    manifests = []
    attempts = pages = received = written = logical = 0
    error = None
    for offset in range(0, len(requests), 2):
        batch = root / f"batch={offset // 2 + 1:02d}"
        batch.mkdir(exist_ok=False)
        limits = RuntimeLimits()
        budget = _Budget(limits, Clock(), lambda: False, batch)
        transport = AlpacaStreamTransport(requests[offset : offset + 2], credentials)
        client = AlpacaREST(credentials, BoundedHTTP(transport, budget, unchanged), budget.sleep)
        evidence = {
            "evidence_kind": "exploratory_provider_capture",
            "execution_authorized": False,
            "exploratory_execution_authorized": True,
            "publication_authorized": False,
            "strict_pit_ready": False,
            "inventory_sha256": INVENTORY_PIN,
            "source_sha256": source,
            "operational_script_sha256": script_pin,
            "operator": "desktop-41ldujb\\deus",
            "additional_cost_ceiling_usd": 0,
            "approval_reference": "chat-20261208-exact-forty-session-inventory",
        }

        def storage(
            data: Path,
            dataset: str,
            identity: UUID,
            metadata: Mapping[str, object],
            *,
            extra: Mapping[str, object] = evidence,
            active_budget: _Budget = budget,
        ) -> BronzeAcquisition:
            return _Storage(data, dataset, identity, {**metadata, **extra}, active_budget)

        settings = replace(load_settings(ROOT / "config/project.toml"), data_root=batch)
        try:
            for request in requests[offset : offset + 2]:
                unchanged()
                budget.check()
                budget.requests += 1
                logical += 1
                result = acquire_historical(
                    settings, request, client, clock=budget.now, storage_factory=storage
                )
                manifests.append(
                    {
                        "path": result.manifest.relative_to(root).as_posix(),
                        "sha256": sha256(result.manifest),
                    }
                )
                if result.status != "complete":
                    error = result.error
                    break
            budget.check()
        except (AcquisitionError, OSError, ValueError, TypeError) as failure:
            error = type(failure).__name__
        attempts += budget.attempts
        pages += budget.pages
        received += budget.received
        written += budget.written
        if error:
            break
    unchanged()
    document = {
        "status": "complete" if error is None and len(manifests) == 40 else "partial",
        "error": error,
        "inventory_sha256": INVENTORY_PIN,
        "source_sha256": source,
        "operational_script_sha256": script_pin,
        "evidence_kind": "exploratory_provider_capture",
        "execution_authorized": False,
        "publication_authorized": False,
        "strict_pit_ready": False,
        "logical_requests": logical,
        "http_attempts": attempts,
        "pages": pages,
        "received_bytes": received,
        "written_bytes_before_collection_summary": written,
        "manifests": manifests,
        "artifacts": [
            {"path": p.relative_to(root).as_posix(), "sha256": sha256(p), "bytes": p.stat().st_size}
            for p in sorted(root.rglob("*"))
            if p.is_file()
        ],
    }
    raw = (json.dumps(document, sort_keys=True, allow_nan=False) + "\n").encode()
    if len(raw) > 1024 * 1024 or written + len(raw) > 20 * RuntimeLimits().max_written_bytes:
        raise AcquisitionError("collection_summary_budget")
    with (root / "manifest.json").open("xb") as out:
        out.write(raw)
    return {
        "root": str(root),
        "status": document["status"],
        "http_attempts": attempts,
        "logical_requests": logical,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-authorized-inventory", action="store_true")
    args = parser.parse_args()
    if not args.execute_authorized_inventory:
        parser.error("explicit authorized-inventory execution required")
    result = run(authorized=True)
    print(json.dumps(result))
    return 0 if result["status"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
