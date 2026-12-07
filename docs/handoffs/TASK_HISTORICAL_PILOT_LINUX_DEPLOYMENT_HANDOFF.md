# LABGDD V2 — Historical Pilot Linux Deployment Preparation Handoff

Date: 2026-12-07. VERIFIED denotes this task's inspected/executed evidence; earlier
scientific-suite results are inherited, not repeated. No production deployment is activated.

## 1. Executive Summary

Status: Completed for preparation, local offline verification, normal Git delivery and
successful fast Linux CI.
Prepared minimum deployment
assets for an independently administrator-controlled Debian 12 VM or host, reusing ADR 026.
Current Docker Desktop remains test-only: Windows/daemon control is not independent
custody. No application/scientific code, accepted ADR, pilot or publication authority changed.
The host was not provisioned, and no real key, approval, credential access or acquisition
occurred. External provisioning, role assignments and execution approvals remain required.

## 2. Repository and Git State

Canonical path `C:\Users\Deus\Documents\LABGDD`, branch main, initially clean at expected
`7e9856bd560dc500575cb5c1eb214cc5a485a186`. Origin fetch/push is
`https://github.com/1211882/LABGDD.git`; fetch confirmed matching origin/main. Bounded
templates/documentation Git delivery followed validation. Implementation commit:
`a3106ab3767d91429988e43f651efe3267563351`,
`feat(deploy): prepare protected historical pilot Linux assets`, exactly 12 reviewed files.
Normal push `7e9856bd..a3106ab3` succeeded; HEAD, origin/main and git ls-remote matched and
the tree was clean. This handoff receives a separately validated documentation-only Git/CI
receipt. Its own SHA cannot be embedded in that commit; final HEAD/remote SHA and clean-tree
facts are recorded in the final response. No unrelated initial changes, tags, force pushes
or history rewriting. LABGDD_NEW is untouched.

## 3. Initial State and Dependencies

Read AGENTS, accepted ADR 026, existing release/readiness documents, M20 final handoff and
current authority/executor/dependency interfaces. Prior full 1,258-test scientific evidence
and M20 architecture acceptance are inherited, not claimed as new execution. Docker Linux
and only its managed docker-desktop WSL distro were found; no dedicated target host was
inspected. Tested base is existing labgdd-authority-test:review. Isolated installation uses
CPython 3.11.18, SQLite 3.40.1, OpenSSH 9.2p1/sudo 1.9.13p3, root-controlled dependencies and
the previously validated 0.4.0 wheel. No software or security policy installed on the host.

## 4. Implementation Details

Added a ten-package ingestion-only hash lock, copying exact existing requirements-dev.lock
version/hash blocks without resolving/upgrading. Added fixed protected-Python helper,
narrow sudoers template, disabled public trust JSON (UID 0/unattested) and comment-only
allowed-signers. No key or approval material is supplied. The read-only verifier checks
installed source identity, exact dependency versions and root-controlled interpreter,
application/dependency files, configuration and helper paths; never signs/consumes/executes.
It does not claim independent administrator custody or storage durability from metadata.

The test Dockerfile installs the reviewed wheel into a fresh venv without inherited
system-site-packages, Spark or development tools. A guarded fixture script exercises
actual sudo/root ownership and persistent dummy ledger state across two replacement
containers. Three focused asset tests protect lock closure/exact hashes, disabled trust
defaults and verifier pins. Scoped LF attributes and executable Git mode prevent Windows
checkout from breaking the Linux shell helper. No general installer/service was added.

## 5. Architecture and Data Flow

Trusted packager/administrator → protected Python/wheel/config → independently provisioned
public trust → existing root helper/authenticated SUDO_UID → protected SQLite consume →
existing capture pipeline only after separate authorization. Data owner is the actual
operator; ledger/trust remain outside that account's control. Root/daemon/hypervisor custody
must be independent. No extra authorization service, database cluster, retry engine,
Bronze writer, scheduler or automatic startup acquisition.

## 6. Scientific and Mathematical Contracts

Unchanged measurement 2.0.0, H={5,15,30,60}, RV=sqrt(sum(r²)), full-history/missingness rules,
UTC/XNYS and ADR 022 clocks. Historical receipt now does not prove original PIT availability.
Original 30-symbol/six-sector declared classification remains unverified historical evidence.
No real data, ML fitting, forecasting metric, sector publication or holdout label accessed.

## 7. Data Contracts and Provenance

Application source remains:
`0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c`.
Reviewed wheel SHA256:
`12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710`.
Ingestion deployment lock SHA256:
`c3ede4e14a08225c9fe44cc845a531834002193c17975a968e4812855bd978b3`.
The installed wheel has 66 source modules; clean venv 13 distributions include ten runtime
dependencies, application, pip and setuptools, with no pyspark/pytest/Ruff/mypy.
The proposed M18 package, source-bound pilot/configuration, schemas and all frozen data/
registries remain unchanged. No production dataset/run identity is allocated.
Fixture consumed UUID 3a12ca82-0408-40e2-97d4-15cf472d98f4 is synthetic authorization state,
not an acquisition or human approval. Test image:
sha256:91765b2abf4fa5895f98850cbf272138184c8401a165847dbcf2de462eb43a8c.

