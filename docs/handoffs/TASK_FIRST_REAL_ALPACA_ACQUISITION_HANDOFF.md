# LABGDD V2 — Real Exploratory Historical Pilot Development Handoff

Date:2026-12-07. VERIFIED means executed/inspected; USER-ATTESTED is not independent account
licensing/billing proof. Real observations and synthetic test fixtures are separate.

## 1. Executive Summary

Status: Completed for the explicitly authorized exploratory pilot. Retrieved1560 real Alpaca
bars in2 HTTP attempts, verified immutable Bronze, produced1560 native Spark canonical bars,
and calculated eligible individual measurements across H={5,15,30,60}. Independent Python/
Spark parity and exact logical replay passed. This is not a production capture or approved
financial publication. No new architecture milestone, VM, trusted deployment or model was made.
Earlier September14 real evidence is separate and was not reacquired or modified.

## 2. Repository and Git State

Canonical C:\Users\Deus\Documents\LABGDD, main, initially clean at
`e99d163b6f7d92b45544e9390deb67a94431069e`. Origin:
https://github.com/1211882/LABGDD.git. Only the two operational scripts, focused test file,
results document and this handoff were committed as
`b440673bb9443c985eb5a7831ad5a4a9f17cdf5c`,
`feat(research): acquire and validate real exploratory pilot`. Normal push
`e99d163b..b440673b` succeeded after fetch/ancestry validation. HEAD and remote main matched
and the tree was clean. This handoff's delivery receipt is a separately validated docs-only
commit; its own SHA cannot be embedded, so the final response records the final HEAD/remote
identity and status. No tags, unrelated changes, history rewrite or LABGDD_NEW modifications.

## 3. Initial State and Dependencies

Read AGENTS, ADRs024–027, pilot proposal, latest installation-gate handoff, Bronze contracts,
REST/streaming transport, acquisition executor and existing processing/reference code.
Production deployment remained blocked and ADR027 Proposed. The user explicitly allowed a
separate exploratory route. Existing Windows Python3.11.9 tooling had the ingestion stack;
existing Linux test image provided Python3.11.18/Spark4.3.0/Java21.0.13+9-LTS. No dependency
upgrade, Python reinstall, VM provisioning or new production infrastructure was needed.

## 4. Implementation Details

Added `scripts/acquire_exploratory_pilot.py`: explicit CLI/local confirmation, strict
line-by-line loading of the existing .env into only the acquisition child environment,
exact original pilot selection, configuration/source/script fingerprints, exclusive UUID
output and a bounded adapter around public AlpacaStreamTransport/AlpacaREST/acquire_historical.
Existing REST owns retries; the adapter preserves all attempt response bytes/status/headers
and enforces global attempts/pages/body/time limits with conservative1Hz dispatch pacing.
Reused existing mechanical _Budget/_Storage/_atomic helpers for write/free-space accounting;
neither private fixture execution nor protected production execution is invoked.

Added `scripts/process_exploratory_pilot.py`: offline capture/Bronze verification, quality
counts, existing process_silver and transform_individual_gold, bounded scalar cross-check
and exclusive exploratory result manifest. Linux normalizes recorded Windows-relative
child paths with traversal guards; it never rewrites immutable capture evidence. The
processing script only accepts this1560-bar bounded pilot. Actual processing mounts omit
.env and credentials; networking is disabled. Neither Gold publisher nor registry resolver
is spoofed or bypassed: arithmetic utilities operate on unapproved exploratory inputs.

## 5. Architecture and Data Flow

User-authorized exploratory intent → fixed Alpaca HTTPS bars transport → existing REST retry
owner → raw-first immutable Bronze → checksum/schema verification → native exploratory
Silver → existing individual arithmetic → Python parity and offline replay. Application
source and protected production gate remain unchanged. Output metadata explicitly states
exploratory execution only, execution_authorized=false, publication_authorized=false and
strict_pit_ready=false. Completed local artifacts are not authoritative publications.

## 6. Scientific and Mathematical Contracts

Measurement2.0.0 unchanged: intrabar log(C/O), eligible adjacent close returns log(Ct/Ct-1),
rolling sample SD over H consecutive returns, fixed RV=sqrt(sum(r²)); H={5,15,30,60}, no
annualization or gap filling. Sessions reset history. Python and Spark agree on timestamps,
eligibility/reasons, returns, rolling SD and fixed RV at abs1e-12/rel1e-10 tolerance; maximum
measured absolute difference3.087265686152474e-16. Membership is the declared project cohort,
not verified historical listing/sector evidence. No financial formulas or frozen schemas changed.

## 7. Data Contracts and Provenance

Application source remains `0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c`;
original pilot fingerprint `f9ea7c7ebdbb850c72c06e0e510da14329c0f5bef27412d73470239244c597e0`.
Executed acquisition script SHA256:
`ecc971fed9ef2d2905d8a007e5be8bcd9d9887c90c1ded60a03b8ddd87ac4d3b`.
Selected processing script SHA256:
`d068dfc82dda608cd4836fc06b7841abe5cf63351f095a695c9b026431a46593`.
Both recorded script fingerprints match current code. Reviewed wheel/source were not rebuilt.
Original provider bytes equal their Bronze Parquet copies;1560 observation IDs independently
reconstructed from acquisition/page/symbol/ordinal/body hash matched stored IDs. All capture,
Bronze, Silver and measurement artifact checksums passed before/after processing. Retrieval
timestamps do not establish original historical publication or point-in-time availability.

