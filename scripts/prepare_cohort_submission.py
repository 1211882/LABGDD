"""Reconcile a pinned exploratory cohort export; no provider access or publication."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

import numpy as np

from labgdd.adapters.bronze import sha256
from labgdd.config import load_settings
from labgdd.delivery_config import load_delivery_scope
from scripts.delivery_sprint import dump

ROOT = Path(__file__).resolve().parents[1]


def records(path: Path) -> Any:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def verify_predictions(rows: Any, reference: list[dict[str, Any]]) -> int:
    groups: dict[tuple[str, int, str, str], list[tuple[float, float]]] = defaultdict(list)
    count = 0
    for row in rows:
        count += 1
        origin, end = (
            datetime.fromisoformat(row["origin"]),
            datetime.fromisoformat(row["target_end"]),
        )
        if not ("2026-10-19" <= origin.date().isoformat() <= end.date().isoformat() < "2026-10-31"):
            raise ValueError("prediction_outside_validation")
        if row["strict_pit_ready"] != "False":
            raise ValueError("unverified_pit_claim")
        prediction, actual = float(row["prediction"]), float(row["actual"])
        absolute, squared = abs(prediction - actual), (prediction - actual) ** 2
        for key, value in (("absolute_error", absolute), ("squared_error", squared)):
            if not math.isclose(float(row[key]), value, rel_tol=1e-12, abs_tol=1e-15):
                raise ValueError("prediction_error_mismatch")
        if row["paired_evaluation_eligible"] != "True":
            continue
        for kind, name in (("pooled", "ALL"), ("symbol", row["symbol"]), ("sector", row["sector"])):
            groups[(row["model"], int(row["horizon"]), kind, name)].append((absolute, squared))
    if len(groups) != len(reference):
        raise ValueError("metric_inventory_mismatch")
    for row in reference:
        values = groups[(row["model"], row["horizon"], row["population_kind"], row["population"])]
        if len(values) != row["samples"]:
            raise ValueError("paired_sample_count_mismatch")
        for field, measured in (
            ("MAE", math.fsum(v[0] for v in values) / len(values)),
            ("RMSE", math.sqrt(math.fsum(v[1] for v in values) / len(values))),
        ):
            if not math.isclose(measured, row[field], rel_tol=1e-12, abs_tol=1e-15):
                raise ValueError("grouped_metric_mismatch")
    return count


def write_dax_expectations(output: Path, result: dict[str, Any]) -> None:
    expected: list[dict[str, Any]] = []

    def add(
        measure: str,
        value: Any,
        *,
        symbol: str = "ALL",
        sector: str = "ALL",
        horizon: Any = "MULTIPLE",
        model: str = "MULTIPLE",
        context: str = "cohort",
    ) -> None:
        expected.append(
            dict(
                measure=measure,
                symbol=symbol,
                sector=sector,
                horizon=horizon,
                model=model,
                context=context,
                expected=value,
            )
        )

    observed = result["real_bars"]
    scheduled = sum(r["expected"] for r in result["companies"].values())
    for measure, value in (
        ("Observed Minutes", observed),
        ("Expected Minutes", scheduled),
        ("Expected Research Minutes", scheduled),
        ("Coverage Fraction", observed / scheduled),
        ("Missing Minutes", scheduled - observed),
        ("Real Bars", observed),
        ("Strict PIT Candidates", 0),
        ("New Delivery Authorities Global", 0),
        ("Financially Complete Candidates", result["financially_complete_features"]),
        ("Prediction Rows", result["prediction_rows"]),
        (
            "Eligible Sector Windows",
            sum(r.get("eligible", 0) for r in result["sector_windows"].values()),
        ),
    ):
        add(measure, value)
    for name, measure in (
        ("returns", "Eligible Returns"),
        ("rolling", "Eligible Rolling Rows"),
        ("fixed", "Eligible Fixed Rows"),
    ):
        add(measure, result["measurements"][name]["eligible"])
    for measure in ("Sector Portfolio RV", "Sector HHI", "Sector Effective Breadth"):
        add(measure, "BLANK")
    for symbol, row in result["companies"].items():
        for measure, value in (
            ("Observed Minutes", row["observed"]),
            ("Expected Minutes", row["expected"]),
            ("Missing Minutes", row["missing"]),
            ("Real Bars", row["observed"]),
        ):
            add(measure, value, symbol=symbol)
    for sector, row in result["sectors"].items():
        for measure, value in (
            ("Observed Minutes", row["observed"]),
            ("Expected Minutes", row["expected"]),
            ("Missing Minutes", row["missing"]),
        ):
            add(measure, value, sector=sector)
    for day, row in result["coverage_by_session"].items():
        add("Observed Minutes", row["observed"], context="session_id=" + day)
        add("Expected Minutes", row["expected"], context="session_id=" + day)
    lookup = {
        (r["population_kind"], r["population"], r["model"], r["horizon"]): r
        for r in result["metrics"]
    }
    for kind, names, horizons, models in (
        ("pooled", ["ALL"], [5, 15, 30, 60], ["persistence", "training_mean", "intraday_har_ols"]),
        ("symbol", sorted(result["companies"]), [5], ["persistence"]),
        (
            "sector",
            sorted(result["sectors"]),
            [5, 15, 30, 60],
            ["persistence", "training_mean", "intraday_har_ols"],
        ),
    ):
        for name in names:
            for h in horizons:
                for model in models:
                    row = lookup.get((kind, name, model, h))
                    for field, measure in (
                        ("MAE", "Paired MAE"),
                        ("RMSE", "Paired RMSE"),
                        ("samples", "Paired Samples"),
                    ):
                        add(
                            measure,
                            row[field] if row is not None else "BLANK",
                            symbol=name if kind == "symbol" else "ALL",
                            sector=name if kind == "sector" else "ALL",
                            horizon=h,
                            model=model,
                        )
    for sample in result["sector_sample_windows"]:
        for field, measure in (
            ("portfolio_realized_volatility", "Sector Portfolio RV"),
            ("volatility_concentration_hhi", "Sector HHI"),
            ("volatility_effective_breadth", "Sector Effective Breadth"),
        ):
            add(
                measure,
                "BLANK" if sample[field] == "NULL" else sample[field],
                sector=sample["sector"],
                horizon=sample["horizon"],
                context="output_identity_sha256=" + sample["output_identity_sha256"],
            )
    from labgdd.processing.cohort_delivery import export_table

    export_table(output / "dax_expected.csv", expected)


def write_report(output: Path, result: dict[str, Any]) -> None:
    from labgdd.processing.cohort_delivery import export_table

    def table(headers: list[str], rows: list[list[object]]) -> str:
        return "\n".join(
            [
                "| " + " | ".join(headers) + " |",
                "| " + " | ".join(["---"] * len(headers)) + " |",
                *["| " + " | ".join(map(str, row)) + " |" for row in rows],
            ]
        )

    mapping = {
        symbol: sector
        for sector, symbols in load_settings(ROOT / "config/project.toml").universe.items()
        for symbol in symbols
    }
    coverage = [
        dict(symbol=symbol, sector=mapping[symbol], **counts)
        for symbol, counts in sorted(result["companies"].items())
    ]
    pooled = [r for r in result["metrics"] if r["population_kind"] == "pooled"]
    sector = [
        dict(sector=name, rows=counts["rows"], eligible=counts.get("eligible", 0))
        for name, counts in result["sector_windows"].items()
    ]
    export_table(output / "report_coverage.csv", coverage)
    export_table(output / "report_metrics.csv", pooled)
    export_table(output / "report_sector.csv", sector)
    company_table = table(
        ["Company", "Sector", "Expected", "Observed", "Missing"],
        [[r["symbol"], r["sector"], r["expected"], r["observed"], r["missing"]] for r in coverage],
    )
    sector_table = table(
        ["Sector", "Windows", "Eligible"],
        [[r["sector"], r["rows"], r.get("eligible", 0)] for r in sector],
    )
    metric_table = table(
        ["Model", "H", "Paired samples", "MAE", "RMSE"],
        [
            [
                r["model"],
                r["horizon"],
                r["samples"],
                format(r["MAE"], ".8g"),
                format(r["RMSE"], ".8g"),
            ]
            for r in pooled
        ],
    )
    text = f"""# LABGDD V2: Full Research-Cohort Academic Delivery

