# LABGDD V2 - One-Day ML Sprint and Diogo Development Handoff

Date: December 9, 2026 (Europe/Lisbon). Submission: December 13, 2026.
VERIFIED denotes executed checks; REPORTED denotes inherited native evidence.

## 1. Executive Summary

Status: Completed for P0 implementation, real exploratory refits, residual diagnostics,
updated deliverables and implementation push/CI; final Git receipt is described below. Four expanding folds genuinely refit
Persistence, Training Mean and the existing four-regressor HAR at H=5/15/30/60. HAR wins
pooled MAE/RMSE in all 16 cells, with material company/regime exceptions. Original October
19-30 evaluation, observations, models and PBIX are preserved. Ridge was intentionally omitted.
No pristine-test, significance, prospective-skill, strict-PIT or publication approval claim.

**Message to Diogo:** The 30-company project now has four verified expanding walk-forward
folds plus residual diagnostics. HAR wins all pooled fold/horizon comparisons, but it
underpredicts high realized volatility and does not beat baselines everywhere. Use the new
18-page report and companion figures with the unchanged verified PBIX. Read this handoff,
verify the selected hashes, rehearse and check course formatting before Sunday. Do not tune
on October results, access November, acquire data or change financial/publication contracts.
No message or private evidence was automatically sent to Diogo.

## 2. Repository and Git State

Canonical repository: `C:\Users\Deus\Documents\LABGDD`; branch `main`; origin
`https://github.com/1211882/LABGDD.git`. Starting clean HEAD and fetched origin/main:
`6fcace5f3445b0821f7a848d7c1e9c1f55fffff4`. No unrelated changes. Historical
`LABGDD_NEW` untouched. No tags, resets, rebases or force pushes.

Implementation commit: `f99730810ae1da5f7a4cf68a03c2e2da933fdf0c`, message
`feat(ml): add walk-forward refits and residual diagnostics`. Normal push
`6fcace5f..f9973081` succeeded; direct remote main and local HEAD matched and the tree was
clean. GitHub run `https://github.com/1211882/LABGDD/actions/runs/48380323326` completed
successfully for this exact commit: Ubuntu 24.04, 18 successful steps, zero skips, 92-second
job. The final separate receipt changes only this handoff and has the implementation commit
as parent. Its own SHA, final HEAD/origin equality and clean status are reported in the final
response because a commit cannot contain its own hash. No implementation changed after CI.

## 3. Initial State and Dependencies

Inherited fixed 383,018-bar export: 30 companies, six declared sectors, 42 September/October
study sessions, 32 original training and ten evaluation sessions. Original 227,829 forecasts
represent 75,943 shared samples across three models. Read the prior scientific strengthening
handoff/results, feature/target implementation, academic report and BI guide. Used existing
CPython 3.11.9, NumPy/scientific dependencies, Windows charting, Word 16, Windows.Data.Pdf
and an existing dedicated Linux test image. No dependency or service added.

## 4. Implementation Details

`scripts/ml_improvement_sprint.py`: `define_folds()` fixes expanding20-block5-tail-v1;
`validate_feature()` rejects wrong UTC/session/target bounds, incomplete rows, nonfinite
features, invalid availability/PIT flags and November; `load_features()` streams one horizon
at a time. `fit_fold()` deterministically sorts rows and calls the existing exploratory
`evaluate_development(counterfactual=True)` with separate chronological bounds per fold.
It recalculates all training means/scalers/OLS coefficients without changing the production
real-training gate or fitting engine. `summarize_fold()` uses identical paired sample keys,
exposes blocked states and reports pooled, company, sector and non-Technology metrics.

`diagnostic_analysis()` uses the unchanged original forecasts: signed/absolute quantiles,
bias, company/sector, intraday and historical/realized-volatility regimes. Cutoffs use original
training rows only. Sixty high-error private rows retain exact feature/target/prediction keys.
Full parameters and forecast rows stay private; public JSON contains aggregate losses only.
The figure renderer verifies input identity/owned outputs and creates fresh chart identities.