Base `data/exploratory/alpaca_pilot/` is Git-ignored. Explicit selected identities:

| Evidence | Identity | Manifest SHA256 |
| --- | --- | --- |
| Capture | execution=57585dea-5bc1-4b33-bec2-f50c80a08726 | 78e19c9349a3d9e1722aecd8e5d6ccb40adf62d54323d591952d40d06050918d |
| Sep15 Bronze | mlpilot-20260915-f9ea7c7ebdbb/acquisition=5b6158cc-0d4c-4e51-95be-33462c2fc5d3 | 5290978220e763ebc58f6f15b399144e96c9b5aacdc7a7229920e5cb00657002 |
| Oct30 Bronze | mlpilot-20261030-f9ea7c7ebdbb/acquisition=4d874b7c-4b6a-44e3-b45c-599e85b40e93 | b88969dbc0fd6f53a21ee1acc753332adc905be0efbeec491c821cd8602c093e |
| Silver | exploratory-aapl-msft-two-session-v1/run=6f6e41c7-9007-4a56-b077-e8be7385abd2 | 22b959fa870ed1835efc971660cd2e57f0690edd80800ae10cf2405815874226 |
| Measurements | measurements/run=6f6e41c7-9007-4a56-b077-e8be7385abd2 | b132cc7d505bf813b22c2835995d1888a7a9df2234ca3d16f9444040c7c3cef0 |

Each directory contains manifest.json; capture uses exploratory-manifest.json. Bronze paths
are capture/bronze/dataset=.../acquisition=.../. Silver lives under base/silver/dataset=.../.
Earlier successful run a3161089-b61f-4a32-8c1b-9a0b757c13c6 is preserved as comparison evidence.
Selection is by explicit identity, never directory recency. No authority registry changed.

## 8. Files Changed

- scripts/acquire_exploratory_pilot.py — explicitly authorized bounded exploratory capture.
- scripts/process_exploratory_pilot.py — offline native processing and independent comparison.
- tests/integration/test_exploratory_pilot.py — deterministic, credential-free mocked cases.
- docs/results/FIRST_REAL_ALPACA_ACQUISITION.md — actual measured results and evidence pointers.
- docs/handoffs/TASK_FIRST_REAL_ALPACA_ACQUISITION_HANDOFF.md — this complete report.

Raw bodies, private operational approval metadata, manifests, Parquet, logs and generated
verified-pilot-results.json stay under ignored data/. No .env or market artifacts committed.

## 9. Validation Evidence

Before live execution, Linux `pytest -q -p no:cacheprovider` on test_exploratory_pilot,
test_historical_adapter, test_historical_acquisition, test_alpaca_stream and
test_alpaca_stream_review:140 passed in125.97s, zero skips. Tests include raw capture,
retry/rate limits, pagination, missing observations, duplicates, immutable persistence,
permission-before-effects and unmodified production denial. Later Windows wrapper/path
regressions:16 passed in7.45s; Linux wrapper/path plus individual reference:21 passed in14.37s.
Final Linux loader/path/wrapper plus individual reference checks:25 passed in18.49s,
zero skips, including empty/duplicate credential lines without secret-value output.

Ruff check/format passed globally (144 files formatted); strict mypy passed globally
(143 source files), and separately for both operational scripts. pip check passed.
No app/package/config changes justify rebuilding the reviewed wheel or rerunning the full
scientific suite. Existing fast Linux-only CI was preserved. Repository and staged security
scans passed318 candidate/index files; whitespace checks passed. Exact five-file staged
inventory, all17 handoff sections, unchanged source0d0a208f... and committed script bytes
matching executed fingerprints were verified. .env/data are ignored and untracked; no
source/config/workflow/ADR/registry changes were staged. Git delivery is recorded below.
Hosted fast Linux CI completed successfully for implementation b440673b: run47909713881,
Ubuntu checks job146943559649, verified via GitHub API. No Windows job was introduced.
https://github.com/1211882/LABGDD/actions/runs/47909713881
The handoff-only delivery receipt is excluded by the unchanged workflow's paths-ignore.

Executed live exactly once:
`python scripts/acquire_exploratory_pilot.py --execute-exploratory --confirm-account-rights
--operator desktop-41ldujb\deus --approval-reference chat-20261207-exploratory-original-pilot`.
Returned complete/http_attempts2. Credentials and private approval content were not printed.

Offline native runs used existing labgdd-pilot-deployment:review image, network none,
read-only src/config/script mounts and only the exploratory data base writable, with
`process_exploratory_pilot.py --data-root /exploratory
--execution-id 57585dea-5bc1-4b33-bec2-f50c80a08726`. Both completed with matching counts;
canonical and all measurement rows were exactly equal after logical-key sorting.

