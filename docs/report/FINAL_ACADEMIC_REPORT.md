# LABGDD V2: reproducible financial data engineering delivery

December 8, 2026. A delivery synthesis of existing architecture, mathematical contracts and
real results. The immutable reference audit is preserved. Normative definitions remain in
`docs/architecture/MEASUREMENTS.md`, `DATA_CONTRACTS.md` and accepted decisions. This bounded
delivery validates individual-series engineering, not emergent-sector conclusions.

## Scope and implementation

A modular Python monolith separates domain/configuration, Alpaca adapters, immutable Bronze,
native Spark Silver/individual measurements, explicit publication governance and ML research
utilities. The sprint reuses those implementations for real exploratory AAPL/MSFT history
and adds exports, retrospective baselines and observable historical replay. Existing
authority registries remain unchanged; local completion never means publication approval.
No Kafka, Spark streaming or production deployment was added.

```mermaid
flowchart LR
  A[Authorized historical REST] --> B[Immutable exploratory Bronze]
  B --> C[Native Spark canonical Silver]
  C --> D[Individual measurement arithmetic]
  D --> E[Financially complete candidates]
  E --> F[Counterfactual retrospective diagnostics]
  D --> G[Local reporting exports]
  F --> G
  C --> H[Bounded historical replay]
  H --> I[Prometheus and Grafana]
```

The diagram describes exploratory execution. It grants no publication authority.

The research classification remains 30 symbols/six project-defined sectors. The delivery
sample contains two Technology symbols over 42 September–October 2026 XNYS dates, excluding
September 14. It cannot support complete-sector portfolios, sector correlations, sector HHI,
effective breadth, sector forecasting or emergence claims. Historical listing/classification
applicability remains independently unverified.

## Acquisition and quality

The exact 40 new-session inventory was separately authorized for IEX/1Min/raw, one pair of
symbols/session, no additional cost/subscription changes and personal academic use. Existing
September 15/October 30 captures were reused. Forty HTTP attempts produced 31,122 new bars;
combined 32,682 of 32,760 scheduled minutes. AAPL lacks one minute, MSFT 77. Unique original
observations and lineage are retained; there is no imputation or hidden zero-fill.
Event, retrieval and unknown original availability times are distinct. Included sessions
are [13:30,20:00)UTC; calendar provenance is exchange_calendars 4.11.2. This data window does
not exercise a DST change; broader calendar regressions belong to existing tests.
Venue-specific absence does not prove that the entire market did not trade.

Bronze preserves original responses and invalid-observation evidence if present. IDs derive
from acquisition, page, symbol, ordinal and response digest. All 31,122 reconstructed new
IDs matched stored IDs. Native Silver has no invalid/quarantined/duplicate rows. Immutable
artifacts remain local and unapproved; licensing/no-extra-cost rights are user-attested.

## Financial definitions and independent verification

Measurement specification 2.0.0 is unchanged. For consecutive valid within-session closes,
`r_t=log(C_t/C_(t-1))`. Rolling volatility is H-return sample standard deviation with H−1
denominator. Fixed RV is `sqrt(sum(r_t²))` over complete aligned windows, unannualized.
Session starts, missing closes, gaps and incomplete windows retain null eligibility/reasons.
H={5,15,30,60} are separate estimands, not additive measures.

Native Spark produced 32,760 return slots (32,521 eligible), 130,704 rolling rows (115,538
eligible), and 10,080 fixed windows (9,827 eligible). Python comparisons covered all outputs,
including nullability and reasons. Maximum numerical error was 3.762723639610943e-16 at
abs1e-12/rel1e-10 tolerances. UTC physical Parquet and manifest checksums were verified.

## Retrospective ML demonstration

Twelve existing trailing features and four forward RV horizons are exported. Warm-up needs
60 consecutive eligible returns. Features end at origin; eligible targets follow it and stay in the
same session. Out-of-session candidate slots are excluded, with null targets. Of 131,040 slots, 87,457 are financially complete. Original historical
availability clocks are unknown: all strict-PIT flags are false and availability fields
null. Existing approved ML/publication gates are unchanged. An explicit operational flag
enables counterfactual diagnostics assuming bar-close knowledge; it does not assert actual
historical availability or fabricate synthetic lineage for real observations.

Training uses 32 sessions through October 16; validation uses 10 dates October 19–30.
Both symbols share chronological boundaries; train labels end before October 17 and the
weekend gap exceeds H60. No random split, future preprocessing, tuning, November read or
final-test score. Persistence, training mean and intraday HAR OLS (four standardized trailing
RV inputs) produce 64,032 predictions. Preprocessing uses training only; comparisons use
identical paired samples. No negative predictions were clipped; invalid ones would cause
joint exclusion. HAR has lower observed MAE at all four horizons in this sample. Actual
MAE/RMSE and per-symbol counts are in `../results/ML_BASELINE_RESULTS.md` and
`../results/FINAL_DELIVERY_EVIDENCE.json`.

