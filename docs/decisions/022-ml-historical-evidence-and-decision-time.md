# ADR 022: Historical ML evidence and decision-time protocols

- Status: Accepted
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

ADR022 acceptance covers bounded contracts only.
Before real acquisition approve membership scope, provider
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


## Independent scientific review contract (2026-11-30)

Review reproduced seven baseline rejection failures and two additional revision-closure
causal failures. Raw confirmations had bypassed revision-graph validation, raw receipt
was omitted from computation timing, and candidate records could accept non-UTC
representations or malformed optional timestamps on ineligible rows. Corrections share
one raw/derived graph boundary: exact duplicate IDs are idempotent, contradictory IDs,
cycles, dangling parents and changes of source/manifest/provider/feed/kind are rejected.
Unique fully known terminals are selected as of D; same-time explicit chains remain
ordered by their edges, never by arrival. Multiple roots/forks remain unresolved.

Policy C first identifies the most recent raw event with known receipt by D. It must
resolve that event's chain uniquely; ambiguity or an unknown parent blocks this slot
rather than selecting an easier older event. Full sixty-return history remains a
separate requirement. Staleness S is measured from nominal t to F; age at D is t-F+delta.
Raw confirmation itself and every selected return's supporting revision ancestors enter
materialization: maximum conservative closure availability plus explicit computation.
A child received before its parent cannot imply earlier verifiable materialization.
Label availability uses the same closure rule and a separately identified snapshot.
These are internally consistent synthetic claims, not authenticated raw-receipt evidence.

Independent positive-price paths derive log returns, all twelve predictors and each
forward RV without calling production arithmetic as the sole oracle. Native tests map
A/B/C feature/target endpoints to the existing accepted native finance engine and vary
partition count and physical order. No production native new-clock engine is added.
UTC validation applies to every supplied candidate clock, even on ineligible rows.

Calendar/request/storage review independently regenerates 62 XNYS sessions, 720000
nominal symbol-minutes, 123 nominal full-page requests and the maximum 930 HTTP
attempts. The byte budget is an unmeasured assumption, not provider pricing. Existing
membership covers only 30/1860 pairs; the remaining 1830 are not approved. No evidence
establishes empirical regime coverage or scientific adequacy for the proposed quarter.
A horizon extension, if justified prospectively, needs new dates, membership and approval;
never select an extension because holdout results were favorable.

Acceptance follows passed final independent gates and covers the evidence/clock
contracts, read-only audit and methodological requirements. The study configuration
stays proposed_not_authorized. Actual availability verification, empirical latency,
request scope/costs, sampling adequacy, exact inferential/block/multiplicity choices,
independent preregistration and holdout custody still need approval. A hashed draft is
not an externally registered experiment. No acquisition, real fitting, authoritative ML
publication, Sector authorization or Milestone17 follows from accepting this ADR.


On ineligible policy-C rows, feature_event_end may retain the attempted latest-known
raw endpoint while ambiguous_or_unconfirmed_raw_bar marks its unresolved chain.
That diagnostic endpoint does not claim a confirmed financial feature. Primary
feature reasons retain scope/session/decision/staleness precedence, followed by raw
ambiguity, insufficient history, incomplete/unverified history and materialization.


## Final acceptance evidence (2026-11-30)

Accepted for the bounded evidence/clock contracts, read-only diagnostics and scientific
requirements after independent review. Final exact-source offline Linux pytest passed
942tests, zero skips, nine existing PySpark toJSON warnings in2188.15s (36m28s).
Focused scalar review193passed157.66s; dedicated native review4passed87.49s with zero
skips. Full testing includes all20native ML cases and all prior Gold/Silver/Sector /
measurement regressions. Ruff, strict mypy118files, dependency consistency, build,
isolated clean-wheel, security245files and exact118-Python-file source/index/test/build/
wheel parity passed. SourceSHA256:
f12b082e1d359d9548f55aeefbc8de5a5460302239d493b4cf1d9c995f8219ce.

Both inherited implementation/documentation GitHub runs completed successfully on
Ubuntu and Windows, independently queried. The approved pilot audit again found
46800candidates,3960mathematical histories,5117financial targets and zeroPIT features.
All nine newly reproduced failure cases are corrected. No original availability,
statistical adequacy, empirical latency, real accuracy, acquisition, model fitting,
publication or Milestone17 permission is granted. The date range, proposed folds,
cohort extension and concrete inferential/holdout policy require separate approval.
