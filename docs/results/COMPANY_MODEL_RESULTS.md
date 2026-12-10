# Separate company models: H5 / H15 / H30 / H60

Executed December 10, 2026. All 30 configured companies were attempted independently at all four horizons with Persistence, Training Mean and HAR. Training uses September 1-October 16; validation October 19-30. These are new retrospective refits, not a pristine test or strict point-in-time evaluation. No new observations or November labels were accessed.

**Result: 61 complete company/horizon cases; 59 blocked.** This is 183 fitted/scored model records and 177 blocked records, not 360 successful models. Every blocked score remains null. Two training sessions and 20 eligible training rows remain minimum requirements; validation data and nondegenerate HAR features are also required.

Each successful cell below gives the identical paired validation sample count used by all three models. Blocked cells use S = fewer than two eligible training sessions, R = fewer than 20 eligible training rows (after the session check), V = no eligible validation rows. Eligibility is assessed after the existing complete-history/target rules, not from raw bar totals.

| Company | H5 | H15 | H30 | H60 |
| --- | --- | --- | --- | --- |
| AAPL | 3184 | 3074 | 2909 | 2579 |
| ABBV | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| AMD | 577 | 469 | 356 | 196 |
| BA | 495 | 394 | 265 | BLOCKED S |
| BAC | 2220 | 2064 | 1853 | 1484 |
| COP | BLOCKED V | BLOCKED R | BLOCKED S | BLOCKED S |
| CVX | BLOCKED R | BLOCKED S | BLOCKED S | BLOCKED S |
| GD | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| GE | 756 | 623 | 492 | BLOCKED S |
| GOOGL | 3118 | 2998 | 2818 | 2458 |
| GS | 29 | 19 | BLOCKED S | BLOCKED S |
| HEI | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| HII | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| JNJ | 109 | BLOCKED S | BLOCKED S | BLOCKED S |
| JPM | 242 | 210 | 172 | 112 |
| LLY | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| LMT | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| MRK | 296 | 196 | 80 | BLOCKED V |
| MS | 157 | 100 | BLOCKED R | BLOCKED S |
| MSFT | 2664 | 2523 | 2355 | 2056 |
| NOC | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| NVDA | 3184 | 3074 | 2909 | 2579 |
| OXY | 1535 | 1381 | 1166 | 851 |
| PFE | 501 | 393 | 257 | 100 |
| RTX | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| SLB | 1978 | 1804 | 1576 | 1195 |
| TDG | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| TXT | BLOCKED S | BLOCKED S | BLOCKED S | BLOCKED S |
| V | 1149 | 1017 | 839 | 555 |
| XOM | 73 | 34 | 4 | BLOCKED S |

## All-four-horizon companies

AAPL, AMD, BAC, GOOGL, JPM, MSFT, NVDA, OXY, PFE, SLB, V.

Complete cases by horizon: H5=18, H15=17, H30=15, H60=11. Prior pooled models could score additional companies because they borrowed training evidence across companies. This run deliberately does not. Some small successful samples (for example XOM H30 n=4) are arithmetic results, not reliable performance estimates.

## Evidence and scores

Private immutable root: `data/submission/company-models=14178012-838c-4139-b82c-e0a4c6b4b0d0/`.
Manifest SHA-256: `fa1c4ccffb91086b31d8743f2b9add7a18fa75a334076d77ac237176d90823f4`.
The private `parameters.private.json` has all 360 model attempts. `predictions.private.csv` preserves 224,578 valid forecast rows, including unpaired rows; `company-model-metrics.csv` has 360 aggregate records. There are 224,568 paired prediction rows (74,856 common samples across the three models). V H60 has five excluded validation samples; no clipping or zero replacement was applied.

Public full metrics, training counts, fit/evaluation status and per-case reasons: `docs/results/COMPANY_MODEL_RESULTS.json`.

## Numerical model metrics

Among the 61 completed cases, the lowest paired MAE belongs to HAR in 49 cases,
Persistence in eight and Training Mean in four. These are descriptive counts over unequal,
sometimes tiny populations; the earlier pooled walk-forward winners do not transfer to
this separate-company experiment. Persistence has no learned regression coefficients.

Errors below are unannualized RV units multiplied by 1000. P=Persistence; T=Training Mean; HAR=intraday_har_ols. Comparisons use identical paired rows inside each case. Do not compare aggregated pooled/new errors without matching populations.