These are descriptive retrospective diagnostics. Overlapping validation labels, serial
dependence, two correlated symbols and one short regime preclude reliable statistical,
causal or deployment conclusions. No independent final holdout result is reported.

## Replay, observability and reporting

A finite producer/consumer replay uses original real bars, a 64-slot queue and actual
receipt/completion clocks. It processes 1,560 unique bars and rejects 15 deliberately injected
copies; conflict/error fixtures fail closed. It is not a live Alpaca connection.
Prometheus scrapes actual snapshots and current exporter heartbeat. Grafana provisions a
clearly labeled local dashboard for counts, backlog, backpressure, latency and success.
Ports bind loopback, anonymous access is Viewer-only, and credentials are not mounted.
Replay throughput includes artificial consumer delay and is not a production benchmark.

Exports contain quality, UTC returns/volatility, candidates, paired predictions/errors,
comparisons and dimensions. M/DAX and star-schema instructions support Power BI Desktop.
Desktop2.160.1233.0 subsequently imported/refreshed a native PBIP. A saved-and-reopened
PBIX has not yet been independently verified. Row-level exports and SVG
figures remain private/local; repository documents contain aggregates.
Three additional 1600×900 scientific PNGs use the existing .NET Charting renderer with UTC
axes and 325 paired AAPL H5 validation observations on October 19 per model. The HAR overlay
was visually inspected. They remain local with their own immutable input/checksum manifest;
the rendering command is in the reproduction guide.

## Limitations and delivery outcome

The verified result is a reproducible engineering demonstration over real venue-specific
history with preserved missingness, native/scalar financial parity, transparent retrospective
baselines and observable replay. It does not establish production trust, independent signing
custody, correction finality, original PIT availability, six-sector completeness, model
generalization or emergence. November labels remain isolated. No production authorization,
registry activation or real financial publication occurred.

Final submission should pair this synthesis with reconciled local BI pages, actual Grafana
replay evidence, exact manifest/source fingerprints and the complete validation handoff.
Further research needs separately reviewed data/evaluation authority.

## Big Data scope and technology choices

The engineering problem combines time-indexed OHLCV, missing/revised observations, temporal
membership and reproducible transformations. Historical batch supports bounded, independently
checkable recomputation; immutable Parquet permits columnar typed storage and checksum audits.
Bronze retains provider observations/responses, Silver resolves canonical bar identity/quality,
and exploratory Gold applies versioned measurements. Completion and external authority are separate.
Spark is retained for compatibility with the validated pipeline and future scale. The present
32682-bar sample is small: it does not demonstrate distributed-scale necessity, cluster speedup,
production throughput, or superiority over a local Python calculation. Scalar Python is the
independent numerical reference, not a purported distributed execution engine.

## Genuine WebSocket implementation and bounded live evidence

The preserved reference audit describes historical batch and real-time streaming.
A thin exploratory WebSocket adapter now connects only to Alpaca v2 IEX and subscribes
only to approved AAPL/MSFT minute bars. It reuses canonical OHLCV validation; records
event/arrival times separately; retains invalid bars, numeric-equivalent duplicates,
conflicting revisions and out-of-order events without imputing or assuming revision order.
Queues, reconnects, frames/events, elapsed time and storage are bounded. Cancellation,
sanitized error codes and mode-labelled metrics support controlled shutdown and audit.
No authoritative Bronze/Gold publication, streaming analytics or inference is performed.

Offline protocol fixtures and a real loopback WebSocket server test rejection,
interruption/reconnection, duplicates, malformed input, backpressure/overflow and cancellation.
These are synthetic messages, distinct from real historical replay and genuine live data.

The user separately authorized one IEX AAPL/MSFT session and attested entitlement,
personal academic use and no additional cost. December8,21:10:04-21:12:04UTC:
one actual TLS/WebSocket connection authenticated and confirmed the requested subscription.
The120-second capture received3control frames and0bars; XNYS regular trading had closed
at21:00UTC. This verifies genuine connectivity/authentication/subscription, not reception
of live financial observations or live financial parity. No automatic repeat was made.
A separate9-panel Grafana dashboard exposes actual connection and simulated-event counters.
Event age includes bar aggregation/market age and must not be interpreted as network latency.
The original real-time objective is partially demonstrated; live bar reception during a
separately authorized active session and the course's exact acceptance remain unresolved.

## BI validation and native-authoring limitation

