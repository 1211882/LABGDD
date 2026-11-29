# LABGDD V2 - Milestone 16 Historical ML Evidence Handoff

Date: 2026-11-29. VERIFIED denotes inspected/executed facts; PROPOSED denotes unapproved research choices.

## 1. Executive Summary

Phase 2 Milestone 16: historical acquisition and point-in-time ML evidence protocol.
Status: Completed bounded implementation, offline validation and authorized implementation commit/push. Scientific approval remains pending.
Implemented versioned availability/revision claims, three explicit synthetic decision
clocks, a source-bound unapproved study proposal and read-only pilot diagnostics.
Real acquisition, original availability verification, real model fitting and publication
remain unauthorized. ADR 022 is Proposed and must stay Proposed. Accepted finance 2.0.0,
ML v1 timing, research cohort and frozen financial authority remain unchanged.

## 2. Repository and Git State

Canonical C:\Users\Deus\Documents\LABGDD, branch main, initially clean at
`a7a4fd0bc5ec9dba7a48fe3d54eeeb0516c72a0a`. Origin
https://github.com/1211882/LABGDD.git; fetched origin/main matched HEAD. No unrelated
initial changes. Implementation commit `f3fbf616daaf0b9667a0d314aa5baab6d161ef54`,
message `feat(ml): define historical availability and decision-time protocols`, contains
exactly thirteen reviewed files. `git fetch origin` and `git merge-base --is-ancestor
origin/main main` passed before normal `git push origin main`. Push succeeded;
`git ls-remote origin refs/heads/main` independently matched the implementation SHA.
The working tree was clean after the implementation push. This handoff receives a
separately validated documentation-only delivery update; its enclosing final SHA,
remote verification and final clean status are recorded in the final response because
an enclosing commit cannot contain its own SHA. No tags, force-push, rebase, reset or
history rewrite. LABGDD_NEW was not modified.

## 3. Initial State and Dependencies

Read AGENTS.md, accepted ADRs 014-021, the final M15 review handoff, ML/financial/
calendar/authority contracts and project context/forward plan. Inherited 845-test
foundation uses exact approved Expected Gold v2, independently expected slots and
synthetic-only baseline fitting. No old data/source migration or new dependency.

Both inherited CI runs
https://github.com/1211882/LABGDD/actions/runs/46309192845 and
https://github.com/1211882/LABGDD/actions/runs/46309306703 were initially pending. API query
at 21:26 UTC independently VERIFIED both completed/success on Ubuntu and Windows;
no blocking baseline failure. Windows was not awaited.

Existing local Python 3.11.9; dedicated Linux Python 3.11.18/Spark 4.3.0/PyArrow 21.0.0/
exchange_calendars4.11.2/tzdata2025.2. Production image and locks unchanged.

## 4. Implementation Details

`ml.availability` defines AvailabilityEvidence/ReturnVintage/AvailabilityAssessment,
canonical fingerprints, exact observation/value/clock binding and explicit predecessor
chains. Five kinds distinguish historically observed, independently attested,
provider-reported, simulated and unknown evidence. Current production verification
mechanism is unavailable: claimed verification, references and hashes cannot grant
strict real eligibility. Positive fixture assessment stays synthetic-only.

`ml.decision_time` defines DecisionPolicy/DecisionCandidate/simulate_decisions, with
explicit bounded latency/materialization/staleness parameters, immutable evidence
inventory and separately versioned feature/target clocks. It reuses accepted slot/
target construction and shared twelve-feature arithmetic; it computes no raw returns.
All real-authority input is rejected. No new model adapter or large-scale clock engine.

`ml.research_protocol.load_study_proposal` validates the strict proposed TOML, binds
configuration/research/executing source, regenerates pinned XNYS sessions and reports
the current membership gap. Acquisition/training/publication properties always false.
`processing.ml_evidence.audit_approved_ml_eligibility` delegates to the approved file
owner and collects bounded aggregate counts/reasons only, not financial rows.

## 5. Architecture and Data Flow

Proposed immutable source/evidence inventory -> as-of revision selection -> synthetic
decision/feature timing -> accepted financial calculations at explicit target origin
-> unpublished candidates. No caller-built frame/claim becomes approved real evidence.
The current file-owning Gold/Silver/research/calendar/manifest/checksum/checkpoint and
post-materialization guards are reused, not reimplemented. The real audit preserves
unknown availability and trains nothing. No network request or writer exists in the
new contracts. Synthetic reference bounds:10 symbol/session rows,10000 vintages.
The synthetic reference also bounds raw minute-bar claims to10000. Existing256MiB snapshot and other source-reader limits remain unchanged.

