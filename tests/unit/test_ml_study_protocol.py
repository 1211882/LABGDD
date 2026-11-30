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


def test_independent_calendar_grid_and_request_storage_arithmetic() -> None:
    import math

    import exchange_calendars as xcals

    p = load()
    calendar = xcals.get_calendar("XNYS", start="2026-09-01", end="2026-11-27")
    sessions = calendar.sessions_in_range("2026-09-01", "2026-11-27")
    schedule = tuple(
        (str(d.date()), calendar.session_open(d).isoformat(), calendar.session_close(d).isoformat())
        for d in sessions
    )
    assert schedule == tuple(r[:3] for r in p.sessions)
    lengths = [
        (calendar.session_close(d) - calendar.session_open(d)).total_seconds() / 60
        for d in sessions
    ]
    assert len(lengths) == 62 and lengths.count(390) == 61 and lengths.count(210) == 1
    assert {"2026-09-07", "2026-11-26"}.isdisjoint(d[0] for d in schedule)
    assert dict((r[0], r[1][11:16]) for r in schedule)["2026-10-30"] == "13:30"
    assert dict((r[0], r[1][11:16]) for r in schedule)["2026-11-02"] == "14:30"
    assert schedule[-1][2][11:16] == "18:00"
    assert sum(lengths) * 30 == 720000
    assert sum(math.ceil(m * 30 / 10000) for m in lengths) == 123
    assert len(lengths) * 5 * 3 == p.max_http_attempts == 930
    assert 720000 * 0.5 / 1024**2 == pytest.approx(0.34332275390625)
    assert 720000 * 2 / 1024**2 == pytest.approx(1.373291015625)


def test_proposal_loader_does_not_write_or_authorize(monkeypatch: pytest.MonkeyPatch) -> None:
    def denied(*args: object, **kwargs: object) -> None:
        raise AssertionError("read-only protocol unexpectedly attempted a write")

    monkeypatch.setattr(Path, "write_bytes", denied)
    monkeypatch.setattr(Path, "write_text", denied)
    p = load()
    assert p.current_declared_membership_symbol_sessions == 30
    assert 30 * len(p.sessions) - p.current_declared_membership_symbol_sessions == 1830
    assert (
        not p.acquisition_authorized and not p.training_authorized and not p.publication_authorized
    )
