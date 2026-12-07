# Milestone 18: Offline historical acquisition execution foundation

ADR024 is Accepted for the guarded synthetic-tested architecture only. This milestone adds no real execution CLI. Do not run Alpaca,
load production credentials, approve membership, inspect holdout labels or train models.

Read ADR024 for runtime, persistence, trust and recovery contracts. Public
ml.acquisition_pilot.execute_production always denies, including approved=True claims.
Synthetic fixtures alone invoke ml.acquisition_execution._execute_synthetic with an
explicit PilotPlan, UUID, existing temporary output root, settings path, RuntimeLimits,
cooperative injected transport, UTC/monotonic clock and cancellation predicate.
There is no active production orchestration or environment authorization bypass.

## Proposed pilot and read-only approval package

config/ml_acquisition_pilot.proposed.toml selects Sep15/Oct30,2026 and AAPL/MSFT.
Both sessions precede the final holdout. There are1560 nominal symbol-minutes, no actual
observations. The full62-session/30-symbol proposal and research references are unchanged.
Use load_pilot(path,parent), pilot.document(), RuntimeLimits.fingerprint and
approval_checklist(pilot,output_root=...,limits_sha256=...) to reproduce the proposal.
Every approval field remains a blocker. Hashing the proposal creates no permission.
The M17 checked-in package remains historical evidence for its recorded source; new
source-bound plans intentionally receive new identities. Do not relabel old evidence.

## Filesystem and evidence

A caller-owned temporary root receives exclusive execution=<UUID> directories. Initial
execution.json identifies the exact scope and synthetic domain. Attempt binaries/receipts
preserve raw successful, retryable and partial bodies plus operational clocks. Bronze v1
continues under capture/bronze with unchanged schemas. commit-*.json records synchronized
files, not proof of provider finality or power-loss durability. A terminal manifest.json
binds status, completed request manifests, all immutable artifacts, runtime counters,
limits and explicit false authority/PIT flags. Pending names are never completed runs.

Call inspect_execution(manifest,exact_sha,pilot,limits,inspected_at=UTC) for read-only
physical/provenance validation. Complete transport can retain missing/invalid/duplicate
bars; inspect Bronze quality separately. Do not infer completeness from expected minutes
or provider absence from unrequested symbols. No missing observations are filled.

Failures retain immutable files/partial prefixes and controlled errors. Disk/quota failure
may prevent the terminal receipt; a missing terminal means interrupted/uncommitted.
Use a new UUID to recover; never overwrite, resume destructively or approve by directory.
Cumulative written-byte quotas include temporary writes; disk allocation/available-space
and monotonic deadlines are separate checks. Forensic cleanup may outlast the deadline.
The trusted future streaming transport must honor bounded reads/cancellation and timeouts;
this synchronous test seam cannot forcibly preempt an arbitrary blocking callback.

## Validation and scientific limitations

Tests use scripted in-memory responses and pytest temporary directories. Production
credential loading and socket connections are denied in dedicated fixtures. Calendar
edge tests use separate, explicitly synthetic temporary proposals; original study and
holdout definitions are unchanged. Financial/availability/authority regressions remain
mandatory, with frozen evidence mounted read-only and network-disabled Linux execution.
No production dependency/image changes are required.

Observed PIT remains false: historical receipt now is not original prediction knowledge.
Original30symbols/sixdeclared sectors, unverified entity/listing/history, IEX venue scope,
correction uncertainty and survivorship bias remain. No real performance or adequacy claim.
Before actual operation independently approve all checklist items and a trusted provider
adapter. After any authorized capture, inspect Bronze, review coverage, approve new
immutable Silver/Gold through existing governance, validate ML completeness, freeze a
counterfactual clock/registered experiment/holdout custody, and evaluate development-only
baselines. Do not start that workflow, enable Sector staging or begin Milestone19 here.


The exact-quota regression additionally requires receive/write/disk/deadline/cancel
preflight immediately before transport dispatch. An exhausted byte budget may not open
another request. Attempt slots and actual transport-open dispatches are distinct counters;
neither proves the provider received an HTTP packet. Every receipt binds its dispatch flag.


