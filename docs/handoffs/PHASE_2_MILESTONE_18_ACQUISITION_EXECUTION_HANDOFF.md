# LABGDD V2 - Milestone 18 Acquisition Execution Handoff

Date: 2026-11-30. VERIFIED means executed/inspected; PROPOSED means unapproved.

## 1. Executive Summary

Phase 2, Milestone 18: guarded historical acquisition pilot foundation. Status: Completed
for bounded implementation, final local validation and authorized Git delivery.
New remote CI remains pending as recorded below. Implemented proposed exact
pilot selection, denied production boundary, injected synthetic streaming executor,
runtime quotas, immutable capture/recovery and read-only physical inspection. No real
requests/credentials/data/models/holdout access/publication. ADR024 stays Proposed.

## 2. Repository and Git State

Canonical C:\Users\Deus\Documents\LABGDD; main; initially clean at
7da75742fefcf2fdc37372ca2edd03dcf9abb04c. Origin fetch/push URL
https://github.com/1211882/LABGDD.git; fetched baseline/ancestry matched. No unrelated
initial changes. All local gates passed. Implementation commit
880c8f1e75f2d6dd264d8e71550368f1a632ebff, message
feat(ml): implement guarded historical acquisition executor,
contains exactly the twelve intended files. Normal push succeeded7da75742..880c8f1e
main->origin/main. Local HEAD, tracking origin/main and independent git ls-remote
all matched the full implementation SHA; working tree was clean. This handoff then
receives a separately validated documentation-only delivery receipt commit. Its own
SHA/final remote/clean state are recorded in the final response because the enclosing
commit cannot contain its own SHA. No source/configuration/test bytes changed after
successful final gates. No tags,
force-push, rebase, reset or history rewrite. LABGDD_NEW untouched. The enclosing
receipt cannot embed its own SHA; final response records its verified Git identity.

## 3. Initial State and Dependencies

Read AGENTS, accepted ADR014-023, M16/M17 final handoffs/context/implementation plan,
Alpaca/Bronze/calendar/research/financial authority and availability/planning contracts.
Inherited1019-test result is prior evidence, not substituted for current gates.
Both prerequisite runs independently completed/success on Ubuntu and Windows:
https://github.com/1211882/LABGDD/actions/runs/46435914344
https://github.com/1211882/LABGDD/actions/runs/46436185789
Initial edit attempt was not executed because automatic approval review hit a usage
limit. After user continuation, normal reviewed escalation succeeded. No bypass occurred.
Use existing Python3.11.9 locally and Linux3.11.18/Spark4.3.0/PyArrow21/calendar4.11.2 /
tzdata2025.2 dedicated test environment. No dependency/lock/version/production-image change.

## 4. Implementation Details

PilotSelection/PilotPlan/PilotRequest derive a distinct scope from accepted AcquisitionPlan;
no relaxed full30-symbol planner. Unknown symbols, holdout sessions and foreign source
fail closed. execute_production always raises PermissionError before effects, including
approved=True claims. There is no execute CLI, real provider adapter or env bypass.
RuntimeLimits, _Budget, _Fetcher, _Storage and private _execute_synthetic are exercised
only through scripted test transports. Existing AlpacaREST owns retry/status/Retry-After;
existing parse_page/normalize_observation/observation_id and Bronze schemas are reused.
Optional storage_factory/_open/finished_at hooks retain original defaults. UTC terminal
clock input is validated. Structural manifest-request typing supports exact pilot subsets.

## 5. Architecture and Data Flow

Explicit parent/selection/limits -> proposed pilot/checklist. Trusted test seam accepts
explicit UUID, owned existing temporary root, settings identity, streaming transport,
UTC/monotonic clock and cancellation. Per-unit UUID5(execution,request) binds identity.
Initial receipt -> all attempt bodies/receipts -> unchanged Bronze v1 -> independent
physical/raw validation -> execution terminal inventory. Complete synthetic evidence
remains pending and grants no provider authenticity, execution/PIT/publication approval.
No newest-run lookup, approval registry mutation or new financial/Spark engine.

