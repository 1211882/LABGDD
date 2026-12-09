"""Synthetic reconciliation fixtures; no market requests or publication."""

from typing import Any

import pytest

from labgdd.processing.cohort_delivery import grouped_metrics
from scripts.prepare_cohort_submission import verify_predictions


def prediction(symbol: str, sector: str, actual: float) -> dict[str, Any]:
    return dict(
        model="persistence",
        horizon=5,
        symbol=symbol,
        sector=sector,
        prediction="0.01",
        actual=str(actual),
        absolute_error=abs(0.01 - actual),
        squared_error=(0.01 - actual) ** 2,
        paired_evaluation_eligible=True,
        strict_pit_ready=False,
        origin="2026-10-19T15:00:00+00:00",
        target_end="2026-10-19T15:05:00+00:00",
    )


def test_metric_reconciliation_keeps_symbols_and_sectors_separate() -> None:
    rows = [prediction("AAPL", "Technology", 0.02), prediction("XOM", "Energy", 0.04)]
    metrics = grouped_metrics(rows)
    csv_rows = [{k: str(v) for k, v in row.items()} for row in rows]
    assert verify_predictions(iter(csv_rows), metrics) == 2
    pooled = next(row for row in metrics if row["population_kind"] == "pooled")
    assert pooled["samples"] == 2 and pooled["MAE"] == pytest.approx(0.02)


@pytest.mark.parametrize(
    "field,value,reason",
    [
        ("origin", "2026-11-02T15:00:00+00:00", "outside_validation"),
        ("strict_pit_ready", "True", "pit_claim"),
        ("absolute_error", "0.99", "error_mismatch"),
    ],
)
def test_reconciliation_rejects_false_claims(field: str, value: str, reason: str) -> None:
    row = prediction("AAPL", "Technology", 0.02)
    metrics = grouped_metrics([row])
    csv_row = {k: str(v) for k, v in row.items()}
    csv_row[field] = value
    with pytest.raises(ValueError, match=reason):
        verify_predictions(iter([csv_row]), metrics)


def test_reconciliation_rejects_incorrect_paired_inventory() -> None:
    row = prediction("AAPL", "Technology", 0.02)
    metrics = grouped_metrics([row])
    metrics[0]["samples"] = 2
    with pytest.raises(ValueError, match="sample_count"):
        verify_predictions(iter([{k: str(v) for k, v in row.items()}]), metrics)


def test_horizon_batched_export_preserves_original_model_values(tmp_path: Any) -> None:
    import csv

    from scripts.cohort_delivery import export_reporting
    from scripts.delivery_sprint import evaluate_development, feature_candidates
    from tests.integration.test_cohort_delivery import fixture

    scope, canonical, returns, requested = fixture()
    features = feature_candidates(returns, horizons=scope.horizons)
    _, expected_predictions, _ = evaluate_development(
        features,
        counterfactual=True,
        train_start=scope.train_start,
        train_end=scope.train_end,
        val_start=scope.validation_start,
        val_end=scope.validation_end,
        horizons=scope.horizons,
        baseline_models=scope.models,
    )
    report = export_reporting(tmp_path, scope, canonical, returns, requested, counterfactual=True)
    assert report["metrics"] == grouped_metrics(expected_predictions)
    with (tmp_path / "feature_candidates.csv").open(encoding="utf-8-sig", newline="") as stream:
        persisted = list(csv.DictReader(stream))
    assert len(persisted) == len(features)
    assert {r["sample_id"] for r in persisted} == {r["sample_id"] for r in features}
    with (tmp_path / "predictions.csv").open(encoding="utf-8-sig", newline="") as stream:
        predictions = list(csv.DictReader(stream))
    assert len(predictions) == len(expected_predictions)
    for actual, expected in zip(predictions, expected_predictions, strict=True):
        assert actual["sample_id"] == expected["sample_id"]
        assert float(actual["prediction"]) == expected["prediction"]
        assert float(actual["absolute_error"]) == expected["absolute_error"]


def test_resume_rejects_unpinned_checkpoint(tmp_path: Any) -> None:
    from scripts.resume_cohort_reporting import resume

    checkpoint = tmp_path / "checkpoint.json"
    checkpoint.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="explicit_owned_checkpoint"):
        resume(checkpoint, "0" * 64)
