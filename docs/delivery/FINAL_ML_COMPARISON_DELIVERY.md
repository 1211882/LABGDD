# Final pooled versus company HAR delivery

Verified December 10, 2026. Fixed-split stored-prediction comparison; zero new fitting,
observations, November labels or publication approvals. Read the updated Diogo handoff.

## Explicit selected evidence

- Original export: `data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json`;
  SHA-256 `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.
- Separate-company evidence: `data/submission/company-models=14178012-838c-4139-b82c-e0a4c6b4b0d0/manifest.json`;
  SHA-256 `fa1c4ccffb91086b31d8743f2b9add7a18fa75a334076d77ac237176d90823f4`.
  120 attempted cases: 61 complete, 59 blocked; 183 complete/177 blocked model records.
- Final comparison: `data/submission/har-comparison=04b3edaf-0e36-4929-b839-be3557bdb0e6/manifest.json`;
  SHA-256 `8afa14051cfe43007dceca3d0659cd4b6df2a1d69e6d1f620e758f699c130104`.
- Public results: `docs/results/POOLED_VS_COMPANY_HAR.json` and `.md`; all 120 cases,
  exact reasons, unmatched counts, company/horizon wins/losses and group sensitivity.
- Notebook: `notebooks/LABGDD_Acquisition_to_PowerBI.ipynb`, sections 6a/6b;
  SHA-256 `4c4f0a15408b8ad98e07521a40113849a47716885724cef2d50756fb073eb94c`.
  92 cells, 14 executable cells, 64 source snapshots. Default execution remains offline/read-only.

## New report, previous versions preserved

Directory:
`data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/render/run=2646982b-ebd2-4215-9a4c-dfb75e3b1594/`.

- `LABGDD_V2_Full_Cohort_Report.pdf`: SHA-256
  `030a859fb96d3fd8d0f4012d3fbd814ee8838affa95f04f99af24629612c4cd8`.
- `LABGDD_V2_Full_Cohort_Report.docx`: SHA-256
  `2887263a3da187989a98d2b55bf3cd089b1c50547cb7a134f54503926a6ce792`.
- `render-manifest.json`: SHA-256
  `17ad2a0418b378edd1ac56639aeb0aeb8fb1fac4585c2ea770081f34ad4f9641`.

Word 16 reopened the DOCX read-only: 20 pages, nine figures, 13 tables; new measured values
and text checked. Windows.Data.Pdf reopened/rendered all 20 pages; comparison pages12/13
were visually inspected. PDF receipt:
`data/submission/har-comparison=896b4ff2-9e34-486a-9c14-70c629e5507a/pdf-reopen=aeb3b433-ae79-472c-9fdd-78ed8365f79a/`.
That supporting receipt is under the earlier comparison attempt; the final analysis identity
is explicitly the 04b3edaf run above. Both attempts remain preserved.

## Power BI and private transfer

Keep the existing native PBIX unchanged:
`data/submission/ml-defense=f508a315-d186-43f6-94c9-38c57793b9c0/LABGDD_V2_ML_Defense_Final.pbix`,
SHA-256 `ccbbe47819457a63cd265170b08ec4f2c2685649adec7b739933d3354ca42556`.
The paired comparison is companion report/notebook evidence, not newly executed native DAX.
Previous ZIP packages retain their original reports; do not describe them as containing this
new comparison PDF. Use the explicitly selected new report alongside the existing PBIX.

No private file is sent, uploaded or licensed for redistribution by this handoff. A Git clone
supports synthetic tests and aggregate review; numerical reproduction needs permitted private
artifacts. Confirm recipient rights before transferring licensed data or an embedded-data PBIX.

## Reproduce analysis without retraining

```powershell
python -m scripts.compare_company_har
python -m pytest -q tests/unit/test_company_har_comparison.py tests/unit/test_company_models.py tests/unit/test_ml_improvement_sprint.py tests/unit/test_scientific_strengthening.py
```

Do not run the training scripts or acquisition cells to reproduce the comparison. No original
forecast is substituted for a missing individual forecast. More rows are not independent
evidence: overlap, sparse support, unknown availability and already observed October outcomes
prevent significance, causality or prospective-skill claims. No November scoring or next phase.
