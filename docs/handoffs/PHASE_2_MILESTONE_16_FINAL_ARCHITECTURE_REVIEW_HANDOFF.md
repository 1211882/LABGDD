# LABGDD V2 - Milestone 16 Independent Architecture Review Handoff

Date: 2026-11-30 (review started 2026-11-29). VERIFIED means directly inspected/executed; PROPOSED denotes
unapproved study choices. This review does not authorize a market request.

## 1. Executive Summary

Phase 2 Milestone 16 independent historical evidence and ML scientific architecture
review. Status: Completed independent review, bounded corrections, all offline gates and authorized review commit/push.
Independent adversaries reproduced seven baseline failures and two revision-closure
failures. Bounded corrections close raw confirmation graph, causal materialization
and timestamp validation gaps. Financial measurement2.0.0 and accepted MLv1 are
unchanged. ADR022 is Accepted for the bounded contracts and scientific requirements after all independent gates passed. Real availability,
acquisition, statistical adequacy, model fitting and publication remain unauthorized.

## 2. Repository and Git State

Canonical `C:\Users\Deus\Documents\LABGDD`, main, initially clean at
`c9222c227be481a2873f0b4e11d0d40cad64c806`. Origin fetch/push URL:
https://github.com/1211882/LABGDD.git. Initial fetch verified origin/main equals HEAD
and normal ancestry. No unrelated initial changes. Review commit `0527f7b4be6c0515b042a992e92855e2aea5ef06`, message
`fix(ml): validate historical availability and decision-time contracts`, contains
exactly the eight reviewed files. Fresh fetch and merge-base ancestry checks passed;
normal git push origin main succeeded c9222c22..0527f7b4. Independent git ls-remote
verified remote main equals the review SHA; the working tree was clean afterward.
This separately scanned documentation-only receipt records delivery. Its enclosing
final SHA/remote verification and final clean state are provided in the final response,
because an enclosing commit cannot contain its own SHA. No tags, force-push, rebase, reset or historical rewrite. LABGDD_NEW
untouched. An enclosing handoff commit cannot contain its own SHA; final response
records that identity and remote verification.

## 3. Initial State and Dependencies

Read AGENTS.md, accepted ADRs014-021, Proposed022, M15 final review/M16 implementation
handoffs, project reference/implementation plan, finance/ML/calendar/research and
Gold/Silver authority contracts. Inspected actual source and call graphs rather than
using the inherited 909-test count as independent evidence.

Inherited CI46319657310 (f3fbf616 implementation) and46319828986 (c9222c22 documentation)
were initially in_progress on Ubuntu/Windows. At23:05UTC documentation Ubuntu was
completed/success; documentation Windows and both implementation jobs remained
in_progress. A fresh23:19UTC API query VERIFIED BOTH runs completed/success independently on
Ubuntu and Windows. No inherited CI blocker remains; Windows was not awaited.
Implementation: https://github.com/1211882/LABGDD/actions/runs/46319657310
Documentation: https://github.com/1211882/LABGDD/actions/runs/46319828986
These are actual conclusions, not inferred from local results.
New review CI https://github.com/1211882/LABGDD/actions/runs/46390984439 binds
0527f7b4be6c0515b042a992e92855e2aea5ef06. At the recorded post-push query,
Ubuntu and Windows were both in_progress, with no conclusion. This is pending CI,
not a success claim. Local complete Linux validation is independently verified;
Windows is not awaited. Documentation-follow-up CI is not inferred from source CI.

Existing environments: localPython3.11.9; dedicated LinuxPython3.11.18, Spark4.3.0,
PyArrow21.0.0, exchange_calendars4.11.2, tzdata2025.2. No dependencies, locks, package
version or production image changes. All real evidence is read-only.

## 4. Implementation Details

1. Raw policy-C confirmations bypassed revision validation: dangling/cyclic histories
and multiple known roots could yield eligible features. Shared evidence_inventory /
select_evidence now validate raw and derived inventories, exact duplicate identity,
acyclic same-source/manifest/provider/feed/kind edges and unique fully known terminals.
Conflicting IDs and invalid graphs raise; multiple roots/forks stay unresolved.
Latest-known ambiguous or parent-unconfirmed raw events block the selected slot,
not trigger a search for an easier older complete window.
2. Feature materialization omitted raw confirmation receipt and required revision
ancestors. A child received before its parent could imply an earlier resolved
feature/label. The simulator computes conservative availability over each required
revision closure, then includes the selected raw confirmation plus all sixty return
closures before adding explicit computation. The same closure rule governs labels.
3. Candidate timestamp checks accepted equal instants represented outside UTC and
malformed optional materialization on ineligible records. Every supplied candidate
clock is now validated regardless of eligibility. Wrong decisions/origins still fail.