An independent offline audit matched immutable manifests, physical Parquet and all exported
financial values; checked every candidate's feature/label intervals and financial eligibility;
recomputed training-only means/scales; reconstructed predictions from stored model coefficients;
and recalculated all36 per-symbol/aggregate MAE/RMSE comparisons. No coefficient was refitted.
The model has32training/10validation sessions and zero additional paired exclusions. This validates
the stored arithmetic and lineage. Subsequent native DAX results are recorded below;
none of these checks establishes statistical significance.

Power BI Desktop2.160.1233.0 imported, refreshed and saved the prepared native PBIP:
15tables,26single-direction many-to-one relationships,20guarded measures and4pages.
All128native DAX contexts matched pinned expectations at max(1e-12,abs(expected)*1e-10)
tolerance, including mixed-horizon/model BLANK guards. Another84symbol/date contexts
reconciled observed/expected/missing minutes. Nulls remain null; UTC timestamps normalize
before Desktop removes timezone metadata. ALL comparisons do not represent a third symbol.

A saved-and-reopened PBIX has not been independently verified. The user's reported PBIX
was not found at the supplied folder, which contains LABGDD.pbip. Final chart rendering,
slicer interactions, theme acceptance and native Save As/reopen remain human checks.
Native numeric validation does not certify every visual. No PBIX or screenshot is fabricated.

## Demonstration evidence and submission qualifications

The observability stop/start cycle was executed; Grafana became unreachable after stop and
was restarted from the existing configuration. The replay and panel queries are independently
checked in this QA task. Browser screenshot launch was rejected by automatic approval review
as blocked by policy; no Grafana screenshot is fabricated or claimed. Actual API evidence and
versioned dashboard configuration support a live local demonstration.

The native Word technical report and PDF are generated from this Markdown using installed
Word16, with tables and verified figures. No pre-existing DOCX/PDF was found in the canonical
project; no historical report, bibliography or immutable audit was overwritten. Institutional
format/template, author details and examiner acceptance still require final human review.
Derived row-level BI data remains local/private; Git contains recipes and aggregate evidence.
The submission is an engineering demonstration with explicit live-bar/PBIX/visual-acceptance/PIT gaps,
not proof that every original research ambition has been completed.


## Verified quantitative results

| Evidence | Count | Interpretation |
| --- | ---: | --- |
| Real canonical bars | 32682 | 32760 scheduled minus 78 absent |
| Eligible returns | 32521 | Session starts and missingness excluded |
| Eligible rolling SD | 115538 | Four distinct horizons |
| Eligible fixed RV | 9827 | Complete windows only |
| Prediction rows | 64032 | Three model kinds, four horizons |
| Strict-PIT rows | 0 | Original availability unknown |
| New delivery authorities | 0 | Existing approved registries remain populated |

| H | Paired n/model | Model | MAE | RMSE |
| ---: | ---: | --- | ---: | ---: |
| 5 | 5848 | persistence | 0.0003681900 | 0.0005033661 |
| 5 | 5848 | training_mean | 0.0003685107 | 0.0005063740 |
| 5 | 5848 | intraday_har_ols | 0.0002947515 | 0.0004197018 |
| 15 | 5597 | persistence | 0.0004329766 | 0.0005950447 |
| 15 | 5597 | training_mean | 0.0005172876 | 0.0006881115 |
| 15 | 5597 | intraday_har_ols | 0.0003668501 | 0.0005098788 |
| 30 | 5264 | persistence | 0.0005262928 | 0.0007178265 |
| 30 | 5264 | training_mean | 0.0006692729 | 0.0008660075 |
| 30 | 5264 | intraday_har_ols | 0.0004403127 | 0.0006029191 |
| 60 | 4635 | persistence | 0.0009287974 | 0.0013753043 |
| 60 | 4635 | training_mean | 0.0008730702 | 0.0010807000 |
| 60 | 4635 | intraday_har_ols | 0.0005826470 | 0.0007841818 |

## References and reproduction

The provider documents inclusive boundaries and continuation-token pagination:
[Alpaca historical bars](https://docs.alpaca.markets/us/reference/stockbars).
The intraday HAR-type demonstration uses several trailing RV scales; it is an adaptation,
not the original daily/weekly/monthly model or its empirical findings. See Corsi (2009),
*A Simple Approximate Long-Memory Model of Realized Volatility*, Journal of Financial
Econometrics 7(2), 174–196,
[doi:10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
Monitoring follows [Prometheus scraping](https://prometheus.io/docs/prometheus/latest/getting_started/)
and [Grafana provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/).
Exact commands and evidence selections are in [the reproduction guide](../delivery/REPRODUCTION_GUIDE.md).
These references do not independently verify this project's measurements or account rights.
