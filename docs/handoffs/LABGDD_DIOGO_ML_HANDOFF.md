# LABGDD V2 - Final Pooled versus Company HAR and Diogo Handoff

**Date:** December 10, 2026. **Status:** Completed: scientific comparison, implementation push and Linux CI verified.
VERIFIED means executed during this task. Earlier training execution is inherited evidence,
with its immutable manifests/artifacts independently verified here. Deadline: December 13.

## 1. Executive Summary

Compared stored pooled and company-specific HAR forecasts using exact sample/source identities.
Matched 74,856 samples; 1,087 pooled-only and zero individual-only records. Individual wins 31
of 61 company/horizon cases, but pooled has lower aggregate MAE and RMSE at every horizon.
Separate-company coverage remains 61 complete/59 blocked of 120 attempts; no result was substituted.
Published development includes the previously uncommitted notebook/training experiment and
new validated comparison. No real-model retraining, acquisition, November scoring or publication activation.

**Message to Diogo:** Use the new 20-page report and notebook sections 6a/6b with the unchanged
verified PBIX. Individual HAR wins 31 cases but loses aggregate error at all horizons, especially
in some sparse groups. Only 11 companies have individual results at every horizon. Explain the
fixed-split versus walk-forward distinction and the 59 blocked cases. Verify selected checksums,
review the presentation-device files and rehearse before Sunday; do not tune from these winners.
No message or private evidence was automatically sent to Diogo.

## 2. Repository and Git State

Canonical repository: `C:\Users\Deus\Documents\LABGDD`; branch `main`; origin
`https://github.com/1211882/LABGDD.git`. Expected/verified starting HEAD and fetched origin/main:
`230f10edb5c2b8ce7a9915f5589699eb0cb23704`. Seven inherited untracked files were preserved,
reviewed and included: two historical task handoffs, company JSON/Markdown, notebook, company
training script and tests. Historical statements of uncommitted status describe those earlier
executions, not the current closure. No unrelated changes, tags, force pushes or history rewriting.
LABGDD_NEW was untouched.

Implementation commit: `b2079b48b3d3cd7f9327db184055835a21cb718a`, message
`feat(ml): publish company-specific fits and paired HAR comparison`. Normal fast-forward push
`230f10ed..b2079b48` succeeded; local HEAD and direct remote main matched, with a clean tree.
GitHub run `https://github.com/1211882/LABGDD/actions/runs/48627491575` succeeded on that exact
commit: Ubuntu 24.04, 18 successful steps, zero skipped steps, 79-second job. The final separate
receipt changes only this handoff: Git/CI evidence and corrected artifact-path formatting.
Every inline data path was checked to resolve. Its own SHA and final HEAD/remote equality are
recorded in the final response because a commit cannot contain its own SHA. No code changed after CI.

## 3. Initial State and Dependencies

Inherited 383,018 observations, 30 companies, six declared sectors, 42 study dates, original pooled
forecasts and four-fold supplementary results. Separate training already attempted all 120
company/horizon cases with 183 complete/177 blocked model records. Read AGENTS.md, prior company
handoff/results, pinned pooled forecasts, feature/target implementation and delivery contracts.
Used existing CPython 3.11.9/scientific dependencies, dedicated Linux test image, Word 16 and
Windows.Data.Pdf. No dependency added; no scientific application source under src/ changed.

## 4. Implementation Details

`scripts/compare_company_har.py::index_har()` validates UTC/scope, reconstructs exact sample
SHA identities, rejects duplicate forecasts/nonfinite values and checks stored losses.
`shared_pairs()` requires equal source manifest, company, sector, session, horizon, origin, target
end and target value before accepting the intersection of original paired-eligible samples.
Every forecast is checked against its hash-verified original feature/target row and session close.

`compare_cases()` retains all 120 cases, NULL blocked scores/reasons, unmatched counts, paired
MAE/RMSE, percentage gains and company/horizon win/loss counts. Sensitivity groups use fixed
thresholds of 1,000 eligible training rows and 90% raw coverage, declared before viewing results.
`run()` validates both immutable inventories and creates new private comparison evidence/public
aggregate JSON. It never fits a model. The notebook embeds the complete new source, with
comparison recomputation and training controls false. Updated the academic text and generated
new PDF/DOCX; previous versions and PBIX are preserved.