## 6. Scientific and Mathematical Contracts

Market start/event time, bar close, provider publication, client receipt, durable
commit, feature materialization, decision, and label availability are separate clocks.
Unknown times stay null. Conservative availability adds explicit uncertainty; the
proposed durable path cannot make data available before known receipt/commit.
Feature materialization adds explicit compute latency and must finish by decision.
No latency is empirically calibrated here; fixture0/20/30/5-second values are assumptions.

For nominal close t, decision D, feature endpoint F and target origin a:

| Policy | Decision | Feature endpoint | Target origin |
| --- | --- | --- | --- |
| A bar_close |t|t|t|
| B delayed |t+explicit delta (1..59s)|t if known|t+1min|
| C last_confirmed |t+explicit delta (0..59s)|latest raw-confirmed bar <=t within explicit staleness|ceil(D)|

For every H={5,15,30,60}, target RV=sqrt(sum of H adjacent return squares) on(a,a+H],
requiring H+1 same-session closes. First endpoint a+1min. For positive delay, decision
to label end is Hmin+(60-delta)s, not an exact H wall-clock lead. The partly elapsed
minute containing D is excluded. Never move labels back to a stale feature time.
Targets crossing close and decisions after close remain ineligible; no overnight fill.

New contracts `ml-decision-time-policy-v1`, `ml-availability-aware-features-v1`,
`ml-decision-aligned-forward-rv-v1`, `ml-decision-time-candidates-v1` do not replace
accepted ML v1. PolicyA with zero latency exactly matches its finance/nulls/eligibility.
Shared features remain lag return, four trailing RV/RV2, mean5, sampleSD5 and session
fraction at F; sixty adjacent returns/61closes required. B can first qualify at open+61min;
one-minute-stale C at open+62min. Label financial validity and materialization by the
label snapshot remain separate. No annualization, demeaning, interpolation or imputation.

Policy C requires an explicit `bar_evidence` inventory of source-bound raw minute-bar
confirmations. Return availability is not raw-bar confirmation. A late preceding
close can block two adjacent returns while a newer raw bar is already received;
the resulting incomplete feature window remains ineligible. No easier older window
is substituted. Raw evidence participates in identity and deterministic replay.

Revision selection uses only fully known explicit same-key chains at each decision,
never newest capture. Original/root is relative to a declared chain, not proof of
provider first publication. Unordered backfill roots remain unrelated without independent
correction evidence. Out-of-order children wait for parents; forks remain ambiguous.
Future corrections can change a separately identified label snapshot, not past features.
Strict real PIT eligibility always remains false; synthetic numeric eligibility is separate.

## 7. Data Contracts and Provenance

Availability v1 binds source dataset/UUID/manifest, symbol/session, event/close,
observation and payload identities, provider/feed, raw-bar/derived-return kind,
supporting close IDs, original/revised/predecessor, evidence kind/reference/bytes hash,
claimed status, clocks, uncertainty and limitations. Supporting raw IDs are unresolved
claims in this prototype, not independently verified original receipts.

Executing source SHA256:`a29482f674dd501e5f39974de0694beeaf55c5fa4674e5da1ac4e9dfa87668ce`.
Proposed definition file SHA256:`2809763a29c26b5fe02d11abbad746c569aa5975c9fe3f267a819325fe81958f`.
Study proposal fingerprint:`0b108ea10feee535e873f68b824a2d02489617189875f24964b983c0f43f756c`.
Calendar schedule SHA256:`edbd70ec1d64a3a788450f96d4d185072ea32b9ad945d4cf05f4ee0df1289c2c`.
Identities bind source/configuration/calendar/policy/evidence clocks and label vintage;
no timestamp/UUID is generated to imply scientific registration or execution permission.

Exact read-only Gold:`gold-study-cohort-20260914-multisymbol-expected-v1`, run
`39ab367c-c6d2-480d-8c94-f35f767ed289`, manifest
`d97b0e48c8463b6a97aa58e576e7f24998b4246f496fabaa286982177ab605b2`.
Silver:`silver-pilot-five-symbol-20260914-v1`, run
`f9d4bcc6-5a51-4c37-8d74-86cf9cee1ca2`, manifest
`f0ff790cfe0200e94c407010cfc4f2a8bfe93110d580f751b9f934095f9a15f8`.

