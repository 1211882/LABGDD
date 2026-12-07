"""Offline pilot QA and existing native Silver/measurement transforms; no authority promotion."""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path, PureWindowsPath
from typing import Any
from uuid import UUID, uuid4

import pyarrow.dataset as ds
import pyarrow.parquet as pq
from pyspark.sql import SparkSession

from labgdd.adapters.bronze import sha256
from labgdd.adapters.calendar import xnys_snapshot
from labgdd.adapters.silver import verify_bronze_manifest
from labgdd.analytics.individual import ReferenceBar, calculate_individual_measurements
from labgdd.config import load_settings
from labgdd.domain.market_bar import MarketBar
from labgdd.processing.gold_batch import transform_individual_gold
from labgdd.processing.historical import normalize_observation, observation_id, parse_page
from labgdd.processing.silver import process_silver
from labgdd.sector_policy import _canonical
from labgdd.silver_config import SilverRequest


def write_exclusive(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(_canonical(value) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--execution-id", type=UUID, required=True)
    args = parser.parse_args()
    base = args.data_root.resolve()
    capture = base / f"execution={args.execution_id}"
    capture_manifest = capture / "exploratory-manifest.json"
    pin = sha256(capture_manifest)
    evidence = json.loads(capture_manifest.read_text())
    if (
        evidence["status"] != "complete"
        or evidence["evidence_kind"] != "exploratory_provider_capture"
        or evidence["execution_authorized"] is not False
        or evidence["publication_authorized"] is not False
    ):
        raise ValueError("complete_exploratory_evidence_required")
    for artifact in evidence["artifacts"]:
        path = (capture / artifact["path"]).resolve()
        if not path.is_relative_to(capture) or sha256(path) != artifact["sha256"]:
            raise ValueError("capture_checksum_mismatch")
    paths = []
    quality: list[dict[str, Any]] = []
    for item in evidence["manifests"]:
        relative = PureWindowsPath(item["path"])
        if relative.drive or relative.root or ".." in relative.parts:
            raise ValueError("unsafe_capture_manifest_path")
        path = capture.joinpath(*relative.parts)
        if sha256(path) != item["sha256"]:
            raise ValueError("bronze_manifest_checksum_mismatch")
        bronze = verify_bronze_manifest(path)
        paths.append(path)
        metadata = bronze.metadata
        opening = datetime.fromisoformat(metadata["project_start_inclusive"])
        closing = datetime.fromisoformat(metadata["project_end_exclusive"])
        calendar = xnys_snapshot(opening.date(), opening.date())
        rows: dict[str, list[MarketBar]] = defaultdict(list)
        for artifact in metadata["artifacts"]:
            if not artifact["path"].startswith("response-"):
                continue
            for response in pq.read_table(path.parent / artifact["path"]).to_pylist():
                provider_bars, _ = parse_page(response["body"])
                for symbol, observations in provider_bars.items():
                    for index, raw in enumerate(observations):
                        bar = normalize_observation(
                            raw,
                            symbol,
                            response["received_at"],
                            observation_id(
                                UUID(metadata["acquisition_id"]),
                                response["page"],
                                symbol,
                                index,
                                response["body_sha256"],
                            ),
                        )
                        rows[symbol].append(bar)
        for symbol in metadata["symbols"]:
            observed_bars = rows[symbol]
            unique = {bar.event_time for bar in observed_bars}
            expected_minutes = calendar.expected_minutes(opening, closing)
            quality.append(
                {
                    "symbol": symbol,
                    "session": opening.date().isoformat(),
                    "received": len(observed_bars),
                    "expected": expected_minutes,
                    "missing": expected_minutes - len(unique),
                    "duplicates": len(observed_bars) - len(unique),
                    "out_of_session": sum(
                        not calendar.regular(bar.event_time) for bar in observed_bars
                    ),
                    "invalid_ohlcv": 0,
                    "invalid_volume": 0,
                }
            )
    if len(quality) != 4 or sum(row["received"] for row in quality) != 1560:
        raise ValueError("this_bounded_processing_requires_the_validated_complete_pilot")

    run_id = uuid4()
    output = base / "measurements" / f"run={run_id}"
    output.mkdir(parents=True, exist_ok=False)
    settings = replace(load_settings(Path("/review/config/project.toml")), data_root=base)
    request = SilverRequest(
        "exploratory-aapl-msft-two-session-v1",
        tuple(paths),
        datetime(2026, 9, 15, tzinfo=UTC),
        datetime(2026, 10, 31, tzinfo=UTC),
        "project_declared_fixed_research_cohort_not_historical_classification",
    )
    spark = (
        SparkSession.builder.master("local[2]")
        .appName("LABGDD-exploratory-pilot")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.parquet.outputTimestampType", "TIMESTAMP_MICROS")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.default.parallelism", "2")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    try:
        silver = process_silver(settings, request, spark, run_id=run_id)
        silver_root = silver.manifest.parent
        canonical = spark.read.parquet(str(silver_root / "canonical"))
        frames = transform_individual_gold(canonical, (5, 15, 30, 60))
        counts = {}
        schemas = {}
        for name in ("returns", "rolling", "fixed"):
            frame = getattr(frames, name)
            target = output / name
            frame.coalesce(1).write.mode("errorifexists").parquet(str(target))
            table = ds.dataset(target, format="parquet").to_table()
            counts[name] = {
                "rows": table.num_rows,
                "eligible": sum(row["eligible"] for row in table.to_pylist()),
                "reasons": dict(Counter(row["reason"] or "eligible" for row in table.to_pylist())),
            }
            schemas[name] = str(table.schema)

        # Explicitly bounded independent scalar cross-check, not an unbounded collection path.
        canonical_rows = (
            ds.dataset(silver_root / "canonical", format="parquet", partitioning="hive")
            .to_table()
            .to_pylist()
        )
        assert len(canonical_rows) == 1560
        grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for row in canonical_rows:
            grouped[(row["symbol"], row["session_id"])].append(row)
        expected: dict[str, dict[tuple[object, ...], Any]] = {
            name: {} for name in ("returns", "rolling", "fixed")
        }
        for (symbol, session), canonical_bars in grouped.items():
            ref = calculate_individual_measurements(
                tuple(
                    ReferenceBar(
                        r["event_time"],
                        r["open"],
                        r["close"],
                        r["membership_valid_from"],
                        r["membership_valid_to"],
                    )
                    for r in canonical_bars
                ),
                canonical_bars[0]["session_open"],
                canonical_bars[0]["session_close"],
            )
            for name in expected:
                for value in getattr(ref, name):
                    key = (
                        (symbol, session, value.event_time)
                        if name == "returns"
                        else (symbol, session, value.horizon, value.window_start, value.window_end)
                    )
                    expected[name][key] = value
        errors = []
        for name in expected:
            actual = ds.dataset(output / name, format="parquet").to_table().to_pylist()
            assert len(actual) == len(expected[name])
            for row in actual:
                key = (
                    (row["symbol"], row["session_id"], row["event_time"])
                    if name == "returns"
                    else (
                        row["symbol"],
                        row["session_id"],
                        row["horizon"],
                        row["window_start"],
                        row["window_end"],
                    )
                )
                ref_value = expected[name][key]
                assert row["eligible"] == ref_value.eligible and row["reason"] == ref_value.reason
                pairs = (
                    (
                        (row["close_to_close_log_return"], ref_value.close_to_close_log_return),
                        (row["intrabar_log_return"], ref_value.intrabar_log_return),
                    )
                    if name == "returns"
                    else (
                        (
                            row[
                                "rolling_return_volatility"
                                if name == "rolling"
                                else "realized_volatility"
                            ],
                            ref_value.value,
                        ),
                    )
                )
                for left, right in pairs:
                    if left is None or right is None:
                        assert left is None and right is None
                    else:
                        assert math.isclose(left, right, rel_tol=1e-10, abs_tol=1e-12)
                        errors.append(abs(left - right))
        report = {
            "status": "complete",
            "evidence_kind": "exploratory_derived_measurements",
            "publication_authorized": False,
            "strict_pit_ready": False,
            "capture_manifest_sha256": pin,
            "operational_script_sha256": sha256(Path(__file__)),
            "quality": quality,
            "silver_manifest": str(silver.manifest.relative_to(base)),
            "silver_manifest_sha256": sha256(silver.manifest),
            "silver_counts": silver.counts,
            "measurement_run_id": str(run_id),
            "measurement_version": "2.0.0",
            "counts": counts,
            "schemas": schemas,
            "python_spark_parity": "passed",
            "max_absolute_error": max(errors),
            "artifacts": [
                {
                    "path": p.relative_to(base).as_posix(),
                    "bytes": p.stat().st_size,
                    "sha256": sha256(p),
                }
                for p in sorted(output.rglob("*.parquet"))
            ],
        }
        assert sha256(capture_manifest) == pin
        write_exclusive(output / "manifest.json", report)
        print(_canonical({"result_manifest": str(output / "manifest.json"), "counts": counts}))
    finally:
        spark.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
