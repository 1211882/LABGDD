# LABGDD V2 - Milestone 17 Historical Acquisition Readiness Handoff

Date: 2026-11-30. VERIFIED denotes executed/inspected evidence; PROPOSED denotes
unapproved scope, methods and resource assumptions.

## 1. Executive Summary

Phase2Milestone17: executable offline historical acquisition readiness and proposed
ML preregistration. Status: Completed for bounded implementation, offline validation and authorized Git delivery. Remote CI remains pending as recorded below.
Implemented a deterministic dry-run inventory, expanded unapproved membership,
resource ceilings, raw-page/manifest diagnostics and simulated recovery validation.
No new market data, real training, holdout inspection or publication. ADR023 Proposed;
accepted014-022, financial2.0.0 and all approved financial authority remain unchanged.
Technical plan validity is not execution permission or scientific adequacy.

## 2. Repository and Git State

Canonical C:\Users\Deus\Documents\LABGDD, main, initially clean at
ccf37e72cf615bdb2c51d71302a2bdcc0b30e886. Origin fetch/push URL
https://github.com/1211882/LABGDD.git; initial fetch/ancestry matched main. No unrelated
initial changes. All local gates passed. Implementation commit
`e3bd12b052c16542f7ed580dc2b3aa29110e727d` was created with message
`feat(ml): prepare historical acquisition readiness` and normally pushed to origin/main.
Local HEAD, tracking origin/main and independent git ls-remote all resolved to that
exact implementation SHA; working tree was clean after push. The implementation
commit includes exactly thirteen intended files (twelve additions, one modification).
This report then receives one documentation-only delivery receipt commit: its SHA
cannot be embedded in itself and is recorded with verified remote state in the final
response. No application/source/config/test bytes changed after the successful gates. No tags, force-push,
rebase, reset or historical rewrite. LABGDD_NEW untouched. An enclosing handoff
commit cannot contain its own SHA; final response records it and remote verification.

## 3. Initial State and Dependencies

Read AGENTS.md, accepted014-022, M15/M16 final reviews and available context/plan;
inspected existing research/calendar, transport/retry, immutable Bronze verification,
Silver/Gold authority and ML availability/decision contracts. Inherited942-test Linux
foundation is reported prior evidence, not substituted for current validation.

Initial CI query: review0527f7b4/run46390984439 Ubuntu success, Windows in_progress;
documentationccf37e72/run46391322989 Ubuntu/Windows in_progress. A later API query independently VERIFIED both runs completed/success on Ubuntu
and Windows. No inherited CI blocker remains; Windows was not awaited.
Review: https://github.com/1211882/LABGDD/actions/runs/46390984439
Documentation: https://github.com/1211882/LABGDD/actions/runs/46391322989
Existing localPython3.11.9; LinuxPython3.11.18/Spark4.3.0/PyArrow21/calendar4.11.2 /
tzdata2025.2. No dependencies, locks, package version or production image changed.

## 4. Implementation Details

ml.acquisition_plan.build_acquisition_plan reuses load_study_proposal, existing
ResearchUniverse/ResearchMembership/expected grids, pinned XNYS and HistoricalRequest.
It validates every explicit request against source/config/calendar/scope fingerprints,
original30symbols, exact session bounds and resource ceilings. Dates remain editable
via explicit coherent configuration; no baseline file is silently edited.

ExpandedScope has30immutable records with proposed interval, declared sector/source,
unresolved entity reference/null historicalentityID, unverified history, limitations
and deterministic identities. Candidate coverage1860/1860 is not approval; only the
original30pairs remain in the approved one-session reference.

ResourceLimits fail planning closed on request/attempt/slot/nominal storage/response /
capture-working ceilings. PlannedRequest uses exact existing raw IEX1Min parameters
and stable logical dataset/request IDs; actual UUIDs remain unallocated.

PageEvidence/PageAudit verify successful page payload bytes/SHA, request identity,
UTC receipt/persistence, attempts, continuation and terminal state. Existing parser,
OHLCV validator and observation IDs are reused; raw invalid/conflicting observations
are retained in immutable page evidence and counted without inventing revision order.
inspect_completed_manifest pins explicit request, UUID and manifest SHA and reuses
the existing physical Bronze inventory/schema/checksum verifier. No authority granted.

validate_lifecycle validates simulated planned/running/partial/completed/validated /
candidate transitions, one manifest pin, exact audit identity and persisted times.
Running without a terminal event is interrupted. Partial/interrupted attempts require
a different UUID for recovery; same-attempt resume and approved final claims fail.
The CLI is dry-run-only and has no transport, credential-loading or writer call.

## 5. Architecture and Data Flow

