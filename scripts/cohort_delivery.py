"""Configured exploratory cohort CLI; reuses existing ingestion/Spark/ML engines."""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from datetime import datetime
from pathlib import Path, PureWindowsPath
from typing import Any
from uuid import uuid4

import pyarrow.dataset as ds

from labgdd.adapters.bronze import sha256
from labgdd.adapters.silver import verify_bronze_manifest
from labgdd.config import load_settings
from labgdd.delivery_config import DeliveryScope, fingerprint, load_delivery_scope
from labgdd.processing.cohort_delivery import (
    coverage_rows,
    export_table,
    grouped_metrics,
    sector_rows,
    selected_returns,
)
from scripts.delivery_sprint import dump

ROOT = Path(__file__).resolve().parents[1]


def acquire_proposed_inventory(
    scope: DeliveryScope,
    proposal: Path,
    proposal_sha256: str,
    credentials: Any,
    *,
    authorized: bool = False,
    operator: str = "",
    approval_reference: str = "",
    transport_factory: Any = None,
) -> Path:
    """Explicit exploratory executor; callers must obtain fresh exact-scope consent.

    Deliberately absent from the default CLI: preparing/processing data cannot
    trigger it. Production authorization and publication resolvers are untouched.
    """
    if not authorized or not approval_reference.startswith("chat-"):
        raise PermissionError("new_exact_inventory_execution_authorization_required")
    if sha256(proposal) != proposal_sha256:
        raise ValueError("authorized_proposal_identity_mismatch")
    document = json.loads(proposal.read_text(encoding="utf-8"))
    if document != proposed_inventory(scope) or operator != document["proposed_operator"]:
        raise ValueError("authorized_inventory_or_operator_mismatch")
    from labgdd.adapters.alpaca import AlpacaREST
    from labgdd.adapters.alpaca_stream import AlpacaStreamTransport
    from labgdd.ml.acquisition_execution import RuntimeLimits, _Budget, _Storage
    from labgdd.processing.historical import acquire_historical
    from scripts.acquire_exploratory_pilot import BoundedHTTP, Clock

    requests = scope.requests(remaining_only=True)
    if not requests:
        raise ValueError("no_remaining_acquisition_requests")
    root = scope.settings.data_root / "exploratory/cohort_expansion" / f"execution={uuid4()}"
    if any(p.is_symlink() for p in (root, *root.parents)):
        raise ValueError("unsafe_acquisition_destination")
    root.mkdir(parents=True, exist_ok=False)
    manifests = []
    attempts = pages = 0
    status = "complete"
    previous_dispatch: float | None = None
    for offset in range(0, len(requests), 2):
        batch = root / f"batch={offset // 2 + 1:02d}"
        batch.mkdir()
        budget = _Budget(RuntimeLimits(), Clock(), lambda: False, batch)
        selected = requests[offset : offset + 2]
        transport = (transport_factory or AlpacaStreamTransport)(selected, credentials)

        def revalidate() -> None:
            if sha256(proposal) != proposal_sha256:
                raise ValueError("authorized_proposal_changed")

        http = BoundedHTTP(transport, budget, revalidate)
        http.last_dispatch = previous_dispatch
        client = AlpacaREST(credentials, http, budget.sleep)
        for request in selected:
            revalidate()
            budget.requests += 1

            def storage(
                data: Path,
                dataset: str,
                identity: Any,
                metadata: Any,
                *,
                active_budget: Any = budget,
            ) -> Any:
                return _Storage(
                    data,
                    dataset,
                    identity,
                    {
                        **metadata,
                        "evidence_kind": "exploratory_provider_capture",
                        "execution_authorized": False,
                        "exploratory_execution_authorized": True,
                        "publication_authorized": False,
                        "approval_reference": approval_reference,
                        "operator": operator,
                        "inventory_sha256": proposal_sha256,
                        "configuration_sha256": scope.configuration_sha256,
                        "research_reference_sha256": scope.research_reference_sha256,
                    },
                    active_budget,
                )

            result = acquire_historical(
                replace(scope.settings, data_root=batch),
                request,
                client,
                clock=budget.now,
                storage_factory=storage,
            )
            manifests.append(
                dict(
                    path=result.manifest.relative_to(root).as_posix(),
                    sha256=sha256(result.manifest),
                )
            )
            if result.status != "complete":
                status = "partial"
                break
        previous_dispatch = http.last_dispatch
        attempts += budget.attempts
        pages += budget.pages
        if status != "complete":
            break
    dump(
        root / "manifest.json",
        dict(
            status=status,
            manifests=manifests,
            inventory_sha256=proposal_sha256,
            http_attempts=attempts,
            pages=pages,
            publication_authorized=False,
            artifacts=[
                dict(path=p.relative_to(root).as_posix(), sha256=sha256(p))
                for p in sorted(root.rglob("*"))
                if p.is_file()
            ],
        ),
    )
    return root


