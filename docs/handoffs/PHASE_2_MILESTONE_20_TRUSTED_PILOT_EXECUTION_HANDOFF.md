# LABGDD V2 — Milestone 20 Trusted Pilot Execution Handoff

Date: 2026-12-06. VERIFIED facts are directly executed/inspected; pending gates are explicit.

## 1. Executive Summary

Status: Completed for bounded implementation, required local validation, authorized Git
delivery and successful hosted Linux CI. Implemented the minimum approval-gated orchestration
for the existing historical pilot, retaining default denial. Shared capture, trusted verifier
contract, independent inspection and read-only preflight are implemented. No real trust root,
issuer, signature, approval or production activation is supplied. ADR 026 is Proposed.
No market acquisition, actual credential read, real ML, holdout-label inspection or financial
publication is authorized or performed.

## 2. Repository and Git State

Canonical `C:\Users\Deus\Documents\LABGDD`, branch main; initially clean at
`b4ea26cc316710e1309ec24bc083e3646b45793b`. Origin fetch/push:
`https://github.com/1211882/LABGDD.git`. Fetch confirmed matching origin/main and
fast-forward ancestry. No unrelated initial changes. Implementation commit:
`0a6601e88d9c0ba8f9ee26b40c1a6b8a5344a6d0`,
`feat(ml): prepare trusted historical pilot execution`, exactly ten reviewed files.
Normal push b4ea26cc..0a6601e8 succeeded; HEAD,origin/main and git ls-remote matched;
working tree was clean. This handoff receives a separately validated documentation-only
receipt for the verified Git/CI outcome. Its enclosing commit cannot contain its own SHA;
the final response records exact final HEAD/remote identity and clean-tree confirmation.
The receipt changes no tested source. No tags,force pushes,rebases or history rewriting.
LABGDD_NEW is untouched.

## 3. Initial State and Dependencies

Inherited accepted ADRs 014–025, measurement 2.0.0, guarded executor, Alpaca streaming
adapter, Bronze/inspection, planning/availability and frozen authority contracts. Read
AGENTS, M18 review/Windows and M19 review handoffs, current architecture/proposal and
source from planner through transport/capture/inspection. Previous lightweight hosted
run 47700993983 at 55ab52c1381ea1dcc63a74e476965d3bdd6b82d6 was independently verified
completed/success. This is historical evidence, not this implementation's CI result.
Existing local Python 3.11.9/pytest 9.0.2/Ruff 0.14.3 tool environment selects canonical
src explicitly; no historical editable checkout is relied on. No new dependency or service.

## 4. Implementation Details

`ml.acquisition_production.ExecutionIntent` identifies configuration/output/operator and a
non-secret approval reference. `_prepare` rebuilds the exact pilot with existing planning
functions and binds source, seven config byte hashes, calendar metadata, request inventory,
provider/feed/timeframe/adjustment, runtime limits, output and operator. Quotas can only
be tightened; output stays in V2-owned data/historical_pilots. Unassigned operators cannot run.

Authority.verify/consume define independent authentication, issuer provenance, expiry,
revocation and durable atomic single use. Authorization is an audit receipt, not a local
capability. The core validates exact binding, issuer/operator/reference, all twelve approvals,
UTC issue/expiry and at most one-hour validity. It rechecks identities/time/cancellation
after external verification and repeats checks before credentials, each dispatch and completion.
The authority assigns the execution UUID only after successful verification/consumption.

Public execute_production resolves only `_deployment()`, currently None, before interpreting
caller arguments. No flag, environment variable, file or supplied object enables it.
The private injected services are an offline test seam, not a runtime activation API.

## 5. Architecture and Data Flow

Intent -> current planner/binding -> trusted verification -> atomic consume/UUID -> fresh
verification -> existing credential loader -> fixed Alpaca transport -> shared bounded
capture -> independent inspection -> pending operation result. `_execute_capture` is
extracted from the existing engine; `_execute_synthetic` is only a legacy fixture wrapper.
Production never calls the synthetic wrapper. Existing retry, budget, fetcher, parser,
Bronze, checksum and synchronization implementations are reused.
Admission is rechecked after authority callbacks before provider open. Invalid inspection
reports are discarded, and failures cannot return operation success. Immutable completed
capture is preserved even if later inspection/authority fails; it remains unauthoritative.