Explicit study/scope/resources/experiment/settings/reference -> verified offline
plan -> full request inventory/estimates/blockers -> proposed review document.
Synthetic pages -> raw quality summary -> simulated trace. Explicit selected pending
manifest -> existing physical verifier -> integrity result, not approval. Existing
external resolvers retain publication/supersession authority; no newest-run discovery.
No new financial engine, production acquisition orchestrator, source resolver, real
availability verifier, writer or service. Existing financial/source bounds remain.
Session-bounded native local[2]/no driver financial collection are planning assumptions;
full-study multirun integration and capacity/runtime enforcement require review.

## 6. Scientific and Mathematical Contracts

Preserve measurement2.0.0, MLv1 and ADR022 A/B/C. Horizons5/15/30/60, adjacent same-
session H+1closes, RV=sqrt(sum(r^2)), complete histories and explicit missingness.
Unknown historical availability stays unknown; strict PIT readiness is always false.
Backfill receipt now cannot establish original client knowledge. Prospective original
capture, calibrated clocks/revision edges, durable commits/materialization/decisions
and independent verification are separate unimplemented requirements.

Proposed primary Delta_H=MAE(HAR)-MAE(persistence), negative favorsHAR; secondaryRMSE,
trainingmean, coverage and per-symbol/session/horizon attrition. Common samples bind
symbol/session/origin/H/target/label vintage. Train-only preprocessing/development
selection, true-target-end purge, >=60+S embargo and session resets remain mandatory.
Whole-session joint-symbol blocks/multisession sensitivity and HolmFWER0.05 across
four primary H are proposed, not implemented inference or adequacy guarantees.
Block/null method, weighting, empirical clock, power/precision and holdout ownership
remain unresolved. No model performance or holdout labels inspected.

## 7. Data Contracts and Provenance

New proposed contracts: ml-expanded-research-scope-v1, ml-acquisition-resources-v1,
ml-experiment-preregistration-proposal-v1, ml-acquisition-plan-v1,
ml-acquisition-page-audit-v1, ml-acquisition-lifecycle-v1.
SourceSHA 3c0cb7bab0249807914a829a7c8d34017c8e6aa163bbd10bb83bdc83cabc88fd.
PlanSHA 7d3ec7dd23e39be3be86ef2f5d9ed9ec628536ec58a591270514ec3c3ef40650.
ScopeSHA f7c4f0b2fbfbab6bbcab157f8fc93f30aa6c6f606752f965aeec273bef0b8c40.
Source-bound study fa7192f10100ae8897798c43c51c5c315fc96128d28a89441d1c223a7030a043.
Approval JSON108008bytes, SHA163fbaffcc04bc0a5e3335d57f2e53d2ed32364ae448ece202415d1512ca1d39.
It is a reproducible planning document, not an acquired dataset, runtime artifact,
registered experiment or execution token. No market/acquisition UUID is generated.

Original study TOML, research reference, project configuration and all active authority
registries are unchanged. Accepted financial manifests remain immutable; existing real
pilot is not automatically reused/reacquired or inspected for holdout/model selection.

## 8. Files Changed

Added config/research_scope.expanded.proposed.toml (unapproved scope),
config/ml_acquisition_resources.proposed.toml (ceilings/assumptions),
config/ml_experiment_preregistration.proposed.toml (scientific proposal),
src/labgdd/ml/acquisition_plan.py (planner), src/labgdd/ml/acquisition_evidence.py
(read-only quality/lifecycle), src/labgdd/runners/acquisition_plan.py (dry CLI),
tests/unit/test_acquisition_readiness.py and tests/integration/test_acquisition_readiness.py
(synthetic/native/physical checks), docs/decisions/023-ml-historical-acquisition-readiness.md
(ProposedADR), docs/architecture/PHASE2_HISTORICAL_ACQUISITION_READINESS.md (usage/design),
docs/research/MILESTONE_17_APPROVAL_PACKAGE.proposed.json (complete inventory), and this
handoff. Modified scripts/smoke_wheel.py to import the three new modules offline.
Thirteen intended files; no removals. Logs/builds/snapshots/Parquet fixtures remain
private temporary artifacts and are excluded from Git. No old handoff overwritten.

## 9. Validation Evidence

Initial planning units27passed9.24s. Expanded local unit/physical suite30passed /
1nativeWindows skip in11.68s; this skip is not Linux evidence. Expanded units31passed
11.35s. Final focused planning plus accepted availability/decision/study regressions:
125passed47.47s before final scope hardening; corrected final focused suite
**128passed28.73s**, then final lifecycle-corrected focused suite
**130passed28.45s**. Final-source Linux native/physical/ML command
python -m pytest tests/integration/test_acquisition_readiness.py
tests/integration/test_ml_evidence.py -x -q -s -p no:cacheprovider:
6passed57.85s,zero skips before final scope/lifecycle guards. The fresh final full
run repeats all six on corrected exact source. It independently checks1860expected rows/30symbols/full
membership while strict historical eligibility remains zero, physical manifest and
artifact substitution, accepted A/B/C/native financial parity and existing pilot audit.

Ruff format/lint passed123files; strict mypy123passed; pip check no broken requirements.
Intermediate test annotation/import/line-format findings and explicit zip strict=False
were corrected without ignores or weakened checks. No test disabled. Three adversarial cases then reproduced mutable membership/
limitation containers and a reused approved version in the new scope DTO. The first
full run was stopped with exit137 and superseded (not a pass); the three failing
scope rejection cases completed in3.29s before correction. New candidate validation enforces
immutable nested tuples, exact member records, coherent versions and a distinct
proposed namespace. Package/source fingerprints were regenerated; final full and
packaging gates were rerun on corrected source. Complete offline
Linux pytest PASSED on exact indexed source, network disabled and frozen evidence
read-only: **981 passed, zero skips, 9 warnings in 2020.73s (33m40s)**.
Nine existing PySpark DataFrame.toJSON future-return-type warnings were emitted by
Sector execution/publication regression tests; there were no test failures. Final corrected-source build and clean-wheel installation/imports/module+console
CLI/pip check PASSED. WheelSHA15ffd5d3677e8bb7d7c5203f06f35bf83c92d5ecb7a92091c8d0518a220837be.
Exact123Python raw bytes matched worktree/index/test/build snapshots and packaged
Python; approval JSON exactly regenerated. Repository/index scanners passed257files
on final source; staged scanning is repeated before commit. Whitespace checks
passed; complete final Linux result passed as recorded above. One parity command initially failed
before validation because the inherited editable environment lacked labgdd.ml;
explicit canonical PYTHONPATH corrected it. The historical initializer cache was
checked and predates this task; historical source was not modified.

Commands: python -m labgdd.runners.acquisition_plan --dry-run;
python -m ruff format --check --no-cache .; python -m ruff check --no-cache .;
python -m mypy --cache-dir <temporary>; python -m pytest -q -p no:cacheprovider;
python -m pip check; python -m build --no-isolation <indexed-build-snapshot>;
python scripts/smoke_wheel.py <wheel> --config config/project.toml;
python scripts/check_repository.py and --staged; git diff --check / --cached --check.
Use canonical src in PYTHONPATH locally; clear it for clean-wheel installation.
No unexecuted check is reported as passed. GitHub Actions for implementation commit:
https://github.com/1211882/LABGDD/actions/runs/46424752805
At the post-push API check, checks (ubuntu-24.04) and checks (windows-latest) were
both in_progress, with no conclusion. These are pending, not reported successful.
The completed local Linux 981-test run is independent evidence. Windows is not awaited. Two further tests reproduced a running
state after receipt and a partial reason unsupported by page evidence (2failures
in3.19s). These causal/coherence guards were corrected; the second full run was
stopped with exit137/superseded, never reported as passed. The third fresh final-source run completed successfully: 981 passed.

## 10. Quantitative Results

62logical sessions,30symbols,6sectors;61x390min+1x210min=24000minutes/symbol;
720000nominal slots,2.88millionH-expanded planning slots perpolicy.
Exact unchanged project-defined cohort (not verified historical sectors):

| Declared sector | Symbols |
| --- | --- |
| Technology | AAPL, MSFT, NVDA, GOOGL, AMD |
| Healthcare | JNJ, PFE, LLY, MRK, ABBV |
| Defense | LMT, NOC, GD, RTX, HII |
| Aerospace | BA, TDG, HEI, TXT, GE |
| Energy | XOM, CVX, COP, SLB, OXY |
| Financials | JPM, BAC, GS, MS, V |
 Holiday/DST/early-
close checks preserved. Approved membership30/1860pairs; expandedcandidate1860/1860,
additional1830unapproved. Explicit alternate-start testSep2 produces61sessions without
changing the baseline study/reference. Requests rawIEX1Min/asof=session/sortasc /
limit10000 and [open,close) translated to close-1microsecond provider end.

123nominal full-grid pages,310maxpages,930maxHTTPattempts including initial attempts.
62terminal manifests per attempt-inventory; response+observation files246nominal /
620max, normal total metadata/artifact count432nominal/806max. No actual datasets
created; failure aliases/extra recovery attempts are not promised absent/budgeted.

Assumed raw368640000..1474560000bytes (~0.34..1.37GiB);3x nominal4423680000 (~4.12GiB).
Retained-response budget5200936960 (~4.84GiB);3x capture/working15602810880 (~14.53GiB).
Ceilings5GiB nominal/6GiB retained responses/16GiB capture-working plus count/attempt
ceilings. Max retry sleeps18600s and summed socket timeout allowances13950s are not
wall-clock guarantees. Compression/JSON overhead, actual disk and enforcement are
unverified. Provider prices/terms/rates/entitlements remain unverified, no inventedUSD.

