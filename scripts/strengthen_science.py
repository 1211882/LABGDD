"""Audit stored paired forecasts; no fitting, acquisition, or financial transformation."""

from __future__ import annotations

import csv
import json
import math
import random
import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean, median
from typing import Any
from uuid import uuid4

from labgdd.adapters.bronze import sha256
from scripts.build_ml_defense import EXPORT, PIN, ROOT

MODELS = ("persistence", "training_mean", "intraday_har_ols")
HORIZONS = (5, 15, 30, 60)
SEED = 20261209
REPLICATES = 20000


@dataclass(frozen=True)
class Case:
    sample: str
    session: str
    symbol: str
    sector: str
    horizon: int
    losses: tuple[float, float, float]


def pair_records(records: Iterable[dict[str, str]], mapping: dict[str, str]) -> list[Case]:
    grouped: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)
    for row in records:
        sid, model = row["sample_id"], row["model"]
        if not re.fullmatch(r"[a-f0-9]{64}", sid) or model not in MODELS:
            raise ValueError("unknown_prediction_identity")
        if model in grouped[sid]:
            raise ValueError("duplicate_prediction")
        if (
            row["symbol"] not in mapping
            or mapping[row["symbol"]] != row["sector"]
            or int(row["horizon"]) not in HORIZONS
            or row["paired_evaluation_eligible"] != "True"
            or row["strict_pit_ready"] != "False"
        ):
            raise ValueError("prediction_scope_or_eligibility")
        origin, end = (datetime.fromisoformat(row[k]) for k in ("origin", "target_end"))
        if (
            origin.utcoffset() != timedelta(0)
            or end.utcoffset() != timedelta(0)
            or origin.date().isoformat() != row["session_id"]
            or not "2026-10-19" <= row["session_id"] <= "2026-10-30"
            or end - origin != timedelta(minutes=int(row["horizon"]))
            or end.date() != origin.date()
        ):
            raise ValueError("prediction_temporal_scope")
        actual, forecast, loss = (float(row[k]) for k in ("actual", "prediction", "absolute_error"))
        if not all(math.isfinite(x) and x >= 0 for x in (actual, forecast, loss)):
            raise ValueError("invalid_prediction_number")
        if not math.isclose(abs(forecast - actual), loss, rel_tol=1e-10, abs_tol=1e-12):
            raise ValueError("stored_loss_mismatch")
        grouped[sid][model] = row
    cases = []
    for sid, group in sorted(grouped.items()):
        if set(group) != set(MODELS):
            raise ValueError("incomplete_model_pairing")
        first = group[MODELS[0]]
        keys = ("actual", "symbol", "sector", "session_id", "horizon", "origin", "target_end")
        if any(group[m][k] != first[k] for m in MODELS for k in keys):
            raise ValueError("contradictory_pair")
        cases.append(
            Case(
                sid,
                first["session_id"],
                first["symbol"],
                first["sector"],
                int(first["horizon"]),
                (
                    float(group[MODELS[0]]["absolute_error"]),
                    float(group[MODELS[1]]["absolute_error"]),
                    float(group[MODELS[2]]["absolute_error"]),
                ),
            )
        )
    return cases


def metric(cases: list[Case], model: int) -> dict[str, Any]:
    if not cases:
        return {"n": 0, "MAE": None, "RMSE": None}
    losses = [c.losses[model] for c in cases]
    return {"n": len(losses), "MAE": mean(losses), "RMSE": math.sqrt(mean(x * x for x in losses))}


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lo, hi = math.floor(position), math.ceil(position)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (position - lo)


def blocked_interval(differences: list[float], replicates: int = REPLICATES) -> list[float]:
    """Resample complete sessions, never individual overlapping forecast origins."""
    if len(differences) < 2 or replicates < 2 or not all(map(math.isfinite, differences)):
        raise ValueError("insufficient_or_invalid_clusters")
    generator = random.Random(SEED)
    simulated = [
        mean(generator.choices(differences, k=len(differences))) for _ in range(replicates)
    ]
    return [percentile(simulated, 0.025), percentile(simulated, 0.975)]


