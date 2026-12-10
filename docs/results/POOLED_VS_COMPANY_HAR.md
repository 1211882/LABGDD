# Pooled versus company-specific HAR: exact paired comparison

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

## Training support, coverage and interpretation

Group thresholds were fixed in the analysis code before inspecting results: fewer than 1,000 versus at least 1,000 eligible training rows; less than 90% versus at least 90% observed scheduled minutes over the fixed study period. Raw bar coverage and complete feature/target availability are different quantities. They do not prove historical information availability.

| H | Group | Companies | Shared n | Pooled MAE | Individual MAE | Individual gain % | I/P wins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | training_support:under1000 | 7 | 1915 | 0.625955 | 0.729647 | -16.57 | 1/6 |
| 5 | training_support:atleast1000 | 11 | 20352 | 0.362960 | 0.361880 | 0.30 | 7/4 |
| 5 | raw_coverage:under90pct | 7 | 1915 | 0.625955 | 0.729647 | -16.57 | 1/6 |
| 5 | raw_coverage:atleast90pct | 11 | 20352 | 0.362960 | 0.361880 | 0.30 | 7/4 |
| 15 | training_support:under1000 | 6 | 1366 | 0.885352 | 1.322987 | -49.43 | 0/6 |
| 15 | training_support:atleast1000 | 11 | 19007 | 0.456311 | 0.453633 | 0.59 | 7/4 |
| 15 | raw_coverage:under90pct | 6 | 1366 | 0.885352 | 1.322987 | -49.43 | 0/6 |
| 15 | raw_coverage:atleast90pct | 11 | 19007 | 0.456311 | 0.453633 | 0.59 | 7/4 |
| 30 | training_support:under1000 | 6 | 1937 | 0.772763 | 0.932169 | -20.63 | 1/5 |
| 30 | training_support:atleast1000 | 9 | 16114 | 0.547973 | 0.543858 | 0.75 | 6/3 |
| 30 | raw_coverage:under90pct | 4 | 841 | 1.170299 | 1.362811 | -16.45 | 0/4 |
| 30 | raw_coverage:atleast90pct | 11 | 17210 | 0.542862 | 0.547543 | -0.86 | 7/4 |
| 60 | training_support:under1000 | 3 | 851 | 1.025264 | 1.483607 | -44.70 | 2/1 |
| 60 | training_support:atleast1000 | 8 | 13314 | 0.676634 | 0.687055 | -1.54 | 7/1 |
| 60 | raw_coverage:under90pct | 0 | 0 | NULL | NULL | NULL | 0/0 |
| 60 | raw_coverage:atleast90pct | 11 | 14165 | 0.697579 | 0.734910 | -5.35 | 9/2 |

Low-training-support aggregate individual MAE is worse at every horizon: 16.57%,49.43%,20.63%,44.70% higher than pooled at H5/15/30/60. Better-supported training groups show small individual MAE gains at H5/15/30 (0.30%,0.59%,0.75%), but lose 1.54% at H60. High-raw-coverage groups gain 0.30%/0.59% at H5/H15 and lose 0.86%/5.35% at H30/H60. There are no matched low-raw-coverage H60 companies; that group is unavailable, not zero error. These are associations in changing company populations, not causal coverage effects or formal threshold calibration.

Examples illustrate heterogeneity: PFE H60 improves 31.83% with 251 training rows and 100 validation samples, while MS H15 worsens 595.62% with 51 training rows/100 validation samples; GS H15 worsens 267.13% with 23/19; V H60 worsens 158.63% with 476/555. Such extreme losses under sparse support are consistent with unstable specialized fits, but overfitting is not established without stored training errors, learning curves or independent evaluation. Those were not generated because this task prohibits unnecessary retraining and uses existing forecasts only.

Do not select a per-company model using these already observed validation winners and call it a pristine test. Dependence between overlapping targets, common dates, venue-specific missingness, historically unverified membership and unknown information/correction availability remain limitations. The data do not establish significance, causality, live predictive skill or trading profitability.


## Complete company/horizon inventory