These are material causal/structural defects in the synthetic reference, not real
publication or execution-permission bypasses. Existing strict-real eligibility was
always false and remains false. No approved financial formula or schema changed.

## 5. Architecture and Data Flow

Retain approved file-owner -> independent expected slots -> individual ML candidates
for read-only real diagnostics. Synthetic evidence -> shared graph validation ->
as-of terminal selection -> closure-aware materialization -> versioned clock/target
candidates. Existing slot generation, feature math, native finance, source resolver,
byte snapshots and detached checkpoints are reused. No new native clock engine,
writer, service, real verifier, training adapter or newest-directory discovery.
Bounds remain10symbol/session rows,10000return vintages,10000raw claims and existing
256MiB verified-return snapshots. Only bounded audit aggregates reach the driver;
financial-row collection occurs only for bounded independent test fixtures.

## 6. Scientific and Mathematical Contracts

Separate event start, bar close, provider publication, client receipt, durable commit,
feature materialization, decision D and label availability. Event time, URI/hash or
claimed verification cannot authenticate historical knowledge. Unknown and real
claims remain ineligible; only explicit synthetic assumptions can simulate eligibility.

A: D=t,F=t,a=t. B: D=t+delta (1..59s),F=t if known,a=t+1min.
C: D=t+delta (0..59s),F latest raw-confirmed event<=t with unique known chain,
a=ceil(D). Staleness is t-F; age at D adds delta. Never move labels back to stale F
or replace an incomplete latest confirmed history with a more convenient window.

For H={5,15,30,60}, RV=sqrt(sum(r_(a+j)^2,j=1..H)), using H adjacent returns/H+1
same-session closes. Positive delay excludes the partly elapsed minute and changes
the lead to Hmin+(60-delta)s. Twelve features remain latest return, RV/RV2 at fourH,
mean5, sampleSD5 (denominator4), session fraction; complete sixty-return history.
No filling, overnight links, demeaning, annualization or target-version substitution.
Independent price-path oracles and native clock mapping use abs1e-12/rel1e-10.

Revision roots are declared, never proven provider-first publication. Out-of-order
children require known parents, same-time explicit edges determine order, and forks
remain ambiguous. Resolution/materialization waits for every required ancestor.
Future corrections may change a separately bound label snapshot, not past predictors.

For cutoff b, D>=b+E, F>=D-delta-S and first return endpoint F-59min,
E>=60+S minutes with delta<1min makes that endpoint>b. Exhaustive integer S0..60 /
delta0..59 checks validate this no-shared-return bound, not statistical independence.
Current draft60min remains an unapproved floor; new-clock splitting is not implemented.

## 7. Data Contracts and Provenance

Keep evidence/decision-policy/availability-aware-feature/aligned-target/candidate v1
contracts, tightened before first ADR acceptance; no persisted real ML dataset exists.
Executing sourceSHA256 `f12b082e1d359d9548f55aeefbc8de5a5460302239d493b4cf1d9c995f8219ce`.
Proposal fingerprint `72edca09129fc6fec33eaee64a10f305ea6e0b7f21ce5201988d52d5120fb04d`.
Unchanged proposed TOML SHA256 `2809763a29c26b5fe02d11abbad746c569aa5975c9fe3f267a819325fe81958f`.
Calendar schedule `edbd70ec1d64a3a788450f96d4d185072ea32b9ad945d4cf05f4ee0df1289c2c`.
Fingerprints identify claims/bytes; DTOs do not authenticate external evidence.

Exact approved Gold `gold-study-cohort-20260914-multisymbol-expected-v1`, run
`39ab367c-c6d2-480d-8c94-f35f767ed289`, manifest
`d97b0e48c8463b6a97aa58e576e7f24998b4246f496fabaa286982177ab605b2`.
Silver `silver-pilot-five-symbol-20260914-v1`, run
`f9d4bcc6-5a51-4c37-8d74-86cf9cee1ca2`, manifest
`f0ff790cfe0200e94c407010cfc4f2a8bfe93110d580f751b9f934095f9a15f8`.
No new dataset/run authority, artifact or availability attestation is created.

## 8. Files Changed

