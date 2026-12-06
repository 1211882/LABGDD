# LABGDD V2 - Milestone 18 Windows CI Remediation Handoff

Date: 2026-12-06. VERIFIED facts are from this execution; pending checks are explicit.

## 1. Executive Summary

Status: Completed for bounded corrections, full local cross-platform validation,
authorized implementation delivery and successful Ubuntu/Windows GitHub CI. Continue accepted Milestone 18 by
reproducing Windows pytest failures, applying bounded portability fixes and assessing
pilot release readiness. A fresh CRLF checkout reproduced invalid TOML in the synthetic
winter/early-close fixture. Exact checkout tests additionally exposed CRLF changes to
hash-bound configuration/proposal bytes. Fixes affect tests and checkout policy only.
No application source, financial formula, dataset, registry or ADR acceptance changed.
The pilot remains unapproved and is not operationally launchable: production execution
still denies, and no trusted production adapter is supplied.

## 2. Repository and Git State

Canonical C:\Users\Deus\Documents\LABGDD; main; initially clean at
48c3db0ff496af948e756d8ba3c08251e6625343. Origin fetch/push URL:
https://github.com/1211882/LABGDD.git. Fetch verified origin/main matched HEAD and
merge-base --is-ancestor origin/main HEAD returned 0. No unrelated initial changes.
Implementation commit:e51734c8f8c3a65a8c4b3d6258b5c0d878edbd5c,
fix(ci): restore Windows parity for acquisition execution, exactly five reviewed files.
Normal push succeeded48c3db0f..e51734c8,main->origin/main. LocalHEAD,origin/main and
independent git ls-remote matched the full implementationSHA; the tree was clean.
This handoff receives a separately validated documentation-only delivery receipt.
Its enclosing SHA/final remote identity are recorded in the final response because a
commit cannot contain its own SHA. Source/test/config bytes remain frozen after gates.
No tags, force push, rebase or history rewrite. LABGDD_NEW remains untouched.

## 3. Initial State and Dependencies

Read AGENTS, accepted ADRs014-024, both M18 handoffs, workflow and acquisition,
Bronze/planning/executor/testing contracts. Inherited acceptance covers guarded
synthetic execution only, not a production provider or acquisition permission.
Checks workflow uses ubuntu-24.04/windows-latest, Python3.11.9, hash-locked development
dependencies, editable install and unfiltered python -m pytest; no workflow environment
variables are declared. Disposable Windows environments use the same Python/pins/install
commands, fresh editable installations, real core.autocrlf=true materialization and no
PYTHONPATH override for full pytest. Bytecode writing is disabled to keep snapshots clean.
Locked dependencies retain Spark4.3.0,PyArrow21.0.0,exchange_calendars4.11.2,tzdata2025.2.
The old canonical editable environment points to LABGDD_NEW and is not used as evidence
of a faithful fresh workflow installation.

## 4. Implementation Details

The synthetic alternate-calendar test previously decoded raw CRLF and passed it to
write_text on Windows, producing CRCRLF and a legitimate strict-parser rejection.
It now parameterizes LF/CRLF and writes exact UTF-8 bytes, retaining all original
calendar, early-close, winter UTC and immutable-input assertions. The parser is unchanged.
The Git attributes policy now pins config/**/*.toml and the current M18 proposal JSON
to LF, supplementing existing Python LF rules. No referenced values or committed
configuration bytes changed. New checkout tests compare index bytes after real Git
materialization under core.autocrlf=false/true; fixture files are removed before checkout
so Git's stat cache cannot create a false pass. Nested configurations are included.

## 5. Architecture and Data Flow

No pipeline redesign. Proposed plan/selection/limits -> denied production boundary or
private scripted synthetic transport -> immutable attempt capture/Bronze -> inspection
-> pending synthetic evidence. The public execute_production still immediately raises
PermissionError before credential/environment/network/output/UUID/registry operations.
No new transport, environment bypass, writer, service or approval mechanism was added.
Private Python seams are trusted test interfaces, not malicious-code sandboxes.

## 6. Scientific and Mathematical Contracts

