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

The session-level, representation-sensitivity and sector-comparability statistics in this part are VERIFIED descriptive recalculations from stored paired forecasts. No models were fitted to produce these statistics and no data acquired. Supplementary refits are separately identified later. Input: data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json, SHA-256 13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220. The 21 input artifact hashes were checked and all 321 original aggregate metric records reconciled. The 227,829 prediction rows form 75,943 shared samples across three models.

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


## Supplementary expanding walk-forward refits

Verified December 9, 2026. All errors below are unannualized RV units multiplied by 1000; gains are percentages. P = Persistence; T = Training Mean; HAR = intraday_har_ols. This analysis uses the same fixed 383,018-bar, 30-company, six-sector export and does not replace the original October 19-30 evaluation.

The fold rule was fixed before fitting: start with 20 complete study sessions, validate on the next five, expand training by five, and attach a final remainder smaller than five to the last block. The 42-date inventory supports four folds, with 22 disjoint validation dates. Entire sessions separate training targets from validation; all targets finish within their own XNYS session. Every fold refits the existing four-RV OLS regressors, training-only scaler and training mean. No warm-up, eligibility or missingness rule was relaxed.

| Fold | Training dates | Train sessions | Validation dates | Val sessions |
| --- | --- | --- | --- | --- |
| 1 | 2026-09-01 to 2026-09-30 | 20 | 2026-10-01 to 2026-10-07 | 5 |
| 2 | 2026-09-01 to 2026-10-07 | 25 | 2026-10-08 to 2026-10-14 | 5 |
| 3 | 2026-09-01 to 2026-10-14 | 30 | 2026-10-15 to 2026-10-21 | 5 |
| 4 | 2026-09-01 to 2026-10-21 | 35 | 2026-10-22 to 2026-10-30 | 7 |

| Fold | H | Train n | Paired n | Companies | P MAE | T MAE | HAR MAE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | 37921 | 9687 | 15 | 0.431477 | 0.451243 | 0.345598 |
| 2 | 5 | 47608 | 10820 | 18 | 0.459419 | 0.457527 | 0.360267 |
| 3 | 5 | 58428 | 10954 | 21 | 0.489718 | 0.487461 | 0.372397 |
| 4 | 5 | 69382 | 16258 | 20 | 0.504783 | 0.536384 | 0.398952 |
| 1 | 15 | 34736 | 8967 | 15 | 0.512951 | 0.653423 | 0.431391 |
| 2 | 15 | 43703 | 9950 | 16 | 0.580354 | 0.662660 | 0.474536 |
| 3 | 15 | 53653 | 9986 | 19 | 0.562204 | 0.697389 | 0.448002 |
| 4 | 15 | 63639 | 14973 | 20 | 0.601428 | 0.798781 | 0.504984 |
| 1 | 30 | 30600 | 8094 | 13 | 0.630052 | 0.836271 | 0.504666 |
| 2 | 30 | 38694 | 8928 | 14 | 0.800479 | 0.869070 | 0.625649 |
| 3 | 30 | 47622 | 8799 | 18 | 0.668283 | 0.869033 | 0.513420 |
| 4 | 30 | 56421 | 13351 | 18 | 0.731043 | 1.025640 | 0.596458 |
| 1 | 60 | 23892 | 6706 | 10 | 1.111829 | 1.075485 | 0.603724 |
| 2 | 60 | 30598 | 7239 | 12 | 1.455977 | 1.165547 | 0.873313 |
| 3 | 60 | 37837 | 6974 | 15 | 1.158934 | 1.041111 | 0.613076 |
| 4 | 60 | 44811 | 10870 | 13 | 1.280502 | 1.283348 | 0.768447 |

| Fold | H | P RMSE | T RMSE | HAR RMSE | HAR/P MAE gain % | HAR/T MAE gain % |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | 0.590518 | 0.578574 | 0.469538 | 19.90 | 23.41 |
| 2 | 5 | 0.695645 | 0.660294 | 0.560832 | 21.58 | 21.26 |
| 3 | 5 | 0.691461 | 0.725868 | 0.524700 | 23.96 | 23.60 |
| 4 | 5 | 0.727204 | 0.790550 | 0.584003 | 20.97 | 25.62 |
| 1 | 15 | 0.688582 | 0.817655 | 0.573253 | 15.90 | 33.98 |
| 2 | 15 | 1.006156 | 0.973837 | 0.819177 | 18.23 | 28.39 |
| 3 | 15 | 0.799196 | 1.052107 | 0.613430 | 20.31 | 35.76 |
| 4 | 15 | 0.867761 | 1.156960 | 0.742052 | 16.04 | 36.78 |
| 1 | 30 | 0.842515 | 1.026745 | 0.661537 | 19.90 | 39.65 |
| 2 | 30 | 1.335991 | 1.275936 | 1.101197 | 21.84 | 28.01 |
| 3 | 30 | 0.941554 | 1.329836 | 0.693017 | 23.17 | 40.92 |
| 4 | 30 | 1.047469 | 1.463391 | 0.884897 | 18.41 | 41.85 |
| 1 | 60 | 1.563250 | 1.269326 | 0.786678 | 45.70 | 43.87 |
| 2 | 60 | 2.200445 | 1.691472 | 1.540939 | 40.02 | 25.07 |
| 3 | 60 | 1.682732 | 1.508419 | 0.789556 | 47.10 | 41.11 |
| 4 | 60 | 2.061663 | 1.753517 | 1.147373 | 39.99 | 40.12 |

