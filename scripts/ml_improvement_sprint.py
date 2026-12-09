"""Supplementary walk-forward refits and frozen-evaluation residual diagnostics."""

from __future__ import annotations

import bisect
import csv
import hashlib
import json
import math
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from statistics import mean, median
from typing import Any
from uuid import uuid4

from labgdd.adapters.bronze import sha256
from labgdd.ml.volatility import FEATURE_NAMES
from scripts.build_ml_defense import EXPORT, PIN, ROOT
from scripts.delivery_sprint import evaluate_development
from scripts.strengthen_science import HORIZONS, MODELS, percentile, read_csv


@dataclass(frozen=True)
class Fold:
    number: int
    train: tuple[str, ...]
    validation: tuple[str, ...]

    @property
    def identity(self) -> str:
        value = {"policy": "expanding20-block5-tail-v1", "input": PIN, **asdict(self)}
        return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def define_folds(sessions: list[str]) -> list[Fold]:
    if sessions != sorted(set(sessions)) or any(
        not "2026-09-01" <= d <= "2026-10-30" for d in sessions
    ):
        raise ValueError("invalid_study_sessions")
    folds: list[Fold] = []
    start = 20
    while len(sessions) - start >= 5:
        end = len(sessions) if len(sessions) - start < 10 else start + 5
        folds.append(Fold(len(folds) + 1, tuple(sessions[:start]), tuple(sessions[start:end])))
        start = end
    return folds


def validate_feature(row: dict[str, Any]) -> None:
    origin, end = row["origin"], row["target_end"]
    if (
        origin.utcoffset() != timedelta(0)
        or end.utcoffset() != timedelta(0)
        or not "2026-09-01" <= row["session_id"] <= "2026-10-30"
        or origin.date().isoformat() != row["session_id"]
        or row["horizon"] not in HORIZONS
        or not row["feature_window_start"] < row["feature_window_end"] <= origin
        or not origin < row["target_start"] <= end <= row["session_close"]
        or end - origin != timedelta(minutes=row["horizon"])
        or row["strict_pit_eligible"] != "False"
        or row["feature_available_at"] != "NULL"
        or row["target_available_at"] != "NULL"
        or row["history_complete"] != "True"
        or row["target_eligible"] != "True"
        or not row["retrospective_eligible"]
        or not 0 <= row["session_fraction"] <= 1
        or not math.isfinite(row["target"])
        or row["target"] < 0
        or any(not math.isfinite(row[k]) for k in FEATURE_NAMES)
    ):
        raise ValueError("invalid_or_leaking_feature")


def load_features(horizon: int) -> list[dict[str, Any]]:
    result = []
    with (EXPORT / "feature_candidates.csv").open(encoding="utf-8-sig", newline="") as stream:
        for original in csv.DictReader(stream):
            if not "2026-09-01" <= original["session_id"] <= "2026-10-30":
                raise ValueError("holdout_isolated")
            if int(original["horizon"]) != horizon or original["retrospective_eligible"] != "True":
                continue
            row: dict[str, Any] = dict(original)
            row["horizon"] = horizon
            row["retrospective_eligible"] = True
            row["target"] = float(original["target"])
            for name in FEATURE_NAMES:
                row[name] = float(original[name])
            for name in (
                "origin",
                "target_start",
                "target_end",
                "session_close",
                "feature_window_start",
                "feature_window_end",
            ):
                row[name] = datetime.fromisoformat(original[name])
            validate_feature(row)
            result.append(row)
    ids = [r["sample_id"] for r in result]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate_feature_identity")
    return sorted(result, key=lambda r: (r["session_id"], r["symbol"], r["origin"], r["sample_id"]))