Measurement2.0.0, H={5,15,30,60}, RV=sqrt(sum(r^2)), complete histories/targets,
null/missingness/reason rules and scalar/native tolerances remain unchanged. Preserve
UTC/XNYS and ADR022A/B/C. Retrieval now does not prove original historical availability;
strict PIT remains false. No filling, annualization, correction ordering, model fitting,
holdout-label access or real Sector staging occurred. Alternate dates in regression
tests are synthetic temporary proposals, not changes to the actual research/holdout.

## 7. Data Contracts and Provenance

Application source remains dd2fbe571ce2b13cc94d03363ff021ad6dec5c3a2bc21c7d9b47e36f2c48c24c.
Pilot f72b24efe6d178b286d8c04eea3975c8f43e4f86a7247029a28b88093a29b5c3.
Canonical proposal regenerated exactly:3562bytes, SHA256
1ee5ca5e0f7523d1e90cf2b5173732c4e71c5f37f437f0e31b8ba7bfa2a65082.
Runtime limits SHA256561b02ca3741c134df4aec8b597baabf1e7218264513bfe29a02686cface18d5.
Unchanged project configuration SHA256:
3e876b3a5c4bd33ea71a9db79eb71bf0abcc2e1e5a263fc516ec2970bd0c6aae.
The corrected freshly materialized Windows snapshot matches the index for all128 Python
files,24TOML configurations and this JSON:153 critical files. Original Python-only
attributes already preserved all127 inherited Python files, but did not protect TOML/JSON.
No real run identity, market artifact, manifest or publication authority was created.

## 8. Files Changed

- .gitattributes: stable bytes for nested/root hash-bound config and current proposal.
- tests/integration/test_acquisition_execution.py: LF/CRLF alternate-calendar fixture.
- tests/unit/test_checkout_provenance.py: offline forced Git checkout byte parity.
- docs/architecture/PHASE2_HISTORICAL_ACQUISITION_EXECUTION.md: portability/readiness limits.
- docs/handoffs/PHASE_2_MILESTONE_18_WINDOWS_CI_REMEDIATION_HANDOFF.md: this new report.

No application/config/registry/research data files were changed. Earlier handoffs remain
intact. Disposable environments, snapshots, logs/builds and synthetic outputs stay outside
Git; no credentials, .env, market data, Parquet, models or caches are intended for staging.

## 9. Validation Evidence

All four required CI runs were queried independently:46464853009,46465139094,
46481554650,46481851780. Every Ubuntu job completed/success; every Windows job
completed/failure at python -m pytest. Latest public job logs returned Forbidden;
annotations report only exit1. Windows job IDs respectively142010630164,142011656103,
142069938971,142071008677; the latest annotation is at workflow line347.
Remote failing-test names/tracebacks are unavailable,
so the precise remote cause is not asserted from those annotations alone.
Fresh unchanged Windows checkout independently reproduced
 test_early_close_and_winter_capture_with_explicit_synthetic_proposal:
ValueError: study protocol: invalid or changed unapproved proposal, from study TOML load.
Individual reproduction:1failed2.22s. Explicit LF/CRLF regression before correction:
1failed,1passed10.82s. The unfiltered original Windows diagnostic was deliberately interrupted after reproducing
the fixture failure and reaching native Spark tests; no complete baseline count is claimed.
Only its positively identified task-owned process tree was stopped; corrected full runs
were preserved. Individual before-fix failure receipts above remain the diagnostic evidence.
Checkout regression initially falsely passed by reusing existing files; forced actual
materialization then reproduced1failed/1passed3.48s. Extending to nested TOML exposed
three further unprotected files:1failed/1passed3.77s. After corrected recursive rule:
2passed4.21s. Focused combined fixture/checkout corrections:4passed17.44s.
Ruff format/check passed128files; strict mypy passed128files; pip check found no broken
requirements. Final executor/Bronze/readiness/checkout run:182passed241.96s, exit0.
Corrected full Windows python -m pytest:PASSED,998passed,107skipped,0pytest warnings,
2191.03s(36m31s),exit0. Skips are106unchanged Windows-native exclusions plus one
absent optional approved AAPL Silver dataset in the fresh checkout, matching CI data absence. Initial full Linux completed with2failed,1103passed,zero skips,9existing PySpark
toJSON warnings in2920.90s(48m40s),exit1. Both failures were environment errors in
the new checkout tests:
Git rejected /workspace as dubious ownership because the host-owned read-only Git
metadata differs from container UID10001. This is not a product/parser/financial defect.
The disposable runner now trusts only the exact reviewed /workspace path through
GIT_CONFIG_COUNT=1,GIT_CONFIG_KEY_0=safe.directory,GIT_CONFIG_VALUE_0=/workspace,
matching checkout trust without wildcard trust, global writes or product changes.
Both regressions then passed2tests3.57s. Complete unchanged-source rerun:PASSED,
1105tests,zero skips,9existing PySpark toJSON warnings,2219.48s(36m59s),exit0;
network none, read-only snapshot and frozen data, dedicated test image
labgdd-portability-test:with-git. Existing Windows native skips are unchanged; no skip
was added to hide failures. Build and clean-wheel smoke passed for0.4.0; repository security passed270candidate files.
All128Python files match exact worktree/index/test-snapshot bytes;61packaged modules
match the wheel. WheelSHA256:62c07d87ec19c487a9bbf7ff02d3bdcb281658c97a9859c14cf39331cc3cfcbc.
Both full Windows/Linux gates passed. Final repository/staged security passed270files;
exact five-file inventory, whitespace and remote ancestry passed before commit.
A final guard verified source/index/test-snapshot byte equality, unchanged protected
source/config/ADR/reference files, branch/URLs/baseline and both platform exit0 receipts.
New implementation CI:https://github.com/1211882/LABGDD/actions/runs/47683413427,
head e51734c8f8c3a65a8c4b3d6258b5c0d878edbd5c. At the initial post-push check,
both jobs were in_progress. Final API verification confirmed the workflow and both
checks(ubuntu-24.04),job146189454132,and checks(windows-latest),job146189453808,
completed/success on the exact implementation SHA. All required setup, dependency,
format/lint/mypy,pytest,pip-check,build,clean-wheel,CLI and security gates completed.
Remote pytest counts/logs were not retrieved; the exact local counts above are separate
evidence. The documentation-only receipt triggers its own run, reported separately in
the final response rather than falsely inferred successful.

Commands executed (temporary roots are task-owned disposable directories):
python -m venv <environment>; python -m pip install --require-hashes -r requirements-dev.lock;
python -m pip install --no-build-isolation --no-deps -e <snapshot>; python -m pytest;
python -m ruff format --check .; python -m ruff check .;
python -m mypy --cache-dir <task-temp>/mypy-cache; python -m pip check;
python -m pytest tests/integration/test_acquisition_execution.py
 tests/integration/test_acquisition_execution_review.py
 tests/integration/test_historical_acquisition.py tests/unit/test_acquisition_readiness.py
 tests/unit/test_checkout_provenance.py -q -p no:cacheprovider;
python -m build --no-isolation <snapshot>;
python scripts/smoke_wheel.py <wheel> --config config/project.toml;
python scripts/check_repository.py and --staged; git diff --check/--cached --check.
Full Linux uses docker run --rm --hostname labgdd-sector --network none
--add-host labgdd-sector:127.0.0.1 --user 10001 with read-only /workspace source and
/workspace/data frozen evidence mounts, PYTHONPATH=/workspace/src,
PYTHONDONTWRITEBYTECODE=1, PYTHONUNBUFFERED=1, SPARK_LOCAL_IP=127.0.0.1,
GIT_CONFIG_COUNT=1,GIT_CONFIG_KEY_0=safe.directory,GIT_CONFIG_VALUE_0=/workspace;
--entrypoint python labgdd-portability-test:with-git -m pytest -q -p no:cacheprovider.
Dedicated Linux image SHA256:f4c471bea6a7a5c0578d2170a44c4ad860b48262b5b9c87f7064d508ad69add9.
Actual local Java is Temurin21.0.12.1+1. The Windows-hosted CI image is not claimed identical.

