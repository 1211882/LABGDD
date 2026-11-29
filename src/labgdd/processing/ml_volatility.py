"""Native ML windows over independently expected slots; read-only approved file boundary."""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import UUID

from labgdd.adapters.bronze import sha256
from labgdd.adapters.gold import resolve_approved_gold
from labgdd.adapters.silver import resolve_approved_silver
from labgdd.config import Settings
from labgdd.ml.volatility import (
    DATASET_VERSION,
    FEATURE_NAMES,
    FEATURE_VERSION,
    HORIZONS,
    TARGET_VERSION,
    MLLineage,
)
from labgdd.processing.approved_sector import project_approved_expected_gold
from labgdd.processing.expected_gold import _source_sha256
from labgdd.sector_policy import PublicationSourceIdentity, _canonical

if TYPE_CHECKING:
    from pyspark.sql import DataFrame, SparkSession
    from pyspark.sql.types import StructType


def ml_session_schema() -> "StructType":
    from pyspark.sql.types import BooleanType, StringType, StructField, StructType, TimestampType

    return StructType(
        [
            StructField(n, t, False)
            for n, t in (
                ("symbol", StringType()),
                ("session_id", StringType()),
                ("session_open", TimestampType()),
                ("session_close", TimestampType()),
                ("acquisition_scope", BooleanType()),
                ("expected_eligible", BooleanType()),
            )
        ]
    )


def ml_return_schema() -> "StructType":
    from pyspark.sql.types import (
        BooleanType,
        DoubleType,
        StringType,
        StructField,
        StructType,
        TimestampType,
    )

    return StructType(
        [
            StructField(n, t, nullable)
            for n, t, nullable in (
                ("symbol", StringType(), False),
                ("session_id", StringType(), False),
                ("return_end", TimestampType(), False),
                ("value", DoubleType(), True),
                ("eligible", BooleanType(), False),
                ("captured_at", TimestampType(), True),
                ("available_at", TimestampType(), True),
                ("reason", StringType(), True),
            )
        ]
    )


def transform_synthetic_ml(
    sessions: "DataFrame",
    observations: "DataFrame",
    lineage: MLLineage,
) -> "DataFrame":
    if (
        lineage.input_authority != "synthetic_fixture"
        or lineage.evidence_kind != "synthetic_fixture"
    ):
        raise ValueError("ml: public frame transform is synthetic-only")
    return _transform(sessions, observations, lineage)