## 8. Files Changed

Added:

- `src/labgdd/ml/availability.py`: evidence claims, assessment and revision inventory.
- `src/labgdd/ml/decision_time.py`: versioned bounded synthetic decision clocks.
- `src/labgdd/ml/research_protocol.py`: source-bound unapproved study inventory.
- `src/labgdd/processing/ml_evidence.py`: bounded approved-source aggregate audit.
- `config/ml_historical_protocol.proposed.toml`: strictly unapproved study definition.
- `tests/unit/test_ml_evidence.py`: causal/evidence/clock adversaries.
- `tests/unit/test_ml_study_protocol.py`: population/calendar/holdout proposal checks.
- `tests/integration/test_ml_evidence.py`: native compatibility and exact real audit.
- `docs/decisions/022-ml-historical-evidence-and-decision-time.md`: Proposed ADR.
- `docs/architecture/PHASE2_ML_HISTORICAL_EVIDENCE.md`: acquisition/scientific protocol.
- `docs/handoffs/PHASE_2_MILESTONE_16_HISTORICAL_ML_EVIDENCE_HANDOFF.md`: this report.

Modified `src/labgdd/ml/volatility.py` to extract shared unchanged arithmetic and
`scripts/smoke_wheel.py` to import new modules in isolated installation. Thirteen
intended files; no removals. Accepted ADRs 014-021, existing configs/registries and
frozen Bronze/Silver/Gold are untouched. Logs/builds/checkpoints are temporary/ignored.

## 9. Validation Evidence

Initial evidence units26passed8.38s; expanded44passed10.61s. Combined scalar protocol/
study/ML regressions157passed81.84s before final small scope/source-binding guards;
pre-correction focused scalar command passed 159 tests in 82.22s. The final command
`python -m pytest tests/unit/test_ml_evidence.py tests/unit/test_ml_study_protocol.py tests/unit/test_ml_volatility.py tests/unit/test_ml_review.py -q -p no:cacheprovider`
passed **162 tests in 142.97s**, including all existing scalar ML regressions and
three raw-bar-confirmation regressions. Preliminary dedicated native command:
`python -m pytest tests/integration/test_ml_evidence.py tests/integration/test_ml_volatility.py tests/integration/test_ml_review.py -x -q -s -p no:cacheprovider`:18passed136.75s,
zero skips. The complete final full-source run repeats all eighteen tests after the last correction.
Strict mypy117files and focused Ruff checks pass. Intermediate local anchor/variable
annotations and a study-test return annotation were corrected; Ruff import/docstring
findings corrected without weakening checks. One ad-hoc PowerShell Python quoting
attempt failed before loading the proposal; explicit here-string execution succeeded.

Final formatting passed 117 files; lint passed; strict mypy passed 117 files; pip check
reported no broken requirements. Repository and staged security scanners passed 243
candidate/index files, including blank credential template and reference audit integrity.
Whitespace checks passed. Exact worktree/index/test-snapshot/wheel source bytes matched after normalizing the
single newly added decision_time.py file to its already-tested indexed LF bytes;
this changed no Git content or behavior. Earlier transient Windows raw-byte hashes
were superseded by the final exact indexed/tested identities recorded above.
Build produced sdist/wheel0.4.0; isolated clean-wheel imports/module+console CLI and pip
check passed. No tests/data/model/secret artifacts in wheel. Wheel SHA256:
`5e1c272b38efd8464ccd98de43c5681bbb1d48b0a04c5d40566b844d832cd18c`.
Complete final offline Linux pytest PASSED: **909 tests, zero skips, 9 warnings in
2344.01s (39m04s)**. Warnings are the existing PySpark DataFrame.toJSON future
return-type notice in nine publication tests. Exit0. This includes all eighteen
focused native checks on the final exact source and existing Gold/ML regressions. Commands: python -m ruff format
--check --no-cache .; python -m ruff check --no-cache .; python -m mypy --cache-dir
<temporary cache>; python -m pip check; python -m build --no-isolation <indexed
snapshot>; python scripts/smoke_wheel.py <snapshot>/dist/labgdd_v2-0.4.0-py3-none-any.whl
--config config/project.toml; python scripts/check_repository.py and --staged;
git diff --check and git diff --cached --check. Full Linux command is python -m pytest
-q -p no:cacheprovider in the dedicated network-disabled test environment. Test containers disable networking and mount
frozen evidence read-only. No test disabled or tolerance relaxed. Missing optional real
evidence may skip; present-invalid evidence fails. No unexecuted success claim.

