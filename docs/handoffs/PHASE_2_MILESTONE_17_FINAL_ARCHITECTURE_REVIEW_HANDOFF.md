# LABGDD V2 - Milestone 17 Independent Architecture Review Handoff

Date: 2026-11-30. VERIFIED facts below come from inspected code or executed checks;
PROPOSED scientific and operational decisions remain unapproved.

## 1. Executive Summary

Phase 2, Milestone 17: independent review of historical acquisition readiness and
scientific preregistration. Status: Completed for independent review, bounded corrections, local validation and
authorized Git delivery. New remote CI remains pending as recorded below. Reproduced and corrected resource-identity/range,
chronology, pagination/error compatibility and completed-manifest consistency defects.
No real acquisition, credential loading, model fitting, holdout inspection, membership
approval or publication occurred. ADR 023 is Accepted for offline contracts only.

## 2. Repository and Git State

Canonical repository: C:\Users\Deus\Documents\LABGDD; branch main; initially clean
at 96fb3a7dc24c4434a23b4188153bdef1fc88301d. Origin fetch/push URL:
https://github.com/1211882/LABGDD.git. Fetch verified origin/main matched that baseline
and supported a normal fast-forward. No unrelated initial changes.
Review commit:151c75aba600006223950b2b7fa84b6977e4e1c1, message
fix(ml): validate historical acquisition planning and evidence contracts.
Committed the exact eight reviewed files and normally pushed96fb3a7d..151c75ab to
origin/main. Local HEAD, tracking origin/main and independent git ls-remote all matched
the full review SHA; working tree was clean. This report then receives a separately
validated documentation-only delivery receipt commit. Its final SHA/remote/clean state
is recorded in the final response because that commit cannot contain its own SHA.
No source/config/test bytes changed after the complete passing gates. No tags, force-push,
rebase, reset or history rewrite. LABGDD_NEW remains untouched. An enclosing delivery
receipt cannot contain its own commit SHA; the final response records that identity.

## 3. Initial State and Dependencies

Read AGENTS.md, accepted ADRs 014-022, Proposed ADR 023, Milestone 15-17 handoffs,
available implementation plan/context and relevant research, Alpaca, Bronze, calendar,
Silver/Gold authority, availability and decision-time code. Inherited implementation
had 981 reported Linux passes; this review did not substitute that count for new gates.
Existing Python 3.11.9 locally and Linux Python 3.11.18/Spark 4.3.0/PyArrow 21,
exchange-calendars 4.11.2/tzdata 2025.2 were reused. No dependency, lock, package-version
or production-image changes.

Both prerequisite runs were independently queried: Ubuntu and Windows completed/success:
- https://github.com/1211882/LABGDD/actions/runs/46424752805
- https://github.com/1211882/LABGDD/actions/runs/46425200559
They initially remained in progress; later success was verified, not assumed.

## 4. Implementation Details

Independent findings and bounded corrections:

1. ResourceLimits accepted arbitrarily large integers, and a changed ceiling could
   retain the same plan identity in a caller-built plan. Positive signed-int64 limits
   and derived-budget overflow checks now fail closed. Full resource_limits enter the
   canonical document/fingerprint; nominal/maximum artifact counts are executable.
2. PageAudit lacked an inspection cutoff. Required keyword-only UTC inspected_at now
   bounds supplied receipt/persistence and lifecycle events and enters audit identity.
   Planned-only traces cannot contain already captured evidence. This cutoff is a
   supplied claim, not an authenticated clock or nondeterministic wall-clock default.
3. A failed HTTP attempt after terminal pagination was accepted. It is now rejected.
   Missing terminal pages, loops, repeats and exhausted retries remain incomplete.
4. Pagination diagnostics and existing adapter failures were not all representable
   as partial-state reasons. Controlled pagination, finite HTTP status, redirect,
   response-size, retry-budget and storage codes are preserved without provider text.
5. The baseline manifest helper accepted a changed retry policy and false observation
   count after resealing its hash. inspect_completed_manifest now checks exact request
   policy, symbols/bounds, full regenerated calendar, initial/terminal metadata and
   chronology. Bounded raw physical readback verifies response schema/body SHA/token
   chain, reconstructs observation IDs/raw/domain-validity/session rows using existing
   contracts, compares persisted rows and recomputes summary counts. Inventory and the
   pinned manifest are rechecked after inspection. No frozen verifier was modified.

## 5. Architecture and Data Flow

