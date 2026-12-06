# LABGDD V2 - Milestone 19 Alpaca Transport Handoff

Date: 2026-12-06. VERIFIED facts are executed/inspected; pending gates explicit.

## 1. Executive Summary

Status: Completed for bounded implementation,all required local gates and authorized
implementation delivery and successful hosted Linux CI. Added Alpaca-compatible HTTPS streaming transport using existing
request,credential,retry,executor,Bronze and inspector contracts. No new acquisition
framework. Production remains unconditionally denied. ADR025 is Proposed. No credentials
read,real acquisition,financial publication,ML fitting,holdout use or Milestone20.

## 2. Repository and Git State

Canonical C:\Users\Deus\Documents\LABGDD; main; combined task started clean at
03592ea26830fbff4b12f3c7bebfab0ce551b49e; origin fetch/push
https://github.com/1211882/LABGDD.git. TaskA committed/pushed independently at
b84679e445127952cb4ff0386d1825e329aef4da,ci: optimize GitHub Actions for fast Linux checks.
Its Linux-only hosted run47687474088 completed/success before TaskB began.
Task B commit8f7a220b1c0e613c09cb0f5cd4b256ef3513b77c,
feat(ml): integrate guarded Alpaca transport,exactly eight reviewed files. Normal push
b84679e4..8f7a220b succeeded; HEAD,origin/main and git ls-remote matched; tree clean.
This handoff and Task A receipt receive a separately validated documentation-only commit.
Its enclosing SHA/final remote state are recorded in the final response. No tags,rewrites,unrelated initial changes
or LABGDD_NEW modifications. Final SHA/push/CI/clean receipts follow after delivery.
An enclosing documentation receipt cannot embed its own SHA; final response records it.

## 3. Initial State and Dependencies

Read AGENTS,accepted ADR014-024,M18 review/Windows handoffs,context/forward plan,
Alpaca/REST retry,HistoricalRequest,planner/executor,Bronze,calendar,authority and ML evidence.
Inherited production guard denies every invocation; no real evidence producer is enabled.
Reuse stdlib http.client.HTTPSConnection/HTTPResponse,standard verified TLS and existing
Credentials/from_environment. No new runtime dependency,lock/version,production image,
credential loader,.env mechanism,service or framework. Python3.11.9 local; dedicated
Linux3.11.18/Spark4.3.0/Arrow21/calendar4.11.2/tzdata2025.2.

## 4. Implementation Details

Credentials.headers() centralizes the same APCA headers previously built in AlpacaREST;
its default retry and buffered behavior are unchanged. AlpacaStreamTransport accepts one/
two explicit copied HistoricalRequests and provided Credentials. Construction/import does
no network/environment/file I/O. open validates every fixed request parameter and opaque
bounded token,then sends a sorted-query GET to fixed HTTPS data.alpaca.markets/v2/stocks/bars.
No redirect following,proxy/environment lookup,cookies,endpoint overrides or trading API.

_Stream uses actual HTTPResponse.read1 bounded by caller allowance(max64KiB),updates
socket timeout to remaining per-attempt allowance,checks monotonic/cancellation and rejects
late headers. Partial IncompleteRead bytes cross to executor capture before controlled
failure. Response and connection cleanup is attempted; arbitrary exception text is suppressed.
Metadata allowlist drops credential/cookie headers and redacts reflected credential values.
HTTP error bodies remain captured; existing AlpacaREST owns status/retry/Retry-After.
No duplicated pagination/parser/financial/storage engine or new production execution mode.

## 5. Architecture and Data Flow

Exact proposed plan -> mechanically compatible transport -> existing _Fetcher/_Budget ->
AlpacaREST retry -> raw attempt bytes/receipts -> Bronze v1 -> independent inspectors ->
pending synthetic evidence in tests. Real stdlib parser over deterministic socket bytes
and a loopback synthetic HTTP server exercise that integration offline. All credentials
are dummy fixtures. The existing public execute_production is byte-identical and always
denies before credentials,HTTP,paths,UUIDs or publication. Direct transport.open is a
low-level I/O primitive,not authorization,like the pre-existing REST transport.

Future trusted-verifier interface is design-only in ADR025: verify exact scope/source/
config/calendar/limits/output purpose,operator,independently authenticated approvals and
freshness/revocation at an explicit instant. No active verifier,grant parser,flag or
configuration bypass exists. Future real orchestration must label real evidence explicitly;
never call the private synthetic executor with live credentials or relabel its manifests.
Private APIs cannot sandbox hostile in-process code.

## 6. Scientific and Mathematical Contracts

Measurement2.0.0,H5/15/30/60,RVsqrt(sum(r^2)),complete histories/targets,financial
eligibility/null/reason precedence,scalar/native tolerances and UTC/XNYS remain unchanged.
Market event,request start,response receipt,commit,inspection,materialization,decision,
label availability remain distinct. Retrospective REST capture now is not historical
client receipt; strictPITfalse and ADR022A/B/C remain. No filling,annualization,assumed
provider correction ordering,model fitting,accuracy claim or holdout-label inspection.

