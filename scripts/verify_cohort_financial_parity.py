"""Bounded real-data scalar parity and legacy financial comparison; no network."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from labgdd.adapters.bronze import sha256
from labgdd.analytics.individual import ReferenceBar, calculate_individual_measurements
from scripts.delivery_sprint import dump

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "data/delivery/run=40f07218-43ae-422b-8d82-da40c4de84a8"


def rows(path: Path) -> Any:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def key(name: str, row: dict[str, Any]) -> tuple[object, ...]:
    return (
        (row["symbol"], row["session_id"], row["event_time"])
        if name == "returns"
        else (row["symbol"], row["session_id"], row["horizon"], row["window_end"])
    )


def verify(manifest: Path, pin: str) -> dict[str, Any]:
    manifest = manifest.resolve()
    if not manifest.is_relative_to(ROOT / "data/exploratory") or sha256(manifest) != pin:
        raise ValueError("pinned_owned_export_required")
    document = json.loads(manifest.read_text(encoding="utf-8"))
    if document["status"] != "complete":
        raise ValueError("complete_export_required")
    for artifact in document["artifacts"]:
        path = (manifest.parent / artifact["path"]).resolve()
        if not path.is_relative_to(manifest.parent) or sha256(path) != artifact["sha256"]:
            raise ValueError("artifact_mismatch")
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    day = "2026-09-01"
    for row in rows(manifest.parent / "canonical_prices.csv"):
        if row["session_id"] == day:
            groups[row["symbol"]].append(row)
    if set(groups) != set(document["symbols"]):
        raise ValueError("parity_session_symbol_population_mismatch")
    expected: dict[str, dict[tuple[object, ...], Any]] = {
        n: {} for n in ("returns", "rolling", "fixed")
    }
    for symbol, observations in groups.items():
        observations.sort(key=lambda r: r["event_time"])
        first = observations[0]
        ref = calculate_individual_measurements(
            tuple(
                ReferenceBar(
                    datetime.fromisoformat(r["event_time"]),
                    Decimal(r["open"]),
                    Decimal(r["close"]),
                    datetime.fromisoformat(r["membership_valid_from"]),
                    datetime.fromisoformat(r["membership_valid_to"]),
                )
                for r in observations
            ),
            datetime.fromisoformat(first["session_open"]),
            datetime.fromisoformat(first["session_close"]),
        )
        for name in expected:
            for value in getattr(ref, name):
                k: tuple[object, ...] = (
                    (symbol, day, value.event_time.isoformat(sep=" "))
                    if name == "returns"
                    else (symbol, day, str(value.horizon), value.window_end.isoformat(sep=" "))
                )
                expected[name][k] = value
    counts = {}
    max_error = 0.0
    legacy_manifest = json.loads((LEGACY / "manifest.json").read_text(encoding="utf-8"))
    if (
        sha256(LEGACY / "manifest.json")
        != "61e935d01859925175488c99ebc2cd55bb0b4da28c3a5b12b3093ab056d004b5"
    ):
        raise ValueError("legacy_manifest_changed")
    for artifact in legacy_manifest["artifacts"]:
        if sha256(LEGACY / artifact["path"]) != artifact["sha256"]:
            raise ValueError("legacy_artifact_changed")
    legacy_comparisons = {}
    for name in expected:
        fields = (
            ["close_to_close_log_return", "intrabar_log_return"]
            if name == "returns"
            else ["rolling_return_volatility"]
            if name == "rolling"
            else ["realized_volatility", "realized_variance"]
        )
        legacy = {key(name, r): r for r in rows(LEGACY / f"{name}.csv")}
        matched = 0
        seen = set()
        for row in rows(manifest.parent / f"{name}.csv"):
            k = key(name, row)
            if row["symbol"] in {"AAPL", "MSFT"}:
                before = legacy[k]
                for field in [*fields, "eligible", "reason"]:
                    if (None if row[field] in {"NULL", ""} else row[field]) != (
                        None if before[field] in {"NULL", ""} else before[field]
                    ):
                        # Stored decimal formatting may differ; scientific equality is explicit.
                        if (
                            field in {"eligible", "reason"}
                            or row[field] in {"NULL", ""}
                            or before[field] in {"NULL", ""}
                            or not math.isclose(
                                float(row[field]),
                                float(before[field]),
                                rel_tol=1e-10,
                                abs_tol=1e-12,
                            )
                        ):
                            raise ValueError("legacy_financial_value_changed")
                matched += 1
            if row["session_id"] != day:
                continue
            ref = expected[name][k]
            seen.add(k)
            reason = None if row["reason"] in {"NULL", ""} else row["reason"]
            if (row["eligible"] == "True") != ref.eligible or reason != ref.reason:
                raise ValueError(
                    (
                        "scalar_native_eligibility_or_reason_mismatch",
                        name,
                        row["symbol"],
                        row.get("horizon"),
                        row["eligible"],
                        reason,
                        ref.eligible,
                        ref.reason,
                    )
                )
            actual = None if row[fields[0]] in {"NULL", ""} else float(row[fields[0]])
            wanted = ref.close_to_close_log_return if name == "returns" else ref.value
            if (actual is None) != (wanted is None):
                raise ValueError("scalar_native_nullability_mismatch")
            if actual is not None:
                error = abs(actual - wanted)
                max_error = max(error, max_error)
                if not math.isclose(actual, wanted, rel_tol=1e-10, abs_tol=1e-12):
                    raise ValueError("scalar_native_financial_mismatch")
        if seen != set(expected[name]) or matched != len(legacy):
            raise ValueError("financial_parity_inventory_mismatch")
        counts[name] = len(seen)
        legacy_comparisons[name] = matched
    return dict(
        status="verified",
        export_manifest_sha256=pin,
        symbols=len(groups),
        session=day,
        horizons=[5, 15, 30, 60],
        scalar_native_rows=counts,
        legacy_financial_rows=legacy_comparisons,
        maximum_absolute_error=max_error,
        absolute_tolerance=1e-12,
        relative_tolerance=1e-10,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT / "data/submission"):
        raise ValueError("owned_evidence_output_required")
    result = verify(args.manifest, args.sha256)
    dump(output, result)
    print(json.dumps(result))
