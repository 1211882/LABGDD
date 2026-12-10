# LABGDD V2 - Separate Company Models Handoff

**Date:** December 10, 2026. **Status:** Partial: all requested attempts executed, but existing
data cannot support successful separate models at every company/horizon under unchanged rules.

## 1. Executive Summary

The user explicitly requested separate training for every company at 5/15/30/60-minute horizons.
Executed 120 company/horizon cases with Persistence, Training Mean and HAR: 61 completed,
59 blocked. This produces 183 completed model records and 177 blocked records. The notebook
now exposes this separate-company experiment and its complete source. No gap filling,
cross-company training substitution or relaxed eligibility was used to force success.

## 2. Repository and Git State

Canonical repository: `C:\Users\Deus\Documents\LABGDD`; branch `main`; starting/final HEAD
`230f10edb5c2b8ce7a9915f5589699eb0cb23704`; origin
`https://github.com/1211882/LABGDD.git`. No commit, push or tag. Prior untracked notebook and
`docs/handoffs/TASK_ACQUISITION_TO_POWERBI_NOTEBOOK_HANDOFF.md` were inherited. The notebook
was extended; that prior handoff was preserved as historical execution evidence. New sources,
tests, aggregate results and this handoff remain untracked. Remote freshness was not checked.
LABGDD_NEW was untouched.

## 3. Initial State and Dependencies

Inherited pinned 383,018-bar, 30-company, six-sector September/October export and original
pooled/walk-forward evidence. Reused the existing exploratory fitting engine, feature parser,
eligibility validator and scientific Python 3.11.9 environment. No dependency added.

## 4. Implementation Details

`scripts/train_company_models.py::train_company()` filters one symbol/horizon, validates
feature/target bounds and unique sample identities, sorts deterministically and independently
fits the three existing baselines. Means, scales and HAR coefficients use only that company's
training rows. Each case/model has a deterministic identity; training evidence has a fingerprint.

`run()` verifies the fixed input inventory and attempts all 120 combinations, including empty
ones. It writes immutable private parameters/predictions plus public aggregate statuses/metrics.
Fit status, valid predictions, paired evaluation status and missing results remain distinct.
Blocked MAE/RMSE remain null. The notebook's new section displays all company/horizon results;
its TRAIN_COMPANY_MODELS flag defaults false.

## 5. Architecture and Data Flow

Pinned original features -> per-company selection -> existing exploratory engine -> separate
parameter/prediction records -> paired aggregate metrics -> full availability matrix/notebook.
No production ML gate, original pooled evaluation, PBIX, financial publication or registry changed.

## 6. Scientific and Mathematical Contracts

Training: September 1-October 16, 2026; validation: October 19-30. Historical HAR inputs remain
RV5/15/30/60; future target remains sqrt(sum of squared future log returns), with session-local
complete-history/target eligibility. Minimum support remains two eligible training sessions and
20 training rows; no validation-driven tuning. Paired comparisons use the same sample IDs for
all three models. Invalid predictions are excluded without clipping or replacing observations.
Persistence is an untrained rule baseline, not a learned regression. This is supplementary
retrospective refitting; October was already observed. No November, strict PIT, significance
or prospective-generalization claim.

## 7. Data Contracts and Provenance

Input manifest SHA-256:
`13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220` for original export
`data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/`.
New immutable root: `data/submission/company-models=14178012-838c-4139-b82c-e0a4c6b4b0d0/`.
Manifest SHA-256: `fa1c4ccffb91086b31d8743f2b9add7a18fa75a334076d77ac237176d90823f4`.
Private files: `parameters.private.json`, `predictions.private.csv`, `results.json`,
`company-model-metrics.csv`. The manifest checksums all four; source/engine/config identities
are preserved in results. Execution completion is explicitly separate from case eligibility.

## 8. Files Changed

- `scripts/train_company_models.py`: separate-company experiment and immutable run writer.
- `tests/unit/test_company_models.py`: 12 synthetic isolation/replay/eligibility tests.
- `docs/results/COMPANY_MODEL_RESULTS.json`: all 120 cases/360 model records, aggregate only.
- `docs/results/COMPANY_MODEL_RESULTS.md`: all-company matrix and all 61 case metric tables.
- `notebooks/LABGDD_Acquisition_to_PowerBI.ipynb`: new per-company controls/results/source.
- `docs/handoffs/TASK_SEPARATE_COMPANY_MODELS_HANDOFF.md`: this report.

Private artifacts and validation receipts are ignored. No source under src/ was changed.

## 9. Validation Evidence

- `python -m scripts.train_company_models`: all 120 cases executed; results below.
- `python -m pytest -q tests/unit/test_company_models.py tests/unit/test_ml_improvement_sprint.py`:
  28 passed in 2.82 seconds. Covers all horizons, validation-label isolation, cross-company
  isolation, independent parameters, exact reversed-input replay, missing/insufficient data,
  rank deficiency and duplicate rejection.
