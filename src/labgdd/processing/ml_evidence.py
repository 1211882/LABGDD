"""Bounded read-only eligibility diagnostics through the existing approved ML file owner."""

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import UUID

from labgdd.config import Settings
from labgdd.ml.volatility import MLLineage
from labgdd.processing.ml_volatility import project_approved_ml_candidates
from labgdd.processing.sector_execution import _digest

if TYPE_CHECKING:
    from pyspark.sql import SparkSession


@dataclass(frozen=True, slots=True)
class PilotEligibilityAudit:
    lineage: MLLineage
    candidates: int
    mathematical_histories: int
    financial_targets: int
    strict_pit_features: int
    feature_reasons: tuple[tuple[str, int], ...]

    def __post_init__(self) -> None:
        if (
            self.lineage.input_authority != "approved_expected_gold"
            or any(
                type(v) is not int or v < 0 or v > self.candidates
                for v in (
                    self.candidates,
                    self.mathematical_histories,
                    self.financial_targets,
                    self.strict_pit_features,
                )
            )
            or self.strict_pit_features != 0
            or type(self.feature_reasons) is not tuple
            or len(self.feature_reasons) > 8
            or self.feature_reasons != tuple(sorted(self.feature_reasons))
            or len({key for key, _ in self.feature_reasons}) != len(self.feature_reasons)
            or any(
                type(key) is not str or not key or type(n) is not int or n < 0
                for key, n in self.feature_reasons
            )
            or sum(n for _, n in self.feature_reasons) != self.candidates
        ):
            raise ValueError("ML audit: contradictory aggregate evidence")

    @property
    def fingerprint(self) -> str:
        return _digest(asdict(self))


def audit_approved_ml_eligibility(
    spark: "SparkSession",
    settings: Settings,
    *,
    registry: Path,
    silver_registry: Path,
    research_reference: Path,
    dataset_version: str,
    run_id: UUID,
    manifest_sha256: str,
) -> PilotEligibilityAudit:
    from pyspark.sql import functions as F

    candidate = project_approved_ml_candidates(
        spark,
        settings,
        registry=registry,
        silver_registry=silver_registry,
        research_reference=research_reference,
        dataset_version=dataset_version,
        run_id=run_id,
        manifest_sha256=manifest_sha256,
    )
    rows = candidate.rows
    totals = rows.agg(
        F.count("*").alias("n"),
        F.sum(F.col("history_complete").cast("long")).alias("histories"),
        F.sum(F.col("target_eligible").cast("long")).alias("targets"),
        F.sum(F.col("feature_eligible").cast("long")).alias("pit"),
    ).first()
    if totals is None:
        raise ValueError("ML audit: missing aggregate result")
    # Only a bounded reason inventory and scalar counts reach the driver, never finance rows.
    grouped = rows.groupBy("feature_reason").count().limit(9).collect()
    if any(r.feature_reason is None for r in grouped):
        raise ValueError("ML audit: unknown availability unexpectedly eligible")
    reasons = tuple(sorted((str(r.feature_reason), int(r["count"])) for r in grouped))
    return PilotEligibilityAudit(
        candidate.lineage,
        int(totals.n),
        int(totals.histories or 0),
        int(totals.targets or 0),
        int(totals.pit or 0),
        reasons,
    )
