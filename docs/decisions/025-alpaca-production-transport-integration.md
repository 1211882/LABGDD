# ADR 025: Guarded Alpaca-compatible streaming transport

- Status: Accepted — bounded transport architecture only
- Date: 2026-12-06
- Depends on: accepted ADRs014-024; measurement2.0.0

## Scope

Add a stdlib HTTPS transport implementing the existing open(parameters,timeout) ->
ResponseStream contract. It supplies mechanical provider compatibility, not permission.
execute_production remains byte-identical and unconditionally denies before credentials,
network, directories, UUIDs or publication. No CLI/config/environment switch enables it.
Private Python functions are trusted interfaces, not hostile-code sandboxes.

## Reuse and separation

adapters.alpaca_stream.AlpacaStreamTransport reuses HistoricalRequest.parameters and
Credentials. Credentials.headers centralizes existing APCA authentication names for
buffered AlpacaREST and streaming; Credentials.from_environment remains the sole existing
loader and is never automatically invoked by transport construction/import/dry-run.
No .env loader, new HTTP dependency, credential store or authentication protocol added.
The existing AlpacaREST inside _Fetcher owns status/retry/Retry-After; no second retry
engine. parse_page/normalize_observation/observation_id, immutable Bronze v1, calendar,
_Budget/_Storage and independent inspectors remain unchanged.

Explicit tuple of one/two requests is copied/revalidated. Before each open, all parameters
except continuation token must exactly match one request: symbols,IEX,1Min,raw,start,
provider-inclusive end,session-date asof,limit10000,sortasc. Unknown/missing/changed values
fail before connection construction. Tokens are nonempty bounded opaque URL-encoded
values; pagination history/loops/page and attempt budgets remain executor responsibilities.
Sorted URL query keys stabilize wire request construction without redefining plan identity.

## HTTP and runtime behavior

Fixed HTTPS data.alpaca.markets/v2/stocks/bars, standard verified TLS, GET only. No endpoint
configuration, proxy environment lookup, redirects, cookies or trading endpoint exists.
HTTPSConnection is constructed only at explicit open; request initiates I/O. Redirect
statuses are returned/captured and rejected by existing nonretryable HTTP classification;
no redirect connection is made. 4xx/5xx bodies remain bounded raw attempt evidence.
The private connection factory allows deterministic fake sockets only in test code.
There is no production configuration that selects such a factory.

Actual HTTPResponse parsing/read1 is used. Reads obey requested positive integer ceilings
(max64KiB), update socket timeouts to min(request cap,remaining per-attempt time), and
check cancellation/finite monotonic order/deadline before work. Headers arriving beyond
attempt deadline cannot complete. Stream read timeout is a transport_unavailable error;
retry scheduling remains AlpacaREST. Partial IncompleteRead bytes are returned for capture
before the subsequent controlled failure. Admitted chunks are returned before executor's
post-read cancel/deadline check, preserving forensic prefixes. EOF/known HTTP length marks
framing completion; executor independently validates declared length, JSON and terminal page.
Duplicate relevant headers, unsupported framing/encoding, malformed length and oversized
responses fail. Simultaneous Transfer-Encoding and Content-Length is rejected.

_Budget continues to own logical requests,dispatches,attempts,pages,received/written bytes,
diagnostic reserve,global deadline,cancellation and disk margin. No ordinary filesystem
writes occur in the transport. Every retry uses a separate connection; close attempts both
HTTP response and connection. Cleanup text cannot override controlled error codes.
Provider metadata is allowlisted; credential values reflected in allowed headers are
redacted, outbound headers are never receipts. Arbitrary foreign exception text is not
persisted. Provider body bytes remain raw evidence; transport is not a body sanitizer.

Timeouts are cooperative admission/I/O limits, not forcible thread termination. DNS,TLS,
header parsing,OS scheduling or foreign test callbacks cannot be promised hard wall-time
preemption; check again after calls and never report success after global expiry. Body
quotas exclude HTTP headers,TLS/wire bytes and allocation. HTTP framing bounds what is
one response: bytes after a valid Content-Length are not body evidence. No claim to
capture such trailing protocol bytes or provider authenticity. No real network/entitlement
behavior is verified by synthetic fixtures.

## Future trusted authorization interface (design only)

