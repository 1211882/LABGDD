# LABGDD V2: Scientific strengthening of the fixed retrospective evaluation

December 9, 2026.

All results below are VERIFIED descriptive recalculations from stored paired forecasts. No models were fitted and no data acquired. Input: data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json, SHA-256 13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220. The 21 input artifact hashes were checked and all 321 original aggregate metric records reconciled. The 227,829 prediction rows form 75,943 shared samples across three models.

P = Persistence; T = Training Mean. Error/difference columns marked x1000 are displayed in milli-RV units. Positive baseline-minus-HAR loss differences favor HAR. Daily percentages are 100*(1-HAR daily MAE/baseline daily MAE); their median is not the pooled percentage improvement.

## Daily paired results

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

| H | Session | n/model | P MAE | T MAE | HAR MAE | P-HAR | T-HAR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 2026-10-19 | 2178 | 0.425215 | 0.424799 | 0.318426 | 0.106789 | 0.106374 |
| 5 | 2026-10-20 | 2283 | 0.551824 | 0.589285 | 0.421202 | 0.130622 | 0.168082 |
| 5 | 2026-10-21 | 1758 | 0.412043 | 0.437233 | 0.329243 | 0.082800 | 0.107990 |
| 5 | 2026-10-22 | 2840 | 0.523536 | 0.548246 | 0.402425 | 0.121111 | 0.145821 |
| 5 | 2026-10-23 | 2195 | 0.484419 | 0.575623 | 0.383218 | 0.101201 | 0.192405 |
| 5 | 2026-10-26 | 1816 | 0.440128 | 0.422428 | 0.345701 | 0.094427 | 0.076728 |
| 5 | 2026-10-27 | 2212 | 0.530668 | 0.601684 | 0.421864 | 0.108804 | 0.179820 |
| 5 | 2026-10-28 | 2252 | 0.539640 | 0.561368 | 0.435447 | 0.104193 | 0.125922 |
| 5 | 2026-10-29 | 2049 | 0.437518 | 0.465936 | 0.349562 | 0.087956 | 0.116374 |
| 5 | 2026-10-30 | 2894 | 0.543109 | 0.548387 | 0.431175 | 0.111934 | 0.117212 |
| 15 | 2026-10-19 | 1985 | 0.455724 | 0.598980 | 0.368908 | 0.086815 | 0.230072 |
| 15 | 2026-10-20 | 2052 | 0.693020 | 0.895843 | 0.521235 | 0.171786 | 0.374608 |
| 15 | 2026-10-21 | 1593 | 0.516599 | 0.645148 | 0.419579 | 0.097020 | 0.225569 |
| 15 | 2026-10-22 | 2645 | 0.604958 | 0.807345 | 0.480293 | 0.124665 | 0.327051 |
| 15 | 2026-10-23 | 2047 | 0.578495 | 0.899949 | 0.485191 | 0.093303 | 0.414758 |
| 15 | 2026-10-26 | 1671 | 0.531794 | 0.599372 | 0.404909 | 0.126885 | 0.194463 |
| 15 | 2026-10-27 | 2015 | 0.625562 | 0.904833 | 0.538788 | 0.086774 | 0.366045 |
| 15 | 2026-10-28 | 2032 | 0.694993 | 0.895343 | 0.616569 | 0.078424 | 0.278774 |
| 15 | 2026-10-29 | 1905 | 0.524681 | 0.685103 | 0.441988 | 0.082693 | 0.243115 |
| 15 | 2026-10-30 | 2658 | 0.624533 | 0.768542 | 0.543455 | 0.081079 | 0.225088 |
| 30 | 2026-10-19 | 1744 | 0.532043 | 0.752553 | 0.413764 | 0.118280 | 0.338789 |
| 30 | 2026-10-20 | 1727 | 0.895025 | 1.132355 | 0.594986 | 0.300039 | 0.537368 |
| 30 | 2026-10-21 | 1407 | 0.680057 | 0.781420 | 0.515801 | 0.164257 | 0.265620 |
| 30 | 2026-10-22 | 2373 | 0.702096 | 0.995150 | 0.534603 | 0.167494 | 0.460547 |
| 30 | 2026-10-23 | 1849 | 0.666412 | 1.210320 | 0.557616 | 0.108796 | 0.652704 |
| 30 | 2026-10-26 | 1497 | 0.596986 | 0.757600 | 0.456602 | 0.140384 | 0.300998 |
| 30 | 2026-10-27 | 1799 | 0.842327 | 1.165813 | 0.658097 | 0.184230 | 0.507716 |
| 30 | 2026-10-28 | 1743 | 0.999875 | 1.258027 | 0.824462 | 0.175413 | 0.433566 |
| 30 | 2026-10-29 | 1721 | 0.589922 | 0.888299 | 0.482411 | 0.107511 | 0.405888 |
| 30 | 2026-10-30 | 2369 | 0.715415 | 0.913429 | 0.648825 | 0.066591 | 0.264604 |
| 60 | 2026-10-19 | 1431 | 0.923950 | 0.946134 | 0.505674 | 0.418276 | 0.440459 |
| 60 | 2026-10-20 | 1200 | 1.663670 | 1.226005 | 0.672965 | 0.990705 | 0.553040 |
| 60 | 2026-10-21 | 1133 | 1.118905 | 0.931997 | 0.639596 | 0.479309 | 0.292401 |
| 60 | 2026-10-22 | 1943 | 0.962657 | 1.066321 | 0.563401 | 0.399256 | 0.502920 |
| 60 | 2026-10-23 | 1493 | 1.314710 | 1.599983 | 0.728487 | 0.586223 | 0.871497 |
| 60 | 2026-10-26 | 1234 | 1.010624 | 0.961414 | 0.544686 | 0.465938 | 0.416728 |
| 60 | 2026-10-27 | 1476 | 1.785614 | 1.488665 | 0.803625 | 0.981988 | 0.685040 |
| 60 | 2026-10-28 | 1367 | 1.525354 | 1.765202 | 1.291051 | 0.234303 | 0.474151 |
| 60 | 2026-10-29 | 1375 | 1.318282 | 1.129544 | 0.626224 | 0.692057 | 0.503320 |
| 60 | 2026-10-30 | 1982 | 1.163109 | 1.105752 | 0.858811 | 0.304298 | 0.246941 |

