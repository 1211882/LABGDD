# Real-data retrospective development diagnostics

2026-12-08. These are **counterfactual retrospective diagnostics**, not verified historical
point-in-time forecasts, not approved ML training, and not final holdout performance.
Original provider availability/revision clocks are unknown. All strict-PIT eligibility flags
remain false and availability timestamps remain null. The existing production/synthetic-only
ML gates are unchanged. Mechanical reference arithmetic is reused in an isolated operational
script; no synthetic lineage is assigned to these real observations.

## Data, features and split

AAPL/MSFT, 42 explicitly selected XNYS sessions September 1-October 30, excluding September14.
Training: 32 dates through October16; validation: 10 dates October19-30. Both symbols share
identical chronological boundaries. No shuffled split, November read, final test or tuning.
All training labels end before October17; validation starts October19, exceeding maximum H60.
Within-validation labels overlap and are serially dependent; row counts are not independent
experimental replications. No uncertainty/significance or out-of-sample deployment claim.

131040 candidate symbol/origin/horizon slots; 99108 have complete trailing history and87457
have complete trailing history plus forward labels. 43583 are excluded financially;0 strict
PIT candidates. Eligible H5/15/30/60 counts:24198/23090/21533/18636. Missing minutes remain
absent; missing history/labels never become zero. Warm-up requires60 consecutive returns;
features end at origin t, forward target is sqrt(sum(r^2)) for endpoints t+1 through t+H,
inside the same session. Session-boundary returns are ineligible.

Twelve existing feature definitions are exported; HAR uses four trailing RV predictors
(5/15/30/60), intercept and training-only population-standardized predictors. Means/scales,
coefficients and model configuration are recorded in the local export manifest. Persistence
uses same-H trailing RV; mean uses training targets only. Rank-deficient HAR is blocked.
There are twelve pooled fits (three model kinds × four horizons), sharing both training
symbols. Per-symbol results are evaluation slices of these fits, not separately fitted models.
Nonfinite/negative predictions are excluded without clipping; comparisons use the exact
common sample intersection of all3 models. Actual run excluded0 additional paired samples.
There are64032 prediction rows,21344 validation samples/model pooled across horizons.

## Actual aggregate errors, log-return volatility units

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

Per-symbol MAE/RMSE and exact counts are in FINAL_DELIVERY_EVIDENCE.json and local
model_comparisons.csv. HAR has lower MAE in this particular retrospective validation sample
at all4 horizons. This is descriptive evidence only; it does not establish generalization,
causal predictive skill, superiority under correction-aware PIT clocks, or sector validity.
No fourth model or hyperparameter search was warranted.

## Reproduction and plots

Use scripts/delivery_sprint.py build with the explicit measurement manifest described in
../delivery/REPRODUCTION_GUIDE.md and --retrospective-development. Without that flag models
remain BLOCKED. Original two-session input also blocks fitting for insufficient training dates.
The selected export is data/delivery/run=40f07218-43ae-422b-8d82-da40c4de84a8/.
It contains feature_target_candidates.parquet, feature_candidates.csv, predictions.csv,
model_status.csv, model_comparisons.csv and three H5 prediction-versus-actual SVGs (first500
paired rows, red actual/blue predicted). These are local-only proprietary derived series.
The selected manifest and script fingerprints are in FINAL_DELIVERY_EVIDENCE.json.

Reliable evaluation remains blocked on original availability/revision evidence, independent
research universe applicability and an explicitly governed future evaluation protocol.
The November holdout remains untouched.