All 16 fold/horizon fits are COMPLETE; all three models share exactly the reported paired n and zero additional exclusions. HAR has the lowest pooled MAE and RMSE in all 16 cells. The strongest MAE gains are at H60, but the second fold has substantially higher errors than the first/third. Changes in dates, company composition and realized volatility preclude attributing this to a single cause or declaring statistically significant period differences.

The original evaluation was already observed. Fold 3 validates on October 19-21 among other dates; fold 4 trains on those dates and validates October 22-30. These are supplementary exploratory refits, not a pristine test, independent replication, prospective performance or strict point-in-time evidence. Training sets overlap, validation targets overlap within sessions, and rows/companies are dependent.

## Non-Technology and company heterogeneity

| H | Non-Tech n range | HAR/P gain % range | HAR/T gain % range |
| --- | --- | --- | --- |
| 5 | 3326-6720 | 21.19-25.05 | 15.14-23.70 |
| 15 | 2873-5812 | 18.53-25.10 | 23.56-36.72 |
| 30 | 2381-4719 | 22.77-30.25 | 23.73-44.51 |
| 60 | 1703-3238 | 38.23-56.24 | 21.80-45.89 |

Non-Technology is an evaluation slice of the same pooled fitted model, not leave-sector-out retraining. HAR wins its aggregate slice in all cells but does not win every company. Examples: JNJ loses to Persistence in fold 4 at H5 and H15; XOM loses to Persistence H15 and Training Mean H30 in fold 4; PFE loses to Training Mean at H60 in folds 3/4. The full fold/company/sector metrics and sample counts are in ML_SPRINT_RESULTS.json. Sparse groups must not be interpreted as robust rankings. Sector-grouped individual forecast errors are not predictions of sector-portfolio volatility.

## Original-prediction residual diagnostics

No original forecasts or fitted parameters changed. Signed error = prediction minus realized target; negative values mean underprediction. Absolute-error quantiles and signed-error quantiles are descriptive empirical distributions, not confidence bounds. Each model/horizon uses the original identical paired sample population.

| H | Model | n | Bias | Median AE | 95th AE | 5th signed | 95th signed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | HAR | 22477 | -0.022019 | 0.286291 | 1.110044 | -1.015111 | 0.652117 |
| 5 | persistence | 22477 | 0.007497 | 0.350950 | 1.441599 | -1.071199 | 1.086257 |
| 5 | training_mean | 22477 | -0.076317 | 0.399496 | 1.506004 | -1.506004 | 0.714993 |
| 15 | HAR | 20603 | -0.039974 | 0.360781 | 1.402862 | -1.305214 | 0.796090 |
| 15 | persistence | 20603 | 0.065435 | 0.416853 | 1.700139 | -1.178827 | 1.359980 |
| 15 | training_mean | 20603 | -0.115976 | 0.593672 | 2.305967 | -2.305967 | 1.053273 |
| 30 | HAR | 18229 | -0.044731 | 0.423515 | 1.654216 | -1.542956 | 0.953699 |
| 30 | persistence | 18229 | 0.218972 | 0.511358 | 2.058276 | -1.217050 | 1.804161 |
| 30 | training_mean | 18229 | -0.116674 | 0.763046 | 2.835148 | -2.835148 | 1.369001 |
| 60 | HAR | 14634 | -0.039860 | 0.526727 | 2.140179 | -2.044221 | 1.159075 |
| 60 | persistence | 14634 | 0.793113 | 0.850411 | 3.791582 | -1.371909 | 3.614776 |
| 60 | training_mean | 14634 | -0.058630 | 0.967833 | 3.364147 | -3.364147 | 1.771092 |

HAR's near-zero pooled bias hides systematic conditional errors: it overpredicts the lowest realized-target quartile and underpredicts the highest at all horizons. Its Q4 bias x1000 is -0.529059/-0.623029/-0.743822/-0.980807 at H5/15/30/60. Realized-target regimes are strictly ex post diagnostic labels, never features or deployable decisions. Q1 at H5/15/30 favors Persistence over HAR by MAE; Training Mean wins Q3 at all four horizons. Historical-lag-RV60 Q4 HAR MAE x1000 rises to 0.565181/0.704690/0.808588/0.965740. Historical-RV60 Q1 H60 Persistence (0.567698) narrowly beats HAR (0.569127).

