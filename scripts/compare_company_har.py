"""Compare immutable stored pooled/company HAR forecasts on exact shared identities."""

from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean
from typing import Any
from uuid import uuid4

from labgdd.adapters.bronze import sha256
from scripts.build_ml_defense import EXPORT, PIN, ROOT
from scripts.ml_improvement_sprint import dump
from scripts.strengthen_science import HORIZONS, MODELS, read_csv

COMPANY = ROOT / "data/submission/company-models=14178012-838c-4139-b82c-e0a4c6b4b0d0"
COMPANY_PIN = "fa1c4ccffb91086b31d8743f2b9add7a18fa75a334076d77ac237176d90823f4"
HAR = "intraday_har_ols"


@dataclass(frozen=True)
class Forecast:
    sample: str
    symbol: str
    sector: str
    session: str
    horizon: int
    origin: datetime
    target_end: datetime
    actual: float
    prediction: float
    eligible: bool
    source: str


def index_har(
    rows: list[dict[str, str]], source: str, classification: dict[str, str]
) -> dict[str, Forecast]:
    result = {}
    for row in rows:
        if row["model"] not in MODELS:
            raise ValueError("unsupported_model")
        if row["model"] != HAR:
            continue
        symbol, horizon = row["symbol"], int(row["horizon"])
        origin, end = (datetime.fromisoformat(row[k]) for k in ("origin", "target_end"))
        if (
            symbol not in classification
            or classification[symbol] != row["sector"]
            or horizon not in HORIZONS
            or row["paired_evaluation_eligible"] not in {"True", "False"}
            or row["strict_pit_ready"] != "False"
            or row["mode"] != "retrospective_development_only"
            or origin.utcoffset() != timedelta(0)
            or end.utcoffset() != timedelta(0)
            or row["session_id"] != origin.date().isoformat()
            or not "2026-10-19" <= row["session_id"] <= "2026-10-30"
            or end - origin != timedelta(minutes=horizon)
            or end.date() != origin.date()
        ):
            raise ValueError("invalid_prediction_scope_or_time")
        identity = f"retrospective-v1|{symbol}|{row['session_id']}|{origin.isoformat()}|{horizon}"
        if hashlib.sha256(identity.encode()).hexdigest() != row["sample_id"]:
            raise ValueError("inconsistent_sample_identity")
        if row["sample_id"] in result:
            raise ValueError("duplicate_har_forecast")
        actual, value = float(row["actual"]), float(row["prediction"])
        if not all(math.isfinite(x) and x >= 0 for x in (actual, value)):
            raise ValueError("invalid_forecast_value")
        for field, measured in (
            ("absolute_error", abs(value - actual)),
            ("squared_error", (value - actual) ** 2),
        ):
            if not math.isclose(float(row[field]), measured, rel_tol=1e-12, abs_tol=1e-15):
                raise ValueError("stored_forecast_loss_mismatch")
        result[row["sample_id"]] = Forecast(
            row["sample_id"],
            symbol,
            row["sector"],
            row["session_id"],
            horizon,
            origin,
            end,
            actual,
            value,
            row["paired_evaluation_eligible"] == "True",
            source,
        )
    return result


def shared_pairs(
    pooled: dict[str, Forecast], individual: dict[str, Forecast]
) -> list[tuple[Forecast, Forecast]]:
    if {r.source for r in [*pooled.values(), *individual.values()]} - {PIN}:
        raise ValueError("comparison_source_identity_mismatch")
    pairs = []
    for sample in sorted(pooled.keys() & individual.keys()):
        left, right = pooled[sample], individual[sample]
        if (
            left.symbol,
            left.sector,
            left.session,
            left.horizon,
            left.origin,
            left.target_end,
            left.actual,
            left.source,
        ) != (
            right.symbol,
            right.sector,
            right.session,
            right.horizon,
            right.origin,
            right.target_end,
            right.actual,
            right.source,
        ):
            raise ValueError("inconsistent_shared_forecast")
        if left.eligible and right.eligible:
            pairs.append((left, right))
    return pairs


def metrics(rows: list[Forecast]) -> dict[str, Any]:
    if not rows:
        return dict(n=0, MAE=None, RMSE=None)
    errors = [r.prediction - r.actual for r in rows]
    return dict(
        n=len(rows),
        MAE=math.fsum(abs(e) for e in errors) / len(errors),
        RMSE=math.sqrt(math.fsum(e * e for e in errors) / len(errors)),
    )


def paired_metrics(pairs: list[tuple[Forecast, Forecast]]) -> dict[str, Any]:
    pooled, individual = metrics([a for a, _ in pairs]), metrics([b for _, b in pairs])
    result = dict(n=len(pairs), pooled=pooled, individual=individual)
    result["MAE_improvement_pct"] = (
        100 * (pooled["MAE"] - individual["MAE"]) / pooled["MAE"]
        if pairs and pooled["MAE"] > 0
        else None
    )
    for name in ("MAE", "RMSE"):
        result["winner_" + name] = (
            (
                "individual"
                if individual[name] < pooled[name]
                else "pooled"
                if individual[name] > pooled[name]
                else "tie"
            )
            if pairs
            else None
        )
    return result