## 6. Scientific and Mathematical Contracts

No scientific/financial formulas or temporal semantics changed. Preserve measurement 2.0.0,
H={5,15,30,60}, RV=sqrt(sum(r²)), full feature/target histories, explicit missingness,
UTC/XNYS and ADR022 A/B/C. Retrieval/receipt/commit now cannot establish original historical
availability. Strict PIT remains false. The 30-symbol/six-sector proposed classification
is unchanged, not independently verified historical membership. No imputation, revision
ordering, real fitting, predictions, holdout-label use or Sector staging.

## 7. Data Contracts and Provenance

Legacy synthetic companion schema and Bronze v1 remain unchanged. New orchestration uses
`ml-authorized-acquisition-execution-evidence-v1`, binding initial/attempt/terminal metadata
to the verifier's non-secret audit receipt. `production_equivalent_fixture` is explicitly
offline and execution_authorized=false. Future provider_capture records execution permission,
never publication or PIT permission. Inspectors require the explicit expected domain/context;
mechanical inspection does not authenticate approval. Source-bound proposal regeneration
is byte-identical after regeneration. Original M17 evidence is preserved. Final identities:

- Source: `6fc6fea4b9a51d78abb39e08808572eb17e25a94dab8a30d842a50a86cbd42df`
- Pilot: `4afbec6add09c94face51623ca69de9d1ba826f5f55db904e6e126ac1c32f5da`
- Parent plan: `622c114c455ff4063a2aac9281eaa9ef78044aa061d041def8c95cc207adb14c`
- Study: `e008ff9da723453fd3abcda567c0e70c864ceaffb460687e380d11515dadd3bb`
- Limits: `561b02ca3741c134df4aec8b597baabf1e7218264513bfe29a02686cface18d5`
- Decision: `f4c3262aa6e63e016ca2f414db6df54901e09086f3cc08cc40a5669ef47a7709`
- Proposed package: `b7f31337fc64a668427aa299686a2669a2ca09361fcfb4e36fc07475625df47e` (3562 bytes).

Canonical read-only preflight binding for operator unassigned is
`56af084ef6b7931c7636cde9caeb1c3f16fead24f3d329a99931845400115156`.
This is not approval; a different operator/release requires its own exact binding.

## 8. Files Changed

- `src/labgdd/ml/acquisition_execution.py`: shared engine/context and authorization callbacks;
  legacy wrapper/inspection compatibility.
- `src/labgdd/ml/acquisition_pilot.py`: code-owned deployment delegation and result return.
- `src/labgdd/ml/acquisition_production.py`: binding, verifier protocol, disabled deployment,
  orchestration, operation result and read-only preflight.
- `src/labgdd/runners/acquisition_preflight.py`: read-only CLI, blocked exit 2.
- `tests/integration/test_acquisition_production.py`: isolated authority ledger and real
  stdlib HTTP-parser fixtures, never real provider access.
- `scripts/smoke_wheel.py`: import the new modules in the isolated zero-runtime-dependency wheel.
- `docs/decisions/026-trusted-historical-pilot-execution.md`: Proposed decision and trust contract.
- `docs/architecture/PHASE2_HISTORICAL_ACQUISITION_EXECUTION.md`: operator command/release limits.
- `docs/handoffs/PHASE_2_MILESTONE_20_TRUSTED_PILOT_EXECUTION_HANDOFF.md`: this durable handoff.

- `docs/research/MILESTONE_18_PILOT_APPROVAL_PACKAGE.proposed.json`: refreshed current
  proposal, all approvals still unresolved; not frozen historical evidence.

No accepted
ADR, financial registry, frozen dataset, workflow, lock or dependency change is intended.
Temporary fixtures/builds/logs remain outside tracked source.

## 9. Validation Evidence