## 5. Architecture and Data Flow

Pinned pooled export + explicit company-run manifest -> immutable hash validation -> exact
forecast/feature identity verification -> paired intersection -> aggregate results -> notebook,
report and handoff. No new framework, production resolver, authority registry or architecture
layer. Original fitting code is included unchanged as existing uncommitted development.
Private data/parameters remain ignored; public artifacts contain aggregate results and code.

## 6. Scientific and Mathematical Contracts

Unchanged fixed split: train September 1-October 16, 2026; validate October 19-30. HAR uses the
existing four historical RV regressors; future RV, missingness and session rules are unchanged.
MAE=mean(abs(prediction-actual)); RMSE=sqrt(mean(error**2)). Gain%=100*(pooledMAE-individualMAE)
/pooledMAE on identical shared samples. Negative means individual is worse; zero pooled MAE
makes the percentage undefined/NULL. Case win counts and observation-weighted pooled errors
are different estimands; equal-company MAE is separately recorded and also favors pooling.

This fixed-split comparison is separate from the earlier walk-forward study. October outcomes
were already observed. No significance, causality, strict-PIT, prospective-skill, portfolio-
forecast or profitable-trading claim. No validation-winner model-selection deployment rule.

## 7. Data Contracts and Provenance

Original export: `data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json`;
SHA `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.
Company run: `data/submission/company-models=14178012-838c-4139-b82c-e0a4c6b4b0d0/manifest.json`;
SHA `fa1c4ccffb91086b31d8743f2b9add7a18fa75a334076d77ac237176d90823f4`.
Final comparison: `data/submission/har-comparison=04b3edaf-0e36-4929-b839-be3557bdb0e6/manifest.json`;
SHA `8afa14051cfe43007dceca3d0659cd4b6df2a1d69e6d1f620e758f699c130104`.
Comparison source SHA `90742da720f920325895cbafacdc7e679679eb37f089962ab7c763374ae4193d`.
Original company source SHA `b5d3fe395fdce197a72b50d0f2950ea3b9e029e8ea6e2824c144d4fec059c6ba`
remains unchanged and matches the executed training evidence. Source/configuration lineage,
research classification and publication flags remain explicit; none was promoted to approval.

## 8. Files Changed

- `scripts/train_company_models.py`, `tests/unit/test_company_models.py`: inherited separate
  training implementation/tests, now reviewed for publication without rerunning training.
- `scripts/compare_company_har.py`, `tests/unit/test_company_har_comparison.py`: exact stored-
  forecast comparison and adversarial tests.
- `docs/results/COMPANY_MODEL_RESULTS.json`, `.md`: original 120-case aggregates preserved,
  Markdown extended with paired interpretation.
- `docs/results/POOLED_VS_COMPANY_HAR.json`, `.md`: complete matched/blocked results, company
  and horizon wins/losses, sensitivity and unmatched coverage.
- `notebooks/LABGDD_Acquisition_to_PowerBI.ipynb`: commented workflow/full source, sections 6a/6b.
- `docs/report/FINAL_ACADEMIC_REPORT.md`: measured comparison and scientific limitations.
- `docs/delivery/FINAL_ML_COMPARISON_DELIVERY.md`, `docs/delivery/FINAL_SUBMISSION_CHECKLIST.md`:
  exact selected report identities and final presentation status.
- `.github/workflows/checks.yml`: adds only the two focused company test files; fast Linux-only.
- `docs/handoffs/LABGDD_DIOGO_ML_HANDOFF.md`: latest complete handoff, explicitly requested update.
- `docs/handoffs/TASK_ACQUISITION_TO_POWERBI_NOTEBOOK_HANDOFF.md` and
  `docs/handoffs/TASK_SEPARATE_COMPANY_MODELS_HANDOFF.md`: inherited historical records committed unchanged.

No private forecast rows, coefficients, credentials, data, caches or generated binaries included.

## 9. Validation Evidence

Actual commands used the existing Python 3.11 environment with repository-root imports:

- `python -m scripts.compare_company_har`: final exact comparison, zero models refitted.
- `python -m pytest -q tests/unit/test_company_har_comparison.py tests/unit/test_company_models.py tests/unit/test_ml_improvement_sprint.py tests/unit/test_scientific_strengthening.py tests/unit/test_ml_defense.py tests/unit/test_cohort_submission.py tests/integration/test_cohort_delivery.py`:
  **87 passed in 35.31 seconds**. Covers all horizons, duplicates, mismatched source/targets/
  origins/company/horizon, invalid values/times, eligibility, missingness, zero denominator,
  company isolation, temporal leakage and replay.
- Network-disabled/read-only dedicated Linux image, first four files above: **58 passed,
  zero skips, in 4.42 seconds**. Final 19 comparison tests also passed independently after adding
  explicit company-level win counts. Earlier 58-test Linux run passed before that extension.
- Independent CSV recomputation verified all 120 case metrics and four horizon totals at
  relative tolerance 1e-14, all exact shared metadata, counts and private/public parity.
- Notebook: all 14 code cells passed headlessly in 8.344 seconds, with network/subprocess/write/
  mutation APIs denied, zero attempts, zero saved outputs; 92 cells/64 source snapshots verified.
  SHA `4c4f0a15408b8ad98e07521a40113849a47716885724cef2d50756fb073eb94c`.
- Ruff format **178 files**, Ruff lint, strict mypy **176 source files**, pip consistency,
  repository scanner and Git diff checks passed. Exact 16-file staged inventory verified;
  all 421 index files passed staged security, decoded notebook cells had no secret findings/
  outputs, and staged source bytes matched both executed training/comparison fingerprints.
  Staged aggregate JSON excludes fitted coefficients/scalers. `.env` is ignored/untracked.
- Both source manifests and all listed artifacts checked; original walk-forward manifest/all 36
  artifacts, previous 18-page PDF/DOCX and known-good PBIX independently verified unchanged.
- New DOCX reopened read-only in Word 16: 20 pages, nine figures, 13 tables, measured text checked.
  Windows.Data.Pdf reopened/rendered all 20 pages; comparison pages 12/13 visually inspected.
- Initial parser assumed manifest classification was a dictionary; corrected to the pinned
  symbol dimension before successful comparison. Two strict typing annotations/imports fixed.
  First successful analysis was extended for company counts; both private attempts preserved.
- No acquisition, real-model retraining, full Spark pipeline, new native DAX or holdout evaluation.
  Model-training tests use synthetic fixtures only.
  Hosted Linux CI passed all 18 steps, including focused tests, dependency consistency,
  `python -m build --no-isolation`, clean wheel smoke
  `python scripts/smoke_wheel.py dist/labgdd_v2-0.4.0-py3-none-any.whl --config config/project.toml`,
  offline CLIs and repository scanner. CI remains fast/Linux-only.

## 10. Quantitative Results

Separate-company completion by H5/15/30/60: 18/17/15/11; blocked 12/13/15/19. All-four companies:
AAPL, AMD, BAC, GOOGL, JPM, MSFT, NVDA, OXY, PFE, SLB, V. Blocked reasons: 54 insufficient training sessions,
three insufficient training rows, two missing validation populations. These are eligible-row
support failures, not claims that no raw bars exist.

Errors below are unannualized RV MAE/RMSE multiplied by 1,000. Positive gain favors individual.

| H | Shared n | Pooled MAE/RMSE | Individual MAE/RMSE | Individual gain % | Individual/pooled MAE wins |
| --- | --- | --- | --- | --- | --- |
| 5 | 22,267 | 0.385578/0.558340 | 0.393509/0.581243 | -2.06 | 8/10 |
| 15 | 20,373 | 0.485078/0.703749 | 0.511923/0.820226 | -5.53 | 7/10 |
| 30 | 18,051 | 0.572094/0.834026 | 0.585527/0.874158 | -2.35 | 7/8 |
| 60 | 14,165 | 0.697579/0.994266 | 0.734910/1.048157 | -5.35 | 9/2 |

74,856 matched samples from 75,943 pooled HAR rows: 98.57% shared coverage. Pooled-only 1,087=
1,082 unsupported-company-case rows plus five excluded V H60 samples; individual-only 0.
Individual wins 31 cases, pooled 30, no MAE ties. At H60 nine company wins do not offset V/OXY loss
magnitude. Under 1,000 training-row group loses aggregate MAE at every horizon by 16.57-49.43%.
Better-supported groups gain 0.30/0.59/0.75% at H5/15/30 but lose 1.54% at H60. High raw coverage
is not equivalent to eligible training support and does not guarantee specialization gains.

MS H15(-595.62%,51 training rows),GS H15(-267.13%,23 rows),V H60(-158.63%,476 rows) illustrate large
specialization losses. PFE H60 improves 31.83% with 251 training rows/100 validation rows. These
associations suggest instability but do not prove overfitting; no stored training-error curves
or independent test exist. Tiny samples, e.g. XOM H30 n=4, cannot support robust conclusions.

## 11. Architecture Decisions

Reuse immutable forecasts, exact identities and existing financial contracts. Preserve 59 NULL
cases rather than substituting pooled forecasts. No ADR/registry changed. Keep fixed-split
comparison distinct from walk-forward. Do not select/tune models from this observed ranking.
No new dependency, acquisition policy, architecture layer or production authority.

## 12. Security and Governance

No Alpaca request/credential access, signing, protected publication, November label or raw-data
transfer. No private coefficients/individual forecasts/BI binaries in Git. Native report and
validation outputs remain ignored. A Git clone supports synthetic tests and aggregate review;
licensed private data is separately required for numerical reproduction. Confirm Diogo's
recipient rights before transferring embedded-data PBIX/private observations. No automatic
message, cloud upload or Power BI Service publication occurred.

## 13. Problems and Limitations

59 company/horizon combinations remain blocked; no claim that all 30 companies have individual
models. Unknown availability/correction finality and declared, historically unverified research
membership persist. Overlapping targets, shared dates, sparse support and unequal company
populations limit inference. High-coverage/low-support groups are descriptive, not calibrated
selection policies. H60 has no matched low-raw-coverage group. No causal/significance/live-skill
or confirmed-overfitting conclusion. Course authorship/formatting and rehearsal remain human.

## 14. Current Project State

Comparison and updated delivery verified. Selected new 20-page report directory:
`data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/render/run=2646982b-ebd2-4215-9a4c-dfb75e3b1594/`.
PDF SHA `030a859fb96d3fd8d0f4012d3fbd814ee8838affa95f04f99af24629612c4cd8`;
DOCX SHA `2887263a3da187989a98d2b55bf3cd089b1c50547cb7a134f54503926a6ce792`;
render-manifest SHA `17ad2a0418b378edd1ac56639aeb0aeb8fb1fac4585c2ea770081f34ad4f9641`.
Existing PBIX at `data/submission/ml-defense=f508a315-d186-43f6-94c9-38c57793b9c0/LABGDD_V2_ML_Defense_Final.pbix`,
SHA `ccbbe47819457a63cd265170b08ec4f2c2685649adec7b739933d3354ca42556`, unchanged.
New comparison is companion evidence, not newly executed PBIX measures. Prior ZIPs retain
older reports; use the explicit new PDF/DOCX beside the known-good PBIX. Selected paths,
report/validation receipts and reproduction are in `docs/delivery/FINAL_ML_COMPARISON_DELIVERY.md`.

## 15. Recommended Next Step

Diogo should perform a bounded offline rehearsal before Sunday December 13: verify selected
checksums; read the paired results and 59 exact blocked reasons; open the new report/PBIX without
refreshing unprovisioned CSVs; trace one original forecast; show notebook sections 6a/6b and
explain 31 case wins versus aggregate losses, fixed split versus walk-forward, and sparse-data
limits. Confirm author/course formatting. Acceptance is an accurate five-minute demonstration,
not extra models or acquisitions. No further milestone is authorized.

## 16. Decisions Requiring Approval

None for this comparison and authorized development push. Additional acquisitions, feature/
eligibility redesign, holdout scoring, validation-based model selection, financial publication
or private-data transfer require separate authorization/review.

## 17. Next-Agent Continuation Instructions

Use only canonical LABGDD/main and final Git closure above. Read AGENTS.md, this handoff,
`docs/results/POOLED_VS_COMPANY_HAR.md`/JSON, company results and the final delivery guide.
Recompute from stored forecasts only: `python -m scripts.compare_company_har`; do not run
training/acquisition scripts to reproduce this comparison. Use exact paths/hashes, never newest
folders. Preserve all original models, observations, walk-forward evidence, PBIX and registries.
Do not inspect November, tune from these winners, modify LABGDD_NEW or start another phase.

**Review status:** READY FOR REVIEW - comparison complete; 59 model cases remain unavailable

**Next phase:** NOT STARTED