| Company | H | n | P MAE/RMSE x1000 | T MAE/RMSE x1000 | HAR MAE/RMSE x1000 |
| --- | --- | --- | --- | --- | --- |
| AAPL | 5 | 3184 | 0.346032/0.464682 | 0.348101/0.438036 | 0.277013/0.373193 |
| AAPL | 15 | 3074 | 0.404641/0.529773 | 0.489275/0.590429 | 0.343493/0.444796 |
| AAPL | 30 | 2909 | 0.482312/0.623752 | 0.629582/0.740487 | 0.413433/0.530956 |
| AAPL | 60 | 2579 | 0.797740/1.052223 | 0.811592/0.936703 | 0.532922/0.681174 |
| AMD | 5 | 577 | 0.975506/1.321090 | 0.858316/1.216111 | 0.765657/1.070375 |
| AMD | 15 | 469 | 1.253997/1.646494 | 1.225755/1.672410 | 1.070411/1.455642 |
| AMD | 30 | 356 | 1.566561/1.922899 | 1.468103/1.932933 | 1.370914/1.732681 |
| AMD | 60 | 196 | 2.460313/3.133103 | 1.812758/2.162308 | 2.033800/2.482378 |
| BA | 5 | 495 | 0.940294/1.361306 | 0.765882/1.170204 | 0.753866/1.099389 |
| BA | 15 | 394 | 1.301726/1.828455 | 1.157404/1.719490 | 1.116213/1.647401 |
| BA | 30 | 265 | 2.078713/2.674554 | 1.645086/2.385873 | 1.722229/2.476447 |
| BAC | 5 | 2220 | 0.413328/0.545867 | 0.371181/0.460382 | 0.324208/0.419645 |
| BAC | 15 | 2064 | 0.498200/0.660017 | 0.490854/0.599229 | 0.395066/0.504750 |
| BAC | 30 | 1853 | 0.613371/0.774621 | 0.611494/0.724343 | 0.443780/0.559758 |
| BAC | 60 | 1484 | 0.854491/1.152328 | 0.808043/0.910904 | 0.462300/0.574642 |
| GE | 5 | 756 | 0.748495/1.041788 | 0.847495/1.247264 | 0.644689/0.877038 |
| GE | 15 | 623 | 1.035798/1.277418 | 1.330609/1.972751 | 0.896241/1.154002 |
| GE | 30 | 492 | 1.233493/1.576069 | 1.559969/2.467219 | 0.930234/1.262126 |
| GOOGL | 5 | 3118 | 0.414606/0.573644 | 0.405039/0.566625 | 0.333620/0.482235 |
| GOOGL | 15 | 2998 | 0.486745/0.717015 | 0.572678/0.776405 | 0.421245/0.625405 |
| GOOGL | 30 | 2818 | 0.647667/0.928748 | 0.739235/0.978827 | 0.524069/0.779618 |
| GOOGL | 60 | 2458 | 1.084334/1.502596 | 0.949406/1.229408 | 0.683056/0.993403 |
| GS | 5 | 29 | 0.691969/0.910279 | 1.378890/1.498817 | 0.762655/0.853649 |
| GS | 15 | 19 | 0.561659/0.752192 | 2.018073/2.083283 | 1.381268/1.413823 |
| JNJ | 5 | 109 | 0.522149/0.630924 | 0.615031/0.717198 | 0.830291/0.970213 |
| JPM | 5 | 242 | 0.420772/0.535705 | 0.327576/0.409134 | 0.282948/0.361252 |
| JPM | 15 | 210 | 0.361857/0.426294 | 0.406368/0.480543 | 0.257687/0.311941 |
| JPM | 30 | 172 | 0.296687/0.343984 | 0.461404/0.557811 | 0.218903/0.265966 |
| JPM | 60 | 112 | 0.358029/0.520215 | 0.643964/0.815807 | 0.220635/0.277720 |
| MRK | 5 | 296 | 0.934904/1.347079 | 1.078573/1.674963 | 1.011305/1.510675 |
| MRK | 15 | 196 | 1.317607/1.898239 | 1.944547/2.877968 | 1.233897/1.797568 |
| MRK | 30 | 80 | 1.458340/1.926008 | 3.426254/4.434851 | 2.865612/3.669589 |
| MS | 5 | 157 | 0.634441/0.885699 | 0.572941/0.786926 | 0.529155/0.815478 |
| MS | 15 | 100 | 1.031737/1.259664 | 0.793473/0.994150 | 5.046009/5.615576 |
| MSFT | 5 | 2664 | 0.394673/0.546018 | 0.395287/0.580148 | 0.317023/0.473939 |
| MSFT | 15 | 2523 | 0.467501/0.665981 | 0.556699/0.797416 | 0.398620/0.592012 |
| MSFT | 30 | 2355 | 0.580620/0.819251 | 0.730385/1.010854 | 0.487589/0.704186 |
| MSFT | 60 | 2056 | 1.093193/1.695658 | 0.967642/1.257370 | 0.678127/0.932947 |
| NVDA | 5 | 3184 | 0.487361/0.685854 | 0.438711/0.626922 | 0.369651/0.532045 |
| NVDA | 15 | 3074 | 0.567490/0.759179 | 0.627743/0.877156 | 0.465509/0.663694 |
| NVDA | 30 | 2909 | 0.714085/0.950124 | 0.772813/1.095731 | 0.568676/0.823673 |
| NVDA | 60 | 2579 | 1.198058/1.629870 | 0.970135/1.371946 | 0.709855/1.119419 |
| OXY | 5 | 1535 | 0.511938/0.679798 | 0.470296/0.599764 | 0.400085/0.515380 |
| OXY | 15 | 1381 | 0.628003/0.785573 | 0.679899/0.824281 | 0.494074/0.617687 |
| OXY | 30 | 1166 | 0.742131/0.956335 | 0.888803/1.052194 | 0.616787/0.743289 |
| OXY | 60 | 851 | 1.758463/2.100711 | 1.223503/1.411524 | 1.102595/1.272003 |
| PFE | 5 | 501 | 0.435905/0.542636 | 0.395059/0.500399 | 0.343207/0.435570 |
| PFE | 15 | 393 | 0.551227/0.732497 | 0.523927/0.685568 | 0.436842/0.596567 |
| PFE | 30 | 257 | 0.883558/1.148703 | 0.658061/0.823810 | 0.546714/0.745450 |
| PFE | 60 | 100 | 2.540186/3.030034 | 0.799862/0.929766 | 0.780691/0.955727 |
| SLB | 5 | 1978 | 0.670765/0.880029 | 0.592232/0.805441 | 0.522285/0.690776 |
| SLB | 15 | 1804 | 0.847711/1.103016 | 0.821500/1.120461 | 0.673155/0.880961 |
| SLB | 30 | 1576 | 1.047460/1.392240 | 1.024927/1.432541 | 0.770615/1.037553 |
| SLB | 60 | 1195 | 2.214133/2.748990 | 1.291771/1.774584 | 1.020984/1.294137 |
| V | 5 | 1149 | 0.400717/0.541774 | 0.365988/0.458598 | 0.323830/0.421022 |
| V | 15 | 1017 | 0.430436/0.585466 | 0.526721/0.656624 | 0.419670/0.536262 |
| V | 30 | 839 | 0.516571/0.703000 | 0.724040/0.879283 | 0.618571/0.761200 |
| V | 60 | 555 | 1.058730/1.448801 | 1.085808/1.254547 | 1.415956/1.771871 |
| XOM | 5 | 73 | 0.688677/0.843313 | 0.950113/1.179732 | 0.570991/0.713833 |
| XOM | 15 | 34 | 0.497477/0.750247 | 1.339481/1.800447 | 1.069557/1.373774 |
| XOM | 30 | 4 | 0.571806/0.578324 | 0.258173/0.268872 | 0.702303/0.706089 |