def fit_fold(
    rows: list[dict[str, Any]], fold: Fold, horizon: int
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    if (
        not fold.train
        or not fold.validation
        or set(fold.train) & set(fold.validation)
        or max(fold.train) >= min(fold.validation)
    ):
        raise ValueError("nonchronological_fold")
    for row in rows:
        validate_feature(row)
    chosen = sorted(
        [r for r in rows if r["session_id"] in set(fold.train + fold.validation)],
        key=lambda r: (r["session_id"], r["symbol"], r["origin"], r["sample_id"]),
    )
    boundary = datetime.fromisoformat(fold.validation[0]).replace(tzinfo=UTC)
    if any(r["target_end"] >= boundary for r in chosen if r["session_id"] in fold.train):
        raise ValueError("training_target_overlaps_validation")
    models, predictions, metrics = evaluate_development(
        chosen,
        counterfactual=True,
        train_start=datetime.fromisoformat(fold.train[0]).replace(tzinfo=UTC),
        train_end=datetime.fromisoformat(fold.train[-1]).replace(tzinfo=UTC) + timedelta(days=1),
        val_start=boundary,
        val_end=datetime.fromisoformat(fold.validation[-1]).replace(tzinfo=UTC) + timedelta(days=1),
        horizons=(horizon,),
    )
    return models, predictions, metrics


def loss_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not rows:
        return {
            "n": 0,
            "MAE": None,
            "RMSE": None,
            "bias": None,
            "median_AE": None,
            "p90_AE": None,
            "p95_AE": None,
            "p99_AE": None,
            "max_AE": None,
            "p05_signed_error": None,
            "median_signed_error": None,
            "p95_signed_error": None,
        }
    errors = [float(r["prediction"]) - float(r["actual"]) for r in rows]
    losses = [abs(e) for e in errors]
    return dict(
        n=len(rows),
        MAE=mean(losses),
        RMSE=math.sqrt(mean(e * e for e in errors)),
        bias=mean(errors),
        median_AE=median(losses),
        p90_AE=percentile(losses, 0.9),
        p95_AE=percentile(losses, 0.95),
        p99_AE=percentile(losses, 0.99),
        max_AE=max(losses),
        p05_signed_error=percentile(errors, 0.05),
        median_signed_error=median(errors),
        p95_signed_error=percentile(errors, 0.95),
    )


def summarize_fold(
    fold: Fold, horizon: int, models: list[dict[str, Any]], predictions: list[dict[str, Any]]
) -> dict[str, Any]:
    paired = [r for r in predictions if r["paired_evaluation_eligible"]]
    identities = [{r["sample_id"] for r in paired if r["model"] == model} for model in MODELS]
    if any(ids != identities[0] for ids in identities):
        raise ValueError("unpaired_fold_evaluation")
    metrics = {m: loss_metrics([r for r in paired if r["model"] == m]) for m in MODELS}
    complete = all(m["status"] == "COMPLETE" for m in models) and bool(paired)
    outside = {
        m: loss_metrics([r for r in paired if r["model"] == m and r["sector"] != "Technology"])
        for m in MODELS
    }
    groups = []
    for kind in ("symbol", "sector"):
        for name in sorted({r[kind] for r in paired}):
            for model in MODELS:
                group = [r for r in paired if r["model"] == model and r[kind] == name]
                groups.append(dict(kind=kind, population=name, model=model, **loss_metrics(group)))
    return dict(
        fold=fold.number,
        fold_id=fold.identity,
        horizon=horizon,
        training_sessions=list(fold.train),
        validation_sessions=list(fold.validation),
        status="COMPLETE" if complete else "BLOCKED",
        models=models,
        represented_companies=len({r["symbol"] for r in paired}),
        metrics=metrics,
        nontechnology=outside,
        groups=groups,
        improvement_MAE_pct={
            m: 100 * (1 - metrics[MODELS[2]]["MAE"] / metrics[m]["MAE"])
            if complete and metrics[m]["MAE"] > 0
            else None
            for m in MODELS[:2]
        },
        best_MAE=min(MODELS, key=lambda m: metrics[m]["MAE"]) if complete else None,
        best_RMSE=min(MODELS, key=lambda m: metrics[m]["RMSE"]) if complete else None,
    )


def diagnostic_analysis(
    rows: list[dict[str, Any]], predictions: list[dict[str, str]], horizon: int
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    training = [r for r in rows if r["session_id"] <= "2026-10-16"]
    lookup = {r["sample_id"]: r for r in rows}
    cuts = {
        name: [percentile([float(r[name]) for r in training], q) for q in (0.25, 0.5, 0.75)]
        for name in ("target", f"lag_rv_{horizon}", "lag_rv_60")
    }
    # H60 uses the same feature twice above; dictionary identity intentionally collapses it.
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for prediction in predictions:
        feature = lookup[prediction["sample_id"]]
        if (
            feature["session_id"] < "2026-10-19"
            or prediction["paired_evaluation_eligible"] != "True"
        ):
            raise ValueError("original_validation_scope")
        if float(prediction["actual"]) != feature["target"]:
            raise ValueError("original_target_changed")
        actual, forecast = float(prediction["actual"]), float(prediction["prediction"])
        if not math.isclose(
            abs(forecast - actual),
            float(prediction["absolute_error"]),
            rel_tol=1e-10,
            abs_tol=1e-12,
        ):
            raise ValueError("original_error_changed")
        model = prediction["model"]
        for kind, name in [
            ("overall", "ALL"),
            ("symbol", feature["symbol"]),
            ("sector", feature["sector"]),
            (
                "intraday_elapsed_minutes",
                str(bisect.bisect_right([90, 180, 270], feature["session_fraction"] * 390)),
            ),
        ]:
            groups[kind, name, model].append(prediction)
        for name, limits in cuts.items():
            groups[
                name + "_training_quartile",
                str(bisect.bisect_right(limits, float(feature[name])) + 1),
                model,
            ].append(prediction)
    summaries = [
        dict(horizon=horizon, kind=k, population=p, model=m, **loss_metrics(v))
        for (k, p, m), v in sorted(groups.items())
    ]
    high = []
    for model in MODELS:
        current = sorted(
            [p for p in predictions if p["model"] == model],
            key=lambda p: (-float(p["absolute_error"]), p["sample_id"]),
        )[:5]
        for prediction in current:
            f = lookup[prediction["sample_id"]]
            high.append(
                dict(
                    **prediction,
                    signed_error=float(prediction["prediction"]) - float(prediction["actual"]),
                    feature_window_start=f["feature_window_start"].isoformat(),
                    feature_window_end=f["feature_window_end"].isoformat(),
                    target_start=f["target_start"].isoformat(),
                    features={k: f[k] for k in FEATURE_NAMES},
                    provenance=dict(
                        export_manifest_sha256=PIN,
                        feature_file="feature_candidates.csv",
                        prediction_file="predictions.csv",
                        model_file="model_status.csv",
                        key=[prediction["sample_id"], model],
                    ),
                )
            )
    return dict(
        horizon=horizon,
        training_cutoff="2026-10-17T00:00:00+00:00",
        training_rows=len(training),
        quartile_cuts=cuts,
        groups=summaries,
        interpretation="target regimes are ex-post outcomes, not forecast-time features",
    ), high


def dump(path: Path, value: Any) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, default=str, allow_nan=False)
        stream.write("\n")


def run() -> None:
    if sha256(EXPORT / "manifest.json") != PIN:
        raise ValueError("pinned_export_changed")
    manifest = json.loads((EXPORT / "manifest.json").read_text(encoding="utf-8"))
    for artifact in manifest["artifacts"]:
        path = (EXPORT / artifact["path"]).resolve()
        if not path.is_relative_to(EXPORT) or sha256(path) != artifact["sha256"]:
            raise ValueError("input_artifact_changed")
    sessions = [r["session_id"] for r in read_csv(EXPORT / "dim_date.csv")]
    folds = define_folds(sessions)
    if len(sessions) != 42 or len(folds) != 4:
        raise ValueError("unexpected_supported_fold_inventory")
    output = ROOT / "data/submission" / f"ml-sprint={uuid4()}"
    output.mkdir()
    summaries, diagnostics, high = [], [], []
    original = read_csv(EXPORT / "predictions.csv")
    if len(original) != 227829:
        raise ValueError("original_predictions_changed")
    for horizon in HORIZONS:
        features = load_features(horizon)
        diagnostic, points = diagnostic_analysis(
            features, [r for r in original if int(r["horizon"]) == horizon], horizon
        )
        diagnostics.append(diagnostic)
        high.extend(points)
        for fold in folds:
            models, predictions, _ = fit_fold(features, fold, horizon)
            summary = summarize_fold(fold, horizon, models, predictions)
            dump(output / f"fold={fold.number}-H={horizon}-parameters.json", summary)
            if predictions:
                path = output / f"fold={fold.number}-H={horizon}-predictions.csv"
                with path.open("x", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, ["fold_id", *predictions[0]])
                    writer.writeheader()
                    writer.writerows(dict(fold_id=fold.identity, **p) for p in predictions)
            summaries.append(summary)
        print(f"Completed H={horizon} with {len(features)} eligible feature rows", flush=True)
    result = dict(
        schema_version="ml-one-day-sprint-v1",
        input_manifest_sha256=PIN,
        fold_policy="expanding20-block5-tail-v1",
        folds=[dict(**asdict(f), identity=f.identity) for f in folds],
        walk_forward=summaries,
        error_diagnostics=diagnostics,
        original_evaluation_preserved=True,
        strict_pit_ready=False,
        november_accessed=False,
        ridge_status="omitted_prioritize_verified_P0_and_handoff",
        limitations=(
            "supplementary exploratory refits; original October evaluation already observed; "
            "no pristine test or significance claim"
        ),
    )
    dump(output / "results.json", result)
    dump(output / "high-error-provenance.private.json", high)
    tables = {
        "walk-forward-metrics.csv": [
            dict(fold=s["fold"], horizon=s["horizon"], model=m, **v)
            for s in summaries
            for m, v in s["metrics"].items()
        ],
        "residual-groups.csv": [r for d in diagnostics for r in d["groups"]],
    }
    for name, records in tables.items():
        with (output / name).open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    public = dict(
        result,
        walk_forward=[
            dict(
                s,
                models=[
                    {
                        k: v
                        for k, v in m.items()
                        if k not in {"coefficients", "means", "scales", "training_mean"}
                    }
                    for m in s["models"]
                ],
            )
            for s in summaries
        ],
    )
    public["private_evidence"] = output.relative_to(ROOT).as_posix()
    with (ROOT / "docs/results/ML_SPRINT_RESULTS.json").open("w", encoding="utf-8") as stream:
        json.dump(public, stream, indent=2, allow_nan=False)
        stream.write("\n")
    dump(
        output / "manifest.json",
        dict(
            status="complete",
            input_manifest_sha256=PIN,
            source_sha256=sha256(Path(__file__)),
            engine_sha256=sha256(ROOT / "scripts/delivery_sprint.py"),
            feature_contract_sha256=sha256(ROOT / "src/labgdd/ml/volatility.py"),
            ols_source_sha256=sha256(ROOT / "src/labgdd/ml/forecasting.py"),
            artifacts=[
                dict(path=p.name, sha256=sha256(p)) for p in sorted(output.iterdir()) if p.is_file()
            ],
            publication_authorized=False,
        ),
    )
    print(json.dumps(dict(output=str(output), manifest_sha256=sha256(output / "manifest.json"))))


if __name__ == "__main__":
    run()