def proposed_inventory(scope: DeliveryScope) -> dict[str, Any]:
    import getpass
    import socket

    requests = scope.requests(remaining_only=True)
    expected = sum(len(r.symbols) * int((r.end - r.start).total_seconds() / 60) for r in requests)
    return dict(
        schema_version="exploratory-cohort-acquisition-proposal-v1",
        status="proposed_not_authorized",
        configuration_sha256=scope.configuration_sha256,
        research_reference_sha256=scope.research_reference_sha256,
        symbols=list(requests[0].symbols) if requests else [],
        symbols_count=len(requests[0].symbols) if requests else 0,
        reused_symbols=[s for s in scope.already_acquired if s in scope.symbols],
        sessions=len(requests),
        expected_symbol_minutes=expected,
        logical_requests=len(requests),
        nominal_pages=sum(
            (len(r.symbols) * int((r.end - r.start).total_seconds() / 60) + 9999) // 10000
            for r in requests
        ),
        page_ceiling=len(requests) * scope.max_pages,
        http_attempt_ceiling=len(requests) * scope.max_pages * scope.max_attempts,
        bounded_two_session_batches=(len(requests) + 1) // 2,
        estimated_bronze_bytes=int(expected * (6558927 / 31122)),
        estimate_basis="prior31122bar_capture6558927bytes; estimate_not_storage_guarantee",
        rate_policy="existing_bounded_HTTP_at_most60attempts_per_minute_and429_backoff",
        per_two_session_received_byte_cap=32 * 1024 * 1024,
        per_two_session_written_byte_cap=128 * 1024 * 1024,
        proposed_operator=socket.gethostname() + "\\" + getpass.getuser(),
        destination="data/exploratory/cohort_expansion/",
        feed="iex",
        timeframe="1Min",
        adjustment="raw",
        additional_cost_ceiling_usd=0,
        account_entitlement="requires_new_confirmation",
        approval="requires_separate_exact_inventory_destination_operator_use_cost_authorization",
        permitted_use="requires_personal_academic_storage_confirmation_no_raw_redistribution",
        limitations=[
            "IEX_venue_specific",
            "missing_bars_not_filled",
            "historical_membership_unverified",
            "provider_correction_finality_unproven",
        ],
        requests=[r.parameters() for r in requests],
    )


def bronze_inputs(
    index: Path, pin: str, scope: DeliveryScope
) -> tuple[list[Path], set[tuple[str, str]]]:
    if sha256(index) != pin:
        raise ValueError("explicit_bronze_index_identity_required")
    document = json.loads(index.read_text(encoding="utf-8"))
    if (
        set(document) != {"schema_version", "manifests"}
        or document["schema_version"] != "explicit-bronze-input-index-v1"
    ):
        raise ValueError("invalid_bronze_input_index")
    paths = []
    requested: set[tuple[str, str]] = set()
    schedule = {s.label: s for s in scope.calendar.sessions}
    owned = (scope.settings.data_root / "exploratory").resolve()
    for item in document["manifests"]:
        rel = PureWindowsPath(item["path"])
        if rel.drive or rel.root or ".." in rel.parts:
            raise ValueError("unsafe_bronze_index_path")
        path = scope.settings.data_root.joinpath(*rel.parts).resolve()
        if not path.is_relative_to(owned) or sha256(path) != item["sha256"] or path in paths:
            raise ValueError("bronze_input_identity_mismatch")
        evidence = verify_bronze_manifest(path)
        opening = datetime.fromisoformat(evidence.metadata["project_start_inclusive"])
        closing = datetime.fromisoformat(evidence.metadata["project_end_exclusive"])
        session = schedule.get(opening.date().isoformat())
        if session is None or opening != session.open or closing != session.close:
            raise ValueError("bronze_input_outside_requested_sessions")
        if not set(evidence.metadata["symbols"]) <= set(scope.symbols):
            raise ValueError("bronze_input_outside_selected_symbols")
        requested.update((s, session.label) for s in evidence.metadata["symbols"])
        paths.append(path)
    if not paths:
        raise ValueError("empty_bronze_input_index")
    return paths, requested


