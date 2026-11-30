# ADR 024: Guarded historical acquisition pilot execution

- Status: Proposed
- Date: 2026-11-30
- Depends on: accepted ADRs 014-023; financial measurement 2.0.0

## Scope and authorization

Implement a runtime-bounded internal executor exercised only with synthetic transports.
`ml.acquisition_pilot.execute_production` unconditionally raises PermissionError before
credential access, network or output creation, regardless of supplied approval claims.
No execution CLI, environment bypass, production provider adapter or approval token exists.
The private `_execute_synthetic` seam is trusted test code, always marks synthetic_fixture,
and cannot establish real observations, independent authentication or publication authority.
Python private functions are not a sandbox against malicious in-process code.

## Exact scope

PilotPlan reuses the accepted full AcquisitionPlan without extending or approving it.
PilotSelection requires one/two explicit non-holdout sessions and one to five original symbols.
Every PilotRequest derives exact calendar UTC bounds, raw IEX1Min/limit10000/asc/asof,
page/retry/timeout settings from the accepted parent request. Pilot/request identities
bind parent plan, selection and parameters. Membership remains proposed/unverified.

Proposed infrastructure pilot:2026-09-15 and2026-10-30;AAPL/MSFT;1560 scheduled slots,
two logical requests,max10pages/30attempts. These non-holdout dates avoid reacquiring
approved Sep14 evidence and exercise explicit separate sessions, not performance selection.
This is no execution permission or empirically justified sampling protocol. The original
62-session/30-symbol/720000-slot proposal and all approved references remain unchanged.

## Runtime boundaries

RuntimeLimits defaults:2logicalrequests,30attempts,10pages,32MiB admitted response bytes,
128MiB cumulative bytes written,16MiB individual responses,1200seconds,64KiB diagnostic
reserve and64MiB free-space margin. All fields require positive signed-int64 values;
request/page/attempt caps also retain the bounded pilot maximum. Exact limits enter identity.

_Budget checks cancellation and finite nondecreasing monotonic time before dispatch,
reads, retries and ordinary writes. Request timeouts are capped by remaining duration.
Cooperative streaming reads receive the remaining byte allowance; oversized/malformed
reader results fail explicitly. Every admitted chunk is captured before the next clock
check. Response, global receive, attempt, page and request exhaustion stop further dispatch.
Free disk is checked before execution and writes. Cumulative write calls are limited,
including metadata and temporary bytes; this is not filesystem-block accounting.

Deadlines stop admission/retries and prevent successful terminal visibility after the
final check. Bounded forensic capture/diagnostics may continue after cancellation/deadline.
Synchronous foreign callbacks and filesystem calls cannot be forcibly preempted by Python:
the future trusted provider must implement cooperative cancellation, bounded reads and
timeouts. No hard wall-clock termination guarantee or production network validation exists.
The public production boundary remains denied until that adapter and authorization are reviewed.

## Immutable capture and compatibility

Reuse HistoricalRequest, AlpacaREST retry/status/Retry-After logic, parse_page,
normalize_observation, observation_id, XNYS and BronzeAcquisition schemas. Minimal optional
storage_factory/_open/finished_at hooks preserve original default acquisition behavior.
No duplicated parser, Parquet schema, calendar or financial formula is introduced.
The read-only manifest interface is structural to support explicit subset requests;
the accepted full planner still requires all thirty symbols.

Bronze v1 has no exact per-attempt stream/commit evidence. Preserve it unchanged and
add the companion `ml-acquisition-execution-evidence-v1` envelope under an exclusive
execution=<UUID> tree. Each request receives UUID5(execution UUID,request identity).
Body/attempt receipts retain request/page/attempt identity, exact parameters, allowed
provider metadata, HTTP status, partial/complete bytes/SHA, receive and payload commit
UTC times, parsing/error state and source lineage. Per-file fsync receipts and the
terminal inventory retain exact paths/sizes/SHA. Original backfill availability is unknown.

Streams write exclusive pending files, flush/fsync and publish using an exclusive local
hard link, then remove the temporary alias. Existing artifacts are never replaced.
Same-filesystem visibility is atomic; directory/power-loss durability, object-store and
distributed transactions are not claimed. Pending files remain diagnosable on failure.
Normal data writes leave64KiB for terminal diagnostics; exhausted/full disks can prevent
that terminal receipt too, leaving the initial/pending evidence and a partial result.

## Failure and recovery

Control connection/timeout, malformed/truncated payload, HTTP errors, retry exhaustion,
repeated bodies/tokens, disk/write errors, quota/cancellation/deadline and source mismatch.
Capture failed and retryable response evidence before handing status to existing retry
logic. Duplicate successful pages cannot enter the v1 publication twice. No source error
text, credential headers or arbitrary exception message is persisted. Provider metadata
uses a deliberate Date/Content-Type/Retry-After/X-Request-ID allowlist.

No terminal manifest means interrupted/uncommitted. Partial is not complete. A complete
synthetic capture is still pending and unauthoritative. Reusing execution UUID fails
exclusively; recovery/reacquisition requires a new UUID and separate future approval.
No destructive resume, overwritten evidence or automatic supersession is implemented.

## Independent inspection and scientific use

inspect_execution binds exact pilot/source/limits/UUID and immutable inventory, checks
receipts and runtime accounting and delegates completed Bronze physical/raw checks to
inspect_completed_manifest. The envelope adds evidence, never authority. Hashes and
coherent synthetic fixtures cannot establish provider authenticity. Local ownership /
write isolation remain trusted; rechecks are not a privileged-writer transaction.

Historical retrieval records capture now, not original receipt at the prediction time.
ADR022 A/B/C, temporal/financial contracts, missingness and all horizons remain unchanged.
No real training, holdout inspection, imputation or new Sector execution permission.

Post-acquisition: independently inspect Bronze and coverage; review data quality; approve
new immutable Bronze/Silver/Gold via existing explicit registries; validate complete ML
features/targets; review a versioned counterfactual clock and assumptions; independently
register development protocol/untouched holdout; evaluate development baselines only;
consider advanced models afterward. Prospective observed PIT requires separate real
capture/availability attestations. This milestone does not implement that sequence.

## Outstanding approvals

The deterministic checklist always blocks exact inventory, entitlement/licensing, costs,
runtime limits, research use, membership status, output location, immutable policy,
availability limitations, correction/reacquisition, responsible operator and explicit
execution authorization. No self-declared approved field or successful test resolves them.
ADR024 stays Proposed. No real request, publication, registry activation or Milestone19.

Independent synthetic adversaries additionally require no dispatch after exact quota
exhaustion and no cross-attempt/commit clock reversal. Actual transport-open dispatches
are recorded separately from conservative admitted attempt slots. Configuration hashes
are checked after load and before completion. A changed configuration or resealed
sequential chronology contradiction fails closed; this still does not authenticate clocks.