| Company | H | Status | Shared n | Pooled MAE/RMSE | Individual MAE/RMSE | Gain % | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AAPL | 5 | MATCHED | 3184 | 0.281408/0.374444 | 0.277013/0.373193 | 1.56 | - |
| AAPL | 15 | MATCHED | 3074 | 0.356805/0.450393 | 0.343493/0.444796 | 3.73 | - |
| AAPL | 30 | MATCHED | 2909 | 0.433575/0.543244 | 0.413433/0.530956 | 4.65 | - |
| AAPL | 60 | MATCHED | 2579 | 0.571526/0.695797 | 0.532922/0.681174 | 6.75 | - |
| ABBV | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| ABBV | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| ABBV | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| ABBV | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| AMD | 5 | MATCHED | 577 | 0.793139/1.102512 | 0.765657/1.070375 | 3.47 | - |
| AMD | 15 | MATCHED | 469 | 1.146280/1.539777 | 1.070411/1.455642 | 6.62 | - |
| AMD | 30 | MATCHED | 356 | 1.460207/1.836654 | 1.370914/1.732681 | 6.12 | - |
| AMD | 60 | MATCHED | 196 | 2.316935/2.746122 | 2.033800/2.482378 | 12.22 | - |
| BA | 5 | MATCHED | 495 | 0.724705/1.067558 | 0.753866/1.099389 | -4.02 | - |
| BA | 15 | MATCHED | 394 | 1.072630/1.544762 | 1.116213/1.647401 | -4.06 | - |
| BA | 30 | MATCHED | 265 | 1.679134/2.340662 | 1.722229/2.476447 | -2.57 | - |
| BA | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| BAC | 5 | MATCHED | 2220 | 0.328673/0.422296 | 0.324208/0.419645 | 1.36 | - |
| BAC | 15 | MATCHED | 2064 | 0.403295/0.509655 | 0.395066/0.504750 | 2.04 | - |
| BAC | 30 | MATCHED | 1853 | 0.454687/0.571478 | 0.443780/0.559758 | 2.40 | - |
| BAC | 60 | MATCHED | 1484 | 0.471762/0.585025 | 0.462300/0.574642 | 2.01 | - |
| COP | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | validation_unavailable |
| COP | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_training_rows |
| COP | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| COP | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| CVX | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_training_rows |
| CVX | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| CVX | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| CVX | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| GD | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| GD | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| GD | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| GD | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| GE | 5 | MATCHED | 756 | 0.580303/0.789337 | 0.644689/0.877038 | -11.10 | - |
| GE | 15 | MATCHED | 623 | 0.752315/0.975163 | 0.896241/1.154002 | -19.13 | - |
| GE | 30 | MATCHED | 492 | 0.902099/1.140314 | 0.930234/1.262126 | -3.12 | - |
| GE | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| GOOGL | 5 | MATCHED | 3118 | 0.333186/0.480203 | 0.333620/0.482235 | -0.13 | - |
| GOOGL | 15 | MATCHED | 2998 | 0.417489/0.617022 | 0.421245/0.625405 | -0.90 | - |
| GOOGL | 30 | MATCHED | 2818 | 0.522247/0.772648 | 0.524069/0.779618 | -0.35 | - |
| GOOGL | 60 | MATCHED | 2458 | 0.695095/0.992886 | 0.683056/0.993403 | 1.73 | - |
| GS | 5 | MATCHED | 29 | 0.465111/0.618394 | 0.762655/0.853649 | -63.97 | - |
| GS | 15 | MATCHED | 19 | 0.376237/0.529335 | 1.381268/1.413823 | -267.13 | - |
| GS | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| GS | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| HEI | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| HEI | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| HEI | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| HEI | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| HII | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| HII | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| HII | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| HII | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| JNJ | 5 | MATCHED | 109 | 0.430529/0.520819 | 0.830291/0.970213 | -92.85 | - |
| JNJ | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| JNJ | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| JNJ | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| JPM | 5 | MATCHED | 242 | 0.291563/0.367383 | 0.282948/0.361252 | 2.95 | - |
| JPM | 15 | MATCHED | 210 | 0.259196/0.313723 | 0.257687/0.311941 | 0.58 | - |
| JPM | 30 | MATCHED | 172 | 0.225448/0.278300 | 0.218903/0.265966 | 2.90 | - |
| JPM | 60 | MATCHED | 112 | 0.226528/0.274420 | 0.220635/0.277720 | 2.60 | - |
| LLY | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| LLY | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| LLY | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| LLY | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| LMT | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| LMT | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| LMT | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| LMT | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| MRK | 5 | MATCHED | 296 | 0.730167/1.036716 | 1.011305/1.510675 | -38.50 | - |
| MRK | 15 | MATCHED | 196 | 1.066289/1.442601 | 1.233897/1.797568 | -15.72 | - |
| MRK | 30 | MATCHED | 80 | 1.162847/1.519081 | 2.865612/3.669589 | -146.43 | - |
| MRK | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | validation_unavailable |
| MS | 5 | MATCHED | 157 | 0.514658/0.715594 | 0.529155/0.815478 | -2.82 | - |
| MS | 15 | MATCHED | 100 | 0.725395/0.889077 | 5.046009/5.615576 | -595.62 | - |
| MS | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_training_rows |
| MS | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| MSFT | 5 | MATCHED | 2664 | 0.321022/0.471360 | 0.317023/0.473939 | 1.25 | - |
| MSFT | 15 | MATCHED | 2523 | 0.411042/0.587439 | 0.398620/0.592012 | 3.02 | - |
| MSFT | 30 | MATCHED | 2355 | 0.503402/0.695933 | 0.487589/0.704186 | 3.14 | - |
| MSFT | 60 | MATCHED | 2056 | 0.709487/0.928983 | 0.678127/0.932947 | 4.42 | - |
| NOC | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| NOC | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| NOC | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| NOC | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| NVDA | 5 | MATCHED | 3184 | 0.369092/0.532971 | 0.369651/0.532045 | -0.15 | - |
| NVDA | 15 | MATCHED | 3074 | 0.465330/0.667438 | 0.465509/0.663694 | -0.04 | - |
| NVDA | 30 | MATCHED | 2909 | 0.566907/0.827745 | 0.568676/0.823673 | -0.31 | - |
| NVDA | 60 | MATCHED | 2579 | 0.714811/1.128361 | 0.709855/1.119419 | 0.69 | - |
| OXY | 5 | MATCHED | 1535 | 0.387813/0.502497 | 0.400085/0.515380 | -3.16 | - |
| OXY | 15 | MATCHED | 1381 | 0.452752/0.581047 | 0.494074/0.617687 | -9.13 | - |
| OXY | 30 | MATCHED | 1166 | 0.475675/0.622493 | 0.616787/0.743289 | -29.67 | - |
| OXY | 60 | MATCHED | 851 | 0.588968/0.781312 | 1.102595/1.272003 | -87.21 | - |
| PFE | 5 | MATCHED | 501 | 0.350235/0.435406 | 0.343207/0.435570 | 2.01 | - |
| PFE | 15 | MATCHED | 393 | 0.448972/0.624585 | 0.436842/0.596567 | 2.70 | - |
| PFE | 30 | MATCHED | 257 | 0.607737/0.855745 | 0.546714/0.745450 | 10.04 | - |
| PFE | 60 | MATCHED | 100 | 1.145233/1.367061 | 0.780691/0.955727 | 31.83 | - |
| RTX | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| RTX | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| RTX | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| RTX | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| SLB | 5 | MATCHED | 1978 | 0.523852/0.699334 | 0.522285/0.690776 | 0.30 | - |
| SLB | 15 | MATCHED | 1804 | 0.693795/0.910885 | 0.673155/0.880961 | 2.97 | - |
| SLB | 30 | MATCHED | 1576 | 0.829089/1.098213 | 0.770615/1.037553 | 7.05 | - |
| SLB | 60 | MATCHED | 1195 | 1.085618/1.398036 | 1.020984/1.294137 | 5.95 | - |
| TDG | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| TDG | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| TDG | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| TDG | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| TXT | 5 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| TXT | 15 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| TXT | 30 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| TXT | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |
| V | 5 | MATCHED | 1149 | 0.310612/0.401535 | 0.323830/0.421022 | -4.26 | - |
| V | 15 | MATCHED | 1017 | 0.373082/0.481651 | 0.419670/0.536262 | -12.49 | - |
| V | 30 | MATCHED | 839 | 0.424829/0.539179 | 0.618571/0.761200 | -45.60 | - |
| V | 60 | MATCHED | 555 | 0.547491/0.653381 | 1.415956/1.771871 | -158.63 | - |
| XOM | 5 | MATCHED | 73 | 0.601641/0.743491 | 0.570991/0.713833 | 5.09 | - |
| XOM | 15 | MATCHED | 34 | 0.864759/1.071656 | 1.069557/1.373774 | -23.68 | - |
| XOM | 30 | MATCHED | 4 | 0.597715/0.602400 | 0.702303/0.706089 | -17.50 | - |
| XOM | 60 | BLOCKED | 0 | NULL/NULL | NULL/NULL | NULL | insufficient_independent_training_sessions |