Executed during development: Ruff format/lint and strict mypy passed 134 files after
corrections. Initial compatibility run: 6 failed,152 passed in140.81s, exit1; failures were
a new annotation forward-reference import error, corrected with deferred annotations.
Ruff rejected function-call defaults and a long smoke-import line; immutable module default
and split literals corrected these without suppressions. Strict typing rejected an implicit
test re-export; the test uses its explicit typed import instead. Initial new orchestration
run:43 passed,5 errors in414.24s, exit1; its broad environment fixture interfered with pytest's
own bookkeeping. Scoped monkeypatch context fixes isolation without reading secret values.
A provisional rerun was explicitly interrupted(exit -1) for final API/failure-handling
corrections, not counted as passed. Seven critical tests then passed in107.67s on the
pre-ownership-fix source, covering the public test deployment, expiry/substitution during
verification, key-only preflight and credential failure. An actual Windows junction probe
then proved is_symlink=false and a physical target outside the project was accepted.
The allowlist now stays anchored to the resolved project root instead of resolving through
the same junction. The actual probe rejects after correction; the portable regression passed
(1 passed,55 deselected in3.85s). Two provisional Linux runs were stopped(exit137) for this
security correction, not claimed as passed. Their logs remain under the previous temporary
root in the task state. Final source was regenerated and validated in a fresh snapshot.

