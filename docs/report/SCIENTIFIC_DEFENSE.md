# LABGDD V2: Scientific defense questions

December 9, 2026. Use with the pinned full-cohort export and the unchanged verified PBIX.
The new calculations are descriptive checks of existing forecasts, not another model fit.

## 1. What is the ML target?

Future unannualized realized volatility: sqrt(sum of squared close-to-close log returns)
at endpoints t+1 through t+H, for H=5,15,30,60 minutes. It predicts volatility, not price
direction, return, profit or a sector-portfolio forecast. Sector-grouped ML errors are
individual-company errors grouped by declared research sector.

## 2. How do you know the future target is not an input feature?

The fitted HAR equation uses only lag_rv_5, lag_rv_15, lag_rv_30 and lag_rv_60 ending at
origin t. The future target begins after t and is held in separate fields. Twelve historical
features are traced, but only those four RV lags are fitted regressors. Training-only
means/scales/coefficients and session/split bounds are enforced. The pinned AAPL example
independently reconciles historical inputs, fitted prediction and future target. These
checks establish event-time separation, not original real-world information availability.

## 3. Why is HAR better than Persistence here?

Measured pooled MAE reductions versus Persistence are 21.53%,17.44%,20.80%,42.59% for
H5/H15/H30/H60. HAR also has lower paired MAE on each of the ten validation dates against
both baselines. Equal-company and non-Technology evaluation retain aggregate improvements.
A plausible explanation is that fitted combinations of four trailing scales stabilize a
single noisy same-horizon estimate. This explanation is an interpretation, not a proven
causal mechanism. HAR is not universally best: Training Mean wins Healthcare H60; Persistence
wins XOM H15 and LLY H30; individual points can favor either baseline.

## 4. Is the difference statistically significant?

No defensible confirmatory significance claim is made. We have ten validation sessions,
overlapping targets, correlated companies and unverified original availability. The
descriptive bootstrap resamples whole sessions, retaining their paired company/origin
observations; it never resamples overlapping minute rows as independent trials. Its 20,000
replicates use fixed seed 20261209 and estimate the equal-session mean loss difference.
All eight percentile ranges are positive. All ten observed daily differences are positive,
so this result is conditional on a positive historical support; it does not establish
cross-day independence, correct coverage, unseen-regime generalization or strict PIT skill.
No p-values are supplied. More dates and a preregistered prospective protocol are needed.

## 5. Why do nine companies lack evaluable predictions?

All 30 companies have actual observations. ABBV,COP,GD,HEI,HII,LMT,NOC,TDG,TXT lack paired
validation samples under the common complete-history/future-target rules. A forecast needs
60 consecutive eligible historical returns and H complete future returns within the session.
Sparse IEX bars can break those windows. No missing observations are imputed. BLANK means
unavailable, not zero MAE. At H60, five additional companies have no eligible evaluation.
Equal-company results weight only represented companies; they do not restore the excluded nine.

## 6. Why can you not rank all six sectors reliably?

Sector portfolio windows require all five declared constituents. Aerospace has 17 eligible
windows and Defense five, all H5; Technology has 3,109 across the four horizons. There is
only one common eligible six-sector H5 window and none at H15/H30/H60. Unmatched averages
mix different times and selected coverage conditions. Normalized variance-share breadth
and correlations are descriptive conditional quantities; they do not repair the missing
comparison population or establish historical classification.

## 7. What differs between replay and live streaming?

Historical replay emits already captured observations through a bounded local queue.
Its 360.44 records/second and latency/backpressure measurements describe that demonstration.
The recorded live IEX session authenticated/subscribed but received zero market bars, after
the regular close. Synthetic WebSocket bars test adapter behavior, not actual market receipt.
Neither replay nor synthetic timing is a production live-throughput benchmark.

## 8. What would prospective validation require?

Freeze models, preprocessing, universe and evaluation rules before observation; record actual
receipt/availability and correction versions; establish historical applicability and corporate
action treatment; retain an untouched, separately authorized future evaluation population;
evaluate missingness and failures; gather enough independent dates for dependence-aware
uncertainty. Any authenticated collection or holdout access requires separate authorization.
This task makes no new acquisition, November access, refit or publication approval.