## 7. Data Contracts and Provenance

Existing Bronze/companion schemas and authority registries remain unchanged. Current
proposal regenerated for changed application source; original M17 package and frozen
artifacts retain their historical source. Exact updated identities:
- Source:2dd3269ee59c0a5c8e7364241dd0ed2c87391884bf269473189f818fee62d55a
- Pilot:a18e946dac0c0fedd8857a350ed6c31b85a88d686ad813a76f9acb9083304ef9
- Parent plan:5e88f8cfecfc5bc6f206ad1a74ea22dda7787ed6937f9957ee27958afeb70799
- Limits:561b02ca3741c134df4aec8b597baabf1e7218264513bfe29a02686cface18d5
- Decision:37e9173c8b8e4893f17d6905f2d7fa85167392e43221fb66497e86ee325d98df
- Proposal JSON3562bytes:ee7231da9feb8fbd2728770920562ba59d8164159d3bce04eb7e765b4d0b00ea

All12approval blockers remain. Availability unknown,execution/publication/PIT false.
Pilot requests retain calendar fingerprints and exact provider-inclusive UTC end. No real
acquisition identity or dataset allocated. No approved historical membership invented.

## 8. Files Changed

- src/labgdd/adapters/alpaca.py: shared existing authentication-header method.
- src/labgdd/adapters/alpaca_stream.py: exact-request stdlib streamed transport.
- tests/integration/test_alpaca_stream.py: deterministic framing/end-to-end regressions.
- scripts/smoke_wheel.py: imports new adapter in isolated installation.
- docs/decisions/025-alpaca-production-transport-integration.md: Proposed decision.
- docs/architecture/PHASE2_HISTORICAL_ACQUISITION_EXECUTION.md: integration/ML prerequisites.
- docs/research/MILESTONE_18_PILOT_APPROVAL_PACKAGE.proposed.json: regenerated source pins.
- docs/handoffs/PHASE_2_MILESTONE_19_ALPACA_TRANSPORT_HANDOFF.md: this report.

No existing test removed,registry/config/reference data changed or immutable dataset
rewritten. Temporary snapshots,venvs,builds,logs and fixture Parquet stay outside Git.

## 9. Validation Evidence

Initial transport tests35passed46.40s. Expansion initially missed a test-only replace
import:41passed/1failed56.98s; import corrected without tolerances/guard changes.
Expanded50passed64.35s. Actual loopback HTTP/stdLib/executor/Bronze/inspector test
passed1test6.07s. A subsequent combined regression found8failures/245passes147.24s:
reconstructing monotonic start as deadline-timeout introduced a floating roundoff
false clock reversal on later retries. The adapter now passes the original monotonic
value directly; explicit0.25003regression proves the old algebra falsely advanced it.
Corrected transport52passed41.73s. Earlier full run deliberately stopped(exit137),
not counted as passed. Source/pilot/package/build identities regenerated; final full
run uses the corrected exact snapshot. Ruff format/lint and strict mypy passed130files; pip consistent.
Final focused transport/executor/Bronze/readiness/checkout/REST tests:254passed145.11s,
zero skips,exit0. Final transport-only count52passed41.73s includes loopback/fraction cases.
Final complete offline Linux:PASSED1157tests,zero skips,9existing PySpark toJSON
future-return-type warnings,2315.71s(38m35s),exit0. Run because transport/security
integration is material; all native financial/authority/availability/decision-time
regressions executed. Earlier interrupted run is superseded,not a pass. Networknone,read-only source/frozen data,nonroot user,exact /workspace Git trust;
local loopback uses synthetic server/dummy credentials,not external network.
Final0.4.0sdist/wheel and isolated clean-wheel installation/import/module/console/check-only
ingestion CLI/pip-check passed. All130Python files match exact worktree/index/test bytes;
62packaged modules match wheel. Final wheelSHA256:c111a9fbf3da73413389e8b1798f0a62c8fa93d540aae35af24f6ec3371fdbfa.
Exact current pilot JSON regenerates byte-identically3562bytes. Repository/staged security
passed276candidate/index files; final staged whitespace/exact8-file scope/ancestry passed.
Immediately before commit,guards rechecked full Python index/worktree/test bytes,all
protected files,Proposed025,branch/URL/baseline and passed comprehensive/focused receipts.
Task B hosted run https://github.com/1211882/LABGDD/actions/runs/47693250689
completed/success on exact8f7a220b1c0e613c09cb0f5cd4b256ef3513b77c;one Linux
checks job,all workflow gates completed. This lightweight gate is separate evidence
from the1157-test complete local suite. No Windows job exists by Task A design.
The documentation-only receipt matches paths-ignore;no heavy workflow is expected.
No unexecuted check claimed passed; routine CI remains lightweight and is not full-suite
substitution. No production-image dependencies added.

