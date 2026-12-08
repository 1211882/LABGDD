# Original historical pilot: real exploratory Alpaca results

December 8 follow-up: the original evidence below is preserved and reused. The separately
authorized 40-session addition is documented in [extended real results](REAL_DATA_RESULTS.md),
[ML diagnostics](ML_BASELINE_RESULTS.md) and the
[delivery reproduction guide](../delivery/REPRODUCTION_GUIDE.md). No original artifact or
approved registry was replaced.

2026-12-07. **SUCCESS: 1560 real observations, verified Bronze and native Spark processing.**
These are exploratory research results, not approved production captures or financial authority.
Earlier September14 evidence is separate and was neither reacquired nor modified.

## Acquisition and coverage

The user explicitly authorized this exact exploratory scope, operator
`desktop-41ldujb\deus`, V2-owned output, zero additional cost/no subscription changes and
personal academic storage/use without redistribution. Account rights are user-attested;
HTTP200 verifies access to these actual requests, not independent licensing/billing evidence.
Credentials were loaded from the ignored project .env into the acquisition process only.

| Date | Symbol | Expected minutes | Real bars | Missing | Coverage |
| --- | --- | ---: | ---: | ---: | ---: |
| 2026-09-15 | AAPL | 390 | 390 | 0 | 100% |
| 2026-09-15 | MSFT | 390 | 390 | 0 | 100% |
| 2026-10-30 | AAPL | 390 | 390 | 0 | 100% |
| 2026-10-30 | MSFT | 390 | 390 | 0 | 100% |

Both XNYS sessions are [13:30,20:00)UTC; provider-inclusive end19:59:59.999999UTC.
IEX/1Min/raw, session-date asof, limit10000, sortasc. Exactly **2 logical requests,
2 HTTP attempts, 2 HTTP200 responses and 2 pages**, terminal tokens null. No retries,
429s, separate account/trading probes or paid requests. Received164562 response-body bytes;
cumulative writes before terminal summary345897 bytes. Caps retained:10pages/30attempts/
1200s/32MiB receive/128MiB writes,16MiB per response,15s timeout,5pages/3attempts per page,
64KiB diagnostic reserve and64MiB free margin. Dispatches were throttled to at most1/second.
The account-specific rate limit was not supplied; it was not inferred from a subscription.

Quality: **0 invalid OHLCV, invalid volume, duplicates, conflicts or out-of-session rows**.
Raw attempt bodies equal stored Bronze response bytes. Original observation identities,
request parameters, retrieval/event timestamps, calendar provenance and checksums are retained.
All1560 observation identities were independently reconstructed from acquisition/page/symbol/
ordinal/body-checksum provenance and matched stored IDs.
All capture/child manifests and artifact hashes passed verification; invalid observations
would have been retained, not filled or silently discarded.

## Actual processing results

Native Linux Spark4.3.0 produced1560 canonical Silver rows; quarantine/duplicate/missing
counts are0. Existing individual measurement2.0.0 functions produced:

| Output | Rows | Eligible | Ineligible reason |
| --- | ---: | ---: | --- |
| Returns | 1560 | 1556 | 4 session boundaries |
| Rolling sample SD | 6224 | 5800 | 424 insufficient-history windows |
| Fixed realized volatility | 480 | 480 | None among complete windows |

| Horizon | Eligible rolling rows | Fixed RV rows | Median fixed RV, log-return units |
| ---: | ---: | ---: | ---: |
| 5 | 1540 | 308 | 0.001076197300 |
| 15 | 1500 | 100 | 0.001915204600 |
| 30 | 1440 | 48 | 0.002720058153 |
| 60 | 1320 | 24 | 0.003877989688 |

Close-to-close returns use log(Ct/Ct-1), rolling volatility uses sample SD, and fixed
RV=sqrt(sum(r²)); no annualization or invented minutes. Sessions reset history. Trailing
incomplete fixed windows are excluded. Python/Spark returns, eligibility/reasons, rolling
SD and fixed RV matched all four horizons, maximum absolute error3.087265686152474e-16
(tolerances abs1e-12/rel1e-10). An offline replay produced exactly equal logical canonical
and measurement rows. All output checksums passed. Two-session pilot processing is bounded;
the scalar comparison is explicitly limited to1560 canonical bars.

## Exact evidence and selection

Base: `data/exploratory/alpaca_pilot/`. No files beneath it are committed.

| Evidence | Explicit identity | Manifest SHA256 |
| --- | --- | --- |
| Capture | execution=57585dea-5bc1-4b33-bec2-f50c80a08726 | 78e19c9349a3d9e1722aecd8e5d6ccb40adf62d54323d591952d40d06050918d |
| Sep15 Bronze | mlpilot-20260915-f9ea7c7ebdbb / acquisition=5b6158cc-0d4c-4e51-95be-33462c2fc5d3 | 5290978220e763ebc58f6f15b399144e96c9b5aacdc7a7229920e5cb00657002 |
| Oct30 Bronze | mlpilot-20261030-f9ea7c7ebdbb / acquisition=4d874b7c-4b6a-44e3-b45c-599e85b40e93 | b88969dbc0fd6f53a21ee1acc753332adc905be0efbeec491c821cd8602c093e |
| Selected Silver | exploratory-aapl-msft-two-session-v1 / run=6f6e41c7-9007-4a56-b077-e8be7385abd2 | 22b959fa870ed1835efc971660cd2e57f0690edd80800ae10cf2405815874226 |
| Selected measurements | measurements/run=6f6e41c7-9007-4a56-b077-e8be7385abd2 | b132cc7d505bf813b22c2835995d1888a7a9df2234ca3d16f9444040c7c3cef0 |

The two child Bronze manifests are under the capture's bronze/dataset=.../acquisition=.../.
Silver is under silver/dataset=.../run=.../. Each directory contains manifest.json.
Earlier successful processing run a3161089-b61f-4a32-8c1b-9a0b757c13c6 is preserved as replay
comparison evidence. Selection above is explicit, never newest-directory discovery.
The immutable Windows capture uses host-relative child paths; the Linux reader normalizes
separators with traversal guards without rewriting captured evidence.

## Limits and next research requirement

Gold arithmetic eligibility is satisfied for the reported rows under declared research
membership; **Gold publication authority and strict historical PIT eligibility are not**.
No Gold publisher/registry activation occurred. ADR027 remains Proposed and protected
production execution remains blocked; the VM was not provisioned or used for credentialed
capture. Authorized Windows capture and existing network-disabled Linux processing were used.

IEX is venue-specific;100% scheduled slots do not prove consolidated coverage or correction
finality. Listing/sector membership remains unverified. Capture-now timestamps do not prove
original publication/availability. Overlapping windows and horizons are not independent
samples. No forecasting score, fitting, holdout labels or final-holdout access occurred.
Meaningful ML requires a separately authorized representative chronological history, adequate
complete feature/target windows, governed point-in-time evidence and validated temporal
splits before any model assessment.

Public references: [historical bars](https://docs.alpaca.markets/us/reference/stockbars),
[subscription/feed/rate documentation](https://docs.alpaca.markets/us/docs/about-market-data-api).
Public plan limits do not establish this account's private contract or rate allocation.