A separately owned verifier must accept exact pilot/parent scope/source/configuration/
calendar/limits/output-location hashes, operator identity, independently authenticated
approval references, explicit verification instant and freshness/revocation evidence.
Its result must bind that exact request inventory and pending-only output purpose,
required roles/entitlements/cost ceilings and expiry. Self-created objects,flags,local
config or environment values cannot implement this trust. The orchestration must verify
freshly before reading Credentials.from_environment, allocating UUIDs or opening transport,
and repeat authority/source checks before completion. No active verifier,grant class,
activation hook or approval parser is supplied in this milestone. The proposed signature
is verify_acquisition(exact_scope,exact_limits,operator,approval_evidence,verified_at),
with production unavailable/deny until independent implementation/review.

The current synthetic executor accepts mocked connection transport in tests, always labels
synthetic_fixture and cannot produce approved real evidence. Do not send live requests
through that private seam or relabel its manifests. Future authorized real orchestration
must use explicit real-capture provenance while reusing the accepted budget/storage engine;
its authorization and evidence-domain integration need separate review. This milestone
provides the real-compatible I/O component without activating a real execution path.

## Provenance and immutability

Exact source bytes intentionally change source-bound plans; regenerate the current proposed
pilot package, do not relabel old manifests. Keep original M17 evidence historical. Existing
Bronze/companion schemas,clock order and UUID5 request identity remain. Failed/interrupted
captures require new UUIDs and preserve pending files. Complete capture stays pending;
no registry activation,newest-directory selection,destructive resume or overwrite.
Market event,request start,response receipt,commit,inspection,materialization,decision and
label availability remain distinct. Retrospective REST receipt now cannot prove original
historical availability; strict PIT stays false and ADR022A/B/C remain unchanged.

## Pilot and next scientific steps

Preserve only AAPL/MSFT on2026-09-15/2026-10-30,regular XNYS13:30-20:00UTC,
inclusive provider end19:59:59.999999,1560slots,two requests,max10pages/30attempts.
Keep all12operational checklist blockers. This does not approve the62-session/30-symbol
study, historical membership, IEX consolidated coverage, correction finality or adequacy.

After a separately authorized capture:independently inspect Bronze and provider coverage;
approve new immutable Silver and individual Gold; calculate retrospective feature/target
eligibility; freeze a counterfactual timing policy; govern train/validation/untouched
holdout; run persistence,training-mean,intraday HAR baselines; compare paired MAE and
secondary RMSE; assess uncertainty/coverage; only then consider advanced models.
None of those later actions occurs here. ADR025 acceptance covers transport only. No real acquisition,
Sector staging,holdout use,real fitting,financial authority activation or Milestone20.

## References consulted

- https://docs.alpaca.markets/us/reference/stockbars
- https://docs.python.org/3.11/library/http.client.html
- https://docs.python.org/3.11/library/urllib.request.html

Official provider docs confirm symbol-first pagination, inclusive bounds and limit across
symbols; do not assume one page contains every requested symbol or every minute has a bar.


## Independent review corrections (2026-12-06)

Independent probes reproduced four initial failures:late final-body read could complete,
conflicting repeated transfer encodings could be collapsed before validation,explicit
null page_token could become absent,and mutable symbol lists could enter the inventory.
Two additional Unicode-surrogate probes reproduced uncontrolled encoding errors after
connection allocation. These are bounded transport/input-integrity defects; none enabled
production authorization,which remains unchanged and always denies.

Singleton framing/metadata fields are checked before collapsing headers. Only one chunked
transfer encoding is accepted,with no Content-Length. Request inventory requires exact
HistoricalRequest objects with immutable symbol tuples. Parameter values must be strings;
null tokens fail. URL encoding must succeed before allocating the connection.

Reads check the measured monotonic instant after the call as well as before it. Late,
reversed-clock or cancelled bytes remain captured,but framing cannot become complete;
a deferred controlled error surfaces without a second socket read. Empty late reads
raise immediately. Retry policy remains solely AlpacaREST; no epsilon clock tolerance.
These checks prevent late success,not forced preemption of foreign/DNS/TLS operations.

Offline TLS inspection verifies fixed host/443,CERT_REQUIRED and check_hostname,with no
socket connection. No account/entitlement or live TLS/provider validation is inferred.
Independent review gates passed:74 local transport tests,371 focused Linux tests,and the
complete network-disabled Linux suite(1179 passed,zero skips,9 Spark API warnings),plus
Ruff,strict mypy,dependency/security checks,build and clean-wheel smoke. See the final
Milestone19 review handoff for exact evidence and Git/CI receipts.

## Acceptance boundary

Accepted for the bounded transport architecture only. This decision does not authorize
real acquisition,approve provider entitlement,expand historical membership,verify historical
PIT,approve publication,permit real ML training or activate production execution.
execute_production remains unchanged and unconditionally denies. The trusted approval
verifier and real-capture orchestration remain separately reviewed future release work.
