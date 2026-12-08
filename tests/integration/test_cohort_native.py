"""Native Spark validation over synthetic two-sector, ten-symbol Bronze evidence."""

import json
import math
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from labgdd.adapters.alpaca import AlpacaREST, Credentials, HttpResponse
from labgdd.adapters.bronze import BronzeAcquisition
from labgdd.analytics.individual import ReferenceBar, calculate_individual_measurements
from labgdd.analytics.sector import SectorMemberReturn, calculate_sector_measurements
from labgdd.processing.cohort_delivery import coverage_rows, population
from labgdd.processing.historical import acquire_historical
from labgdd.processing.sector_gold import transform_sector_gold
from scripts.cohort_delivery import export_reporting, native_batch
from tests.integration.test_cohort_delivery import fixture
from tests.integration.test_spark_sector_gold import population_frame, return_frame
from tests.integration.test_spark_sector_gold import spark as _spark_fixture

spark = _spark_fixture


def test_native_bronze_silver_gold_and_sector_parity(spark: Any, tmp_path: Path) -> None:
    spark.conf.set("spark.sql.parquet.outputTimestampType", "TIMESTAMP_MICROS")
    scope, _, _, requested = fixture()
    scope = replace(scope, settings=replace(scope.settings, data_root=tmp_path / "data"))
    inputs = []

    def transport(params: Any, headers: Any, timeout: float) -> HttpResponse:
        opening = datetime.fromisoformat(params["start"])
        payload: dict[str, list[dict[str, Any]]] = {}
        for symbol in params["symbols"].split(","):
            if symbol == "XOM" and opening.date().isoformat() == scope.calendar.sessions[-1].label:
                continue
            offset = scope.symbols.index(symbol)
            rows = []
            for i in range(390):
                if (
                    symbol == "CVX"
                    and i == 25
                    and opening.date().isoformat() == scope.calendar.sessions[0].label
                ):
                    continue
                price = round(100 + offset * 10 + 0.05 * math.sin(i / (offset + 2)) + 0.001 * i, 4)
                row = dict(
                    t=(opening + timedelta(minutes=i)).isoformat(),
                    o=price,
                    h=round(price + 0.1, 4),
                    l=round(price - 0.1, 4),
                    c=price,
                    v=10,
                )
                rows.append(row)
                if opening.date().isoformat() == scope.calendar.sessions[0].label:
                    if symbol == "AAPL" and i == 5:
                        rows.append(dict(row))
                    if symbol == "MSFT" and i == 7:
                        rows.append(dict(row, c=round(price + 0.01, 4)))
            payload[symbol] = rows
        return HttpResponse(200, {}, json.dumps(dict(bars=payload, next_page_token=None)).encode())

    def storage(data: Path, dataset: str, identity: Any, metadata: Any) -> BronzeAcquisition:
        return BronzeAcquisition(
            data,
            dataset,
            identity,
            {**metadata, "evidence_kind": "synthetic_fixture", "publication_authorized": False},
        )

    for request in scope.requests():
        result = acquire_historical(
            replace(scope.settings, data_root=scope.settings.data_root / "exploratory"),
            request,
            AlpacaREST(Credentials("dummy", "dummy"), transport),
            clock=lambda: datetime(2026, 12, 1, tzinfo=UTC),
            storage_factory=storage,
        )
        assert result.status == "complete"
        inputs.append(result.manifest)
    output, canonical, measurements = native_batch(scope, inputs, spark)
    coverage = coverage_rows(scope, canonical, requested)
    assert len(coverage) == 30 and sum(r["missing_minutes"] for r in coverage) == 392
    assert len(canonical) == 11308
    expected = {}
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in canonical:
        groups.setdefault((row["symbol"], row["session_id"]), []).append(row)
    for (symbol, day), rows in groups.items():
        scalar = calculate_individual_measurements(
            tuple(
                ReferenceBar(
                    r["event_time"],
                    r["open"],
                    r["close"],
                    r["membership_valid_from"],
                    r["membership_valid_to"],
                )
                for r in rows
            ),
            rows[0]["session_open"],
            rows[0]["session_close"],
        )
        for name in ("returns", "rolling", "fixed"):
            for value in getattr(scalar, name):
                key = (
                    (name, symbol, day, value.event_time)
                    if name == "returns"
                    else (name, symbol, day, value.horizon, value.window_end)
                )
                expected[key] = value
    for name, rows in measurements.items():
        for row in rows:
            key = (
                (name, row["symbol"], row["session_id"], row["event_time"])
                if name == "returns"
                else (name, row["symbol"], row["session_id"], row["horizon"], row["window_end"])
            )
            value = expected[key]
            assert row["eligible"] == value.eligible and row["reason"] == value.reason
            actual = (
                row["close_to_close_log_return"]
                if name == "returns"
                else row["rolling_return_volatility"]
                if name == "rolling"
                else row["realized_volatility"]
            )
            reference = value.close_to_close_log_return if name == "returns" else value.value
            assert (actual is None) == (reference is None)
            if actual is not None:
                assert math.isclose(actual, reference, rel_tol=1e-10, abs_tol=1e-12)
    members = population(scope, requested)
    returns = tuple(
        SectorMemberReturn(
            r["symbol"],
            r["sector"],
            r["session_id"],
            r["return_end"],
            r["observed_bars"],
            r["observed_bars"] == 2
            and r["quality_status"] in {"canonical", "canonical_equivalent_duplicate"},
            r["eligible"],
            r["close_to_close_log_return"],
            r["reason"],
        )
        for r in measurements["returns"]
        if r["return_end"] > r["session_open"] + timedelta(minutes=1)
    )
    reference = calculate_sector_measurements(members, returns)
    native = transform_sector_gold(
        population_frame(spark, members), return_frame(spark, returns), scope.horizons
    )
    lookup = {(r.sector, r.session_id, r.horizon, r.window_end): r for r in reference.windows}
    values = native.windows.collect()
    assert len(values) == len(lookup)
    for native_row in values:
        ref = lookup[
            (
                native_row.sector,
                native_row.session_id,
                native_row.horizon,
                native_row.window_end.replace(tzinfo=UTC),
            )
        ]
        assert native_row.eligible == ref.eligible and native_row.reason == ref.reason
        for field in (
            "portfolio_realized_volatility",
            "mean_pairwise_correlation",
            "volatility_concentration_hhi",
            "volatility_effective_breadth",
        ):
            actual, wanted = native_row[field], getattr(ref, field)
            assert (actual is None) == (wanted is None)
            if actual is not None:
                assert math.isclose(actual, wanted, rel_tol=1e-10, abs_tol=1e-12)
    report = export_reporting(
        output, scope, canonical, measurements["returns"], requested, counterfactual=True
    )
    assert report["observed_bars"] == 11308 and report["eligible_sector_windows"] > 0
    assert report["publication_authorized"] is False