## Observation-weighted and equal-company MAE

| H | Represented companies | Pooled P | Pooled T | Pooled HAR | Equal-company P | Equal-company T | Equal-company HAR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 21 | 0.494597 | 0.523367 | 0.388115 | 0.657137 | 0.719363 | 0.497784 |
| 15 | 21 | 0.589954 | 0.777781 | 0.487086 | 0.795506 | 1.174473 | 0.630884 |
| 30 | 21 | 0.723605 | 0.992029 | 0.573060 | 1.135066 | 1.608029 | 0.740911 |
| 60 | 16 | 1.264545 | 1.222026 | 0.726018 | 2.307486 | 2.169256 | 1.047761 |

## Non-Technology evaluation

| H | n | P MAE | T MAE | HAR MAE | HAR reduction vs P % | HAR reduction vs T % |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 9750 | 0.569900 | 0.584920 | 0.441102 | 22.60 | 24.59 |
| 15 | 8465 | 0.701665 | 0.887076 | 0.553088 | 21.17 | 37.65 |
| 30 | 6882 | 0.866041 | 1.153531 | 0.633372 | 26.87 | 45.09 |
| 60 | 4766 | 1.670808 | 1.440143 | 0.773334 | 53.71 | 46.30 |

## Representation and selection

| H | Total n | Technology n | Technology sample share % |
| --- | --- | --- | --- |
| 5 | 22477 | 12727 | 56.62 |
| 15 | 20603 | 12138 | 58.91 |
| 30 | 18229 | 11347 | 62.25 |
| 60 | 14634 | 9868 | 67.43 |