Modified src/labgdd/ml/availability.py (shared revision checks),
src/labgdd/ml/decision_time.py (causal closure/materialization and UTC),
tests/unit/test_ml_study_protocol.py (independent calendar/arithmetic/read-only checks),
tests/integration/test_ml_evidence.py (all-policy native mapping/repartition parity),
docs/decisions/022-ml-historical-evidence-and-decision-time.md (review/decision),
docs/architecture/PHASE2_ML_HISTORICAL_EVIDENCE.md (corrected clocks/scientific requirements).
Added tests/unit/test_ml_evidence_review.py (independent adversaries/price-path oracle)
and docs/handoffs/PHASE_2_MILESTONE_16_FINAL_ARCHITECTURE_REVIEW_HANDOFF.md (this report).
Eight intended files; no removals. Earlier handoffs and accepted ADRs014-021 untouched.
Logs, indexed snapshots, builds/checkpoints remain private temporary artifacts.

## 9. Validation Evidence

Initial independent review command python -m pytest tests/unit/test_ml_evidence_review.py
-q -p no:cacheprovider reproduced7failures in4.74s. Initial bounded corrections:
57passed46.60s. Intermediate expanded units182passed203.85s; standalone27passed23.42s.
A deeper closure probe (-k materialization_waits) reproduced2failures in2.02s before
correction. Final focused command across test_ml_evidence_review.py,
test_ml_evidence.py,test_ml_study_protocol.py,test_ml_volatility.py,test_ml_review.py:
**193passed157.66s**. All paths are under tests/unit/.

Dedicated final-source native command python -m pytest tests/integration/test_ml_evidence.py
-x -q -s -p no:cacheprovider: **4passed87.49s,zero skips**. It includes independent
A/B/C finance mapping at physical repartitions1/3, accepted-v1 compatibility and the
exact real-pilot reason audit. Final full offline Linux suite PASSED **942tests,zero skips,9warnings in2188.15s
(36m28s)**, exit0, on the same exact indexed source, network disabled and frozen
data mounted read-only. Nine warnings concern existing PySpark DataFrame.toJSON
future return types. It includes all20native ML tests and all earlier financial/
authority regressions. Source stayed unchanged through completion; only review
documentation was finalized afterward.

Ruff format/check passed118files; strict mypy passed118files; pip check reported no
broken requirements. Intermediate test annotations/import formatting were corrected;
no ignored type errors, disabled tests, relaxed tolerance or suppressed failure.
Final build and isolated clean-wheel installation/import/module+console CLI/pip checks
passed. Wheel SHA256 `53a3359d3cd5a840e1f8805fd0a10d0f77584dd3d406dc3f42341013994737de`.
Repository/staged scanners passed245candidate/index files. Exact raw bytes matched
118Python files across worktree/index/test/build snapshots and packaged Python in
the wheel; no tests/data/secrets were packaged. Whitespace checks passed. The complete final Linux result and authorized review delivery also passed. Actual commands: python -m ruff format
--check --no-cache .; python -m ruff check --no-cache .; python -m mypy --cache-dir
<temporary-cache>; python -m pip check; python -m pytest -q -p no:cacheprovider;
python -m build --no-isolation <indexed-build-snapshot>;
python scripts/smoke_wheel.py <wheel> --config config/project.toml;
python scripts/check_repository.py [--staged]; git diff --check / --cached --check.

## 10. Quantitative Results

Fresh native read-only audit VERIFIED46800candidates,3960complete histories,
5117financial targets,0strictPIT features. Reasons: outside_acquisition_scope39000,
insufficient_history1200,incomplete_feature_window2640,
feature_availability_unverified3960. Sum46800. These are H-expanded rows; 25unrequested
symbols are not provider failures. No real score/model fit/holdout data inspection.

Independent exchange calendar regeneration verified62sessions,61x390min+1x210min,
24000minutes/symbol,720000nominal symbol-minutes,2.88millionH-expandedslots/policy;
LaborDaySep7/ThanksgivingNov26 excluded, Nov2open14:30UTC, Nov27close18UTC.
Current membership covers30/1860pairs;1830remain unapproved. Original six sectors /
30symbols unchanged. Proposed33train/10validation/19holdout sessions remain proposals.
Request arithmetic:62x5x3=930attempts maximum; nominal full-grid pages123.
Unmeasured0.5..2KiB/bar assumption yields0.3433..1.3733GiB (about0.34..1.37GiB),
or1.03..4.12GiB at3x. Corrected the draft's low-end rounding from0.35 to0.34.

## 11. Architecture Decisions