Final Ruff/strict typing passed134 files. Dependency consistency, repository/index security
(283 files), reference integrity, whitespace, sdist/wheel build and clean wheel installation,
64 module imports and check CLIs passed(exit0). All134 Python files match raw worktree/index/
snapshot bytes; all64 wheel modules match source. All283 tracked snapshot files were compared
byte-for-byte with the temporary native Linux volume, mounted read-only for tests. This uses
the existing dedicated test image, not production-image development dependencies.
Linux independently reproduced the final source and pilot fingerprints. The operational
preflight CLI returned the expected exit2/status blocked,1560 slots,12 blockers, no output
namespace change and credential values unread. Capacity/access observations were true on
the canonical host, but they grant no permission or credential-validity assurance.
Final focused network-disabled Linux run passed427 tests,zero skips in863.95s,exit0.
Command: `python -m pytest -q -p no:cacheprovider` selecting integration modules
test_acquisition_production,test_alpaca_stream,test_alpaca_stream_review,
test_acquisition_execution,test_acquisition_execution_review,test_historical_acquisition,
test_acquisition_readiness and unit modules test_acquisition_readiness,
test_checkout_provenance,test_historical_adapter,test_ml_evidence,test_ml_evidence_review
(all under tests/,with .py suffix). This includes all56 new integration cases.
Complete network-disabled Linux run: **1235 passed,zero skips,9 warnings in2380.92s**,exit0.
Warnings concern the future Spark DataFrame.toJSON return type; no test was weakened/skipped.
Actual command: `docker run --rm --name labgdd-m20-full --hostname labgdd-sector`
with `--network none --add-host labgdd-sector:127.0.0.1 --user 10001`; read-only native
tracked-source volume mounted at /workspace and read-only canonical data at /workspace/data;
working directory /workspace; PYTHONPATH=/workspace/src,PYTHONDONTWRITEBYTECODE=1,
PYTHONUNBUFFERED=1,SPARK_LOCAL_IP=127.0.0.1 and exact Git safe.directory=/workspace.
Entrypoint: `python -m pytest -q -p no:cacheprovider` in dedicated test image
`labgdd-portability-test:with-git`, identity
`sha256:f4c471bea6a7a5c0578d2170a44c4ad860b48262b5b9c87f7064d508ad69add9`.
Actual Linux versions:Python3.11.18,pytest9.0.2,Spark4.3.0,Arrow21.0.0,
exchange_calendars4.11.2,tzdata2025.2. Native financial parity,authority,ML availability,
transport/executor and all56 new authorization/orchestration tests executed. No earlier
full/hosted count is reused.
Hosted [run47710629212](https://github.com/1211882/LABGDD/actions/runs/47710629212),
head0a6601e88d9c0ba8f9ee26b40c1a6b8a5344a6d0,completed/success. Its only job,
checks146275208661,and all18 steps completed/success,independently verified through GitHub
API. This includes the single bounded pytest smoke,Ruff,mypy,security,dependencies,build,
wheel and check CLIs. No Windows job and no full pytest invocation were added to CI.
No hosted pytest count or unavailable log contents are inferred from step statuses.
The documentation-only receipt falls under the existing workflow path exclusions and
does not change the validated implementation.
Final logs/state: `%TEMP%\labgdd-m20-final-o9e4yjdq` and `%TEMP%\labgdd-m20-state.json`.

## 10. Quantitative Results

Actual market requests/observations: zero. Preserve AAPL/MSFT, Sep15/Oct30 2026,
XNYS [13:30,20:00)UTC; inclusive provider end19:59:59.999999, session-date asof,
IEX/1Min/raw/limit10000/asc. Two requests/1560 nominal slots, max10pages/30attempts,
15-second attempt cap. Defaults:1200seconds,16MiB response,32MiB received,128MiB writes,
64KiB diagnostics,64MiB free margin. No Sep14 reference acquisition or November holdout.
The base positive fixture uses two minutes/symbol/session:8 observations,1552 missing nominal
slots; no synthetic filling of missing financial bars.

## 11. Architecture Decisions

ADR026 remains Proposed. Reuse a single capture engine rather than duplicate executor,
parser, retry, manifest or storage logic. Preserve default denial because no independently
trusted approval infrastructure is configured for this acquisition release. Reject self-written approvals, local flag/hash
capabilities, in-memory production replay ledgers, invented signing keys, automatic publication
and destructive resume. Private Python APIs assume trusted code, not an attacker sandbox.

## 12. Security and Governance

No actual Alpaca credentials/.env contents read, signed authorization generated, real
market HTTP requested or production trust activated. Credential availability enumerates
environment key names only; nonemptiness/validity is explicitly unverified. Preflight creates
no UUID, output, write probe or transport and always reports blocked/all twelve requirements.
Capacity/access are observations, not ownership/write proofs. Frozen authorities are unchanged.
Fast CI remains Linux-only, one bounded pytest invocation; comprehensive validation stays local.
Security/staged review passed before the authorized normal commit/push; no approval tags.

## 13. Problems and Limitations

No external trust root/issuer/verifier/durable atomic consume or revocation ledger is
configured for this release. The test authority is not such infrastructure. A separately reviewed deployment
adapter must supply real independent trust; receipt objects/hashes alone are insufficient.
Consume failures/ambiguity or initialization failures may burn approval without capture;
resolve externally and require a new authorization/UUID. No in-place resume or unconsume.
Synchronous authority/DNS/TLS/filesystem calls are cooperative, not forcibly preempted.
Body/write quotas exclude wire/headers/block allocation; local immutability is not proven
power-loss/distributed durability. Trusted owned filesystem/runtime is assumed.
Entitlement, licensing, costs, actual IEX coverage, effective rates, historical membership
and correction finality remain unverified. IEX is venue-specific. No original PIT or
forecasting/scientific adequacy follows from this infrastructure test.

## 14. Current Project State

Implemented/tested orchestration, shared capture, explicit evidence domains and read-only
preflight; complete local gates and hosted Linux CI passed,implementation committed/pushed.
Public production execution remains
closed. No new real evidence, publication authority or ML result exists.

## 15. Recommended Next Step

After validation/delivery, independently review ADR026 and the bounded implementation,
then provision/review an actual external issuer/verifier and durable consume/revocation
deployment. Regenerate the final source-bound proposal after any release-code change,
resolve all twelve operational approvals and obtain separate explicit authorization for
only the existing pilot. No implementation completion or passing fixture grants permission.

## 16. Decisions Requiring Approval

ADR026 acceptance and actual trust deployment. All twelve operational items remain unresolved:
exact inventory, provider entitlement/licensing, cost exposure, runtime/storage ceilings,
research use, historical membership status, output ownership/location, immutable publication
policy, historical availability limitations, correction/reacquisition, responsible operator
and explicit execution authorization. No approval is silently inferred.

## 17. Next-Agent Continuation Instructions

Work only in canonical LABGDD/main; verify final Git/CI receipts, AGENTS, ADR026, this handoff,
source/tests and final proposal. Do not modify LABGDD_NEW. Preserve default unconfigured
deployment, original authorities, source/config/calendar bindings, current pilot scope and
financial/time/PIT contracts. Run read-only `python -m labgdd.runners.acquisition_preflight`
with explicit config/operator; exit2/blocked is expected, not acquisition readiness.
Before approved changes rerun focused authorization/transport/executor tests, security,
Ruff,strict mypy,pip consistency,build/wheel and required offline Linux regression suite.
Never reuse approval from earlier source, relabel fixtures as real, read production credentials,
acquire data, activate registries, inspect holdout labels, train models or start Milestone21
automatically. Stop on material validation, authority, identity or scope conflicts.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