## 6. Scientific and Mathematical Contracts

Measurement2.0.0 and ADR022A/B/C unchanged; H5/15/30/60, existing RVsqrt(sum(r^2)),
full histories, missingness and abs1e-12/rel1e-10 parity retained. No filling, zeroing,
annualization, provider revision ordering or formulas added. Receipt/commit timestamps
refer to capture, never original availability of historical bars. All execution evidence
is synthetic_fixture, original availability unknown, strictPITfalse. No real fitting,
performance, calibration, statistical adequacy or holdout-custody claim.

## 7. Data Contracts and Provenance

New contracts:ml-acquisition-pilot-v1,ml-acquisition-runtime-limits-v1 and
ml-acquisition-execution-evidence-v1. Bronze v1 frozen artifacts/schema preserved;
versioned companion adds exact attempts, bounded raw chunks, identity/parameters,
provider metadata allowlist, UTC receipt/file-commit clocks, parse/error state,
source/config/scope identities and inventory. Complete/partial is separate from pending
publication and denied execution. Verified final identities:
- Processing source:fa660d791f99b1e402d676ed7c505136a11d453d59b1672c38a8d0b41c03ff23.
- Parent plan:98a2974e7bc70e680e8dd63f74ec49f250149138b90c804fb8cc418c063d4920.
- Source-bound study:6633778ba0152640aa7d8528bff8e6e1a5406173796ce7d6ebe4da8e7403bb80.
- Unchanged scope:f7c4f0b2fbfbab6bbcab157f8fc93f30aa6c6f606752f965aeec273bef0b8c40.
- Pilot:cd25dacbae6160bbee27d3d20062f5167e6f2e2a414c6678a72ae4f9344eb9ac.
- Runtime limits:561b02ca3741c134df4aec8b597baabf1e7218264513bfe29a02686cface18d5.
- Approval decision:bc2b0056c84b859258e427cd51327a09867b866071b2a246b7d728e23a7609d2.
- Proposed JSON3562bytes:b69003ad9e1409500cfbddb56bfa17174adaa1dd1612f9b175d7fa8161063360.
The checklist binds proposed C:\Users\Deus\Documents\LABGDD\data\historical_pilots;
this directory was not created or used. Different proposed operational roots change
that decision identity. Canonical bytes regenerated exactly on the canonical host;
 no real execution UUID or dataset was allocated. Original approved research,
all registries, accepted ADR014-023 and the full proposal remain unchanged. The M17
package retains its historical source identity and is not relabeled for new source.

## 8. Files Changed

Added config/ml_acquisition_pilot.proposed.toml;src/labgdd/ml/acquisition_pilot.py;
src/labgdd/ml/acquisition_execution.py;tests/integration/test_acquisition_execution.py;
docs/decisions/024-historical-acquisition-execution.md;
docs/architecture/PHASE2_HISTORICAL_ACQUISITION_EXECUTION.md;
docs/research/MILESTONE_18_PILOT_APPROVAL_PACKAGE.proposed.json;this new handoff.
Modified src/labgdd/adapters/bronze.py (exclusive stream/UTC clock hooks),
src/labgdd/processing/historical.py (storage factory),
src/labgdd/ml/acquisition_evidence.py (structural inspection request),
scripts/smoke_wheel.py (imports). Twelve intended files, no removals. Temporary
logs/builds/snapshots/Parquet remain outside tracked inventory. No old handoff overwritten.

## 9. Validation Evidence

