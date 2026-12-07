"""Local signed-release verification and protected durable consumption; no signing API."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import stat
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Never, cast
from uuid import UUID, uuid4

from labgdd.ml.acquisition_pilot import REQUIREMENTS
from labgdd.ml.acquisition_production import Authorization, _identifier
from labgdd.ml.volatility import utc
from labgdd.processing.expected_gold import _source_sha256
from labgdd.processing.sector_execution import _digest
from labgdd.sector_policy import _canonical, _sha

ROOT_CONFIG = Path("/etc/labgdd/pilot-release.json")
BROKER = Path("/usr/local/libexec/labgdd-pilot-authority")
SSH_KEYGEN = Path("/usr/bin/ssh-keygen")
SUDO = Path("/usr/bin/sudo")
NAMESPACE = "labgdd-historical-pilot-v1"
_ENV = {"PATH": "/usr/bin:/bin", "LANG": "C"}


def _deny() -> Never:
    raise PermissionError("pilot release: verification or durable state unavailable")


def effective_uid() -> int | None:
    getter = getattr(os, "geteuid", None)
    return int(getter()) if callable(getter) else None


def protected(path: Path, *, directory: bool = False) -> None:
    """Independent root ownership; executor must be unprivileged. No /tmp trust roots."""
    if not path.is_absolute():
        _deny()
    for p in (path, *path.parents):
        s = p.lstat()
        if stat.S_ISLNK(s.st_mode) or s.st_uid != 0 or s.st_mode & 0o022:
            _deny()
    if directory != path.is_dir() or not (path.is_dir() or path.is_file()):
        _deny()


@dataclass(frozen=True, slots=True)
class ReleaseConfig:
    issuer: str
    operator_uid: int
    source_sha256: str
    ledger_instance: str
    allowed_signers: Path
    release_root: Path
    ledger: Path
    review_reference: str = "unattested"

    @property
    def operator(self) -> str:
        return f"uid:{self.operator_uid}"


def load_config(path: Path = ROOT_CONFIG, *, broker: bool = False) -> ReleaseConfig:
    protected(path)
    if path.stat().st_size > 8192:
        _deny()
    d = json.loads(path.read_bytes())
    if (
        set(d)
        != {
            "schema_version",
            "issuer",
            "operator_uid",
            "source_sha256",
            "ledger_instance",
            "allowed_signers",
            "release_root",
            "ledger",
            "review_reference",
        }
        or d.pop("schema_version") != "ml-pilot-trust-v1"
    ):
        _deny()
    if (
        not _identifier(d["issuer"])
        or type(d["operator_uid"]) is not int
        or d["operator_uid"] <= 0
        or not _sha(d["source_sha256"])
        or not _identifier(d["ledger_instance"])
        or not _identifier(d["review_reference"])
        or d["review_reference"] == "unattested"
        or any(type(d[n]) is not str for n in ("allowed_signers", "release_root", "ledger"))
    ):
        _deny()
    c = ReleaseConfig(
        d["issuer"],
        d["operator_uid"],
        d["source_sha256"],
        d["ledger_instance"],
        Path(d["allowed_signers"]),
        Path(d["release_root"]),
        Path(d["ledger"]),
        d["review_reference"],
    )
    protected(c.allowed_signers)
    protected(c.release_root, directory=True)
    if not c.ledger.is_absolute():
        _deny()
    if broker:
        protected(c.ledger)
        protected(c.ledger.parent, directory=True)
    # The runner cannot reset the state or its parent, even if a group ACL was added.
    if c.source_sha256 != _source_sha256():
        _deny()
    return c


def initialize_ledger(path: Path, instance: str) -> None:
    """Administrator provisioning only; never called by verify/consume/preflight."""
    if not _identifier(instance):
        _deny()
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    with sqlite3.connect(path) as db:
        db.execute("PRAGMA journal_mode=DELETE")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("CREATE TABLE metadata (instance TEXT PRIMARY KEY, version INTEGER NOT NULL)")
        db.execute("INSERT INTO metadata VALUES (?,1)", (instance,))
        db.execute(
            "CREATE TABLE claims (reference TEXT PRIMARY KEY, release_sha256 TEXT NOT NULL, "
            "execution_id TEXT UNIQUE, state TEXT NOT NULL CHECK(state IN ('reserved','consumed')))"
        )
        db.execute("CREATE TABLE revocations (reference TEXT PRIMARY KEY)")
    # Directory durability is supported local-filesystem behavior, not a hardware guarantee.
    if os.name == "posix":
        fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


class SignedReleaseStore:
    """Broker-side store. Private test parameters do not configure the public gate.

    Production runs in a separate root-owned process; the execution UID cannot alter
    trust assets or ledger. Root compromise, rollback by an administrator, broken fsync
    storage and hostile Python in the trusted broker are outside this trust model.
    """

    def __init__(
        self,
        config: ReleaseConfig,
        *,
        _protected: bool = True,
        _clock: Callable[[], datetime] = lambda: datetime.now(UTC),
        _ssh_keygen: Path = SSH_KEYGEN,
        _after_reservation: Callable[[], None] = lambda: None,
    ):
        self.c, self.secure, self.now = config, _protected, _clock
        self.ssh, self.after_reservation = _ssh_keygen, _after_reservation

    def _assets(self) -> None:
        if self.secure:
            protected(self.c.allowed_signers)
            protected(self.c.release_root, directory=True)
            protected(self.c.ledger)
            protected(self.c.ledger.parent, directory=True)
            protected(self.ssh)
            if self.c.source_sha256 != _source_sha256():
                _deny()

    def _signed(self, reference: str, principal: int) -> tuple[Authorization, str]:
        self._assets()
        if not _identifier(reference) or principal != self.c.operator_uid:
            _deny()
        payload = self.c.release_root / (reference + ".json")
        signature = self.c.release_root / (reference + ".json.sig")
        for p, ceiling in ((payload, 65536), (signature, 16384)):
            if p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size <= ceiling:
                _deny()
            if self.secure:
                protected(p)
        raw = payload.read_bytes()
        check = subprocess.run(
            [
                str(self.ssh),
                "-Y",
                "verify",
                "-f",
                str(self.c.allowed_signers),
                "-I",
                self.c.issuer,
                "-n",
                NAMESPACE,
                "-s",
                str(signature),
            ],
            input=raw,
            capture_output=True,
            env=_ENV,
            timeout=5,
            check=False,
        )
        if check.returncode != 0:
            _deny()
        d = json.loads(raw)
        if (
            set(d)
            != {
                "schema_version",
                "reference",
                "issuer",
                "operator",
                "issued_at",
                "expires_at",
                "approvals",
                "review_reference",
                "binding",
                "binding_sha256",
            }
            or raw != (_canonical(d) + "\n").encode()
        ):
            _deny()
        issued, expires = (datetime.fromisoformat(d[n]) for n in ("issued_at", "expires_at"))
        now = self.now()
        if (
            d["schema_version"] != "ml-pilot-signed-release-v1"
            or d["reference"] != reference
            or d["issuer"] != self.c.issuer
            or d["operator"] != self.c.operator
            or not _identifier(d["review_reference"])
            or d["approvals"] != list(REQUIREMENTS)
            or type(d["binding"]) is not dict
            or d["binding_sha256"] != _digest(d["binding"])
            or d["binding"].get("operator") != self.c.operator
            or d["binding"].get("source_sha256") != self.c.source_sha256
            or not utc(now)
            or not utc(issued)
            or not utc(expires)
            or not issued <= now < expires
            or not timedelta(0) < expires - issued <= timedelta(hours=1)
        ):
            _deny()
        digest = hashlib.sha256(raw).hexdigest()
        return Authorization(
            d["issuer"],
            "sha256:" + digest,
            reference,
            d["operator"],
            d["binding_sha256"],
            issued,
            expires,
            REQUIREMENTS,
        ), digest

    def _connect(self, *, write: bool = False) -> sqlite3.Connection:
        self._assets()
        # mode=rw is deliberate: missing or lost state must never be recreated.
        uri = self.c.ledger.resolve().as_uri() + ("?mode=rw" if write else "?mode=ro")
        db = sqlite3.connect(uri, uri=True, timeout=2, isolation_level=None)
        try:
            if db.execute("PRAGMA journal_mode").fetchone() != ("delete",):
                _deny()
            if db.execute("SELECT instance,version FROM metadata").fetchall() != [
                (self.c.ledger_instance, 1)
            ]:
                _deny()
            if write:
                db.execute("PRAGMA synchronous=FULL")
            return db
        except Exception:
            db.close()
            raise

    @staticmethod
    def _state(db: sqlite3.Connection, reference: str) -> tuple[str, str | None, str] | None:
        if db.execute("SELECT 1 FROM revocations WHERE reference=?", (reference,)).fetchone():
            _deny()
        return cast(
            tuple[str, str | None, str] | None,
            db.execute(
                "SELECT release_sha256,execution_id,state FROM claims WHERE reference=?",
                (reference,),
            ).fetchone(),
        )

    def verify(self, reference: str, principal: int, execution_id: UUID | None) -> Authorization:
        grant, digest = self._signed(reference, principal)
        db = self._connect()
        try:
            row = self._state(db, reference)
            if row is not None and row != (digest, str(execution_id), "consumed"):
                _deny()
            if row is None and execution_id is not None:
                _deny()
        finally:
            db.close()
        return grant

    def consume(self, reference: str, principal: int) -> tuple[Authorization, UUID]:
        grant, digest = self._signed(reference, principal)
        db = self._connect(write=True)
        try:
            db.execute("BEGIN IMMEDIATE")
            fresh, current = self._signed(reference, principal)
            if fresh != grant or current != digest or self._state(db, reference) is not None:
                _deny()
            db.execute("INSERT INTO claims VALUES (?,?,NULL,'reserved')", (reference, digest))
            db.commit()  # A durable reservation burns the reference before UUID assignment.
            self.after_reservation()
            db.execute("BEGIN IMMEDIATE")
            fresh, current = self._signed(reference, principal)
            if (
                fresh != grant
                or current != digest
                or self._state(db, reference) != (digest, None, "reserved")
            ):
                _deny()
            identity = uuid4()
            db.execute(
                "UPDATE claims SET execution_id=?,state='consumed' WHERE reference=?",
                (str(identity), reference),
            )
            db.commit()  # No UUID reply or credentials/provider effects before durable commit.
            return grant, identity
        finally:
            db.close()  # Any unfinished transaction rolls back; a prior reservation survives.

    def revoke(self, reference: str) -> None:
        if not _identifier(reference):
            _deny()
        db = self._connect(write=True)
        try:
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT OR IGNORE INTO revocations VALUES (?)", (reference,))
            db.commit()
        finally:
            db.close()


class BrokerAuthority:
    """Client of a separately owned local helper. No approval file can select this path."""

    def __init__(self, config: ReleaseConfig):
        self.c = config

    def _call(
        self, action: str, reference: str, identity: UUID | None = None
    ) -> Mapping[str, object]:
        if not _identifier(reference):
            _deny()
        result = subprocess.run(
            [
                str(SUDO),
                "-n",
                "--",
                str(BROKER),
                action,
                reference,
                str(identity) if identity is not None else "none",
            ],
            capture_output=True,
            env=_ENV,
            timeout=30,
            check=False,
        )
        if result.returncode or len(result.stdout) > 8192:
            _deny()
        d = json.loads(result.stdout)
        if type(d) is not dict:
            _deny()
        return cast(dict[str, object], d)

    @staticmethod
    def _grant(d: Mapping[str, object]) -> Authorization:
        g = cast(dict[str, object], d["authorization"])
        if set(g) != set(Authorization.__dataclass_fields__):
            _deny()
        return Authorization(
            str(g["issuer"]),
            str(g["provenance"]),
            str(g["reference"]),
            str(g["operator"]),
            str(g["binding_sha256"]),
            datetime.fromisoformat(str(g["issued_at"])),
            datetime.fromisoformat(str(g["expires_at"])),
            tuple(cast(list[str], g["approvals"])),
        )

    def verify(self, reference: str, *, execution_id: UUID | None, at: datetime) -> Authorization:
        if not utc(at):
            _deny()
        return self._grant(self._call("verify", reference, execution_id))

    def consume(self, authorization: Authorization, *, at: datetime) -> UUID:
        if not utc(at):
            _deny()
        d = self._call("consume", authorization.reference)
        if self._grant(d) != authorization:
            _deny()
        return UUID(str(d["execution_id"]))


def broker_main(argv: list[str] | None = None) -> int:
    """Root-owned helper target. sudoers must permit only verify/consume to the runner."""
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "consume", "revoke"))
    parser.add_argument("reference")
    parser.add_argument("execution_id", nargs="?", default="none")
    args = parser.parse_args(argv)
    try:
        if os.name != "posix" or effective_uid() != 0:
            _deny()
        config = load_config(broker=True)
        delegated = os.environ.get("SUDO_UID")
        store = SignedReleaseStore(config)
        if args.action == "revoke":
            if delegated is not None:
                _deny()
            store.revoke(args.reference)
            print('{"status":"revoked"}')
            return 0
        if delegated is None or int(delegated) != config.operator_uid:
            _deny()
        identity = None if args.execution_id == "none" else UUID(args.execution_id)
        if args.action == "consume":
            if identity is not None:
                _deny()
            grant, identity = store.consume(args.reference, int(delegated))
        else:
            grant = store.verify(args.reference, int(delegated), identity)
        print(_canonical({"authorization": asdict(grant), "execution_id": str(identity)}))
        return 0
    except Exception:
        print("pilot_release_denied")  # No foreign stderr, approval bytes or credential values.
        return 2
