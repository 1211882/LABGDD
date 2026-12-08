"""Reproducible academic delivery over explicitly selected real exploratory evidence.

Existing approved ML/authority gates remain unchanged. Candidate clocks stay unknown;
optional retrospective diagnostics assume bar-close knowledge, never claim real PIT.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import queue
import threading
import time
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from uuid import uuid4
from xml.sax.saxutils import escape

import numpy as np
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

from labgdd.adapters.bronze import sha256
from labgdd.ml.forecasting import _ols
from labgdd.ml.volatility import (
    FEATURE_NAMES,
    FEATURE_VERSION,
    HORIZONS,
    TARGET_VERSION,
    trailing_feature_values,
)

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/exploratory/alpaca_pilot"
CAPTURE = "57585dea-5bc1-4b33-bec2-f50c80a08726"
DERIVED = "6f6e41c7-9007-4a56-b077-e8be7385abd2"
CAPTURE_PIN = "78e19c9349a3d9e1722aecd8e5d6ccb40adf62d54323d591952d40d06050918d"
DERIVED_PIN = "b132cc7d505bf813b22c2835995d1888a7a9df2234ca3d16f9444040c7c3cef0"
MINUTE = timedelta(minutes=1)


def dump(path: Path, value: object, *, mutable: bool = False) -> None:
    raw = json.dumps(value, sort_keys=True, indent=2, allow_nan=False, default=str) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    if mutable:
        temporary = path.with_suffix(".pending")
        temporary.write_text(raw, encoding="utf-8")
        temporary.replace(path)
    else:
        with path.open("x", encoding="utf-8") as out:
            out.write(raw)


def export_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("x", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def load_evidence(
    index: Path | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Verify immutable input inventories before reading values; no latest-directory search."""
    if index is None:
        manifest = BASE / "measurements" / f"run={DERIVED}" / "manifest.json"
        if sha256(manifest) != DERIVED_PIN:
            raise ValueError("selected_measurement_manifest_changed")
        capture = BASE / f"execution={CAPTURE}" / "exploratory-manifest.json"
        if sha256(capture) != CAPTURE_PIN:
            raise ValueError("selected_capture_manifest_changed")
        for item in json.loads(capture.read_text())["artifacts"]:
            if sha256(capture.parent / item["path"]) != item["sha256"]:
                raise ValueError("capture_artifact_changed")
        base = BASE
    else:
        manifest = index.resolve()
        base = ROOT / "data/exploratory"
    report = json.loads(manifest.read_text())
    if report["status"] != "complete" or report["publication_authorized"] is not False:
        raise ValueError("complete_exploratory_input_required")
    silver_manifest = base / report["silver_manifest"]
    if sha256(silver_manifest) != report["silver_manifest_sha256"]:
        raise ValueError("silver_manifest_changed")
    for item in json.loads(silver_manifest.read_text())["artifacts"]:
        p = (silver_manifest.parent / item["path"]).resolve()
        if not p.is_relative_to(base.resolve()) or sha256(p) != item["sha256"]:
            raise ValueError("silver_artifact_changed")
    for item in report["artifacts"]:
        p = (base / item["path"]).resolve()
        if not p.is_relative_to(base.resolve()) or sha256(p) != item["sha256"]:
            raise ValueError("measurement_artifact_changed")
    silver_doc = json.loads(silver_manifest.read_text())
    listed_silver = {
        (silver_manifest.parent / a["path"]).resolve()
        for a in silver_doc["artifacts"]
        if a["path"].endswith(".parquet")
    }
    listed_measurements = {
        (base / a["path"]).resolve() for a in report["artifacts"] if a["path"].endswith(".parquet")
    }
    if listed_silver != {p.resolve() for p in silver_manifest.parent.rglob("*.parquet")}:
        raise ValueError("unexpected_silver_parquet_inventory")
    if listed_measurements != {p.resolve() for p in manifest.parent.rglob("*.parquet")}:
        raise ValueError("unexpected_measurement_parquet_inventory")
    canonical = (
        ds.dataset(silver_manifest.parent / "canonical", format="parquet", partitioning="hive")
        .to_table()
        .to_pylist()
    )
    returns = ds.dataset(manifest.parent / "returns", format="parquet").to_table().to_pylist()
    if len(canonical) > 100_000 or any(r["session_id"] >= "2026-11-01" for r in returns):
        raise ValueError("bounded_non_holdout_inputs_required")
    lineage = {
        "measurement_manifest": str(manifest),
        "requested_quality": report.get("quality", []),
        "manifest_sha256": sha256(manifest),
        "silver_manifest_sha256": sha256(silver_manifest),
        "mode": "exploratory_retrospective",
        "strict_pit_ready": False,
        "publication_authorized": False,
    }
    return canonical, returns, lineage


