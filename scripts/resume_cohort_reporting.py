"""Resume reporting from explicitly sealed native outputs without reprocessing or acquisition."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import pyarrow.dataset as ds

from labgdd.adapters.bronze import sha256
from labgdd.config import load_settings
from labgdd.delivery_config import load_delivery_scope
from labgdd.processing.expected_gold import _source_sha256
from scripts.cohort_delivery import bronze_inputs, export_reporting
from scripts.delivery_sprint import dump

ROOT = Path(__file__).resolve().parents[1]


def export_arrow(path: Path, dataset: Any) -> None:
    fields = dataset.schema.names
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fields, extrasaction="raise")
        writer.writeheader()
        for batch in dataset.to_batches(batch_size=8192):
            writer.writerows(
                {k: "NULL" if v is None else v for k, v in row.items()} for row in batch.to_pylist()
            )


def resume(checkpoint: Path, pin: str) -> Path:
    checkpoint = checkpoint.resolve()
    if not checkpoint.is_relative_to(ROOT / "data/exploratory") or sha256(checkpoint) != pin:
        raise ValueError("explicit_owned_checkpoint_required")
    sealed = json.loads(checkpoint.read_text(encoding="utf-8"))
    scope = load_delivery_scope(
        ROOT / "config/delivery_universe.toml", load_settings(ROOT / "config/project.toml")
    )
    if (
        sealed["configuration_sha256"] != scope.configuration_sha256
        or sealed["processing_source_sha256"] != _source_sha256()
    ):
        raise ValueError("checkpoint_source_or_configuration_changed")
    index = ROOT / sealed["bronze_index"]
    inputs, requested = bronze_inputs(index, sealed["bronze_index_sha256"], scope)
    silver_path = ROOT / sealed["silver_manifest"]
    if sha256(silver_path) != sealed["silver_manifest_sha256"]:
        raise ValueError("silver_manifest_changed")
    silver = json.loads(silver_path.read_text(encoding="utf-8"))
    if {r["sha256"] for r in silver["input_manifests"]} != {sha256(p) for p in inputs}:
        raise ValueError("silver_input_inventory_mismatch")
    if silver["processing_source_sha256"] != sealed["processing_source_sha256"]:
        raise ValueError("silver_processing_source_mismatch")
    if silver["status"] != "complete":
        raise ValueError("incomplete_silver")
    # Source fingerprints, approved engine output identities and complete physical
    # inventories are pinned; local completion never establishes authority.
    for item in silver["artifacts"]:
        path = (silver_path.parent / item["path"]).resolve()
        if not path.is_relative_to(silver_path.parent) or sha256(path) != item["sha256"]:
            raise ValueError("silver_artifact_changed")
    actual = set()
    native = (ROOT / sealed["native_measurement_root"]).resolve()
    if not native.is_relative_to(ROOT / "data/exploratory/cohort_delivery"):
        raise ValueError("unowned_native_output")
    for item in sealed["native_artifacts"]:
        path = (native / item["path"]).resolve()
        if not path.is_relative_to(native) or sha256(path) != item["sha256"]:
            raise ValueError("native_artifact_changed")
        actual.add(path)
    if actual != {p.resolve() for p in native.rglob("*") if p.is_file()}:
        raise ValueError("native_artifact_inventory_changed")
    output = ROOT / "data/exploratory/cohort_delivery" / f"run={uuid4()}"
    output.mkdir(parents=True, exist_ok=False)
    for name in ("returns", "rolling", "fixed"):
        if not (native / name / "_SUCCESS").is_file():
            raise ValueError("native_dataset_not_committed")
        export_arrow(output / f"{name}.csv", ds.dataset(native / name, format="parquet"))
    canonical = ds.dataset(silver_path.parent / "canonical", format="parquet", partitioning="hive")
    export_arrow(output / "canonical_prices.csv", canonical)
    if canonical.count_rows() > scope.max_observations:
        raise ValueError("canonical_bound_exceeded")
    rows = canonical.to_table(
        columns=["symbol", "sector", "session_id", "event_time", "session_open", "session_close"]
    ).to_pylist()
    returns = (
        ds.dataset(native / "returns", format="parquet")
        .to_table(
            columns=[
                "symbol",
                "sector",
                "session_id",
                "session_open",
                "session_close",
                "return_end",
                "observed_bars",
                "quality_status",
                "eligible",
                "close_to_close_log_return",
                "reason",
            ]
        )
        .to_pylist()
    )
    report = export_reporting(
        output,
        scope,
        rows,
        returns,
        requested,
        counterfactual=True,
        invalid_observations=int(silver["quarantined_records"]),
    )
    dump(
        output / "native-input.json",
        dict(
            checkpoint=sealed,
            checkpoint_sha256=pin,
            silver_manifest=sealed["silver_manifest"],
            silver_manifest_sha256=sealed["silver_manifest_sha256"],
            bronze_acquisitions=len(inputs),
            publication_authorized=False,
            reporting_source_sha256=sha256(ROOT / "scripts/cohort_delivery.py"),
            reporting_resume_script_sha256=sha256(Path(__file__)),
        ),
    )
    report["artifacts"] = [
        dict(path=p.relative_to(output).as_posix(), sha256=sha256(p))
        for p in sorted(output.rglob("*"))
        if p.is_file()
    ]
    dump(output / "manifest.json", report)
    print(
        json.dumps(
            dict(
                output=str(output),
                manifest_sha256=sha256(output / "manifest.json"),
                observed_bars=report["observed_bars"],
                eligible_sector_windows=report["eligible_sector_windows"],
                predictions=report["predictions"],
            )
        )
    )
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    resume(args.checkpoint, args.sha256)
