# LABGDD V2 - Authorized Full-Cohort Academic Delivery Handoff

Date: December 9, 2026. VERIFIED means directly executed/inspected during this task.

## 1. Executive Summary

Status: Partial solely for standalone PBIX save/reopen; acquisition, full-cohort processing,
retrospective diagnostics, native Power BI model/DAX, DOCX/PDF and report package are verified.
Executed the exact authorized remaining-28-symbol inventory once, without requesting AAPL/MSFT.
All 30 configured companies now have real observations across the 42 study sessions. Six
sectors have some eligible declared-research windows. No financial registry was activated.
No authoritative publication, strict point-in-time validity or later milestone is claimed.

## 2. Repository and Git State

Canonical repository: C:\Users\Deus\Documents\LABGDD; branch main. Starting commit:
`5a18b004a7c6a72201d578f53939b2e9a59f2cb8`. Initial working tree was clean. Origin:
`https://github.com/1211882/LABGDD.git`. Implementation commit: `33d8b363fe8a7f34666b63e319dd803bce37f10d`, message
`feat(delivery): complete authorized 30-company academic cohort`. Normal fast-forward push
`5a18b004..33d8b363` succeeded. Fetched origin/main and direct ls-remote matched; tree was
clean. This final receipt is a separately reviewed documentation-only descendant. Its own
SHA cannot be embedded in itself and is reported in the final response. No code changes
follow the tested implementation; the receipt is separately checked and pushed normally.
No tags were created. Historical LABGDD_NEW was not modified. No unrelated changes existed.

## 3. Initial State and Dependencies

Inherited the configured 30-company mapping, accepted v2.0.0 measurements, existing immutable
Bronze and native Silver/Gold engines, cohort orchestration and the verified two-symbol
study. Read AGENTS.md and the preceding cohort handoff. Reused the existing Python 3.11
validation environment and Linux image labgdd-pilot-deployment:review (Python 3.11.18,
Spark 4.3.0/Java 21). Power BI Desktop and Word 16 were already installed. No dependency,
subscription, account, production authorization or infrastructure layer was added.

## 4. Implementation Details

Used `acquire_proposed_inventory` under fresh chat authorization for the exact raw inventory
hash below. The operator, destination, 28 symbols/42 sessions and budgets matched. Current
personal-account historical IEX entitlement and $0 additional cost were user-confirmed before
dispatch; official free-plan documentation was checked. This is not an independent invoice
audit. Credential loading used the existing local .env convention without displaying values.

Native acquisition and financial transformations were reused. Reporting originally retained
all native measurement dictionaries and reached about 8.6 GiB container memory. After every
measurement dataset had a Spark _SUCCESS marker, the reporting process was deliberately
stopped (exit 137 after the stop timeout), preserving all native files. Explicit external
checkpoint sealing and `resume_cohort_reporting.py` resumed only reporting, using batch CSV
export and minimal columns. `export_reporting` now processes one forecast horizon at a time;
a regression proves identical predictions and grouped metrics. No acquisition was repeated.

Real HEI data exposed an oracle defect: an entirely missing window's empty membership set
was incorrectly labelled membership_boundary. `analytics.individual` now treats only multiple
observed membership definitions as contradictory. Missing windows remain null/ineligible with
incomplete_return_window/incomplete_fixed_window. Four horizon-specific regressions and real
native parity passed. Spark outputs, financial formulas and frozen evidence were unchanged.

## 5. Architecture and Data Flow

84 explicit, checksum-pinned Bronze acquisitions (42 reused and 42 new) feed the existing
native Silver and Individual Gold engines. Persisted files feed bounded Arrow reporting,
accepted scalar sector calculations and chronological retrospective diagnostics. No second
Spark architecture, driver-side observation collection or production authorization bypass
was introduced. The interrupted native run stays isolated; its complete physical datasets
are externally sealed, not registered as approved. The completed reporting run has its own
identity and checksum manifest. Checkpoint resumption fails closed if its original processing
source differs; do not bypass that guard after the oracle correction. Audit the finished
export directly, or review exact source compatibility before recomputing.

## 6. Scientific and Mathematical Contracts

