# LABGDD V2: Full Research-Cohort Academic Delivery

December 2026. Exploratory retrospective evidence; not an approved financial publication.

## Abstract

The configured research cohort contains 30 companies in
6 project-defined sectors. The September/October study contains
383,018 canonical IEX minute bars across 42 XNYS sessions. Independently
generated coverage retains missing minutes rather than imputing prices. Native Spark Silver and
individual measurements feed complete-population sector arithmetic and three retrospective
forecasting baselines. This report documents measured engineering and diagnostic results,
without claims of emergence, causal effects, consolidated-market coverage or strict
point-in-time validity.

## Research design and architecture

The modular Python monolith separates configuration, adapters, immutable Bronze, native Spark
canonical Silver, individual measurements, governed publication interfaces and exploratory
reporting. Existing AAPL/MSFT captures were reused, while the other 28 symbols were acquired
under exact separate authorization. Raw provider responses and invalid-observation handling
remain available in private immutable evidence. Inputs are explicitly pinned, with no
latest-directory discovery. The native financial engines and accepted v2.0.0 definitions were
reused. Completed exploratory output does not become an approved publication.

The declared six-sector classification comes from config/project.toml. It is not independently
verified historical listing or sector evidence. Study dates exclude September 14 and all
November holdout dates. Original bar-availability and correction finality are unknown.

## Acquisition and independent coverage

Each configured company has 16,380 scheduled minutes in this study. Missingness is evaluated per
company/session on the XNYS UTC calendar, independently of observed bars. IEX absence is
venue-specific and does not prove exchange-wide absence. No missing price or return was filled
with zero.

| Company | Sector | Expected | Observed | Missing |
| --- | --- | --- | --- | --- |
| AAPL | Technology | 16380 | 16379 | 1 |
| ABBV | Healthcare | 16380 | 10955 | 5425 |
| AMD | Technology | 16380 | 15259 | 1121 |
| BA | Aerospace | 16380 | 13298 | 3082 |
| BAC | Financials | 16380 | 16235 | 145 |
| COP | Energy | 16380 | 12827 | 3553 |
| CVX | Energy | 16380 | 12558 | 3822 |
| GD | Defense | 16380 | 10096 | 6284 |
| GE | Aerospace | 16380 | 14517 | 1863 |
| GOOGL | Technology | 16380 | 16357 | 23 |
| GS | Financials | 16380 | 11337 | 5043 |
| HEI | Aerospace | 16380 | 5395 | 10985 |
| HII | Defense | 16380 | 5548 | 10832 |
| JNJ | Healthcare | 16380 | 12914 | 3466 |
| JPM | Financials | 16380 | 15310 | 1070 |
| LLY | Healthcare | 16380 | 11159 | 5221 |
| LMT | Defense | 16380 | 8253 | 8127 |
| MRK | Healthcare | 16380 | 13936 | 2444 |
| MS | Financials | 16380 | 13325 | 3055 |
| MSFT | Technology | 16380 | 16303 | 77 |
| NOC | Defense | 16380 | 8173 | 8207 |
| NVDA | Technology | 16380 | 16377 | 3 |
| OXY | Energy | 16380 | 16006 | 374 |
| PFE | Healthcare | 16380 | 15435 | 945 |
| RTX | Defense | 16380 | 11115 | 5265 |
| SLB | Energy | 16380 | 16127 | 253 |
| TDG | Aerospace | 16380 | 10714 | 5666 |
| TXT | Aerospace | 16380 | 7851 | 8529 |
| V | Financials | 16380 | 15374 | 1006 |
| XOM | Energy | 16380 | 13885 | 2495 |

## Financial definitions and complete-sector eligibility

Individual close-to-close log returns are log(P_t/P_previous), within a symbol and session.
Fixed-window realized variance is the sum of squared returns; realized volatility is its square
root. Rolling volatility uses the accepted sample standard deviation over H valid consecutive
returns for H in 5, 15, 30 and 60 minutes.

The exact rebalanced equal-weight portfolio log return is log(sum(exp(r_i))/N), implemented by
the numerically stable equivalent log1p(mean(expm1(r_i))). It is distinct from the
mean-log-return proxy. All five declared members are required for an eligible sector window.
Pairwise correlation needs each complete pair history with nonconstant vectors; undefined metric
states remain separate. HHI uses realized-variance shares with the full-population denominator;
effective breadth is (1-HHI)/(1-1/N). Unverified historical applicability cannot satisfy strict
historical mode.

| Sector | Windows | Eligible |
| --- | --- | --- |
| Aerospace | 5040 | 17 |
| Defense | 5040 | 5 |
| Energy | 5040 | 296 |
| Financials | 5040 | 405 |
| Healthcare | 5040 | 107 |
| Technology | 5040 | 3109 |

