"""Build a pinned prediction trace and native defense project without fitting models."""

from __future__ import annotations

import ast
import csv
import json
import math
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from labgdd.adapters.bronze import sha256
from labgdd.ml.volatility import FEATURE_NAMES, trailing_feature_values
from scripts.build_powerbi_project import build
from scripts.delivery_sprint import dump

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916"
PIN = "13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220"


def rows(path: Path) -> Any:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def trace_fields(prediction: dict[str, str], feature: dict[str, str]) -> dict[str, str]:
    for key in ("sample_id", "symbol", "sector", "session_id", "origin", "target_end", "horizon"):
        if prediction[key] != feature[key]:
            raise ValueError("prediction_trace_key_mismatch")
    actual, forecast = float(prediction["actual"]), float(prediction["prediction"])
    if not all(math.isfinite(v) and v >= 0 for v in (actual, forecast)):
        raise ValueError("invalid_prediction_value")
    if actual != float(feature["target"]):
        raise ValueError("stored_target_mismatch")
    origin = datetime.fromisoformat(feature["origin"])
    if datetime.fromisoformat(feature["feature_window_end"]) > origin:
        raise ValueError("future_feature")
    if (
        not origin
        < datetime.fromisoformat(feature["target_start"])
        <= datetime.fromisoformat(feature["target_end"])
        <= datetime.fromisoformat(feature["session_close"])
    ):
        raise ValueError("invalid_target_bounds")
    if feature["strict_pit_eligible"] != "False":
        raise ValueError("unsupported_PIT_claim")
    for name in FEATURE_NAMES:
        if not math.isfinite(float(feature[name])):
            raise ValueError("nonfinite_historical_feature")
    return {
        **prediction,
        **{
            k: feature[k]
            for k in (
                "target_start",
                "target_end",
                "feature_window_start",
                "feature_window_end",
                *FEATURE_NAMES,
                "feature_available_at",
                "target_available_at",
                "pit_reason",
            )
        },
        "input_export_sha256": PIN,
        "validation_note": "historical_event_time_inputs_original_availability_unverified",
    }


