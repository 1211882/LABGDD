# ADR 023: Offline historical acquisition readiness

- Status: Accepted
- Date: 2026-11-30
- Depends on: accepted ADRs 014-022; measurement specification 2.0.0

## Scope

Provide practical dry-run planning, proposed expanded research membership, bounded
resource estimates, page/manifest diagnostics and simulated lifecycle validation.
No authenticated request, acquisition, production write, registry activation, real
training, holdout inspection or Milestone18 is authorized. Acceptance is limited to
the offline contracts; all actual execution and scientific approvals remain separate.

## Reuse and interfaces

`ml.acquisition_plan.build_acquisition_plan` reuses load_study_proposal, pinned XNYS,
existing ResearchMembership/ResearchUniverse/expected-series generation and
HistoricalRequest. The separate scope candidate covers all thirty unchanged symbols
for the proposed interval; original September14 reference stays byte-identical.
Entity references are unresolved symbol labels, not invented historical entity IDs.
All listing/entity/classification statuses remain unverified and candidate status
is proposed_not_approved. Pure reference objects confer no publication authority.

`python -m labgdd.runners.acquisition_plan --dry-run` prints the complete approval
package. No execute mode, credential loading, HTTP transport or writer exists here.
Per-session requests have exact symbols, raw IEX1Min, asof date, start-inclusive /
end-exclusive UTC bounds, provider-inclusive end one microsecond earlier, limit10000,
sortasc, retry/page/timeout caps and deterministic identities. Planned logical dataset
names are stable; acquisition UUIDs remain unallocated until separate authorization.
A request ID binds complete parameters, source-bound study, calendar and scope hashes.

The full checked-in proposed approval package is a reproducible planning document,
not a market-data artifact, registered experiment, completed run or execution token.
Its fingerprints bind exact configuration/source bytes, never truth or approval.

## Resources

Baseline62sessions,720000nominal slots:62logicalrequests,123nominal full-grid pages,
310maxpages,930HTTPattempts including initial attempts,15s socket timeout, at most30s
retry sleeps. Sum of timeout allowances13950s and max retry sleep18600s are not a
wall-clock SLA: the existing socket timeout is not a total-response deadline.

Raw per-slot assumptions512..2048bytes imply368640000..1474560000bytes;
threefold nominal raw/working estimate4423680000bytes. Separately,310successful-page
payloads capped by the existing16MiB reader imply5200936960bytes; threefold capture /
working allowance15602810880bytes. These are assumptions, not universal Parquet /
compression/JSON-expansion bounds. Separate configurable ceilings fail planning
closed; defaults5GiB nominal,6GiB retained-response budget and16GiB capture/working.
No disk capacity is reserved or physical write limit enforced by a dry-run. Future
execution must review capacity/permissions and actively enforce byte ceilings.

Keep native local[2], session-bounded processing, no driver financial collection and
existing snapshot/reference limits. Thirty reference rows per session fit current
bounds; combining all1860 into bounded publication APIs requires separate review.
Provider prices, rights, rate limits, entitlements, disk capacity and operational
permissions remain explicit blockers. No campaign reacquisition is automatically
budgeted: new acquisition attempts require a newly approved inventory/ceiling.

## Quality, lifecycle and recovery

`PageAudit` retains immutable successful response bytes/checksums and clocks, reuses
parse_page/normalize_observation/observation_id, validates bounded pagination and
counts missing requested slots, invalid/duplicate/conflicting/out-of-order records.
No raw observation is filled or replaced; conflict coverage counting is not financial
revision selection. Unknown historical availability stays unknown. Terminal empty
IEX responses may be complete snapshots with missing bars: no exchange-wide absence
or financial completeness is inferred. ML gates remain the accepted financial and
ADR022 interfaces, not a new parallel financial engine.

`inspect_completed_manifest` pins explicit UUID/dataset/request/manifest/calendar and
reuses the existing strict Bronze physical inventory/schema/checksum verifier. It
returns integrity evidence only, not approved authority. Existing resolvers continue
to own approval/supersession. Local ownership is trusted; these are point-in-time
checks, not signatures or transactions against privileged concurrent writers.

The read-only simulated trace follows planned -> running -> partial OR completed ->
validated -> publication_candidate. Running without a terminal event is interrupted.
Partial/interrupted attempts never resume in place: a new explicit UUID may reference
the old attempt. Completed/candidate evidence keeps one manifest pin and the exact
page-audit identity. Independently_approved cannot be asserted through this validator;
it always requires the existing external authority boundary. Simulated validated
states are not proof of a real producer, artifact inspection or organizational approval.
Snapshot completion and financial/PIT eligibility remain distinct.

## Availability and scientific protocol

Historical backfill records receipt now, not original receipt during the historical
prediction session. This inventory supports only a clearly labeled retrospective /
counterfactual study until genuine independent original evidence exists. Prospective
capture needs separately reviewed original observations, revision edges, calibrated
provider/client clocks, durable commits, feature materialization and decision logs,
with integrity/cutoff verification. It is not implemented or authorized here.