def compare_cases(
    pooled: dict[str, Forecast],
    individual: dict[str, Forecast],
    cases: list[dict[str, Any]],
    coverage: dict[str, float],
) -> dict[str, Any]:
    pairs = shared_pairs(pooled, individual)
    groups: dict[tuple[str, int], list[tuple[Forecast, Forecast]]] = defaultdict(list)
    for left, right in pairs:
        groups[left.symbol, left.horizon].append((left, right))
    summaries = []
    if len({(c["symbol"], c["horizon"]) for c in cases}) != len(cases):
        raise ValueError("duplicate_company_case")
    for case in cases:
        key = case["symbol"], case["horizon"]
        own = next(m for m in case["models"] if m["model"] == HAR)
        selected = groups[key]
        if selected and case["status"] != "COMPLETE":
            raise ValueError("blocked_company_has_eligible_forecasts")
        p = {sid for sid, r in pooled.items() if (r.symbol, r.horizon) == key and r.eligible}
        i = {sid for sid, r in individual.items() if (r.symbol, r.horizon) == key and r.eligible}
        if own["n"] != len(i):
            raise ValueError("individual_summary_population_mismatch")
        summaries.append(
            dict(
                symbol=key[0],
                sector=case["sector"],
                horizon=key[1],
                status="MATCHED" if selected else "BLOCKED",
                reasons=(list(case["reasons"]) or ["no_shared_eligible_samples"])
                if not selected
                else [],
                train_rows=own["train_rows"],
                training_sessions=own["training_sessions"],
                coverage_ratio=coverage[key[0]],
                pooled_eligible=len(p),
                individual_eligible=len(i),
                pooled_only=len(p - i),
                individual_only=len(i - p),
                comparison_coverage_pct=100 * len(selected) / len(p) if p else None,
                **paired_metrics(selected),
            )
        )
    if set(groups) - {(c["symbol"], c["horizon"]) for c in cases}:
        raise ValueError("forecast_outside_case_inventory")
    aggregates = []
    for h in HORIZONS:
        for kind, label, predicate in (
            ("all", "ALL", lambda c: True),
            ("training_support", "under1000", lambda c: c["train_rows"] < 1000),
            ("training_support", "atleast1000", lambda c: c["train_rows"] >= 1000),
            ("raw_coverage", "under90pct", lambda c: c["coverage_ratio"] < 0.9),
            ("raw_coverage", "atleast90pct", lambda c: c["coverage_ratio"] >= 0.9),
        ):
            current = [c for c in summaries if c["horizon"] == h and c["n"] and predicate(c)]
            group_pairs = [pair for c in current for pair in groups[c["symbol"], h]]
            aggregates.append(
                dict(
                    horizon=h,
                    kind=kind,
                    population=label,
                    companies=len(current),
                    individual_MAE_wins=sum(c["winner_MAE"] == "individual" for c in current),
                    pooled_MAE_wins=sum(c["winner_MAE"] == "pooled" for c in current),
                    individual_RMSE_wins=sum(c["winner_RMSE"] == "individual" for c in current),
                    pooled_RMSE_wins=sum(c["winner_RMSE"] == "pooled" for c in current),
                    ties=sum(c["winner_MAE"] == "tie" for c in current),
                    equal_company_pooled_MAE=mean(c["pooled"]["MAE"] for c in current)
                    if current
                    else None,
                    equal_company_individual_MAE=mean(c["individual"]["MAE"] for c in current)
                    if current
                    else None,
                    **paired_metrics(group_pairs),
                )
            )
    company_wins = []
    for symbol in sorted({c["symbol"] for c in summaries}):
        current = [c for c in summaries if c["symbol"] == symbol]
        counts = dict(
            symbol=symbol,
            matched_cases=sum(bool(c["n"]) for c in current),
            blocked_cases=sum(not c["n"] for c in current),
        )
        for metric in ("MAE", "RMSE"):
            for winner in ("individual", "pooled", "tie"):
                counts[metric + "_" + winner] = sum(
                    c["winner_" + metric] == winner for c in current
                )
        company_wins.append(counts)
    return dict(
        cases=summaries,
        aggregates=aggregates,
        company_win_counts=company_wins,
        shared_samples=len(pairs),
    )


def verified_manifest(root: Path, expected: str) -> dict[str, Any]:
    if sha256(root / "manifest.json") != expected:
        raise ValueError("immutable_manifest_changed")
    result: dict[str, Any] = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    seen = set()
    for artifact in result["artifacts"]:
        path = (root / artifact["path"]).resolve()
        if not path.is_relative_to(root) or path in seen or sha256(path) != artifact["sha256"]:
            raise ValueError("immutable_artifact_changed")
        seen.add(path)
    return result