def make_trace(output: Path) -> dict[str, Any]:
    if sha256(EXPORT / "manifest.json") != PIN:
        raise ValueError("pinned_export_changed")
    manifest = json.loads((EXPORT / "manifest.json").read_text(encoding="utf-8"))
    for artifact in manifest["artifacts"]:
        path = (EXPORT / artifact["path"]).resolve()
        if not path.is_relative_to(EXPORT) or sha256(path) != artifact["sha256"]:
            raise ValueError("pinned_export_artifact_changed")
    predictions = list(rows(EXPORT / "predictions.csv"))
    ids = {r["sample_id"] for r in predictions}
    features = {}
    for feature in rows(EXPORT / "feature_candidates.csv"):
        if feature["sample_id"] in ids:
            if feature["sample_id"] in features:
                raise ValueError("duplicate_feature_sample")
            features[feature["sample_id"]] = feature
    if set(features) != ids:
        raise ValueError("prediction_feature_identity_mismatch")
    extra = [
        "target_start",
        "target_end",
        "feature_window_start",
        "feature_window_end",
        *FEATURE_NAMES,
        "feature_available_at",
        "target_available_at",
        "pit_reason",
    ]
    fields = [
        *predictions[0],
        *[k for k in extra if k not in predictions[0]],
        "input_export_sha256",
        "validation_note",
    ]
    trace = output / "prediction_trace.csv"
    with trace.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fields, extrasaction="raise")
        writer.writeheader()
        for prediction in predictions:
            feature = features[prediction["sample_id"]]
            writer.writerow(trace_fields(prediction, feature))
    sample = next(
        r
        for r in predictions
        if r["symbol"] == "AAPL"
        and r["session_id"] == "2026-10-19"
        and r["horizon"] == "15"
        and r["model"] == "intraday_har_ols"
    )
    feature = features[sample["sample_id"]]
    origin = datetime.fromisoformat(sample["origin"])
    return_values = {}
    for row in rows(EXPORT / "returns.csv"):
        if row["symbol"] == "AAPL" and row["session_id"] == sample["session_id"]:
            return_values[datetime.fromisoformat(row["return_end"])] = row
    past = [
        float(return_values[origin - timedelta(minutes=j)]["close_to_close_log_return"])
        for j in reversed(range(60))
    ]
    opening = datetime.fromisoformat(return_values[origin]["session_open"])
    recomputed = trailing_feature_values(
        tuple(past),
        (origin - opening).total_seconds()
        / (
            datetime.fromisoformat(return_values[origin]["session_close"]) - opening
        ).total_seconds(),
    )
    for name, value in zip(FEATURE_NAMES, recomputed, strict=True):
        if not math.isclose(value, float(feature[name]), rel_tol=1e-10, abs_tol=1e-12):
            raise ValueError("historical_feature_reconciliation")
    future = [
        float(return_values[origin + timedelta(minutes=j)]["close_to_close_log_return"])
        for j in range(1, 16)
    ]
    target = math.sqrt(math.fsum(v * v for v in future))
    if not math.isclose(target, float(sample["actual"]), rel_tol=1e-12, abs_tol=1e-15):
        raise ValueError("forward_target_reconciliation")
    model = next(
        r
        for r in rows(EXPORT / "model_status.csv")
        if r["model"] == "intraday_har_ols" and r["horizon"] == "15"
    )
    means = ast.literal_eval(model["means"])
    scales = ast.literal_eval(model["scales"])
    beta = ast.literal_eval(model["coefficients"])
    fitted = beta[0] + math.fsum(
        beta[j + 1] * (float(feature[f"lag_rv_{lag}"]) - means[j]) / scales[j]
        for j, lag in enumerate((5, 15, 30, 60))
    )
    if not math.isclose(fitted, float(sample["prediction"]), rel_tol=1e-12, abs_tol=1e-15):
        raise ValueError("stored_HAR_reconciliation")
    proof = dict(
        status="verified_without_refitting",
        export_manifest_sha256=PIN,
        trace_sha256=sha256(trace),
        prediction_rows=len(predictions),
        distinct_samples=len(ids),
        sample=sample,
        historical_features={k: feature[k] for k in FEATURE_NAMES},
        historical_window_start=feature["feature_window_start"],
        historical_window_end=feature["feature_window_end"],
        target_start=feature["target_start"],
        target_end=feature["target_end"],
        recomputed_target=target,
        recomputed_HAR_prediction=fitted,
        baseline_comparison=[r for r in predictions if r["sample_id"] == sample["sample_id"]],
        strict_pit_ready=False,
        original_availability="unverified",
    )
    dump(output / "trace-proof.json", proof)
    return proof


def visual(
    name: str,
    kind: str,
    title: str,
    fields: dict[str, list[tuple[str, str, bool]]],
    x: int,
    y: int,
    w: int,
    h: int,
) -> dict[str, Any]:
    states = {}
    for role, items in fields.items():
        states[role] = dict(
            projections=[
                dict(
                    field={
                        "Measure" if measure else "Column": dict(
                            Expression=dict(SourceRef=dict(Entity=table)), Property=column
                        )
                    },
                    queryRef=f"{table}.{column}",
                    nativeQueryRef=column,
                )
                for table, column, measure in items
            ]
        )
    return {
        ("$schema"): (
            "https://developer.microsoft.com/json-schemas/fabric/item/report/d"
            "efinition/visualContainer/2.1.0/schema.json"
        ),
        "name": name,
        "position": dict(x=x, y=y, z=1, height=h, width=w),
        "visual": dict(
            visualType=kind,
            query=dict(queryState=states),
            visualContainerObjects={
                "title": [
                    {
                        "properties": {
                            "show": {"expr": {"Literal": {"Value": "true"}}},
                            "text": {"expr": {"Literal": {"Value": "'" + title + "'"}}},
                        }
                    }
                ]
            },
        ),
    }


