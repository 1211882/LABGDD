"""Real test signatures and on-disk multi-process state; never production trust or data."""

import json
import multiprocessing
import os
import shutil
import sqlite3
import subprocess
from dataclasses import dataclass, replace
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from labgdd.adapters.alpaca import Credentials
from labgdd.ml import acquisition_production as prod
from labgdd.ml.acquisition_pilot import REQUIREMENTS
from labgdd.ml.pilot_release import NAMESPACE, ReleaseConfig, SignedReleaseStore, initialize_ledger
from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import _canonical
from tests.integration import test_acquisition_production as production_tests
from tests.integration.test_acquisition_production import Harness

h = production_tests.h


@dataclass
class Release:
    h: Harness
    config: ReleaseConfig
    key: Path
    ssh: Path

    def store(self) -> SignedReleaseStore:
        return SignedReleaseStore(
            self.config, _protected=False, _clock=self.h.clock.utc, _ssh_keygen=self.ssh
        )

    def payload(self, reference: str = "fixture-approval") -> dict[str, Any]:
        return {
            "schema_version": "ml-pilot-signed-release-v1",
            "reference": reference,
            "issuer": self.config.issuer,
            "operator": self.config.operator,
            "issued_at": (self.h.clock.base - timedelta(seconds=1)).isoformat(),
            "expires_at": (self.h.clock.base + timedelta(minutes=30)).isoformat(),
            "approvals": list(REQUIREMENTS),
            "review_reference": "synthetic-review",
            "binding": json.loads(_canonical(self.h.binding)),
            "binding_sha256": _digest(self.h.binding),
        }

    def sign(
        self, payload: dict[str, Any], *, key: Path | None = None, namespace: str = NAMESPACE
    ) -> None:
        path = self.config.release_root / (payload["reference"] + ".json")
        path.write_bytes((_canonical(payload) + "\n").encode())
        signature = path.with_suffix(".json.sig")
        if signature.exists():
            signature.unlink()  # Fixture signature only, under this test's temporary root.
        subprocess.run(
            [str(self.ssh), "-Y", "sign", "-f", str(key or self.key), "-n", namespace, str(path)],
            check=True,
            capture_output=True,
        )

    def services(self) -> prod._Services:
        release = self

        class FixtureAuthority:
            def verify(
                self, reference: str, *, execution_id: UUID | None, at: Any
            ) -> prod.Authorization:
                return release.store().verify(reference, 10001, execution_id)

            def consume(self, authorization: prod.Authorization, *, at: Any) -> UUID:
                grant, identity = release.store().consume(authorization.reference, 10001)
                assert grant == authorization
                return identity

        def credentials() -> Credentials:
            with sqlite3.connect(self.config.ledger) as db:
                assert db.execute("SELECT state FROM claims").fetchall() == [("consumed",)]
            self.h.effects.append("credentials")
            return Credentials("dummy-key", "dummy-secret")

        return replace(
            self.h.services(),
            authority=FixtureAuthority(),
            issuer=self.config.issuer,
            credentials=credentials,
        )