## 5. Architecture and Data Flow

Pinned export -> temporal/eligibility validation -> independent expanding refits and original
forecast diagnostics -> aggregate JSON/CSV -> scientific figures -> new PDF/DOCX/private ZIP.
No Spark data pipeline rerun, application refactor, architecture layer or registry edit.
Private UUID outputs preserve previous versions. Failed preparation folders and earlier
renders remain isolated and are not selected delivery evidence. The PBIX remains the verified
fallback; new statistics are companions, not additional native DAX measures.

## 6. Scientific and Mathematical Contracts

Unchanged target RV = sqrt(sum of squared future one-minute log returns), H=5/15/30/60;
HAR uses lag_rv_5/15/30/60 with an intercept and fold-training standardization. The existing
solver uses twice-reorthogonalized QR. Persistence uses same-horizon historical RV; Training
Mean uses fold training targets only. MAE=mean(abs(prediction-actual)); RMSE=sqrt(mean(error?));
signed error=prediction-actual. No imputation, clipping, warm-up or missingness relaxation.

Entire sessions separate training and validation; training targets finish before the first
validation date and all targets end by their own session close. Four disjoint validation
blocks cover 22 dates, but training sets overlap. Fold 3 includes October 19-21 evaluation;
fold 4 trains on those dates. Already observed October evidence means supplementary
re-analysis, not an untouched test. Intraday bins [0,90),[90,180),[180,270),[270,390] use
elapsed XNYS minutes; the first hour remains excluded by existing history requirements.
Realized-target quartiles are ex post diagnostics, never predictor inputs. Ties move right.
Sector-grouped individual errors are not portfolio-volatility forecasts.

## 7. Data Contracts and Provenance