A late coupled-close synthetic experiment exposed a genuine policy-C defect: the
prototype selected the latest available return rather than the latest received raw
bar, potentially substituting an older complete window. The reproducer assertion
failed; the implementation now separates raw confirmation from derived-return
availability. Three regression tests cover coupled close delay, absent raw evidence,
source substitution/conflicting IDs and reversed evidence order. The earlier full
Linux run was intentionally stopped with exit137 and superseded; it is not a passing run. A fresh
container first failed before tests with exit125 because the read-only snapshot
lacked a data mountpoint; creating that directory only in the temporary snapshot
allowed the rerun. A local typing collision was corrected. One focused invocation
named a nonexistent test file and collected no tests; the exact corrected command
above passed. No tests, tolerances or authority checks were suppressed. A Git line-ending stat
entry initially displayed a modification despite exact index bytes; `git add --
src/labgdd/ml/decision_time.py` refreshed the unchanged index entry. Both cached and
uncached diffs were empty before push; no additional source content change occurred.

New implementation CI: https://github.com/1211882/LABGDD/actions/runs/46319657310
for `f3fbf616daaf0b9667a0d314aa5baab6d161ef54`. At the first post-push API query,
`checks (ubuntu-24.04)` and `checks (windows-latest)` were both in_progress with no
conclusion. This is pending CI, not a successful run. Full local Linux verification
is complete independently. Windows is not awaited. A documentation-only delivery
update can trigger another run; its result is not inferred from the source run.

## 10. Quantitative Results

Fresh read-only audit VERIFIED 46800 candidates,3960 mathematical-history rows,
5117 financial targets,0PIT features. Feature reasons sum exactly46800:

| Reason | H-expanded rows |
| --- | ---: |
| outside_acquisition_scope |39000|
| insufficient_history |1200|
| incomplete_feature_window |2640|
| feature_availability_unverified |3960|

Outside scope represents25 unrequested symbols, not provider failures. Complete
history is not historical knowledge; all 3960 complete rows fail availability. No
real fitting, accuracy score, new observation or authenticated Alpaca request.

PROPOSED study2026-09-01..2026-11-27:62 sessions,24000 session minutes per symbol,
720000 nominal symbol-minutes,2.88million H-expanded slots per clock policy. These
are planning upper-grid counts, not observations, eligible samples or independent N.
Partitions:33train(Sep1..Oct16),10validation(Oct19..30),19holdout(Nov2..27).
Nov27 closes18:00UTC; after Nov2 regular open is14:30UTC. Spring DST is tested synthetically.

All original symbols/sectors preserved:
Technology:AAPL,MSFT,NVDA,GOOGL,AMD; Healthcare:JNJ,PFE,LLY,MRK,ABBV;
Defense:LMT,NOC,GD,RTX,HII; Aerospace:BA,TDG,HEI,TXT,GE;
Energy:XOM,CVX,COP,SLB,OXY; Financials:JPM,BAC,GS,MS,V.
Current declared membership only covers Sep14:30 of1860 proposed symbol/session
pairs. A new versioned declared scope is required for 1830 pairs; existing reference
is not extended. None of these labels/listings is verified historical classification.

## 11. Architecture Decisions

ADR 022 Proposed. Real verification adapter, empirical timing choice and real dataset
construction are deferred. Draft acquisition is per-session raw IEX1Min,30symbols,
limit10000; proposed caps 5 pages/session,3attempts/page,15s timeout give930HTTP-attempt
ceiling across 62 days. A full grid nominally implies123pages, not guaranteed provider
behavior. Current rate limits/entitlements/licensing/dollar costs are UNVERIFIED and
must be reviewed before a separately authorized campaign.

Unmeasured storage assumption0.5-2KiB/bar implies about0.35-1.37GiB for the full grid;
3x total raw/working-copy budget about1.03-4.12GiB. No compressed-size/price promise.
Preserve invalid raw records, pagination evidence, UTC receipts, manifests/checksums
and failed partial status. Backfills/revisions get new immutable identities; never
overwrite completed data or infer correction order from capture. Raw corporate-action
policy stays explicit; no automatic adjustments. Reader bounds are not raised.

