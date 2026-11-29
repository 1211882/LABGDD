# ADR 021: Individual volatility ML foundation

- Status: Accepted
- Date: 2026-11-29
- Depends on: accepted financial/authority contracts and ADRs 014-020

## Objective and scope

Provide read-only individual-stock feature/target candidates, chronological splitting,
synthetic baseline fitting and offline evaluation. No acquisition, real ML dataset
publication, scientific performance claim, model registry or production deployment.
The six project sectors/30 research symbols and frozen financial evidence are unchanged.
Sector metrics are not inputs: the five-symbol pilot has no eligible complete sector.

## Target and feature definitions

For an origin t at a scheduled one-minute bar close and H in {5,15,30,60}, the target
is sqrt(sum(r_u^2)) over return endpoints t+1min,...,t+Hmin, the interval (t,t+H].
It requires H+1 adjacent same-session closes including C_t. No demeaning, percent
conversion, annualization, filling or overnight linkage. target_start names the FIRST
included return endpoint t+1min; target_end is t+Hmin. This is a separately versioned
`ml-forward-realized-volatility-v1` sampling contract using measurement2.0.0's RV
formula; it does not redefine Gold fixed-window anchors or rolling sample SD.

`ml-trailing-rv-features-v1` uses latest completed return r_t, trailing RV/RV2 at
5/15/30/60, trailing5 mean/sample SD, and known session fraction. Trailing RV is a
new ML feature identifier, not a relabeling of Gold rolling SD. Complete features
require 60 valid adjacent returns and 61 closes, earliest origin session_open+61min.
Metadata retains missing-return count/history completeness independently. Nominal
requested windows can extend outside the session on ineligible rows; their financial
values stay null and no calculation borrows another session's observations.

Volume is deferred: the accepted verified return projection does not expose validated
volume/availability evidence. Do not invent volume or modify frozen schemas for it.

## Point-in-time evidence

Return endpoints, capture times and availability times are distinct. Typed inputs
reject known capture/availability before return end or availability before capture.
Every feature return must have explicitly known available_at<=origin. Partial or
unknown availability cannot produce a certified feature_available_at; all financial
features are null with an explicit reason when incomplete or unavailable. No imputation.
Target financial eligibility and label availability are separate. A complete future
RV may be retrospectively known while target_available_at remains unknown; it cannot
enter fitting/evaluation until independently known available by that partition's cutoff.

Approved Gold snapshots have no per-return historical availability proof. The real
file-owning API hardcodes unavailable evidence, never event_time or snapshot creation
as original historical knowledge. It exposes aligned mathematical candidates with
PIT features blocked. Future revision/capture/availability evidence needs separate
review; snapshot finality and historical listing/sector membership remain unproven.

## Versioned rows and lineage

`ml-volatility-dataset-v1` has exact Gold dataset/UUID/manifest, registry SHA, input
processing/configuration hashes, research/expected-plan/calendar provenance, executing
ML package hash, source evidence classification, symbol/session, UTC origin, horizon,
feature/target windows, values/nulls, eligibility, reasons and availability.
Authority kind (synthetic_fixture or approved_expected_gold) is separate from source
evidence classification (synthetic_fixture, unspecified, real_market_observations).
An approved snapshot does not invent an absent real-market classification.

Dataset ID hashes source lineage and complete fixed feature/target definitions.
`ml-sample-identity-v1` is SHA256 of pipe-separated version,dataset-ID,symbol,ISO
session,origin ISO UTC with six microseconds,horizon. Symbols prohibit separators.
Pure rows expose identity properties and a complete row fingerprint; native rows
materialize flat lineage/version/identity columns. Native transformations use no UDF
or financial-row collection. Duplicate/foreign/off-grid/type/null contradictions fail.
No authoritative ML storage writer, CLI or automatic newest-run selection exists.

## Approved integration and boundaries

Consume Expected-Series Gold v2's individual close returns through the existing
`project_approved_expected_gold` file-owning projection. Reuse its exact registry
selection, manifests/checksums, approved Silver lineage, regenerated research/XNYS grid,
physical schema and bounded byte-verified detached checkpoint. No Sector metrics are
computed. This avoids a second authority/calendar/financial validator. Legacy
Individual Gold v1 is not separately consumed: independent full expectations would
need a reviewed adapter; v2 already supplies individual returns and missing slots.