Commands:python -m ruff format --check .;python -m ruff check .;python -m mypy;
python -m pip check;python -m pytest tests/integration/test_alpaca_stream.py
 tests/integration/test_acquisition_execution.py tests/integration/test_acquisition_execution_review.py
 tests/integration/test_historical_acquisition.py tests/unit/test_acquisition_readiness.py
 tests/unit/test_checkout_provenance.py tests/unit/test_historical_adapter.py -q -p no:cacheprovider;
python -m build --no-isolation <snapshot>;python scripts/smoke_wheel.py <wheel> --config
config/project.toml;python scripts/check_repository.py and --staged;git diff --cached --check.
Full docker pytest command documented in docs/architecture/CI_VALIDATION.md.
Dedicated image SHA256:f4c471bea6a7a5c0578d2170a44c4ad860b48262b5b9c87f7064d508ad69add9.
No actual Alpaca,TLS endpoint or provider entitlement test was performed.

## 10. Quantitative Results

Unchanged proposed Sep15/Oct30,2026;AAPL/MSFT;two regular XNYS13:30-20:00UTC;
provider end19:59:59.999999,dateasof,IEX1Minraw,limit10000sortasc;1560nominal slots,
two requests,max10pages/30attempts. Larger62-session/30-symbol/720000-slot study is
separate and unapproved. Limits2requests/30attempts/10pages/32MiB received/128MiB
writes/16MiB response/1200s/64KiBdiagnostics/64MiB free margin unchanged.
Each response additionally has explicit per-attempt time allowance. Real observations:zero.

## 11. Architecture Decisions

ADR025 Proposed,not accepted. Accepted ADR014-024 and production guard unchanged.
Mechanical transport availability is separate from authorization,real-evidence production
and dataset approval. No second retry/parser/credential system. Local immutable capture
retains new-UUID recovery; no destructive resume or automatic supersession.

## 12. Security and Governance

No production keys/env/.env were read. Mandatory tests use only dummy credentials and
local fixtures. Default fixed-host TLS uses standard certificate verification; no disabled
verification/proxy/redirect path. Provider metadata and exception text cannot print keys.
Raw provider bodies remain evidence,not credential-sanitized arbitrary documents.
Frozen data read-only;no registry activation,Sector staging or approved research mutation.
Only normal authorized main commits/push after all required gates; no tags/force/rebase.

## 13. Problems and Limitations

No real Alpaca/TLS/entitlement/network behavior empirically validated. Fake sockets plus
loopback HTTP establish mechanics,not live service approval or completeness. Timeouts
are cooperative:DNS/TLS/header parsing/OS/foreign callbacks cannot guarantee forcible
wall-clock preemption; check after calls and never complete after global expiry. Quotas
exclude wire/headers/TLS/block allocation. HTTP framing cannot count bytes after valid
Content-Length as body. Local hard links are not proven power-loss durability; trust
ownership/isolation,not hashes as signatures. All production approvals remain unresolved.

## 14. Current Project State

Transport mechanism implemented and all required focused,complete offline native,
static,package,security and parity gates passed. Implementation commit/push verified;
new lightweight hosted CI outcome is recorded separately above. No active production path or authenticated trust adapter. More historical bars
alone cannot establish original PIT availability,statistical power or historical membership.

## 15. Recommended Next Step

Independent review of Proposed025 and exact pilot/trust integration. After separately
authorized acquisition:inspect Bronze/provider coverage;approve new Silver/individual
Gold;calculate retrospective feature/target eligibility;freeze counterfactual timing;
govern train/validation/untouched holdout;run persistence/trainingmean/intradayHAR;
compare pairedMAE/secondaryRMSE;assess coverage/uncertainty;then consider advanced models.
No later step performed or automatically authorized; do not begin Milestone20.

## 16. Decisions Requiring Approval

All12pilot items:inventory,entitlement/licensing,costs,limits,researchuse,membership,
outputlocation,immutablepolicy,availability,correction/reacquisition,operator,execution.
Also future trusted verifier/real provenance integration,independent025acceptance,
empirical timing,scientific adequacy/registration/holdout custody. No self-approval.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main;read AGENTS,Proposed025,this handoff,CI_VALIDATION and M18
contracts. Reuse task-temp evidence paths in %TEMP%/labgdd-m19-state.json. Use canonical
src or a fresh editable environment,never historical .pth. Recompute new source-bound
plans rather than relabel old artifacts. Full network-disabled local suite is required
for material security/executor changes. Retain guards/financial tolerances and immutable
frozen data. Never modify LABGDD_NEW,load real credentials,run Alpaca,approve registries,
fit real models,inspect holdout labels,enable Sector staging or begin Milestone20.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
