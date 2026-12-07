# Historical pilot Linux deployment preparation

**Existing-VM selection update (2026-12-07):** the user selected the existing VirtualBox
VM LABGDD. Do not create a replacement VM or Docker production deployment. See
`HISTORICAL_PILOT_EXISTING_VM.md` for current console-verified discovery and prerequisite
status. The actual guest is Ubuntu 24.04.4 LTS; Debian12 below describes the earlier tested
fixture/reference model, not the actual guest OS or reimage permission. The optional
administrator-run `install_python311.sh` asset prepares a separately pinned CPython 3.11.18
without replacing Ubuntu's Python. Console access does not establish independent custody.

Date: 2026-12-07. Prepared assets are not production provisioning or acquisition permission.
Use accepted ADR 026 and the existing HISTORICAL_PILOT_RELEASE.md and
HISTORICAL_PILOT_OPERATIONAL_READINESS.md. No accepted ADR, application source, inventory,
financial contract, publication registry or dataset is changed.

## 1. Selected environment and current host limitations

**Selected model:** a dedicated Debian 12 Linux VM or host, with a maintained, reviewed
CPython 3.11 installation and local persistent Linux filesystem. An independent administrator
controls root, hypervisor/host, clock, backups and storage. The acquisition account has no
root, broad sudo, Docker/LXD/libvirt/disk-group access or control over the VM image/disks.
One host and the existing local sudo helper/SQLite ledger suffice; no daemon, cloud service,
Kubernetes, Terraform or new authorization/ingestion system is needed.

| Option | Assessment |
| --- | --- |
| Current Docker Desktop/internal WSL | Suitable for isolated tests. The current Windows user controls Docker, and Windows source binds report0777. A root-owned file inside a container is not independent trust against a daemon/host controller. Do not use the managed docker-desktop distro or ephemeral overlay as production trust. |
| Separately administrator-controlled VM | Recommended when persistent VM disks and host/hypervisor custody are outside operator control. A VM owned/administered by the same unrestricted Windows operator does not solve custody. |
| Dedicated administrator-controlled Linux host | Equally suitable when available; same user, filesystem, installation and signing requirements. No such host was inspected or provisioned here. |

The current checkout was clean on main at 7e9856bd560dc500575cb5c1eb214cc5a485a186;
origin/main matched after fetch. Docker Linux API responded and the known test image was
available. WSL listed only managed docker-desktop (stopped at the initial listing), not a
user-managed deployment. These observations do not establish an approved persistent runtime.

The isolated runtime used Debian 12, Python 3.11.18, SQLite 3.40.1, OpenSSH 9.2p1 and sudo 1.9.13p3.
Other target Python 3.11 patch/OS builds require administrator review and the same deployment
checks; passing this container test does not approve their binaries or storage. The small
existing test image contains stale installed application code: install the reviewed wheel
into a new environment rather than trusting its inherited package.

## 2. Versioned assets

All assets are under `deploy/historical-pilot/`:

- `requirements.lock`: ten-package ingestion closure, exact version/hash blocks copied
  from requirements-dev.lock, with no resolution/upgrades. Excludes Spark, pytest, Ruff,
  mypy and build tools. Hashes and dependency closure are covered by focused tests.
- `labgdd-pilot-authority`: fixed protected-interpreter wrapper; no environment-selected
  interpreter, shell evaluation, endpoint or execution switch.
- `sudoers.template`: render only a reviewed existing Linux account; delegate fixed helper
  verify/consume commands with env_reset and NOSETENV, never revoke, Python or a shell.
- `pilot-release.json.template`: deliberately rejected defaults, operator_uid=0 and
  review_reference=unattested. It cannot grant execution merely by being copied.
- `allowed-signers.template`: comments only; no key, signature or approver identity.
- `verify_installation.py`: read-only installed-source, runtime-version and root-ownership
  audit. Scans installed dependency files too, including native libraries. No credentials,
  network, signing or consumption. Its output never grants execution/publication.