December 2026. Exploratory retrospective evidence; not an approved financial publication.

## Abstract

The configured research cohort contains {len(result["companies"])} companies in
{len(result["sectors"])} project-defined sectors. The September/October study contains
{result["real_bars"]:,} canonical IEX minute bars across 42 XNYS sessions. Independently
generated coverage retains missing minutes rather than imputing prices. Native Spark Silver and
individual measurements feed complete-population sector arithmetic and three retrospective
forecasting baselines. This report documents measured engineering and diagnostic results,
without claims of emergence, causal effects, consolidated-market coverage or strict
point-in-time validity.

## Research design and architecture

The modular Python monolith separates configuration, adapters, immutable Bronze, native Spark
canonical Silver, individual measurements, governed publication interfaces and exploratory
reporting. Existing AAPL/MSFT captures were reused, while the other 28 symbols were acquired
under exact separate authorization. Raw provider responses and invalid-observation handling
remain available in private immutable evidence. Inputs are explicitly pinned, with no
latest-directory discovery. The native financial engines and accepted v2.0.0 definitions were
reused. Completed exploratory output does not become an approved publication.

The declared six-sector classification comes from config/project.toml. It is not independently
verified historical listing or sector evidence. Study dates exclude September 14 and all
November holdout dates. Original bar-availability and correction finality are unknown.

