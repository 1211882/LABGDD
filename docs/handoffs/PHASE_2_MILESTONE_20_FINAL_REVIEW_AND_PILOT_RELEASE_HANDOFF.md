# LABGDD V2 — Milestone 20 Final Review and Pilot Release Handoff

Dates: 2026-12-06–07. VERIFIED denotes inspection/execution during this task; external
prerequisites remain unverified. Evidence below binds the final frozen source.

## 1. Executive Summary

Status: Completed for independent review, bounded implementation, required local validation,
authorized Git delivery and successful hosted Linux CI. Independently reviewed
the M20 orchestration and added the minimal local signed-release deployment adapter behind
the existing Authority interface. No production trust root, real release, credential access,
market acquisition, publication, real model fitting or holdout inspection occurred. ADR 026
is Accepted for architecture/offline integration only. Scientific contracts and approved
authority are unchanged; operational activation requires external dependencies and approval.

## 2. Repository and Git State

Canonical repository `C:\Users\Deus\Documents\LABGDD`, main, initially clean at
`072de9afe871691cc4e9f038ac3c59765e798dd8`. Origin fetch/push is
`https://github.com/1211882/LABGDD.git`; initial fetch/ancestry matched. No initial unrelated
changes. Implementation commit: `faaea8bc2ce604cfbba79838ecc92997b0bb9982`,
`feat(ml): validate and prepare trusted pilot release`, exactly 14 reviewed files. Normal
push `072de9af..faaea8bc` succeeded; local HEAD, origin/main and git ls-remote matched,
and the tree was clean. Documentation receipt
`0f3b511973d64d8a100d6e77233e47bb6100c370` recorded those Git/CI outcomes and was
normally pushed with matching remote and clean tree. The final scope clarification also
changes only this handoff. Its enclosing commit cannot contain its own SHA; the final
response records the final HEAD/remote commit and
clean-tree result explicitly. No tags, rebases, force pushes or history rewrites.
The historical `LABGDD_NEW` repository is untouched.

## 3. Initial State and Dependencies

Inherited accepted ADRs 014–025, measurement 2.0.0, shared capture engine, fixed-host Alpaca
streaming adapter, immutable Bronze/inspection, planning and twelve operational blockers.
Read AGENTS, current ADR 026, prior M19/M20 handoffs, architecture and relevant implementations.
Prior hosted run 47710629212 was independently checked completed/success; it is historical
evidence, not validation of these changes. Local Python 3.11.9 and dedicated Linux Python 3.11.18,
Spark 4.3.0, PyArrow 21, exchange_calendars 4.11.2 and tzdata 2025.2 are used. OpenSSH and sudo
are new optional Linux release prerequisites, installed only in isolated test containers.
No Python dependency, service, production image or hosted CI workflow changed.

## 4. Implementation Details

`ml.pilot_release` supplies root-protected ReleaseConfig, SignedReleaseStore, BrokerAuthority
and broker_main. OpenSSH verifies canonical exact-scope detached signatures using the fixed
namespace labgdd-historical-pilot-v1 and independently provisioned allowed_signers. The
application cannot sign or select another trust root. A fixed sudo helper authenticates
the original SUDO_UID against a configured positive acquisition UID. The execution user
cannot edit trust assets, helper or private ledger. Trusted interpreter/package/dependency
ownership is a mandatory administrator prerequisite, not inferred from a hash.

The local SQLite ledger uses BEGIN IMMEDIATE, rollback journal DELETE and synchronous FULL.
One transaction commits a reference reservation before UUID assignment; a second rechecks
signature, expiry and revocation, then commits consumed UUID4 before replying. Reopened
state prevents replay; missing/corrupt/wrong-instance state denies and never auto-initializes.
Private test seams do not configure public execution. The core credential, transport,
capture and inspection engine is reused unchanged.

`acquisition_production._deployment` now optionally resolves only protected Linux assets;
this workspace has none and remains disabled. Read-only preflight separates implementation,
protected review attestation, configuration, external approval and readiness. Optional
--approval-reference verifies without consumption. Proposal metadata now says unconfigured
and requires independent Linux provisioning rather than falsely implying no adapter exists.

## 5. Architecture and Data Flow

Independent human review/signing → protected public key/release → root helper/OS principal →
protected durable single-use state → unchanged exact-binding orchestration → credentials →
fixed HTTPS transport/shared budget/capture engine → immutable pending Bronze/companion →
independent inspection. No registry update or automatic publication follows.
Before credentials/effects, each dispatch and completion/inspection, source/configuration,
scope, identity, expiry and revocation are checked. Failed inspection retains capture but
returns failure. Any ambiguous consumption requires independent investigation/revocation,
new signed reference and UUID; no destructive resume or automatic retry of the old grant.