def native_batch(
    scope: DeliveryScope, paths: list[Path], spark: Any
) -> tuple[Path, list[dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    from labgdd.processing.gold_batch import transform_individual_gold
    from labgdd.processing.silver import process_silver
    from labgdd.silver_config import SilverRequest

    if (
        spark.conf.get("spark.sql.session.timeZone") != "UTC"
        or spark.conf.get("spark.sql.parquet.outputTimestampType") != "TIMESTAMP_MICROS"
    ):
        raise ValueError("native_delivery_requires_UTC_TIMESTAMP_MICROS")
    data = (scope.settings.data_root / "exploratory").resolve()
    identity = fingerprint(
        dict(scope=scope.configuration_sha256, inputs=sorted(sha256(p) for p in paths))
    )
    request = SilverRequest(
        "cohort-" + identity[:20],
        tuple(sorted(paths)),
        scope.membership_start,
        scope.membership_end,
        "project_declared_fixed_research_cohort_not_historical_classification",
    )
    silver = process_silver(replace(scope.settings, data_root=data), request, spark)
    canonical = spark.read.parquet(str(silver.manifest.parent / "canonical"))
    frames = transform_individual_gold(canonical, scope.horizons)
    output = data / "cohort_delivery" / f"run={uuid4()}"
    output.mkdir(parents=True, exist_ok=False)
    measurements = {}
    for name in ("returns", "rolling", "fixed"):
        frame = getattr(frames, name)
        frame.write.mode("errorifexists").parquet(str(output / name))
        # This is the bounded offline reporting boundary, never Spark driver collection.
        source = ds.dataset(output / name, format="parquet")
        if source.count_rows() > scope.max_observations * len(scope.horizons):
            raise ValueError("bounded_measurement_export_exceeded")
        measurements[name] = source.to_table().to_pylist()
    source = ds.dataset(silver.manifest.parent / "canonical", format="parquet", partitioning="hive")
    if source.count_rows() > scope.max_observations:
        raise ValueError("bounded_canonical_export_exceeded")
    rows = source.to_table().to_pylist()
    dump(
        output / "native-input.json",
        dict(
            silver_manifest=str(silver.manifest),
            silver_manifest_sha256=sha256(silver.manifest),
            input_id=identity,
            publication_authorized=False,
        ),
    )
    return output, rows, measurements


def export_reporting(
    output: Path,
    scope: DeliveryScope,
    canonical: list[dict[str, Any]],
    returns: list[dict[str, Any]],
    requested: set[tuple[str, str]],
    *,
    counterfactual: bool = False,
    invalid_observations: int | None = None,
) -> dict[str, Any]:
    from scripts.delivery_sprint import evaluate_development, feature_candidates

    # CLI orchestration owns output creation; all individual files are exclusive.
    canonical = [
        r
        for r in canonical
        if r["symbol"] in scope.symbols
        and r["session_id"] in {s.label for s in scope.calendar.sessions}
    ]
    returns = selected_returns(scope, returns)
    coverage = coverage_rows(scope, canonical, requested)
    # Fit one independent forecast horizon at a time. This preserves the existing
    # arithmetic while avoiding retention of every feature dictionary at once.
    import csv

    models, predictions = [], []
    feature_count = 0
    stream = None
    writer = None
    try:
        for horizon in scope.horizons:
            features = feature_candidates(returns, horizons=(horizon,))
            if scope.eligibility_policy == "verified_historical_applicability":
                for row in features:
                    row.update(
                        financial_target_window_complete=row["target_eligible"],
                        target_eligible=False,
                        retrospective_eligible=False,
                        target=None,
                        policy_reason="unverified_historical_applicability",
                    )
            current_models, current_predictions, _ = evaluate_development(
                features,
                counterfactual=counterfactual,
                train_start=scope.train_start,
                train_end=scope.train_end,
                val_start=scope.validation_start,
                val_end=scope.validation_end,
                horizons=(horizon,),
                baseline_models=scope.models,
            )
            models.extend(current_models)
            predictions.extend(current_predictions)
            if features:
                if stream is None:
                    stream = (output / "feature_candidates.csv").open(
                        "x", encoding="utf-8-sig", newline=""
                    )
                    writer = csv.DictWriter(stream, list(features[0]), extrasaction="raise")
                    writer.writeheader()
                assert writer is not None
                writer.writerows(
                    {k: "NULL" if v is None else v for k, v in row.items()} for row in features
                )
                feature_count += len(features)
            del features
    finally:
        if stream is not None:
            stream.close()
    windows, pairs = sector_rows(scope, returns, requested)
    metrics = grouped_metrics(predictions)
    observed = {r["symbol"] for r in canonical}
    dimensions = [
        dict(
            symbol=symbol,
            sector=scope.classification[symbol],
            availability="observed" if symbol in observed else "unavailable",
            classification="declared_research",
            membership_version=scope.settings.membership_version,
            research_reference_sha256=scope.research_reference_sha256,
        )
        for symbol in scope.symbols
    ]
    sectors = [
        dict(
            sector=sector,
            expected_members=len(scope.settings.universe[sector]),
            observed_members=len(set(scope.settings.universe[sector]) & observed),
            availability="unavailable"
            if not set(scope.settings.universe[sector]) & observed
            else "complete_constituent_set_observed"
            if set(scope.settings.universe[sector]) <= observed
            else "partial_constituent_population",
            classification="project_defined_unverified",
        )
        for sector in scope.selected_sectors
    ]
    summary = dict(
        real_bars=len(canonical),
        scheduled_slots=scope.expected_observations,
        missing=sum(r["missing_minutes"] or 0 for r in coverage),
        invalid=invalid_observations,
        strict_pit_eligible=0,
        new_delivery_authorities=0,
        predictions=len(predictions),
        classification="declared_research",
        publication_authorized=False,
    )
    symbol_metrics = [
        {**r, "symbol": r["population"]} for r in metrics if r["population_kind"] == "symbol"
    ]
    sector_metrics = [
        {**r, "sector": r["population"]} for r in metrics if r["population_kind"] == "sector"
    ]
    all_metrics = [{**r, "symbol": "ALL"} for r in metrics if r["population_kind"] == "pooled"]
    tables = dict(
        qa_summary=[summary],
        model_comparisons_symbol=symbol_metrics,
        model_comparisons_sector=sector_metrics,
        model_comparisons_all=all_metrics,
        coverage=coverage,
        dim_symbol=dimensions,
        dim_sector=sectors,
        dim_date=[dict(session_id=s.label) for s in scope.calendar.sessions],
        dim_model=[dict(model=m) for m in scope.models],
        dim_horizon=[dict(horizon=h) for h in scope.horizons],
        model_status=models,
        predictions=predictions,
        model_comparisons=metrics,
        sector_windows=windows,
        sector_pairs=pairs,
    )
    if feature_count == 0:
        tables["feature_candidates"] = []
    for name, rows in tables.items():
        headers = None
        if not rows:
            if name == "predictions":
                headers = [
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
                ]
            elif name.startswith("model_comparisons"):
                headers = [
                    "model",
                    "horizon",
                    "population_kind",
                    "population",
                    "samples",
                    "MAE",
                    "RMSE",
                    "interpretation",
                    "strict_pit_ready",
                    "reliable_performance_claim",
                ]
                if name != "model_comparisons":
                    headers.append("sector" if name.endswith("sector") else "symbol")
            elif name == "feature_candidates":
                from labgdd.ml.volatility import FEATURE_NAMES

                headers = [
                    "sample_id",
                    "symbol",
                    "sector",
                    "session_id",
                    "origin",
                    "horizon",
                    "target_start",
                    "target_end",
                    "session_close",
                    "feature_window_start",
                    "feature_window_end",
                    *FEATURE_NAMES,
                    "history_complete",
                    "target_eligible",
                    "retrospective_eligible",
                    "target",
                    "feature_available_at",
                    "target_available_at",
                    "strict_pit_eligible",
                    "pit_reason",
                    "mode",
                    "publication_authorized",
                    "feature_version",
                    "target_version",
                    "measurement_version",
                ]
        export_table(output / f"{name}.csv", rows, headers)
    return dict(
        schema_version="exploratory-cohort-export-v1",
        status="complete",
        research_reference_status="proposed_not_approved",
        individual_measurement_policy="observed_series_exploratory_arithmetic",
        sector_eligibility_policy=scope.eligibility_policy,
        configuration_sha256=scope.configuration_sha256,
        research_reference_sha256=scope.research_reference_sha256,
        calendar=scope.calendar.metadata,
        symbols=list(scope.symbols),
        sectors=list(scope.selected_sectors),
        scheduled_observations=scope.expected_observations,
        observed_bars=len(canonical),
        requested_symbol_sessions=len(requested),
        unrequested_symbol_sessions=sum(not r["acquisition_scope"] for r in coverage),
        missing_requested_minutes=sum(r["missing_minutes"] or 0 for r in coverage),
        feature_candidates=feature_count,
        predictions=len(predictions),
        metrics=metrics,
        eligible_sector_windows=sum(r["eligible"] for r in windows),
        classification="declared_research_not_verified_history",
        publication_authorized=False,
        final_holdout_accessed=False,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=ROOT / "config/project.toml")
    parser.add_argument("--scope", type=Path, default=ROOT / "config/delivery_universe.toml")
    parser.add_argument("--propose", type=Path)
    parser.add_argument("--bronze-index", type=Path)
    parser.add_argument("--index-sha256")
    parser.add_argument("--retrospective-development", action="store_true")
    args = parser.parse_args()
    scope = load_delivery_scope(args.scope, load_settings(args.project))
    if args.propose:
        if not args.propose.resolve().is_relative_to(ROOT / "docs/delivery"):
            raise ValueError("owned_proposal_path_required")
        dump(args.propose, proposed_inventory(scope))
        print(sha256(args.propose))
        return
    if args.bronze_index is None or not args.index_sha256:
        parser.error("explicit pinned Bronze index required; proposal never performs acquisition")
    paths, requested = bronze_inputs(args.bronze_index, args.index_sha256, scope)
    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder.master("local[2]")
        .appName("LABGDD-cohort-delivery")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.parquet.outputTimestampType", "TIMESTAMP_MICROS")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )
    try:
        output, canonical, measurements = native_batch(scope, paths, spark)
        for name, rows in measurements.items():
            export_table(
                output / f"{name}.csv",
                sorted(
                    rows,
                    key=lambda r: (
                        r["symbol"],
                        r["session_id"],
                        r.get("horizon", 0),
                        r.get("event_time", r.get("window_end")),
                    ),
                ),
            )
        export_table(
            output / "canonical_prices.csv",
            sorted(canonical, key=lambda r: (r["symbol"], r["event_time"])),
        )
        report = export_reporting(
            output,
            scope,
            canonical,
            measurements["returns"],
            requested,
            counterfactual=args.retrospective_development,
        )
        report["artifacts"] = [
            dict(path=p.relative_to(output).as_posix(), sha256=sha256(p))
            for p in sorted(output.rglob("*"))
            if p.is_file()
        ]
        dump(output / "manifest.json", report)
        print(output)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