Corrections: an initial mocked capture exposed non-JSON datetime metadata; canonical
normalization fixed it before live execution. Initial Linux reading could not interpret
Windows separators; the reader was corrected before producing Silver, with escape-path
regressions. Strict typing variable-name collisions were corrected; the finalized processor
was replayed successfully. Initial Spark hostname logging warnings were avoided by localhost
in the replay; no live capture was repeated. A validation serializer lacking Decimal support
was replaced by direct typed-row comparison. No failure was suppressed or raw evidence edited.

## 10. Quantitative Results

AAPL and MSFT each returned390 valid bars on each of2026-09-15 and2026-10-30:1560/1560
slots,100% scheduled coverage. Both sessions [13:30,20:00)UTC; inclusive provider end
19:59:59.999999UTC; IEX/1Min/raw/session-date asof/limit10000/sortasc. Two logical requests,
two HTTP200 attempts, two pages, null terminal tokens, no retries/429/extra entitlement probe.
Received164562 body bytes; written345897 bytes before terminal summary. All original caps
retained:10pages/30attempts/1200s/32MiB receive/128MiB writes/16MiB per response,15s timeout,
5pages/3attempts per page,64KiB diagnostics and64MiB free margin.

Invalid OHLCV/volume, duplicate timestamps, conflicting keys, out-of-session rows, missing
minutes and Silver quarantine counts all0. Silver canonical1560. Returns1560/eligible1556
(4 session boundaries). Rolling6224/eligible5800 (424 insufficient histories). Fixed RV
480/eligible480. Horizon5/15/30/60 eligible rolling1540/1500/1440/1320 and fixed308/100/48/24.
Median fixed RV respectively0.001076197300/0.001915204600/0.002720058153/0.003877989688,
in log-return units. Trailing incomplete fixed windows are excluded, not invented targets.

## 11. Architecture Decisions

No new ADR/framework. User explicitly authorized exploratory research as a separate path;
production gate and ADR026 remain unchanged, ADR027 Proposed. Windows was explicitly selected
in the authorization because protected VM deployment remained unavailable. Existing Linux
image was reused for offline processing, not production infrastructure. Mathematical
eligibility is distinct from Gold publication authority, which remains absent.

## 12. Security and Governance

User confirmed exact scope, operator desktop-41ldujb\deus, V2 output, no additional cost/no
subscription changes and personal academic use/storage without redistribution. Account
rights/cost conditions are USER-ATTESTED; HTTP200 establishes access to these requests only.
[Public bars documentation](https://docs.alpaca.markets/us/reference/stockbars) confirms the
endpoint; [plan documentation](https://docs.alpaca.markets/us/docs/about-market-data-api)
describes IEX access. Private rate allocation was not supplied.
Conservative1Hz pacing and existing bounded429/backoff policy were retained. No trading,
billing/subscription changes, production signing/ledger, API scope expansion, registry
activation, VM password access or privileged installation occurred. No secrets in Git/logs.
Production custody/password/approval limitations are not resolved by this exploratory consent.

## 13. Problems and Limitations

IEX is venue-specific, not consolidated market coverage. Full scheduled slots do not prove
correction finality, original availability or verified historical membership. Two sessions/
two symbols and correlated overlapping windows cannot support a defensible forecasting score.
Strict PIT false; future original-availability/feature-target evidence remains incomplete.
424 rolling warm-up windows and excluded trailing partial fixed windows are explicit.
No model was fitted, no holdout labels inspected. Gold publication is not approved.

## 14. Current Project State

Real exploratory Bronze and unapproved Silver/individual measurements now exist and are
verified. This is real provider evidence, not synthetic tests. Protected production
deployment remains unconfigured; existing approved Bronze/Silver/Gold authority is intact.
Raw/derived evidence stays local and ignored, so a Git clone alone does not contain it.

## 15. Recommended Next Step

Review these measured results and pin the explicit local manifest identities. If further
research is approved, authorize a representative chronological history with sufficient
complete feature/target windows and governed temporal splits/PIT evidence before any model
assessment. Resolve account/cost/membership/correction conditions for that exact future scope.
Do not request this pilot again merely to regenerate a report or use final holdout labels.

## 16. Decisions Requiring Approval

Further acquisition, authoritative publication, production deployment/signing and ML training
require separate authorization. No additional decision is needed to review this completed
exploratory result. The current consent is not signed production authorization or ADR027 acceptance.

## 17. Next-Agent Continuation Instructions

Work only canonical LABGDD/main; read AGENTS, this handoff and results report. Reuse the
explicit execution57585dea-5bc1-4b33-bec2-f50c80a08726 and selected derived run6f6e41c7-
9007-4a56-b077-e8be7385abd2; verify hashes before use. Do not select newest directories,
rewrite raw evidence, rerun live requests, promote registries or pretend strict PIT readiness.
Preserve source0d0a208f..., separate operational script hashes, all frozen publications,
scientific formulas, fast Linux-only CI and LABGDD_NEW. No new milestone automatically.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