Input: `data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json`;
SHA-256 `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.
All 21 artifact checksums and original PBIX bytes were independently reverified unchanged.
New private root: `data/submission/ml-sprint=197b10b9-7dfd-494a-8f77-69d502f45852/`;
manifest SHA-256 `be1fc6f55e62c22062553bd464d96d1b5a12b00cffee4114961719b7b421a820`.
Its 36 artifacts total 175,626,246 bytes and retain 16 parameter/16 prediction files,
results, provenance and two companion CSVs. Fold SHA identities bind the policy, exact input
manifest and date inventory. Source SHA:
`a4928f8c7a20aaafb132bce530fdc3058377c274285ef15e9bc0b6df7e00f709`;
engine, feature-contract and QR source SHA values are recorded in the private manifest.
No new authority, strict-PIT evidence or historical membership verification was created.

## 8. Files Changed

- `scripts/ml_improvement_sprint.py`: bounded refits and original residual diagnostics.
- `tests/unit/test_ml_improvement_sprint.py`: 16 synthetic chronology/leakage/replay checks.
- `scripts/render_ml_sprint_figures.ps1`: three checksum-bound scientific charts.
- `.github/workflows/checks.yml`: adds only the focused new test file; Linux-only remains.
- `docs/results/ML_SPRINT_RESULTS.json` and `docs/results/ML_SPRINT_RESULTS.md`: aggregate
  evidence, full fold/sample/metric tables and interpretation.
- `docs/report/FINAL_ACADEMIC_REPORT.md`: measured supplementary findings and caveats.
- `docs/delivery/ML_SPRINT_DELIVERY.md`: exact selected artifact identities/reproduction.
- `docs/delivery/POWER_BI_ML_DEFENSE.md`: companion-statistics boundary.
- `docs/delivery/FINAL_SUBMISSION_CHECKLIST.md`: sprint status and rehearsal actions.
- `docs/handoffs/LABGDD_DIOGO_ML_HANDOFF.md`: this complete continuation record.

All generated data, coefficients, forecast rows, reports, figures, receipts, ZIP and BI
binaries remain Git-ignored. No files removed; no changes under `src/` or approved registries.

## 9. Validation Evidence

Actual commands used the existing Python environment and repository-root imports:

- `python -m scripts.ml_improvement_sprint`: COMPLETE 16 fold/H fits; four model/horizon
  input populations 85,640/78,612/69,772/55,681 eligible feature rows.
- `python -m pytest -q tests/unit/test_ml_improvement_sprint.py tests/unit/test_scientific_strengthening.py tests/unit/test_ml_defense.py tests/unit/test_cohort_submission.py tests/integration/test_cohort_delivery.py`:
  **56 passed in 44.39s**. Includes all-horizon training-label isolation and exact replay.
- `python -m pytest -q tests/unit/test_ml_volatility.py tests/unit/test_ml_review.py tests/integration/test_ml_volatility.py tests/integration/test_ml_review.py`:
  **100 passed, 16 Windows native-Spark skips in 80.43s**.
- Dedicated Linux image `labgdd-authority-tools:review`, network disabled, repository mounted
  read-only: **127 focused tests passed** on first run; the 16 Spark fixtures initially
  errored because the container hostname was unresolved. Explicit loopback hostname fixed
  startup; 13 passed/three failed because Docker tmpfs default noexec prevented zstd JNI.
  Corrected test-only tmpfs to `rw,exec,size=2g`: **16 native tests passed, zero skips, 145.69s**.
  No production/source changes or relaxed assertions. Final invocation:

```powershell
docker run --rm --network none --hostname labgdd-ml-test --add-host labgdd-ml-test:127.0.0.1 --read-only --tmpfs /tmp:rw,exec,size=2g --user 10001 --mount 'type=bind,source=C:\Users\Deus\Documents\LABGDD,target=/workspace,readonly' --workdir /workspace --env SPARK_LOCAL_IP=127.0.0.1 --env PYTHONDONTWRITEBYTECODE=1 --env PYTHONPATH=/workspace/src:/workspace --entrypoint python labgdd-authority-tools:review -m pytest -q -p no:cacheprovider --tb=short tests/integration/test_ml_volatility.py tests/integration/test_ml_review.py
```

- Independent CSV recomputation: all 16 paired key sets and all 48 model MAE/RMSE match
  at relative tolerance 1e-14; public/private aggregates equal; 487,668 forecast rows checked.
- Real fold1 H5 reversed-input replay: exact JSON-normalized parameters and all 29,061 rows.
  Initial ad hoc replay checks needed BOM-aware CSV reading and tuple/list JSON normalization;
  these were verification-harness corrections, not numerical or model changes.
- Ruff format **173 files**, lint passed; strict mypy **172 source files** passed; `pip check`
  passed. Early one long line/two missing list annotations were corrected before real fitting.
  An initial pytest command used a nonexistent filename and executed no tests; corrected
  commands above supply the actual results. Repository scanner and diff checks passed;
  exact 11-file staged inventory verified, **409 index files** passed the staged security
  scanner and `git diff --cached --check` passed. GitHub run above passed all 18 steps:
  Ruff, mypy, focused tests, dependency checks, `python -m build --no-isolation`, clean wheel
  smoke `python scripts/smoke_wheel.py dist/labgdd_v2-0.4.0-py3-none-any.whl --config config/project.toml`,
  offline CLIs and repository scanner. Hosted CI remains fast/Linux-only.
- Existing render command in `ML_SPRINT_DELIVERY.md`: DOCX reopened read-only, 18 pages,
  nine figures, 12 tables; Windows.Data.Pdf reopened/rendered all 18 pages. Selected tables and
  scientific figure pages were visually inspected. All render artifact/source hashes verified.
- Full scientific/Spark pipeline and exhaustive native BI interaction review: **not rerun**;
  no changed application behavior warrants them. New PBIX/DAX execution: **not claimed**.

## 10. Quantitative Results

Fold1 trains Sep 1-Sep 30 (20 sessions), validates Oct 1-Oct 7 (5); fold2 trains through Oct 7
(25), validates Oct 8-Oct 14 (5); fold3 trains through Oct 14 (30), validates Oct 15-Oct 21 (5);
fold4 trains through Oct 21 (35), validates Oct 22-Oct 30 (7). All statuses COMPLETE, zero paired
exclusions. Numbers below are MAE/RMSE **x1000**, not annualized percentages.

| Fold | H | Paired n | Companies | P MAE/RMSE | T MAE/RMSE | HAR MAE/RMSE |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | 9687 | 15 | 0.431477/0.590518 | 0.451243/0.578574 | 0.345598/0.469538 |
| 2 | 5 | 10820 | 18 | 0.459419/0.695645 | 0.457527/0.660294 | 0.360267/0.560832 |
| 3 | 5 | 10954 | 21 | 0.489718/0.691461 | 0.487461/0.725868 | 0.372397/0.524700 |
| 4 | 5 | 16258 | 20 | 0.504783/0.727204 | 0.536384/0.790550 | 0.398952/0.584003 |
| 1 | 15 | 8967 | 15 | 0.512951/0.688582 | 0.653423/0.817655 | 0.431391/0.573253 |
| 2 | 15 | 9950 | 16 | 0.580354/1.006156 | 0.662660/0.973837 | 0.474536/0.819177 |
| 3 | 15 | 9986 | 19 | 0.562204/0.799196 | 0.697389/1.052107 | 0.448002/0.613430 |
| 4 | 15 | 14973 | 20 | 0.601428/0.867761 | 0.798781/1.156960 | 0.504984/0.742052 |
| 1 | 30 | 8094 | 13 | 0.630052/0.842515 | 0.836271/1.026745 | 0.504666/0.661537 |
| 2 | 30 | 8928 | 14 | 0.800479/1.335991 | 0.869070/1.275936 | 0.625649/1.101197 |
| 3 | 30 | 8799 | 18 | 0.668283/0.941554 | 0.869033/1.329836 | 0.513420/0.693017 |
| 4 | 30 | 13351 | 18 | 0.731043/1.047469 | 1.025640/1.463391 | 0.596458/0.884897 |
| 1 | 60 | 6706 | 10 | 1.111829/1.563250 | 1.075485/1.269326 | 0.603724/0.786678 |
| 2 | 60 | 7239 | 12 | 1.455977/2.200445 | 1.165547/1.691472 | 0.873313/1.540939 |
| 3 | 60 | 6974 | 15 | 1.158934/1.682732 | 1.041111/1.508419 | 0.613076/0.789556 |
| 4 | 60 | 10870 | 13 | 1.280502/2.061663 | 1.283348/1.753517 | 0.768447/1.147373 |

HAR MAE gains versus P/T range by horizon: H5 19.90-23.96% /21.26-25.62%;
H15 15.90-20.31% /28.39-36.78%; H30 18.41-23.17% /28.01-41.85%;
H60 39.99-47.10% /25.07-43.87%. Non-Technology aggregate gains versus P range
18.53-56.24% across cells; versus T 15.14-46.30%. This is a slice of the pooled model,
not leave-sector-out retraining. Some company baselines win, including JNJ, XOM and PFE.
Fold2 H60 HAR RMSE1.540939 contrasts with fold1 0.786678; no causal/significance claim.

Original HAR Q4 realized-RV signed biases x1000: -0.529059/-0.623029/-0.743822/-0.980807.
Low realized-RV is overpredicted. Persistence wins Q1 H5/15/30; Training Mean wins Q3 all H.
Final 90-minute H60 MAE: P 0.781395 < HAR 0.886930; HAR bias -0.573714. Full empirical
signed/absolute quantiles and company/sector/intraday/regime populations are public aggregates.
No additional Ridge result exists.

## 11. Architecture Decisions

Reuse the approved exploratory fitting engine, preserve all original contracts and use
companion results rather than risk the known-good PBIX. No ADR status changed. The 20-session
initial training requirement and five-session minimum block were fixed before scoring; a
seven-session final block prevents tiny-tail evaluation. No fold was hidden or adjusted for
performance. Ridge deferred to complete verified P0 and academic delivery.

## 12. Security and Governance

No Alpaca request, credential read, secret logging, November label, signing operation,
registry activation, dataset overwrite or production approval occurred. Licensed rows,
parameters and binaries remain local/ignored. Package is private, not a transfer license;
confirm Diogo/recipient data rights before sharing embedded observations or PBIX. No
automatic message, upload or Power BI Service publication occurred. Normal Git pushes only.

## 13. Problems and Limitations

Only 42 venue-specific study dates and 22 supplementary validation dates; dependent rows,
changing sample composition and overlapping training/targets limit inference. Original
21 companies have scores (16 at H60); supplementary fold counts vary 10-21. Missing scores
remain unavailable. Nine original companies have observations but no paired evaluation;
no zero-error imputation. Provider correction finality, strict historical membership and
feature/target availability are unverified. No strict PIT, significance, profitable-trading
or prospective-generalization claim. Native streaming previously authenticated but received
zero real bars; this task did not resolve course streaming requirements. Author/institution
formatting and presentation-device review remain human tasks. No unhandled fitting defect.

## 14. Current Project State

The full real 30-company/six-sector historical engineering evidence remains intact. Four
supplementary expanding folds, original residual diagnostics and new 18-page reports are
executed/verified. Known-good PBIX retained at SHA-256
`ccbbe47819457a63cd265170b08ec4f2c2685649adec7b739933d3354ca42556`;
prior native 30-company/six-sector/383,018-bar/five-page/709-DAX checks are REPORTED, not rerun.

Selected report directory:
`data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/render/run=c1221640-0b12-40cc-95d6-2233e7cc6e12/`.
Render manifest `6d6986a5205f59610da32f9eb00b5aa2660ff85d87320c5d34b4a302ebb5c54e`;
PDF `4af9a7639b21515c3d03c3b429dc913be7317db9be2ffab55629614255ddab2c`;
DOCX `daf3451d2183f349ca01d51c1b8b2eb5fbd6de5672a4e78c5deaaecc8824e23f`.
Figure/receipt exact paths are in `docs/delivery/ML_SPRINT_DELIVERY.md`.
Private package under the sprint root:
`package=6b0b4be8-da7f-433e-98c0-6d133dad19a4/LABGDD_V2_Diogo_ML_Sprint_Private.zip`;
SHA-256 `f3c3b097edf8fe462ffbbd86a296d86d4e9bd28e1754b19c8b8a1d3929fc0b64`.
20 entries / 231,749,009 bytes, every ZIP entry checksum verified. Package includes unchanged
PBIX, reports, aggregate companions and receipts; final Git/CI handoff is in the repository.

## 15. Recommended Next Step

Diogo should perform a bounded academic delivery rehearsal before Sunday December 13:
verify selected ZIP/report/PBIX hashes, open report and PBIX without refreshing unprovisioned
private data, trace one original HAR forecast, present the new fold/regime charts, explain
missingness and retrospective limits, verify authorship/course format, and rehearse five
minutes offline. Acceptance: correct measured values and honest caveats on the presentation
device. No new model, data, tuning, registry or infrastructure work is needed/authorized.

## 16. Decisions Requiring Approval

None for this completed bounded sprint. Course formatting/live-streaming acceptance and
recipient data rights require the relevant human confirmation. Any future model/holdout,
acquisition, publication or PBIX redesign requires separate scoped authorization.

## 17. Next-Agent Continuation Instructions

Use only canonical LABGDD/main and this handoff's Git closure. Read AGENTS.md,
`docs/results/ML_SPRINT_RESULTS.md`, its JSON, `docs/delivery/ML_SPRINT_DELIVERY.md`,
`docs/report/FINAL_ACADEMIC_REPORT.md` and `docs/delivery/POWER_BI_ML_DEFENSE.md`.
Use exact pinned roots/hashes above; never discover latest directories. Code/tests reproduce
without credentials; numerical refits require private licensed input. Preserve original
Oct 19-30 forecasts and all approved evidence. For optional rerun use the commands in section 9
and the delivery guide; write fresh private outputs. Do not overwrite selected artifacts,
confuse aggregate comparisons with portfolio predictions, evaluate November, tune from these
scores, activate a publication or modify LABGDD_NEW. Stop after delivery review.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