## Acquisition and independent coverage

Each configured company has 16,380 scheduled minutes in this study. Missingness is evaluated per
company/session on the XNYS UTC calendar, independently of observed bars. IEX absence is
venue-specific and does not prove exchange-wide absence. No missing price or return was filled
with zero.

{company_table}

## Financial definitions and complete-sector eligibility

Individual close-to-close log returns are log(P_t/P_previous), within a symbol and session.
Fixed-window realized variance is the sum of squared returns; realized volatility is its square
root. Rolling volatility uses the accepted sample standard deviation over H valid consecutive
returns for H in 5, 15, 30 and 60 minutes.

The exact rebalanced equal-weight portfolio log return is log(sum(exp(r_i))/N), implemented by
the numerically stable equivalent log1p(mean(expm1(r_i))). It is distinct from the
mean-log-return proxy. All five declared members are required for an eligible sector window.
Pairwise correlation needs each complete pair history with nonconstant vectors; undefined metric
states remain separate. HHI uses realized-variance shares with the full-population denominator;
effective breadth is (1-HHI)/(1-1/N). Unverified historical applicability cannot satisfy strict
historical mode.

{sector_table}

The eligible counts above refer to declared-research eligibility only. Missing constituent
histories keep financial outputs null; observed existence, financial completeness and historical
applicability are separate states. This is not a sector-forecasting, calibration or emergence
experiment.

## Retrospective machine-learning methodology

Twelve accepted features use symbol/session-local history with four HAR lag inputs. Models are
persistence, a training-only mean and HAR-type OLS. Training ends before October 17; validation
is October 19-30. Targets must finish within their assigned session and chronological split.
Means/scales and model coefficients use training rows only. Evaluation uses the intersection of
valid predictions from the models at each horizon. Pooled MAE and RMSE are computed from
underlying paired errors, not averages of per-company RMSE. Sector-grouped errors describe
individual forecasts grouped by declared sector; they are not sector portfolio predictions.

{metric_table}

The feature export contains {result["feature_rows"]:,} candidate rows, including
{result["financially_complete_features"]:,} financially complete retrospective candidates.
Prediction export contains {result["prediction_rows"]:,} model rows. Original information
availability is unknown: strict point-in-time eligibility is zero. No November holdout labels
were accessed. These diagnostics are not final-test performance, independent economic
significance or investment advice.

## Validation and reproducibility

This report was generated only after artifact checksums, independent coverage arithmetic,
eligible-sector population checks, prediction error/pooled-symbol-sector metric reconciliation,
feature availability flags and holdout exclusions passed. Native Spark/reference parity is
checked separately and recorded in the handoff. No result is inferred from implementation
completion alone.

Selected export manifest: {result["export_manifest"]}

SHA-256: {result["export_manifest_sha256"]}

Run python -m scripts.prepare_cohort_submission --manifest <exact-export-manifest> --sha256
<verified-hash>, then the reviewed rendering script. Use the existing native Power BI builder
with the same pinned export. Private raw data and execution evidence remain outside Git and are
not licensed for redistribution.

## Power BI and delivery governance

The native model uses company, sector, date, horizon and model dimensions. Relationships use the
declared mapping and one-direction filtering. Provider coverage denominators include requested
minutes, while research expectations are separately exposed. Financial sector measures are BLANK
when ineligible or when multiple window identities are aggregated. Native refresh, DAX
reconciliation and any PBIX reopening must be verified separately; report generation does not
establish those stages.

## Limitations and conclusion

The study is a bounded venue-specific September/October sample with project-defined,
historically unverified membership. Sparse observations reduce long-horizon and
complete-population eligibility unevenly by sector. No imputation, protected holdout scoring,
threshold calibration, emergence detection, new authoritative sector publication or real-time
performance claim is made. The evidence supports reproducible engineering and retrospective
diagnostics within those limits.

## References

Financial measurement specification v2.0.0: docs/architecture/MEASUREMENTS.md.