def feature_candidates(
    returns: list[dict[str, Any]], *, horizons: tuple[int, ...] = HORIZONS
) -> list[dict[str, Any]]:
    """Accepted twelve-feature arithmetic; event-complete != historically available."""
    if not horizons or len(set(horizons)) != len(horizons) or not set(horizons) <= set(HORIZONS):
        raise ValueError("unsupported_or_duplicate_horizons")
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in returns:
        if row["session_id"] >= "2026-11-01":
            raise ValueError("final_holdout_isolated")
        groups[(row["symbol"], row["session_id"])].append(row)
    result = []
    for (symbol, session), records in sorted(groups.items()):
        by_end = {r["return_end"]: r for r in records}
        if len(by_end) != len(records):
            raise ValueError("duplicate_return_endpoint")
        opening, closing = records[0]["session_open"], records[0]["session_close"]
        minutes = int((closing - opening) / MINUTE)
        for i in range(1, minutes + 1):
            origin = opening + i * MINUTE
            past = [by_end.get(origin - j * MINUTE) for j in reversed(range(60))]
            complete = i >= 61 and all(r is not None and r["eligible"] for r in past)
            values = tuple(
                float(r["close_to_close_log_return"])
                for r in past
                if r is not None and r["eligible"]
            )
            features = trailing_feature_values(values, i / minutes) if complete else (None,) * 12
            for h in horizons:
                future = [by_end.get(origin + j * MINUTE) for j in range(1, h + 1)]
                target_complete = i + h <= minutes and all(
                    r is not None and r["eligible"] for r in future
                )
                target = (
                    math.sqrt(
                        math.fsum(
                            float(r["close_to_close_log_return"]) ** 2
                            for r in future
                            if r is not None
                        )
                    )
                    if target_complete
                    else None
                )
                key = f"retrospective-v1|{symbol}|{session}|{origin.isoformat()}|{h}"
                result.append(
                    {
                        "sample_id": hashlib.sha256(key.encode()).hexdigest(),
                        "symbol": symbol,
                        "sector": records[0]["sector"],
                        "session_id": session,
                        "origin": origin,
                        "horizon": h,
                        "target_start": origin + MINUTE,
                        "target_end": origin + h * MINUTE,
                        "session_close": closing,
                        "feature_window_start": origin - 60 * MINUTE,
                        "feature_window_end": origin,
                        **dict(zip(FEATURE_NAMES, features, strict=True)),
                        "history_complete": complete,
                        "target_eligible": target_complete,
                        "retrospective_eligible": complete and target_complete,
                        "target": target,
                        "feature_available_at": None,
                        "target_available_at": None,
                        "strict_pit_eligible": False,
                        "pit_reason": "original_availability_unverified",
                        "mode": "retrospective_counterfactual_candidate",
                        "publication_authorized": False,
                        "feature_version": FEATURE_VERSION,
                        "target_version": TARGET_VERSION,
                        "measurement_version": "2.0.0",
                    }
                )
    return result


