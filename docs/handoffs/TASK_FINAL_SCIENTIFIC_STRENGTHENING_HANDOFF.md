# LABGDD V2 - Final Scientific Strengthening Handoff

December 9, 2026. VERIFIED means directly calculated/checked during this task. REPORTED
means inherited execution evidence. All new statistics are descriptive retrospective evidence.

## 1. Executive Summary

Status: Completed for scientific calculations, focused validation, updated academic
artifacts and implementation push/CI. Strengthened the fixed
30-company experiment using stored paired predictions. HAR lowers MAE on all ten validation
dates at every horizon against both baselines; gains persist under equal-company weighting
and non-Technology evaluation. No confirmatory significance, causal explanation or strict
PIT validity is claimed. No observations, fits, holdout labels or financial outputs changed.

## 2. Repository and Git State

Canonical path: `C:\Users\Deus\Documents\LABGDD`; branch `main`; origin:
`https://github.com/1211882/LABGDD.git`. Starting clean HEAD and fetched origin/main:
`929bead8f578968aa30cb7f4aed3ec20508a1d88`. Implementation commit:
`7e04c3851961b60edf7eccda10357962e5228ba0`, message
`feat(science): strengthen paired evaluation and academic defense`. Normal push
`929bead8..7e04c385` succeeded. Local HEAD, fetched origin/main and direct ls-remote matched;
the tree was clean. The final separate receipt changes only this handoff and has that
implementation commit as parent. Its own SHA and final HEAD/origin equality are recorded
in the final response because a commit cannot contain its own SHA. No tags or history
rewriting. No unrelated tracked changes were present. LABGDD_NEW was untouched.

## 3. Initial State and Dependencies

Inherited 383,018 real observations, 42 study dates, 32 training/ten validation sessions,
227,829 predictions and 75,943 shared evaluation samples. The accepted measurements,
models and publication governance remain inherited. Read the prior assessment, full-cohort
report, defense documentation and explicitly pinned export. Used CPython 3.11.9, existing
dependencies, Windows drawing/charting, Word 16 and Windows.Data.Pdf. No dependency added.

## 4. Implementation Details

`scripts/strengthen_science.py` verifies all 21 export hashes, exact cohort counts and UTC
validation-date inventory. `pair_records()` rejects duplicate/missing model predictions,
contradictory targets/keys, invalid numbers, wrong temporal scope and unsupported PIT flags.
`analyze()` calculates daily paired losses, company/group metrics, equal-company MAE,
Technology error contributions and non-Technology evaluation. All 321 stored aggregate
metric records reconcile with the recomputation. Null evaluation scores remain null.

`blocked_interval()` resamples whole-session paired effects with 20,000 replicates and
seed 20261209. The new figure renderer produces an eligibility heatmap and daily-loss chart.
The existing Word renderer accepts optional owned, checksum-pinned PNG evidence and embeds
the new figures while preserving its prior default interface. Updated the report, scientific
FAQ and Power BI presentation guides. The native PBIX itself was deliberately unchanged.

## 5. Architecture and Data Flow

Pinned immutable export -> paired forecast validation -> descriptive aggregates -> public
aggregate JSON/Markdown and fresh private science identity -> figures -> revised DOCX/PDF
and private package. No Spark execution, model fitting, new architecture/service, acquisition,
registry activation or financial transformation occurred. Existing PBIX company/sector views
support the defense; bootstrap results are companion report evidence, not PBIX measures.

## 6. Scientific and Mathematical Contracts

Existing future RV target sqrt(sum of squared future log returns), H=5/15/30/60, four actual
HAR RV regressors, twelve traced features, missingness and chronological split are unchanged.
For session d, calculate MAE over identical paired samples, then Delta_d = baseline MAE minus
HAR MAE. Positive Delta favors HAR. The bootstrap estimates the equally weighted mean of
ten session effects; it does not estimate observation-weighted pooled improvement. Daily
percentage reductions are calculated within each day before taking their median.

Equal-company MAE averages represented company MAEs, without imputing excluded companies.
Technology's absolute/squared error contributions use total absolute/squared loss denominators.
Squared-loss share decomposes MSE; RMSE is not additively decomposed. Non-Technology is an
evaluation slice of existing pooled fits, not leave-sector-out retraining.

