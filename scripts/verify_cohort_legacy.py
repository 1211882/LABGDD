"""Exact replay of the immutable two-symbol delivery profile; no provider access."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import types
from pathlib import Path
from uuid import uuid4

from labgdd.adapters.bronze import sha256
from labgdd.config import load_settings
from labgdd.delivery_config import load_delivery_scope
from scripts import delivery_sprint as current
from scripts.cohort_delivery import export_reporting

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "a4304a503997039d483816117707c4c43fd5000f"
EXPORT = ROOT / "data/delivery/run=40f07218-43ae-422b-8d82-da40c4de84a8"
MEASUREMENTS = (
    ROOT / "data/exploratory/measurements/run=c72233dc-2d0a-4c11-a09b-88a4ca78aa2b/manifest.json"
)


def main() -> None:
    if (
        sha256(EXPORT / "manifest.json")
        != "61e935d01859925175488c99ebc2cd55bb0b4da28c3a5b12b3093ab056d004b5"
    ):
        raise ValueError("legacy_export_identity")
    if sha256(MEASUREMENTS) != "3e82244b8768c3557f4e3251ec8b203cfc2fe8608075a2755e5a954d27b506a2":
        raise ValueError("legacy_measurement_identity")
    legacy = json.loads((EXPORT / "manifest.json").read_text(encoding="utf-8"))
    for item in legacy["artifacts"]:
        path = (EXPORT / item["path"]).resolve()
        if not path.is_relative_to(EXPORT) or sha256(path) != item["sha256"]:
            raise ValueError("legacy_artifact_changed")
    source = subprocess.check_output(
        ["git", "show", f"{BASELINE}:scripts/delivery_sprint.py"], cwd=ROOT
    )
    before = types.ModuleType("labgdd_delivery_before")
    before.__file__ = str(ROOT / "scripts/delivery_sprint.py")
    exec(compile(source, before.__file__, "exec"), before.__dict__)
    canonical, returns, lineage = current.load_evidence(MEASUREMENTS)
    features_before = before.feature_candidates(returns)
    features_after = current.feature_candidates(returns)
    if features_before != features_after:
        raise ValueError("legacy_feature_values_or_identities_changed")
    values_before = before.evaluate_development(features_before, counterfactual=True)
    values_after = current.evaluate_development(features_after, counterfactual=True)
    if values_before != values_after:
        raise ValueError("legacy_models_predictions_or_metrics_changed")
    import pyarrow.parquet as pq

    if (
        features_after
        != pq.ParquetFile(EXPORT / "feature_target_candidates.parquet").read().to_pylist()
    ):
        raise ValueError("stored_feature_artifact_values_changed")
    # JSON serializes coefficient tuples as arrays; compare the exact persisted representation.
    if (
        json.loads(json.dumps(values_after[0])) != legacy["model_status"]
        or values_after[2] != legacy["metrics"]
    ):
        raise ValueError("stored_model_or_metric_values_changed")
    from datetime import datetime

    with (EXPORT / "predictions.csv").open(encoding="utf-8-sig", newline="") as stream:
        stored = list(csv.DictReader(stream))
    if len(stored) != len(values_after[1]):
        raise ValueError("stored_prediction_count_changed")
    for actual, expected in zip(values_after[1], stored, strict=True):
        for field, text in expected.items():
            value = actual[field]
            restored = (
                (text == "True")
                if isinstance(value, bool)
                else int(text)
                if isinstance(value, int)
                else float(text)
                if isinstance(value, float)
                else datetime.fromisoformat(text)
                if isinstance(value, datetime)
                else text
            )
            if restored != value:
                raise ValueError("stored_prediction_field_changed")
    output = ROOT / "data/exploratory/cohort_generalization_validation" / f"run={uuid4()}"
    output.mkdir(parents=True, exist_ok=False)
    scope = load_delivery_scope(
        ROOT / "config/delivery_universe.toml", load_settings(ROOT / "config/project.toml")
    )
    requested = {(q["symbol"], q["session"]) for q in lineage["requested_quality"]}
    report = export_reporting(
        output, scope, canonical, returns, requested, counterfactual=True, invalid_observations=0
    )
    # Unchanged financial CSVs retain their original bytes; all new sector-aware
    # dimensions, coverage and ML summaries use separate identities above.
    for name in ("returns.csv", "rolling.csv", "fixed.csv"):
        shutil.copyfile(EXPORT / name, output / name)
    from labgdd.processing.cohort_delivery import export_table

    export_table(
        output / "canonical_prices.csv",
        sorted(canonical, key=lambda r: (r["symbol"], r["event_time"])),
    )
    report.update(
        legacy_comparison=dict(
            baseline_commit=BASELINE,
            features=len(features_after),
            predictions=len(values_after[1]),
            original_artifacts_unchanged=len(legacy["artifacts"]),
            exact_feature_and_sample_identity_equality=True,
            exact_model_parameters=True,
            exact_prediction_and_error_equality=True,
            exact_per_symbol_and_pooled_metrics=True,
            exact_stored_feature_parquet=True,
            exact_stored_models_and_metrics=True,
            exact_stored_prediction_csv=True,
            note="retrospective_diagnostic_recomputation_not_new_training_authority",
        ),
        input_measurement_manifest_sha256=sha256(MEASUREMENTS),
        input_export_manifest_sha256=sha256(EXPORT / "manifest.json"),
    )
    report["artifacts"] = [
        dict(path=p.relative_to(output).as_posix(), sha256=sha256(p))
        for p in sorted(output.rglob("*"))
        if p.is_file()
    ]
    current.dump(output / "manifest.json", report)
    print(
        json.dumps(
            dict(
                output=str(output),
                comparison=report["legacy_comparison"],
                eligible_sector_windows=report["eligible_sector_windows"],
                unrequested_symbol_sessions=report["unrequested_symbol_sessions"],
            )
        )
    )


if __name__ == "__main__":
    main()
