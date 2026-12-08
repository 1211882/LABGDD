"""Prepare a real PBIP project for native Desktop import; never fabricate a PBIX."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from uuid import uuid4

import pyarrow as pa
import pyarrow.csv as pc

from scripts.prepare_academic_submission import ROOT, sha

INPUT = ROOT / "data/submission/run=54ffc18a-e0af-438c-a893-55c5b473d55f/private_data"


def build(delivery_manifest: Path | None = None, manifest_sha256: str | None = None) -> Path:
    input_root = INPUT
    if delivery_manifest is not None:
        delivery_manifest = delivery_manifest.resolve()
        if manifest_sha256 is None or sha(delivery_manifest) != manifest_sha256:
            raise ValueError("explicit_delivery_manifest_identity_required")
        if not delivery_manifest.resolve().is_relative_to(ROOT / "data/exploratory"):
            raise ValueError("owned_exploratory_delivery_required")
        manifest = json.loads(delivery_manifest.read_text(encoding="utf-8"))
        if (
            manifest["schema_version"] != "exploratory-cohort-export-v1"
            or manifest.get("status") != "complete"
            or manifest["publication_authorized"] is not False
        ):
            raise ValueError("invalid_exploratory_delivery_manifest")
        input_root = delivery_manifest.parent
        for item in manifest["artifacts"]:
            path = (input_root / item["path"]).resolve()
            if not path.is_relative_to(input_root.resolve()) or sha(path) != item["sha256"]:
                raise ValueError("delivery_artifact_changed")
    else:
        source_bundle = input_root.parent / "bundle/run=7d0ac214-ac9a-4f3d-b8e6-58171e14e021"
        manifest_path = source_bundle / "submission-manifest.json"
        if sha(manifest_path) != "a21bb2ab917cfba1d91e76e8222502c79623e39f5e465c68def821c20346f1ab":
            raise ValueError("pinned_powerbi_input_manifest_mismatch")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for item in manifest["artifacts"]:
            if item["path"].startswith("private_data/"):
                if sha(input_root / Path(item["path"]).name) != item["sha256"]:
                    raise ValueError("pinned_powerbi_input_mismatch")
    out = ROOT / "data/submission" / f"powerbi={uuid4()}"
    out.mkdir(parents=True, exist_ok=False)

    def save(name: str, obj: Any) -> None:
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")

    names = [
        "canonical_prices",
        "coverage",
        "returns",
        "rolling",
        "fixed",
        "feature_candidates",
        "predictions",
        "model_status",
        "model_comparisons_symbol",
        "model_comparisons_all",
        "qa_summary",
        "dim_symbol",
        "dim_date",
        "dim_horizon",
        "dim_model",
    ]
    if delivery_manifest is not None:
        names += ["dim_sector", "sector_windows", "sector_pairs", "model_comparisons_sector"]
    if delivery_manifest is not None:
        listed = {item["path"] for item in manifest["artifacts"]}
        if not {name + ".csv" for name in names} <= listed:
            raise ValueError("native_project_unlisted_input")
    type_hints: dict[str, str] = {}
    if delivery_manifest is not None:
        typed_m = (ROOT / "reporting/powerbi/TypedDeliveryTable.pq").read_text(encoding="utf-8")
        for group, native_type in (
            ("IntegerNames", "int64"),
            ("NumberNames", "double"),
            ("LogicalNames", "boolean"),
            ("TimestampNames", "dateTime"),
        ):
            match = re.search(group + r"\s*=\s*\{(.*?)\}", typed_m, re.S)
            if match is None:
                raise ValueError("missing_power_query_type_contract")
            type_hints.update({name: native_type for name in re.findall(r'"([^"\n]+)"', match[1])})
    tables: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    mtypes: dict[str, dict[str, str]] = {}
    for name in names:
        path = input_root / f"{name}.csv"
        data = pc.read_csv(
            path,
            convert_options=pc.ConvertOptions(
                null_values=["NULL", ""],
                strings_can_be_null=True,
                true_values=["True", "true"],
                false_values=["False", "false"],
            ),
        )
        columns = []
        mtypes[name] = {}
        for field in data.schema:
            dt = field.type
            native = (
                "int64"
                if pa.types.is_integer(dt)
                else "double"
                if pa.types.is_floating(dt)
                else "boolean"
                if pa.types.is_boolean(dt)
                else "dateTime"
                if pa.types.is_timestamp(dt) or pa.types.is_date(dt)
                else "string"
            )
            if delivery_manifest is not None:
                native = type_hints.get(field.name, native)
                if field.name == "strict_pit_eligible" and name == "feature_candidates":
                    native = "boolean"
            # Session labels remain text keys, not local-date hierarchies.
            if field.name == "session_id":
                native = "string"
            columns.append(
                dict(name=field.name, dataType=native, sourceColumn=field.name, summarizeBy="none")
            )
            mtypes[name][field.name] = native
        timestamps = [c["name"] for c in columns if c["dataType"] == "dateTime"]
        transforms = ", ".join(
            '{"'
            + column
            + '", each if _ = null then null else DateTimeZone.RemoveZone('
            + "DateTimeZone.SwitchZone(DateTimeZone.From(_),0)), type datetime}"
            for column in timestamps
        )
        expression = (
            f'let Source = TypedDeliveryTable("{name}.csv"), Result = '
            + (f"Table.TransformColumns(Source, {{{transforms}}})" if timestamps else "Source")
            + " in Result"
        )
        tables.append(
            dict(
                name=name,
                columns=columns,
                partitions=[
                    dict(name=name, mode="import", source=dict(type="m", expression=expression))
                ],
            )
        )
    next(table for table in tables if table["name"] == "returns")["columns"].append(
        dict(
            name="return_bin",
            dataType="double",
            type="calculated",
            expression=(
                "IF(returns[eligible], FLOOR(returns[close_to_close_log_return],0.0005), BLANK())"
            ),
            summarizeBy="none",
        )
    )
    measures = []
    for line in (
        (
            ROOT
            / (
                "reporting/powerbi/CohortMeasures.dax"
                if delivery_manifest
                else "reporting/powerbi/Measures.dax"
            )
        )
        .read_text(encoding="utf-8")
        .splitlines()
    ):
        if " = " not in line or line.startswith("//"):
            continue
        name, expression = line.split(" = ", 1)
        measures.append(
            dict(
                name=name,
                expression=expression,
                formatString="0.0000%"
                if name == "Coverage Fraction"
                else "0.000000"
                if any(w in name for w in ("MAE", "RMSE", "RV", "Price"))
                else "#,0",
            )
        )
    next(table for table in tables if table["name"] == "qa_summary")["measures"] = measures
    for name in names:
        if name.startswith("dim_") or name == "qa_summary":
            continue
        for dim, key in [
            ("dim_symbol", "symbol"),
            ("dim_date", "session_id"),
            ("dim_horizon", "horizon"),
            ("dim_model", "model"),
        ]:
            if key not in mtypes[name] or name == "model_comparisons_all" and dim == "dim_symbol":
                continue
            relationships.append(
                dict(
                    name=f"{name}_{dim}",
                    fromTable=name,
                    fromColumn=key,
                    toTable=dim,
                    toColumn=key,
                    fromCardinality="many",
                    toCardinality="one",
                    crossFilteringBehavior="oneDirection",
                )
            )
    if delivery_manifest is not None:
        relationships.append(
            dict(
                name="dim_symbol_dim_sector",
                fromTable="dim_symbol",
                fromColumn="sector",
                toTable="dim_sector",
                toColumn="sector",
                fromCardinality="many",
                toCardinality="one",
                crossFilteringBehavior="oneDirection",
            )
        )
        for table in ("sector_windows", "sector_pairs", "model_comparisons_sector"):
            # Sector populations are a different fact grain; no symbol relationship.
            relationships[:] = [
                r
                for r in relationships
                if not (r["fromTable"] == table and r["toTable"] == "dim_symbol")
            ]
            relationships.append(
                dict(
                    name=table + "_dim_sector",
                    fromTable=table,
                    fromColumn="sector",
                    toTable="dim_sector",
                    toColumn="sector",
                    fromCardinality="many",
                    toCardinality="one",
                    crossFilteringBehavior="oneDirection",
                )
            )
    expressions = [
        dict(name="DeliveryFolder", kind="m", expression=json.dumps(str(input_root) + "/"))
    ]
    for name in ("LoadDeliveryCsv", "TypedDeliveryTable"):
        expressions.append(
            dict(
                name=name,
                kind="m",
                expression=(ROOT / f"reporting/powerbi/{name}.pq").read_text(encoding="utf-8"),
            )
        )
    save(
        "LABGDD.SemanticModel/model.bim",
        dict(
            name="LABGDD",
            compatibilityLevel=1601,
            model=dict(
                culture="en-US",
                defaultPowerBIDataSourceVersion="powerBI_V3",
                tables=tables,
                relationships=relationships,
                expressions=expressions,
                dataAccessOptions=dict(legacyRedirects=True, returnErrorValuesAsNull=False),
            ),
        ),
    )
    save("LABGDD.SemanticModel/definition.pbism", dict(version="1.0", settings={}))
    save(
        "LABGDD.Report/definition.pbir",
        dict(version="4.0", datasetReference=dict(byPath=dict(path="../LABGDD.SemanticModel"))),
    )
    save(
        "LABGDD.pbip",
        dict(
            version="1.0",
            artifacts=[dict(report=dict(path="LABGDD.Report"))],
            settings=dict(enableAutoRecovery=True),
        ),
    )
    base = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
    save(
        "LABGDD.Report/definition/version.json",
        {"$schema": base + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"},
    )
    save(
        "LABGDD.Report/definition/report.json",
        {"$schema": base + "report/3.1.0/schema.json", "themeCollection": {}},
    )
    pages = ["overview", "volatility", "machine_learning", "engineering"]
    save(
        "LABGDD.Report/definition/pages/pages.json",
        {
            "$schema": base + "pagesMetadata/1.0.0/schema.json",
            "pageOrder": pages,
            "activePageName": "overview",
        },
    )
    counter = 0

    def visual(
        page: str,
        kind: str,
        title: str,
        fields: dict[str, list[tuple[str, str, bool]]],
        x: int,
        y: int,
        w: int = 580,
        h: int = 250,
    ) -> None:
        nonlocal counter
        counter += 1
        states: dict[str, Any] = {}
        for role, items in fields.items():
            projections = []
            for table, column, measure in items:
                expression: dict[str, Any] = {
                    "Measure" if measure else "Column": dict(
                        Expression=dict(SourceRef=dict(Entity=table)), Property=column
                    )
                }
                if role == "Y" and not measure:
                    expression = {"Aggregation": {"Expression": expression, "Function": 4}}
                projections.append(
                    dict(field=expression, queryRef=f"{table}.{column}", nativeQueryRef=column)
                )
            states[role] = dict(projections=projections)
        title_properties = {
            "show": {"expr": {"Literal": {"Value": "true"}}},
            "text": {"expr": {"Literal": {"Value": "'" + title + "'"}}},
        }
        save(
            f"LABGDD.Report/definition/pages/{page}/visuals/v{counter}/visual.json",
            {
                "$schema": base + "visualContainer/2.1.0/schema.json",
                "name": f"v{counter}",
                "position": dict(x=x, y=y, z=counter, height=h, width=w),
                "visual": dict(
                    visualType=kind,
                    query=dict(queryState=states),
                    visualContainerObjects={"title": [{"properties": title_properties}]},
                ),
            },
        )

    labels = [
        "Data Overview | EXPLORATORY IEX",
        "Volatility | Missing minutes remain missing",
        "Machine Learning | RETROSPECTIVE / NOT PIT",
        "Engineering | Replay is not live",
    ]
    for page, label in zip(pages, labels, strict=True):
        save(
            f"LABGDD.Report/definition/pages/{page}/page.json",
            {
                "$schema": base + "page/2.0.0/schema.json",
                "name": page,
                "displayName": label,
                "displayOption": "FitToPage",
                "width": 1280,
                "height": 720,
            },
        )
    for i, name in enumerate(
        ["Real Bars", "Missing Minutes", "Coverage Fraction", "Strict PIT Candidates"]
    ):
        visual(
            "overview",
            "card",
            name,
            {"Values": [("qa_summary", name, True)]},
            20 + i * 310,
            15,
            295,
            110,
        )
    visual(
        "overview",
        "tableEx",
        "Observed IEX coverage by symbol",
        {
            "Values": [
                ("dim_symbol", "symbol", False),
                *(
                    ("qa_summary", n, True)
                    for n in [
                        "Observed Minutes",
                        "Expected Minutes",
                        "Missing Minutes",
                        "Coverage Fraction",
                    ]
                ),
            ]
        },
        20,
        150,
        900,
        450,
    )
    for page in pages:
        visual(
            page,
            "slicer",
            "Symbol",
            {"Values": [("dim_symbol", "symbol", False)]},
            1000,
            150,
            250,
            150,
        )
        visual(
            page,
            "slicer",
            "Session UTC",
            {"Values": [("dim_date", "session_id", False)]},
            1000,
            330,
            250,
            200,
        )
    visual(
        "volatility",
        "lineChart",
        "Minute close (not official auction close)",
        {
            "Category": [("canonical_prices", "event_time", False)],
            "Y": [("qa_summary", "Price Close", True)],
            "Series": [("dim_symbol", "symbol", False)],
        },
        20,
        20,
        950,
        220,
    )
    visual(
        "volatility",
        "tableEx",
        "Returns / rolling / fixed: use single horizon",
        {
            "Values": [
                ("dim_symbol", "symbol", False),
                *(
                    ("qa_summary", n, True)
                    for n in ["Eligible Returns", "Eligible Rolling Rows", "Eligible Fixed Rows"]
                ),
            ]
        },
        20,
        300,
        950,
        250,
    )
    visual(
        "volatility",
        "slicer",
        "Horizon",
        {"Values": [("dim_horizon", "horizon", False)]},
        20,
        580,
        600,
        100,
    )
    visual(
        "machine_learning",
        "tableEx",
        "Paired model comparisons; mixed totals blank",
        {
            "Values": [
                ("dim_model", "model", False),
                ("dim_horizon", "horizon", False),
                *(("qa_summary", n, True) for n in ["Paired MAE", "Paired RMSE", "Paired Samples"]),
            ]
        },
        20,
        20,
        950,
        320,
    )
    visual(
        "machine_learning",
        "lineChart",
        "Forward RV: select one symbol, horizon, model",
        {
            "Category": [("predictions", "origin", False)],
            "Y": [
                ("qa_summary", "Actual Forward RV", True),
                ("qa_summary", "Predicted Forward RV", True),
            ],
        },
        20,
        370,
        950,
        220,
    )
    visual(
        "machine_learning",
        "slicer",
        "Model",
        {"Values": [("dim_model", "model", False)]},
        20,
        600,
        450,
        100,
    )
    visual(
        "machine_learning",
        "slicer",
        "Horizon",
        {"Values": [("dim_horizon", "horizon", False)]},
        500,
        600,
        450,
        100,
    )
    for i, name in enumerate(
        ["Bronze Records Global", "Invalid Observations Global", "New Delivery Authorities Global"]
    ):
        visual(
            "engineering",
            "card",
            name,
            {"Values": [("qa_summary", name, True)]},
            20 + i * 320,
            20,
            300,
            120,
        )
    visual(
        "engineering",
        "tableEx",
        "Financial eligibility; no authoritative delivery publication",
        {
            "Values": [
                ("dim_symbol", "symbol", False),
                *(
                    ("qa_summary", n, True)
                    for n in ["Eligible Returns", "Eligible Rolling Rows", "Eligible Fixed Rows"]
                ),
            ]
        },
        20,
        180,
        950,
        400,
    )
    visual(
        "volatility",
        "columnChart",
        "Eligible log returns; bins 0.0005",
        {
            "Category": [("returns", "return_bin", False)],
            "Y": [("qa_summary", "Eligible Returns", True)],
            "Series": [("dim_symbol", "symbol", False)],
        },
        20,
        250,
        450,
        200,
    )
    visual(
        "volatility",
        "lineChart",
        "Rolling sample SD; small multiples by H",
        {
            "Category": [("rolling", "window_end", False)],
            "Y": [("rolling", "rolling_return_volatility", False)],
            "Series": [("dim_symbol", "symbol", False)],
            "SmallMultiple": [("dim_horizon", "horizon", False)],
        },
        20,
        455,
        450,
        200,
    )
    visual(
        "volatility",
        "lineChart",
        "Fixed-window realized volatility by H",
        {
            "Category": [("fixed", "window_end", False)],
            "Y": [("fixed", "realized_volatility", False)],
            "Series": [("dim_symbol", "symbol", False)],
            "SmallMultiple": [("dim_horizon", "horizon", False)],
        },
        500,
        455,
        450,
        200,
    )
    visual(
        "machine_learning",
        "clusteredColumnChart",
        "Paired MAE by horizon and model",
        {
            "Category": [("dim_horizon", "horizon", False)],
            "Y": [("qa_summary", "Paired MAE", True)],
            "Series": [("dim_model", "model", False)],
        },
        20,
        20,
        450,
        200,
    )
    visual(
        "machine_learning",
        "clusteredColumnChart",
        "Paired RMSE by horizon and model",
        {
            "Category": [("dim_horizon", "horizon", False)],
            "Y": [("qa_summary", "Paired RMSE", True)],
            "Series": [("dim_model", "model", False)],
        },
        500,
        20,
        450,
        200,
    )
    save(
        "project-evidence.json",
        dict(
            status="prepared_not_native_verified",
            pbix_created=False,
            tables=len(tables),
            measures=len(measures),
            relationships=len(relationships),
            input_files={n: sha(input_root / f"{n}.csv") for n in names},
        ),
    )
    if delivery_manifest is not None:
        pages.append("sectors")
        save(
            "LABGDD.Report/definition/pages/pages.json",
            {
                "$schema": base + "pagesMetadata/1.0.0/schema.json",
                "pageOrder": pages,
                "activePageName": "overview",
            },
        )
        save(
            "LABGDD.Report/definition/pages/sectors/page.json",
            {
                "$schema": base + "page/2.0.0/schema.json",
                "name": "sectors",
                "displayName": "Sector coverage | Declared research, not verified history",
                "displayOption": "FitToPage",
                "width": 1280,
                "height": 720,
            },
        )
        visual(
            "sectors",
            "tableEx",
            "Complete configured populations; unavailable financial metrics remain BLANK",
            {
                "Values": [
                    ("dim_sector", "sector", False),
                    ("dim_sector", "availability", False),
                    ("dim_sector", "expected_members", False),
                    ("dim_sector", "observed_members", False),
                ]
            },
            20,
            20,
            950,
            220,
        )
        visual(
            "sectors",
            "lineChart",
            "Sector portfolio RV; full population eligibility required",
            {
                "Category": [("sector_windows", "window_end", False)],
                "Y": [("qa_summary", "Sector Portfolio RV", True)],
                "Series": [("dim_sector", "sector", False)],
            },
            20,
            270,
            950,
            260,
        )
        visual(
            "sectors",
            "slicer",
            "Sector",
            {"Values": [("dim_sector", "sector", False)]},
            1000,
            30,
            250,
            230,
        )
        visual(
            "sectors",
            "slicer",
            "Horizon",
            {"Values": [("dim_horizon", "horizon", False)]},
            1000,
            290,
            250,
            170,
        )
        for page in pages[:-1]:
            visual(
                page,
                "slicer",
                "Sector",
                {"Values": [("dim_sector", "sector", False)]},
                1000,
                560,
                250,
                140,
            )
    for path in out.glob("LABGDD.Report/definition/pages/*/visuals/*/visual.json"):
        obj = json.loads(path.read_text(encoding="utf-8"))
        title = obj["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"]["expr"][
            "Literal"
        ]["Value"]
        if "Returns / rolling / fixed" in title:
            obj["position"].update(x=500, y=250, width=450, height=200)
        elif title == "'Horizon'" and "/volatility/" in path.as_posix():
            obj["position"].update(x=1000, y=550, width=250, height=150)
        elif "Paired model comparisons" in title:
            obj["position"].update(x=20, y=225, width=950, height=140)
        path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
    print(out)
    return out


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--delivery-manifest", type=Path)
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args()
    build(args.delivery_manifest, args.manifest_sha256)
