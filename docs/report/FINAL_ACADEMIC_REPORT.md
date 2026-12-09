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


## Session-level scientific strengthening

All results below are VERIFIED descriptive recalculations from stored paired forecasts. No models were fitted and no data acquired. Input: data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json, SHA-256 13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220. The 21 input artifact hashes were checked and all 321 original aggregate metric records reconciled. The 227,829 prediction rows form 75,943 shared samples across three models.

P = Persistence; T = Training Mean. Error/difference columns marked x1000 are displayed in milli-RV units. Positive baseline-minus-HAR loss differences favor HAR. Daily percentages are 100*(1-HAR daily MAE/baseline daily MAE); their median is not the pooled percentage improvement.

| H | Baseline | HAR winning days / 10 | Median daily reduction % | Mean daily loss difference x1000 | Descriptive bootstrap range x1000 |
| --- | --- | --- | --- | --- | --- |
| 5 | persistence | 10 | 20.75 | 0.104984 | 0.096631 to 0.113766 |
| 5 | training_mean | 10 | 25.01 | 0.133673 | 0.112550 to 0.155624 |
| 15 | persistence | 10 | 17.45 | 0.102944 | 0.087672 to 0.122510 |
| 15 | training_mean | 10 | 36.95 | 0.287954 | 0.244048 to 0.334345 |
| 30 | persistence | 10 | 22.05 | 0.153299 | 0.119661 to 0.194297 |
| 30 | training_mean | 10 | 44.28 | 0.416780 | 0.342540 to 0.493825 |
| 60 | persistence | 10 | 44.93 | 0.555235 | 0.410712 to 0.716312 |
| 60 | training_mean | 10 | 44.83 | 0.498650 | 0.395693 to 0.610427 |

The bootstrap resamples ten whole validation sessions with replacement (20,000 replicates, seed 20261209), preserving the paired cross-section and overlapping origins inside each day. The estimand is the equal-session mean absolute-loss difference, not observation-weighted pooled improvement. Linear 2.5/97.5 percentiles are descriptive ranges conditional on these ten dates. Cross-day independence/exchangeability and population coverage are unproven; overlapping targets and cross-company dependence prevent treating minute rows as independent trials. All ten observed daily effects are positive, so positive bootstrap support is not independent confirmation of significance. No p-values, conventional statistical-significance claim, prospective skill or strict PIT validity are established.

## Representation sensitivity

| H | Represented companies | Pooled P | Pooled T | Pooled HAR | Equal-company P | Equal-company T | Equal-company HAR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 21 | 0.494597 | 0.523367 | 0.388115 | 0.657137 | 0.719363 | 0.497784 |
| 15 | 21 | 0.589954 | 0.777781 | 0.487086 | 0.795506 | 1.174473 | 0.630884 |
| 30 | 21 | 0.723605 | 0.992029 | 0.573060 | 1.135066 | 1.608029 | 0.740911 |
| 60 | 16 | 1.264545 | 1.222026 | 0.726018 | 2.307486 | 2.169256 | 1.047761 |

All MAEs above are x1000. Equal-company averages exclude unavailable scores, not observations.

| H | n | P MAE | T MAE | HAR MAE | HAR reduction vs P % | HAR reduction vs T % |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 9750 | 0.569900 | 0.584920 | 0.441102 | 22.60 | 24.59 |
| 15 | 8465 | 0.701665 | 0.887076 | 0.553088 | 21.17 | 37.65 |
| 30 | 6882 | 0.866041 | 1.153531 | 0.633372 | 26.87 | 45.09 |
| 60 | 4766 | 1.670808 | 1.440143 | 0.773334 | 53.71 | 46.30 |

## Sector comparability limitation

| Sector | H5 | H15 | H30 | H60 |
| --- | --- | --- | --- | --- |
| Aerospace | 17/3234 (0.526%) | 0/1050 (0.000%) | 0/504 (0.000%) | 0/252 (0.000%) |
| Defense | 5/3234 (0.155%) | 0/1050 (0.000%) | 0/504 (0.000%) | 0/252 (0.000%) |
| Energy | 286/3234 (8.844%) | 10/1050 (0.952%) | 0/504 (0.000%) | 0/252 (0.000%) |
| Financials | 376/3234 (11.626%) | 25/1050 (2.381%) | 4/504 (0.794%) | 0/252 (0.000%) |
| Healthcare | 105/3234 (3.247%) | 2/1050 (0.190%) | 0/504 (0.000%) | 0/252 (0.000%) |
| Technology | 2309/3234 (71.398%) | 545/1050 (51.905%) | 189/504 (37.500%) | 66/252 (26.190%) |

Equal-company MAE averages represented company MAEs with equal weight; a company with one sample receives the same weight as a company with thousands. It does not impute scores for excluded companies or balance company composition across dates. Non-Technology is an evaluation slice of the existing full-cohort pooled models, not retraining without Technology and not unseen-sector generalization. Sector-grouped individual errors are not portfolio predictions.

HAR is not universally best: Training Mean wins Healthcare H60; Persistence wins XOM H15 and LLY H30; Training Mean wins XOM H30 and PFE H60 by MAE. Small samples such as Defense H60 (one RTX forecast) cannot justify comparative scientific conclusions.

Original feature/target availability remains unknown, all strict PIT flags false, and November holdout untouched. IEX missing bars do not prove market-wide absence. Research classification and provider correction finality remain unverified. Only one common eligible six-sector H5 window exists, and none at H15/H30/H60; unmatched sector averages cannot establish a robust ranking.

Full daily MAEs, company/horizon sample counts, Technology error contributions and sector-group loss differences are in docs/results/SCIENTIFIC_STRENGTHENING.md and its numeric JSON companion. Eight defense answers are in docs/report/SCIENTIFIC_DEFENSE.md.