Explicit study/scope/resources/experiment configuration -> deterministic dry-run ->
complete proposed inventory and eleven blockers. Synthetic/retrospective page claims
-> bounded quality and simulated lifecycle validation. Explicit request/UUID/manifest
pin -> existing Bronze physical verifier plus raw consistency -> integrity hash only.
Existing external resolvers retain approval and supersession; no newest-run discovery.

Lifecycle: planned -> running -> partial OR completed -> validated -> candidate.
Unfinished running is interrupted. Recovery requires a new UUID; no in-place resume
or overwrite. Independent approval is always rejected at this pure boundary. Existing
exclusive Bronze writer tests cover UUID reuse. No executor, runtime quota enforcer,
production availability verifier or new Spark financial engine was introduced.

## 6. Scientific and Mathematical Contracts

Financial measurement 2.0.0, ML v1 and ADR 022 policies A/B/C remain unchanged.
H={5,15,30,60}; forward RV=sqrt(sum(r^2)) requires H adjacent same-session returns and
H+1 closes. Complete sixty-return feature histories and explicit missingness remain.
No filling, overnight linkage, annualization, demeaning or formula changes.

Historical REST backfill receipt cannot reconstruct original client knowledge.
Research mode remains retrospective_counterfactual; strict PIT readiness is false.
Original prospective evidence needs calibrated publication/receipt/commit/materialization /
decision clocks and independently verified revision identity. Synthetic delays cannot
be relabeled observed availability. Accepted A/B/C targets and causal closure remain.

Primary proposed comparison: Delta_H=MAE(HAR)-MAE(persistence), negative favors HAR.
Secondary RMSE, training mean and coverage/attrition use common symbol/session/origin /
horizon/target/label-vintage samples. Training-only transforms, development-only selection,
actual-target-end purge, >=60+S minute embargo and session resets remain mandatory.
Whole-session joint-symbol blocks, multisession sensitivity and Holm FWER 0.05 across
four horizons require reviewed dependence/exchangeability assumptions and valid p-values.
Holm does not repair data snooping, invalid resampling or an undisclosed larger family.
Existing independent financial parity tolerances remain abs1e-12/rel1e-10.
No real model performance, power, holdout isolation or empirical clock is established.

## 7. Data Contracts and Provenance

Existing proposed v1 contracts are tightened before ADR acceptance; frozen financial
schemas are unchanged. Explicit inspected_at is required on PageAudit and manifest
inspection. The proposal now exposes resource ceilings and artifact estimates.
Verified final identities:

| Evidence | SHA-256 |
| --- | --- |
| Processing source | 5ba0d5c9cc98682a0d5f6e52b822bcb624a85f76f7b49599a3e5075588572443 |
| Plan | fe8f00b8d7129c55c2841bf3d9dbd7a3213a6f5554404c134bd21fc0b61ce7cb |
| Source-bound study | b5b8cceec67f5a2b8685d9dda4a52bec00d43a06451ae170d618566ffe8b62fa |
| Unchanged scope | f7c4f0b2fbfbab6bbcab157f8fc93f30aa6c6f606752f965aeec273bef0b8c40 |
| Proposal JSON, 108452 bytes | 291c44b6e331f5e195eac42fc81dafe2ca9cf5833c7925043944b7508305c310 |

Canonical JSON plus trailing newline regenerates exactly. Source-bound study/request
identities intentionally changed after corrections. Original study/scope/resource /
experiment configuration, approved research reference and active registries are unchanged.
No real acquisition UUID, dataset or manifest was created. Hashes bind bytes, not truth.

## 8. Files Changed

- src/labgdd/ml/acquisition_plan.py: integer bounds, explicit ceiling identity and estimates.
- src/labgdd/ml/acquisition_evidence.py: cutoff, lifecycle/errors and raw manifest consistency.
- tests/unit/test_acquisition_readiness.py: independent adversaries and calendar arithmetic.
- tests/integration/test_acquisition_readiness.py: resealed physical fixture failures.
- docs/architecture/PHASE2_HISTORICAL_ACQUISITION_READINESS.md: corrected boundaries/limitations.
- docs/decisions/023-ml-historical-acquisition-readiness.md: review contract and decision.
- docs/research/MILESTONE_17_APPROVAL_PACKAGE.proposed.json: exact regenerated proposal.
- docs/handoffs/PHASE_2_MILESTONE_17_FINAL_ARCHITECTURE_REVIEW_HANDOFF.md: new review report.