## Reproduce and inspect

Use the canonical repository and existing scientific Python 3.11 environment:

```powershell
python -m scripts.train_company_models
python -m pytest -q tests/unit/test_company_models.py tests/unit/test_ml_improvement_sprint.py
```

A new run receives a fresh private identity; the aggregate JSON refreshes explicitly. Original pooled forecasts, walk-forward evidence, PBIX and approved publications are not overwritten. The notebook contains a separate-company section and full source snapshot, with retraining disabled by default.

Obtaining successful separate models for every company/horizon needs adequate authorized historical evidence under the unchanged contracts. More training/validation data may help, but additional IEX dates do not guarantee complete histories. Do not impute observations, relax eligibility, pool another company or acquire more data automatically.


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


## Provenance and reproduce

Original export manifest SHA-256: `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.

Company run manifest SHA-256: `fa1c4ccffb91086b31d8743f2b9add7a18fa75a334076d77ac237176d90823f4`.

New comparison evidence: `data/submission/har-comparison=04b3edaf-0e36-4929-b839-be3557bdb0e6/`; manifest SHA-256 `8afa14051cfe43007dceca3d0659cd4b6df2a1d69e6d1f620e758f699c130104`.

`python -m scripts.compare_company_har` verifies fixed inputs and creates fresh comparison evidence without fitting or provider access. The public companion JSON retains all 120 cases, unmatched counts, training support, coverage and paired metrics. Private forecasts and model parameters remain excluded from Git.