- `Dockerfile.test`: isolated fixture builder, not a production image or host installer.

`.gitattributes` pins this directory to LF so the shell wrapper survives Windows checkout.
The wrapper has Git executable mode 100755; administrator installation sets explicit modes.

Reviewed application: labgdd-v2==0.4.0, 66 Python modules, source SHA256
`0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c`.
Known previously validated wheel SHA256:
`12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710`.
These are content identities, not execution tokens or proof of human approval.

## 3. Persistent directory and ownership design

| Path | Owner/mode and purpose |
| --- | --- |
| /opt/labgdd/pilot/venv | root:root; directories 0755, files not group/world writable; copied interpreter, protected code/dependencies, no editable install or operator-controlled import path |
| /opt/labgdd/pilot/project/config | root:root 0755/0644; exact seven `_CONFIGS` files from the reviewed commit, byte-identical to their source-bound versions |
| /opt/labgdd/pilot/project/data | actual operator/group 0700; persistent capture storage, exclusive new execution=<UUID> descendants |
| /opt/labgdd/pilot/verify_installation.py | root:root 0644; read-only audit run with protected Python |
| /usr/local/libexec/labgdd-pilot-authority | root:root 0755; fixed wrapper, protected ancestors |
| /etc/sudoers.d/labgdd-pilot | root:root 0440; independently reviewed narrowly rendered rule |
| /etc/labgdd | root:root 0755; protected trust config, allowed_signers and release directory; no operator writes |
| /var/lib/labgdd/pilot | root:root 0700 on persistent local storage; ledger file root:root 0600 |

The operator must not be able to replace any privileged path through writable parents,
symlinks, mount controls, image replacement or snapshots. The administrator must review
OS/interpreter/native-library provenance and all import paths, not only app.py modes.
Use local reliable locking/fsync storage; no NTFS/Windows bind, temporary overlay, network
filesystem or rollbackable operator-owned snapshot for the authority ledger.

Capture immutability is the accepted exclusive-UUID/application contract, not filesystem
WORM against its owner or root. A data custodian independently pins manifests/checksums
and controls retention; stronger administrative retention needs explicit custody decisions.
Do not silently rewrite, promote, repair or change ownership of frozen existing artifacts.

## 4. Future administrator installation procedure

**Examples below are preparation instructions only. They were not run on this host.**
First obtain explicit permission naming the deployment, administrator, operator UID and
storage/custody. Provision trusted OS Python 3.11, venv support, OpenSSH client, sudo and
CA certificates through the approved OS/package process. Record actual versions and review
support/patch policy. Create the positive UID account, for example labgdd-pilot, without
administrative groups. Independent signing custody is assigned separately; do not generate
a production private key on this machine or in the repository.

A trusted packager prepares an offline wheelhouse from the existing runtime lock:

```text
python3.11 -m pip download --only-binary=:all: --require-hashes -r deploy/historical-pilot/requirements.lock -d <reviewed-wheelhouse>
```

Transfer the reviewed wheel, wheelhouse, assets and exact seven public configuration files
to root-controlled staging. Check the wheel's SHA256 and configuration/source commit.
Do not copy .git, .env, private keys, signed releases, existing market data or environments.
If rebuilding the wheel, review its own binary hash and verify installed source; a different
zip hash is never silently blessed because the version filename is the same.

Under the separately authorized administrator account:

```text
install -d -o root -g root -m 0755 /opt/labgdd/pilot/project
python3.11 -m venv --copies /opt/labgdd/pilot/venv
/opt/labgdd/pilot/venv/bin/python -m pip install --no-index --find-links=<reviewed-wheelhouse> --require-hashes -r <staged-assets>/requirements.lock
/opt/labgdd/pilot/venv/bin/python -m pip install --no-index --no-deps --no-compile <reviewed-wheel>
/opt/labgdd/pilot/venv/bin/python -m pip check
```

