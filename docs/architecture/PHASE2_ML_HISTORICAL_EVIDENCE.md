# Milestone 16: Historical ML evidence contracts and proposed study

ADR022 accepts bounded contracts and scientific requirements after independent review.
The study remains an unapproved draft, not execution permission or an externally
registered scientific protocol. No market API was called. No real model
or authoritative ML dataset is created. Accepted ADRs014-021, research references,
financial measurements and publication registries remain unchanged.

## Interfaces and evidence boundaries

- ml.availability: AvailabilityEvidence, ReturnVintage, assess_availability,
  vintage_inventory and select_vintage. Hashes bind claims; production verification
  is unavailable. strict_real_pit_eligible is always false.
- ml.decision_time: DecisionPolicy, DecisionCandidate and simulate_decisions.
  Explicitly synthetic lineage only, at most10 symbol/session rows/10000 vintages.
  No model adapter, writer or authorization flag exists.
- ml.research_protocol.load_study_proposal: reads the strict proposed TOML, binds
  source/configuration/research, regenerates pinned calendar sessions, reports current
  declared-membership coverage and keeps all authorization properties false.
- processing.ml_evidence.audit_approved_ml_eligibility: exact approved Gold/Silver
  file-owner projection followed by bounded aggregate diagnostics only.

Shared trailing_feature_values extracts the existing twelve-feature arithmetic without
changing accepted v1 finance or timing. New policies reuse build_synthetic_dataset for
independent slots, financial targets and upstream eligibility. Native compatibility
checks compare policy A to the existing native engine; no large-scale new-clock Spark
implementation is claimed. Existing source snapshot/reference bounds are not raised.

## The pilot blocker and distinct clocks

Reported pilot counts are46800 candidates,3960 complete histories,5117 financial
targets,zero PIT features. A fresh read-only audit provides exact reason counts in the
handoff. Complete prices are not proof of historical availability. Approved Gold lacks
per-return original knowledge evidence, and the accepted ML projection sets that
evidence unknown. Later bulk capture dates cannot replace Sep14 prediction knowledge.

Record event start, interval close, provider publication, client receipt, durable
commit, feature materialization, decision, and label availability separately. Proposed
features consume durably available observations. Evidence uncertainty uses a conservative
upper availability bound; all supporting records must arrive and materialize by D.
Provider publication can remain unknown when a synthetic fixture explicitly supplies
assumed receipt/commit, but this grants no real trust. Missing client/commit/availability
is ineligible. Contradictory clocks require quarantine of raw claims, not coercion.

Five evidence kinds remain distinct: contemporaneously observed client logs;
independent attestations of that historical process; provider-reported availability;
assumed synthetic latency; and unknown. Raw bars and derived returns have explicit
kinds. Return evidence names both underlying close IDs. A future verifier must resolve
those IDs and manifests, verify original/revision bytes, clocks, process identity and
uncertainty independently. Current fixture references do not do that. All claimed
real verification stays unverified regardless of boolean/string/hash assertions.

## Clock comparison and synthetic assumptions

A uses D=t,F=t,a=t. B uses D=t+delta,F=t,a=t+1min for0<delta<60s.
C chooses the latest confirmed F<=t within an explicit staleness cap, with
D=t+delta and a=ceil(D). Every target uses complete returns (a,a+H], never the
partly elapsed interval containing D. For positive delta, total decision-to-label lead
is Hmin+(60-delta)s. Do not advertise it as an exact H-minute wall-clock forecast.
At delta0, a=D; policy C may still use stale predictors and never backdates labels.

All twelve predictors use sixty adjacent valid returns ending F (61 closes), and
session fraction is anchored at F. A/zero-latency and B can first have complete history
at open+61min; with one-minute staleness C first can do so at open+62min. Missing
older inputs still block the full vector. Materialization delay is explicit in addition
to receipt/commit latency. At session close delayed decisions are ineligible; target
windows beyond close remain null. No overnight linking, gap filling or arbitrary
revision ordering is introduced. Labels use a separately injected snapshot and their
own materialization availability; financial value does not imply a usable label.