@pytest.fixture
def release(h: Harness, tmp_path: Path) -> Release:
    executable = shutil.which("ssh-keygen")
    assert executable is not None, "Dedicated authority test environment needs OpenSSH"
    ssh = Path(executable)
    key = tmp_path / "isolated-test-key"
    subprocess.run(
        [str(ssh), "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True, capture_output=True
    )
    signers = tmp_path / "allowed-signers"
    signers.write_text(
        f'fixture-issuer namespaces="{NAMESPACE}" ' + key.with_suffix(".pub").read_text(),
        encoding="utf-8",
    )
    folder = tmp_path / "releases"
    folder.mkdir()
    ledger = tmp_path / "state.sqlite"
    initialize_ledger(ledger, "fixture-ledger-instance")
    h.intent = replace(h.intent, operator="uid:10001")
    _, binding, _ = prod._prepare(h.intent)
    h.binding = binding
    config = ReleaseConfig(
        "fixture-issuer",
        10001,
        str(binding["source_sha256"]),
        "fixture-ledger-instance",
        signers,
        folder,
        ledger,
        "synthetic-review",
    )
    result = Release(h, config, key, ssh)
    result.sign(result.payload())
    return result


def test_real_signature_complete_capture_and_restart_replay(release: Release) -> None:
    r = release
    result = prod._execute_authorized(r.h.intent, r.services())
    assert result.status == "complete", result.error
    assert result.inspection is not None
    assert result.inspection["evidence_kind"] == "production_equivalent_fixture"
    assert len(r.h.factory.connections) == 2
    assert result.execution.manifest is not None
    pin = result.execution.manifest.read_bytes()
    with pytest.raises(PermissionError):
        prod._execute_authorized(r.h.intent, r.services())  # Reopened durable store, not memory.
    assert len(r.h.factory.connections) == 2 and result.execution.manifest.read_bytes() == pin


@pytest.mark.parametrize(
    "case",
    [
        "signature",
        "key",
        "namespace",
        "inventory",
        "source",
        "budget",
        "output",
        "operator",
        "expired",
        "revoked",
        "replayed",
        "missing_state",
        "wrong_instance",
        "corrupt_state",
    ],
)
def test_signed_failures_deny_without_credentials_or_dispatch(release: Release, case: str) -> None:
    r = release
    p = r.payload()
    if case == "signature":
        path = r.config.release_root / "fixture-approval.json"
        path.write_bytes(path.read_bytes() + b" ")
    elif case == "key":
        other = r.key.parent / "foreign-test-key"
        subprocess.run(
            [str(r.ssh), "-q", "-t", "ed25519", "-N", "", "-f", str(other)],
            check=True,
            capture_output=True,
        )
        r.sign(p, key=other)
    elif case == "namespace":
        r.sign(p, namespace="other-purpose")
    elif case in {"inventory", "source", "budget", "output", "operator"}:
        if case == "inventory":
            p["binding"]["pilot"]["selection"]["symbols"] = ["AAPL", "NVDA"]
        elif case == "source":
            p["binding"]["source_sha256"] = "0" * 64
        elif case == "budget":
            p["binding"]["limits"]["max_attempts"] = 29
        elif case == "output":
            p["binding"]["output_root"] += "/foreign"
        else:
            p["operator"] = "uid:10002"
        p["binding_sha256"] = _digest(p["binding"])
        r.sign(p)
    elif case == "expired":
        p["expires_at"] = (r.h.clock.base - timedelta(microseconds=1)).isoformat()
        r.sign(p)
    elif case == "revoked":
        r.store().revoke("fixture-approval")
    elif case == "replayed":
        r.store().consume("fixture-approval", 10001)
    elif case == "missing_state":
        r.config.ledger.unlink()
    elif case == "wrong_instance":
        r.config = replace(r.config, ledger_instance="foreign-instance")
    else:
        r.config.ledger.write_bytes(b"corrupt-test-state")
    with pytest.raises((PermissionError, ValueError)):
        prod._execute_authorized(r.h.intent, r.services())
    assert r.h.effects == [] and r.h.factory.connections == []
    assert not r.h.intent.output_root.exists()


def _consume_process(config: ReleaseConfig, ssh: Path, gate: Any, queue: Any) -> None:
    gate.wait()
    try:
        _, identity = SignedReleaseStore(config, _protected=False, _ssh_keygen=ssh).consume(
            "fixture-approval", 10001
        )
        queue.put(str(identity))
    except Exception:
        queue.put("denied")


def _interrupted_process(config: ReleaseConfig, ssh: Path) -> None:
    def stop() -> None:
        os._exit(79)

    SignedReleaseStore(config, _protected=False, _ssh_keygen=ssh, _after_reservation=stop).consume(
        "fixture-approval", 10001
    )


def test_actual_concurrent_processes_consume_once(release: Release) -> None:
    ctx = multiprocessing.get_context("spawn")
    gate, queue = ctx.Event(), ctx.Queue()
    workers = [
        ctx.Process(target=_consume_process, args=(release.config, release.ssh, gate, queue))
        for _ in range(2)
    ]
    for worker in workers:
        worker.start()
    gate.set()
    answers = [queue.get(timeout=30) for _ in workers]
    for worker in workers:
        worker.join(timeout=30)
        assert worker.exitcode == 0
    assert answers.count("denied") == 1
    identity = UUID(next(a for a in answers if a != "denied"))
    assert identity.version == 4
    assert (
        release.store().verify("fixture-approval", 10001, identity).reference == "fixture-approval"
    )


def test_interrupted_reservation_survives_process_death(release: Release) -> None:
    worker = multiprocessing.get_context("spawn").Process(
        target=_interrupted_process, args=(release.config, release.ssh)
    )
    worker.start()
    worker.join(timeout=30)
    assert worker.exitcode == 79
    with sqlite3.connect(release.config.ledger) as db:
        assert db.execute("SELECT execution_id,state FROM claims").fetchall() == [
            (None, "reserved")
        ]
    with pytest.raises(PermissionError):
        release.store().verify("fixture-approval", 10001, None)
    with pytest.raises(PermissionError):
        release.store().consume("fixture-approval", 10001)


def test_new_signed_reference_recovers_with_new_uuid(release: Release) -> None:
    r = release
    _, first = r.store().consume("fixture-approval", 10001)
    r.store().revoke("fixture-approval")
    r.sign(r.payload("recovery-fixture"))
    _, second = r.store().consume("recovery-fixture", 10001)
    assert first != second and first.version == second.version == 4
    with pytest.raises(PermissionError):
        r.store().verify("fixture-approval", 10001, first)


@pytest.mark.parametrize("case", ["revocation", "expiry", "signature"])
def test_second_transaction_revalidates_and_preserves_reservation(
    release: Release, case: str
) -> None:
    r = release

    def interrupt() -> None:
        if case == "revocation":
            r.store().revoke("fixture-approval")
        elif case == "expiry":
            r.h.clock.base += timedelta(hours=2)
        else:
            path = r.config.release_root / "fixture-approval.json.sig"
            path.write_bytes(b"invalid-fixture-signature")

    store = SignedReleaseStore(
        r.config,
        _protected=False,
        _clock=r.h.clock.utc,
        _ssh_keygen=r.ssh,
        _after_reservation=interrupt,
    )
    with pytest.raises(PermissionError):
        store.consume("fixture-approval", 10001)
    with sqlite3.connect(r.config.ledger) as db:
        assert db.execute("SELECT execution_id,state FROM claims").fetchall() == [
            (None, "reserved")
        ]
    assert r.h.effects == [] and r.h.factory.connections == []


def test_authenticated_principal_cannot_be_a_caller_string(release: Release) -> None:
    with pytest.raises(PermissionError):
        release.store().verify("fixture-approval", 10002, None)
    assert release.h.effects == [] and release.h.factory.connections == []


def test_preflight_has_separate_unapproved_stages(release: Release) -> None:
    report = prod.operational_preflight(release.h.intent)
    stages = report["release_stages"]
    assert isinstance(stages, dict) and stages["technically_implemented"] is True
    assert stages["ready_to_execute"] is False and stages["external_approval"] == "missing"
    assert report["execution_authorized"] is False