def project(output: Path, proof: dict[str, Any]) -> Path:
    generated = build(EXPORT / "manifest.json", PIN)
    project_root = output / "project"
    shutil.copytree(generated, project_root, ignore=shutil.ignore_patterns(".pbi"))
    model_path = project_root / "LABGDD.SemanticModel/model.bim"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    header = next(rows(output / "prediction_trace.csv"))
    types = {}
    timestamps = {
        "origin",
        "target_end",
        "target_start",
        "feature_window_start",
        "feature_window_end",
        "feature_available_at",
        "target_available_at",
    }
    numbers = set(FEATURE_NAMES) | {"actual", "prediction", "absolute_error", "squared_error"}
    for name in header:
        types[name] = (
            "dateTime"
            if name in timestamps
            else "double"
            if name in numbers
            else "int64"
            if name == "horizon"
            else "boolean"
            if name in {"paired_evaluation_eligible", "strict_pit_ready"}
            else "string"
        )
    mtypes = {
        "dateTime": "type datetime",
        "double": "type number",
        "int64": "Int64.Type",
        "boolean": "type logical",
        "string": "type text",
    }
    # Native typed M preserves UTC wall-clock values; unknown availability stays null.
    expression = (
        "let Source=Csv.Document(File.Contents("
        + json.dumps(str(output / "prediction_trace.csv"))
        + (
            '),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]), '
            "Header=Table.PromoteHeaders(Source,[PromoteAllScalars=true]), Nul"
            'ls=Table.ReplaceValue(Header,"NULL",null,Replacer.ReplaceValue,Ta'
            "ble.ColumnNames(Header)), "
            "Typed=Table.TransformColumnTypes(Nulls,{"
        )
        + ",".join(
            "{" + json.dumps(k) + "," + mtypes[v] + "}" for k, v in types.items() if v != "dateTime"
        )
        + '},"en-US"), Times=Table.TransformColumns(Typed,{'
        + ",".join(
            "{"
            + json.dumps(k)
            + (
                ",each if _=null then null else "
                "DateTimeZone.RemoveZone(DateTimeZone.FromText(_)),type nullable "
                "datetime}"
            )
            for k in types
            if types[k] == "dateTime"
        )
        + "}) in Times"
    )
    model["model"]["tables"].append(
        dict(
            name="prediction_trace",
            columns=[
                dict(
                    name=k,
                    dataType=v,
                    sourceColumn=k,
                    **(
                        {"formatString": "yyyy-MM-dd HH:mm:ss"}
                        if v == "dateTime"
                        else {"formatString": "0.0000000000"}
                        if v == "double"
                        else {}
                    ),
                )
                for k, v in types.items()
            ],
            partitions=[
                dict(
                    name="prediction_trace",
                    mode="import",
                    source=dict(type="m", expression=expression),
                )
            ],
        )
    )
    for dimension, key in [
        ("dim_symbol", "symbol"),
        ("dim_date", "session_id"),
        ("dim_horizon", "horizon"),
        ("dim_model", "model"),
    ]:
        model["model"]["relationships"].append(
            dict(
                name="prediction_trace_" + dimension,
                fromTable="prediction_trace",
                fromColumn=key,
                toTable=dimension,
                toColumn=key,
                fromCardinality="many",
                toCardinality="one",
                crossFilteringBehavior="oneDirection",
            )
        )
    trace_table = next(t for t in model["model"]["tables"] if t["name"] == "prediction_trace")
    trace_table["columns"].append(
        dict(
            name="origin_utc",
            dataType="string",
            type="calculated",
            expression='FORMAT(prediction_trace[origin], "yyyy-MM-dd HH:mm:ss") & " UTC"',
        )
    )
    qa = next(t for t in model["model"]["tables"] if t["name"] == "qa_summary")
    qa["measures"] += [
        dict(
            name="Trace Actual RV",
            expression=(
                "IF(HASONEVALUE(prediction_trace[sample_id]) && HASONEVALUE(dim_mo"
                "del[model]),MAX(prediction_trace[actual]),BLANK())"
            ),
        ),
        dict(
            name="Trace Predicted RV",
            expression=(
                "IF(HASONEVALUE(prediction_trace[sample_id]) && HASONEVALUE(dim_mo"
                "del[model]),MAX(prediction_trace[prediction]),BLANK())"
            ),
        ),
        dict(
            name="ML Availability",
            expression=(
                'IF(ISBLANK([Paired Samples]),"Not eligible: no paired validation '
                'samples","Eligible retrospective validation; original '
                'availability unverified")'
            ),
        ),
    ]
    for measure in qa["measures"]:
        if measure["name"] in {
            "Trace Actual RV",
            "Trace Predicted RV",
            "Paired MAE",
            "Paired RMSE",
        }:
            measure["formatString"] = "0.0000000000"
    model_path.write_text(json.dumps(model, indent=2), encoding="utf-8")
    page = project_root / "LABGDD.Report/definition/pages/machine_learning"
    shutil.rmtree(page / "visuals")
    metadata = json.loads((page / "page.json").read_text(encoding="utf-8"))
    metadata.update(
        width=1600,
        height=1200,
        displayName="ML Defense | Historical inputs, future target, retrospective NOT PIT",
    )
    (page / "page.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    specs = []
    for i, (table, column, title) in enumerate(
        [
            ("dim_symbol", "symbol", "Company"),
            ("dim_sector", "sector", "Declared research sector"),
            ("dim_date", "session_id", "Validation session (UTC)"),
            ("dim_horizon", "horizon", "Forecast horizon (minutes)"),
            ("dim_model", "model", "Model"),
            ("prediction_trace", "origin_utc", "Forecast origin UTC - optional single sample"),
        ]
    ):
        specs.append(
            visual(
                "defense" + str(i),
                "slicer",
                title,
                {"Values": [(table, column, False)]},
                10 + i * 265,
                10,
                255,
                140,
            )
        )
    specs.append(
        visual(
            "defense_series",
            "lineChart",
            "Future target versus stored prediction - select company, date, H and model",
            {
                "Category": [("prediction_trace", "origin", False)],
                "Y": [
                    ("qa_summary", "Trace Actual RV", True),
                    ("qa_summary", "Trace Predicted RV", True),
                ],
            },
            10,
            165,
            1040,
            300,
        )
    )
    specs.append(
        visual(
            "defense_errors",
            "tableEx",
            "Paired errors over selected company/sector/date/H/model (not portfolio errors)",
            {
                "Values": [
                    ("dim_model", "model", False),
                    ("qa_summary", "Paired MAE", True),
                    ("qa_summary", "Paired RMSE", True),
                    ("qa_summary", "Paired Samples", True),
                    ("qa_summary", "ML Availability", True),
                ]
            },
            1070,
            165,
            515,
            300,
        )
    )
    specs.append(
        visual(
            "defense_prediction",
            "tableEx",
            "Trace: origin / FUTURE target / prediction / absolute error / exact sample ID",
            {
                "Values": [
                    ("prediction_trace", k, False)
                    for k in [
                        "sample_id",
                        "origin",
                        "target_start",
                        "target_end",
                        "actual",
                        "prediction",
                        "absolute_error",
                        "model",
                    ]
                ]
            },
            10,
            480,
            1575,
            220,
        )
    )
    specs.append(
        visual(
            "defense_features",
            "tableEx",
            "INPUTS: historical event-time features only; original availability UNVERIFIED",
            {
                "Values": [
                    ("prediction_trace", k, False)
                    for k in [
                        "sample_id",
                        "feature_window_start",
                        "feature_window_end",
                        *FEATURE_NAMES,
                        "pit_reason",
                    ]
                ]
            },
            10,
            715,
            1575,
            270,
        )
    )
    specs.append(
        visual(
            "defense_training",
            "tableEx",
            "Train: Sep 1-Oct 16 (excl Sep14) | Validate: Oct19-30 | November untouched",
            {
                "Values": [
                    ("model_status", k, False)
                    for k in [
                        "model",
                        "horizon",
                        "train_rows",
                        "training_sessions",
                        "validation_rows",
                        "status",
                        "strict_pit_ready",
                    ]
                ]
            },
            10,
            1000,
            1575,
            185,
        )
    )
    for spec in specs:
        p = page / "visuals" / spec["name"] / "visual.json"
        p.parent.mkdir(parents=True, exist_ok=False)
        p.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    # Preserve the existing native theme; do not claim an unapplied theme is active.
    dump(
        output / "defense-project-manifest.json",
        dict(
            status="prepared_not_native_verified",
            project=project_root.as_posix(),
            input_export_sha256=PIN,
            trace_sha256=proof["trace_sha256"],
            tables=20,
            relationships=40,
            pages=5,
            models_refitted=0,
            artifacts=[
                dict(path=p.relative_to(project_root).as_posix(), sha256=sha256(p))
                for p in sorted(project_root.rglob("*"))
                if p.is_file()
            ],
        ),
    )
    return project_root


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT / "data/submission") or not output.is_dir():
        raise ValueError("Existing owned task output required")
    proof = make_trace(output)
    created = project(output, proof)
    print(
        json.dumps(
            dict(project=str(created), trace_rows=proof["prediction_rows"], sample=proof["sample"])
        )
    )
