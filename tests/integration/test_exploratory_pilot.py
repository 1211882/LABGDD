"""Offline exploratory wrapper tests. Fake responses never become real results."""

import json
import shutil
from dataclasses import replace
from pathlib import Path

import pytest

from labgdd.adapters.alpaca import AcquisitionError, AlpacaREST, Credentials
from labgdd.adapters.bronze import sha256
from labgdd.historical_config import HistoricalRequest
from labgdd.ml.acquisition_execution import RuntimeLimits, _Budget
from scripts import acquire_exploratory_pilot as exploratory
from tests.integration.test_acquisition_execution import FakeClock, Stream, Transport
from tests.unit.test_acquisition_readiness import ROOT, payload


@pytest.fixture
def budget(tmp_path: Path) -> _Budget:
    return _Budget(RuntimeLimits(), FakeClock(), lambda: False, tmp_path)


def test_raw_attempt_and_single_retry_owner(budget: _Budget) -> None:
    transport = Transport([Stream(b"limited", 429, {"retry-after": "1"}), Stream(b"exact")])
    adapter = exploratory.BoundedHTTP(transport, budget)
    client = AlpacaREST(Credentials("dummy", "dummy"), adapter, budget.sleep)
    from datetime import UTC, date, datetime

    from labgdd.historical_config import HistoricalRequest

    request = HistoricalRequest(
        "fixture",
        ("AAPL",),
        datetime(2026, 9, 15, 13, 30, tzinfo=UTC),
        datetime(2026, 9, 15, 20, tzinfo=UTC),
        date(2026, 9, 15),
        max_pages=5,
    )
    result = client.fetch(request, None)
    assert result.body == b"exact"
    assert budget.attempts == 2 and budget.pages == 1 and client.attempts == 2
    assert (budget.root / "attempt-001.body").read_bytes() == b"limited"
    assert (budget.root / "attempt-002.body").read_bytes() == b"exact"


@pytest.mark.parametrize("field", ["max_attempts", "max_pages"])
def test_attempt_page_caps_stop_before_dispatch(budget: _Budget, field: str) -> None:
    budget.limits = replace(budget.limits, **{field: 1})
    transport = Transport([Stream(b"first"), Stream(b"never")])
    http = exploratory.BoundedHTTP(transport, budget)
    http({}, {}, 15)
    with pytest.raises(AcquisitionError):
        http({}, {}, 15)
    assert len(transport.calls) == 1


def test_receive_cap_preserves_partial_bytes(budget: _Budget) -> None:
    budget.limits = replace(budget.limits, max_received_bytes=4, max_response_bytes=4)
    http = exploratory.BoundedHTTP(Transport([Stream(b"oversized")]), budget)
    with pytest.raises(AcquisitionError, match="received_byte_budget"):
        http({}, {}, 15)
    assert budget.received == 4
    assert (budget.root / "pending-attempt-001.body").read_bytes() == b"over"


def test_time_cap_stops_before_transport(budget: _Budget) -> None:
    budget.clock.sleep(1201)
    transport = Transport([Stream(b"never")])
    with pytest.raises(AcquisitionError, match="duration_budget"):
        exploratory.BoundedHTTP(transport, budget)({}, {}, 15)
    assert not transport.calls


@pytest.mark.parametrize("flags", [{}, {"authorized": True}, {"account_rights_confirmed": True}])
def test_explicit_intent_required_before_effects(tmp_path: Path, flags: dict[str, bool]) -> None:
    with pytest.raises(PermissionError):
        exploratory.run(tmp_path, "fixture", "fixture-reference", **flags)
    assert not list(tmp_path.iterdir())


