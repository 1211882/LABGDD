"""Extend a verified submission into a new private closure bundle, without overwrites."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from uuid import uuid4

from scripts.prepare_academic_submission import ROOT, read_json, require, sha

PROJECT = ROOT / "data/submission/powerbi=959aa157-5fb0-4c20-90bd-4123711765fd"
STREAMS = (
    "0467a27b-c9a2-479f-8bb0-a157aca85f64",
    "c5c6452f-fa7f-4bab-a622-7bdea665a566",
)


def finalize(base: Path, base_pin: str) -> Path:
    base = base.resolve()
    owned = (ROOT / "data/submission").resolve()
    require(base.is_relative_to(owned), "owned_base_required")
    manifest = base / "submission-manifest.json"
    require(sha(manifest) == base_pin, "base_manifest_identity")
    original = read_json(manifest)
    files = {a["path"] for a in original["artifacts"]}
    require(
        {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}
        == files | {"submission-manifest.json"},
        "unexpected_base_file",
    )
    for item in original["artifacts"]:
        path = (base / item["path"]).resolve()
        require(path.is_relative_to(base) and sha(path) == item["sha256"], "base_artifact")
    dax = read_json(PROJECT / "native-dax.json")
    require(
        dax["status"] == "native_DAX_verified" and dax["contexts"] == 128, "native_dax_evidence"
    )
    require(all(row["passed"] for row in dax["results"]), "native_dax_failures")
    relation = read_json(PROJECT / "native-relationships.json")
    require(
        relation["symbol_date_contexts"] == 84 and len(relation["relationships"]) == 26,
        "native_relationship_evidence",
    )
    target = owned / f"closure={uuid4()}"
    target.mkdir(exist_ok=False)
    for item in original["artifacts"]:
        source = base / item["path"]
        dest = target / item["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    # Native data/cache, model bins and personal Desktop settings are excluded.
    for path in PROJECT.rglob("*"):
        if (
            not path.is_file()
            or ".pbi" in path.parts
            or path.suffix not in {".pbip", ".pbir", ".pbism", ".tmdl", ".bim", ".json", ".pbix"}
        ):
            continue
        require(not path.is_symlink(), "native_project_symlink")
        dest = target / "native_powerbi" / path.relative_to(PROJECT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
    for identity in STREAMS:
        source = ROOT / f"data/exploratory/streaming_delivery/run={identity}"
        record = read_json(source / "manifest.json")
        require(
            sha(source / "observations.jsonl") == record["observations_sha256"],
            "stream_observation_checksum",
        )
        dest = target / "streaming_evidence" / f"run={identity}"
        dest.mkdir(parents=True)
        for name in ("manifest.json", "metrics.prom"):
            shutil.copyfile(source / name, dest / name)
    for name in ("STREAMING_CLOSURE_EVIDENCE.json", "NATIVE_POWERBI_EVIDENCE.json"):
        shutil.copyfile(ROOT / "docs/delivery" / name, target / "results" / name)
    shutil.copyfile(
        ROOT / "deploy/delivery-observability/grafana/dashboards/streaming.json",
        target / "observability/grafana/dashboards/streaming.json",
    )
    pbix = list((target / "native_powerbi").glob("*.pbix"))
    require(not pbix, "unverified_pbix_requires_separate_reopen_validation")
    (target / "CLOSURE_README.md").write_text(
        "# Private final closure\n\n"
        "Start with this addendum and closure-manifest.json. The inherited audit and "
        "PACKAGE_README describe the earlier audit stage; their native-runtime flags "
        "do not supersede the newer native receipts.\n\n"
        "Open native_powerbi/LABGDD.pbip in Desktop; update DeliveryFolder to the explicit "
        "private_data folder on this device before refreshing. The original source path "
        "is preserved for provenance. 128 native DAX + 84 symbol/date checks passed. "
        "No PBIX was independently located/reopened. Final visual/theme review remains.\n\n"
        "Genuine IEX authentication/subscription succeeded once, but zero live bars were "
        "received. Synthetic loopback WebSocket and real historical replay are separate "
        "demonstrations. New live authorization is required before another session.\n\n"
        "No authoritative publication, raw provider redistribution or holdout claim. "
        "This private package includes proprietary derived series; do not upload publicly.\n",
        encoding="utf-8",
    )
    artifacts = [
        dict(path=p.relative_to(target).as_posix(), bytes=p.stat().st_size, sha256=sha(p))
        for p in sorted(target.rglob("*"))
        if p.is_file()
    ]
    result = dict(
        schema_version="academic-delivery-closure-v1",
        status="partial",
        previous_bundle_manifest_sha256=base_pin,
        native_pbip=True,
        native_dax_contexts=128,
        native_symbol_date_contexts=84,
        pbix_reopened=False,
        live_connection_verified=True,
        live_observations_verified=False,
        publication_authorized=False,
        script_sha256=sha(Path(__file__)),
        artifacts=artifacts,
    )
    (target / "closure-manifest.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            dict(
                bundle=str(target),
                manifest_sha256=sha(target / "closure-manifest.json"),
                files=len(artifacts),
                bytes=sum(a["bytes"] for a in artifacts),
            )
        )
    )
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--base-sha256", required=True)
    args = parser.parse_args()
    finalize(args.base, args.base_sha256)