## Independent review corrections (2026-11-30)

The offline review reproduced eleven adversarial failures before correction. The
companion envelope now distinguishes response receipt (at headers/each admitted
body read, before parsing) from attempt end and synchronized payload commit. A
connection with no received response records a null receipt time, not an invented
provider receipt. A broken UTC clock yields partial evidence without a terminal
manifest when a truthful completion clock cannot be recorded.

A declared Content-Length must be an ASCII nonnegative decimal and match the
captured body; ambiguous header casing and unsupported content encodings fail
closed. Read admission includes remaining normal-write allowance. Failed writes
charge the observed prefix using the unbuffered stream position; where that
position cannot be recovered, the full admitted write is charged conservatively.
This measures admitted payload/written bytes, not transport or filesystem blocks.

Inspection checks the complete initial document, unknown original availability,
response/dispatch consistency, all required unique Bronze synchronization receipts,
and rechecks artifact inventories/checksums after delegated Bronze inspection.
This detects observed substitutions; it is not a lock against privileged writers.
If terminal alias cleanup fails after its exclusive link succeeds, manifest.json
remains the publication point. Inspection tolerates only a non-symlink
pending-manifest.json hard link to that exact manifest. Other cleanup failures
remain partial. Local atomic visibility does not prove power-loss durability.

Existing Bronze v1 schemas, financial authorities, measurements, proposed pilot
configuration and accepted ADRs 014-023 remain unchanged. The new envelope is still
synthetic-only and cannot approve execution or financial publication.

Python checkout bytes are pinned to LF through .gitattributes because source
SHA-256 binds raw bytes; no fingerprint normalization or tolerance was introduced.

Independent final review: 1102 offline Linux tests passed, zero skips, nine existing
PySpark warnings. Acceptance does not authorize the proposed pilot or a provider adapter.


## Windows CI portability follow-up (2026-12-06)

A fresh Windows CRLF checkout reproduced the alternate-calendar fixture failure:
decoding raw CRLF then using write_text translated existing newlines a second time,
producing invalid TOML. The fixture now writes its intended UTF-8 bytes directly and
explicitly exercises both LF and CRLF. Production parsing remains strict and unchanged.

Python checkout bytes already use LF. All config TOML (including nested configurations)
and the current M18 proposal JSON now also use LF because their raw bytes enter
provenance. No configuration values, approved registry bytes in Git or financial
references were changed. Offline Git regressions force file materialization under
core.autocrlf=false/true and compare exact index bytes, avoiding stat-cache false passes.
The original byte-preserved historical audit rule is unchanged.

This portability correction does not enable acquisition. The exact pilot remains
AAPL/MSFT on 2026-09-15 and 2026-10-30, 1560 nominal slots, two logical requests,
10 maximum pages and 30 attempts. All twelve operational approvals remain unresolved.
There is no production transport/trust adapter or credential reader reachable from the
production execution boundary. Authorization alone cannot make the present unconditional
denial executable: a separately reviewed production integration is also required.
Technical planning/synthetic readiness must not be reported as operational launch readiness.


## Milestone 19 bounded transport integration

See Accepted ADR025(transport architecture only). AlpacaStreamTransport is an exact-request HTTPS streaming adapter,
using existing Credentials authentication and HistoricalRequest parameters. Offline tests
connect the real stdlib HTTP parser over deterministic socket bytes to the accepted
synthetic executor/Bronze/inspection path. No application import,constructor or dry-run
reads credentials or opens a connection. No active production authorization,real-evidence
producer or execution CLI is introduced; execute_production still denies unconditionally.
The low-level transport's explicit open is an I/O primitive,not a permission boundary,
like the pre-existing REST transport. Do not call it with live credentials here.

AlpacaREST keeps retry/status ownership. The adapter bounds reads,uses verified fixed-host
HTTPS,never follows redirects,retains partial bytes and censors credentials in metadata.
Full operator/entitlement/cost/membership/storage/availability/execution approvals remain
required. Future real orchestration must authenticate fresh exact scope and produce explicit
real evidence; never route live capture through a synthetic-labeled test seam.

