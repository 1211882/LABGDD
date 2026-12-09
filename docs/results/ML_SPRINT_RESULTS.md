# One-day ML improvement sprint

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
