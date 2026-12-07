# ADR 026: Trusted historical pilot execution integration

- Status: Accepted — architecture and offline integration only
- Date: 2026-12-06
- Independent final review: 2026-12-07
- Governing contracts: accepted ADRs 014–025; financial measurement 2.0.0.

## Decision

Separate operational intent, independent authorization, capture completion, inspection and
publication. Reuse the accepted planner, Alpaca streaming transport/REST retry owner,
budget/fetcher, immutable Bronze writer and inspectors. There is one shared capture engine;
production orchestration never invokes `_execute_synthetic`.

`acquisition_pilot.execute_production` resolves only code-owned deployment services through
`acquisition_production._entry`. `_deployment()` returns None unless an independent
administrator has provisioned protected Linux trust configuration and a privileged helper.
This task provisions none: public execution remains denied before interpreting caller
objects, accessing credentials, assigning UUIDs, creating outputs or opening transport.
No flag, environment value, arbitrary approval file, caller-supplied verifier or locally
constructed Authorization object enables it.
The private injected orchestration path is an offline integration seam, not a public trust
configuration mechanism. Python private APIs do not sandbox hostile in-process code.

## Exact binding

ExecutionIntent identifies owned configuration, proposed output, operator and a non-secret
approval reference. Existing planner/selection loading reconstructs exactly AAPL/MSFT on
2026-09-15 and 2026-10-30: two XNYS sessions, 1560 nominal slots, IEX/1Min/raw, session-date
asof, inclusive provider end, no Sep14 reference or November holdout. The binding includes
the pilot/parent/request identities, source fingerprint, seven configuration byte hashes,
calendar metadata, provider/feed/timeframe/adjustment, complete runtime limits, normalized
output path, operator, twelve approvals and new-authorization/new-UUID recovery policy.
Config/source/calendar/path identity is rechecked before credentials, each dispatch and
completion. Different source bytes require a new proposal and approval.

## Trust root and single use

Authority remains the interface. The minimal local deployment adapter uses an externally
reviewed canonical manifest with an OpenSSH detached signature, separately root-provisioned
allowed_signers, fixed namespace `labgdd-historical-pilot-v1`, source-bound root configuration
and a root-owned helper. The application cannot sign or provision trust. No real issuer,
key, signature, human approval or production trust material is supplied here. Self-written
files and matching hashes are insufficient. External signed files remain in protected
deployment storage, never capture metadata or Git; captures retain only an audit receipt.

The external authority must implement authenticated fresh verify and durable atomic consume
with revocation and single-use state. Verify rejects forged/foreign/expired approvals, checks
all required operational decisions, and allows a consumed grant only for its assigned
execution identity. Consume verifies actual freshness atomically, records use durably and
assigns a globally unique UUID. Client timestamps are not the authority's trust root.
The verifier must authenticate the execution principal independently and require that
principal to be the approved operator; the caller's operator string is not authentication.
Its deployment must bind that authenticated context and permitted issuer. No authenticated
operator, issuer or durable backend is asserted by this unconfigured release.
The core independently checks issuer/operator/reference, exact binding, complete approval
inventory, UTC issue/expiry, a positive lifetime no greater than one hour and unchanged receipt.
Verification repeats after consumption and before effects, each open and after inspection.
Grant loss, revocation, expired approval or an ambiguous consume result never enables retry
with the old reference. Resolve externally; use a new authorization and UUID for recovery.

`pilot_release` implements real detached verification using the OS OpenSSH binary, without
a new Python dependency. A fixed root-owned sudo helper authenticates the original SUDO_UID
against the configured positive operator UID. An operator string is never identity proof.
The helper's interpreter, installed package, dependencies and import paths must also be
root-owned and unmodifiable by the executor; this is a provisioning prerequisite.
Client and helper environments omit credential values. Private signing keys remain outside
the application. Root trust/configuration/release parents reject symlinks and group/world
writes. The executor must be unprivileged; direct-root execution is not an acquisition role.

A private root-owned local SQLite file records ledger instance, reservations, consumed
UUIDs and revocations. It is not a service or cluster. BEGIN IMMEDIATE serializes writes;
rollback journal DELETE and synchronous FULL commit a reservation before UUID assignment,
then revalidate signature/expiry/revocation before committing consumed UUID4 and replying.
Reopening uses mode=rw/ro, never automatic creation or repair. A crash after reservation
burns the reference even before a UUID exists. Parallel consumption grants at most once.
Missing/corrupt/wrong-instance state denies. The executor cannot modify/reset the ledger.