Unchanged H={5,15,30,60}, UTC/XNYS sessions, raw adjustment and no cross-symbol/session returns.
Individual log returns use consecutive prices. Fixed RV is sqrt(sum(r^2)); rolling volatility
uses sample standard deviation. Exact equal-weight rebalanced portfolio log return is
log(sum(exp(r_i))/N), distinct from mean log return. Full five-member sector populations are
required. Pairwise correlation needs complete, nonconstant paired histories. HHI uses member
realized-variance shares with the full population; effective breadth=(1-HHI)/(1-1/N).
Missing observations are not filled; metric-specific undefined reasons remain separate.

ML retains twelve features, training-only preprocessing, persistence/training mean/HAR OLS,
32 training sessions and 10 validation sessions (October 19-30). Targets remain within their
session/split. Comparisons use common paired samples; pooled errors are recomputed, not
averaged company RMSE. Sector-grouped individual errors are not portfolio forecasts. Original
availability remains unknown; strict PIT eligibility is zero and November holdout untouched.

## 7. Data Contracts and Provenance

The configured cohort, research-reference files, proposed inventory and approved registries
remain unchanged. Historical membership is declared research classification, not verified
listing/sector evidence. Native processing source predates the scalar oracle reason fix;
old fingerprints were preserved rather than rewritten. Both executed reporting-script hashes
match their recorded native-input receipt.

- Authorized inventory SHA-256: `e7ca6c5c8737380506cdaf350a3b247c41e997ab276c863e5ecbf56ad4706ddf`.
- Capture: `data/exploratory/cohort_expansion/execution=5ea7b755-98b5-444f-91ca-61ec76b9ec76/manifest.json`;
  SHA `672f60a5fbae729a3ae94a5efcdf213f7e22567cb48d74edb8af039c3136617b`.
- Combined index SHA: `b84628dbd5c61039199dd637a59f930fe1fa89f3289bb0c0006fdcf69ecf3fbc`.
- Silver run: `0dd1d988-e29c-4c98-ac81-1785baa5c884`, dataset `cohort-32843787e9ee9d8f2146`;
  manifest SHA `56dd5d2264a750cd883b6f86eea8c7bef0a3a521d5c5b50d0ca3cdea4af1f328`.
- Native measurement run: `9bbdc9eb-a76e-49ec-aae7-29698359eb6c`; external checkpoint SHA
  `393444828201c7b20b611484c8a5e397501d5684dae1cf293614cc6224829249`.
- Completed export run: `9da4ab9d-1446-41e1-8c80-0338dc842916`; manifest SHA
  `13c2fc75d02ef3f64906b4823dcdba685c2b328314a6ced1cf937ea3f466b220`.
- Independent audit: `data/submission/cohort=e241398b-000f-403d-9cee-5093ebf6ed8e/audit.json`;
  SHA `d8d25e871c3faac81c5892529321554f946078639e532a4b2c3de83858f11229`.
- Final rendering run: `816def86-3d85-440a-a034-cacda3809d26`; render-manifest SHA
  `19f48dd48f5aa57b659a90b640f9c64d132335ad35940afc5ff8a5c1b0644bd9`.
- Academic ZIP run: `ac785c76-de0e-4626-9e9b-b0a59e9a9e42`; ZIP SHA
  `acf5dba0d42919a5f857c5d43556818c3b19f7d7197c01164b81836e4b85e07f`.

All private evidence remains under canonical V2-owned data paths, excluded from Git.

## 8. Files Changed

Code: `scripts/cohort_delivery.py` (horizon-batched reporting);
`scripts/resume_cohort_reporting.py` (explicit checkpoint/report resume);
`scripts/prepare_cohort_submission.py` (independent reconciliation and report/DAX references);
`scripts/verify_cohort_financial_parity.py` (real scalar/native and legacy comparison);
`scripts/render_cohort_delivery.ps1` (native figures/DOCX/PDF);
`scripts/package_cohort_delivery.py` (verified report-only ZIP);
`scripts/verify_powerbi_native.ps1` (sector/date/window DAX contexts);
`src/labgdd/analytics/individual.py` (empty-history reason correction).