## 12. Security and Governance

No financial credential values read/exposed, Alpaca requests, new market acquisition,
real fitting, dataset publication, registry activation or Sector authorization/staging
changes. Project .env VERIFIED ignored/untracked; security/template/reference checks passed 243files.
Gold registry SHA256 `2f9aaf217ead86fea588dc6fb25f4faa9e4ceb8ed832545218ecf9ac95badf51`,
Silver `969309c9d1df647095351cd7069f6be19c97d09940cd07f816f2bcf71affdc2a`,
research reference `84bf9ab5f33ac3cda6eb096ba35b3342de32560e251c504af8158251195b02e3`
and project config `3e876b3a5c4bd33ea71a9db79eb71bf0abcc2e1e5a263fc516ec2970bd0c6aae`
were byte-identical to starting HEAD. Test images/dev
requirements unchanged. All new authorization and strict-real eligibility properties
remain false, including perfect synthetic timing. Hashes detect changes, not trust.
No evidence URI is fetched. LABGDD_NEW untouched; only authorized normal Git delivery.

## 13. Problems and Limitations

Original client receipt/commit history cannot be reconstructed from REST backfill.
Current proof verifier is unavailable; simulated/provider-reported availability is
not independently verified historical knowledge. Wider membership approval, historical
listing/entity/calendar applicability and correction finality remain unresolved.
IEX is venue-specific; missing bars do not prove exchange-wide absence.

The draft quarter is not statistically justified. Two training sessions/twenty rows
and millions of overlapping slots are not adequacy evidence. Clock B changes target
alignment and lead time; clock C uses explicitly stale predictors. Neither is approved
for real use. No native new-clock implementation, real ML adapter, holdout-access
ledger or durable evidence store exists. Offline quality gates and implementation delivery passed. New CI is pending as recorded below.

## 14. Current Project State

Contracts, bounded synthetic clocks, unapproved study proposal and aggregate real-pilot
audit implemented; focused and complete offline validation executed. Existing finance/authority/v1 timing
preserved. No real availability claim or production model. ADR 022 Proposed. Complete
validation and authorized implementation delivery passed. No scientific/execution approval inferred.

## 15. Recommended Next Step

Independently review ADR 022 and the evidence,
decision-clock, membership and preregistration design before authorizing any request.
A prospective study must freeze paired MAE(HAR vs persistence) and secondary RMSE,
train-only scalers/thresholds, development-only expanding folds, actual target-end
purging and clock-aware embargo/session separation before untouched holdout use.
The draft60-minute embargo is only a floor: for intraday fractional clocks and maximum
staleness S, E>=60+S minutes is a sufficient no-shared-return bound: the earliest
feature-return endpoint is >=D-delta-S-59min>b when D>=b+E and delta<1min. It is not statistical independence or an implemented new-clock
splitter. Current whole-session splits reset histories across the boundary.
Assess dependence with training-only block choices, whole-session/all-symbol resampling,
nonoverlapping-H sensitivity and preregistered uncertainty/multiplicity handling.
No iid minute-row N or posthoc regime/date selection. A reused holdout is not untouched.

## 16. Decisions Requiring Approval

ADR 022; full date/symbol/request/cost scope; wider versioned declared membership;
provider/calendar/entity evidence; original availability proof/verifier; observed-client
versus clearly counterfactual experiment; empirical latency/materialization/uncertainty
policy and new target alignment; sample adequacy/power, model selection and one-use
holdout governance; future multi-source/native-scale adapter or ML publication.
No real campaign or Milestone 17 is authorized by this prototype.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main starting `a7a4fd0bc5ec9dba7a48fe3d54eeeb0516c72a0a` plus this
milestone; verify final actual HEAD/remote/clean state. Read AGENTS.md, accepted ADR 021,
Proposed ADR 022, architecture protocol, strict proposed TOML and this handoff. Never
modify LABGDD_NEW or accepted ADRs 014-021. Reuse exact approved Gold/Silver identities.

Do not infer old receipt time from market timestamps or later bulk capture, promote
synthetic claims, erase revision ambiguity, fill bars, move targets back to stale F,
or pass new-clock candidates into v1 models as unchanged targets. Local scalar checks
use canonical src in PYTHONPATH; isolated wheel checks clear it. Full tests are offline
with frozen evidence read-only. Check eventual CI conclusions without claiming pending
success. No market requests, publication activation, real training or Milestone 17.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED