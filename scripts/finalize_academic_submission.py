"""Assemble a private, checksum-inventoried academic package; never publish or acquire."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import struct
import zipfile
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from scripts.prepare_academic_submission import ROOT, csv_rows, read_json, require, sha, write_csv


def finalize(root: Path, render: Path, render_pin: str, bundle_id: UUID | None = None) -> Path:
    root, render = root.resolve(), render.resolve()
    owned = (ROOT / "data/submission").resolve()
    require(root.is_relative_to(owned) and render.is_relative_to(root), "owned_submission_required")
    require(sha(render / "render-manifest.json") == render_pin, "render_identity")
    native = read_json(render / "render-manifest.json")
    audit = read_json(root / "audit.json")
    require(
        native["status"] == "rendered" and native["audit_sha256"] == sha(root / "audit.json"),
        "render_audit_binding",
    )
    require(
        native["source_markdown_sha256"] == sha(ROOT / "docs/report/FINAL_ACADEMIC_REPORT.md"),
        "report_source_changed",
    )
    for item in native["artifacts"]:
        path = (render / item["path"]).resolve()
        require(
            path.is_relative_to(render) and sha(path) == item["sha256"], "render_artifact_changed"
        )
    expected_artifacts = {
        "report/LABGDD_V2_Final_Report.docx",
        "report/LABGDD_V2_Final_Report.pdf",
        *(
            f"figures/{name}.png"
            for name in (
                "MAE",
                "RMSE",
                "session-prices",
                "persistence",
                "training_mean",
                "intraday_har_ols",
            )
        ),
    }
    require({a["path"] for a in native["artifacts"]} == expected_artifacts, "render_inventory")
    actual_render = {p.relative_to(render).as_posix() for p in render.rglob("*") if p.is_file()}
    require(
        actual_render == expected_artifacts | {"render-manifest.json"}, "unexpected_render_file"
    )
    docx = render / "report/LABGDD_V2_Final_Report.docx"
    pdf = render / "report/LABGDD_V2_Final_Report.pdf"
    with zipfile.ZipFile(docx) as archive:
        require(archive.testzip() is None, "docx_zip_integrity")
        require(
            len([n for n in archive.namelist() if n.startswith("word/media/")]) == 6,
            "docx_image_count",
        )
        xml = archive.read("word/document.xml").decode("utf-8")
        require(xml.count("<w:tbl>") == 2, "docx_result_tables")
        for value in ("32682", "32760", "32521", "115538", "9827", "64032", "0.0002947515"):
            require(value in xml, "docx_verified_value_missing")
    require(pdf.read_bytes().startswith(b"%PDF-"), "pdf_signature")
    pages = len(re.findall(rb"/Type\s*/Page\b", pdf.read_bytes()))
    require(5 <= pages <= 30, "pdf_page_count")
    for path in (render / "figures").glob("*.png"):
        raw = path.read_bytes()
        require(
            raw[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", raw[16:24]) == (1600, 900),
            "figure_dimensions",
        )
    dimension_columns = {
        "symbol": "dim_symbol",
        "session_id": "dim_date",
        "horizon": "dim_horizon",
        "model": "dim_model",
    }
    dimension_keys = {}
    for column, table in dimension_columns.items():
        dimension = csv_rows(root / f"private_data/{table}.csv")
        keys = {r[column] for r in dimension}
        require("" not in keys and len(keys) == len(dimension), "dimension_key_not_unique")
        dimension_keys[column] = keys
    require(
        len(dimension_keys["symbol"]) == 2 and len(dimension_keys["session_id"]) == 42,
        "research_sample_dimensions",
    )
    for filename in (
        "canonical_prices",
        "coverage",
        "returns",
        "rolling",
        "fixed",
        "predictions",
        "model_status",
        "model_comparisons_symbol",
        "feature_candidates",
    ):
        for row in csv_rows(root / f"private_data/{filename}.csv"):
            for column, keys in dimension_keys.items():
                if column in row:
                    require(row[column] in keys, "fact_dimension_key_mismatch")
    bundle = root / "bundle" / f"run={bundle_id or uuid4()}"
    bundle.mkdir(parents=True, exist_ok=False)
    for name in sorted(expected_artifacts):
        target = bundle / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(render / name, target)
    private_names = (
        "canonical_prices.csv",
        "coverage.csv",
        "returns.csv",
        "rolling.csv",
        "fixed.csv",
        "feature_candidates.csv",
        "predictions.csv",
        "model_status.csv",
        "model_comparisons_symbol.csv",
        "model_comparisons_all.csv",
        "qa_summary.csv",
        "dim_symbol.csv",
        "dim_date.csv",
        "dim_horizon.csv",
        "dim_model.csv",
    )
    actual_names = {p.name for p in (root / "private_data").iterdir()}
    require(
        actual_names == set(private_names) | {"model_comparisons.csv"}, "unexpected_private_file"
    )
    (bundle / "private_data").mkdir()
    for name in private_names:
        require(not (root / "private_data" / name).is_symlink(), "private_symlink")
        shutil.copyfile(root / "private_data" / name, bundle / "private_data" / name)
    for name in (
        "README.md",
        "FOUR_PAGE_REPORT.md",
        "LoadDeliveryCsv.pq",
        "TypedDeliveryTable.pq",
        "Measures.dax",
        "theme.json",
    ):
        (bundle / "powerbi").mkdir(exist_ok=True)
        shutil.copyfile(ROOT / "reporting/powerbi" / name, bundle / "powerbi" / name)
    for name in (
        "compose.env.example",
        "compose.yml",
        "prometheus.yml",
        "grafana/dashboards/delivery.json",
        "grafana/provisioning/dashboards/delivery.yml",
        "grafana/provisioning/datasources/prometheus.yml",
    ):
        target = bundle / "observability" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "deploy/delivery-observability" / name, target)
    (bundle / "results").mkdir()
    for name in ("audit.json", "demo-audit.json"):
        shutil.copyfile(root / name, bundle / "results" / name)
    for name in ("FINAL_DELIVERY_EVIDENCE.json", "REAL_DATA_RESULTS.md", "ML_BASELINE_RESULTS.md"):
        shutil.copyfile(ROOT / "docs/results" / name, bundle / "results" / name)
    (bundle / "instructions").mkdir()
    for name in (
        "REPRODUCTION_GUIDE.md",
        "FINAL_SUBMISSION_CHECKLIST.md",
        "DEMO_RUNBOOK.md",
        "PRIVATE_DATA_TRANSFER.md",
    ):
        shutil.copyfile(ROOT / "docs/delivery" / name, bundle / "instructions" / name)
    shutil.copyfile(
        ROOT / "docs/report/FINAL_ACADEMIC_REPORT.md", bundle / "report/REPORT_SOURCE.md"
    )
    rows = []
    values = {
        "Observed Minutes": audit["real_bars"],
        "Expected Minutes": audit["scheduled_slots"],
        "Coverage Fraction": audit["coverage"],
        "Missing Minutes": audit["missing"],
        "Real Bars": audit["real_bars"],
        "Eligible Returns": audit["eligible_returns"],
        "Eligible Rolling Rows": audit["eligible_rolling"],
        "Eligible Fixed Rows": audit["eligible_fixed"],
        "Financially Complete Candidates": 87457,
        "Prediction Rows": audit["predictions"],
        "Strict PIT Candidates": 0,
        "Bronze Records Global": audit["real_bars"],
        "Invalid Observations Global": 0,
        "New Delivery Authorities Global": 0,
    }
    for name, value in values.items():
        rows.append(
            {
                "measure": name,
                "symbol": "ALL",
                "horizon": "",
                "model": "",
                "expected": value,
                "verification": "independent_arithmetic_not_native_DAX",
            }
        )
    for metric in audit["metrics"]:
        for name, key in (
            ("Paired MAE", "MAE"),
            ("Paired RMSE", "RMSE"),
            ("Paired Samples", "samples"),
        ):
            rows.append(
                {
                    "measure": name,
                    "symbol": metric["symbol"],
                    "horizon": str(metric["horizon"]),
                    "model": metric["model"],
                    "expected": metric[key],
                    "verification": "independent_arithmetic_not_native_DAX",
                }
            )
    for name in ("Paired MAE", "Paired RMSE", "Paired Samples"):
        rows.append(
            {
                "measure": name,
                "symbol": "ALL",
                "horizon": "MULTIPLE",
                "model": "MULTIPLE",
                "expected": "BLANK",
                "verification": "HASONEVALUE_guard_not_native_DAX",
            }
        )
    point = next(
        r
        for r in csv_rows(root / "private_data/canonical_prices.csv")
        if r["symbol"] == "AAPL" and r["session_id"] == "2026-10-19"
    )
    rows.append(
        {
            "measure": "Price Close",
            "symbol": "AAPL",
            "horizon": "",
            "model": "",
            "expected": float(point["close"]),
            "context": "event_time=" + point["event_time"],
            "verification": "singleton_price_context_not_native_DAX",
        }
    )
    prediction = next(
        r
        for r in csv_rows(root / "private_data/predictions.csv")
        if r["symbol"] == "AAPL"
        and r["session_id"] == "2026-10-19"
        and r["model"] == "intraday_har_ols"
        and r["horizon"] == "5"
    )
    for name, key in (("Actual Forward RV", "actual"), ("Predicted Forward RV", "prediction")):
        rows.append(
            {
                "measure": name,
                "symbol": "AAPL",
                "horizon": "5",
                "model": "intraday_har_ols",
                "expected": float(prediction[key]),
                "context": "origin=" + prediction["origin"],
                "verification": "singleton_prediction_context_not_native_DAX",
            }
        )
    for row in rows:
        row.setdefault("context", "loaded population with the stated dimension filters")
    measures = {
        line.split(" = ", 1)[0]
        for line in (ROOT / "reporting/powerbi/Measures.dax")
        .read_text(encoding="utf-8")
        .splitlines()
        if " = " in line and not line.startswith("//")
    }
    require(measures == {row["measure"] for row in rows}, "unreconciled_dax_measure")
    write_csv(bundle / "results/dax_expected.csv", rows)
    (bundle / "PACKAGE_README.md").write_text(
        "# LABGDD V2 private academic delivery\n\n"
        "Start with report/LABGDD_V2_Final_Report.pdf and instructions/DEMO_RUNBOOK.md.\n"
        "This private local package grants no financial publication or redistribution authority.\n"
        "private_data contains licensed derived series. Never upload publicly or commit it.\n"
        "Power BI Desktop was unavailable: powerbi contains exact assets, not a fabricated PBIX.\n"
        "Grafana screenshots were blocked by automatic approval review. API evidence is retained.\n"
        "Real streaming is a documented gap. ML results are retrospective/non-PIT.\n"
        "Verify every file against submission-manifest.json before use. No acquisition is needed.\n"
        "The reproduction guide's repository-root commands must be run in the canonical checkout,\n"
        "not this extracted package. See PRIVATE_DATA_TRANSFER.md before moving private_data.\n",
        encoding="utf-8",
    )
    result: dict[str, Any] = {
        "status": "complete_package_with_explicit_academic_gaps",
        "publication_authorized": False,
        "native_powerbi_report": False,
        "native_dax_runtime_executed": False,
        "native_word_report": True,
        "native_pdf_report": True,
        "pdf_pages": pages,
        "figures": 6,
        "grafana_screenshot": False,
        "live_streaming": False,
        "november_holdout_accessed": False,
        "audit_sha256": sha(root / "audit.json"),
        "render_manifest_sha256": render_pin,
        "source_script_sha256": sha(Path(__file__)),
        "artifacts": [
            {"path": p.relative_to(bundle).as_posix(), "sha256": sha(p), "bytes": p.stat().st_size}
            for p in sorted(bundle.rglob("*"))
            if p.is_file()
        ],
    }
    (bundle / "submission-manifest.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        json.dumps({"bundle": str(bundle), "files": len(result["artifacts"]), "pdf_pages": pages})
    )
    return bundle


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submission", type=Path, required=True)
    parser.add_argument("--render", type=Path, required=True)
    parser.add_argument("--render-sha256", required=True)
    parser.add_argument("--bundle-id", type=UUID)
    args = parser.parse_args()
    finalize(args.submission, args.render, args.render_sha256, args.bundle_id)


if __name__ == "__main__":
    main()