Install the exact seven `acquisition_production._CONFIGS` files under project/config,
root-owned and byte-identical. Install the wrapper at its fixed path with mode 0755 and
the verifier at /opt/labgdd/pilot/verify_installation.py. Create the separate persistent
data and state directories with the ownership/modes above; verify capacity on the actual
backing device, exclusive-create, locking/fsync assumptions and restart behavior under
provisioning permission. Empty-directory creation is not authorization to acquire.

Render `__OPERATOR_NAME__` to the chosen actual account, inspect every command, run
`visudo -cf <staged-rule>`, install the rule mode 0440 and run `visudo -c`. Confirm the account
has no other sudo/daemon/storage-admin grants. Do not delegate raw Python, shell, revoke
or environment preservation. The helper relies on sudo's authenticated original SUDO_UID.

## 5. Public trust and ledger setup

Install disabled public templates with protected modes first. Run the verifier **as the
actual unprivileged operator**, using the protected installed interpreter:

```text
/opt/labgdd/pilot/venv/bin/python -I /opt/labgdd/pilot/verify_installation.py --project /opt/labgdd/pilot/project --expect-unconfigured
```

Successful installation audit is not storage/administrator-custody proof or readiness.
Expected trust is unconfigured and authorization flags false. The root-owned source,
dependency versions and modes must pass; a Windows 0777 checkout is rejected.

After independent public-key/source-review provisioning approval, the administrator renders
the exact accepted ml-pilot-trust-v1 schema using actual issuer, positive operator UID,
unique ledger instance, final source and independent review reference. The signer supplies
the real public key externally; restrict its principal and namespace per the existing runbook.
Do not reuse fixture key/issuer/reference material. No valid signed release is included here.

The administrator explicitly initializes a **new** ledger once, never during startup:

```text
/opt/labgdd/pilot/venv/bin/python -I -c "from pathlib import Path; from labgdd.ml.pilot_release import initialize_ledger; initialize_ledger(Path('/var/lib/labgdd/pilot/authority.sqlite'), 'ACTUAL_UNIQUE_LEDGER_INSTANCE')"
```

This literal instance is a placeholder requiring review, not a preapproved instance. File
existence causes failure; do not unlink/overwrite it to make provisioning pass. Verify root
ownership, 0600/private 0700 and retained identity after a controlled restart. Ledger is an
embedded SQLite file, not a new service. FULL synchronous rollback-journal durability assumes
working storage/fsync/locking, not arbitrary power-loss or hostile administrator protection.

Only after all twelve external account/research/operator/cost/availability decisions and
explicit execution permission may an independent signer approve exact host-specific
`_prepare(ExecutionIntent(...))` bytes. Windows-path/unassigned-operator bindings cannot be
reused. Sign outside the application; install only protected public verification evidence.
Verify without consuming through the existing preflight with the actual UID/reference.
The public execute_production call owns consumption; manually consuming first burns the
grant. Credentials are supplied only in a separately authorized future execution process.
No .env loader, execution service, scheduler or automatic startup acquisition is introduced.

## 6. Restart, monitoring, revocation and recovery

After ordinary host/process restart, retain the same protected application/config/trust,
ledger instance/contents and output storage. Do not reinitialize or auto-retry acquisition.
Verify ownership/source/pins again; inspect interrupted evidence and authority state.
An ambiguous consumption/timeout requires administrator investigation and revocation,
then fresh authorization/reference/UUID if recovery is separately authorized.

Administrator calls the fixed helper directly as root with `revoke <reference>` and no
delegated SUDO_UID. The operator is not delegated revoke. Existing pending/partial/complete
UUIDs and manifests are preserved; never resume destructively, overwrite, reset state or
interpret newest-directory order as authority. Missing/corrupt state stops execution.
Do not restore an old live ledger snapshot and thereby resurrect consumed grants. Lost-state
recovery needs independent review, retirement of old releases and separately authorized new
state/instance; it is not an automatic reset of the old instance.

