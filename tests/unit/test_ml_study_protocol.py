"""Unapproved study scope cannot extend the existing one-session membership silently."""

from dataclasses import replace
from pathlib import Path

import pytest

from labgdd.ml.research_protocol import HistoricalStudyProposal, load_study_proposal

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL = ROOT / "config/ml_historical_protocol.proposed.toml"


def load(path: Path = PROPOSAL) -> HistoricalStudyProposal:
    return load_study_proposal(
        path,
        settings_path=ROOT / "config/project.toml",
        research_reference=ROOT / "config/research_universe.toml",
    )


def test_exact_proposed_calendar_population_and_membership_limits() -> None:
    p = load()
    assert len(p.population) == 6 and all(len(symbols) == 5 for _, symbols in p.population)
    assert (
        len(p.sessions) == 62 and p.proposed_symbol_minutes == 720000 and p.max_http_attempts == 930
    )
    assert {
        role: sum(r[3] == role for r in p.sessions) for role in ("train", "validation", "test")
    } == {"train": 33, "validation": 10, "test": 19}
    assert p.current_declared_membership_symbol_sessions == 30 and p.membership_extension_required
    assert (
        not p.acquisition_authorized and not p.training_authorized and not p.publication_authorized
    )
    assert p.fingerprint == load().fingerprint


@pytest.mark.parametrize(
    "before,after",
    [
        ('status = "proposed_not_authorized"', 'status = "approved"'),
        ('decision_policy = "pending_independent_review"', 'decision_policy = "bar_close"'),
        ("max_pages_per_session = 5", "max_pages_per_session = 6"),
        ("max_attempts_per_page = 3", "max_attempts_per_page = true"),
        ("horizons = [5, 15, 30, 60]", "horizons = [5, 15, 30, 30]"),
        ('train_end = "2026-10-16"', 'train_end = "2026-10-20"'),
        ('validation_start = "2026-10-19"', 'validation_start = "2026-10-20"'),
        (
            'schedule_sha256 = "edbd70ec1d64a3a788450f96d4d185072ea32b9ad945d4cf05f4ee0df1289c2c"',
            'schedule_sha256 = "' + "0" * 64 + '"',
        ),
        (
            'membership_scope = "pending_new_versioned_research_assumption"',
            'membership_scope = "verified"',
        ),
    ],
)
def test_unsafe_or_inconsistent_proposal_is_rejected(
    tmp_path: Path, before: str, after: str
) -> None:
    path = tmp_path / "proposal.toml"
    path.write_text(PROPOSAL.read_text(encoding="utf-8").replace(before, after), encoding="utf-8")
    with pytest.raises(ValueError):
        load(path)


def test_unknown_fields_and_forged_counts_are_rejected(tmp_path: Path) -> None:
    path = tmp_path / "proposal.toml"
    path.write_text(PROPOSAL.read_text(encoding="utf-8") + "unexpected = true\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load(path)
    p = load()
    with pytest.raises(ValueError):
        replace(p, proposed_symbol_minutes=1)
    with pytest.raises(ValueError):
        replace(p, max_http_attempts=1)


def test_holdout_partition_cannot_be_relabelled_as_training() -> None:
    p = load()
    changed = tuple((*r[:3], "train") if r[3] == "test" else r for r in p.sessions)
    with pytest.raises(ValueError):
        replace(p, sessions=changed)