Technology contribution to pooled absolute loss and MSE below. RMSE itself is nonlinear and is not additively decomposed.

| H | Model | Share of absolute loss % | Share of squared loss / MSE % |
| --- | --- | --- | --- |
| 5 | persistence | 50.02 | 43.52 |
| 5 | training_mean | 51.52 | 43.56 |
| 5 | intraday_har_ols | 50.70 | 47.07 |
| 15 | persistence | 51.13 | 43.16 |
| 15 | training_mean | 53.14 | 43.23 |
| 15 | intraday_har_ols | 53.35 | 49.73 |
| 30 | persistence | 54.82 | 45.83 |
| 30 | training_mean | 56.10 | 44.38 |
| 30 | intraday_har_ols | 58.27 | 54.05 |
| 60 | persistence | 56.97 | 40.17 |
| 60 | training_mean | 61.62 | 50.70 |
| 60 | intraday_har_ols | 65.31 | 62.54 |

| Company | Declared sector | H5 n | H15 n | H30 n | H60 n |
| --- | --- | --- | --- | --- | --- |
| AAPL | Technology | 3184 | 3074 | 2909 | 2579 |
| ABBV | Healthcare | 0 | 0 | 0 | 0 |
| AMD | Technology | 577 | 469 | 356 | 196 |
| BA | Aerospace | 495 | 394 | 265 | 117 |
| BAC | Financials | 2220 | 2064 | 1853 | 1484 |
| COP | Energy | 0 | 0 | 0 | 0 |
| CVX | Energy | 95 | 65 | 33 | 3 |
| GD | Defense | 0 | 0 | 0 | 0 |
| GE | Aerospace | 756 | 623 | 492 | 309 |
| GOOGL | Technology | 3118 | 2998 | 2818 | 2458 |
| GS | Financials | 29 | 19 | 4 | 0 |
| HEI | Aerospace | 0 | 0 | 0 | 0 |
| HII | Defense | 0 | 0 | 0 | 0 |
| JNJ | Healthcare | 109 | 85 | 64 | 34 |
| JPM | Financials | 242 | 210 | 172 | 112 |
| LLY | Healthcare | 30 | 20 | 5 | 0 |
| LMT | Defense | 0 | 0 | 0 | 0 |
| MRK | Healthcare | 296 | 196 | 80 | 0 |
| MS | Financials | 157 | 100 | 41 | 0 |
| MSFT | Technology | 2664 | 2523 | 2355 | 2056 |
| NOC | Defense | 0 | 0 | 0 | 0 |
| NVDA | Technology | 3184 | 3074 | 2909 | 2579 |
| OXY | Energy | 1535 | 1381 | 1166 | 851 |
| PFE | Healthcare | 501 | 393 | 257 | 100 |
| RTX | Defense | 85 | 60 | 31 | 1 |
| SLB | Energy | 1978 | 1804 | 1576 | 1195 |
| TDG | Aerospace | 0 | 0 | 0 | 0 |
| TXT | Aerospace | 0 | 0 | 0 | 0 |
| V | Financials | 1149 | 1017 | 839 | 560 |
| XOM | Energy | 73 | 34 | 4 | 0 |

Excluded from every horizon: ABBV, COP, GD, HEI, HII, LMT, NOC, TDG, TXT. Missing scores remain null, not zero MAE.

## Sector-group differences (individual forecasts; x1000)