def _transform(sessions: "DataFrame", observations: "DataFrame", lineage: MLLineage) -> "DataFrame":
    from pyspark.sql import Window
    from pyspark.sql import functions as F

    if (
        sessions.sparkSession is not observations.sparkSession
        or sessions.sparkSession.conf.get("spark.sql.session.timeZone") != "UTC"
    ):
        raise ValueError("ml: shared UTC Spark session required")
    for frame, schema in ((sessions, ml_session_schema()), (observations, ml_return_schema())):
        if [(f.name, f.dataType) for f in frame.schema] != [(f.name, f.dataType) for f in schema]:
            raise ValueError("ml: incorrect Spark input schema")
    bad = F.lit(False)
    for field in ml_session_schema():
        bad = bad | F.col(field.name).isNull()
    bad = (
        bad
        | (~F.col("symbol").rlike(r"^[A-Z][A-Z0-9.]{0,15}$"))
        | (F.col("session_close") <= F.col("session_open"))
        | (F.col("session_open") != F.date_trunc("minute", F.col("session_open")))
        | (F.col("session_close") != F.date_trunc("minute", F.col("session_close")))
        | (~F.col("session_id").rlike(r"^\d{4}-\d{2}-\d{2}$"))
    )
    bad = bad | ~F.col("session_id").eqNullSafe(F.date_format("session_open", "yyyy-MM-dd"))
    bad = bad | ~F.date_format("session_close", "yyyy-MM-dd").eqNullSafe(F.col("session_id"))
    if (
        sessions.filter(bad).limit(1).count()
        or sessions.groupBy("symbol", "session_id").count().filter("count != 1").limit(1).count()
    ):
        raise ValueError("ml: invalid or duplicate expected sessions")
    if (
        observations.groupBy("symbol", "session_id", "return_end")
        .count()
        .filter("count != 1")
        .limit(1)
        .count()
    ):
        raise ValueError("ml: duplicate return keys")
    checked = observations.join(sessions, ["symbol", "session_id"], "left")
    bad = (
        F.col("session_open").isNull()
        | F.col("return_end").isNull()
        | F.col("eligible").isNull()
        | F.col("symbol").isNull()
        | F.col("session_id").isNull()
        | (F.col("return_end") <= F.col("session_open"))
        | (F.col("return_end") > F.col("session_close"))
        | (F.col("return_end") != F.date_trunc("minute", F.col("return_end")))
        | (
            F.col("eligible")
            & (
                (F.col("return_end") == F.col("session_open") + F.expr("INTERVAL 1 MINUTE"))
                | F.col("value").isNull()
                | F.isnan("value")
                | F.col("value").isin(float("inf"), float("-inf"))
                | F.col("reason").isNotNull()
            )
        )
        | (
            ~F.col("eligible")
            & (F.col("value").isNotNull() | F.col("reason").isNull() | (F.trim("reason") == ""))
        )
    )
    for name in ("captured_at", "available_at"):
        bad = bad | (F.col(name).isNotNull() & (F.col(name) < F.col("return_end")))
    bad = bad | (
        F.col("captured_at").isNotNull()
        & F.col("available_at").isNotNull()
        & (F.col("available_at") < F.col("captured_at"))
    )
    if checked.filter(bad).limit(1).count():
        raise ValueError("ml: contradictory, foreign or off-grid return/availability")
    grid = sessions.withColumn(
        "origin",
        F.explode(
            F.sequence(
                F.col("session_open") + F.expr("INTERVAL 1 MINUTE"),
                F.col("session_close"),
                F.expr("INTERVAL 1 MINUTE"),
            )
        ),
    )
    frame = grid.join(
        observations.withColumnRenamed("return_end", "origin"),
        ["symbol", "session_id", "origin"],
        "left",
    )
    ordered = Window.partitionBy("symbol", "session_id").orderBy("origin")
    w60 = ordered.rowsBetween(-59, 0)
    frame = (
        frame.withColumn(
            "_minute", (F.col("origin").cast("long") - F.col("session_open").cast("long")) / 60
        )
        .withColumn("missing_feature_returns", 60 - F.count("value").over(w60))
        .withColumn(
            "history_complete", (F.col("_minute") >= 61) & (F.col("missing_feature_returns") == 0)
        )
        .withColumn(
            "feature_available_at",
            F.when(
                F.col("history_complete") & (F.count("available_at").over(w60) == 60),
                F.max("available_at").over(w60),
            ),
        )
        .withColumn("_availability_complete", F.count("available_at").over(w60) == 60)
    )
    reason = (
        F.when(~F.col("acquisition_scope"), "outside_acquisition_scope")
        .when(~F.col("expected_eligible"), "ineligible_expected_session")
        .when(F.col("_minute") < 61, "insufficient_history")
        .when(F.col("missing_feature_returns") != 0, "incomplete_feature_window")
        .when(~F.col("_availability_complete"), "feature_availability_unverified")
        .when(F.col("feature_available_at") > F.col("origin"), "feature_available_after_origin")
    )
    frame = frame.withColumn("feature_reason", reason).withColumn(
        "feature_eligible", F.col("feature_reason").isNull()
    )
    frame = frame.withColumn("lag_return_1", F.col("value"))
    for h in HORIZONS:
        w = ordered.rowsBetween(-(h - 1), 0)
        frame = frame.withColumn(f"lag_rvar_{h}", F.sum(F.col("value") * F.col("value")).over(w))
        frame = frame.withColumn(f"lag_rv_{h}", F.sqrt(F.col(f"lag_rvar_{h}")))
    w5 = ordered.rowsBetween(-4, 0)
    frame = (
        frame.withColumn("mean_return_5", F.avg("value").over(w5))
        .withColumn("sample_sd_return_5", F.stddev_samp("value").over(w5))
        .withColumn(
            "session_fraction",
            (F.col("origin").cast("long") - F.col("session_open").cast("long"))
            / (F.col("session_close").cast("long") - F.col("session_open").cast("long")),
        )
    )
    frame = frame.withColumn(
        "features",
        F.array(
            *(F.when(F.col("feature_eligible"), F.col(n)).cast("double") for n in FEATURE_NAMES)
        ),
    )
    outputs = []
    for h in HORIZONS:
        future = ordered.rowsBetween(1, h)
        out = (
            frame.withColumn("horizon", F.lit(h))
            .withColumn("target_start", F.col("origin") + F.expr("INTERVAL 1 MINUTE"))
            .withColumn("target_end", F.col("origin") + F.expr(f"INTERVAL {h} MINUTES"))
        )
        reason = (
            F.when(~F.col("acquisition_scope"), "outside_acquisition_scope")
            .when(~F.col("expected_eligible"), "ineligible_expected_session")
            .when(F.col("target_end") > F.col("session_close"), "target_crosses_session")
            .when(F.count("value").over(future) != h, "incomplete_target_window")
        )
        out = (
            out.withColumn("target_reason", reason)
            .withColumn("target_eligible", F.col("target_reason").isNull())
            .withColumn(
                "target",
                F.when(
                    F.col("target_eligible"),
                    F.sqrt(F.sum(F.col("value") * F.col("value")).over(future)),
                ),
            )
            .withColumn(
                "target_available_at",
                F.when(
                    F.col("target_eligible") & (F.count("available_at").over(future) == h),
                    F.max("available_at").over(future),
                ),
            )
        )
        outputs.append(out)
    result = outputs[0]
    for other in outputs[1:]:
        result = result.unionByName(other)
    result = result.withColumn(
        "feature_window_start", F.col("origin") - F.expr("INTERVAL 60 MINUTES")
    ).withColumn("feature_window_end", F.col("origin"))
    metadata = {
        "dataset_id": lineage.dataset_id,
        "dataset_version": DATASET_VERSION,
        "lineage_sha256": lineage.fingerprint,
        "input_gold_dataset": lineage.source.dataset_version,
        "input_gold_run": str(lineage.source.run_id),
        "input_gold_manifest_sha256": lineage.source.manifest_sha256,
        "feature_version": FEATURE_VERSION,
        "target_version": TARGET_VERSION,
        "measurement_version": "2.0.0",
        "research_sha256": lineage.research_sha256,
        "expected_plan_sha256": lineage.expected_plan_sha256,
        "calendar_json": lineage.calendar_json,
        "input_processing_sha256": lineage.input_processing_sha256,
        "input_configuration_sha256": lineage.input_configuration_sha256,
        "authority_registry_sha256": lineage.authority_registry_sha256,
        "ml_processing_sha256": lineage.ml_processing_sha256,
        "input_authority": lineage.input_authority,
        "evidence_kind": lineage.evidence_kind,
        "publication_status": "not_published",
    }
    for name, value in metadata.items():
        result = result.withColumn(name, F.lit(value))
    result = result.withColumn(
        "sample_id",
        F.sha2(
            F.concat_ws(
                "|",
                F.lit("ml-sample-identity-v1"),
                F.col("dataset_id"),
                F.col("symbol"),
                F.col("session_id"),
                F.concat(F.date_format("origin", "yyyy-MM-dd'T'HH:mm:ss.SSSSSS"), F.lit("+00:00")),
                F.col("horizon").cast("string"),
            ),
            256,
        ),
    )
    bad_output = F.isnan("target") | F.col("target").isin(float("inf"), float("-inf"))
    bad_output = bad_output | F.exists(
        "features", lambda x: F.isnan(x) | x.isin(float("inf"), float("-inf"))
    )
    if result.filter(bad_output).limit(1).count():
        raise ValueError("ml: non-finite financial feature or target")
    return result.select(
        *metadata.keys(),
        "sample_id",
        "symbol",
        "session_id",
        "origin",
        "horizon",
        "session_open",
        "session_close",
        "feature_window_start",
        "feature_window_end",
        "target_start",
        "target_end",
        "features",
        "feature_eligible",
        "feature_reason",
        "history_complete",
        "missing_feature_returns",
        "target",
        "target_eligible",
        "target_reason",
        "target_available_at",
        "feature_available_at",
    )


