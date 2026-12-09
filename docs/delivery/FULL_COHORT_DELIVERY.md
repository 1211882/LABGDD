# Full research-cohort academic delivery

December 9, 2026. All outputs below are exploratory, not approved financial publications.

Final native PBIX save/reopen and ML-defense reconciliation are now verified separately:
see [the explicit final artifact and demonstration](POWER_BI_ML_DEFENSE.md). The original
cohort project and all evidence listed below remain preserved.

The exact separately authorized inventory was consumed once: 42 successful HTTP requests,
350,336 new observations for 28 symbols. Existing AAPL/MSFT evidence was reused. No new
requests, subscription changes, November labels or publication activation are authorized
by this document. Current account access and $0 additional cost were explicitly confirmed
by the user before dispatch. Generic pricing is not independent account/billing evidence.

## Selected immutable evidence

- Capture: `data/exploratory/cohort_expansion/execution=5ea7b755-98b5-444f-91ca-61ec76b9ec76/manifest.json`;
  SHA-256 `672f60a5fbae729a3ae94a5efcdf213f7e22567cb48d74edb8af039c3136617b`.
- Combined index: `data/exploratory/cohort_expansion/combined-bronze-index-5ea7b755.json`;
  SHA-256 `b84628dbd5c61039199dd637a59f930fe1fa89f3289bb0c0006fdcf69ecf3fbc`.
- Silver: `data/exploratory/silver/dataset=cohort-32843787e9ee9d8f2146/run=0dd1d988-e29c-4c98-ac81-1785baa5c884/manifest.json`.
- Native measurement files: `data/exploratory/cohort_delivery/run=9bbdc9eb-a76e-49ec-aae7-29698359eb6c/`;
  sealed externally by `data/exploratory/cohort_expansion/native-checkpoint-5ea7b755.json`,
  SHA-256 `393444828201c7b20b611484c8a5e397501d5684dae1cf293614cc6224829249`.
- Completed export: `data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json`;
  SHA-256 `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.
- Independent audit: `data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/audit.json`;
  SHA-256 `d8d25e871c3faac81c5892529321554f946078639e532a4b2c3de83858f11229`.
- Power BI project: `data/submission/powerbi=8436abbf-7b11-4ac3-ac72-f4b35dee6f02/`.
- Final rendering: `data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/render/run=816def86-3d85-440a-a034-cacda3809d26/`;
  render-manifest SHA-256 `19f48dd48f5aa57b659a90b640f9c64d132335ad35940afc5ff8a5c1b0644bd9`.

## Reconcile and reproduce reports without new acquisition

```powershell
python -m scripts.prepare_cohort_submission --manifest data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json --sha256 13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220
python -m scripts.verify_cohort_financial_parity --manifest data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json --sha256 13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220 --output data/submission/<fresh-parity-receipt>.json
./scripts/render_cohort_delivery.ps1 -SubmissionRoot data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e -AuditSha256 d8d25e871c3faac81c5892529321554f946078639e532a4b2c3de83858f11229 -ReportMarkdown docs/report/FINAL_ACADEMIC_REPORT.md
```

Outputs are fresh identities; never overwrite existing evidence. Source/manifest pins must
be reviewed, not replaced merely to make validation pass. Native output was computed before
the scalar reference's empty-history reason correction; that correction does not change
Spark results. Old source fingerprints remain intact. Checkpoint resumption intentionally
requires the original processing-source identity; do not bypass it after package changes.
The finished export can be audited directly with the commands above.

## Native Power BI

Open the exact `LABGDD.pbip` above; local cache and source CSVs are private. The model was
refreshed natively (19 Ready tables, 26 measures, 36 relationships) and 692 DAX contexts passed.
The five pages retain individual charts and add sector coverage and eligibility.
All 30 companies have observations; only 21 have eligible paired validation diagnostics.
ABBV, COP, GD, HEI, HII, LMT, NOC, TDG and TXT must not show zero error for absent diagnostics.

A PBIP is not a PBIX. Use Desktop File > Save as, select Power BI report (*.pbix), then
verify the actual file and reopen it. Do not rename a PBIP to PBIX. Microsoft documents
this conversion through Desktop only:
https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview
Do not publish to Power BI Service or redistribute embedded raw market data.

## Scientific limits

383,018/491,400 scheduled minutes were observed; 108,382 remain absent. IEX is venue-specific.
All six sectors have some complete-population windows, but only 3,939/30,240 are eligible.
Research membership is declared, historically unverified classification. Grouped company
forecast errors are not portfolio forecasts. Strict point-in-time eligibility remains zero;
no November holdout, significance, emergence or authoritative publication claim is made.

See `COHORT_ACQUISITION_RESULTS.json`, `COHORT_DELIVERY_RESULTS.json` and the final handoff
for actual counts, metrics, source identities and the remaining native-file verification.