## 8. Files Changed

- `.gitattributes`: scoped LF for deployment assets; existing evidence rules retained.
- `deploy/historical-pilot/requirements.lock`: exact closed ingestion runtime pins/hashes.
- `deploy/historical-pilot/labgdd-pilot-authority`: fixed helper wrapper, Git 100755.
- `deploy/historical-pilot/sudoers.template`: narrowly constrained verify/consume delegation.
- `deploy/historical-pilot/pilot-release.json.template`: deliberately unconfigured public schema.
- `deploy/historical-pilot/allowed-signers.template`: comment-only public trust placeholder.
- `deploy/historical-pilot/verify_installation.py`: read-only installed deployment audit.
- `deploy/historical-pilot/Dockerfile.test`: dedicated offline fixture verification image.
- `scripts/probe_pilot_deployment.py`: guarded two-container dummy-state/permission test.
- `tests/unit/test_pilot_deployment_assets.py`: lock/default/pin regression tests.
- `docs/operations/HISTORICAL_PILOT_LINUX_DEPLOYMENT.md`: selection, administrator procedure,
  persistent layout, trust/ledger/restart/recovery and remaining prerequisites.
- This handoff: evidence, decisions, limitations and continuation state.

No tracked file removed. Wheelhouse, reviewed wheel copy, fixture keys/signatures/ledgers,
synthetic marker, logs, images and test snapshots are outside Git. Only tracked unchanged
public configs entered the isolated context; no .env, source Git metadata or market data.

## 9. Validation Evidence

VERIFIED: baseline Git/remote, read-only Docker/WSL availability, old wheel hash and exact
24-file public configuration-context inventory. Docker build installed ten hash-verified
runtime wheels and labgdd-v2==0.4.0 offline into a clean copied-interpreter venv; rendered
fixture sudoers passed visudo. Clean venv pip check passed, exact source hash matched,
no Spark/dev tools were visible. Native numpy/pandas/PyArrow and existing ingestion imports
passed; a one-row synthetic Parquet buffer round trip passed without output files.

Actual two-phase --network none fixture: disabled template and valid signature/missing
ledger both denied public execution; actual operator could not append to installed code,
project config, helper, trust files or ledger, nor read private state. sudo denied raw id,
revoke and environment preservation. A real isolated signature consumed once through
the helper. After container removal/replacement with the same three fixture volumes,
the UUID/consumed row and marker persisted; verify-with-UUID worked, unused verification,
consume replay and public entry replay denied; ledger SHA remained unchanged. Zero real
provider requests/publications; no production key, service or host state created.

Ruff format/check passed 141 files; Windows default strict mypy passed 140, explicit new-file
typing passed 3; Linux strict mypy passed 141 including deployment verifier, shell sh -n and
dependency consistency passed. New asset tests initially passed 3 locally. Final focused
Linux security/asset suite passed 32 tests, zero skips, in 355.04s, exit 0: three new asset
tests, 23 existing signed-release tests and six selected public-gate/credential/substitution
regressions. Both actual two-container probe phases exited 0. No scientific suite rerun.
Initial import-order/TypedDict typing errors and a local-tool import-path mismatch were
corrected in new deployment/test files or by canonical MYPYPATH; no checks were suppressed.
No application defect was established. Repository and exact staged security passed 303 files;
final scope/whitespace checks passed. All 141 Python files match working tree/index/test
snapshot byte-for-byte; five relevant built assets match their build-context bytes. The
parity audit initially used the wrong Dockerfile context path, then passed with the correct
root Dockerfile path; no implementation or test result was changed. Test snapshot contains
301 pre-documentation index files; changes after testing are documentation only.

Actual commands include docker build, docker run --rm --network none for consume/restart,
python -m pip install --no-index --require-hashes, python -m pip check, python -m ruff
format --check ., python -m ruff check ., python -m mypy, and explicit Linux mypy over
src/tests/scripts plus deploy/historical-pilot/verify_installation.py. Full scientific
suite/build was not repeated because application source/contracts and the wheel are unchanged.
Fast Linux-only hosted workflow is unchanged; no full-suite/Windows jobs introduced.