Fixtures use0s,20s,30s,5s and variable delays, uncertainty and explicit revisions solely
as assumptions. They are not measured IEX or Alpaca latency. Tests exercise correction
forks, children received before parents, future-label changes, out-of-order replay,
missing timestamps, source substitution, DST and early close. Real experiments need
an empirically justified policy chosen before holdout evaluation. Scores for different
clock/target definitions cannot be silently joined as if they were the same task.

## Proposed historical acquisition scope

Configuration: config/ml_historical_protocol.proposed.toml, status proposed_not_authorized.
Proposed dates:2026-09-01 through2026-11-27 inclusive. Keep the existing30 symbols and
six project-defined sectors. These are a declared study cohort, not verified historical
industrial classification, listings or entity histories. The current research membership
interval is only2026-09-14..2026-09-15UTC. Only30 of1860 proposed symbol/session pairs
are currently covered;1830 need a separately versioned declared scope. Do not edit
or relabel the existing frozen membership reference to make this plan eligible.

The pinned XNYS4.11.2/tzdata2025.2 schedule has62 sessions:61 regular390-minute days and
Nov27's210-minute early close. It excludes Labor Day/Sep7 and Thanksgiving/Nov26;
Nov2 moves regular open from13:30UTC to14:30UTC after US DST. Synthetic March fixtures
also cover spring DST. Calendar applicability to every security remains a separate
historical validation, not inferred from proposed common sessions.

Request raw IEX1Min bars, ascending, explicit symbol-as-of identity/date, limit10000;
use one session per immutable acquisition. Expected exchange slots total24000minutes
per symbol and720000symbol-minutes overall. IEX observations may be absent legitimately:
terminal pagination proves snapshot exhaustion, not exchange-wide or consolidated
coverage, original availability, corrected finality or even one bar every minute.

Future requests must reuse existing transport timeout/retry/continuation controls.
Proposed engineering caps are5pages/session,3attempts/page,15s request timeout: at most
930HTTP attempts across62sessions. A fully populated30-symbol grid would nominally
need123 pages with10000-row pages (two per regular session,one early-close page);
this is a capacity estimate, not a guarantee about provider page sizes or rate limits.
Rate limits, entitlements, licensing and dollar costs are UNVERIFIED. Confirm current
provider documentation/account terms and approve a request/cost ceiling before any
network preflight. Respect429/Retry-After and stop on unexpected failure; never broaden
scope, retry forever or change feed/adjustments automatically.

Preserve every raw observation, invalid record, source response, page/token identity,
request/capture/receipt timestamp, dataset/run/manifest and artifact checksum. Failed or
partial runs retain explicit failure status; immutable completed runs are never replaced.
A backfill/retry requiring reacquisition uses a new identity. Preserve old receipts and
revision references; newest capture does not establish provider revision ordering.
Conflicting snapshots stay unresolved unless an explicit comparable correction relation
exists. An original/root label is local to that declared chain; it does not prove the
provider's first publication. Unordered backfill snapshots cannot be ordered by receipt. Raw corporate-action policy is unchanged: identify affected data without silently
adjusting. Different adjustments require a separately approved dataset/experiment.

As an explicitly unmeasured storage assumption,0.5-2KiB per candidate raw bar gives
about0.34-1.37GiB for720000slots;3x total raw-and-working-copy budgeting gives roughly
1.03-4.12GiB. Actual absence, response overhead, compression, revisions and replication
change this. Measure a separately authorized bounded calibration before budgeting a
campaign; no USD price or compressed-size guarantee is invented. Per-session publication
and reviewed grouping must respect existing snapshot/reference limits. Multi-source ML
assembly and any larger-scale clock engine require later design; this proposal does not
remove reader bounds or allocate real dataset/run identities.

## Draft preregistered experiment

Objective: individual-stock future RV forecasting at H={5,15,30,60}. Primary proposed
comparison is paired MAE of intraday HAR-type versus persistence; training mean is an
additional baseline, RMSE secondary. Hypotheses and interpretation concern forecast
loss only, not causal contagion, sector emergence, trading profit or market-wide risk.
No complex model, real threshold calibration or actual training is implemented here.

Proposed chronological partitions:

| Partition | Sessions | Dates inclusive | Session minutes |
| --- | ---: | --- | ---: |
| Train |33|2026-09-01..2026-10-16|12870|
| Validation |10|2026-10-19..2026-10-30|3900|
| Untouched test |19|2026-11-02..2026-11-27|7230|