Eight intended files, one addition/seven modifications, no removals. Earlier handoffs
and accepted ADRs 014-022 are unchanged. Logs, snapshots, builds and synthetic Parquet
fixtures remain private temporary artifacts excluded from Git.

## 9. Validation Evidence

Initial probes reproduced four rejection/identity failures in 4.54s; a replacement
direct positive partial-trace test failed in 3.20s. Two additional baseline-inspector
probes accepted inconsistent retry policy/counts. Seven later adapter-code cases failed
in 2.99s. All were corrected; no tests disabled, tolerance relaxed or failures suppressed.
A temporary probe was replaced by the meaningful positive trace test. Two typing findings
were corrected without ignores. One command used nonexistent test paths and collected
zero cases; corrected paths were rerun.

Focused progression: 43 passed/one Windows native skip in 13.95s; 69/one skip in35.85s;
162/one skip in72.86s; FINAL corrected-source focus 169/one skip in44.20s. The Windows
native skip is not Linux evidence. Preliminary Linux physical/planning:69 passed,
one native test deselected in48.35s before the final adapter-code extension.

FINAL COMPLETE LINUX: **1019 passed, zero skips, 9 warnings in2132.03s (35m32s), exit0**.
Nine existing PySpark DataFrame.toJSON future-return-type warnings were emitted by
Sector publication/execution regressions. The run includes all native Spark, physical
manifest, Gold/Silver authority, scalar/native financial parity and accepted causal
regressions. Native expected-series verification preserves1860rows/30symbols/full
declared membership with zero strict-historical eligible rows. Network disabled, source and frozen data read-only,
dedicated test image/user10001, native Spark local[2]. The earlier run was deliberately
stopped/superseded after the additional code defect; its PowerShell wrapper exited1
on interruption. The removed container exit code was not independently retained.
This interrupted run is not a pass.
An initial Docker launch failed before collection because the temporary snapshot lacked
a nested mountpoint; only that empty temporary directory was added before rerunning.

Final-source Ruff format/lint, strict mypy (123 files), dependency consistency,
sdist/wheel 0.4.0 and clean isolated install/import/module+console CLI/pip check passed.
Wheel SHA: e2a2a466c9ebbf5969b006d18abb225e49a1389493d93515ae95a100eb5f5d4e.
All 123 Python files match worktree/index/final test snapshot/build/wheel source bytes.
Proposal regeneration passed. Repository/staged scans passed 258 files; whitespace passed.

Executed commands:
- python -m labgdd.runners.acquisition_plan --dry-run
- python -m ruff format --check --no-cache .
- python -m ruff check --no-cache .
- python -m mypy --cache-dir <temporary>
- python -m pytest tests/unit/test_acquisition_readiness.py tests/integration/test_acquisition_readiness.py tests/unit/test_ml_evidence.py tests/unit/test_ml_evidence_review.py tests/unit/test_ml_study_protocol.py -q -p no:cacheprovider
- python -m pytest -q -p no:cacheprovider (isolated offline Linux)
- python -m pip check
- python -m build --no-isolation <indexed-build-snapshot>
- python scripts/smoke_wheel.py <wheel> --config config/project.toml
- python scripts/check_repository.py; python scripts/check_repository.py --staged
- git diff --check; git diff --cached --check

Only executed outcomes count. Review CI for exact151c75aba600006223950b2b7fa84b6977e4e1c1:
https://github.com/1211882/LABGDD/actions/runs/46435914344
At the post-push API check Ubuntu24.04 and Windows-latest were both in_progress,
without conclusions. These are pending, not claimed successful. The completed local
1019-test Linux suite is independent evidence. Windows was not awaited. The final
receipt commit triggers its own run, whose actual status is recorded in the final response.

## 10. Quantitative Results

The unchanged cohort: Technology(AAPL,MSFT,NVDA,GOOGL,AMD); Healthcare(JNJ,PFE,LLY,MRK,ABBV);
Defense(LMT,NOC,GD,RTX,HII); Aerospace(BA,TDG,HEI,TXT,GE); Energy(XOM,CVX,COP,SLB,OXY);
Financials(JPM,BAC,GS,MS,V). These are project classifications, not verified sector history.

Sep1-Nov27:62 XNYS sessions,61x390+1x210=24000 minutes/symbol;720000 nominal slots and
2880000 horizon slots per policy. Labor Day Sep7/Thanksgiving Nov26 excluded;
Oct30 opens13:30UTC, Nov2 opens14:30UTC, Nov27 closes18:00UTC. No future-minute request.
Approved membership covers30/1860 pairs; proposed coverage1860/1860, additional1830unapproved.
Candidate applicability is [Sep1T00UTC,Nov28T00UTC), with null historical entity IDs.