ADR022 Accepted after final independent gates. Acceptance approves bounded
contracts, read-only diagnostics and scientific requirements only; study config
stays proposed_not_authorized. No actual availability verifier/receipt proof exists.
Current dates do not establish volatile-regime diversity or sample adequacy.
Added explicitly proposed expanding development folds and paired MAE contrast
Delta_H=MAE(HAR)-MAE(persistence), secondaryRMSE/training mean, common-sample coverage
and train-only selection requirements. Fold1Sep1..18 ->Sep21..Oct2;
fold2Sep1..Oct2 ->Oct5..16; fold3Sep1..Oct16 ->Oct19..30. Final holdoutNov2..27 stays
untouched. No implicit refit on validation/holdout. Exact block/resampling/null /
multiplicity choices and independent preregistration/custody remain approval gates.

## 12. Security and Governance

No financial credential values read/exposed, Alpaca requests, new observations, real
model fitting, ML publication, Sector staging/authorization changes or registry
activation. Test inputs contain no project .env and network is disabled. Project
.env VERIFIED ignored/untracked; blank placeholders and historical reference integrity
passed security scans245files.
Existing Gold/Silver/research/project bytes and approved manifests/checksums are
rechecked; no frozen evidence is modified. Protected SHA256:
Goldregistry2f9aaf217ead86fea588dc6fb25f4faa9e4ceb8ed832545218ecf9ac95badf51;
Silverregistry969309c9d1df647095351cd7069f6be19c97d09940cd07f816f2bcf71affdc2a;
research84bf9ab5f33ac3cda6eb096ba35b3342de32560e251c504af8158251195b02e3;
project3e876b3a5c4bd33ea71a9db79eb71bf0abcc2e1e5a263fc516ec2970bd0c6aae.
All are byte-identical to starting HEAD. No new permission or production trust
adapter. Historical LABGDD_NEW untouched. Git delivery only through authorized
normal fast-forward pushes, after all gates; no approval tags.

## 13. Problems and Limitations

All nine reproduced causal/structural rejection cases corrected and verified by
the final942-test offline suite. No known blocking defect remains within this scope.
REST backfill cannot reconstruct original process receipts. Raw-value references
remain unresolved claims; production verification and durable evidence stores absent.
IEX is venue-specific; provider correction finality, historical listing/entity/sector
history and common-calendar applicability remain unproven. Provider rates, entitlements,
licensing and dollar costs are unverified. No empirical latency was selected.
The proposed quarter is not statistically justified; overlapping targets/cross-symbol
and across-session dependence limit effective N. Twenty rows/two sessions are only
engineering guards. No native production new-clock engine, real model adapter,
holdout-access ledger or implemented inferential procedure is claimed.

## 14. Current Project State

Bounded review corrections and independent scalar/native tests implemented/executed.
Complete validation and authorized review commit/push passed. Existing finance, publication
and v1 ML behavior preserved. No real availability or forecast-accuracy claim.
Implementation completion and ADR acceptance cannot approve the proposed study.

## 15. Recommended Next Step

Independently approve original-availability evidence and the prospective study design
before considering any acquisition. Freeze empirical clock choice, full versioned
membership, exact scope/cost bounds, adequacy/power rationale, common-sample weighting,
development selection, dependence-aware uncertainty/multiplicity and independent
one-use holdout custody. If inadequate, propose a new horizon before unblinding,
never select favorable dates after observing final scores. No automatic execution.

## 16. Decisions Requiring Approval

Actual acquisition and full membership scope; provider rights/costs; historical
entity/calendar evidence; original receipt/revision verifier and empirical clocks;
statistical adequacy and exact inference/holdout governance; real ML construction,
training/publication or new-clock native implementation. ADR022 is Accepted for bounded contracts only. Milestone17 is not authorized.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main starting c9222c227be481a2873f0b4e11d0d40cad64c806 plus this
review; verify actual final HEAD/remote/status. Read AGENTS.md, accepted021, reviewed022,
this handoff, architecture protocol and unchanged proposed TOML. Never modify
LABGDD_NEW, accepted014-021, active registries or frozen evidence. Reuse exact approved
Gold/Silver identities. Inspect actual CI conclusions, not local-success inference.
Use canonical src in PYTHONPATH for local reference checks; clear for isolated wheel.
Reuse the exact indexed source for offline native tests and read-only real data.
Never infer original knowledge from event/capture time, choose ambiguous revisions,
substitute easier windows, backdate labels, train on the pilot, or publish/activate.
No market request, real fitting, holdout access or Milestone17 without explicit approval.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