Preserve ADR022 A/B/C and H={5,15,30,60}; no assumed clock becomes observed availability.
The experiment TOML freezes a proposed primary paired DeltaMAE(HAR-persistence),
secondaryRMSE/trainingmean/coverage, exact dates/folds, train-only transformations,
actual-target-end purging and >=60+S clock-dependent embargo. Whole-session joint
resampling, multisession sensitivity and HolmFWER0.05 across four primary H are
proposals; block/null-method choices and prospective adequacy remain unresolved.
The holdout is intended one-use, not independently proven untouched: custody and
an access ledger are absent. Git hashes are not external scientific preregistration.
No sixty-two-session or overlapping-minute count establishes adequate statistical power.

## Approval boundaries

Approve expanded membership, exact scope/costs/provider terms, runtime storage and
failure budgets, historical applicability, original availability or an explicitly
counterfactual estimand, empirical clocks, adequacy/inference/selection and independent
holdout custody before execution. Current package has eleven blockers and permanent
execution_authorized=false. Keep accepted ADRs014-022 and all frozen financial
artifacts/registries unchanged. Do not begin Milestone18.


## Independent review correction contract (2026-11-30)

The resource DTO accepts only positive signed-int64 values; derived budget overflow
fails closed. Full resource ceilings enter canonical output/identity, so changing
operational decisions cannot leave the plan hash unchanged. Normal nominal/maximum
artifact counts are now explicit executable estimates, not only prose arithmetic.

PageAudit and manifest inspection require an explicit UTC inspected_at cutoff.
Receipt, persistence and trace events cannot follow it. This cutoff is supplied evidence,
not a trusted measured clock. A planned-only trace cannot contain existing page evidence.
A terminal page cannot be followed by another HTTP attempt. Pagination and existing
adapter HTTP/redirect/size/retry/storage errors remain controlled, representable partial
reasons. Partial/interrupted recovery still requires a new UUID and grants no approval.

The manifest inspector additionally binds exact planned retry policy, symbols, bounds,
regenerated complete calendar metadata, initial/terminal metadata and clock ordering.
Bounded physical response readback verifies page/schema/body SHA/token chain and terminal
completion. Original observation IDs and stored raw/validity/session rows are reconstructed
from captured bytes using existing parsing/domain contracts. Manifest counters must agree.
Recheck physical inventory and the pinned manifest after inspection. No financial formula,
frozen schema, existing resolver or authoritative dataset changes.

This inspection grants integrity evidence only. A coherent fabricated fixture remains
unauthenticated. Bronze v1 cannot reconstruct missing per-page retry/commit facts; no
synthetic clocks are inserted into original artifacts. Raw diagnostics may read bounded
source pages in Python; production Spark financial rows are not collected. Local ownership
and isolation are trusted; these checks are not signatures or a concurrent-writer transaction.

Verified final review identities:
- Source: 5ba0d5c9cc98682a0d5f6e52b822bcb624a85f76f7b49599a3e5075588572443.
- Plan: fe8f00b8d7129c55c2841bf3d9dbd7a3213a6f5554404c134bd21fc0b61ce7cb.
- Source-bound study: b5b8cceec67f5a2b8685d9dda4a52bec00d43a06451ae170d618566ffe8b62fa.
- Unchanged scope: f7c4f0b2fbfbab6bbcab157f8fc93f30aa6c6f606752f965aeec273bef0b8c40.
- Proposal JSON: 291c44b6e331f5e195eac42fc81dafe2ca9cf5833c7925043944b7508305c310.

The 15602810880-byte threefold capture/working assumption fits the 17179869184-byte
16GiB planning ceiling by1577058304bytes. This does not prove actual disk sufficiency,
compression/JSON amplification, memory usage, network capacity or runtime enforcement.
Provider limits/licensing/entitlements/costs remain unverified and block acquisition.
Present-day cohort selection can cause survivorship bias. Historical entity/listing /
sector truth is not established by complete declared membership. Session-block inference
requires justified dependence/exchangeability assumptions and valid primary p-values;
Holm does not repair data snooping or an undisclosed larger testing family. Empirical
clock, weighting/missingness estimand, block/null method, power and holdout custody remain
proposed. ADR acceptance covers offline contracts only.


## Final independent acceptance evidence

Accepted on 2026-11-30 for offline planning, evidence inspection and scientific protocol
contracts only. Final exact-source Linux suite:1019 passed, zero skips, nine existing
PySpark toJSON future-return-type warnings,2132.03s (35m32s), exit0. Network disabled;
frozen data/source read-only. Includes native Spark physical/manifest, financial parity,
ML availability/decision-time and prior authority/publication regressions. Focused final
review:169 passed, one Windows-only native skip,44.20s; native execution is established
by the complete Linux run, not that skip. Ruff, strict mypy123, dependencies, package,
clean wheel,258-file security and exact123-Python-file source/index/test/build/wheel
parity passed. Earlier interrupted run is superseded, never counted as passing.

Acceptance approves no expanded membership, provider entitlement, acquisition, historical
availability, empirical clock, statistical adequacy, holdout custody, real training,
scientific registration, dataset/model publication, registry activation or Milestone18.
The existing proposed study/scope/experiment configurations and all eleven acquisition
blockers remain unchanged. No authenticated Alpaca request was made.