| Sector group | H | n | P-HAR MAE | T-HAR MAE |
| --- | --- | --- | --- | --- |
| Aerospace | 5 | 1251 | 0.186947 | 0.300844 |
| Defense | 5 | 85 | 0.635118 | 0.711614 |
| Energy | 5 | 3681 | 0.134942 | 0.119412 |
| Financials | 5 | 3797 | 0.091682 | 0.089859 |
| Healthcare | 5 | 936 | 0.131501 | 0.197261 |
| Technology | 5 | 12727 | 0.089387 | 0.128689 |
| Aerospace | 15 | 1017 | 0.262413 | 0.765035 |
| Defense | 15 | 60 | 1.242898 | 1.859260 |
| Energy | 15 | 3284 | 0.155702 | 0.301134 |
| Financials | 15 | 3410 | 0.090888 | 0.189930 |
| Healthcare | 15 | 694 | 0.136891 | 0.433764 |
| Technology | 15 | 12138 | 0.070990 | 0.260503 |
| Aerospace | 30 | 757 | 0.355264 | 1.178275 |
| Defense | 30 | 31 | 4.553261 | 3.301160 |
| Energy | 30 | 2779 | 0.238913 | 0.531456 |
| Financials | 30 | 2909 | 0.143559 | 0.288518 |
| Healthcare | 30 | 406 | 0.269930 | 0.663131 |
| Technology | 30 | 11347 | 0.100737 | 0.357598 |
| Aerospace | 60 | 426 | 2.007227 | 1.383627 |
| Defense | 60 | 1 | 5.541876 | 7.673402 |
| Energy | 60 | 2049 | 1.144334 | 0.854837 |
| Financials | 60 | 2156 | 0.406611 | 0.394218 |
| Healthcare | 60 | 134 | 1.457837 | -0.153575 |
| Technology | 60 | 9868 | 0.365165 | 0.413515 |

## Complete five-member sector-window eligibility

| Sector | H5 | H15 | H30 | H60 |
| --- | --- | --- | --- | --- |
| Aerospace | 17/3234 (0.526%) | 0/1050 (0.000%) | 0/504 (0.000%) | 0/252 (0.000%) |
| Defense | 5/3234 (0.155%) | 0/1050 (0.000%) | 0/504 (0.000%) | 0/252 (0.000%) |
| Energy | 286/3234 (8.844%) | 10/1050 (0.952%) | 0/504 (0.000%) | 0/252 (0.000%) |
| Financials | 376/3234 (11.626%) | 25/1050 (2.381%) | 4/504 (0.794%) | 0/252 (0.000%) |
| Healthcare | 105/3234 (3.247%) | 2/1050 (0.190%) | 0/504 (0.000%) | 0/252 (0.000%) |
| Technology | 2309/3234 (71.398%) | 545/1050 (51.905%) | 189/504 (37.500%) | 66/252 (26.190%) |

## Interpretation and limitations

Equal-company MAE averages represented company MAEs with equal weight; a company with one sample receives the same weight as a company with thousands. It does not impute scores for excluded companies or balance company composition across dates. Non-Technology is an evaluation slice of the existing full-cohort pooled models, not retraining without Technology and not unseen-sector generalization. Sector-grouped individual errors are not portfolio predictions.

HAR is not universally best: Training Mean wins Healthcare H60; Persistence wins XOM H15 and LLY H30; Training Mean wins XOM H30 and PFE H60 by MAE. Small samples such as Defense H60 (one RTX forecast) cannot justify comparative scientific conclusions.

Original feature/target availability remains unknown, all strict PIT flags false, and November holdout untouched. IEX missing bars do not prove market-wide absence. Research classification and provider correction finality remain unverified. Only one common eligible six-sector H5 window exists, and none at H15/H30/H60; unmatched sector averages cannot establish a robust ranking.

## Reproduction

Run `python -m scripts.strengthen_science` in the canonical repository with the reviewed environment. It verifies pinned inputs, creates a fresh private science identity and refreshes the aggregate JSON companion. Run `python -m pytest -q tests/unit/test_scientific_strengthening.py` for weighting/pairing/bootstrap guards. No Spark rerun, fit or market request occurs.