Hosted run [47863782601](https://github.com/1211882/LABGDD/actions/runs/47863782601),
at exact implementation commit a3106ab3767d91429988e43f651efe3267563351, completed/success.
Its single Ubuntu 24.04 checks job 146784547527 completed/success, verified through the GitHub
API. This is the existing bounded smoke/quality/build/security workflow, not a hosted
scientific-suite run. Subsequent receipt changes only this handoff, is excluded by existing
workflow path filters and leaves every tested Python/build asset unchanged.

## 10. Quantitative Results

Ten pinned ingestion dependencies; 13 installed distributions in isolated venv; 66 unchanged
application source modules. Two removed/replaced fixture containers, three shared fixture
volumes, one consumed UUID, denied replay and retained marker/unchanged ledger checksum.
Actual market requests, real acquired records, production grants, publications/models: zero.
Pilot remains AAPL/MSFT on 2026-09-15 and 2026-10-30, regular XNYS 13:30–20:00UTC/inclusive
19:59:59.999999, IEX/1Min/raw/10000/asc/asof-session-date, two requests/1,560 slots and
max 10pages/30attempts/1,200s/32MiB received/128MiB writes. No scope expansion or missing-bar fill.

## 11. Architecture Decisions

Selected administrator-controlled Debian 12 VM/host; current Docker Desktop only verifies
fixtures. A VM whose host is controlled by the unrestricted operator is not independent.
Reused accepted ADR 026 without modification. Ten-package existing-lock subset avoids adding
Spark/dev tooling to acquisition runtime. Templates default to rejection. Persistent ledger
is initialized once by the administrator, never recreated on startup or restored to erase
consumption. Installer actions remain documented, not automatically applied to the host.

## 12. Security and Governance

No production Alpaca values/.env contents, real signing key or human approval accessed.
Only isolated fixture keys/signatures were generated; private fixture key disappeared with
its temporary/container storage. No writable host path or market dataset was mounted into
the privilege probe. Operator cannot modify protected assets in the tested boundary, but
the Docker daemon owner remains ultimately privileged. No root/hypervisor security claim
against that controller. No live sudo, users, protected host paths, services or trust changed.
Git scanners/diff review exclude all generated state and actual credentials. After verifying
their exact task-owned names, all four fixture volumes (trust/state/output/source snapshot)
were removed; no test key, signature or ledger remains in them. Controlled logs remain in
OS temporary assessment storage; no production volume or dataset was removed.

## 13. Problems and Limitations

Actual administrator-controlled target, role/signing assignments, protected persistent
storage, production installation/configuration and provider/account/human approvals remain
external. Container replacement proves retained fixture state, not physical host reboot,
power-failure durability, filesystem/hardware honesty or production signing independence.
SQLite locking/fsync assumptions and all import/OS ownership require target-host verification.
Application immutability is not WORM against data owner/root; independent retention/custody
is operational. Cooperative timeouts and ambiguous pre-reservation interruption limitations
remain unchanged. No claim of entitlement, correction finality, original PIT or research power.

## 14. Current Project State

Deployment assets and isolated verification are complete; no production deployment or
pilot execution. Public configuration template is disabled. Prior financial/publication
authority stays frozen. Required local checks passed and reviewed assets were committed/
pushed. External target provisioning and execution permission remain unapproved.

## 15. Recommended Next Step

Authorize the named independent administrator to provision the selected Linux environment
and reviewed assets, actual non-admin UID, protected storage/helper/public trust and one-time
ledger, then independently verify target installation, custody and restart behavior. This
permission must exclude real keys/signatures/acquisition until separately approved. Close
all twelve provider/research/operator decisions and exact host-specific execution permission
before signing/consuming a real release. No next milestone is started automatically.

## 16. Decisions Requiring Approval

Target host/VM and hypervisor custody; actual administrator/operator/signer identities;
trusted OS/Python patch/runtime and source staging; persistent storage/retention/recovery;
public trust/ledger provisioning; provider rights/licensing/cost/research limitations;
final bound release and separate exact acquisition authorization. No approvals invented.

## 17. Next-Agent Continuation Instructions

Use only canonical LABGDD/main; never modify LABGDD_NEW. Read AGENTS, ADR 026, prior readiness,
release and new Linux deployment documents plus these templates. Verify actual Git and
unchanged source 0d0a208f.../wheel 12e58357... before reusing evidence. No production trust via
Windows 0777 binds, executor-writable installs or operator-controlled daemon/VM storage.
Never reuse dummy keys, auto-initialize/reset a ledger, pre-consume an execution grant,
resume destructively, overwrite artifacts or infer publication from completion. No credentials,
Alpaca calls, real signing/provisioning/acquisition, financial changes, holdout/ML or next
milestone without the separate authorizations. Rerun focused deployment checks if assets
change; source/scientific changes require broader validation and new approval identities.

**Final deployment outcome: DEPLOYMENT ASSETS READY.** Externally controlled provisioning
and target-host verification are the remaining infrastructure steps. Current Docker Desktop
is not an approved production boundary; provider/research/human approvals and separate exact
execution authorization also remain outstanding. No production activation is implied.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