Generate every expected symbol/session origin independently of available observations;
left join returns and preserve absent/unrequested symbols. Native Spark trailing/future
windows partition by symbol/session and order exact minute grids. Validate nonfinite
outputs, eagerly checkpoint ML candidates, then re-resolve Gold/Silver and recheck
registry/research/code before return. Returned frames have no lazy original-file reads.
Keep the existing 256MiB verified-return snapshot limit; larger scale needs review.
PIT validity is not authenticated by arbitrary caller-built data classes. Public frame
and scalar builders are synthetic-only; approved labels come only from the file owner.

## Chronology and preprocessing

`ml-chronological-purged-split-v1` explicitly fixes train_start, train_end,
validation_end,test_end and embargo minutes (default60). Origins use half-open
partitions; validation/test begin after the preceding boundary plus embargo. Purge
any label endpoint beyond its own partition cutoff. Every excluded sample ID/reason
is retained. Unavailable rows remain represented; no random mixing or time compression.
Prior training observations in later lag features are legitimate history, not future
leakage. Labels cannot overlap later prediction intervals. Fitting additionally requires
label availability<=train cutoff. All normalization/thresholds use selected train only.

Require at least two independent eligible training sessions, one validation session
and one holdout session, and at least20 fit rows; these are engineering guards, NOT
proof of statistical adequacy. Any session appearing in multiple partitions prevents
an eligible experiment. One-session pilot returns an insufficient state, never accuracy.
Expanding folds share a training start, grow their endpoint and have nonoverlapping
holdouts; prior evaluated periods can enter later training only after their time has
passed. Final scientific selection/one-use holdout governance remains future work.

## Baselines and evaluation

`ml-intraday-baselines-v1`: persistence uses the latest eligible same-H trailing RV;
training-mean uses train labels only; intraday HAR-type OLS uses trailing RV5/15/30/60
and intercept. This is not conventional daily/weekly/monthly HAR-RV. Models are
per horizon, pooled over supplied individual-symbol rows, never sector aggregates.
HAR columns are standardized on train only and fit with twice-reorthogonalized QR;
rank tolerance1e-12*sqrt(n) applies to standardized design columns, not a financial
zero-variance definition. Rank-deficient/insufficient fits return explicit reasons.
Negative/nonfinite OLS forecasts remain unavailable; no silent clipping to zero.
No sklearn/NumPy ML dependency or stochastic fitting is needed. Real fitting is
explicitly prohibited here even if additional real data later appears.

`ml-regression-evaluation-v1` binds dataset/split/model/horizon, exact sample inventory,
origin and target version/end, counts eligible forecasts, missing targets, unavailable
labels and missing forecasts, and calculates MAE/RMSE deterministically. Mismatched
keys/definitions or non-null forecasts for unavailable models/features/session targets
fail. Synthetic evaluation is labeled synthetic, never real predictive evidence.

`ml-train-quantile-regimes-v1` defines LOW below train q1/3, NORMAL within inclusive
q1/3..q2/3, HIGH above train q2/3, linear-interpolated train-only quantiles per horizon.
These are methodological choices, not fixed scientific volatility boundaries. Constant
labels may collapse classes. Macro F1, balanced accuracy/confusion matrices and actual
classification-model comparison remain future reviewed contracts.

## Compatibility and limits

Preserve accepted ADRs014-020, measurement2.0.0, Gold/Sector schemas, source identities,
UTC/XNYS, population/null/reason rules and abs1e-12/rel1e-10 parity. No approved registry,
Sector authorization/staging, Bronze/Silver/Gold artifact or research mapping changes.
All fitting tests use synthetic data. The real pilot validates projection only; one
session/five stocks, unverified historical classification, venue-specific IEX and
unproven correction finality cannot support forecasting performance or sector claims.
New historical acquisition, availability evidence, split/hyperparameter/holdout protocol,
independent scientific review and ML dataset/model publication need separate approval.
ADR021 acceptance is limited to this foundation. Do not begin another milestone automatically.


## Independent review contract (2026-11-29)

The review reproduced ten previously accepted malformed states before correction:
evaluation of a model fitted after prediction origins; independently changed split
sufficiency; float-horizon/invalid-identity/wrong-end/blank-reason forecasts;
nonfinite/reversed/negative regime boundaries; and feature availability before the
latest feature event. Evaluation now enforces the same fit-time boundary as prediction.
Split records reconstruct their definition, identities, partition intervals and
session sufficiency; partition fingerprints include dataset and temporal bounds.
Forecast and regime constructors enforce supported types, identities, exact target
endpoints, finite values and coherent reasons. ML rows validate session/symbol and
availability chronology. These are structural integrity checks, not authenticated
producer evidence or a sandbox against malicious in-process code.