## Provenance and reproduce

Original export manifest SHA-256: `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.

Company run manifest SHA-256: `fa1c4ccffb91086b31d8743f2b9add7a18fa75a334076d77ac237176d90823f4`.

New comparison evidence: `data/submission/har-comparison=04b3edaf-0e36-4929-b839-be3557bdb0e6/`; manifest SHA-256 `8afa14051cfe43007dceca3d0659cd4b6df2a1d69e6d1f620e758f699c130104`.

`python -m scripts.compare_company_har` verifies fixed inputs and creates fresh comparison evidence without fitting or provider access. The public companion JSON retains all 120 cases, unmatched counts, training support, coverage and paired metrics. Private forecasts and model parameters remain excluded from Git.

## Company-level win/loss counts

Counts are over matched horizons only. Blocked horizons are not losses or zero scores.

| Company | Matched | Blocked | MAE individual / pooled / tie | RMSE individual / pooled / tie |
| --- | --- | --- | --- | --- |
| AAPL | 4 | 0 | 4/0/0 | 4/0/0 |
| ABBV | 0 | 4 | 0/0/0 | 0/0/0 |
| AMD | 4 | 0 | 4/0/0 | 4/0/0 |
| BA | 3 | 1 | 0/3/0 | 0/3/0 |
| BAC | 4 | 0 | 4/0/0 | 4/0/0 |
| COP | 0 | 4 | 0/0/0 | 0/0/0 |
| CVX | 0 | 4 | 0/0/0 | 0/0/0 |
| GD | 0 | 4 | 0/0/0 | 0/0/0 |
| GE | 3 | 1 | 0/3/0 | 0/3/0 |
| GOOGL | 4 | 0 | 1/3/0 | 0/4/0 |
| GS | 2 | 2 | 0/2/0 | 0/2/0 |
| HEI | 0 | 4 | 0/0/0 | 0/0/0 |
| HII | 0 | 4 | 0/0/0 | 0/0/0 |
| JNJ | 1 | 3 | 0/1/0 | 0/1/0 |
| JPM | 4 | 0 | 4/0/0 | 3/1/0 |
| LLY | 0 | 4 | 0/0/0 | 0/0/0 |
| LMT | 0 | 4 | 0/0/0 | 0/0/0 |
| MRK | 3 | 1 | 0/3/0 | 0/3/0 |
| MS | 2 | 2 | 0/2/0 | 0/2/0 |
| MSFT | 4 | 0 | 4/0/0 | 0/4/0 |
| NOC | 0 | 4 | 0/0/0 | 0/0/0 |
| NVDA | 4 | 0 | 1/3/0 | 4/0/0 |
| OXY | 4 | 0 | 0/4/0 | 0/4/0 |
| PFE | 4 | 0 | 4/0/0 | 3/1/0 |
| RTX | 0 | 4 | 0/0/0 | 0/0/0 |
| SLB | 4 | 0 | 4/0/0 | 4/0/0 |
| TDG | 0 | 4 | 0/0/0 | 0/0/0 |
| TXT | 0 | 4 | 0/0/0 | 0/0/0 |
| V | 4 | 0 | 0/4/0 | 0/4/0 |
| XOM | 3 | 1 | 1/2/0 | 1/2/0 |