After authorized capture, inspect Bronze/coverage, approve immutable Silver/individual
Gold, calculate retrospective ML eligibility,freeze counterfactual timing,govern untouched
holdout,validate persistence/training-mean/intraday HAR,compare paired MAE/RMSE and assess
coverage/uncertainty before advanced models. No later operation is implemented or authorized.


## Independent Milestone 19 review and pilot release path

Review corrections reject mutable request symbols,null or unencodable tokens before
connection allocation,and reject repeated response framing headers and late final-read
completion. Preserve admitted prefixes and surface deferred errors without another socket read. No production guard,
financial algorithm,quota engine,Bronze schema or authority registry is changed.

Provider evidence classification (official documentation inspected2026-12-06):
- Confirmed documented interface:fixed HTTPS bars endpoint,APCA headers,1Min,raw,IEX,
  inclusive bounds,explicit asof,asc,page_token,limit across symbols. Results are ordered
  by symbol then timestamp; pages may omit other requested symbols. Tokens must be followed.
- Executable offline evidence:framing,scope,retry,limits,cancellation,cleanup and local
  persistence/inspection. Synthetic sockets/loopback do not establish live service behavior.
- Unverified for this account/use:subscription entitlement,actual IEX historical coverage,
  market-data licensing,effective rate limits/cost exposure and correction finality.
  Public subscription documentation is not evidence that a specific account has rights.
- Assumptions pending pilot:continuation reaches a terminal snapshot within approved
  quotas,and the account accepts these exact dated/asof requests. No minute coverage
  guarantee or exhaustive provider-history/finality claim.

Shortest remaining release path is a bounded operational integration,not another financial
engine:establish and independently review a trusted verifier whose authenticated decision
binds pilot/requests/provider/feed/timeframe,
source/config/calendar/limits,canonical output root,operator,approval provenance,expiry/
freshness and new-UUID immutable recovery. A controlled human-reviewed release can supply
trusted approval evidence; no database or hosted authorization service is inherently
required. A self-created file/hash/object/flag/environment value is not independent trust.
Repeat verification before credentials,UUIDs and connection,and before completion.

The release must connect that verified authority to a reviewed real-capture orchestrator
reusing the accepted budget/Bronze engine and explicit real evidence classification.
Current execute_production still denies and the existing synthetic seam is not that
producer. Do not send live requests through it or relabel synthetic manifests. These two
bounded release pieces and explicit acquisition permission are prerequisites to executing
exactly the two-session pilot. After the final release code is reviewed,regenerate its
source-bound pilot package and independently resolve all12checklist items. Approval of an
earlier source fingerprint cannot authorize modified release code. These pieces are
documented,not implemented/enabled in this review.
After capture inspect all evidence/coverage and keep datasets pending independent approval;
no automatic Silver/Gold authority,ML/holdout work or broader campaign.

Sources:https://docs.alpaca.markets/us/reference/stockbars ;
https://docs.alpaca.markets/us/docs/about-market-data-api ;
https://docs.python.org/3.11/library/http.client.html .

## Milestone 20 initial operational integration (historical implementation state)

The production gate now delegates to a code-owned deployment resolver. That resolver is
unconfigured and returns no services: public execution still unconditionally denies, even
when given approval flags, receipt objects or injected verifiers. No production trust root,
key, issuer, signature, approval file or activation CLI is supplied.

`ml.acquisition_production` prepares an exact source/config/calendar/limits/output/operator
binding and requires a separately authenticated Authority verifier plus durable atomic
single-use consumption. UUID assignment belongs to that authority after verification.
The offline fixture authority exists only in tests. It provides no production permission.
Private Python interfaces assume trusted code and cannot sandbox an in-process attacker.

Authorized orchestration calls the shared `_execute_capture`, not `_execute_synthetic`.
Existing retry/budget/fetcher/Bronze/inspection behavior is reused. Legacy synthetic schema
is retained. New companion evidence explicitly distinguishes production-equivalent fixtures
from any future provider capture; both remain pending, publication_authorized=false and
strict_pit_ready=false. Repeated verification and independent post-capture inspection are
required. Failed inspection never reports operation success or rewrites immutable evidence.

