# One-day ML sprint: selected delivery evidence

Verified December 9, 2026. Supplementary exploratory analysis; publication approval unchanged.
The original October 19-30 evaluation, all 21 source export artifacts and PBIX are preserved.

## Explicit identities

- Input export: `data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json`;
  SHA-256 `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.
- Sprint: `data/submission/ml-sprint=197b10b9-7dfd-494a-8f77-69d502f45852/`;
  manifest SHA-256 `be1fc6f55e62c22062553bd464d96d1b5a12b00cffee4114961719b7b421a820`.
  Its 36 artifacts total 175,626,246 bytes: 16 fitted-parameter records, 16 forecast CSVs,
  full results, 60 high-error provenance records and two aggregate companion CSVs.
- Public aggregates: `docs/results/ML_SPRINT_RESULTS.json` and `ML_SPRINT_RESULTS.md`.
  They contain no individual proprietary forecast/feature rows or fitted coefficients.
- New figures: `figures=dd3ab1c5-04fd-4c1a-892a-62675ec9e979/` under the sprint root.
  Walk-forward MAEs, ex post realized-target regimes and intraday errors were visually checked.
- Selected combined figures: `report-figures=6bbdea51-746e-4938-92cc-7602a5d046ae/` under that root;
  manifest SHA-256 `3c71679b7985a42fb3bb1c2f853da742dbbce7fe264652e3ac1a405bad60d207`.
  Includes the two previously verified scientific figures with unchanged bytes.
- Final report directory:
  `data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/render/run=c1221640-0b12-40cc-95d6-2233e7cc6e12/`.
  Render-manifest SHA-256 `6d6986a5205f59610da32f9eb00b5aa2660ff85d87320c5d34b4a302ebb5c54e`.
  PDF `LABGDD_V2_Full_Cohort_Report.pdf`, SHA-256
  `4af9a7639b21515c3d03c3b429dc913be7317db9be2ffab55629614255ddab2c`.
  DOCX `LABGDD_V2_Full_Cohort_Report.docx`, SHA-256
  `daf3451d2183f349ca01d51c1b8b2eb5fbd6de5672a4e78c5deaaecc8824e23f`.
- DOCX reopened read-only in Word 16: 18 pages, nine inline figures, 12 tables; new text and
  measured values checked. Windows.Data.Pdf reopened/rendered all 18 PDF pages; receipt
  `pdf-reopen=9b2f6ae4-90a5-40cb-afe4-e7a84243440e/` under the sprint root.
- Known-good PBIX:
  `data/submission/ml-defense=f508a315-d186-43f6-94c9-38c57793b9c0/LABGDD_V2_ML_Defense_Final.pbix`,
  unchanged SHA-256 `ccbbe47819457a63cd265170b08ec4f2c2685649adec7b739933d3354ca42556`.
  Prior native validation: 30 companies, six sectors, 383,018 bars, five pages and 709 DAX
  contexts. Those native checks were not repeated; the binary hash was verified this sprint.

## Reproduction

Use the existing CPython 3.11 scientific environment and repository-root imports. No secrets,
network access or model service is required. Private input data must already be present with
permitted academic use. These commands create fresh outputs; never choose files by recency.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$PWD\src;$PWD"
python -m scripts.ml_improvement_sprint
python -m pytest -q tests/unit/test_ml_improvement_sprint.py tests/unit/test_scientific_strengthening.py
./scripts/render_ml_sprint_figures.ps1 -StatisticsPath <exact-fresh-results.json> -StatisticsSha256 <verified-sha256> -OutputRoot <owned-sprint-root>
./scripts/render_cohort_delivery.ps1 -SubmissionRoot data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e -AuditSha256 d8d25e871c3faac81c5892529321554f946078639e532a4b2c3de83858f11229 -ReportMarkdown docs/report/FINAL_ACADEMIC_REPORT.md -AdditionalFiguresManifest <exact-verified-figure-manifest> -AdditionalFiguresSha256 <verified-sha256>
```

Preserve the selected originals. New refits need not reproduce binary UUIDs; the pinned inputs,
fold identities, training parameters and predictions define numerical replay. Fold 1 H5 was
replayed with reversed input and exactly matched all parameters and 29,061 prediction rows.
All 48 model MAE/RMSE pairs independently reconcile from 487,668 private prediction rows.

## Interpretation and safe presentation

HAR wins pooled MAE/RMSE in all 16 fold/horizon cells, including non-Technology aggregate MAE.
Some individual companies and low-/mid-volatility regimes favor baselines. HAR underpredicts
high realized volatility and loses final-bin H60 MAE to Persistence. Fold 2 H60 is markedly
harder; composition and date changes prevent causal or significance claims. Fold 3/4 reuse
previously observed October evaluation dates. Ridge was omitted to prioritize verified P0.

Use the existing PBIX with the companion figures; do not imply the new results are embedded
native measures. Missing company scores remain unavailable. Read the complete Diogo handoff
before changing anything. Do not acquire observations, inspect November, tune to evaluation
results, change financial contracts or activate publications. Private files/PBIX embed licensed
evidence: do not upload, publish or transfer them without confirming recipient rights.
