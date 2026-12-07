"""Explicit proposed pilot scope; execution requires separately provisioned trusted approval."""

import tomllib
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

from labgdd.historical_config import HistoricalRequest
from labgdd.ml.acquisition_plan import AcquisitionPlan
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import _sha

if TYPE_CHECKING:
    from labgdd.ml.acquisition_production import ProductionResult

REQUIREMENTS = (
    "exact_inventory",
    "provider_entitlement_licensing",
    "cost_exposure",
    "runtime_ceilings",
    "research_use",
    "membership_status",
    "output_location",
    "immutable_policy",
    "availability_limitations",
    "correction_reacquisition",
    "responsible_operator",
    "execution_authorization",
)


@dataclass(frozen=True, slots=True)
class PilotSelection:
    sessions: tuple[str, ...]
    symbols: tuple[str, ...]
    purpose: str = "infrastructure_verification"
    status: str = "proposed_not_authorized"

    def __post_init__(self) -> None:
        if (
            type(self.sessions) is not tuple
            or not 1 <= len(self.sessions) <= 2
            or self.sessions != tuple(sorted(set(self.sessions)))
            or type(self.symbols) is not tuple
            or not 1 <= len(self.symbols) <= 5
            or self.symbols != tuple(sorted(set(self.symbols)))
            or self.purpose != "infrastructure_verification"
            or self.status != "proposed_not_authorized"
        ):
            raise ValueError("pilot: invalid explicit proposed selection")


@dataclass(frozen=True, slots=True)
class PilotRequest:
    parent_request_id: str
    pilot_sha256: str
    request: HistoricalRequest
    session_calendar_sha256: str

    @property
    def expected_slots(self) -> int:
        return int((self.request.end - self.request.start).total_seconds() // 60) * len(
            self.request.symbols
        )

    @property
    def request_id(self) -> str:
        return _digest(("ml-pilot-request-v1", asdict(self)))


@dataclass(frozen=True, slots=True)
class PilotPlan:
    parent: AcquisitionPlan
    selection: PilotSelection

    def __post_init__(self) -> None:
        labels = {r[0]: r[3] for r in self.parent.study.sessions}
        symbols = {s for _, ss in self.parent.study.population for s in ss}
        if (
            any(labels.get(s) not in {"train", "validation"} for s in self.selection.sessions)
            or not set(self.selection.symbols) <= symbols
            or self.parent.study.processing_source_sha256 != _source_sha256()
        ):
            raise ValueError("pilot: foreign source/symbol/session or holdout scope")

    @property
    def fingerprint(self) -> str:
        return _digest(("ml-acquisition-pilot-v1", self.parent.fingerprint, asdict(self.selection)))

    @property
    def requests(self) -> tuple[PilotRequest, ...]:
        return tuple(
            PilotRequest(
                u.request_id,
                self.fingerprint,
                replace(
                    u.request,
                    symbols=self.selection.symbols,
                    dataset_version="mlpilot-"
                    + u.session_id.replace("-", "")
                    + "-"
                    + self.fingerprint[:12],
                ),
                u.session_calendar_sha256,
            )
            for u in self.parent.requests
            if u.session_id in self.selection.sessions
        )

    def document(self) -> dict[str, object]:
        return {
            "schema_version": "ml-acquisition-pilot-v1",
            "status": "proposed_not_authorized",
            "parent_plan_sha256": self.parent.fingerprint,
            "parent_scope_sha256": self.parent.scope.fingerprint,
            "parent_scope_version": self.parent.scope.universe.membership_version,
            "membership_status": self.parent.scope.status,
            "pilot_sha256": self.fingerprint,
            "selection": asdict(self.selection),
            "requests": tuple({"request_id": r.request_id, **asdict(r)} for r in self.requests),
            "execution_authorized": False,
            "membership_approved": False,
            "strict_pit_ready": False,
            "publication_authorized": False,
        }


def load_pilot(path: Path, parent: AcquisitionPlan) -> PilotPlan:
    d = tomllib.loads(path.read_text(encoding="utf-8"))
    if (
        set(d) != {"schema_version", "status", "purpose", "sessions", "symbols"}
        or d.pop("schema_version") != "ml-acquisition-pilot-v1"
        or type(d["sessions"]) is not list
        or type(d["symbols"]) is not list
    ):
        raise ValueError("pilot: unsupported selection configuration")
    return PilotPlan(
        parent, PilotSelection(tuple(d["sessions"]), tuple(d["symbols"]), d["purpose"], d["status"])
    )


def approval_checklist(
    pilot: PilotPlan, *, output_root: Path, limits_sha256: str
) -> dict[str, object]:
    if not _sha(limits_sha256):
        raise ValueError("pilot: invalid runtime limits identity")
    definition = {
        **pilot.document(),
        "runtime_limits_sha256": limits_sha256,
        "proposed_output_root": str(output_root.resolve()),
        "required_approvals": REQUIREMENTS,
        "blockers": REQUIREMENTS,
        "operational_owner": "unassigned",
        "provider_configuration": "unverified",
        "research_use": "retrospective_counterfactual_infrastructure_only",
        "production_trust_adapter": "unconfigured_requires_independent_linux_provisioning",
    }
    return {**definition, "decision_sha256": _digest(definition)}


def execute_production(*args: object, **kwargs: object) -> "ProductionResult":
    """Resolve only code-owned deployment trust; unconfigured releases always deny."""
    from labgdd.ml.acquisition_production import _entry

    return _entry(args, kwargs)