The accepted real-pilot native audit again reproduced46800candidates,3960complete
histories,5117financial targets,0strictPIT features; reasons39000outside_scope,
1200insufficient_history,2640incomplete_feature_window,3960availability_unverified.
This is read-only diagnostic evidence, not a new acquisition, score or real model.

## 11. Architecture Decisions

ADR023 Proposed. Reuse accepted contracts; expanded scope is a distinct proposed
version with unresolved entities/history, never a replacement approved reference.
No execution API, UUID allocation, production quota enforcement or real verifier.
Page diagnostics distinguish terminal snapshot exhaustion from financial completeness
and historical knowledge. Simulated validated states confer no real validation or
approval; independently_approved transitions are denied at this boundary.

Retrospective_counterfactual is explicit; strict original-availability evaluation
requires separate prospective/archive evidence. Proposed trainingSep1..Oct16 (33),
validationOct19..30 (10), finalholdoutNov2..27 (19), development foldsSep1..18->Sep21..Oct2,
Sep1..Oct2->Oct5..16,Sep1..Oct16->Oct19..30. No implicit validation/holdout refit.
Untouched holdout is an intended rule, not verified custody; registration/one-use
ledger is absent. Sixty-two sessions and overlapping rows do not establish power
or regime diversity. Source-dependent package changes require fresh planning hashes.

## 12. Security and Governance

No financial credential values read/exposed, authenticated requests, market data,
production Bronze/Silver/Gold writes, registry activation, real fitting or holdout
inspection. Synthetic integration writes only pytest-owned temporary fixtures through
existing mocked transports; it is not real Alpaca acquisition/publication. The CLI
was tested with denied credential loading/socket connection/Path writes/mkdir.
Original .env must remain ignored/untracked; blank template and reference integrity
are enforced by final scanners. Frozen data read-only; LABGDD_NEW untouched.
Git delivery only after all gates through authorized normal main fast-forwards.
No approval tags. Eleven explicit blockers remain; every execution/PIT/approval flag
stays false. URI/hash/reference assertions are not signatures or organizational grants.

## 13. Problems and Limitations

No known blocking implementation defect remains after final local gates. New remote CI is pending; it is not claimed successful. No production availability verifier, capture
pipeline, acquisition executor/quota enforcer, multi-run financial integration,
scientific inference implementation or holdout-access ledger exists. Planning ceiling
checks do not reserve disk or guarantee runtime/byte amplification. Existing socket
timeout is not a total-transfer deadline. Partial evidence is never promoted as a
complete financial dataset; missing IEX bars do not prove exchange-wide inactivity.
Provider rights/costs/rates, entity/listing/sector/calendar history and correction
finality remain unresolved. No actual study performance or adequacy is established.

## 14. Current Project State

Executable offline planner, complete request/approval inventory, proposed scope /
preregistration, read-only page/manifest diagnostics and simulated lifecycle implemented.
Focused and complete offline Linux validation, packaging and security gates passed. No actual campaign or real PIT
readiness. ADR023 Proposed; all prior accepted architecture/financial evidence preserved.

## 15. Recommended Next Step

Independently review ADR023 and the complete package, resolve eleven operational /
scientific blockers, then consider a separately authorized bounded acquisition scope.
Require approved scope/reference version, verified provider terms/costs, checked disk /
permissions/runtime budgets, raw/correction policy, historical applicability, a valid
availability strategy, empirical clock, adequacy/inference and independent holdout
custody. Backfill cannot manufacture past receipt evidence. Do not execute automatically.

## 16. Decisions Requiring Approval

ADR023; expanded research scope; precise request/reuse/recovery budgets; provider
terms/entitlements; operational storage/permissions; retrospective versus original-PIT
claim; prospective/archive capture/verifier; empirical clocks; adequacy, resampling /
multiplicity/model-selection and registered holdout custody. Later financial/multirun /
ML integration and real dataset/model publication require separate review/authorization.
Milestone18 is not started or authorized.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main, based on ccf37e72cf615bdb2c51d71302a2bdcc0b30e886 plus the delivery commits recorded below;
verify actual final HEAD/remote/status and CI. Read AGENTS.md, accepted022, Proposed023,
this handoff, readiness architecture and all three proposed configurations plus the
unchanged study/reference. Reproduce CLI output and compare plan/source/file hashes.
No LABGDD_NEW edits, old-handoff changes, approved reference/registry/artifact mutation,
newest-run discovery, credential/network execution, real fitting or holdout use.
Preserve missingness, source identity, explicit uncertainty and false execution flags.
Rerun offline source/index/snapshot gates after source changes. Do not use a simulated
trace, SHA or directory as permission. No acquisition or Milestone18 without authorization.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