## 6. Scientific and Mathematical Contracts

No scientific formulas, eligibility, missingness, financial schemas or UTC/XNYS semantics
changed. Preserve measurement 2.0.0, H={5,15,30,60}, RV=sqrt(sum(r²)), full histories and
ADR022 A/B/C decision clocks. Historical REST receipt now cannot prove original publication
or client receipt; strict PIT stays false. The unchanged thirty-symbol/six-sector cohort is
declared research membership, not verified historical entity/listing/classification evidence.
No market-data performance, forecasting accuracy or statistical adequacy is claimed.

## 7. Data Contracts and Provenance

Only the current proposed M18 package is regenerated; original M17 evidence is preserved.
Source SHA256: 0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c.
Pilot: f9ea7c7ebdbb850c72c06e0e510da14329c0f5bef27412d73470239244c597e0.
Parent plan: fadfa9ce0ff36d195404070e0936f1d5e93a4c60664269ddc6362d26f2c723e5.
Source-bound study: f64cc6f4037514715a8e13bfced5f14b6b6184cc3dc35dad3da92f5052a08391.
Limits: 561b02ca3741c134df4aec8b597baabf1e7218264513bfe29a02686cface18d5.
Decision: 6bc524a34fb80d67203b336deb26e948a1b492c18258997266164bc77697fb12.
Proposed package: f5fe546a39ebdf54f48db68ace1485711d98a23f124b6afe74ef0d6cf41c0cbe,
3,603 bytes. All authorization/publication/PIT/membership flags remain false.

New deployment-only contracts are ml-pilot-trust-v1 and ml-pilot-signed-release-v1;
neither changes frozen financial/Bronze schemas. Companion capture evidence remains
ml-authorized-acquisition-execution-evidence-v1 with production_equivalent_fixture explicitly
synthetic and unauthorized; future provider_capture is retrieval permission, not publication.
No real capture identity exists from this task. Proposal output is canonical Windows-owned
data/historical_pilots; a future Linux deployment must independently approve its actual
normalized output path and full binding, never reuse another host's signed scope.

## 8. Files Changed

- src/labgdd/ml/pilot_release.py: signed verifier, protected configuration, durable state,
  client/helper and administrator-only explicit initialization/revocation.
- src/labgdd/runners/pilot_authority.py: fixed privileged helper module target.
- src/labgdd/ml/acquisition_production.py: optional protected deployment and separated preflight.
- src/labgdd/ml/acquisition_pilot.py: accurate proposed/unconfigured release metadata.
- src/labgdd/runners/acquisition_preflight.py: optional public reference for verification only.
- tests/integration/test_pilot_release.py: real signature/disk/concurrency/process-death tests.
- scripts/probe_pilot_privileges.py: isolated Linux root/sudo/unprivileged fixture probe.
- docker/spark-batch/Dockerfile.authority-test: dedicated OpenSSH/sudo test layer only.
- scripts/smoke_wheel.py: imports new release/helper modules from the clean wheel.
- docs/decisions/026-trusted-historical-pilot-execution.md: reviewed local trust contract.
- docs/architecture/PHASE2_HISTORICAL_ACQUISITION_EXECUTION.md: final review architecture.
- docs/operations/HISTORICAL_PILOT_RELEASE.md: exact administrator/reviewer/operator runbook.
- docs/research/MILESTONE_18_PILOT_APPROVAL_PACKAGE.proposed.json: final source-bound proposal.
- This handoff: review, validation, release blockers and continuation evidence.

No tracked file is removed. Fixtures, keys, ledgers, build products, logs, tool layers and
test snapshots remain outside Git; test signatures are generated only in isolated storage.

## 9. Validation Evidence

