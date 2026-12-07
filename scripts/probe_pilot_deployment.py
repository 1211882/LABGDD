"""Isolated two-container deployment fixture. Never provisions a host or real release."""

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path


def main() -> None:
    if sys.platform != "linux":
        raise SystemExit("Linux-only isolated deployment probe")
    import pwd

    if (
        not Path("/.dockerenv").exists()
        or os.geteuid() != 0
        or os.environ.get("LABGDD_ISOLATED_DEPLOYMENT_PROBE") != "1"
    ):
        raise SystemExit("Disposable fixture container required; never run on host")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("consume", "restart"))
    phase = parser.parse_args().phase
    from labgdd.ml.acquisition_pilot import REQUIREMENTS
    from labgdd.ml.acquisition_production import ExecutionIntent, _prepare
    from labgdd.ml.pilot_release import NAMESPACE, initialize_ledger
    from labgdd.processing.expected_gold import _source_sha256
    from labgdd.processing.sector_execution import _digest
    from labgdd.sector_policy import _canonical

    runtime = Path("/opt/labgdd/pilot")
    project = runtime / "project"
    trust, state = Path("/etc/labgdd"), Path("/var/lib/labgdd/pilot")
    ledger = state / "authority.sqlite"
    receipt = trust / "fixture-consumption.json"
    python = runtime / "venv/bin/python"
    operator = pwd.getpwuid(10001)

    def demote() -> None:
        os.setgroups([])
        os.setgid(operator.pw_gid)
        os.setuid(10001)

    def run_operator(code: str, *args: str) -> dict[str, object]:
        result = subprocess.run(
            [str(python), "-I", "-c", code, *args],
            preexec_fn=demote,
            env={"PATH": "/usr/bin:/bin", "LANG": "C"},
            capture_output=True,
            timeout=180,
            check=False,
        )
        if result.returncode:
            raise AssertionError(result.stderr.decode())  # Test-only traceback; no real secrets.
        value: dict[str, object] = json.loads(result.stdout)
        return value

    # This child imports only the actual protected wheel; no PYTHONPATH test/source injection.
    common = """
import json,sys,subprocess,runpy
from pathlib import Path
from uuid import UUID
from labgdd.ml import acquisition_production as prod
from labgdd.ml.acquisition_pilot import execute_production
from labgdd.ml.pilot_release import BROKER
project=Path('/opt/labgdd/pilot/project')
intent=prod.ExecutionIntent(project/'config/project.toml',project/'data/historical_pilots',
 'uid:10001','fixture-deployment')
"""
    if phase == "consume":
        assert not receipt.exists() and not ledger.exists(), "Fixture volumes must start empty"
        state.chmod(0o700)
        trust.chmod(0o755)
        (trust / "releases").mkdir(exist_ok=True)
        os.chown(project / "data", 10001, operator.pw_gid)
        (project / "data").chmod(0o700)
        # Deliberately disabled production template, with no key or actual approval.
        config_path = trust / "pilot-release.json"
        config_path.write_bytes(Path("/test-assets/pilot-release.json.template").read_bytes())
        (trust / "allowed-signers").write_bytes(
            Path("/test-assets/allowed-signers.template").read_bytes()
        )
        denied = run_operator(
            common
            + """
sys.argv=['verify_installation','--project',str(project),'--expect-unconfigured']
audit=runpy.run_path('/opt/labgdd/pilot/verify_installation.py')['main']
assert audit()==0
try: execute_production(intent)
except PermissionError: pass
else: raise AssertionError('unconfigured public gate did not deny')
assert not intent.output_root.exists()
"""
        )
        assert denied["trust"] == "unconfigured"
        config = json.loads(config_path.read_bytes())
        config.update(
            issuer="fixture-deployment",
            operator_uid=10001,
            ledger_instance="isolated-deployment-ledger",
            review_reference="isolated-deployment-review",
        )
        config_path.write_text(_canonical(config) + "\n")
        intent = ExecutionIntent(
            project / "config/project.toml",
            project / "data/historical_pilots",
            "uid:10001",
            "fixture-deployment",
        )
        _, binding, _ = _prepare(intent)
        now = datetime.now(UTC)
        payload = {
            "schema_version": "ml-pilot-signed-release-v1",
            "reference": "fixture-deployment",
            "issuer": "fixture-deployment",
            "operator": "uid:10001",
            "issued_at": (now - timedelta(seconds=1)).isoformat(),
            "expires_at": (now + timedelta(minutes=45)).isoformat(),
            "approvals": list(REQUIREMENTS),
            "review_reference": "isolated-deployment-review",
            "binding": binding,
            "binding_sha256": _digest(binding),
        }
        signed = trust / "releases/fixture-deployment.json"
        signed.write_text(_canonical(payload) + "\n")
        # Private fixture key disappears with this container; never installed in an image/host.
        with tempfile.TemporaryDirectory(prefix="isolated-deployment-key-") as temporary:
            key = Path(temporary) / "key"
            subprocess.run(
                ["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)],
                check=True,
                capture_output=True,
            )
            (trust / "allowed-signers").write_text(
                f'fixture-deployment namespaces="{NAMESPACE}" '
                + key.with_suffix(".pub").read_text()
            )
            subprocess.run(
                ["/usr/bin/ssh-keygen", "-Y", "sign", "-f", str(key), "-n", NAMESPACE, str(signed)],
                check=True,
                capture_output=True,
            )
        # Valid signature but missing ledger must still deny before credentials/output.
        run_operator(
            common
            + """
try: execute_production(intent)
except PermissionError: pass
else: raise AssertionError('missing ledger allowed execution')
assert not intent.output_root.exists()
print('{}')
"""
        )
        initialize_ledger(ledger, "isolated-deployment-ledger")
        result = run_operator(
            common
            + """
services=prod._deployment()
assert services is not None
targets=[Path(prod.__file__),project/'config/project.toml',BROKER,
 Path('/etc/labgdd/pilot-release.json'),Path('/etc/labgdd/allowed-signers'),
 Path('/var/lib/labgdd/pilot/authority.sqlite')]
for path in targets:
 try:
  with path.open('ab') as stream: stream.write(b'forbidden-fixture-tamper')
 except PermissionError: pass
 else: raise AssertionError('operator could alter protected asset')
try: Path('/var/lib/labgdd/pilot/authority.sqlite').read_bytes()
except PermissionError: pass
else: raise AssertionError('private state readable by operator')
for args in (['/usr/bin/id'],[str(BROKER),'revoke','fixture-deployment'],
 ['-E',str(BROKER),'verify','fixture-deployment','none']):
 denied=subprocess.run(['/usr/bin/sudo','-n',*args],capture_output=True,check=False)
 assert denied.returncode!=0,'overbroad sudo delegation'
grant=services.authority.verify('fixture-deployment',execution_id=None,at=services.clock.utc())
identity=services.authority.consume(grant,at=services.clock.utc())
assert identity.version==4
assert services.authority.verify('fixture-deployment',execution_id=identity,
 at=services.clock.utc())==grant
(project/'data/deployment-fixture-marker').write_text('isolated-persistent-marker')
assert not intent.output_root.exists()
print(json.dumps({'execution_id':str(identity),'protected_assets':'denied_tampering',
 'sudo_scope':'restricted','unconfigured_and_missing_state':'denied'}))
"""
        )
        receipt.write_text(_canonical(result) + "\n")
        print(_canonical({"phase": phase, "result": result, "source_sha256": _source_sha256()}))
    else:
        before = hashlib.sha256(ledger.read_bytes()).hexdigest()
        prior = json.loads(receipt.read_bytes())
        with sqlite3.connect(ledger.as_uri() + "?mode=ro", uri=True) as db:
            assert db.execute("SELECT execution_id,state FROM claims").fetchall() == [
                (prior["execution_id"], "consumed")
            ]
        result = run_operator(
            common
            + """
identity=UUID(sys.argv[1]);services=prod._deployment()
assert services is not None
grant=services.authority.verify('fixture-deployment',execution_id=identity,at=services.clock.utc())
for operation in (lambda:services.authority.verify('fixture-deployment',execution_id=None,
 at=services.clock.utc()),lambda:services.authority.consume(grant,at=services.clock.utc()),
 lambda:execute_production(intent)):
 try: operation()
 except PermissionError: pass
 else: raise AssertionError('replay after container replacement allowed')
assert (project/'data/deployment-fixture-marker').read_text()=='isolated-persistent-marker'
assert not intent.output_root.exists()
print(json.dumps({'restart':'passed','replay':'denied','output_marker':'retained',
 'real_market_requests':0,'publication_authorized':False}))
""",
            str(prior["execution_id"]),
        )
        assert hashlib.sha256(ledger.read_bytes()).hexdigest() == before
        print(_canonical({"phase": phase, "result": result, "source_sha256": _source_sha256()}))


if __name__ == "__main__":
    main()
