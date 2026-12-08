"""Offline reconciliation and private submission assembly over explicitly pinned evidence."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import shutil
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import numpy as np
import pyarrow.dataset as ds
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
EXPLORATORY = ROOT / "data/exploratory"
EXPORT = ROOT / "data/delivery/run=40f07218-43ae-422b-8d82-da40c4de84a8"
EXPORT_PIN = "61e935d01859925175488c99ebc2cd55bb0b4da28c3a5b12b3093ab056d004b5"
MEASUREMENT = EXPLORATORY / "measurements/run=c72233dc-2d0a-4c11-a09b-88a4ca78aa2b"
MEASUREMENT_PIN = "3e82244b8768c3557f4e3251ec8b203cfc2fe8608075a2755e5a954d27b506a2"
SILVER = EXPLORATORY / (
    "silver/dataset=delivery-aapl-msft-sepoct-v1/run=c72233dc-2d0a-4c11-a09b-88a4ca78aa2b"
)
SILVER_PIN = "24e5a88aa053122e8a3544a57f88947ba3853916cc4abdfd67182c81be079440"
HORIZONS = (5, 15, 30, 60)
MINUTE = timedelta(minutes=1)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return dict(json.loads(path.read_text(encoding="utf-8-sig")))


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def verify_manifest(path: Path, pin: str, artifact_base: Path) -> dict[str, Any]:
    require(sha(path) == pin, "manifest_checksum_mismatch")
    document = read_json(path)
    for item in document["artifacts"]:
        target = (artifact_base / item["path"].replace("\\", "/")).resolve()
        require(target.is_relative_to(artifact_base.resolve()), "artifact_path_escape")
        require(sha(target) == item["sha256"], "artifact_checksum_mismatch")
    return document


def close(left: float, right: float) -> None:
    require(math.isclose(left, right, rel_tol=1e-10, abs_tol=1e-12), "numeric_reconciliation")


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def verify_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    actual = csv_rows(path)
    require(len(actual) == len(rows), "csv_row_count")
    for expected, observed in zip(rows, actual, strict=True):
        for key, value in expected.items():
            cell = observed[key]
            if value is None:
                require(cell == "", "csv_null_changed")
            elif isinstance(value, datetime):
                require(datetime.fromisoformat(cell) == value, "csv_timestamp_changed")
            elif isinstance(value, date):
                require(date.fromisoformat(cell) == value, "csv_date_changed")
            else:
                require(cell == str(value), "csv_value_changed")


def verify_metrics(predictions: list[dict[str, str]], expected: list[dict[str, Any]]) -> None:
    for metric in expected:
        selected = [
            r
            for r in predictions
            if r["paired_evaluation_eligible"] == "True"
            and r["model"] == metric["model"]
            and int(r["horizon"]) == metric["horizon"]
            and (metric["symbol"] == "ALL" or r["symbol"] == metric["symbol"])
        ]
        require(len(selected) == metric["samples"] and bool(selected), "paired_sample_count")
        errors = [float(r["prediction"]) - float(r["actual"]) for r in selected]
        close(math.fsum(abs(e) for e in errors) / len(errors), metric["MAE"])
        close(math.sqrt(math.fsum(e * e for e in errors) / len(errors)), metric["RMSE"])


def verify_ml(
    features: list[dict[str, Any]],
    returns: list[dict[str, Any]],
    predictions: list[dict[str, str]],
    models: list[dict[str, Any]],
) -> dict[str, Any]:
    index = {(r["symbol"], r["session_id"], r["return_end"]): r for r in returns}
    require(len(index) == len(returns), "duplicate_return_endpoint")
    by_id = {r["sample_id"]: r for r in features}
    require(len(by_id) == len(features), "duplicate_feature_identity")
    opening = {(r["symbol"], r["session_id"]): r["session_open"] for r in returns}
    for row in features:
        origin, h = row["origin"], row["horizon"]
        require(row["session_id"] < "2026-11-01" and h in HORIZONS, "holdout_or_horizon")
        require(
            not row["strict_pit_eligible"]
            and row["feature_available_at"] is None
            and row["target_available_at"] is None,
            "availability_claim_changed",
        )
        require(
            row["feature_window_end"] == origin
            and row["feature_window_start"] == origin - 60 * MINUTE
            and row["target_start"] == origin + MINUTE
            and row["target_end"] == origin + h * MINUTE,
            "feature_target_interval",
        )
        key = (row["symbol"], row["session_id"])
        past = [index.get((*key, origin - j * MINUTE)) for j in reversed(range(60))]
        complete = origin >= opening[key] + 61 * MINUTE and all(
            p is not None and p["eligible"] for p in past
        )
        require(complete == row["history_complete"], "history_eligibility")
        if complete:
            values = [float(p["close_to_close_log_return"]) for p in past if p is not None]
            close(row["lag_return_1"], values[-1])
            for lag in HORIZONS:
                squared = math.fsum(v * v for v in values[-lag:])
                close(row[f"lag_rvar_{lag}"], squared)
                close(row[f"lag_rv_{lag}"], math.sqrt(squared))
            mean = math.fsum(values[-5:]) / 5
            close(row["mean_return_5"], mean)
            close(
                row["sample_sd_return_5"],
                math.sqrt(math.fsum((v - mean) ** 2 for v in values[-5:]) / 4),
            )
            close(
                row["session_fraction"],
                (origin - opening[key]) / (row["session_close"] - opening[key]),
            )
        future = [index.get((*key, origin + j * MINUTE)) for j in range(1, h + 1)]
        eligible = row["target_end"] <= row["session_close"] and all(
            r is not None and r["eligible"] for r in future
        )
        require(eligible == row["target_eligible"], "target_eligibility")
        require(row["retrospective_eligible"] == (complete and eligible), "financial_eligibility")
        if eligible:
            close(
                row["target"],
                math.sqrt(
                    math.fsum(
                        float(r["close_to_close_log_return"]) ** 2 for r in future if r is not None
                    )
                ),
            )
        else:
            require(row["target"] is None, "ineligible_target_not_null")
    model_index = {(m["model"], m["horizon"]): m for m in models}
    require(len(model_index) == 12, "model_inventory")
    cutoff = datetime(2026, 10, 17, tzinfo=UTC)
    validation_start = datetime(2026, 10, 19, tzinfo=UTC)
    validation_end = datetime(2026, 10, 31, tzinfo=UTC)
    train_dates: set[str] = set()
    validation_dates: set[str] = set()
    for model in models:
        train = [
            r
            for r in features
            if r["horizon"] == model["horizon"]
            and r["retrospective_eligible"]
            and r["origin"] < cutoff
            and r["target_end"] <= cutoff
        ]
        train_dates.update(r["session_id"] for r in train)
        require(
            len(train) == model["train_rows"] and model["status"] == "COMPLETE", "training_count"
        )
        close(math.fsum(r["target"] for r in train) / len(train), model["training_mean"])
        x = np.asarray([[r[f"lag_rv_{h}"] for h in HORIZONS] for r in train], dtype=float)
        for actual, expected in zip(x.mean(axis=0), model["means"], strict=True):
            close(float(actual), expected)
        for actual, expected in zip(x.std(axis=0), model["scales"], strict=True):
            close(float(actual), expected)
    seen: set[tuple[str, str]] = set()
    for row in predictions:
        feature = by_id[row["sample_id"]]
        require(
            feature["retrospective_eligible"] and row["strict_pit_ready"] == "False",
            "ineligible_prediction",
        )
        require(
            validation_start <= feature["origin"] < validation_end
            and feature["target_end"] <= min(validation_end, feature["session_close"]),
            "validation_boundary",
        )
        require(
            row["symbol"] == feature["symbol"]
            and row["session_id"] == feature["session_id"]
            and int(row["horizon"]) == feature["horizon"],
            "prediction_identity",
        )
        validation_dates.add(row["session_id"])
        identity = (row["sample_id"], row["model"])
        require(identity not in seen, "duplicate_prediction")
        seen.add(identity)
        model = model_index[(row["model"], int(row["horizon"]))]
        predicted = (
            feature[f"lag_rv_{row['horizon']}"]
            if row["model"] == "persistence"
            else model["training_mean"]
            if row["model"] == "training_mean"
            else model["coefficients"][0]
            + math.fsum(
                model["coefficients"][j + 1]
                * (feature[f"lag_rv_{h}"] - model["means"][j])
                / model["scales"][j]
                for j, h in enumerate(HORIZONS)
            )
        )
        actual = float(row["actual"])
        close(actual, feature["target"])
        close(float(row["prediction"]), predicted)
        close(float(row["absolute_error"]), abs(predicted - actual))
        close(float(row["squared_error"]), (predicted - actual) ** 2)
    require(
        len(train_dates) == 32
        and len(validation_dates) == 10
        and not train_dates & validation_dates,
        "chronological_partition",
    )
    paired = {}
    for h in HORIZONS:
        sets = [
            {
                r["sample_id"]
                for r in predictions
                if int(r["horizon"]) == h
                and r["model"] == kind
                and r["paired_evaluation_eligible"] == "True"
            }
            for kind in ("persistence", "training_mean", "intraday_har_ols")
        ]
        require(sets[0] == sets[1] == sets[2], "unpaired_comparison")
        paired[str(h)] = len(sets[0])
    return {
        "training_sessions": len(train_dates),
        "validation_sessions": len(validation_dates),
        "paired_samples_per_model": paired,
        "coefficients_refitted": False,
        "strict_pit_eligible": 0,
        "native_dax_executed": False,
    }


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def prepare() -> Path:
    export = verify_manifest(EXPORT / "manifest.json", EXPORT_PIN, EXPORT)
    measurement = verify_manifest(MEASUREMENT / "manifest.json", MEASUREMENT_PIN, EXPLORATORY)
    silver = verify_manifest(SILVER / "manifest.json", SILVER_PIN, SILVER)
    public = read_json(ROOT / "docs/results/FINAL_DELIVERY_EVIDENCE.json")
    require(
        measurement["status"] == "complete"
        and measurement["publication_authorized"] is False
        and silver["status"] == "complete",
        "derived_input_status",
    )
    require(
        silver["processing_source_sha256"] == public["source_sha256"], "processing_source_identity"
    )
    capture = EXPLORATORY / "final_delivery_history/execution=ff4f4002-c8b6-430a-9b5f-fbebfa466e11"
    verified = 0
    observed = 0
    for folder, name, pin in (
        (capture, "manifest.json", public["capture"]["collection_sha256"]),
        (
            EXPLORATORY / "alpaca_pilot/execution=57585dea-5bc1-4b33-bec2-f50c80a08726",
            "exploratory-manifest.json",
            "78e19c9349a3d9e1722aecd8e5d6ccb40adf62d54323d591952d40d06050918d",
        ),
    ):
        document = verify_manifest(folder / name, pin, folder)
        require(
            document["status"] == "complete" and document["publication_authorized"] is False,
            "capture_status",
        )
        verified += len(document["artifacts"])
        for item in document["manifests"]:
            path = folder / item["path"].replace("\\", "/")
            bronze = verify_manifest(path, item["sha256"], path.parent)
            require(bronze["status"] == "complete", "bronze_status")
            for artifact in bronze["artifacts"]:
                if artifact["path"].startswith("observations-"):
                    rows = pq.read_table(path.parent / artifact["path"]).to_pylist()
                    observed += len(rows)
                    require(all(r["valid"] for r in rows), "unexpected_invalid_provider_record")
    canonical = (
        ds.dataset(SILVER / "canonical", format="parquet", partitioning="hive")
        .to_table()
        .to_pylist()
    )
    require(len(canonical) == observed == 32682, "bronze_silver_count")
    require(
        len({(r["symbol"], r["event_time"]) for r in canonical}) == len(canonical),
        "canonical_duplicates",
    )
    require(
        all(
            r["session_id"] < "2026-11-01"
            and r["session_open"] <= r["event_time"] < r["bar_end"] <= r["session_close"]
            for r in canonical
        ),
        "canonical_session_bounds",
    )
    data = {}
    for name in ("returns", "rolling", "fixed"):
        data[name] = ds.dataset(MEASUREMENT / name, format="parquet").to_table().to_pylist()
        verify_csv(EXPORT / f"{name}.csv", data[name])
    require(
        [sum(r["eligible"] for r in data[name]) for name in data] == [32521, 115538, 9827],
        "measurement_eligibility_counts",
    )
    # Read the physical file: read_table would infer a virtual run=... Hive column.
    features = pq.ParquetFile(EXPORT / "feature_target_candidates.parquet").read().to_pylist()
    verify_csv(EXPORT / "feature_candidates.csv", features)
    require(
        len(features) == 131040 and sum(r["retrospective_eligible"] for r in features) == 87457,
        "feature_counts",
    )
    predictions = csv_rows(EXPORT / "predictions.csv")
    require(len(predictions) == 64032, "prediction_count")
    ml = verify_ml(features, data["returns"], predictions, export["model_status"])
    verify_metrics(predictions, export["metrics"])
    comparison = csv_rows(EXPORT / "model_comparisons.csv")
    require(len(comparison) == len(export["metrics"]) == 36, "comparison_inventory")
    for row, metric in zip(comparison, export["metrics"], strict=True):
        require(
            row["model"] == metric["model"]
            and row["symbol"] == metric["symbol"]
            and int(row["horizon"]) == metric["horizon"],
            "comparison_identity",
        )
        close(float(row["MAE"]), metric["MAE"])
        close(float(row["RMSE"]), metric["RMSE"])
    coverage = csv_rows(EXPORT / "coverage.csv")
    require(
        sum(int(r["expected_minutes"]) for r in coverage) == 32760
        and sum(int(r["missing_minutes"]) for r in coverage) == 78,
        "coverage_counts",
    )
    actual_coverage = Counter((r["symbol"], r["session_id"]) for r in canonical)
    for row in coverage:
        require(
            actual_coverage[(row["symbol"], row["session_id"])] == int(row["observed_minutes"]),
            "coverage_symbol_session",
        )
    registry_hashes = {}
    for path in sorted((ROOT / "config").glob("*publications.toml")):
        text = path.read_text(encoding="utf-8")
        require(
            "c72233dc-2d0a-4c11-a09b-88a4ca78aa2b" not in text
            and "delivery-aapl-msft-sepoct-v1" not in text,
            "unexpected_delivery_authority",
        )
        registry_hashes[path.relative_to(ROOT).as_posix()] = sha(path)
    output = ROOT / "data/submission" / f"run={uuid4()}"
    (output / "private_data").mkdir(parents=True, exist_ok=False)
    for row in export["artifacts"]:
        if row["path"].endswith(".csv"):
            shutil.copyfile(EXPORT / row["path"], output / "private_data" / row["path"])
    fields = (
        "symbol",
        "session_id",
        "event_time",
        "bar_end",
        "open",
        "high",
        "low",
        "close",
        "volume",
    )
    write_csv(
        output / "private_data/canonical_prices.csv",
        [
            {k: r[k] for k in fields}
            for r in sorted(canonical, key=lambda r: (r["symbol"], r["event_time"]))
        ],
    )
    write_csv(
        output / "private_data/model_comparisons_symbol.csv",
        [r for r in comparison if r["symbol"] != "ALL"],
    )
    write_csv(
        output / "private_data/model_comparisons_all.csv",
        [r for r in comparison if r["symbol"] == "ALL"],
    )
    result = {
        "status": "verified",
        "real_bars": 32682,
        "scheduled_slots": 32760,
        "missing": 78,
        "coverage": 32682 / 32760,
        "invalid": 0,
        "eligible_returns": 32521,
        "eligible_rolling": 115538,
        "eligible_fixed": 9827,
        "predictions": 64032,
        "strict_pit_eligible": 0,
        "new_delivery_authorities": 0,
        "authority_scope": "new delivery only; existing approved registries remain populated",
        "verified_capture_artifacts": verified,
        "ml_audit": ml,
        "measurement_manifest_sha256": MEASUREMENT_PIN,
        "silver_manifest_sha256": SILVER_PIN,
        "export_manifest_sha256": EXPORT_PIN,
        "unchanged_registry_hashes": registry_hashes,
        "metrics": export["metrics"],
        "script_sha256": sha(Path(__file__)),
        "native_powerbi_authoring": False,
        "november_holdout_accessed": False,
    }
    write_csv(
        output / "private_data/qa_summary.csv",
        [
            {
                k: v
                for k, v in result.items()
                if isinstance(v, (int, float)) and not isinstance(v, bool)
            }
        ],
    )
    write_csv(
        output / "private_data/dim_model.csv",
        [{"model": k} for k in ("persistence", "training_mean", "intraday_har_ols")],
    )
    (output / "audit.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        json.dumps({"submission_root": str(output), "audit": "passed", "real_bars": len(canonical)})
    )
    return output


if __name__ == "__main__":
    prepare()