## 10. Quantitative Results

Unchanged proposed pilot:Sep15/Oct30,2026;AAPL/MSFT;two regular XNYS sessions,
13:30-20:00UTC; inclusive provider end19:59:59.999999; session-date asof;
IEX/1Min/raw/limit10000/asc. Two requests,780slots each,1560total; max10pages/30attempts.
Defaults32MiB admitted bodies,128MiB cumulative writes,16MiB per response,1200seconds,
64KiB diagnostics,64MiB free margin. Planned canonical data/historical_pilots does not
exist; it was not created. Initial free disk39452590080bytes is a point-in-time check,
not a reservation, ownership approval or capacity guarantee. Real observations:zero.

## 11. Architecture Decisions

Accepted ADRs014-024 remain unchanged. Bounded correction addresses test construction
and exact checkout provenance, not parser strictness or financial algorithms. Rejected:
relaxing raw-byte fingerprints, disabling Windows tests, silently skipping native
coverage or assuming a public CI exit code establishes a specific traceback.

## 12. Security and Governance

No Alpaca credentials were read/exposed or authenticated requests executed. Full Linux
runs disable networking and mount frozen evidence read-only. Windows fixtures use mocked
transports, not real provider clients. Dependency installation/GitHub queries are distinct
from market-data operations. No production transport/credential reader was activated.
Registry, dataset, research-reference and source-code inventories must remain unchanged.
Security and exact staged inventory are checked before any authorized commit/push.

## 13. Problems and Limitations

Public CI log access is unavailable, so local reproduction is independently verified
rather than falsely described as retrieved remote traceback. Both final full Windows and offline Linux runs passed. The initial Linux environment
failure and its exact-path runner correction remain recorded above.
Fresh local Windows is not the GitHub-hosted runner image; actual post-push Windows
and Ubuntu CI both completed/success, establishing separate hosted verification. Original availability, IEX consolidated coverage, historical listing/
sector truth, correction finality and empirical latency remain unverified. Local atomic
hard links are not proven power-loss durability; synchronous callbacks cannot be forcibly
preempted; quotas measure admitted bodies/writes, not wire/block allocation.

## 14. Current Project State

Confirmed portability defects are corrected. Focused, complete Windows/Linux and all
local package/security/parity gates passed. Implementation delivery is verified;
new GitHub Actions passed on Ubuntu and Windows as recorded in section9. Planning and synthetic executor foundations exist,
but operational real-pilot readiness remains blocked. An approval flag alone cannot
unlock the unconditional denial or supply a missing reviewed production adapter.

## 15. Recommended Next Step

Review this bounded fix and its successful remote CI evidence, then separately review the
trusted production integration and exact operational approval package. Require explicit
provider/owner/storage/research and execution evidence before any real pilot. Do not
start a new architecture milestone or acquisition automatically.

## 16. Decisions Requiring Approval

All twelve pilot blockers remain unresolved:exact inventory, provider entitlement/licensing,
costs, runtime ceilings, research use, membership status, output location, immutable policy,
availability limitations, correction/reacquisition, responsible operator and execution.
No provider entitlement, licensing, costs, ownership, historical truth or execution
permission is self-approved by these tests or by ADR024 acceptance.

## 17. Next-Agent Continuation Instructions

Use only canonical LABGDD/main; verify final Git/CI receipts. Task-local logs/snapshot
locations are recorded in %TEMP%/labgdd-m18-windows-state.json (no credentials). Read AGENTS, ADR024,
this report, workflow, new checkout tests and executor/pilot. Preserve the failed baseline
and corrected-run distinction; use fresh editable environments, not historical .pth.
Recompute exact identities after any application/config byte change, never normalize
away a fingerprint mismatch. Keep frozen data read-only; retain all existing guards and
scientific tolerances. Never modify LABGDD_NEW, load Alpaca credentials, acquire data,
activate registries, inspect holdout labels, fit real models or progress without authorization.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