- Dedicated network-disabled/read-only Linux test image: same files plus
  `tests/unit/test_scientific_strengthening.py`: 39 passed in 7.41 seconds.
- Independent artifact/CSV checks: all hashes, 120 cases, 360 distinct model identities,
  224,578 valid predictions, paired key equality and all 183 scored MAE/RMSE reconciled at
  relative tolerance 1e-14. All blocked scores were verified null.
- AAPL H5 real-data replay: exact fitted parameters and all 9,552 prediction rows matched.
- Updated notebook: all 13 code cells executed headlessly in 10.875 seconds with network,
  subprocess, write and mutation APIs denied; zero attempts/outputs. All 63 source snapshots
  matched. Notebook has 89 cells; SHA-256
  `11d0214f43736f32f7fe08d4daf0f1dd1f8f846e694e51d3c8b685265828acf4`.
- Ruff format: 176 files; Ruff lint passed. Strict mypy: 174 source files passed.
  `pip check` and `git diff --check` passed. Final repository security scan, including this
  handoff, passed for all 416 candidates.
- No full scientific/Spark pipeline, acquisition, native BI refresh, package build or hosted
  CI execution; no application/scientific implementation changed or commit was pushed.

Notebook receipt: `data/submission/company-notebook-validation=9d6c025f-ed65-4ef4-9adc-e888896ccafd/receipt.json`.

## 10. Quantitative Results

| Horizon (minutes) | Completed companies | Blocked companies | Paired validation samples |
| --- | --- | --- | --- |
| 5 | 18 | 12 | 22,267 |
| 15 | 17 | 13 | 20,373 |
| 30 | 15 | 15 | 18,051 |
| 60 | 11 | 19 | 14,165 |

All-four-horizon companies: AAPL, AMD, BAC, GOOGL, JPM, MSFT, NVDA, OXY, PFE, SLB, V.
Blocked case reasons: 54 insufficient independent training sessions, three insufficient
training rows, two unavailable validation populations. These are eligible-row counts, not
claims of no raw observations. There are 224,568 paired prediction rows/74,856 common samples;
ten additional valid baseline rows are unpaired due to five excluded V H60 samples.

MAE winners among completed cases: HAR 49, Persistence eight, Training Mean four. Some scored
cases are tiny (XOM H30 n=4); scores are not evidence of reliable generalization. Full MAE/RMSE,
train/validation counts, exclusions and reasons are in the results files.

## 11. Architecture Decisions

Separate-company training was explicitly selected by the user. Reuse existing math, split,
missingness and exploratory authority. Preserve every failed attempt rather than silently
substitute pooled training or select convenient dates. No ADR changed.

## 12. Security and Governance

No credential access, new market request, holdout access, authority activation, frozen-data
overwrite or private-data commit. Parameters and individual forecasts remain ignored.
The existing notebook's default checks reverified original export, report, PBIX and package
hashes unchanged. No outputs are stored in the notebook.

## 13. Problems and Limitations

The requested successful coverage for all 30 companies/all four horizons is not achieved:
59 combinations are scientifically blocked by current data/support. Pooled models previously
scored more companies because training was shared; that is deliberately prohibited here.
Sparse IEX evidence, unknown point-in-time availability/correction finality, declared membership,
small validation groups and already observed October outcomes remain limitations.

## 14. Current Project State

All requested attempts and separate parameter records exist. Sixty-one company/horizon cases
have valid three-model paired scores; 59 have explicit null metrics/reasons. The notebook and
public matrix expose both. Original models, native PBIX and approved publications are unchanged.

## 15. Recommended Next Step

Review the 30x4 availability matrix before planning additional evidence. Successful separate
models for all combinations require adequate eligible training/validation histories; more IEX
dates may not guarantee that. Any acquisition or feature/split/eligibility redesign requires
separate authorization/review. Do not silently relax the existing contracts.

## 16. Decisions Requiring Approval

Whether to obtain additional authorized historical evidence for blocked combinations. None
was acquired. No contract change, publication or commit/push was performed for this task.

## 17. Next-Agent Continuation Instructions

Use only canonical LABGDD at the unchanged HEAD above. Read AGENTS.md, this handoff and
`docs/results/COMPANY_MODEL_RESULTS.md`. Inspect exact immutable run paths/hashes, not latest
directories. To reproduce, run the script with the existing scientific environment; it creates
fresh private identities. Keep notebook refitting false unless deliberately requested. Preserve
old evidence and prior handoffs; do not modify LABGDD_NEW or begin another milestone.

**Review status:** NEEDS ATTENTION - all-company successful coverage remains incomplete

**Next phase:** NOT STARTED