def evaluate_development(
    rows: list[dict[str, Any]],
    *,
    counterfactual: bool = False,
    train_start: datetime | None = None,
    train_end: datetime = datetime(2026, 10, 17, tzinfo=UTC),
    val_start: datetime = datetime(2026, 10, 19, tzinfo=UTC),
    val_end: datetime = datetime(2026, 10, 31, tzinfo=UTC),
    horizons: tuple[int, ...] = HORIZONS,
    baseline_models: tuple[str, ...] = ("persistence", "training_mean", "intraday_har_ols"),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Development diagnostics only. Existing approved real-training gate is untouched."""
    if (
        not horizons
        or len(set(horizons)) != len(horizons)
        or not set(horizons) <= set(HORIZONS)
        or not baseline_models
        or len(set(baseline_models)) != len(baseline_models)
        or not set(baseline_models) <= {"persistence", "training_mean", "intraday_har_ols"}
        or any(t.utcoffset() != UTC.utcoffset(t) for t in (train_end, val_start, val_end))
        or not train_end <= val_start < val_end <= datetime(2026, 11, 1, tzinfo=UTC)
        or train_start is not None
        and (train_start.utcoffset() != UTC.utcoffset(train_start) or train_start >= train_end)
    ):
        raise ValueError("invalid_development_evaluation_scope")
    if any(
        r["origin"] >= datetime(2026, 11, 1, tzinfo=UTC)
        or r["target_end"] > datetime(2026, 11, 1, tzinfo=UTC)
        for r in rows
    ):
        raise ValueError("final_holdout_isolated")
    models, predictions, metrics = [], [], []
    for h in horizons:
        train = [
            r
            for r in rows
            if r["horizon"] == h
            and r["retrospective_eligible"]
            and r["origin"] < train_end
            and (train_start is None or r["origin"] >= train_start)
            and r["target_end"] <= train_end
        ]
        validation = [
            r
            for r in rows
            if r["horizon"] == h
            and r["retrospective_eligible"]
            and val_start <= r["origin"] < val_end
            and r["target_end"] <= val_end
        ]
        reason = (
            "retrospective_assumption_not_enabled"
            if not counterfactual
            else "insufficient_independent_training_sessions"
            if len({r["session_id"] for r in train}) < 2
            else "insufficient_training_rows"
            if len(train) < 20
            else "validation_unavailable"
            if not validation
            else None
        )
        for kind in baseline_models:
            status: dict[str, Any] = {
                "model": kind,
                "horizon": h,
                "train_rows": len(train),
                "training_sessions": len({r["session_id"] for r in train}),
                "validation_rows": len(validation),
                "status": "BLOCKED" if reason else "COMPLETE",
                "reason": reason,
                "mode": "retrospective_development_only",
                "final_test_evaluated": False,
                "strict_pit_ready": False,
            }
            if reason:
                models.append(status)
                continue
            y = [float(r["target"]) for r in train]
            mean_y = math.fsum(y) / len(y)
            x = np.asarray([[r[f"lag_rv_{lag}"] for lag in HORIZONS] for r in train], dtype=float)
            means, scales = x.mean(axis=0), x.std(axis=0)
            beta = None
            if kind == "intraday_har_ols":
                if np.any(scales == 0):
                    status.update(status="BLOCKED", reason="rank_deficient_training_features")
                else:
                    design = [[1.0, *map(float, row)] for row in ((x - means) / scales)]
                    beta = _ols(design, y)
                    if beta is None:
                        status.update(status="BLOCKED", reason="rank_deficient_training_features")
            status.update(
                training_mean=mean_y,
                means=means.tolist(),
                scales=scales.tolist(),
                coefficients=beta,
            )
            models.append(status)
            if status["status"] != "COMPLETE":
                continue
            current = []
            for row in validation:
                value = (
                    row[f"lag_rv_{h}"]
                    if kind == "persistence"
                    else mean_y
                    if kind == "training_mean"
                    else beta[0]
                    + math.fsum(
                        beta[j + 1] * (row[f"lag_rv_{lag}"] - means[j]) / scales[j]
                        for j, lag in enumerate(HORIZONS)
                    )
                    if beta
                    else None
                )
                if value is None or not math.isfinite(value) or value < 0:
                    continue
                prediction = {
                    "sample_id": row["sample_id"],
                    "symbol": row["symbol"],
                    "sector": row["sector"],
                    "session_id": row["session_id"],
                    "origin": row["origin"],
                    "target_end": row["target_end"],
                    "horizon": h,
                    "model": kind,
                    "prediction": float(value),
                    "actual": row["target"],
                    "absolute_error": abs(value - row["target"]),
                    "squared_error": (value - row["target"]) ** 2,
                    "mode": "retrospective_development_only",
                    "strict_pit_ready": False,
                }
                current.append(prediction)
            predictions.extend(current)
        # Every comparison uses the intersection of valid predictions from all three models.
        horizon_predictions = [r for r in predictions if r["horizon"] == h]
        keys = [
            {r["sample_id"] for r in horizon_predictions if r["model"] == k}
            for k in baseline_models
        ]
        common = set.intersection(*keys)
        for model in models:
            if model["horizon"] == h:
                model["paired_samples"] = len(common)
                model["paired_excluded"] = len(validation) - len(common)
        for row in horizon_predictions:
            row["paired_evaluation_eligible"] = row["sample_id"] in common
        for kind in baseline_models:
            current = [
                r
                for r in horizon_predictions
                if r["model"] == kind and r["paired_evaluation_eligible"]
            ]
            for symbol in ["ALL", *sorted({r["symbol"] for r in current})]:
                subset = [r for r in current if symbol == "ALL" or r["symbol"] == symbol]
                if subset:
                    metrics.append(
                        {
                            "model": kind,
                            "horizon": h,
                            "symbol": symbol,
                            "samples": len(subset),
                            "MAE": math.fsum(r["absolute_error"] for r in subset) / len(subset),
                            "RMSE": math.sqrt(
                                math.fsum(r["squared_error"] for r in subset) / len(subset)
                            ),
                            "mode": "retrospective_development_only",
                            "reliable_performance_claim": False,
                        }
                    )
    return models, predictions, metrics


def svg_plot(path: Path, values: list[float], title: str) -> None:
    maximum = max(values, default=1.0) or 1.0
    points = " ".join(
        f"{40 + i * 720 / max(1, len(values) - 1):.2f},{260 - v / maximum * 200:.2f}"
        for i, v in enumerate(values)
    )
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="320">'
        '<rect width="800" height="320" fill="white"/>'
        f'<text x="40" y="30" font-size="16">{escape(title)}</text>'
        f'<polyline fill="none" stroke="#1565c0" stroke-width="1.5" points="{points}"/>'
        '<text x="40" y="300">Exploratory real data; not a PIT/final-holdout result.</text></svg>',
        encoding="utf-8",
    )


def comparison_plot(path: Path, rows: list[dict[str, Any]], title: str) -> None:
    # Bounded illustrative sequence; UTC timestamps remain in the paired CSV export.
    rows = sorted(rows, key=lambda r: (r["symbol"], r["origin"]))[:500]
    maximum = max((max(r["prediction"], r["actual"]) for r in rows), default=1.0) or 1.0
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="360">',
        '<rect width="900" height="360" fill="white"/>',
        f'<text x="45" y="25">{escape(title)}</text>',
    ]
    for key, color in (("actual", "#c62828"), ("prediction", "#1565c0")):
        points = " ".join(
            f"{45 + i * 800 / max(1, len(rows) - 1):.2f},{280 - r[key] / maximum * 220:.2f}"
            for i, r in enumerate(rows)
        )
        parts.append(f'<polyline fill="none" stroke="{color}" points="{points}"/>')
    parts.extend(
        [
            '<text x="45" y="310">Red: actual; blue: prediction. H5 RV in log-return units.</text>',
            '<text x="45" y="335">First 500 paired rows; development only.</text>',
            "</svg>",
        ]
    )
    path.write_text("".join(parts), encoding="utf-8")


def build(index: Path | None, counterfactual: bool) -> Path:
    canonical, returns, lineage = load_evidence(index)
    rows = feature_candidates(returns)
    models, predictions, metrics = evaluate_development(rows, counterfactual=counterfactual)
    output = ROOT / "data/delivery" / f"run={uuid4()}"
    output.mkdir(parents=True, exist_ok=False)
    table = pa.Table.from_pylist(rows)
    for name in ("feature_available_at", "target_available_at"):
        table = table.set_column(
            table.schema.get_field_index(name),
            name,
            pa.array([None] * len(rows), type=pa.timestamp("us", tz="UTC")),
        )
    pq.write_table(table, output / "feature_target_candidates.parquet")
    quality = []
    for (symbol, session), group in _group(canonical, ("symbol", "session_id")).items():
        expected = int((group[0]["session_close"] - group[0]["session_open"]).total_seconds() / 60)
        quality.append(
            {
                "symbol": symbol,
                "sector": group[0]["sector"],
                "session_id": session,
                "expected_minutes": expected,
                "observed_minutes": len(group),
                "missing_minutes": expected - len(group),
                "coverage": len(group) / expected,
                "classification_basis": "project_declared_not_verified_history",
                "mode": "exploratory",
            }
        )
    if lineage["requested_quality"]:
        quality = [
            {
                "symbol": q["symbol"],
                "sector": next(r["sector"] for r in canonical if r["symbol"] == q["symbol"]),
                "session_id": q["session"],
                "expected_minutes": q["expected"],
                "observed_minutes": q["received"] - q["duplicates"],
                "missing_minutes": q["missing"],
                "coverage": (q["received"] - q["duplicates"]) / q["expected"],
                "classification_basis": "project_declared_not_verified_history",
                "mode": "exploratory",
            }
            for q in lineage["requested_quality"]
        ]
    for name in ("returns", "rolling", "fixed"):
        source = Path(lineage["measurement_manifest"]).parent / name
        data = ds.dataset(source, format="parquet").to_table().to_pylist()
        for row in data:
            row.update(mode="exploratory", strict_pit_ready=False)
        export_csv(output / f"{name}.csv", data, list(data[0]) if data else [])
    export_csv(output / "coverage.csv", quality, list(quality[0]))
    export_csv(output / "feature_candidates.csv", rows, list(rows[0]))
    export_csv(
        output / "model_status.csv",
        models,
        [
            "model",
            "horizon",
            "train_rows",
            "training_sessions",
            "validation_rows",
            "paired_samples",
            "paired_excluded",
            "status",
            "reason",
            "mode",
            "final_test_evaluated",
            "strict_pit_ready",
        ],
    )
    export_csv(
        output / "predictions.csv",
        predictions,
        [
            "sample_id",
            "symbol",
            "sector",
            "session_id",
            "origin",
            "target_end",
            "horizon",
            "model",
            "prediction",
            "actual",
            "absolute_error",
            "squared_error",
            "paired_evaluation_eligible",
            "mode",
            "strict_pit_ready",
        ],
    )
    export_csv(
        output / "model_comparisons.csv",
        metrics,
        [
            "model",
            "horizon",
            "symbol",
            "samples",
            "MAE",
            "RMSE",
            "mode",
            "reliable_performance_claim",
        ],
    )
    if predictions:
        for kind in ("persistence", "training_mean", "intraday_har_ols"):
            subset = [p for p in predictions if p["model"] == kind and p["horizon"] == 5]
            comparison_plot(
                output / f"{kind}_prediction_vs_actual.svg",
                [p for p in subset if p["paired_evaluation_eligible"]],
                f"{kind}: H5 retrospective validation",
            )
    for name, dimensions in (
        (
            "dim_symbol",
            [
                {
                    "symbol": symbol,
                    "sector": next(r["sector"] for r in canonical if r["symbol"] == symbol),
                    "classification": "declared_research",
                }
                for symbol in sorted({r["symbol"] for r in canonical})
            ],
        ),
        ("dim_date", [{"session_id": d} for d in sorted({r["session_id"] for r in canonical})]),
        ("dim_horizon", [{"horizon": h} for h in HORIZONS]),
    ):
        export_csv(output / f"{name}.csv", dimensions, list(dimensions[0]))
    fixed = (
        ds.dataset(Path(lineage["measurement_manifest"]).parent / "fixed", format="parquet")
        .to_table()
        .to_pylist()
    )
    svg_plot(
        output / "realized_volatility.svg",
        [r["realized_volatility"] for r in fixed if r["eligible"] and r["horizon"] == 5],
        "Actual fixed H5 realized volatility, ordered symbol/session/window",
    )
    report = {
        "status": "COMPLETE",
        "lineage": lineage,
        "canonical_rows": len(canonical),
        "feature_rows": len(rows),
        "complete_history_rows": sum(r["history_complete"] for r in rows),
        "retrospective_eligible_rows": sum(r["retrospective_eligible"] for r in rows),
        "strict_pit_eligible_rows": 0,
        "per_horizon": {
            str(h): sum(r["retrospective_eligible"] for r in rows if r["horizon"] == h)
            for h in HORIZONS
        },
        "model_status": models,
        "prediction_rows": len(predictions),
        "metrics": metrics,
        "coverage": quality,
        "scientific_performance_claim": False,
        "final_holdout_accessed": False,
        "script_sha256": sha256(Path(__file__)),
        "created_at": datetime.now(UTC).isoformat(),
        "artifacts": [
            {"path": p.name, "sha256": sha256(p), "bytes": p.stat().st_size}
            for p in sorted(output.iterdir())
        ],
    }
    dump(output / "manifest.json", report)
    dump(
        ROOT / "data/delivery/runtime/batch.json",
        {
            "canonical_records": len(canonical),
            "feature_candidates": len(rows),
            "financially_complete_candidates": report["retrospective_eligible_rows"],
            "strict_pit_candidates": 0,
            "predictions": len(predictions),
            "success": True,
            "completed_at": time.time(),
            "mode": "last_completed_exploratory_build_not_live_ingestion",
            "manifest": str(output / "manifest.json"),
            "manifest_sha256": sha256(output / "manifest.json"),
        },
        mutable=True,
    )
    print(
        json.dumps(
            {
                "output": str(output),
                "feature_rows": len(rows),
                "retrospective_eligible": report["retrospective_eligible_rows"],
                "predictions": len(predictions),
            }
        )
    )
    return output


def _group(
    rows: list[dict[str, Any]], keys: tuple[str, ...]
) -> dict[tuple[str, ...], list[dict[str, Any]]]:
    groups: dict[tuple[str, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    return groups


def replay(
    snapshot: Path, *, capacity: int = 64, duplicate_every: int = 100, consumer_delay: float = 0.002
) -> dict[str, Any]:
    canonical, _, lineage = load_evidence()
    canonical.sort(key=lambda r: (r["event_time"], r["symbol"]))
    if not 1 <= capacity <= 1024 or consumer_delay < 0 or duplicate_every < 0:
        raise ValueError("invalid_bounded_replay_configuration")
    items: queue.Queue[tuple[dict[str, Any], float, datetime] | None] = queue.Queue(capacity)
    state: dict[str, Any] = {
        "mode": "historical_replay_not_live_alpaca",
        "running": True,
        "received": 0,
        "processed": 0,
        "duplicates": 0,
        "injected_duplicates": 0,
        "queue_peak": 0,
        "backpressure": 0,
        "failures": 0,
        "started_at": time.time(),
        "lineage": lineage,
    }
    stop = threading.Event()
    waits, latencies = [], []
    seen: dict[tuple[str, datetime], str] = {}

    def producer() -> None:
        try:
            for i, row in enumerate(canonical, 1):
                for duplicate in range(2 if duplicate_every and i % duplicate_every == 0 else 1):
                    if items.full():
                        state["backpressure"] += 1
                    while not stop.is_set():
                        try:
                            items.put((row, time.monotonic(), datetime.now(UTC)), timeout=0.1)
                            state["injected_duplicates"] += duplicate
                            break
                        except queue.Full:
                            continue
                    if stop.is_set():
                        return
            items.put(None, timeout=5)
        except Exception:
            state["failures"] += 1
            stop.set()

    thread = threading.Thread(target=producer, daemon=True)
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    event_path = snapshot.parent / f"replay-events-{uuid4()}.jsonl"
    events = event_path.open("x", encoding="utf-8")
    thread.start()
    started = time.monotonic()
    try:
        while time.monotonic() - started < 60:
            state["queue_peak"] = max(state["queue_peak"], items.qsize())
            try:
                item = items.get(timeout=0.5)
            except queue.Empty:
                if stop.is_set():
                    raise RuntimeError("replay_producer_failed") from None
                continue
            if item is None:
                break
            row, receipt, receipt_utc = item
            processing = time.monotonic()
            key = (row["symbol"], row["event_time"])
            digest = hashlib.sha256(
                json.dumps(
                    {k: row[k] for k in ("open", "high", "low", "close", "volume")},
                    sort_keys=True,
                    default=str,
                ).encode()
            ).hexdigest()
            state["received"] += 1
            duplicate = key in seen
            if duplicate:
                if seen[key] != digest:
                    raise ValueError("conflicting_replay_observation")
                state["duplicates"] += 1
            else:
                seen[key] = digest
                time.sleep(consumer_delay)
                state["processed"] += 1
            waits.append(processing - receipt)
            latencies.append(time.monotonic() - processing)
            completed = datetime.now(UTC)
            events.write(
                json.dumps(
                    {
                        "mode": "historical_replay_not_live_alpaca",
                        "symbol": row["symbol"],
                        "event_time": row["event_time"].isoformat(),
                        "observation_id": row["selected_observation_id"],
                        "replay_received_at": receipt_utc.isoformat(),
                        "processing_completed_at": completed.isoformat(),
                        "duplicate": duplicate,
                    }
                )
                + "\n"
            )
            state.update(
                queue_depth=items.qsize(),
                last_event_time=row["event_time"].isoformat(),
                replay_received_at=receipt_utc.isoformat(),
                processing_completed_at=completed.isoformat(),
            )
            if state["received"] % 50 == 0:
                dump(snapshot, state, mutable=True)
        else:
            raise TimeoutError("bounded_replay_timeout")
    except BaseException:
        state["failures"] += 1
        raise
    finally:
        stop.set()
        thread.join(timeout=6)
        events.close()
        state.update(
            event_log=str(event_path),
            event_log_sha256=sha256(event_path),
            queue_depth=items.qsize(),
        )
        state.update(
            running=False, duration_seconds=time.monotonic() - started, completed_at=time.time()
        )
        state["records_per_second"] = (
            state["processed"] / state["duration_seconds"]
            if state["duration_seconds"] > 0
            else None
        )
        state["queue_wait_seconds_p95"] = float(np.quantile(waits, 0.95)) if waits else None
        state["processing_latency_seconds_p95"] = (
            float(np.quantile(latencies, 0.95)) if latencies else None
        )
        state["success"] = state["processed"] == len(canonical) and state["failures"] == 0
        dump(snapshot, state, mutable=True)
        dump(snapshot.parent / f"replay-result-{uuid4()}.json", state)
    print(json.dumps(state, default=str))
    return state


def metrics_text(snapshot: Path) -> str:
    lines = [f"labgdd_exporter_heartbeat_unixtime {time.time()}"]
    batch = snapshot.parent / "batch.json"
    if batch.is_file():
        latest = json.loads(batch.read_text())
        for key in (
            "canonical_records",
            "feature_candidates",
            "financially_complete_candidates",
            "strict_pit_candidates",
            "predictions",
            "success",
            "completed_at",
        ):
            lines.append(
                f'labgdd_batch_{key}{{mode="last_completed_exploratory_build"}} '
                f"{float(latest[key])}"
            )
    from labgdd.adapters.alpaca_websocket import metrics as stream_metrics

    for mode in ("simulated_websocket", "authenticated_live_iex"):
        stream = snapshot.parent / f"streaming-{mode}.json"
        if stream.is_file():
            state = json.loads(stream.read_text(encoding="utf-8"))
            if state.get("mode") != mode:
                raise ValueError("stream_snapshot_mode_mismatch")
            lines.append(stream_metrics(state))
    if not snapshot.is_file():
        return "\n".join([*lines, "labgdd_delivery_snapshot_available 0", ""])
    state = json.loads(snapshot.read_text())
    lines.append("labgdd_delivery_snapshot_available 1")
    fields = {
        "received": "records_received_total",
        "processed": "records_processed_total",
        "duplicates": "duplicates_dropped_total",
        "injected_duplicates": "harness_injected_duplicates_total",
        "queue_peak": "queue_peak",
        "queue_depth": "queue_depth",
        "backpressure": "backpressure_total",
        "duration_seconds": "duration_seconds",
        "records_per_second": "records_per_second",
        "processing_latency_seconds_p95": "processing_latency_seconds_p95",
        "queue_wait_seconds_p95": "queue_wait_seconds_p95",
        "running": "running",
        "success": "success",
        "completed_at": "completed_unixtime",
    }
    for key, name in fields.items():
        if key in state and state[key] is not None:
            lines.append(f'labgdd_replay_{name}{{mode="historical_replay"}} {float(state[key])}')
    return "\n".join([*lines, ""])


def serve(snapshot: Path, host: str, port: int) -> None:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path not in {"/metrics", "/health"}:
                self.send_error(404)
                return
            try:
                body = (
                    metrics_text(snapshot)
                    if self.path == "/metrics"
                    else '{"service":"delivery_metrics","live_alpaca":false}\n'
                ).encode()
            except (OSError, ValueError):
                self.send_error(503)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            pass

    ThreadingHTTPServer((host, port), Handler).serve_forever()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "replay", "metrics"))
    parser.add_argument("--index", type=Path)
    parser.add_argument("--retrospective-development", action="store_true")
    parser.add_argument("--snapshot", type=Path, default=ROOT / "data/delivery/runtime/replay.json")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=19100)
    args = parser.parse_args()
    if args.command == "build":
        build(args.index, args.retrospective_development)
    elif args.command == "replay":
        replay(args.snapshot)
    else:
        serve(args.snapshot, args.host, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