def test_two_request_capture_and_checksums(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    shutil.copytree(ROOT / "config", tmp_path / "config")
    monkeypatch.setattr(exploratory, "load_credentials", lambda _: Credentials("dummy", "dummy"))

    def fake_transport(
        requests: tuple[HistoricalRequest, ...], credentials: Credentials
    ) -> Transport:
        return Transport(
            [
                Stream(
                    json.dumps(
                        {"bars": payload(r.symbols, r.start, 2), "next_page_token": None}
                    ).encode()
                )
                for r in requests
            ]
        )

    monkeypatch.setattr(exploratory, "AlpacaStreamTransport", fake_transport)
    result = exploratory.run(
        tmp_path,
        "fixture",
        "offline-fixture-not-real",
        authorized=True,
        account_rights_confirmed=True,
    )
    root = Path(str(result["root"]))
    document = json.loads((root / "exploratory-manifest.json").read_text())
    assert result["status"] == "complete" and result["http_attempts"] == 2
    assert document["evidence_kind"] == "exploratory_provider_capture"
    assert document["execution_authorized"] is False
    assert document["publication_authorized"] is False and document["strict_pit_ready"] is False
    assert len(document["manifests"]) == 2
    for artifact in document["artifacts"]:
        assert sha256(root / artifact["path"]) == artifact["sha256"]
    child = json.loads((root / document["manifests"][0]["path"]).read_text())
    assert child["observations"] == 4 and child["invalid_observations"] == 0
    pin = sha256(root / "exploratory-manifest.json")
    with pytest.raises(FileExistsError):
        from uuid import UUID

        from labgdd.adapters.bronze import BronzeAcquisition

        BronzeAcquisition(root, child["dataset_version"], UUID(child["acquisition_id"]), {})
    assert sha256(root / "exploratory-manifest.json") == pin


def test_provider_denial_stops_without_second_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shutil.copytree(ROOT / "config", tmp_path / "config")
    monkeypatch.setattr(exploratory, "load_credentials", lambda _: Credentials("dummy", "dummy"))
    transport = Transport([Stream(b'{"message":"fixture-denial"}', 403)])
    monkeypatch.setattr(exploratory, "AlpacaStreamTransport", lambda *a: transport)
    result = exploratory.run(
        tmp_path,
        "fixture",
        "offline-fixture-not-real",
        authorized=True,
        account_rights_confirmed=True,
    )
    root = Path(str(result["root"]))
    document = json.loads((root / "exploratory-manifest.json").read_text())
    assert result["status"] == "partial" and result["http_attempts"] == 1
    assert document["error"] == "http_403" and document["logical_requests"] == 1
    assert (root / "attempt-001.body").read_bytes() == b'{"message":"fixture-denial"}'
    assert len(transport.calls) == 1


def test_exploratory_flags_do_not_enable_production() -> None:
    from labgdd.ml.acquisition_pilot import execute_production

    with pytest.raises(PermissionError):
        execute_production(authorized=True, account_rights_confirmed=True)


@pytest.mark.parametrize(
    "relative", [r"bronze\dataset\manifest.json", "bronze/dataset/manifest.json"]
)
def test_offline_reader_resolves_host_relative_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, relative: str
) -> None:
    from uuid import uuid4

    from scripts import process_exploratory_pilot as processing

    identity = uuid4()
    root = tmp_path / f"execution={identity}"
    child = root / "bronze/dataset/manifest.json"
    child.parent.mkdir(parents=True)
    child.write_text("{}")  # Deliberately incompatible fixture; must be found before validation.
    (root / "exploratory-manifest.json").write_text(
        json.dumps(
            {
                "status": "complete",
                "evidence_kind": "exploratory_provider_capture",
                "execution_authorized": False,
                "publication_authorized": False,
                "artifacts": [],
                "manifests": [{"path": relative, "sha256": sha256(child)}],
            }
        )
    )
    monkeypatch.setattr(
        "sys.argv", ["processing", "--data-root", str(tmp_path), "--execution-id", str(identity)]
    )
    with pytest.raises(ValueError, match="incompatible or incomplete manifest"):
        processing.main()


@pytest.mark.parametrize(
    "relative", [r"C:\foreign\manifest.json", "../manifest.json", "/manifest.json"]
)
def test_offline_reader_rejects_escape_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, relative: str
) -> None:
    from uuid import uuid4

    from scripts import process_exploratory_pilot as processing

    identity = uuid4()
    root = tmp_path / f"execution={identity}"
    root.mkdir()
    (root / "exploratory-manifest.json").write_text(
        json.dumps(
            {
                "status": "complete",
                "evidence_kind": "exploratory_provider_capture",
                "execution_authorized": False,
                "publication_authorized": False,
                "artifacts": [],
                "manifests": [{"path": relative, "sha256": "0" * 64}],
            }
        )
    )
    monkeypatch.setattr(
        "sys.argv", ["processing", "--data-root", str(tmp_path), "--execution-id", str(identity)]
    )
    with pytest.raises(ValueError, match="unsafe_capture_manifest_path"):
        processing.main()


def test_explicit_child_environment_loading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("ALPACA_API_KEY", raising=False)
    monkeypatch.delenv("ALPACA_API_SECRET", raising=False)
    (tmp_path / ".env").write_text(
        'ALPACA_API_KEY="fixture-key"\nALPACA_API_SECRET=fixture-secret\n'
    )
    credentials = exploratory.load_credentials(tmp_path)
    assert credentials.key == "fixture-key" and credentials.secret == "fixture-secret"
    assert "fixture-secret" not in repr(credentials)


@pytest.mark.parametrize(
    "text",
    [
        "ALPACA_API_KEY=\nALPACA_API_SECRET=fixture-secret\n",
        "ALPACA_API_KEY=fixture-key\nALPACA_API_KEY=other\nALPACA_API_SECRET=fixture-secret\n",
        'ALPACA_API_KEY=" "\nALPACA_API_SECRET=fixture-secret\n',
    ],
)
def test_credential_loader_rejects_empty_and_duplicate_lines(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    monkeypatch.delenv("ALPACA_API_KEY", raising=False)
    monkeypatch.delenv("ALPACA_API_SECRET", raising=False)
    (tmp_path / ".env").write_text(text)
    with pytest.raises(ValueError):
        exploratory.load_credentials(tmp_path)