@dataclass(frozen=True)
class MLCandidates:
    lineage: MLLineage
    rows: "DataFrame"


def project_approved_ml_candidates(
    spark: "SparkSession",
    settings: Settings,
    *,
    registry: Path,
    silver_registry: Path,
    research_reference: Path,
    dataset_version: str,
    run_id: UUID,
    manifest_sha256: str,
) -> MLCandidates:
    """File-owning exact Expected Gold v2 integration; never assumes historical availability."""
    from pyspark import StorageLevel
    from pyspark.sql import functions as F

    before = _source_sha256()
    fingerprints = tuple(sha256(p) for p in (registry, silver_registry, research_reference))
    projection = project_approved_expected_gold(
        spark,
        settings,
        registry=registry,
        silver_registry=silver_registry,
        research_reference=research_reference,
        dataset_version=dataset_version,
        run_id=run_id,
        manifest_sha256=manifest_sha256,
    )
    m = projection.gold.metadata
    lineage = MLLineage(
        PublicationSourceIdentity(dataset_version, run_id, manifest_sha256),
        "approved_expected_gold",
        str(m["research_reference_sha256"]),
        str(m["approved_expected_plan_sha256"]),
        _canonical(
            {
                "provider": m["calendar_provider"],
                "version": m["calendar_version"],
                "calendar": m["calendar_name"],
                "timezone": m["calendar_timezone"],
                "tzdata_version": m["tzdata_version"],
                "schedule_sha256": m["schedule_sha256"],
            }
        ),
        str(m["processing_source_sha256"]),
        str(m["configuration_sha256"]),
        fingerprints[0],
        before,
        evidence_kind=str(m.get("evidence_kind", "unspecified")),
    )
    pop = projection.population
    eligible = F.col("session_membership_status") == "full_session"
    # Source Gold financial eligibility is never upgraded or historically downgraded.
    if m["eligibility_policy"] == "verified_historical_applicability":
        eligible = (
            eligible
            & (F.col("historical_listing_status") == "verified")
            & (F.col("entity_identity_status") == "verified")
            & (F.col("sector_classification_status") == "independently_verified")
        )
    sessions = pop.withColumn("expected_eligible", eligible).select(
        *ml_session_schema().fieldNames()
    )
    observations = projection.returns.select(
        "symbol",
        "session_id",
        "return_end",
        F.col("close_to_close_log_return").alias("value"),
        F.col("financial_eligible").alias("eligible"),
        F.lit(None).cast("timestamp").alias("captured_at"),
        F.lit(None).cast("timestamp").alias("available_at"),
        F.col("individual_reason").alias("reason"),
    )
    rows = _transform(sessions, observations, lineage).localCheckpoint(
        eager=True, storageLevel=StorageLevel.DISK_ONLY
    )
    fresh = resolve_approved_gold(registry, settings.data_root, dataset_version, run_id)
    upstream = resolve_approved_silver(
        silver_registry,
        settings.data_root,
        str(m["silver_dataset_version"]),
        UUID(str(m["silver_run_id"])),
    )
    if (
        fresh.manifest_sha256 != manifest_sha256
        or upstream.manifest_sha256 != m["silver_manifest_sha256"]
        or fingerprints != tuple(sha256(p) for p in (registry, silver_registry, research_reference))
        or before != _source_sha256()
    ):
        raise ValueError("ml: authority/research/implementation changed during projection")
    return MLCandidates(lineage, rows)