Tests: `tests/unit/test_cohort_submission.py`, `tests/unit/test_individual_measurements.py`.
CI: `.github/workflows/checks.yml` adds focused reconciliation tests; fast Linux-only remains.
`.gitattributes` preserves the new renderer's LF bytes.

Documentation: `README.md`, `docs/report/FINAL_ACADEMIC_REPORT.md`,
`docs/delivery/REPRODUCTION_GUIDE.md`, `docs/delivery/FINAL_SUBMISSION_CHECKLIST.md`,
`docs/delivery/FULL_COHORT_DELIVERY.md`, `docs/delivery/COHORT_ACQUISITION_RESULTS.json`,
`docs/delivery/COHORT_DELIVERY_RESULTS.json` and this handoff. No files removed.
Generated CSV/Parquet, raw response captures, model parameters, caches, Office files and native
BI files remain ignored, not staged. Existing approved publications were not modified.

## 9. Validation Evidence

Actual commands/results:

- `python -m ruff format --check .`: 167 files formatted; `python -m ruff check .`: passed.
- `python -m mypy`: strict typing passed, 166 source files; `python -m pip check`: passed.
- Linux no-network staged-source pytest across the ten core/reconciliation unit files, four
  focused delivery/streaming integrations and native cohort Spark integration: 264 passed,
  zero skips, 210.20 seconds. Earlier pre-oracle-fix run: 260 passed in 196.47 seconds.
- `python -m pytest -q tests/unit/test_individual_measurements.py`: 9 passed (four new horizons).
- Focused cohort/reconciliation regressions: 21 passed in 40.51 seconds.
- `python -m scripts.verify_cohort_financial_parity ...`: passed 61,980 real reference/native
  rows for all 30 symbols on September 1, all four horizons. Maximum absolute error
  2.8975303059675106e-16; tolerances absolute 1e-12/relative 1e-10. All 173,544 historical
  AAPL/MSFT financial rows matched within tolerance, with exact eligibility/reasons.
- `python -m scripts.prepare_cohort_submission ...`: passed checksums, independent coverage,
  null/eligibility consistency, prediction errors/group metrics, train-only preprocessing,
  temporal bounds and holdout exclusions.
- `verify_powerbi_native.ps1`: 692 DAX contexts passed. All 19 native tables Ready; 26 measures,
  36 relationships, five pages. Reopened PBIP verified 30 symbols/six sectors/383,018 bars.
- `render_cohort_delivery.ps1`: native Word 16 DOCX and seven-page PDF, four measured figures.
  DOCX ZIP/XML and PDF header/EOF/page objects verified. `package_cohort_delivery.py`: ZIP CRC
  and artifact checksums passed; raw data/caches/PBIX excluded.
- `python -m build --no-isolation`: passed; `scripts/smoke_wheel.py` passed clean installation,
  imports, module/console CLIs and installed pip check.