def analyze(cases: list[Case], sessions: list[str]) -> dict[str, Any]:
    if (
        not cases
        or len(sessions) != len(set(sessions))
        or set(sessions) != {c.session for c in cases}
    ):
        raise ValueError("evaluation_session_inventory")
    daily, comparisons, companies, sectors = [], [], [], []
    for h in HORIZONS:
        current = [c for c in cases if c.horizon == h]
        if not current:
            continue
        for day in sorted(sessions):
            group = [c for c in current if c.session == day]
            if not group:
                raise ValueError("missing_horizon_session")
            errors = {m: metric(group, i)["MAE"] for i, m in enumerate(MODELS)}
            daily.append(dict(horizon=h, session=day, n=len(group), **errors))
        for symbol in sorted({c.symbol for c in cases}):
            group = [c for c in current if c.symbol == symbol]
            for i, model in enumerate(MODELS):
                companies.append(dict(horizon=h, symbol=symbol, model=model, **metric(group, i)))
        for sector in sorted({c.sector for c in cases}):
            group = [c for c in current if c.sector == sector]
            for i, model in enumerate(MODELS):
                sectors.append(dict(horizon=h, sector=sector, model=model, **metric(group, i)))
        for baseline in MODELS[:2]:
            days = [d for d in daily if d["horizon"] == h]
            delta = [d[baseline] - d[MODELS[2]] for d in days]
            relative = [100 * (1 - d[MODELS[2]] / d[baseline]) for d in days if d[baseline] > 0]
            observations = {m: metric(current, j) for j, m in enumerate(MODELS)}
            macro = {
                m: mean(
                    c["MAE"]
                    for c in companies
                    if c["horizon"] == h and c["model"] == m and c["n"] > 0
                )
                for m in MODELS
            }
            outside = [c for c in current if c.sector != "Technology"]
            technology = [c for c in current if c.sector == "Technology"]
            contributions = {}
            for j, model in enumerate(MODELS):
                total_absolute = math.fsum(c.losses[j] for c in current)
                total_squared = math.fsum(c.losses[j] ** 2 for c in current)
                contributions[model] = dict(
                    absolute_loss_share=(
                        math.fsum(c.losses[j] for c in technology) / total_absolute
                        if total_absolute > 0
                        else None
                    ),
                    squared_loss_share=(
                        math.fsum(c.losses[j] ** 2 for c in technology) / total_squared
                        if total_squared > 0
                        else None
                    ),
                )
            comparisons.append(
                dict(
                    horizon=h,
                    baseline=baseline,
                    sessions=len(days),
                    wins=sum(x > 0 for x in delta),
                    ties=sum(x == 0 for x in delta),
                    equal_session_loss_difference=mean(delta),
                    median_session_loss_difference=median(delta),
                    median_session_improvement_pct=median(relative),
                    descriptive_session_bootstrap_95=blocked_interval(delta),
                    pooled=observations,
                    equal_company_MAE=macro,
                    represented_companies=len({c.symbol for c in current}),
                    technology_samples=sum(c.sector == "Technology" for c in current),
                    technology_contributions=contributions,
                    nontechnology={m: metric(outside, j) for j, m in enumerate(MODELS)},
                )
            )
    return dict(daily=daily, comparisons=comparisons, companies=companies, sectors=sectors)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def run() -> None:
    if sha256(EXPORT / "manifest.json") != PIN:
        raise ValueError("export_identity_changed")
    manifest = json.loads((EXPORT / "manifest.json").read_text(encoding="utf-8"))
    for artifact in manifest["artifacts"]:
        path = (EXPORT / artifact["path"]).resolve()
        if not path.is_relative_to(EXPORT) or sha256(path) != artifact["sha256"]:
            raise ValueError("export_artifact_changed")
    mapping = {r["symbol"]: r["sector"] for r in read_csv(EXPORT / "dim_symbol.csv")}
    predictions = read_csv(EXPORT / "predictions.csv")
    cases = pair_records(predictions, mapping)
    sessions = sorted({c.session for c in cases})
    expected_sessions = sorted(
        r["session_id"]
        for r in read_csv(EXPORT / "dim_date.csv")
        if r["session_id"] >= "2026-10-19"
    )
    if (
        len(predictions) != 227829
        or len(cases) != 75943
        or len(sessions) != 10
        or sessions != expected_sessions
        or {c.horizon for c in cases} != set(HORIZONS)
    ):
        raise ValueError("unexpected_cohort_population")
    result = analyze(cases, sessions)
    for row in read_csv(EXPORT / "model_comparisons.csv"):
        current = [c for c in cases if c.horizon == int(row["horizon"])]
        if row["population_kind"] == "symbol":
            current = [c for c in current if c.symbol == row["population"]]
        elif row["population_kind"] == "sector":
            current = [c for c in current if c.sector == row["population"]]
        actual = metric(current, MODELS.index(row["model"]))
        if actual["n"] != int(row["samples"]) or any(
            not math.isclose(actual[k], float(row[k]), rel_tol=1e-10, abs_tol=1e-12)
            for k in ("MAE", "RMSE")
        ):
            raise ValueError("existing_metric_reconciliation")
    windows = read_csv(EXPORT / "sector_windows.csv")
    eligibility = []
    common = {}
    for h in HORIZONS:
        populations = []
        for sector in sorted(set(mapping.values())):
            window_group = [r for r in windows if int(r["horizon"]) == h and r["sector"] == sector]
            eligible = [r for r in window_group if r["eligible"] == "True"]
            if any(int(r["expected_members"]) != 5 for r in window_group):
                raise ValueError("sector_population_changed")
            populations.append(
                {(r["session_id"], r["window_start"], r["window_end"]) for r in eligible}
            )
            eligibility.append(
                dict(sector=sector, horizon=h, n=len(eligible), candidates=len(window_group))
            )
        common[str(h)] = sorted(set.intersection(*populations))
    output = ROOT / "data/submission" / f"science={uuid4()}"
    output.mkdir()
    result.update(
        schema_version="scientific-strengthening-v1",
        export_manifest_sha256=PIN,
        script_sha256=sha256(Path(__file__)),
        sessions=sessions,
        predictions=len(predictions),
        samples=len(cases),
        excluded_companies=sorted(set(mapping) - {c.symbol for c in cases}),
        sector_eligibility=eligibility,
        common_six_sector_windows=common,
        bootstrap={
            "replicates": REPLICATES,
            "seed": SEED,
            "estimand": "equal-session mean baseline-minus-HAR absolute loss",
            "method": "whole-session replacement bootstrap, linear percentile interval",
            "limitations": (
                "ten clusters; cross-day independence/exchangeability unproven; descriptive only"
            ),
            "p_values": None,
            "significance_established": False,
        },
        models_refitted=0,
        authenticated_requests=0,
        publication_authorized=False,
    )
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    (output / "statistics.json").write_text(payload, encoding="utf-8")
    (ROOT / "docs/results/SCIENTIFIC_STRENGTHENING_RESULTS.json").write_text(
        payload, encoding="utf-8"
    )
    print(json.dumps({"output": str(output), "sha256": sha256(output / "statistics.json")}))


if __name__ == "__main__":
    run()