## 7. Data Contracts and Provenance

Input manifest: `data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json`;
SHA-256 `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.
The selected private result is
`data/submission/science=3139a9e3-13b1-4f92-ba5c-da9b9a681845/statistics.json`;
SHA-256 `2c9cd98eb3e7edf385da1973ddda9cf5f206a3bdbd8048fc77a71644da133597`.
Its executed Python source SHA-256 is
`7fc87168346a3e2ca9cc8447263b59e0bad112d1955826473d58ae3722ee699a`.
The public JSON companion contains the same aggregate evidence. No private prediction rows
are committed. Original observations, model parameters and availability fields are preserved.

## 8. Files Changed

- `scripts/strengthen_science.py`: paired analysis/reconciliation and source-pinned summaries.
- `tests/unit/test_scientific_strengthening.py`: 11 synthetic pairing/weighting/bootstrap tests.
- `scripts/render_scientific_figures.ps1`: pinned scientific PNG generation.
- `scripts/render_cohort_delivery.ps1`: optional validated additional figures.
- `.github/workflows/checks.yml`: new focused tests in existing fast Linux-only CI.
- `docs/results/SCIENTIFIC_STRENGTHENING_RESULTS.json`: full numeric aggregates.
- `docs/results/SCIENTIFIC_STRENGTHENING.md`: daily MAEs, representation, company counts,
  sector differences, methods and limitations.
- `docs/report/FINAL_ACADEMIC_REPORT.md`: measured scientific strengthening.
- `docs/report/SCIENTIFIC_DEFENSE.md`: eight scientific defense answers.
- `docs/report/ML_DEFENSE_DEMO.md` and `docs/delivery/POWER_BI_ML_DEFENSE.md`: companion guidance.
- `docs/delivery/SCIENTIFIC_STRENGTHENING_DELIVERY.md`: final artifact identities/reproduction.
- `docs/delivery/FINAL_SUBMISSION_CHECKLIST.md`: strengthened delivery status.
- This handoff: `docs/handoffs/TASK_FINAL_SCIENTIFIC_STRENGTHENING_HANDOFF.md`.

Generated reports, PNGs, private receipts, ZIP and unchanged PBIX are Git-ignored.

## 9. Validation Evidence

Executed in the reviewed environment with canonical `src`/repository on PYTHONPATH:

- `python -m scripts.strengthen_science`: passed exact input hashes, model pairing,
  UTC/scope checks and reconciliation of all 321 original metric records.
- `python -m pytest -q tests/unit/test_scientific_strengthening.py tests/unit/test_ml_defense.py tests/unit/test_cohort_submission.py tests/integration/test_cohort_delivery.py`:
  **40 passed in 88.45 seconds**, including deterministic input-order replay and weighting.
- `python -m ruff format --check .`: **171 files formatted**; `ruff check .`: passed.
- `python -m mypy`: **170 source files**, no issues. `pip check`: no broken requirements.
- Repository security check: **400 candidates** before final handoff/delivery additions;
  final staged secret/tracking/audit checks passed for **402 index files**.
  `git diff --check` and `git diff --cached --check`: passed; exactly 14 reviewed files staged.
- Both PowerShell renderers parsed; deliberately incorrect source/figure hashes were rejected
  before rendering. New figures visually inspected; fonts/legend placement corrected.
- Final DOCX reopened read-only in Word: **12 pages, six figures**, new text/values present.
- Word PDF conversion failed; Windows.Data.Pdf independently reopened the final PDF and
  rendered **all 12 pages**, providing a successful native verification route.
- Final PBIX hash checked unchanged; no unnecessary refresh/rebuild or repeated DAX audit.
- Private package ZIP integrity and every included artifact hash verified.
- GitHub Actions [run 48370672887](https://github.com/1211882/LABGDD/actions/runs/48370672887)
  completed **successfully** for the implementation: Ubuntu 24.04, **18 successful steps,
  zero skipped, 99 seconds** (18:10:59-18:12:38 UTC). Formatting, lint, strict typing,
  configured focused core tests, dependencies, build, clean-wheel smoke, offline CLIs and
  repository checks passed. No Windows job. Exact remote pytest case count was not separately
  extracted. The handoff-only receipt uses the existing docs/handoffs CI path exclusion.

Initial strict-typing variable reuse and two Ruff findings were corrected before final
validation. Preliminary outputs were preserved separately; only the explicitly selected
final identities above are delivery evidence. Full Spark/scientific suite was not rerun.

## 10. Quantitative Results

Each of the eight horizon/baseline comparisons has **10/10 HAR-winning sessions**. Values
below use x1000 RV units for loss differences and bootstrap ranges.

| H | Baseline | Median daily MAE reduction | Mean daily Delta x1000 | Descriptive 95% bootstrap range x1000 |
| --- | --- | --- | --- | --- |
| 5 | Persistence | 20.75% | 0.104984 | 0.096631 to 0.113766 |
| 5 | Training Mean | 25.01% | 0.133673 | 0.112550 to 0.155624 |
| 15 | Persistence | 17.45% | 0.102944 | 0.087672 to 0.122510 |
| 15 | Training Mean | 36.95% | 0.287954 | 0.244048 to 0.334345 |
| 30 | Persistence | 22.05% | 0.153299 | 0.119661 to 0.194297 |
| 30 | Training Mean | 44.28% | 0.416780 | 0.342540 to 0.493825 |
| 60 | Persistence | 44.93% | 0.555235 | 0.410712 to 0.716312 |
| 60 | Training Mean | 44.83% | 0.498650 | 0.395693 to 0.610427 |

Actual session-level differences follow. Cells contain Persistence-minus-HAR /
Training-Mean-minus-HAR, x1000; full per-session MAEs/counts are in the analysis document.

| October session | H5 | H15 | H30 | H60 |
| --- | --- | --- | --- | --- |
| 19 | 0.106789/0.106374 | 0.086815/0.230072 | 0.118280/0.338789 | 0.418276/0.440459 |
| 20 | 0.130622/0.168082 | 0.171786/0.374608 | 0.300039/0.537368 | 0.990705/0.553040 |
| 21 | 0.082800/0.107990 | 0.097020/0.225569 | 0.164257/0.265620 | 0.479309/0.292401 |
| 22 | 0.121111/0.145821 | 0.124665/0.327051 | 0.167494/0.460547 | 0.399256/0.502920 |
| 23 | 0.101201/0.192405 | 0.093303/0.414758 | 0.108796/0.652704 | 0.586223/0.871497 |
| 26 | 0.094427/0.076728 | 0.126885/0.194463 | 0.140384/0.300998 | 0.465938/0.416728 |
| 27 | 0.108804/0.179820 | 0.086774/0.366045 | 0.184230/0.507716 | 0.981988/0.685040 |
| 28 | 0.104193/0.125922 | 0.078424/0.278774 | 0.175413/0.433566 | 0.234303/0.474151 |
| 29 | 0.087956/0.116374 | 0.082693/0.243115 | 0.107511/0.405888 | 0.692057/0.503320 |
| 30 | 0.111934/0.117212 | 0.081079/0.225088 | 0.066591/0.264604 | 0.304298/0.246941 |

All MAEs in the next table are x1000. P=Persistence; T=Training Mean.

| H | Pooled P/T/HAR | Equal-company P/T/HAR | Non-Technology P/T/HAR |
| --- | --- | --- | --- |
| 5 | 0.494597/0.523367/0.388115 | 0.657137/0.719363/0.497784 | 0.569900/0.584920/0.441102 |
| 15 | 0.589954/0.777781/0.487086 | 0.795506/1.174473/0.630884 | 0.701665/0.887076/0.553088 |
| 30 | 0.723605/0.992029/0.573060 | 1.135066/1.608029/0.740911 | 0.866041/1.153531/0.633372 |
| 60 | 1.264545/1.222026/0.726018 | 2.307486/2.169256/1.047761 | 1.670808/1.440143/0.773334 |

Equal-company HAR reductions versus Persistence are **24.25%,20.69%,34.73%,54.59%**.
Non-Technology reductions are **22.60%,21.17%,26.87%,53.71%** on n=9,750/8,465/6,882/4,766.
Technology sample shares are **56.62%,58.91%,62.25%,67.43%**; its shares of HAR absolute
loss are **50.70%,53.35%,58.27%,65.31%**, and of HAR squared loss **47.07%,49.73%,54.05%,62.54%**.
The JSON/analysis also gives both baselines' error shares and all company/horizon counts.

There are 21 represented companies, 16 at H60. ABBV,COP,GD,HEI,HII,LMT,NOC,TDG,TXT have no
paired validation; GS,LLY,MRK,MS,XOM additionally have none at H60. No zero MAE is substituted.

Sector eligible windows H5/H15/H30/H60 are Aerospace **17/0/0/0**, Defense **5/0/0/0**,
Energy **286/10/0/0**, Financials **376/25/4/0**, Healthcare **105/2/0/0**, Technology
**2309/545/189/66**. Candidate denominators per sector are **3234/1050/504/252**. All five
members are required. Common six-sector windows: **one H5, zero longer horizons**.

## 11. Architecture Decisions

No ADR or financial contract changes. Added a bounded reporting audit and backwards-compatible
optional figure input. Kept the already verified native BI model intact, using companion
presentation documents for new inference limits. Descriptive bootstrap output is not an
approved confirmatory testing protocol or publication authority.

## 12. Security and Governance

Zero market requests, model fits, November reads, new keys or approvals. No credentials were
needed or displayed. Only reviewed scripts/tests/docs/aggregate statistics enter Git. Private
observations, BI binary and execution/render artifacts remain ignored. Existing Bronze,
Silver, Gold, models and registries are unchanged. The PBIX embeds licensed observations;
the private package is not authorization for raw redistribution or service publication.

## 13. Problems and Limitations

Ten dates do not establish independent/exchangeable sessions or calibrated interval coverage.
Every observed daily effect is positive, so bootstrap exclusion of zero is conditional on
that empirical support. No p-values or conventional significance claim. Cross-day dependence,
overlapping labels, company correlation, nonrandom IEX selection, tiny company slices,
unverified historical membership/corrections and original availability remain. Equal-company
weighting can amplify one-sample companies. Non-Technology results do not prove unseen-sector
generalization. Unmatched sector means cannot rank six sectors. Live market-bar receipt
remains unverified by the inherited zero-bar session. No new numerical defect remains open.

## 14. Current Project State

Final 12-page report directory:
`data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/render/run=91563a11-46aa-46cc-93b3-3e93d5f9f8aa/`.
PDF SHA-256 `6d997e0422b2244629ee91d3971af876b3dcdde466173840a4f47fc7688ab8a6`;
DOCX SHA-256 `964e9ffe8d01f9592beeb36cf899beb83d3ed3aef819b72800e1793067d1b682`.
Final figures are under the selected science root at
`figures=762e0c26-8e53-45ab-87a8-46f8e90eaa8e/`.

The scientific private package is under that root at
`package=7395fb4f-74a2-467b-af1d-9cf0c96d4728/LABGDD_V2_Scientific_Final_Private.zip`:
**23 entries, 230,723,366 bytes**, SHA-256
`15f23a2230d28a81049c7fb07b05d85f984a9c021c39f2c32b03399b8cce232e`.
It includes revised report/figures, scientific aggregates/defense, receipts and the unchanged
PBIX. Previous full-cohort/PBIP packages remain preserved separately. The PBIX SHA-256 is
still `ccbbe47819457a63cd265170b08ec4f2c2685649adec7b739933d3354ca42556`;
its inherited 709 DAX checks are REPORTED, not rerun here.

## 15. Recommended Next Step

Rehearse the eight defense answers and the unchanged native BI slices, using the new report
as the scientific companion. Acceptance is a clear distinction between consistent historical
effects and unproven prospective/PIT/statistical validity. No new fit or acquisition needed.

## 16. Decisions Requiring Approval

None for this bounded task. A confirmatory or prospective protocol, additional authenticated
collection, holdout access or financial publication requires separate reviewed authorization.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD only. Read the scientific results, defense and delivery documents above.
Reuse the exact selected hashes, not filesystem recency. Run `python -m scripts.strengthen_science`
only when reproducing descriptive statistics, with fresh private outputs. Preserve the
original predictions/parameters, missingness, four actual HAR regressors, ten-date split,
false strict PIT status and no-p-value interpretation. Do not modify LABGDD_NEW or silently
advance to new acquisition, model training, holdout evaluation or publication.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