The known Sep14 pilot lies in development/train, never in the proposed final holdout.
These dates are an initial engineering study horizon, NOT an approved or sufficient
scientific sample. They intentionally cover an autumn DST boundary and early close;
no observed volatility regime coverage is asserted. Select policy, acquisition scope,
hypotheses, exclusions, hyperparameters and uncertainty methods before inspecting the
holdout. Freeze a canonical protocol/source/input/evidence fingerprint and obtain an
independently owned preregistration/timestamp and review; Git SHA alone is not proof of
scientific registration or reviewer independence. Current config remains a draft.

Expanding folds operate only within the development period beforeNov2, with fixed
training start, increasing training cutoffs and nonoverlapping evaluation periods. The
final November holdout is not used for repeated selection. Fit all normalization,
quantiles and parameters on training only. Keep current complete-window financial
eligibility, unknown availability blockers and all exclusions/missingness. Apply purge
by actual target_end relative to the next partition, not nominal feature-bar time.
Use the proposed sixty-minute embargo as a lower bound for the sixty-return feature
window, then re-derive its sufficiency for the selected delayed/stale clock and target
origin. Additional lag/compute/uncertainty or revision assumptions may require more;
never reuse v1 sufficiency blindly. For an intraday cutoff b, a sixty-return window
ending at F can reach backward by59min plus staleness plus the fractional D-to-nominal
offset. With maximum staleness S minutes and delta<1min, the first endpoint is at
least D-delta-S-59min. If D>=b+E and E>=60+S minutes, that endpoint is strictly after b.
Thus60+S is a sufficient no-shared-return bound for these exact prototype windows. Purging still uses the true target endpoint, including
B's extra minute. This is a temporal bound, not proof of statistical independence.
The proposed embargo_minutes=60 field is an unapproved floor, not permission to apply
v1 splitting to new candidates. The present proposed partitions are whole sessions,
and feature resets prevent a prior session's returns being carried across that boundary.
Preserve session separation and explicit exclusions.

## Sample adequacy and uncertainty

Two training sessions/twenty rows remain engineering guards only. The2.88million
H-expanded planning slots are not independent samples and are not all eligible.
Horizon-specific targets overlap; the four horizons duplicate predictor histories and
stock returns are cross-dependent. No universal sufficient session count is asserted.

Before holdout unblinding, assess usable complete/available windows, effective information,
coverage across independently defined calendar/regime strata, training-only learning
curves and stability across chronological folds. Choose a prospective precision/power
criterion and justify any extension with a new approved proposal. Never choose dates
because their test scores look favorable or claim this quarter contains crisis regimes.

Proposed inference reports paired loss differences perH/symbol and pooled summaries,
with whole-session block resampling of all symbols together and multi-session block
sensitivity. Select block/truncation rules using training only and preregister them;
H-minute nonoverlapping-origin subsamples provide a dependence sensitivity check, not
proof of independence. Report confidence intervals and effective-sample assumptions,
not iid standard errors over overlapping minute rows. Predeclare multiplicity handling
for multiple horizons/metrics before reading final results. No uncertainty estimator or
empirical result is claimed implemented by this protocol milestone.

Use fixed expected populations and disclose every attrition stage: outside request scope,
provider absence, canonical ambiguity, unavailable historical evidence, warm-up, session
end, missing labels and model-unavailable/negative forecasts. Paired model comparisons
must use a preregistered common eligible inventory and report lost coverage; do not pick
favorable samples or hide failed fits. Every final score binds source, clocks, evidence,
model, split and label snapshot. No silent imputation or survivor-only denominator.

The final holdout is evaluated once after development decisions are frozen. Corrections
or reruns for defects must be logged, versioned and reviewed; reused holdout data is no
longer untouched. A new untouched holdout, if needed, requires a separately approved
protocol. No holdout-access ledger or production enforcement service exists here.

## Approval checklist before any real campaign

