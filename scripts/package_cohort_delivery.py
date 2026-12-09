"""Package verified academic reports and BI definitions, excluding raw data and caches."""

from __future__ import annotations

import argparse
import json
import shutil
import zipfile
from pathlib import Path
from uuid import uuid4

from labgdd.adapters.bronze import sha256
from scripts.delivery_sprint import dump

ROOT = Path(__file__).resolve().parents[1]


def package(submission: Path, render: Path, render_pin: str, powerbi: Path) -> Path:
    submission, render, powerbi = submission.resolve(), render.resolve(), powerbi.resolve()
    owned = ROOT / "data/submission"
    if not all(p.is_relative_to(owned) for p in (submission, render, powerbi)):
        raise ValueError("owned_submission_inputs_required")
    if sha256(render) != render_pin:
        raise ValueError("render_manifest_changed")
    manifest = json.loads(render.read_text(encoding="utf-8"))
    if (
        manifest["status"] != "rendered"
        or sha256(submission / "audit.json") != manifest["audit_sha256"]
    ):
        raise ValueError("verified_render_audit_binding_required")
    output = submission / f"package={uuid4()}"
    output.mkdir(exist_ok=False)
    files = output / "files"
    files.mkdir()

    def copy(source: Path, name: str) -> None:
        target = files / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() or source.is_symlink():
            raise ValueError("unsafe_package_input")
        shutil.copyfile(source, target)

    for artifact in manifest["artifacts"]:
        source = (render.parent / artifact["path"]).resolve()
        if not source.is_relative_to(render.parent) or sha256(source) != artifact["sha256"]:
            raise ValueError("render_artifact_changed")
        copy(source, "report/" + artifact["path"])
    source_report = ROOT / "docs/report/FINAL_ACADEMIC_REPORT.md"
    if sha256(source_report) != manifest["source_sha256"]:
        raise ValueError("report_source_changed")
    copy(source_report, "report/FINAL_ACADEMIC_REPORT.md")
    copy(render, "report/render-manifest.json")
    for name in ("report_coverage.csv", "report_metrics.csv", "report_sector.csv", "audit.json"):
        copy(submission / name, "evidence/" + name)
    copy(powerbi / "native-dax.json", "evidence/native-dax.json")
    copy(
        ROOT / "data/submission/cohort-expanded-real-parity.json",
        "evidence/real-financial-parity.json",
    )
    copy(ROOT / "docs/delivery/FULL_COHORT_DELIVERY.md", "REPRODUCTION.md")
    for path in sorted(powerbi.rglob("*")):
        if not path.is_file() or ".pbi" in path.relative_to(powerbi).parts:
            continue
        if path.suffix in {".pbip", ".pbir", ".pbism", ".bim", ".json", ".tmdl"}:
            copy(path, "powerbi/" + path.relative_to(powerbi).as_posix())
    (files / "README.txt").write_bytes(
        b"LABGDD V2 academic evidence: exploratory retrospective, not a financial publication.\n"
        b"DOCX/PDF and aggregate figures are included. Power BI project definitions require\n"
        b"the owner's separately stored licensed CSV inputs. Raw observations, Parquet,\n"
        b"credentials, local caches and embedded-data PBIX files are deliberately excluded.\n"
        b"No service publication, strict PIT, November holdout or emergence claim is made.\n"
    )
    dump(
        files / "manifest.json",
        dict(
            status="complete_report_package",
            publication_authorized=False,
            render_manifest_sha256=render_pin,
            package_script_sha256=sha256(Path(__file__)),
            artifacts=[
                dict(path=p.relative_to(files).as_posix(), sha256=sha256(p), bytes=p.stat().st_size)
                for p in sorted(files.rglob("*"))
                if p.is_file()
            ],
        ),
    )
    archive = output / "LABGDD_V2_Academic_Submission.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as zipped:
        for path in sorted(files.rglob("*")):
            if path.is_file():
                zipped.write(path, path.relative_to(files).as_posix())
    with zipfile.ZipFile(archive) as zipped:
        if zipped.testzip() is not None:
            raise ValueError("archive_integrity_failure")
    dump(
        output / "package-receipt.json",
        dict(
            status="verified",
            archive=archive.name,
            archive_sha256=sha256(archive),
            bytes=archive.stat().st_size,
            package_manifest_sha256=sha256(files / "manifest.json"),
            raw_data_included=False,
            pbix_included=False,
        ),
    )
    print(json.dumps(dict(output=str(output), archive_sha256=sha256(archive))))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submission", required=True, type=Path)
    parser.add_argument("--render-manifest", required=True, type=Path)
    parser.add_argument("--render-sha256", required=True)
    parser.add_argument("--powerbi", required=True, type=Path)
    args = parser.parse_args()
    package(args.submission, args.render_manifest, args.render_sha256, args.powerbi)
