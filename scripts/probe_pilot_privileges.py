"""ISOLATED Docker test only: real root-owned broker, sudo boundary and fixture signatures.

Run only in the dedicated authority-test image with network disabled and no credentials.
This never provisions the host or any production environment.
"""

import json
import os
import shutil
import subprocess
import sys
import venv
from datetime import UTC, datetime, timedelta
from pathlib import Path


def main() -> None:
    if sys.platform == "win32":
        raise SystemExit("Linux-only isolated privilege probe")
    import pwd

    if (
        not Path("/.dockerenv").exists()
        or os.environ.get("LABGDD_ISOLATED_AUTHORITY_PROBE") != "1"
        or os.geteuid() != 0
    ):
        raise SystemExit("Isolated root test container required; never run on host")
    base = Path("/opt/labgdd-authority-probe")
    base.mkdir(mode=0o755)
    # Keep the image's inherited package intact; the helper uses a fresh root-owned environment.
    venv.EnvBuilder(system_site_packages=True, with_pip=False).create(base / "python")
    python = base / "python/bin/python"
    library = subprocess.check_output(
        [str(python), "-I", "-c", "import sysconfig;print(sysconfig.get_paths()['purelib'])"],
        text=True,
    ).strip()
    shutil.copytree(Path("/workspace/src/labgdd"), Path(library) / "labgdd")
    from labgdd.ml.acquisition_pilot import REQUIREMENTS
    from labgdd.ml.acquisition_production import ExecutionIntent, _prepare
    from labgdd.ml.pilot_release import NAMESPACE, initialize_ledger
    from labgdd.processing.expected_gold import _source_sha256
    from labgdd.processing.sector_execution import _digest
    from labgdd.sector_policy import _canonical

    project = base / "project"
    project.mkdir()
    shutil.copytree("/workspace/config", project / "config")
    (project / "data").mkdir()
    os.chown(project / "data", 10001, 10001)
    trust = Path("/etc/labgdd")
    trust.mkdir(mode=0o755)
    releases = trust / "releases"
    releases.mkdir(mode=0o755)
    state = Path("/var/lib/labgdd-probe")
    state.mkdir(mode=0o700)
    key = base / "isolated-test-key"
    subprocess.run(
        ["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)],
        check=True,
        capture_output=True,
    )
    signers = trust / "allowed-signers"
    signers.write_text(
        f'fixture-privileged namespaces="{NAMESPACE}" ' + key.with_suffix(".pub").read_text()
    )
    ledger = state / "authority.sqlite"
    initialize_ledger(ledger, "isolated-privilege-ledger")
    config = {
        "schema_version": "ml-pilot-trust-v1",
        "issuer": "fixture-privileged",
        "operator_uid": 10001,
        "source_sha256": _source_sha256(),
        "ledger_instance": "isolated-privilege-ledger",
        "allowed_signers": str(signers),
        "release_root": str(releases),
        "ledger": str(ledger),
        "review_reference": "isolated-fixture-review",
    }
    (trust / "pilot-release.json").write_text(_canonical(config) + "\n")
    intent = ExecutionIntent(
        project / "config/project.toml",
        project / "data/historical_pilots",
        "uid:10001",
        "privilege-fixture",
    )
    _, binding, _ = _prepare(intent)
    now = datetime.now(UTC)
    payload = {
        "schema_version": "ml-pilot-signed-release-v1",
        "reference": "privilege-fixture",
        "issuer": "fixture-privileged",
        "operator": "uid:10001",
        "issued_at": (now - timedelta(seconds=1)).isoformat(),
        "expires_at": (now + timedelta(minutes=30)).isoformat(),
        "approvals": list(REQUIREMENTS),
        "review_reference": "isolated-fixture-review",
        "binding": binding,
        "binding_sha256": _digest(binding),
    }
    approval = releases / "privilege-fixture.json"
    approval.write_text(_canonical(payload) + "\n")
    subprocess.run(
        ["/usr/bin/ssh-keygen", "-Y", "sign", "-f", str(key), "-n", NAMESPACE, str(approval)],
        check=True,
        capture_output=True,
    )
    broker = Path("/usr/local/libexec/labgdd-pilot-authority")
    broker.parent.mkdir(exist_ok=True)
    broker.write_text(f'#!/bin/sh\nexec {python} -I -m labgdd.runners.pilot_authority "$@"\n')
    broker.chmod(0o755)
    operator = pwd.getpwuid(10001)
    policy = Path("/etc/sudoers.d/labgdd-probe")
    policy.write_text(
        f"{operator.pw_name} ALL=(root) NOPASSWD: {broker} verify *, {broker} consume *\n"
    )
    policy.chmod(0o440)
    subprocess.run(["/usr/sbin/visudo", "-cf", str(policy)], check=True, capture_output=True)

    # Actual unprivileged process; no mocked owner/stat/sudo or in-memory ledger.
    client = base / "client.py"
    client.write_text("""
import json,sys
from pathlib import Path
from dataclasses import replace
sys.path.insert(0,"/workspace")
from labgdd.ml import acquisition_production as p
from labgdd.adapters.alpaca import Credentials
from labgdd.adapters.alpaca_stream import AlpacaStreamTransport
from tests.integration.test_alpaca_stream import Factory,wire
from tests.unit.test_acquisition_readiness import payload
intent=p.ExecutionIntent(Path("/opt/labgdd-authority-probe/project/config/project.toml"),
 Path("/opt/labgdd-authority-probe/project/data/historical_pilots"),"uid:10001","privilege-fixture")
services=p._deployment()
assert services is not None
targets=(Path("/etc/labgdd/pilot-release.json"),Path("/var/lib/labgdd-probe/authority.sqlite"),
 Path("/etc/labgdd/allowed-signers"),Path("/usr/local/libexec/labgdd-pilot-authority"))
for target in targets:
 try:
  with target.open("ab") as f: f.write(b"tamper")
 except PermissionError: pass
 else: raise AssertionError("execution user could tamper with protected trust/state")
pilot,_,_=p._prepare(intent)
factory=Factory([wire(json.dumps({"bars":payload(u.request.symbols,u.request.start,2),
 "next_page_token":None}).encode()) for u in pilot.requests])
effects=[]
def creds():
 effects.append("dummy-credentials")
 return Credentials("dummy-key","dummy-secret")
def transport(pilot,credentials,clock,cancelled):
 return AlpacaStreamTransport(tuple(u.request for u in pilot.requests),credentials,
 monotonic=clock.monotonic,cancelled=cancelled,_connection_factory=factory)
services=replace(services,credentials=creds,transport=transport,kind="production_equivalent_fixture")
result=p._execute_authorized(intent,services)
assert result.status=="complete",result.error
assert result.inspection["evidence_kind"]=="production_equivalent_fixture"
assert len(factory.connections)==2 and effects==["dummy-credentials"]
pin=result.execution.manifest.read_bytes()
try: p._execute_authorized(intent,services)
except PermissionError: pass
else: raise AssertionError("replayed signed reference")
assert len(factory.connections)==2 and result.execution.manifest.read_bytes()==pin
print(json.dumps({"privilege_boundary":"passed","capture":"synthetic_fixture_complete",
 "replay":"denied","provider_opens":2,"real_market_requests":0}))
""")

    def demote() -> None:
        os.setgroups([])
        os.setgid(operator.pw_gid)
        os.setuid(10001)

    result = subprocess.run(
        [str(python), "-I", str(client)],
        preexec_fn=demote,
        env={"PATH": "/usr/bin:/bin", "LANG": "C", "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        timeout=180,
        check=False,
    )
    if result.returncode:
        raise AssertionError(
            result.stderr.decode()
        )  # Test-only traceback; no real keys/credentials.
    print(result.stdout.decode().strip())
    print(json.dumps({"root_helper_and_protected_ledger": "passed", "source": _source_sha256()}))


if __name__ == "__main__":
    main()