An interruption before the first durable reservation can leave no trace; no filesystem
can prove that an unrecorded attempt never began. Operational policy requires external
resolution/revocation and a new signed reference for every ambiguous result, never automatic
retry. Root/admin compromise or rollback, hostile trusted Python, incorrect sudo policy,
filesystem locking/fsync defects and hardware lies are outside this model. Use reliable
local storage; this is not a distributed-consensus or arbitrary power-loss guarantee.
Checks are repeated before effects but cannot revoke already-received bytes.

Rejected alternatives: a ledger writable by the execution UID permits replay by reset;
signature-only files cannot prove consumption; in-memory state cannot survive process loss;
a cloud authority/database cluster is unnecessary for the bounded single-host operator model.
The separate local helper is the minimum privilege boundary, with no daemon/network service.
Existing in-memory fixture tests remain useful core orchestration tests, but durable claims
are additionally verified with actual signatures, disk state, spawned competing/killed
processes and a real root-to-unprivileged sudo boundary in an isolated offline container.
No production activation is authorized by implementation or passing tests.

## Capture and inspection

Extract `_execute_capture` from the existing executor, keeping `_execute_synthetic` as a
compatibility wrapper with its original synthetic evidence contract. Existing budget,
retry, response parsing, raw observations, synchronization and immutable writes are reused.
The generic stream protocol is CaptureTransport; SyntheticTransport remains its alias.
Authorization callbacks run before dispatch with budget admission rechecked afterward.
Authority calls, DNS/TLS and foreign callbacks remain cooperative, not forcibly preempted.
request_started_at is a client attempt boundary, including pre-dispatch verification;
it is not proof of wire start or provider receipt. Admission and transport-open counters
remain distinct. Runtime ceilings may be tightened but not expanded beyond this pilot.

New authorized orchestration evidence uses a distinct companion schema,
`ml-authorized-acquisition-execution-evidence-v1`. A context binds initial, attempt and
terminal records to an audit receipt. `production_equivalent_fixture` is explicitly offline
and execution_authorized=false. Future `provider_capture` identifies authorized retrieval,
not publication. Legacy synthetic_fixture evidence retains the existing schema unchanged.
Bronze v1 and frozen Silver/Gold schemas are unchanged.

Complete/partial captures are independently inspected using the same validators and checksum
inventory. Inspection is mechanical integrity validation, not authentication or approval.
ProductionResult is successful only when capture and inspection succeed and authority remains
valid. Inspection failure preserves immutable capture and returns failure; it cannot rewrite
the terminal manifest or grant publication. All publication and strict PIT flags remain false.

## Read-only preflight

`python -m labgdd.runners.acquisition_preflight` reports exact binding, nominal slots,
limits/output, filesystem requirements, existing execution names and all twelve blockers.
It iterates environment names only. Presence does not prove a nonempty or valid credential;
values and .env are unread. No UUID, output, HTTP request or approval activation occurs.
Capacity and os.access are observational checks, not a write probe or ownership proof.
The command returns exit 2/status blocked; code implementation, protected source-review
attestation, operational configuration, signed external approval and execution readiness
are distinct. An optional public approval reference verifies without consuming. Twelve
approval items remain unverified until externally signed; credential validation stays
deferred. Even a verified preflight does not execute or prove account entitlement/rights.

## Scientific boundary and release requirements

Preserve 30 symbols/six declared sectors, measurement 2.0.0, H={5,15,30,60},
RV=sqrt(sum(r²)), full histories, missingness, UTC/XNYS and ADR022 A/B/C. Capture-now clocks
do not establish original provider publication or client receipt; strict PIT stays false.
No training, predictions, holdout labels, expanded membership approval, Sector staging or
registry activation occurs. Provider entitlement/licensing, coverage, cost/rate limits and
correction finality remain unverified. Missing expected minutes are not synthesized.

Before a future operation: independently review the release code, configure
reviewed authenticated authority/revocation/atomic-consume infrastructure and operator trust,
regenerate the final source-bound proposal, resolve all twelve operational approvals and
obtain explicit human authorization for only this pilot. Never reuse approval from earlier
source. Frozen financial authority is unrelated to execution permission and remains unchanged.

See `docs/operations/HISTORICAL_PILOT_RELEASE.md` for exact schemas, protected paths,
administrator setup, independent signing, account checks and recovery. Final offline Linux
validation passed 1,258 tests, zero skips, nine existing Spark API warnings in 2,590.07s.
All 391 focused cases have passing executions: 390 initially passed and one native setup
error due to the isolated container's missing loopback hostname passed on the exact rerun.
Actual SSH signatures, persistent/reopened consumption, spawned concurrency/process death,
and the real root/sudo/unprivileged boundary passed without market requests. Ruff, strict
mypy138, dependency/security checks, build, clean wheel and source/index/snapshot parity passed.
Acceptance is limited to this architecture and offline integration. It never grants real
requests, historical membership approval, original PIT evidence or production activation.