Passed: Windows/Linux Ruff format/check; strict mypy (138 files); dependency consistency;
repository/index scanner: 289 snapshot files and 290 final files; actual canonical staged/working whitespace checks;
Linux package build and clean wheel installation/import/module/console/check-only ingestion
CLI/pip checks outside the repository. All 66 wheel Python modules match exact source bytes;
wheel SHA-256: 12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710.
The focused run completed with 390 passed/one Spark setup error in 1,063.42s. The error was
container hostname DNS (UnknownHostException), caused by omitting the isolated loopback
hostname configuration from that command. Rerunning the exact affected test with
--hostname labgdd-sector --add-host labgdd-sector:127.0.0.1 and SPARK_LOCAL_IP=127.0.0.1
passed in 13.97s. All 391 focused cases are therefore covered by passing executions;
the initial errored invocation is explicitly not a passing suite. Zero focused skips.
The full suite used that configuration from the start and passed 1,258 tests, zero skips,
nine existing pinned-PySpark toJSON API warnings in 2,590.07s (43m10s), exit 0. It covers
the complete transport/executor/Bronze/authorization suite, native physical/financial parity,
publication/authority regressions and scientific availability contracts against exact source.

Executed final isolated root privilege probe: actual root-protected config/key/helper/ledger,
actual sudo authentication, successful synthetic capture with two mocked provider opens,
zero real market requests, denied replay and unchanged capture. Source matched final SHA.
Initial twenty signature tests passed in 285.06s before three additional second-transaction
regressions; all 23 pass within the final focused run. Tests include foreign key/namespace/signature,
changed scope/source/limits/destination/operator, expiry/revocation, missing/corrupt/state
instance mismatch, spawned concurrent consumers and killed durable reservation.
Inherited orchestration tests additionally cover credentials failure, HTTP/errors/budgets,
partial capture, failed inspection, cancellation and repeated scope checks.

Material harness corrections: an inherited package in the image prevented the first
privilege probe's exclusive install, corrected with a fresh root-owned isolated venv;
the minimal test image lacked Ruff, corrected using a separate locked development-tool
layer, without changing production; initial-index whitespace checking misclassified
historical reference line endings, corrected by checking the real canonical parent diff.
No frozen reference bytes were changed or security failure suppressed. Git-normalized
non-bound text and raw-bound source/config bytes are distinguished. Source/index/snapshot
raw parity covers 138 Python files; 289 tracked snapshot files match exact index bytes.

Actual commands include python -m ruff format --check ., python -m ruff check ., python -m
mypy, python -m pip check, python scripts/check_repository.py [--staged], python -m build
--no-isolation, python scripts/smoke_wheel.py dist/labgdd_v2-0.4.0-py3-none-any.whl --config
config/project.toml, git diff --cached --check and git diff --check. Linux containers run
with --network none, source/data read-only; signing fixtures are temporary and synthetic.

The full container executes `python -m pytest -q -p no:cacheprovider` from the exact
Git-index snapshot, --user 10001, --hostname labgdd-sector,
--add-host labgdd-sector:127.0.0.1, SPARK_LOCAL_IP=127.0.0.1, PYTHONPATH=/workspace/src,
PYTHONDONTWRITEBYTECODE=1 and explicit Git safe.directory=/workspace. Full collection
independently returned 1,258 tests. The dedicated authority-test image identity is
sha256:0bd0aaf499277e3f179fab988aca08ebaffb7307b3e07b592ad5b584e353e046.
The root probe executes `python scripts/probe_pilot_privileges.py` in that image with
--network none, --user 0, read-only snapshot and LABGDD_ISOLATED_AUTHORITY_PROBE=1. It
provisions only that disposable container. The additional tools layer installs the existing
requirements-dev.lock with --require-hashes; network is disabled again for all validation.