Each request is raw IEX1Min/asof=session/limit10000/asc/all30sorted symbols;
[open,close) maps to inclusive provider end close-1microsecond.62 requests,123nominal
pages,310maxpages,930max HTTP attempts including initial attempts.62terminal manifests,
246/620response-observation files,432/806normal total files. Recovery is not automatically
included in the first-attempt inventory. Provider page behavior/entitlements remain unverified.

Assumed raw bytes368640000..1474560000; nominal3x4423680000 (~4.12GiB).
Retained payload allowance5200936960 (~4.84GiB);3xcapture/working15602810880 (~14.53GiB)
fits16GiB17179869184 by1577058304 bytes. Independent planning ceilings5/6/16GiB are not
reservations, compression/memory guarantees or runtime enforcement. Summed timeout
allowances13950s and retry sleeps18600s are not a total-transfer/wall-clock deadline.
New real requests, acquired observations, real models and publications: zero.

## 11. Architecture Decisions

ADR023 is Accepted after all final local gates passed, limited to offline planning,
evidence inspection and scientific protocol contracts. No acceptance of expanded membership,
acquisition, empirical availability, model training, publication or experiment registration.
Retrospective and prospective research remain distinct. No new framework/service introduced.

## 12. Security and Governance

No financial credential reads, Alpaca calls, production writes, registry activation,
frozen evidence changes, real fitting or holdout inspection. Synthetic transports and
temporary fixtures only. CLI tests deny credential loading, socket connection and writes.
Scanners verify environment exclusions, blank placeholders and reference-audit integrity.
A coherent fabricated manifest can pass integrity without becoming authenticated evidence.
Caller cutoffs/hashes are not signatures; trusted local ownership/write isolation remain
prerequisites. Rechecks are not transactions against privileged concurrent writers.
Git delivery is authorized only after gates, normal main fast-forward, no approval tags.

## 13. Problems and Limitations

Bronze v1 preserves aggregate attempts but lacks exact per-page retries and separate
durable commit clocks. The inspector checks available facts and does not invent missing
ones. No production capture/verifier/executor/quota enforcement, full-study multirun
integration, inference engine or holdout ledger. Actual disk/network/permissions,
provider rights/costs/rates, entity/listing/sector/calendar applicability, corporate
actions and correction finality remain unresolved. Current cohort selection can cause
survivorship bias; IEX is venue-specific.62sessions/overlapping rows do not prove power.

## 14. Current Project State

Bounded corrections and all final local gates passed, including the complete independent
Linux suite; authorized Git delivery is recorded in section2. New remote CI is pending. Study/scope/experiment remain proposals;
execution, strict PIT and publication authority remain false. No new dataset authority.

## 15. Recommended Next Step

Independently resolve the eleven operational/scientific blockers before considering a
separately authorized bounded acquisition. Require exact approved scope/resources,
provider terms/costs, historical applicability/correction policy, availability strategy,
empirical clock, inferential adequacy and independent holdout custody. Do not execute now.

## 16. Decisions Requiring Approval

Expanded scope; request/reuse/recovery budgets; provider terms; operational capacity;
historical applicability/actions/corrections; retrospective versus observed-PIT claim;
prospective capture/verifier; clock, adequacy, weighting/missingness and inference;
independent registration/holdout custody; future multirun integration and publication.

Proposed chronological partitions: trainSep1-Oct16(33),validationOct19-30(10),
holdoutNov2-27(19). Expanding folds startSep1:train toSep18/evaluateSep21-Oct2;
train toOct2/evaluateOct5-16;train toOct16/evaluateOct19-30. Session membership and
chronological disjointness verified. No hidden refitting or real evaluation executed.
Untouched holdout is an intended rule, not verified custody. Weighting/null/block
choices and the true inferential family remain approval requirements.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main; verify final HEAD/origin/status and CI. Read AGENTS.md,
ADR022/023, this handoff, readiness architecture and proposed configurations. Regenerate
the dry-run and compare exact identities before changes. Local inherited editable
installation points elsewhere: set canonical src PYTHONPATH and disable bytecode; clear
PYTHONPATH for clean-wheel checks. Reuse immutable evidence; preserve explicit scope,
unknown availability, missingness, source identity and false execution flags.
No LABGDD_NEW edits, approved artifact/reference/registry mutation, acquisition,
holdout use, real fitting, authority activation or Milestone18 without authorization.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