- Repository and exact staged security scans passed for 388 files; `git diff --cached --check` passed. GitHub Actions [run 48199551679](https://github.com/1211882/LABGDD/actions/runs/48199551679)
  passed for exact implementation SHA 33d8b363fe8a7f34666b63e319dd803bce37f10d. Ubuntu
  job 147948045584 completed all 18 steps successfully, 00:50:16-00:51:32 UTC (76 seconds),
  including formatting, lint, strict typing, focused tests, dependency checks, build, clean
  wheel smoke, offline CLIs and security. No Windows CI was enabled. Documentation receipt
  changes only this ignored handoff path; no new application CI result is implied.

Intermediate failures were preserved: memory-heavy reporting stopped safely; native outputs
reused. Docker was stopped before the final Linux attempt; restarting existing Docker Desktop
allowed the successful rerun. Word SaveAs with an inline PowerShell result blocked; explicit
scalar COM arguments fixed the renderer and a fresh final rendering completed. A naive raw
Git-blob comparison flagged JSON line-ending normalization; the authorized raw inventory SHA
and Git-normalized contents both remained unchanged. No check was suppressed.

## 10. Quantitative Results

42 logical authenticated requests, 42 successful pages, zero retries/429/401/403. New capture:
350,336 valid observations, zero duplicates/conflicts/invalid/out-of-session/misaligned rows;
35,904,012 response bytes. Dispatch ran December 8, 23:46:11.879123-23:47:31.459529 UTC.
All AAPL/MSFT rows below are reused. Every company has 16,380 scheduled minutes.

| Symbol | Sector | Observed | Expected | Missing |
| --- | --- | --- | --- | --- |
| AAPL | Technology | 16379 | 16380 | 1 |
| ABBV | Healthcare | 10955 | 16380 | 5425 |
| AMD | Technology | 15259 | 16380 | 1121 |
| BA | Aerospace | 13298 | 16380 | 3082 |
| BAC | Financials | 16235 | 16380 | 145 |
| COP | Energy | 12827 | 16380 | 3553 |
| CVX | Energy | 12558 | 16380 | 3822 |
| GD | Defense | 10096 | 16380 | 6284 |
| GE | Aerospace | 14517 | 16380 | 1863 |
| GOOGL | Technology | 16357 | 16380 | 23 |
| GS | Financials | 11337 | 16380 | 5043 |
| HEI | Aerospace | 5395 | 16380 | 10985 |
| HII | Defense | 5548 | 16380 | 10832 |
| JNJ | Healthcare | 12914 | 16380 | 3466 |
| JPM | Financials | 15310 | 16380 | 1070 |
| LLY | Healthcare | 11159 | 16380 | 5221 |
| LMT | Defense | 8253 | 16380 | 8127 |
| MRK | Healthcare | 13936 | 16380 | 2444 |
| MS | Financials | 13325 | 16380 | 3055 |
| MSFT | Technology | 16303 | 16380 | 77 |
| NOC | Defense | 8173 | 16380 | 8207 |
| NVDA | Technology | 16377 | 16380 | 3 |
| OXY | Energy | 16006 | 16380 | 374 |
| PFE | Healthcare | 15435 | 16380 | 945 |
| RTX | Defense | 11115 | 16380 | 5265 |
| SLB | Energy | 16127 | 16380 | 253 |
| TDG | Aerospace | 10714 | 16380 | 5666 |
| TXT | Aerospace | 7851 | 16380 | 8529 |
| V | Financials | 15374 | 16380 | 1006 |
| XOM | Energy | 13885 | 16380 | 2495 |

| Sector | Observed | Expected | Missing | Eligible windows |
| --- | --- | --- | --- | --- |
| Aerospace | 51775 | 81900 | 30125 | 17 |
| Defense | 43185 | 81900 | 38715 | 5 |
| Energy | 71403 | 81900 | 10497 | 296 |
| Financials | 71581 | 81900 | 10319 | 405 |
| Healthcare | 64399 | 81900 | 17501 | 107 |
| Technology | 80675 | 81900 | 1225 | 3109 |

Full cohort: 383,018/491,400 observed minutes (77.9442%), 108,382 missing. Silver has
383,018 unique canonical bars, zero quarantine and duplicate groups. Native Gold contains
491,400 returns (326,835 eligible), 1,960,560 rolling rows (614,499 eligible), and 151,200
fixed windows (63,648 eligible). Physical output: two Parquet files per dataset; respectively
37,336,422 / 13,475,230 / 1,635,984 bytes. All 38 physical timestamp columns checked are UTC
INT64 microseconds. Sector export: 30,240 windows; 3,939 eligible and 26,301 missing-bar reasons.
Feature export: 1,965,600 candidates, 289,705 financially complete; 227,829 prediction rows.
All 12 pooled model/horizon runs completed. Pooled diagnostics below are rounded displays:

| Model | H | Paired N | MAE | RMSE |
| --- | --- | --- | --- | --- |
| intraday_har_ols | 5 | 22477 | 0.0003881146 | 0.00056383418 |
| intraday_har_ols | 15 | 20603 | 0.0004870858 | 0.00070672154 |
| intraday_har_ols | 30 | 18229 | 0.00057305959 | 0.00083531993 |
| intraday_har_ols | 60 | 14634 | 0.00072601753 | 0.0010561271 |
| persistence | 5 | 22477 | 0.00049459713 | 0.00071582089 |
| persistence | 15 | 20603 | 0.00058995351 | 0.00085932883 |
| persistence | 30 | 18229 | 0.00072360488 | 0.0010428659 |
| persistence | 60 | 14634 | 0.0012645452 | 0.0019818515 |
| training_mean | 5 | 22477 | 0.00052336651 | 0.00076885435 |
| training_mean | 15 | 20603 | 0.00077778099 | 0.001125334 |
| training_mean | 30 | 18229 | 0.00099202933 | 0.001418733 |
| training_mean | 60 | 14634 | 0.0012220256 | 0.0016568951 |

All company/sector-group metrics and paired sizes are in COHORT_DELIVERY_RESULTS.json.
Only 21 companies have paired validation diagnostics. ABBV, COP, GD, HEI, HII, LMT, NOC,
TDG and TXT have real observations but no eligible paired validation samples; no zero errors
are substituted. Six-sector grouped diagnostics are individual forecast errors, not complete
sector portfolio predictions or verified historical classifications.

## 11. Architecture Decisions

No new ADR, authority registry, Spark engine or scientific estimand. Maintained explicit
execution authorization versus candidate completeness versus publication approval. Corrected
an oracle reason classification without changing the native financial outputs. Existing
Bronze/Silver/Gold authority hashes remain unchanged. No real Sector Gold was activated.

## 12. Security and Governance

The exact inventory/operator/destination/use/$0 scope was verified before credentials/dispatch.
No trading, subscription changes, November acquisition or further requests. Production signing,
ledger and authorization paths were not invoked. No credentials printed, logged, copied to
Git or reports. .env remains ignored/untracked and template placeholders blank. The original
16 delivery plus 117 closure artifacts all retain their checksums. Research mapping, frozen
reference audit and all approved registries are intact. The acquisition approval is consumed;
do not rerun it. Report ZIP excludes raw observations and embedded-data PBIX redistribution.

## 13. Problems and Limitations

Standalone PBIX remains unverified: the user reported saving it but the supplied folder and
canonical search contained LABGDD.pbip, not a .pbix file. Saved PBIP/native cache reopened and
reconciled successfully. Do not claim PBIX export/reopen or full human visual certification.
Native conversion is a manual remaining delivery action; no service publication is permitted.
IEX is venue-specific, membership/history unverified, correction finality unproven, strict
PIT zero. Sparse eligibility differs sharply across sectors. Overlapping targets/company
samples do not establish independent statistical significance or economic usefulness.

## 14. Current Project State

Real 30-company/six-sector exploratory evidence has been acquired, processed, reconciled,
represented in native Power BI and reported in DOCX/PDF. Reports and aggregate/BI definitions
are packaged; raw data remains private. All datasets remain pending publication review.
PBIX conversion is the outstanding native-file deliverable. No later phase started.

## 15. Recommended Next Step

Complete and verify the actual standalone PBIX in the exact private Power BI directory,
reopen it and reconcile 30 symbols/six sectors/383,018 bars without refreshing from a different
source. Review all five visual pages manually before academic submission; select a single horizon
for sector financial charts, whose multiple-window aggregate deliberately remains BLANK. Reuse existing
captures and manifests; no new acquisition, calibration or financial publication is needed.

## 16. Decisions Requiring Approval

No additional acquisition approval requested. Any future request/publication requires new
explicit authority. Historical classification remains unverified. PBIX conversion does not
authorize raw-data redistribution or Power BI Service publication.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main, implementation baseline
`33d8b363fe8a7f34666b63e319dd803bce37f10d` plus its final handoff receipt, and read this handoff and FULL_COHORT_DELIVERY.md. Verify final
Git receipt, pinned manifests and source identities. Audit the completed export directly;
never discover the newest directory or bypass a source mismatch. Native execution preceded
the scalar reference reason fix, and that provenance remains intact. Do not request AAPL/MSFT
or the remaining inventory again. Do not modify LABGDD_NEW, approved registries, frozen data,
November holdout or production authorization. Stop at this delivery boundary.

**Review status:** NEEDS ATTENTION (standalone PBIX verification)

**Next phase:** NOT STARTED