Initial synthetic12passed24.65s; expanded38passed57.15s. Later49passed90.70s, strict
mypy126passed. Compatibility145passed95.59s. Earlier compatibility149passed64.97s; final corrected focused compatibility
152passed68.48s. The intermediate quota-corrected run passed151cases115.71s. Ruff format/lint and strict
mypy126files passed; pip check reported no broken dependencies. Final sdist/wheel0.4.0
built and clean isolated wheel installation/imports/module+console CLI/pip check passed.
WheelSHA2568a9f74434356167afa12d9ad5db6df575148196793f31af4dcbf2d06d82e06d1.
All126Python files match worktree/index/test/build snapshots and packaged Python.
Proposed package regenerates exactly. Repository and staged scans passed266files;
whitespace passed. Complete final offline Linux suite PASSED **1075 tests, zero skips, 9 warnings in
2169.16s (36m09s), exit0**, on the exact final source, network none, read-only source
and frozen financial data. Nine existing PySpark DataFrame.toJSON future-return-type
warnings were emitted by Sector execution/publication regressions. Native Spark physical /
manifest/calendar checks, all prior Gold/Silver/Sector/ML and independent financial
parity/availability/decision-time regressions executed. No native skip is substituted. Intermediate annotation /
format issues and one missed constructor-signature edit were corrected without ignores.
A running focus rejected a changed package source mid-development (45passed/1failure);
the guard was preserved and rerun on fixed source. A synthetic alternate calendar fixture
accidentally modified fold dates, correctly failed after47passes; the fixture now changes
only main dates, without relaxing scientific validation. Partial HTTP200 timeout is
recorded as observed200/error and adapted to transient retry, not fabricated provider503.
No tests disabled. Final source is frozen before complete testing.

Commands: python -m ruff format --check --no-cache .;python -m ruff check --no-cache .;
python -m mypy --cache-dir <temporary>;python -m pytest
 tests/integration/test_acquisition_execution.py tests/integration/test_historical_acquisition.py
 tests/unit/test_acquisition_readiness.py -x -q -p no:cacheprovider;
python -m pytest -q -p no:cacheprovider (dedicated Linux network none/read-only frozen data);
python -m pip check;python -m build --no-isolation <snapshot>;
python scripts/smoke_wheel.py <wheel> --config config/project.toml;
python scripts/check_repository.py and --staged;git diff --check/--cached --check.
Final local counts/build/security/parity are recorded above; new remote CI is reported
separately after delivery and must not be assumed successful.
Implementation CI for exact880c8f1e75f2d6dd264d8e71550368f1a632ebff:
https://github.com/1211882/LABGDD/actions/runs/46464853009
At the post-push API check checks(ubuntu-24.04) and checks(windows-latest) were both
in_progress with no conclusion. These are pending, not successes. The completed local
1075-test Linux run is independent evidence. Windows was not awaited. The final receipt
commit triggers a separate run, whose actual status is recorded in the final response.

## 10. Quantitative Results

Proposed pilot:Sep15/Oct30,2026;AAPL/MSFT;two regular XNYS sessions,1560nominal slots,
max10pages/30attempts. Avoid approved Sep14 evidence and final holdout; infrastructure
verification only, not performance/regime selection. Parent stays62sessions/30symbols /
sixdeclared sectors/720000slots/62requests/930attempts. Membership remains unapproved.
Defaults:2logicalrequests/30attempts/10pages/32MiB admitted bodies/128MiB cumulative
writes/16MiB response/1200s/64KiB diagnostics/64MiB free-space margin. Request timeout
is capped by remaining monotonic time. Exact ceilings are proposals, not permission.
Synthetic one-page example:4observations,780slots,776missing; empty snapshots may
complete with gaps. Real observations/requests/models/publications:zero.

## 11. Architecture Decisions

ADR024 Proposed. Preserve Bronze v1; add versioned companion rather than changing
approved schema. Reuse accepted parsers/calendar/retry/writer and external authority.
Exclusive pending files+file fsync+local hard-link publication never overwrite existing
artifacts. No directory/power-loss durability or distributed/object-store guarantees.
Completed body/page evidence is independent of financial completeness or approval.

## 12. Security and Governance

