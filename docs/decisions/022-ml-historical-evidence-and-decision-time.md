# ADR 022: Historical ML evidence and decision-time protocols

- Status: Proposed
- Date: 2026-11-29
- Depends on: accepted ADRs 014-021, measurement specification 2.0.0

## Scope and current blocker

Define independently reviewable acquisition/study requirements, availability claims,
versioned decision clocks, bounded synthetic experiments and read-only pilot diagnostics.
No acquisition, real training, ML publication, Sector staging or new service is authorized.
Existing approved data and accepted ADRs remain unchanged.

The approved Sep14 pilot has 46800 ML rows,3960 complete-history rows,5117 financially
valid targets and zero PIT features. Existing Gold has no per-return proof of historical
availability. Its approved projection deliberately leaves capture/availability unknown.
A later historical REST receipt proves retrieval then, not the original prediction
process's receipt. Event timestamps and completed bars cannot supply missing knowledge.
More backfilled sessions alone cannot repair this scientific blocker.

## Eight clocks

Keep market event/bar-start time, bar interval close, provider publication, client
receipt, durable persistence/commit, feature materialization, prediction decision,
and target-label availability separate. Unknown clocks remain null. Provider clocks
need calibration and uncertainty bounds before comparison. Filesystem mtime, capture
order, snapshot completion and timestamps printed in the market payload do not prove
historical knowledge or provider revision finality.

The proposed durable-consumption model requires available_at no earlier than known
supporting receipt/commit/publication times. Synthetic feature materialization is
max(conservative supporting availability)+explicit compute delay. Conservative
availability adds the supplied uncertainty upper bound. This is a proposed policy,
not evidence of measured latency. No production latency default is assigned.

## Availability evidence and revision identity

`ml-availability-evidence-v1` binds immutable source dataset/run/manifest, symbol,
session, event start/close, observation identity/payload digest, provider/feed, raw
minute-bar versus derived adjacent-return kind, supporting observation IDs, original
versus revised state, explicit predecessor, evidence kind/reference/bytes digest,
claimed verification, distinct operational clocks, uncertainty and limitations.
Derived returns name both supporting close observations; their financial values are
bound to accepted MLReturn inputs. Those references are claims until independently
resolved against complete immutable bar/capture evidence. No raw value is invented.

Distinguish historically observed, independently attested, provider-reported,
simulated-latency and unknown availability. Current code has no production trust
adapter. A claimed_verified string or evidence SHA cannot authenticate a source,
clock, receipt or auditor. Every real PIT assessment remains false. The only positive
assessment domain is explicitly simulated_latency/synthetic_verified, which remains
synthetic even when the assumed timestamps are valid. No URI is fetched.

`ReturnVintage` binds each derived value and receipt/availability fields to its
claim. Exact duplicate IDs are idempotent; contradictory evidence under one ID fails.
Here original names the declared root of an observation chain, not proof that the
provider never revised that value. Unordered backfill snapshots remain unrelated
roots until a comparable correction relation is independently evidenced.
Revisions require explicit same-key/source predecessors, never capture ordering.
At each decision use the unique terminal of the fully known chain. Out-of-order
children wait for their predecessor. Forks remain ambiguous; no latest-receipt winner.
Future corrections cannot retroactively change earlier feature values. Labels bind
an explicit later snapshot and can change with a separately identified vintage.

## Three explicit clock contracts

`ml-decision-time-policy-v1` requires all latency/staleness parameters explicitly and
an assumption reference. The reference prototype bounds delay/compute to integer
0..59s and last-confirmed staleness to 0..60min; these are implementation bounds,
not empirical recommendations. Only synthetic lineage can enter the simulator.

Let t be a scheduled nominal bar close, D the decision, F the latest feature endpoint,
and a the target origin. All horizons H={5,15,30,60} use H complete future returns
on (a,a+H], endpoints a+1..a+H, with H+1 same-session closes.

| Policy | D | F | a | Consequence |
| --- | --- | --- | --- | --- |
| A bar_close | t | t | t | Exactly compatible with accepted v1 when knowledge is instantaneous; positive latency blocks latest-return features. |
| B delayed | t+explicit delta, 0<delta<60s | t, if confirmed | t+1min | Excludes the partially elapsed return; label end is t+(H+1)min. |
| C last_confirmed | t+explicit delta, 0<=delta<60s | latest known endpoint <=t within explicit staleness | ceil(D) on the session grid | Staleness is metadata; never move the target backward to the old feature bar. |