For a partition cutoff b, retained training labels end no later than b. Default
embargo puts the next origin v at or after b+60min. Its sixty trailing return endpoints
begin at v-59min >= b+1min, so they do not overlap retained training target returns.
The first feature price can equal the historical boundary close C_b; sharing that
already-known close is not future leakage. H<=60 and the exact one-minute/session-local
contract make this reasoning applicable here. A shorter embargo can preserve causal
ordering while increasing overlap/dependence; it does not establish an independent
experiment. Any session shared across partitions blocks sufficiency. This default
is not universal for future feature lengths, overnight inputs, correction policies
or selection strategies. Reassess it when those contracts change.

Independent checks use positive close paths to derive adjacent log returns and all
twelve features, first eligible origin open+61min, last valid label at close-H,
and the following ineligible label. Analytical regression fixtures independently
verify the standardized intercept/coefficient transformation and forecasts at all H.
Those deliberately constructed responses test the solver, not a market process.
Native review varies both physical order and shuffle counts, changes future values
without changing past features, and simulates implementation/registry replacement
after materialization without altering frozen files. Missing or malformed selected
source evidence fails; genuinely absent optional pilot evidence may skip only in tests.

Dataset sufficiency has distinct levels: mathematical history completeness; known
historical availability; eligible supervised rows with labels available by fit cutoff;
engineering session/row minimums; and an independently designed scientific experiment.
The current pilot reaches only retrospective contract validation. Before meaningful
model comparison, obtain separately authorized multi-session evidence spanning
preregistered training, validation and untouched holdout periods, with calendar/regime
coverage justified by prospective stability/power analysis rather than an invented
universal session count. Attest original observation/revision identity, capture and
availability chronology, snapshot cutoffs and corrections independently. Freeze model
selection, preprocessing, sample exclusions and one-use holdout governance before
looking at holdout results. Twenty rows/two training sessions are never statistical
approval. Existing retrospective Gold cannot retroactively prove these attestations.

Acceptance covers the bounded individual ML foundation
and synthetic validation only. It does not establish real predictive accuracy,
authorize acquisition, accept historical availability claims, approve an ML publication,
change Sector staging/authorization, or start Milestone 16.


At an exact bar-close prediction origin, the latest completed return r_t is usable
only if independently known available at that instant. Any positive delivery latency
makes the current full feature vector ineligible; more historical sessions alone
do not repair that. A future real experiment may need a separately reviewed,
versioned delayed decision clock or strictly lagged feature policy, with corresponding
target alignment. Do not backdate availability, drop the causal guard or reinterpret
this accepted mathematical origin silently. Acceptance covers a strict reference contract while real execution remains blocked
by this evidence/latency requirement.


Numerical review also reproduced RMSE overflow for constant finite errors 1e155 and
underflow to zero for errors 1e-200. Evaluation now scales errors by their maximum
absolute value before averaging/squaring, then restores scale. This is algebraically
identical MAE/RMSE, with exact zero handled separately; no financial epsilon, clipping,
imputation or estimand change. All-horizon numerical regression cases protect both
magnitudes. The earlier full test run was deliberately interrupted after discovering
this defect; approval requires the complete suite against the corrected source.


## Final acceptance evidence

Accepted after independent review on 2026-11-29: final exact-source offline Linux
suite passed 845 tests, zero skips, nine pinned PySpark toJSON warnings in 1888.83s.
Final focused ML units passed 100 tests in 73.24s. The final full run includes all
sixteen native ML tests; preliminary native review passed sixteen in 125.39s.
Formatting/lint, strict mypy 110, dependencies, build, isolated clean wheel and security
gates passed. The interrupted pre-numerical-fix run is superseded, never a pass.
Executing source SHA256: 8b02fe43d847d92c43fa3e6ac9166421bb2e529b2f8550a972fbf3835caf58a0.
The real pilot independently reproduced 46800 candidates, 3960 mathematical histories,
5117 financial targets and zero PIT features. No real model fitting or accuracy claim.

All twelve features are dimensionless: returns/mean are log returns, RV/sample SD
are log-return volatility, RV^2 is summed squared log returns, and session fraction
is a unitless time fraction. Trailing RV^2 is a sum, not divided by its horizon.
Acceptance approves the bounded contracts, causal guards and synthetic baselines;
it does not approve real data availability, statistical adequacy, a real ML dataset,
forecasting performance, acquisition, deployment or Milestone 16.
