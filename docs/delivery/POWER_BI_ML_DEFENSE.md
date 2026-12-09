# Native Power BI and ML defense receipt

Scientific validity companion: see `docs/results/SCIENTIFIC_STRENGTHENING.md` and
`docs/report/SCIENTIFIC_DEFENSE.md`. These add verified daily, equal-company and
non-Technology interpretation to the presentation. The native report already exposes
the relevant company/sector/horizon slices; its model and binary are preserved. The new
bootstrap ranges are report-side descriptive evidence, not new PBIX measures. Rehearse
Healthcare H60 with Training Mean and XOM H15 with Persistence to demonstrate exceptions.

Verified December 9, 2026. This is exploratory academic evidence, not publication approval.

## Open the final report

Canonical repository: `C:\Users\Deus\Documents\LABGDD`.
Task evidence root: `data/submission/ml-defense=f508a315-d186-43f6-94c9-38c57793b9c0/`.

Open `LABGDD_V2_ML_Defense_Final.pbix` in that exact directory. SHA-256:
`ccbbe47819457a63cd265170b08ec4f2c2685649adec7b739933d3354ca42556`.
It is a real native Desktop Save As output, subsequently copied byte-for-byte from
`project/LABGDD.pbix` to the descriptive final filename, then closed/reopened and queried.
No PBIP extension was renamed and no synthetic PBIX container was constructed.
An earlier defense PBIX remains preserved separately; use the explicit final identity.

The saved/reopened model contains 20 Ready tables, 29 measures, 40 relationships and five
pages. Native DAX reconciles 30 companies, six sectors and 383,018 actual minute observations.
692 cohort contexts and 17 additional forecast contexts passed on the reopened final file.
`final-reopened-feature-proof.json` verifies three stored forecasts, all twelve historical
features per model, UTC endpoints and null original-availability clocks. Twelve engineered
features are traced; only four RV lags are regressors of the fitted HAR-type baseline.

## Demonstrate one forecast

Follow [the five-minute script](../report/ML_DEFENSE_DEMO.md). On the ML Defense page select
Technology, AAPL, 2026-10-19, H=15 and `intraday_har_ols`. Select text origin
`2026-10-19 14:31:00 UTC` for one trace; clear the origin selector for the session chart.
The timestamp text selector avoids Desktop's default date-only range interpretation.

The exact sample ID is
`57fa38dde8ac5ffff3295b6a85a243e707c9b7b8bb27e020599f6a6e1c48c125`.
Historical inputs end at 14:31 UTC; future return endpoints are 14:32 through 14:46 UTC.
Actual RV is 0.001557779069503297; HAR prediction is 0.002423572126125662;
absolute error is 0.0008657930566223651. Persistence is closer on this individual sample.
The selected session has 315 paired origins per model; HAR MAE is 0.0002662892 and
RMSE is 0.0003260515 (rounded display). Origin filters affect the trace fact; the paired
metrics table deliberately retains the company/sector/date/H/model evaluation population.

All six slicers and rendered sample/feature rows were checked through native accessibility
controls in `final-native-ui-verified.json`. All five pages were navigated. Existing report
theme metadata is retained; no custom-theme import or exhaustive pixel-level review is claimed.

## Missing results and scientific limits

All 30 companies have observations, but only 21 have eligible paired validation results.
ABBV, COP, GD, HEI, HII, LMT, NOC, TDG and TXT must display unavailable diagnostics as BLANK,
not zero error. Consecutive historical/future windows and model/evaluation eligibility are
required. Sector-grouped individual errors are not sector portfolio volatility forecasts.

HAR-type has the lowest pooled retrospective MAE among the three baselines at all four
horizons. That does not establish significance, live predictive skill, or superiority at
every forecast. Training sessions are September 1-October 16, excluding September 14;
validation is October 19-30. No November labels were accessed. IEX is venue-specific;
historical classification, provider finality and original information availability remain
unverified. Strict PIT eligibility is zero. No acquisition or model refit occurred here.

## Reproduce checks without acquiring or fitting

Reuse completed export `data/exploratory/cohort_delivery/run=9da4ab9d-1446-41e1-8c80-0338dc842916/manifest.json`,
SHA-256 `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.
The source PBIP is `project/LABGDD.pbip` under the task root; the user's original
`data/powerbi/LABGDD.pbip` and PBIX are preserved.

```powershell
# Use the existing reviewed Python environment; no provider credentials are needed.
python -m pytest -q tests/unit/test_ml_defense.py tests/unit/test_cohort_submission.py tests/integration/test_cohort_delivery.py
python -m ruff format --check .
python -m ruff check .
python -m mypy
python scripts/check_repository.py
# Desktop's local Analysis Services port changes on each reopen; discover the actual port.
./scripts/verify_powerbi_native.ps1 -Port <actual-port> -ExpectedCsv data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/dax_expected.csv -EvidenceOutput data/submission/<fresh-cohort-receipt>.json
./scripts/verify_ml_defense.ps1 -Port <actual-port> -ProofPath data/submission/ml-defense=f508a315-d186-43f6-94c9-38c57793b9c0/trace-proof.json -ProofSha256 5ab106c3275f0f0ee3ec485f82ef3caa79faf6ba3362aa096f6612a9e7188868 -EvidenceOutput data/submission/<fresh-trace-receipt>.json
```

`scripts/build_ml_defense.py --output <fresh-existing-owned-directory>` rebuilds presentation
artifacts from the explicit export and checks its inventory; it never fits models. The PBIP
contains local absolute CSV references. Open the embedded-data PBIX without refreshing on
another machine unless the exact private pinned CSVs are provisioned and references reviewed.

Trace CSV: 227,829 predictions over 75,943 shared sample IDs; SHA-256
`d17f455efe776676d189e43d1919bdf54739da80025cc02244381d8bf456cdbb`.
All stored absolute errors reconcile exactly. `trace-lineage.json` pins feature/target,
prediction, model-parameter and return files. The demonstration figure uses 315 origins.

The existing seven-page academic report remains valid. The five-minute script has a separate
native Word-rendered DOCX/PDF appendix under
`data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/render/run=51e65610-05d9-4d02-a80c-cdf035803dea/`.
Generated reports, native BI binaries, model rows and the private submission package remain
ignored by Git. PBIX embeds licensed observations: keep it private; do not upload to GitHub
or Power BI Service or treat this receipt as raw-data redistribution authorization.

## December 9 supplementary ML sprint

The known-good PBIX and PBIP were deliberately preserved. Four expanding walk-forward
folds and original-forecast residual diagnostics are companion results, not native measures
inside that PBIX. Use `docs/results/ML_SPRINT_RESULTS.md` and the selected files in
`docs/delivery/ML_SPRINT_DELIVERY.md`. Private `walk-forward-metrics.csv` and
`residual-groups.csv` are reconciled optional import assets. They contain aggregate losses,
not replacements for the pinned original prediction trace. Do not mix their fold populations
with the original evaluation or interpret sector-grouped errors as portfolio forecasts.
No new native refresh or DAX validation is claimed for this sprint.