Monitor controlled status/error, UUID, request/page/byte/time/disk counters and inspection
outcome without printing environment values, approval bytes or raw provider payloads.
Independent capture inspection pins manifest SHA, pilot, limits and correct provider audit
context; use the existing inspector, not its legacy synthetic default for real evidence.
Complete/partial captures remain pending; no Silver/Gold registry, publication, real model
training or holdout activity follows automatically.

## 7. Isolated verification and its limits

`Dockerfile.test` uses an existing dedicated test base and an external build context with
assets, tracked public configs and the reviewed wheel. It downloads only hash-pinned
ingestion wheels, installs into a fresh venv without system-site-packages, and validates
the rendered test sudoers. Production services and host security settings are not touched.
The fixture intentionally retains an independent root controller inside the test container;
it does not prove custody separation against the Windows Docker daemon owner.

`scripts/probe_pilot_deployment.py` refuses non-Linux, non-root or non-fixture-container use.
Run only in disposable containers with no network or credentials. Its consume phase uses
isolated test keys/dummy approval and three fresh named fixture volumes mounted at trust,
state and data paths. The container is removed. A second restart phase attaches those same
volumes to a replacement container with no private signing key and verifies persisted UUID,
consumed state, denied replay, retained output marker and unchanged ledger checksum.
No market transport or acquisition output is produced; the marker is explicitly synthetic.

Test invocation pattern (replace only fixture names and image, never production mounts):

```text
docker build -f deploy/historical-pilot/Dockerfile.test -t <fixture-image> <isolated-context>
docker run --rm --network none --user 0 --mount type=volume,source=<fixture-trust>,target=/etc/labgdd --mount type=volume,source=<fixture-state>,target=/var/lib/labgdd/pilot --mount type=volume,source=<fixture-output>,target=/opt/labgdd/pilot/project/data --mount type=bind,source=<probe-script>,target=/probe.py,readonly -e LABGDD_ISOLATED_DEPLOYMENT_PROBE=1 --entrypoint /opt/labgdd/pilot/venv/bin/python <fixture-image> -I /probe.py consume
```

Repeat the second command with `restart`, preserving exactly those volumes. Never run
consume again against previously consumed fixture state. Retain controlled logs and remove
only verified task-owned fixture volumes after testing. Test keys/state never belong in Git.

Observed checks and exact results are recorded in the accompanying deployment handoff.
Final local focused suite passed 32 tests, zero skips, in 355.04s. Both actual container
phases passed, including denied tampering/broad sudo, missing-trust/state denial, consumed
UUID persistence and denied replay. Linux Ruff/mypy 141, shell syntax, dependency and native
ingestion/Parquet checks passed. Fixture venv has only 13 distributions (ten ingestion
dependencies, application, pip and setuptools); no Spark or development-tool installation.
Disposable-container restart tests are not physical-host restart, production storage,
power-failure, signing independence or account entitlement evidence.

## 8. Remaining prerequisites and stop boundary

Externally controlled provisioning of the selected Linux environment is still required:
actual administrator/operator/signing assignments, protected reviewed installation and
OS/import custody, persistent storage, sudo/public trust and one-time ledger setup, followed
by target-host verification. Current Docker Desktop/Windows checkout is not that boundary.
Provider entitlement/licensing/research rights, costs, exact scope and all twelve human
approvals plus separate acquisition authorization remain outstanding.

The pilot remains only AAPL/MSFT, 2026-09-15 and 2026-10-30, IEX/1Min/raw, two requests/1,560
nominal slots, max 10 pages/30 attempts/1,200s/32MiB received/128MiB writes. Preserve original
30-symbol/six-sector classification, missingness, measurement 2.0.0, UTC/XNYS and strict
PIT=false. No real key, approval, acquisition, publication or next milestone is activated.