Data/temporal contracts: docs/architecture/DATA_CONTRACTS.md.

Configured cohort delivery: docs/architecture/COHORT_DELIVERY.md.

Alpaca Market Data plans: https://docs.alpaca.markets/us/docs/about-market-data-api (verified
December 8, 2026).
"""
    (output / "COHORT_ACADEMIC_REPORT.md").write_bytes(text.encode("utf-8"))


def audit(manifest: Path, pin: str) -> Path:
    manifest = manifest.resolve()
    if not manifest.is_relative_to(ROOT / "data/exploratory") or sha256(manifest) != pin:
        raise ValueError("pinned_owned_export_required")
    document = json.loads(manifest.read_text(encoding="utf-8"))
    if document["status"] != "complete" or document["publication_authorized"] is not False:
        raise ValueError("complete_exploratory_export_required")
    root = manifest.parent
    listed = set()
    for item in document["artifacts"]:
        path = (root / item["path"]).resolve()
        if not path.is_relative_to(root) or path in listed or sha256(path) != item["sha256"]:
            raise ValueError("export_artifact_mismatch")
        listed.add(path)
    scope = load_delivery_scope(
        ROOT / "config/delivery_universe.toml", load_settings(ROOT / "config/project.toml")
    )
    companies: dict[str, dict[str, Any]] = {}
    sectors: dict[str, dict[str, Any]] = {}
    sessions: set[tuple[str, str]] = set()
    by_session: dict[str, Counter[str]] = defaultdict(Counter)
    for row in records(root / "coverage.csv"):
        key = (row["symbol"], row["session_id"])
        if key in sessions or row["sector"] != scope.classification[row["symbol"]]:
            raise ValueError("coverage_identity_mismatch")
        sessions.add(key)
        if row["acquisition_scope"] != "True":
            raise ValueError("full_cohort_acquisition_incomplete")
        counts = {
            "expected": int(row["expected_minutes"]),
            "observed": int(row["observed_minutes"]),
            "missing": int(row["missing_minutes"]),
        }
        by_session[row["session_id"]].update(counts)
        if counts["observed"] + counts["missing"] != counts["expected"]:
            raise ValueError("coverage_arithmetic_mismatch")
        for group, key_name in ((companies, row["symbol"]), (sectors, row["sector"])):
            target = group.setdefault(key_name, {"expected": 0, "observed": 0, "missing": 0})
            for k, v in counts.items():
                target[k] += v
    expected = {(s, day.label) for s in scope.symbols for day in scope.calendar.sessions}
    if sessions != expected or set(companies) != set(scope.symbols):
        raise ValueError("independent_expected_series_mismatch")
    totals = {}
    for name in ("returns", "rolling", "fixed"):
        total, eligible = 0, 0
        reasons: Counter[str] = Counter()
        eligible_by_symbol: Counter[str] = Counter()
        for row in records(root / f"{name}.csv"):
            total += 1
            eligible += row["eligible"] == "True"
            eligible_by_symbol[row["symbol"]] += row["eligible"] == "True"
            reasons[row["reason"]] += 1
        totals[name] = {
            "rows": total,
            "eligible": eligible,
            "reasons": dict(reasons),
            "eligible_by_symbol": dict(eligible_by_symbol),
        }
    sector_counts: dict[str, Counter[str]] = defaultdict(Counter)
    reason_counts: Counter[str] = Counter()
    sector_samples: dict[tuple[str, str, str], dict[str, Any]] = {}
    for row in records(root / "sector_windows.csv"):
        counts = sector_counts[row["sector"]]
        counts["rows"] += 1
        sector_samples.setdefault(
            (row["sector"], row["horizon"], row["eligible"]),
            {
                k: row[k]
                for k in (
                    "sector",
                    "horizon",
                    "eligible",
                    "output_identity_sha256",
                    "portfolio_realized_volatility",
                    "volatility_concentration_hhi",
                    "volatility_effective_breadth",
                )
            },
        )
        reason_counts[row["reason"]] += 1
        if row["eligible"] == "True":
            counts["eligible"] += 1
            if int(row["expected_members"]) != 5 or int(row["financially_eligible_members"]) != 5:
                raise ValueError("incomplete_population_financial_measurement")
            if row["portfolio_realized_volatility"] == "NULL":
                raise ValueError("missing_eligible_financial_value")
        elif any(
            row[k] != "NULL"
            for k in (
                "portfolio_realized_volatility",
                "volatility_concentration_hhi",
                "volatility_effective_breadth",
            )
        ):
            raise ValueError("ineligible_financial_measurement")
    prediction_count = verify_predictions(records(root / "predictions.csv"), document["metrics"])
    features, financially_complete = 0, 0
    train_x: dict[int, list[list[float]]] = defaultdict(list)
    train_y: dict[int, list[float]] = defaultdict(list)
    validation_counts: Counter[int] = Counter()
    training_days: dict[int, set[str]] = defaultdict(set)
    for row in records(root / "feature_candidates.csv"):
        features += 1
        origin = datetime.fromisoformat(row["origin"])
        end = datetime.fromisoformat(row["target_end"])
        horizon = int(row["horizon"])
        expected_id = hashlib.sha256(
            f"retrospective-v1|{row['symbol']}|{row['session_id']}|{origin.isoformat()}|{horizon}".encode()
        ).hexdigest()
        if row["sample_id"] != expected_id or row["sector"] != scope.classification[row["symbol"]]:
            raise ValueError("feature_identity_or_membership_mismatch")
        if (
            row["strict_pit_eligible"] != "False"
            or row["feature_available_at"] != "NULL"
            or row["target_available_at"] != "NULL"
        ):
            raise ValueError("original_availability_claim")
        if row["session_id"] >= "2026-11-01":
            raise ValueError("holdout_access")
        if row["retrospective_eligible"] == "True":
            financially_complete += 1
            if (
                end > datetime.fromisoformat(row["session_close"])
                or datetime.fromisoformat(row["feature_window_end"]) > origin
                or datetime.fromisoformat(row["target_start"]) <= origin
            ):
                raise ValueError("session_or_horizon_leakage")
            if scope.train_start <= origin < scope.train_end and end <= scope.train_end:
                train_x[horizon].append([float(row[f"lag_rv_{lag}"]) for lag in (5, 15, 30, 60)])
                train_y[horizon].append(float(row["target"]))
                training_days[horizon].add(row["session_id"])
            if (
                scope.validation_start <= origin < scope.validation_end
                and end <= scope.validation_end
            ):
                validation_counts[horizon] += 1
            if row["history_complete"] != "True" or row["target_eligible"] != "True":
                raise ValueError("feature_target_eligibility_mismatch")
    for model in records(root / "model_status.csv"):
        h = int(model["horizon"])
        if (
            int(model["train_rows"]) != len(train_y[h])
            or int(model["validation_rows"]) != validation_counts[h]
            or int(model["training_sessions"]) != len(training_days[h])
        ):
            raise ValueError("chronological_model_population_mismatch")
        if model["status"] != "COMPLETE":
            continue
        x = np.asarray(train_x[h], dtype=float)
        for measured, stored in (
            (x.mean(axis=0).tolist(), json.loads(model["means"])),
            (x.std(axis=0).tolist(), json.loads(model["scales"])),
        ):
            if not all(
                math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-12)
                for a, b in zip(measured, stored, strict=True)
            ):
                raise ValueError("training_only_preprocessing_mismatch")
        if not math.isclose(
            math.fsum(train_y[h]) / len(train_y[h]),
            float(model["training_mean"]),
            rel_tol=1e-12,
            abs_tol=1e-15,
        ):
            raise ValueError("training_only_target_mean_mismatch")
    result = dict(
        status="verified",
        training_only_preprocessing_verified=True,
        horizon_session_leakage_checks=True,
        export_manifest=str(manifest),
        export_manifest_sha256=pin,
        coverage_by_session={k: dict(v) for k, v in sorted(by_session.items())},
        sector_sample_windows=list(sector_samples.values()),
        companies=companies,
        sectors=sectors,
        measurements=totals,
        sector_windows={k: dict(v) for k, v in sorted(sector_counts.items())},
        sector_reasons=dict(reason_counts),
        prediction_rows=prediction_count,
        feature_rows=features,
        financially_complete_features=financially_complete,
        metrics=document["metrics"],
        real_bars=sum(c["observed"] for c in companies.values()),
        research_membership="declared_unverified",
        strict_pit_eligible=0,
        final_holdout_accessed=False,
        publication_authorized=False,
    )
    output = ROOT / "data/submission" / f"cohort={uuid4()}"
    output.mkdir(parents=True, exist_ok=False)
    dump(output / "audit.json", result)
    write_report(output, result)
    write_dax_expectations(output, result)
    print(
        json.dumps(
            {
                "output": str(output),
                "audit_sha256": sha256(output / "audit.json"),
                "bars": result["real_bars"],
            }
        )
    )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    audit(args.manifest, args.sha256)


if __name__ == "__main__":
    main()