No production credential read, Alpaca request, real market acquisition, holdout inspection,
registry activation or frozen data change. Dedicated tests deny credentials/socket calls.
The production boundary remains unconditional denial, not metadata-based approval.
Private Python is not a sandbox: injected transport/clock/owned root are trusted test
preconditions. Unknown provider authenticity remains unknown. No credential headers,
arbitrary exception messages or provider error text are put in JSON receipts;
controlled codes and raw fixture bytes
and allowlisted provider metadata are retained as evidence. Git delivery only after gates.

## 13. Problems and Limitations

No trusted production transport or authorization mechanism exists. Cooperative reader
must obey bounded read sizes/cancellation/timeouts; synchronous foreign callbacks/fsync
cannot be forcibly preempted by this prototype. Deadlines stop admission/retries and
completion publication; bounded forensic cleanup can outlast them. Quotas cover admitted
body/cumulative write bytes, not total wire traffic/filesystem allocation. Disk full or
failed diagnostic write can leave initial/pending evidence without terminal manifest;
this is interrupted/uncommitted, never success. New UUID required for recovery.
Ownership/write isolation are trusted; rechecks are not privileged-writer transactions.
Provider rights/costs/rates, empirical clocks, historical entity/listing/sector truth,
IEX coverage, corrections, survivorship bias, statistical adequacy and holdout custody
remain unresolved. No same-ID resume, automatic source supersession or data approval.

## 14. Current Project State

Bounded code, synthetic fixtures and all final local quality gates completed;
authorized delivery is recorded in section2 after push. Actual acquisition remains prohibited. No new authoritative dataset/model,
Silver/Gold processing, real Sector staging or ML experiment was executed.

## 15. Recommended Next Step

Independently review ProposedADR024, source/runtime tests and the pilot package. Resolve
all checklist approvals and trusted provider/cancellation/durability prerequisites before
separately authorizing a bounded real pilot. Do not execute it as part of this handoff.

## 16. Decisions Requiring Approval

Exact pilot inventory, entitlements/licensing/costs, runtime/storage ceilings, research
use, membership status, output location, immutable publication, availability limitations,
correction/reacquisition, operator and explicit execution permission remain blockers.
Post-capture review must validate Bronze/coverage, approve new immutable Silver/Gold via
existing authority, verify ML completeness, freeze a counterfactual clock/assumptions,
register experiment/independent holdout, evaluate development baselines, then consider
advanced models. None of these later operations is authorized here.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main and verify recorded final HEAD/origin/status/CI. Read AGENTS,
accepted023, Proposed024, this handoff, execution architecture and pilot package. Reuse
recorded evidence/identities; use canonical src PYTHONPATH because inherited editable
installation points elsewhere; disable bytecode and clear PYTHONPATH for clean wheel.
Never treat a coherent fixture, SHA, complete directory or approved=True as authority.
Missing manifest/pending files mean interrupted; inspect and choose a new UUID, never
resume destructively. No LABGDD_NEW, frozen evidence/registry/reference mutation,
credentials/API/real training/holdout use/Sector staging or Milestone19 without authorization.


Review addendum: a focused exact-receive-budget test reproduced one extra transport
open after a nonterminal response consumed the quota (1failure4.24s). Added dispatch
preflight and distinct admitted-attempt/actual-transport-dispatch counters/receipt flags.
The first complete Linux run was deliberately stopped/superseded; its wrapper returned1
on interruption, never a passing suite. Configuration fingerprints are rechecked after
load, between units and before completion; temporary mutation cannot complete a run.
All source-bound proposal identities were regenerated. Final-source gates are recorded above; the fresh final Linux run passed as recorded in section9.

Temporal addendum: resealed cross-attempt clock overlap independently reproduced one
failure in6.26s. Inspection now requires sequential attempt starts after prior payload
commit and monotonic ordered file-commit receipts. The second full run was deliberately
stopped/superseded, never reported passed. All final source/package/full gates passed
on the corrected identities above; previous builds were superseded; the final corrected wheel hash is recorded above.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