Run the read-only preflight from the canonical repository with ingestion dependencies:

```powershell
python -m labgdd.runners.acquisition_preflight --config config/project.toml --operator unassigned
```

Exit 2/status blocked is expected. The report lists both requests, 1560 nominal slots,
fingerprints, quotas, output/capacity/write requirements, existing execution names and all
twelve approvals. Credential environment names may be reported; values, .env contents,
nonemptiness and account validity are not inspected. No output directory, UUID or HTTP
request is created. Capacity/access results are observations, not a permission/write proof.

The output namespace is V2-owned data/historical_pilots. Failed/ambiguous consumption or
capture requires independent authority resolution and a new authorization/UUID; no in-place
resume, overwriting or automatic publication. A complete immutable capture can remain
unverified if its independent inspection fails; the operation result must report failure.

Next release requires independent ADR026 review, a real externally trusted issuer/verifier
and durable revocation/consume deployment, final proposal regeneration after any code
change, all twelve operational approvals and separate explicit acquisition authorization.
No real capture or production activation occurs in Milestone 20.

## Milestone 20 independent review and local signed release

The final review supersedes the initial implementation's permanently empty resolver;
earlier milestone descriptions above record their historical state. ADR026 governs the
architecture/offline acceptance boundary. Production remains disabled in this workspace:
no trust root, real release, root helper or ledger is provisioned. The adapter can resolve
only independently protected Linux configuration at `/etc/labgdd/pilot-release.json`, a
fixed root-owned helper, positive authenticated operator UID and matching source review.
Windows release activation is unsupported; planning and read-only preflight remain available.

`ml.pilot_release` verifies externally signed canonical exact-scope JSON through OpenSSH
SSHSIG with fixed namespace and root-provisioned allowed_signers. The application cannot
sign or choose a trust path. A separate local sudo helper authenticates SUDO_UID and owns
the private SQLite ledger, preventing the executor from resetting consumption. No cloud
service, daemon, database cluster or new Python dependency is needed. A signature without
protected durable state and an executor-writable ledger were rejected as insufficient.

The ledger uses local rollback-journal FULL synchronous transactions. It first reserves
the reference durably, then rechecks signature, expiry and revocation and commits UUID4
consumption before replying. Concurrent callers cannot both consume. Process death after
reservation leaves the grant unusable; missing/corrupt/wrong-instance state denies, never
auto-initializes. Root/admin rollback, compromised privileged code, unreliable locking/
fsync/hardware and the instant before any durable record are explicit trust limitations.
An ambiguous call requires admin investigation/revocation and a new signed reference/UUID,
not automatic retry. No destructive resume or publication approval is added.

Preflight reports implementation, protected review attestation, configuration, external
approval and readiness separately. Optional `--approval-reference` verifies without
consuming. It reports environment names only, remains read-only/exit2 and never declares
credential validity or execution readiness from tests. The twelve approvals retain
independent provider entitlement/licensing, cost, research use, operator, destination,
availability, correction and explicit permission requirements. A signer attests these
decisions; software cannot infer account-specific rights from public documentation.

Offline tests exercise actual generated test signatures, persistent/reopened state,
concurrent spawned processes, killed consumption, replay/revocation/expiry and exact
scope rejection. A separate network-disabled root container checks the actual sudo
principal and protected file/ledger boundary before a fully synthetic capture. Test
keys never leave isolated fixtures; no production key, signature or credential is used.
Existing transport/executor/Bronze/inspection behavior and frozen financial contracts
are preserved. Historical receipt now never proves original PIT availability.

For the concrete future administrator, independent reviewer and operator procedure,
see `docs/operations/HISTORICAL_PILOT_RELEASE.md`. Operational prerequisites and real
execution require separate authorization; this review does not acquire or publish data.

ADR026 is Accepted for architecture/offline integration only after the final exact-source
Linux suite passed1,258 tests, zero skips and nine existing Spark API warnings in2,590.07s.
All391 focused cases have passing executions (one isolated hostname setup error required
the exact native rerun), and the actual privileged-helper probe passed. This is not a live
provider result or operational activation; external trust/account/human prerequisites remain.