Intraday bins use minutes elapsed since XNYS open: [0,90), [90,180), [180,270), [270,390]. The existing 60-minute history requirement means early bins do not cover the session's first hour. H60 in the final bin favors Persistence MAE 0.781395 over HAR 0.886930; HAR bias there is -0.573714. No inference from unmatched bin populations or overlapping horizons is made. Quartile cutoffs use eligible original training rows through October 16 only; ties move to the higher regime and evaluation regimes need not have equal counts.

Top-five absolute-error rows per model/horizon (60 private rows, potentially repeated samples) retain exact sample IDs, forecast/target clocks, all twelve original features, original prediction fields and the pinned feature/prediction/model file keys. They involve AMD, BA, GE, MRK, MSFT, NVDA and RTX on five October dates; they are examples, not evidence of provider faults or causal event attribution.

## Boundaries and reproduction

Ridge was omitted to prioritize verified P0 refits, diagnostics and the delivery handoff. No new dependency, architecture, acquisition, November label access, threshold calibration, financial publication or production training approval was introduced. Production ML gates, original export and known-good native PBIX remain intact. Historical availability and provider correction finality remain unknown; declared sector membership is not verified history.

Run `python -m scripts.ml_improvement_sprint` from the canonical repository with the existing ingestion/scientific dependencies. It verifies all 21 pinned export artifacts, fails closed on temporal/eligibility violations, creates a fresh private identity and writes aggregate JSON to docs/results/ML_SPRINT_RESULTS.json. Do not select private runs by recency. Private source export requires permitted local academic access and is not in Git. Synthetic leakage/replay tests: `python -m pytest -q tests/unit/test_ml_improvement_sprint.py`.


## Fixed-split pooled versus company-specific HAR

Verified December 10, 2026. This comparison uses stored forecasts only: zero models refitted and no observations acquired. It is separate from the four-fold walk-forward study. Both experiments train September 1-October 16 and validate October 19-30. These dates were already observed; this is exploratory retrospective evidence, not an untouched test, statistical-significance result or prospective generalization claim.

All 120 company/horizon attempts remain visible: 61 have valid individual models, 59 retain NULL results and exact reasons. Completion remains H5=18, H15=17, H30=15, H60=11 companies. Blocked reasons are 54 insufficient independent training sessions, three insufficient training rows and two unavailable validation populations. No pooled forecast replaces a missing individual forecast.

The comparison validates immutable input/artifact hashes and a shared source export identity, reconstructs exact sample IDs, rejects duplicate forecasts and requires equal company, sector, horizon, session, UTC origin, target end and target value. Every forecast is also checked against its original eligible feature/target row and session close. Only the intersection of each source's original paired-eligible samples is scored.

There are 75,943 original pooled HAR forecasts and 74,856 individual HAR forecasts: 74,856 exact matches, 1,087 pooled-only records and zero individual-only records. Of the pooled-only rows, 1,082 belong to cases without an eligible individual model and five are excluded V H60 samples. Shared coverage is 98.57% of pooled HAR rows; this percentage does not imply 30-company model availability. No inconsistent matched evidence was accepted.

Errors below are MAE/RMSE multiplied by 1000 in unannualized RV units. Individual MAE gain = 100*(pooled MAE - individual MAE)/pooled MAE; negative means individual is worse. A zero pooled MAE gives an undefined (NULL) percentage. Aggregate errors are recalculated on the exact shared rows, not copied from unmatched original totals.

| H | Companies | Shared n | Pooled MAE/RMSE | Individual MAE/RMSE | Individual MAE gain % | Individual/pooled wins |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 18 | 22267 | 0.385578/0.558340 | 0.393509/0.581243 | -2.06 | 8/10 |
| 15 | 17 | 20373 | 0.485078/0.703749 | 0.511923/0.820226 | -5.53 | 7/10 |
| 30 | 15 | 18051 | 0.572094/0.834026 | 0.585527/0.874158 | -2.35 | 7/8 |
| 60 | 11 | 14165 | 0.697579/0.994266 | 0.734910/1.048157 | -5.35 | 9/2 |

Individual HAR wins 31 company/horizon cases by MAE, pooled HAR wins 30, with no ties. Nevertheless, pooled HAR has lower observation-weighted MAE and RMSE at all four horizons. At H60, individual wins nine of 11 companies but loses substantially on V and OXY; win counts do not measure error magnitude or sample weight. Equal-company MAE also favors pooled at every horizon in this sample. No universal benefit of specialization is established.

## Specialization limitations

Sparse-training groups lose substantially to pooling at every horizon. At least 1,000 eligible training rows yields small gains at H5/H15/H30 but not H60. High raw coverage is not equivalent to adequate complete-history training data; it does not guarantee specialization gains. MS H15, GS H15 and V H60 are prominent losses. Overfitting is a possible explanation, not a demonstrated diagnosis: no training-error curves or new independent test were produced. See docs/results/POOLED_VS_COMPANY_HAR.md and its JSON for all 120 cases, exact missingness and sensitivity results. Do not select or tune models from these observed winners and describe the result as pristine testing.
