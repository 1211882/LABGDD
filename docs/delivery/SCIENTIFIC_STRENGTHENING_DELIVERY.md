# Final scientific-strengthening delivery

Verified December 9, 2026. Reuses the fixed 30-company cohort; no new observations, fits,
November labels, financial transformations or publication approvals.

## Explicit selected artifacts

- Statistics: `data/submission/science=3139a9e3-13b1-4f92-ba5c-da9b9a681845/statistics.json`;
  SHA-256 `2c9cd98eb3e7edf385da1973ddda9cf5f206a3bdbd8048fc77a71644da133597`.
- Aggregate analysis: `docs/results/SCIENTIFIC_STRENGTHENING.md` and its JSON companion.
  Includes daily MAEs, loss differences, company counts, error contributions and sector slices.
- Figures: `data/submission/science=3139a9e3-13b1-4f92-ba5c-da9b9a681845/figures=762e0c26-8e53-45ab-87a8-46f8e90eaa8e/`.
  Both the eligibility heatmap and daily paired-loss chart were visually checked.
- Final report directory:
  `data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/render/run=91563a11-46aa-46cc-93b3-3e93d5f9f8aa/`.
  Render-manifest SHA-256 `f3048276948b26270c56bcd70d39e039874108e55b6287be6020a50a11fb009e`.
- Final PDF: `LABGDD_V2_Full_Cohort_Report.pdf` in that directory;
  SHA-256 `6d997e0422b2244629ee91d3971af876b3dcdde466173840a4f47fc7688ab8a6`.
- Final DOCX: `LABGDD_V2_Full_Cohort_Report.docx` in that directory;
  SHA-256 `964e9ffe8d01f9592beeb36cf899beb83d3ed3aef819b72800e1793067d1b682`.
- Defense: `docs/report/SCIENTIFIC_DEFENSE.md` answers the eight scientific questions.

The DOCX reopened read-only in Word 16, verified as 12 pages/six inline figures with the
new scientific text and measured values. Word's PDF converter failed; Windows.Data.Pdf
then reopened and rendered all 12 PDF pages successfully. The final PDF receipt is under
`data/submission/science=3139a9e3-13b1-4f92-ba5c-da9b9a681845/pdf-reopen=8b48d7e4-9072-443d-b646-e8e65af1571b/`.
Existing report versions were preserved.

## Power BI boundary

Use the unchanged verified `LABGDD_V2_ML_Defense_Final.pbix` described in
`POWER_BI_ML_DEFENSE.md`. Its SHA-256 remains
`ccbbe47819457a63cd265170b08ec4f2c2685649adec7b739933d3354ca42556`.
The presentation guide and defense script now explain the strengthened scientific evidence.
The new bootstrap statistics are companion report results, not embedded PBIX measures.
No unnecessary native project refresh, model edit or binary regeneration occurred.

## Main findings and limits

HAR lowers daily paired MAE on all ten dates at every horizon against both baselines.
Median daily improvements versus Persistence are 20.75%,17.45%,22.05%,44.93% for H5/15/30/60.
Equal-company and non-Technology evaluation retain aggregate improvements. The latter is a
slice of the same fitted pooled model, not leave-sector-out retraining.

The whole-session bootstrap uses 20,000 replicates and seed 20261209. Its equal-session
estimand differs from pooled observation weighting. Ten observed positive daily effects
produce positive conditional bootstrap support; independence/exchangeability and useful
prospective coverage remain unproven. No p-values or conventional significance claim.

There is one common eligible six-sector H5 window, none at longer horizons. Nine companies
have no paired validation results; five more have none at H60. Missing scores remain null.
Sparse IEX observations, declared classification, provider corrections, unknown information
availability and untouched November holdout remain explicit limitations.

## Reproduce without fitting or acquisition

```powershell
python -m scripts.strengthen_science
python -m pytest -q tests/unit/test_scientific_strengthening.py tests/unit/test_ml_defense.py tests/unit/test_cohort_submission.py tests/integration/test_cohort_delivery.py
./scripts/render_scientific_figures.ps1 -StatisticsPath <exact-fresh-statistics.json> -StatisticsSha256 <verified-sha256> -OutputRoot <owned-science-directory>
./scripts/render_cohort_delivery.ps1 -SubmissionRoot data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e -AuditSha256 d8d25e871c3faac81c5892529321554f946078639e532a4b2c3de83858f11229 -ReportMarkdown docs/report/FINAL_ACADEMIC_REPORT.md -AdditionalFiguresManifest <exact-figure-manifest.json> -AdditionalFiguresSha256 <verified-sha256>
```

Use fresh explicit output identities and verify checksums. Do not select files by recency.
Generated reports, evidence receipts, private observations and BI binaries remain Git-ignored.