def run() -> None:
    export = verified_manifest(EXPORT, PIN)
    verified_manifest(COMPANY, COMPANY_PIN)
    company = json.loads((COMPANY / "results.json").read_text(encoding="utf-8"))
    if (
        company["input_manifest_sha256"] != PIN
        or company["configuration_sha256"] != export["configuration_sha256"]
        or company["publication_authorized"] is not False
        or company["final_holdout_accessed"] is not False
        or company["strict_pit_ready"] is not False
        or company != json.loads((ROOT / "docs/results/COMPANY_MODEL_RESULTS.json").read_text())
    ):
        raise ValueError("company_source_or_governance_mismatch")
    # The manifest's classification field is a policy label, not a symbol mapping.
    # Use the hash-verified dimension from that same immutable export.
    dimension = read_csv(EXPORT / "dim_symbol.csv")
    classification = {r["symbol"]: r["sector"] for r in dimension}
    if len(classification) != len(dimension) or len(classification) != 30:
        raise ValueError("invalid_pinned_symbol_dimension")
    original_rows = read_csv(EXPORT / "predictions.csv")
    individual_rows = read_csv(COMPANY / "predictions.private.csv")
    ids = {
        (c["symbol"], c["horizon"]): next(
            m["company_model_id"] for m in c["models"] if m["model"] == HAR
        )
        for c in company["cases"]
    }
    for row in individual_rows:
        if (
            row["model"] == HAR
            and row["company_model_id"] != ids[row["symbol"], int(row["horizon"])]
        ):
            raise ValueError("company_model_identity_mismatch")
    pooled = index_har(original_rows, PIN, classification)
    individual = index_har(individual_rows, PIN, classification)
    # Bind every stored forecast to the original, hash-verified feature/target row.
    found = set()
    with (EXPORT / "feature_candidates.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["sample_id"] not in pooled and row["sample_id"] not in individual:
                continue
            if row["sample_id"] in found:
                raise ValueError("duplicate_feature_reference")
            found.add(row["sample_id"])
            for prediction in (pooled.get(row["sample_id"]), individual.get(row["sample_id"])):
                if prediction is None:
                    continue
                if (
                    row["symbol"] != prediction.symbol
                    or row["sector"] != prediction.sector
                    or row["session_id"] != prediction.session
                    or int(row["horizon"]) != prediction.horizon
                    or datetime.fromisoformat(row["origin"]) != prediction.origin
                    or datetime.fromisoformat(row["target_end"]) != prediction.target_end
                    or float(row["target"]) != prediction.actual
                    or row["retrospective_eligible"] != "True"
                    or row["strict_pit_eligible"] != "False"
                    or row["history_complete"] != "True"
                    or row["target_eligible"] != "True"
                    or not prediction.target_end <= datetime.fromisoformat(row["session_close"])
                ):
                    raise ValueError("forecast_feature_target_reference_mismatch")
    if found != pooled.keys() | individual.keys():
        raise ValueError("missing_feature_reference")
    observed: dict[str, int] = defaultdict(int)
    expected: dict[str, int] = defaultdict(int)
    for row in read_csv(EXPORT / "coverage.csv"):
        observed[row["symbol"]] += int(row["observed_minutes"])
        expected[row["symbol"]] += int(row["expected_minutes"])
    comparison = compare_cases(
        pooled, individual, company["cases"], {s: observed[s] / expected[s] for s in observed}
    )
    if len(comparison["cases"]) != 120:
        raise ValueError("incomplete_comparison_inventory")
    result = dict(
        schema_version="paired-pooled-company-har-v1",
        input_manifest_sha256=PIN,
        company_manifest_sha256=COMPANY_PIN,
        source_sha256=sha256(Path(__file__)),
        split=company["split"],
        pooled_HAR_rows=len(pooled),
        individual_HAR_rows=len(individual),
        strict_pit_ready=False,
        final_holdout_accessed=False,
        models_refitted=0,
        publication_authorized=False,
        **comparison,
    )
    output = ROOT / "data/submission" / f"har-comparison={uuid4()}"
    output.mkdir(exist_ok=False)
    dump(output / "results.json", result)
    dump(
        output / "manifest.json",
        dict(
            status="complete",
            input_manifest_sha256=PIN,
            company_manifest_sha256=COMPANY_PIN,
            source_sha256=result["source_sha256"],
            publication_authorized=False,
            artifacts=[dict(path="results.json", sha256=sha256(output / "results.json"))],
        ),
    )
    result["private_evidence"] = output.relative_to(ROOT).as_posix()
    result["comparison_manifest_sha256"] = sha256(output / "manifest.json")
    (ROOT / "docs/results/POOLED_VS_COMPANY_HAR.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in {"cases", "aggregates", "company_win_counts"}
            }
        )
    )


if __name__ == "__main__":
    run()