For any positive delay, lead from decision to label end is H minutes plus ceil(D)-D,
not exactly H wall-clock minutes. First included return interval starts at a>=D.
At a fractional decision, the current partially elapsed minute is not a future return.
No partial-bar interpolation is introduced. If labels cross session close, or decision
is after close, retain an ineligible row; never continue overnight. Policy C does not
choose the best complete window or skip an invalid confirmed observation: its full
sixty-return history must still pass. Unknown/missing/late data stays unavailable.

`ml-availability-aware-features-v1`, `ml-decision-aligned-forward-rv-v1` and
`ml-decision-time-candidates-v1` are separate from accepted v1 timing. Reuse the
same twelve-feature arithmetic and accepted slot/target builder. Original v1 deadline,
target anchors and model interface remain unchanged. New candidates are not MLRow
training inputs and cannot be passed off as old targets. Different clock policies
represent different tasks; do not rank their accuracy using mismatched target keys.

## Study/acquisition proposal and governance

See PHASE2_ML_HISTORICAL_EVIDENCE.md and the strict proposed configuration.
The 2026-09-01..2026-11-27 draft includes62 XNYS sessions,30 unchanged symbols,
720000 proposed symbol-minute slots and2.88million nominal H-expanded candidates.
Existing membership only covers Sep14:30 of1860 proposed symbol/session pairs.
A separately versioned, approved declared membership scope is mandatory; current
config/research_universe.toml is not extended and historical truth is not invented.

The study proposal binds definition/settings/research/code/calendar fingerprints,
exact partitions, population and session schedule. All acquisition, training and
publication properties remain false. It constructs no HTTP request or output UUID.
The plan does not prove statistical adequacy, establish a scientific preregistration,
verify independent reviewers or implement a holdout-consumption ledger.

## Compatibility, implementation and review limits

Pure modules ml.availability/ml.decision_time/ml.research_protocol own proposed
contracts and simulation. processing.ml_evidence reuses the approved ML file owner
and returns bounded aggregate reason counts. Only test code collects bounded fixture
finance rows. No new Spark financial engine, real decision-policy adapter, source
resolver, return calculation or calendar implementation is introduced. The synthetic
reference is bounded to10 symbol/session rows and10000 vintages. Source identities,
all clock fields, evidence inventory and policies bind deterministic candidate IDs.

Preserve v2.0.0 formulas and accepted Gold/ML contracts. No filling, annualization,
mean-log portfolio substitution, threshold calibration, sector features or real model
training. Unknown original availability, venue-specific IEX, unverified listing/entity/
sector classification, revision finality and selection/survivorship bias remain explicit.

Keep ADR022 Proposed. Before real acquisition approve membership scope, provider
rights/limits/costs, exact requests, calendar applicability, availability-verification
mechanism, empirical clock policy and the preregistered scientific/holdout protocol.
Historical backfill may support retrospective financial studies; it cannot manufacture
strict observed-client PIT experiments. A separately labeled counterfactual latency
study is not independently verified historical performance. Do not begin Milestone17.

For future intraday splitting, purge against the actual new target_end. A stale feature
endpoint F may precede nominal t by S minutes, so sixty-minute v1 embargo sufficiency
cannot be inherited blindly. With D>=b+E and delta<1min, its first return endpoint is
at least D-delta-S-59min; E>=60+S minutes makes that strictly after b. This gives a
sufficient no-shared-return bound for these exact prototype windows. This mathematical bound is not statistical independence. Current
whole-session partitions also reset all feature histories. The draft60-minute field
is an unapproved lower bound; no new-clock split adapter or training permission exists.

Policy C requires explicit source-bound `bar_evidence` minute-bar confirmations.
It selects the latest raw bar confirmed by the decision, not the latest available
derived return. A late preceding close may block two adjacent returns while the
latest raw bar is already known: that incomplete window stays ineligible rather
than falling back to an easier older window. Missing raw confirmation fails closed.
Raw confirmation inventory fingerprints bind candidate identity; physical evidence
order cannot change selection. These are synthetic claims, not a production verifier.
