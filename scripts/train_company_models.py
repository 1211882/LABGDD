"""Separate exploratory company/horizon fits; preserve the original pooled evaluation."""

from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from labgdd.adapters.bronze import sha256
from labgdd.config import load_settings
from labgdd.delivery_config import fingerprint, load_delivery_scope
from labgdd.ml.volatility import FEATURE_NAMES
from scripts.build_ml_defense import EXPORT, PIN, ROOT
from scripts.delivery_sprint import evaluate_development
from scripts.ml_improvement_sprint import dump, load_features, loss_metrics, validate_feature
from scripts.strengthen_science import HORIZONS, MODELS

TRAIN_START = datetime(2026, 9, 1, tzinfo=UTC)
TRAIN_END = datetime(2026, 10, 17, tzinfo=UTC)
VAL_START = datetime(2026, 10, 19, tzinfo=UTC)
VAL_END = datetime(2026, 10, 31, tzinfo=UTC)


def train_company(
    rows: list[dict[str, Any]], symbol: str, horizon: int
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Only this company's eligible rows can affect its training or predictions."""
    if not symbol or horizon not in HORIZONS:
        raise ValueError("unsupported_company_horizon")
    selected = sorted(
        [r for r in rows if r["symbol"] == symbol and r["horizon"] == horizon],
        key=lambda r: (r["session_id"], r["origin"], r["sample_id"]),
    )
    for row in selected:
        validate_feature(row)
    if len({r["sample_id"] for r in selected}) != len(selected):
        raise ValueError("duplicate_company_sample")
    if len({r["sector"] for r in selected}) > 1:
        raise ValueError("contradictory_company_classification")
    train = [r for r in selected if TRAIN_START <= r["origin"] < TRAIN_END]
    training_sha = fingerprint(
        [[r["sample_id"], r["target"], *[r[k] for k in FEATURE_NAMES]] for r in train]
    )
    case_id = fingerprint(
        dict(
            policy="separate-company-original-split-v1",
            symbol=symbol,
            horizon=horizon,
            input=PIN,
            training_sha256=training_sha,
            source_sha256=sha256(Path(__file__)),
            train_start=TRAIN_START,
            train_end=TRAIN_END,
            validation_start=VAL_START,
            validation_end=VAL_END,
        )
    )
    models, predictions, _ = evaluate_development(
        selected,
        counterfactual=True,
        train_start=TRAIN_START,
        train_end=TRAIN_END,
        val_start=VAL_START,
        val_end=VAL_END,
        horizons=(horizon,),
    )
    metrics = {}
    public = []
    for model in models:
        name = model["model"]
        model_id = fingerprint(dict(case_id=case_id, model=name))
        model.update(
            symbol=symbol,
            company_case_id=case_id,
            company_model_id=model_id,
            training_sha256=training_sha,
        )
        current = [p for p in predictions if p["model"] == name]
        paired = [p for p in current if p["paired_evaluation_eligible"]]
        metrics[name] = loss_metrics(paired)
        for prediction in current:
            prediction.update(company_case_id=case_id, company_model_id=model_id)
        public.append(
            dict(
                model=name,
                company_model_id=model_id,
                fit_status=model["status"],
                evaluation_status="COMPLETE" if paired else "BLOCKED",
                reason=model["reason"]
                or ("no_shared_eligible_validation_predictions" if not paired else None),
                train_rows=model["train_rows"],
                training_sessions=model["training_sessions"],
                validation_rows=model["validation_rows"],
                valid_prediction_rows=len(current),
                paired_excluded=model["paired_excluded"],
                **metrics[name],
            )
        )
    keysets = [
        {p["sample_id"] for p in predictions if p["model"] == m and p["paired_evaluation_eligible"]}
        for m in MODELS
    ]
    if not all(keys == keysets[0] for keys in keysets):
        raise ValueError("company_comparison_not_paired")
    complete = all(m["fit_status"] == "COMPLETE" for m in public) and bool(keysets[0])
    summary = dict(
        symbol=symbol,
        horizon=horizon,
        company_case_id=case_id,
        training_sha256=training_sha,
        status="COMPLETE" if complete else "BLOCKED",
        reasons=sorted({m["reason"] for m in public if m["reason"]}),
        models=public,
        best_MAE=min(MODELS, key=lambda m: metrics[m]["MAE"]) if complete else None,
        best_RMSE=min(MODELS, key=lambda m: metrics[m]["RMSE"]) if complete else None,
    )
    return summary, models, predictions


def run() -> None:
    if sha256(EXPORT / "manifest.json") != PIN:
        raise ValueError("pinned_export_changed")
    manifest = json.loads((EXPORT / "manifest.json").read_text(encoding="utf-8"))
    for item in manifest["artifacts"]:
        path = (EXPORT / item["path"]).resolve()
        if not path.is_relative_to(EXPORT) or sha256(path) != item["sha256"]:
            raise ValueError("pinned_artifact_changed")
    scope = load_delivery_scope(
        ROOT / "config/delivery_universe.toml", load_settings(ROOT / "config/project.toml")
    )
    if len(scope.symbols) != 30 or scope.horizons != HORIZONS:
        raise ValueError("unexpected_cohort_scope")
    output = ROOT / "data/submission" / f"company-models={uuid4()}"
    output.mkdir(exist_ok=False)
    summaries, parameters = [], []
    prediction_count = 0
    with (output / "predictions.private.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = None
        for horizon in HORIZONS:
            rows = load_features(horizon)
            for symbol in scope.symbols:
                summary, models, predictions = train_company(rows, symbol, horizon)
                summary["sector"] = scope.classification[symbol]
                summaries.append(summary)
                parameters.extend(models)
                if predictions:
                    if writer is None:
                        writer = csv.DictWriter(stream, list(predictions[0]))
                        writer.writeheader()
                    writer.writerows(predictions)
                    prediction_count += len(predictions)
            print(f"Completed all 30 company attempts at H={horizon}", flush=True)
    if len(summaries) != 120 or len(parameters) != 360:
        raise ValueError("incomplete_company_attempt_inventory")
    result = dict(
        schema_version="separate-company-model-results-v1",
        input_manifest_sha256=PIN,
        source_sha256=sha256(Path(__file__)),
        engine_sha256=sha256(ROOT / "scripts/delivery_sprint.py"),
        configuration_sha256=scope.configuration_sha256,
        split=dict(
            training_start=TRAIN_START.isoformat(),
            training_end_exclusive=TRAIN_END.isoformat(),
            validation_start=VAL_START.isoformat(),
            validation_end_exclusive=VAL_END.isoformat(),
        ),
        separate_company_training=True,
        evidence_kind="exploratory_retrospective_refits",
        strict_pit_ready=False,
        final_holdout_accessed=False,
        publication_authorized=False,
        private_evidence=output.relative_to(ROOT).as_posix(),
        prediction_rows=prediction_count,
        case_status_counts=dict(Counter(s["status"] for s in summaries)),
        cases=summaries,
    )
    dump(output / "results.json", result)
    dump(output / "parameters.private.json", parameters)
    records = [
        dict(symbol=s["symbol"], sector=s["sector"], horizon=s["horizon"], **m)
        for s in summaries
        for m in s["models"]
    ]
    with (output / "company-model-metrics.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    dump(
        output / "manifest.json",
        dict(
            execution_status="complete_all_attempts",
            case_status_counts=result["case_status_counts"],
            source_sha256=result["source_sha256"],
            input_manifest_sha256=PIN,
            publication_authorized=False,
            artifacts=[dict(path=p.name, sha256=sha256(p)) for p in sorted(output.iterdir())],
        ),
    )
    (ROOT / "docs/results/COMPANY_MODEL_RESULTS.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            dict(
                output=str(output),
                manifest_sha256=sha256(output / "manifest.json"),
                cases=result["case_status_counts"],
                prediction_rows=prediction_count,
            )
        )
    )


if __name__ == "__main__":
    run()
