# LABGDD V2: Five-minute professor demonstration

Scientific-strengthening companion: `docs/results/SCIENTIFIC_STRENGTHENING.md` contains
the ten-session paired comparison, equal-company estimates, non-Technology slices and
small-cluster uncertainty cautions. Use `docs/report/SCIENTIFIC_DEFENSE.md` for eight
defense questions. The native PBIX remains unchanged; do not claim these new bootstrap
statistics are embedded in its semantic model.

## Setup before the demonstration

Use the verified full-cohort defense project and its pinned export; do not acquire data or refit models.
Open the Machine Learning page. Select Technology, AAPL, validation session 2026-10-19,
H=15 and intraday_har_ols. Select origin 14:31 UTC when tracing one prediction; clear the
origin selection when showing the 315-point session chart. Change model to compare baselines.
The paired-error table reports the selected company/date/H/model evaluation population, while
origin selection in the trace table identifies a single forecast. Do not equate that population
with sector portfolio predictions. Keep the report's retrospective/NOT PIT warnings visible.

## 0:00-0:40 - Question and evidence

"My question is whether historical volatility information can help predict future realized
volatility. I am forecasting volatility, not the direction of a share price. The real sample
contains 30 configured companies in six project-defined sectors, over 42 September/October
2026 XNYS sessions. There are 383,018 observed IEX minute bars out of 491,400 scheduled minutes.
Missing observations remain missing, and these are venue-specific observations."

Show the overview and company/sector coverage filters. Historical research classification
is declared, not independently verified membership evidence.

## 0:40-1:20 - Data engineering and contracts

"Authorized REST captures retain original provider evidence in immutable Bronze. Existing
native Spark produces canonical Silver and individual measurements. Exploratory sector
measurements require all five declared constituents. A successful local run does not approve
a financial publication."

Show the engineering and sector pages. Explain that 3,939 of 30,240 sector windows are eligible;
sector-grouped individual forecast errors and complete-sector portfolio volatility are different.

## 1:20-2:10 - Training and historical inputs

"Training uses the selected sessions from September 1 through October 16, excluding September
14. Validation is October 19-30. Targets must finish within their assigned session and split.
Means, scales and fitted parameters come only from training. November holdout was not used."

Select AAPL, 2026-10-19, H=15 and HAR-type. Select 14:31 UTC for the concrete trace.
The twelve-feature bank is historical information. IMPORTANT: this fitted HAR-type baseline
uses FOUR regressors: lag_rv_5, lag_rv_15, lag_rv_30 and lag_rv_60. The other engineered features
are visible for traceability but are not regressors of this fitted HAR baseline. Persistence
uses lag_rv_H; Training Mean uses the training-target mean. Never describe all twelve as HAR
regressors or the future target as an input.

The four HAR inputs at this origin are 0.0012565056218655107, 0.0019133953982059051,
0.0032840836060224945 and 0.007305973034864007. The historical window ends at 14:31 UTC.
Original information availability is unverified: event-time history does not prove what
was available to a live trader at that moment.

## 2:10-3:05 - One forecast and its future target

"This is sample 57fa38dde8ac5ffff3295b6a85a243e707c9b7b8bb27e020599f6a6e1c48c125.
Its target uses the accepted future return endpoints from 14:32 through 14:46 UTC. Future RV
is sqrt(sum of those squared log returns). It is displayed as the target, never as an input."

The independently reconciled actual target is 0.001557779069503297. Stored HAR prediction is
0.002423572126125662, giving absolute error 0.0008657930566223651. These are unannualized
log-return-volatility units. The trace proof recalculates the twelve historical values,
the future target and the HAR linear prediction from existing fitted parameters; no refit.

The exact feature and target row live in the checksum-pinned feature_candidates.csv, keyed
by sample_id. Prediction identity is sample_id plus model. trace-lineage.json records file
hashes, source fields and return-window bounds.

## 3:05-3:50 - Compare all three models

For this SAME sample:

| Model | Prediction | Absolute error |
| --- | --- | --- |
| Persistence | 0.0019133953982059051 | 0.0003556163287026081 |
| Training Mean | 0.0019822620646707642 | 0.0004244829951674672 |
| HAR-type | 0.002423572126125662 | 0.0008657930566223651 |

"Persistence is closer for this individual forecast. The example verifies calculations;
it is not selected to make HAR look best. Clear the origin selection to inspect all 315
paired session origins for each model, and compare paired MAE/RMSE over the chosen population."

## 3:50-4:30 - Interpret aggregate results

"Across the pooled retrospective validation comparison, HAR-type had the lowest MAE among
these three models for all four horizons. That does not establish live predictive skill,
statistical significance or a win on every forecast."

| H | Paired samples per model | HAR MAE | Persistence MAE | Training Mean MAE |
| --- | --- | --- | --- | --- |
| 5 | 22477 | 0.000388114599 | 0.000494597128 | 0.000523366513 |
| 15 | 20603 | 0.000487085801 | 0.000589953509 | 0.000777780987 |
| 30 | 18229 | 0.000573059595 | 0.000723604881 | 0.000992029328 |
| 60 | 14634 | 0.000726017527 | 0.001264545188 | 0.001222025562 |

MAE is mean absolute prediction error. RMSE is square root of mean squared error, so large
errors have more influence. Pooled RMSE is recomputed from underlying paired errors, not an
unweighted mean of company RMSE. The models are compared on common eligible samples.

## 4:30-5:00 - Missing results and limitations

Select HII to show unavailable ML diagnostics. All 30 companies have real observations, but
only 21 have eligible paired validation results. ABBV, COP, GD, HEI, HII, LMT, NOC, TDG and TXT
lack such results; BLANK means not eligible, not perfect zero error. Missing minutes can break
the required consecutive historical and future windows. Return to AAPL before finishing.

"This is a bounded retrospective academic experiment. IEX is not consolidated-market coverage;
historical classification and correction finality are unverified; original availability is
unknown, so strict PIT eligibility is zero. No November final-test result, significance,
emergence finding or approved financial publication is claimed."

## Likely questions and defensible answers

- **Why predict volatility?** It describes future return variability; it does not determine price direction.
- **Is this classic daily HAR?** No. It is an intraday HAR-type OLS baseline over 5/15/30/60-minute lag RV.
- **Why twelve features but four regressors?** Twelve are engineered/traced; the fitted HAR uses four RV lags.
- **Why is the future target visible?** For retrospective verification only; it is excluded from all input regressors.
- **How did you avoid chronological leakage?** Training-only means/scales/coefficients, chronological splits,
  session-local histories and targets ending within their split. Original availability remains unverified.
- **Why not 30 model score rows?** Real observations alone do not guarantee complete consecutive windows.
- **Is a sector score a portfolio forecast?** No. It groups individual errors. Sector portfolio RV is a separate estimand.
- **Why does HAR lose this example?** Lowest aggregate MAE does not imply the smallest error at every origin.
- **Does lower MAE prove significance?** No. Overlapping targets, cross-company dependence, limited sessions and
  retrospective availability assumptions prevent that inference without a separate reviewed study.
- **Did you retrain for the defense?** No. Existing models, predictions and targets were reused and reconciled.
- **Can another engineer trace this number?** Yes: exact sample_id/model, pinned CSV hashes, stored parameters,
  return endpoints and independent trace proof are supplied privately.
- **What remains outside scope?** Live predictive validation, protected holdout scoring, calibration,
  emergence detection, new acquisition and authoritative publication.