The eligible counts above refer to declared-research eligibility only. Missing constituent
histories keep financial outputs null; observed existence, financial completeness and historical
applicability are separate states. This is not a sector-forecasting, calibration or emergence
experiment.

## Retrospective machine-learning methodology

Twelve accepted features use symbol/session-local history with four HAR lag inputs. Models are
persistence, a training-only mean and HAR-type OLS. Training ends before October 17; validation
is October 19-30. Targets must finish within their assigned session and chronological split.
Means/scales and model coefficients use training rows only. Evaluation uses the intersection of
valid predictions from the models at each horizon. Pooled MAE and RMSE are computed from
underlying paired errors, not averages of per-company RMSE. Sector-grouped errors describe
individual forecasts grouped by declared sector; they are not sector portfolio predictions.

| Model | H | Paired samples | MAE | RMSE |
| --- | --- | --- | --- | --- |
| intraday_har_ols | 5 | 22477 | 0.0003881146 | 0.00056383418 |
| intraday_har_ols | 15 | 20603 | 0.0004870858 | 0.00070672154 |
| intraday_har_ols | 30 | 18229 | 0.00057305959 | 0.00083531993 |
| intraday_har_ols | 60 | 14634 | 0.00072601753 | 0.0010561271 |
| persistence | 5 | 22477 | 0.00049459713 | 0.00071582089 |
| persistence | 15 | 20603 | 0.00058995351 | 0.00085932883 |
| persistence | 30 | 18229 | 0.00072360488 | 0.0010428659 |
| persistence | 60 | 14634 | 0.0012645452 | 0.0019818515 |
| training_mean | 5 | 22477 | 0.00052336651 | 0.00076885435 |
| training_mean | 15 | 20603 | 0.00077778099 | 0.001125334 |
| training_mean | 30 | 18229 | 0.00099202933 | 0.001418733 |
| training_mean | 60 | 14634 | 0.0012220256 | 0.0016568951 |

The feature export contains 1,965,600 candidate rows, including
289,705 financially complete retrospective candidates.
Prediction export contains 227,829 model rows. Original information
availability is unknown: strict point-in-time eligibility is zero. No November holdout labels
were accessed. These diagnostics are not final-test performance, independent economic
significance or investment advice.

## Validation and reproducibility

This report was generated only after artifact checksums, independent coverage arithmetic,
eligible-sector population checks, prediction error/pooled-symbol-sector metric reconciliation,
feature availability flags and holdout exclusions passed. Native Spark/reference parity is
checked separately and recorded in the handoff. No result is inferred from implementation
completion alone.

Selected export manifest: C:\Users\Deus\Documents\LABGDD\data\exploratory\cohort_delivery\run=9da4ab9d-1446-41e1-8c80-0338dc842916\manifest.json

SHA-256: 13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220

Run python -m scripts.prepare_cohort_submission --manifest <exact-export-manifest> --sha256
<verified-hash>, then the reviewed rendering script. Use the existing native Power BI builder
with the same pinned export. Private raw data and execution evidence remain outside Git and are
not licensed for redistribution.

## Evaluation availability by company

Paired validation diagnostics exist for 21 companies. The following companies have real market observations but no eligible paired validation samples under the unchanged history/target rules: ABBV, COP, GD, HEI, HII, LMT, NOC, TDG, TXT. Their missing diagnostics must remain unavailable, not zero error. Sector-grouped diagnostic tables use the eligible company samples in each declared sector and do not imply five-member portfolio forecasting.

## Power BI and delivery governance

The native model uses company, sector, date, horizon and model dimensions. Relationships use the
declared mapping and one-direction filtering. Provider coverage denominators include requested
minutes, while research expectations are separately exposed. Financial sector measures are BLANK
when ineligible or when multiple window identities are aggregated. Native refresh, DAX
reconciliation and any PBIX reopening must be verified separately; report generation does not
establish those stages.

## Limitations and conclusion

The study is a bounded venue-specific September/October sample with project-defined,
historically unverified membership. Sparse observations reduce long-horizon and
complete-population eligibility unevenly by sector. No imputation, protected holdout scoring,
threshold calibration, emergence detection, new authoritative sector publication or real-time
performance claim is made. The evidence supports reproducible engineering and retrospective
diagnostics within those limits.

## References

Financial measurement specification v2.0.0: docs/architecture/MEASUREMENTS.md.

Data/temporal contracts: docs/architecture/DATA_CONTRACTS.md.

Configured cohort delivery: docs/architecture/COHORT_DELIVERY.md.

Alpaca Market Data plans: https://docs.alpaca.markets/us/docs/about-market-data-api (verified
December 8, 2026).