Hosted evidence: [GitHub Actions 47721118478](https://github.com/1211882/LABGDD/actions/runs/47721118478)
at exact implementation commit faaea8bc2ce604cfbba79838ecc92997b0bb9982 completed/success;
the single Ubuntu 24.04 `checks` job 146308775777 completed/success, verified through the
GitHub API. The unchanged fast workflow runs bounded core smoke and quality/build/security
steps. No Windows job and no hosted full-suite run exist by design. The 1,258-test full
result is local offline Linux evidence, not an invented hosted count. The documentation-only
receipt is excluded by existing workflow path filters and does not change tested source.

## 10. Quantitative Results

Exact proposed pilot: sessions 2026-09-15 and 2026-10-30, AAPL/MSFT in each session,
two logical requests, 1,560 nominal slots, IEX/1Min/raw,
session-date asof, 10000/asc, regular XNYS 13:30–20:00UTC/inclusive19:59:59.999999.
Caps remain 10 pages, 30 HTTP attempts, 1,200s, 32 MiB received, 128 MiB cumulative writes,
16 MiB per response, 64 KiB diagnostics and 64 MiB free margin. No scope expansion.
Actual real market requests/records/acquisitions/publications/models: zero.
Concurrent test accepts one consumer and rejects the other; killed reservation retains
NULL UUID/reserved state. These are execution integrity results, not financial statistics.

## 11. Architecture Decisions

ADR 026 Accepted on 2026-12-07, limited to architecture/offline integration after all required
local gates passed. No material orchestration defect was reproduced in this final review;
the actual missing deployment adapter was the execution prerequisite addressed. Material
failure scenarios are independently exercised with real signatures, disk/process state and
the actual privileged boundary; the original orchestration's injected tests are not treated
as durable replay or operator-authentication proof.
Root-protected local helper plus standard SSHSIG and embedded SQLite supplies the required
separate ownership boundary without a cloud service or cluster. Rejected signature-only,
executor-writable or in-memory-only consumption because they cannot prevent durable replay.
Production provisioning, human signing, operational/account rights and execution approval
remain separate. Accepted ADRs 014–025 and approved financial authority remain unchanged.

## 12. Security and Governance

No production credential values or .env contents read, logged or copied; preflight enumerates
environment names only. .env stays ignored/untracked; example placeholders pass the scanner.
No private key or real signed approval is tracked. Root test infrastructure exists only in
ephemeral offline containers. No Alpaca/network acquisition, registry mutation, real
authorization, source-repository modification, destructive resume or holdout access occurs.
Only official provider/SSH/SQLite documentation supports general interface claims; account
entitlements, licenses and costs remain unverified. See the runbook's direct links to
[US stock bars](https://docs.alpaca.markets/us/reference/stockbars),
[OpenSSH signatures](https://man.openbsd.org/ssh-keygen.1) and
[SQLite atomic commit](https://www.sqlite.org/atomiccommit.html).
Git delivery used a fetched ancestry check and normal fast-forward push after local gates.

## 13. Problems and Limitations

Production Linux administrator, reviewed installed wheel/helper/
sudoers, independently controlled signing key/public trust, protected durable ledger,
source-review attestation, authenticated operator, trustworthy clock/storage and all twelve
human/provider decisions are missing. Windows production activation is unsupported.
Root compromise/admin rollback, hostile trusted Python, incorrect sudo configuration,
broken fsync/locking/hardware and unrecorded pre-reservation interruptions are outside the
single-host guarantee. Ambiguous results require revocation/new authorization. Cooperative
timeouts cannot forcibly preempt DNS/TLS/OS/foreign callbacks or retract received bytes.
IEX is venue-specific; complete minutes/correction finality/historical membership/PIT and
research adequacy remain unproven. No statistical claim follows from a two-session pilot.

## 14. Current Project State

Minimal signed deployment mechanism is implemented and offline-tested, not operationally
configured or externally approved. Existing shared capture/transport/Bronze inspection is
reused. Current preflight returns2/blocked, trust unconfigured, all twelve approvals
unverified, readiness/execution/publication false, credential values unread. No real pilot
was executed. Frozen Individual/Expected/Sector authority is unaffected.

## 15. Recommended Next Step

After final review/delivery, independently provision the documented protected Linux release
boundary and resolve provider/account/human approvals for only the existing exact pilot.
Acceptance requires reviewed final source, OS principal and storage protection, durable
ledger, valid externally signed exact binding and explicit separate execution permission.
Do not perform activation or acquisition automatically. No new planning framework is needed.

## 16. Decisions Requiring Approval

External administrator/trust provisioning; independent approver/key custody and source review;
actual Alpaca entitlements/licensing/research rights/cost/rate limits; operator and output
ownership; correction/recovery/availability limitations; exact pilot execution permission.
Architecture/offline acceptance is not permission for any of these operations.

## 17. Next-Agent Continuation Instructions

Work only in canonical LABGDD/main; never change LABGDD_NEW. Read AGENTS, ADR 026, this report,
runbook, acquisition_production/pilot_release and signature/orchestration tests. Verify Git
and final source hash before trusting these results. Reuse final offline evidence only if
source bytes match; changed source requires package regeneration/review/new signature.
Keep production configuration absent until independently authorized. Do not read credentials,
call Alpaca, sign a real release, activate registries, train real models, inspect holdout
labels or start another milestone. Investigate/revoke any ambiguous grant; never reset ledger,
reuse execution UUIDs, overwrite captures or infer approval from completed files.

Final decision: **BLOCKED BY EXTERNAL DEPENDENCIES** for real execution. The bounded
implementation and complete offline validation are finished; protected operational trust,
provider/account rights and independent human approvals remain absent. No technical failure
from the final validation is unresolved, and the pilot has not been executed.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