ADR022 is accepted for bounded contracts only. Before a real campaign approve
wider versioned declared membership; listing/entity/calendar evidence;
provider rights, costs and exact bounded requests; corporate-action and revision policy;
original availability evidence and independent verifier; empirically justified decision
clock/materialization/uncertainty bounds; study adequacy and frozen split/selection/
holdout protocol. Historical REST backfills cannot reconstruct missing original client
receipt logs. Either obtain genuine archived process evidence or separately design a
clearly counterfactual/simulated availability study. Neither current prototype nor a
provider publication claim can turn assumed latency into strict historical evidence.

Do not begin acquisition, real training, authoritative ML publication or Milestone17.
Policy C requires explicit source-bound `bar_evidence` minute-bar confirmations.
It selects the latest raw bar confirmed by the decision, not the latest available
derived return. A late preceding close may block two adjacent returns while the
latest raw bar is already known: that incomplete window stays ineligible rather
than falling back to an easier older window. Missing raw confirmation fails closed.
Raw confirmation inventory fingerprints bind candidate identity; physical evidence
order cannot change selection. These are synthetic claims, not a production verifier.


## Independent review and scientific acceptance boundary

The review closes raw/derived revision-validation and materialization gaps described
in ADR022. `evidence_inventory` and `select_evidence` are shared by ReturnVintage and
raw policy-C confirmation. A latest known raw event with an ambiguous chain remains
ineligible; no older complete window is substituted. Materialization waits for the
maximum conservative availability of every selected return, raw confirmation and
required revision ancestor, plus explicit computation. An individual child's receipt
is not proof that its full chain was resolvable then. Supporting raw-value references
still require a future independent verifier; no production trust is introduced.

Staleness is t-F, not D-F; the latter additionally includes delta. This explicit
convention is the S used in the 60+S no-shared-return bound. The bound was checked
for every integer S=0..60 and delta=0..59 seconds. Sharing an already-known boundary
close is not future leakage, and disjoint return intervals do not prove independence.

The proposed quarter includes calendar diversity, not demonstrated volatility-regime
diversity or statistical adequacy. Before acquisition, justify prospective precision,
usable coverage and dependence with development-only stability/power analysis. If
insufficient, propose a new versioned horizon and scope before accessing a holdout;
never choose dates or stop collection because test scores look favorable.

For each H define the proposed paired loss contrast on a prespecified common eligible
inventory: Delta_H = MAE(HAR-type) - MAE(persistence); superiority is Delta_H<0.
Mean is an additional baseline and RMSE secondary. Prespecify pooled row weighting
and per-symbol/session coverage, missing predictions and common-inventory attrition;
no favorable survivor-only score may stand for all thirty research symbols.

A concrete development-fold proposal (not execution approval) is:

| Fold | Training dates inclusive | Evaluation dates inclusive |
| --- | --- | --- |
| 1 | 2026-09-01..2026-09-18 | 2026-09-21..2026-10-02 |
| 2 | 2026-09-01..2026-10-02 | 2026-10-05..2026-10-16 |
| 3 | 2026-09-01..2026-10-16 | 2026-10-19..2026-10-30 |

Each fold fits its own transformations using training only, purges actual label ends,
resets histories per session and retains the stated availability gates. Freeze model
selection after development; no implicit refit using validation or final-test data.
Any approved refit needs an explicit new training cutoff and updated fit lineage.
Final holdout remains 2026-11-02..2026-11-27 and must be accessed only once after
independent review and frozen choices. This task did not inspect its financial data.

Whole-session, all-symbol joint resampling and multi-session sensitivity are proposed
requirements, not implemented inference or a guarantee of valid confidence coverage.
Before holdout access, independently justify and freeze block length, resampling/null
method, uncertainty target and multiplicity family across four H and comparisons.
No p-value, empirical power, regime coverage or forecast accuracy is claimed here.
Preregistration custody, exact inferential choices and one-use holdout enforcement
are unresolved approval requirements, not permissions supplied by ADR acceptance.

Historical acquisition review confirms existing [start,end) project requests map to
an inclusive provider end one microsecond earlier; retry attempts include the first
HTTP attempt, and a page-limit failure cannot be terminal success. Raw successful
responses and invalid observations are preserved before parsing; non-success bodies
are deliberately not echoed as scientific evidence. Present request manifests cannot
reconstruct original provider/client availability, per-attempt receipt histories or
correction finality. Future contemporaneous evidence needs its own reviewed capture
contract; no ingestion or Bronze schema is rebuilt by this review.
