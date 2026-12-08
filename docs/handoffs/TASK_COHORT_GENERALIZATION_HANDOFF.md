# LABGDD V2 - Configured Cohort Generalization Handoff

Date: 2026-12-08 (Europe/Lisbon).

## 1. Executive Summary

Task: remove unnecessary AAPL/MSFT restrictions while retaining validated evidence and supporting the configured 30-symbol, six-sector exploratory pipeline. Status: Completed for the bounded generalization; final validation, push and successful Linux CI are verified. Configuration, acquisition preparation, existing native Spark processing, exploratory sector exports, retrospective baselines and native Power BI now accept the configured universe or subsets. The line-level hardcoding inventory covers 89 relevant files and preserves legitimate historical/test scopes. No new authenticated requests, financial publication or phase progression occurred. Real six-sector conclusions remain unavailable until eligible constituent evidence exists. Expanded acquisition requires separate authorization.

## 2. Repository and Git State

Canonical repository: `C:\Users\Deus\Documents\LABGDD`; branch `main`; starting commit `a4304a503997039d483816117707c4c43fd5000f`. Remote `origin`: `https://github.com/1211882/LABGDD.git`. Initial working tree was clean. Historical `LABGDD_NEW` was not modified. No tags were created. Implementation commit: `f7a5dbd562981e2c9d728abae4d770cd42ca6391`, message `feat(delivery): support configured multi-sector research cohort`. Normal fast-forward push `a4304a50..f7a5dbd5` succeeded; fetched `origin/main` and `git ls-remote origin refs/heads/main` both matched that SHA, with a clean tree. This final handoff receipt is a separate documentation-only descendant; its own SHA cannot be embedded in itself and is reported in the final response. The receipt is separately staged/security-checked and pushed normally; no source changes follow the tested implementation.

## 3. Initial State and Dependencies

Existing acquisition, immutable Bronze, canonical Silver, Individual/Expected-Series/Sector Gold engines and measurement v2.0.0 were inherited. Historical delivery had 32,682 AAPL/MSFT bars, 78 missing scheduled minutes and retrospective diagnostics with unknown original availability. Approved registries and research contracts were preserved. Runtime verification used Python 3.11 tooling and the existing Linux image `labgdd-pilot-deployment:review` (Python 3.11.18, Spark 4.3.0, Java 21). No dependency or production image change was required.

## 4. Implementation Details

`load_delivery_scope` in `src/labgdd/delivery_config.py` validates selections against `config/project.toml`, the matching proposed research declaration, chronological UTC bounds, horizons, model names and budgets. Empty symbol/sector selections mean all configured members. `DeliveryScope.requests` constructs deterministic daily XNYS historical requests. `scripts/cohort_delivery.py` orchestrates existing engines; `bronze_inputs` requires an explicit checksum-pinned index and validates each acquisition rather than discovering the newest directory. `native_batch` reuses `process_silver` and `transform_individual_gold` with UTC/TIMESTAMP_MICROS and exclusive output identities.

`feature_candidates` and `evaluate_development` in `scripts/delivery_sprint.py` retain historical defaults and add selected horizons, chronological train/validation intervals and baseline models. `StreamScope.from_settings` supports configured subscriptions offline; the consumed historical live profile remains bounded to its original defaults. Generalization grants no execution consent.

## 5. Architecture and Data Flow

Configured scope -> explicit Bronze manifests -> existing native Silver -> existing native Individual Gold -> bounded persisted Arrow reporting -> existing scalar sector reference, retrospective ML and BI exports. There is no second Spark financial architecture. Native transforms do not collect observations to the Spark driver. The offline reporting boundary is limited to 600,000 canonical observations and bounded measurement rows. All outputs have new immutable identities; incomplete runs do not become authorities. No approved Expected-Series input is forged from proposed research evidence.

## 6. Scientific and Mathematical Contracts

Financial formulas, horizons 5/15/30/60, UTC/session boundaries and approved eligibility/reason policies are unchanged. Return and feature histories group by symbol/session. Equal-weight portfolio log return remains `log(sum(exp(r_i))/N)`; realized volatility remains `sqrt(sum(r_p**2))`. HHI uses member realized-variance shares `RV_i/sum(RV_j)` and effective breadth `(1-HHI)/(1-1/N)`; denominators use the complete configured population. Sector eligibility requires the complete configured five-member population even when only a subset is selected. Correlations, concentration HHI and effective breadth reuse the accepted reference and native engine. Missing records are never filled or interpreted as zero financial observations.

ML retains twelve features, the existing four HAR lag inputs, training-only preprocessing and session-local targets ending within the selected chronological split. Available models remain persistence, training mean and HAR OLS. Per-symbol, sector-grouped and pooled MAE/RMSE are recomputed from common paired errors; sector-grouped individual errors are not portfolio forecasts. Strict historical mode cannot be satisfied by declared membership. November holdout was not accessed; retrospective diagnostics are not point-in-time-valid performance evidence.

## 7. Data Contracts and Provenance

`config/project.toml`, `config/research_universe.toml` and `config/research_scope.expanded.proposed.toml` retain their original bytes. Expanded membership remains proposed/unverified history. Package processing-source fingerprint: `ffa1a90f024bbb393ef4e710c893974e25f112f20801b2e4f2398411e443cbde`. Scope fingerprint: `b1ef5a93a42fe1a2043143113d47c4dcadb200a39d2da93f28517dda4cbe50ef`.

Original delivery manifest `data/delivery/run=40f07218-43ae-422b-8d82-da40c4de84a8/manifest.json`, SHA-256 `61e935d01859925175488c99ebc2cd55bb0b4da28c3a5b12b3093ab056d004b5`, and its 16 artifacts were verified unchanged. Original closure manifest `data/submission/closure=5864551d-e6dd-4204-9eae-a81f178e7664/closure-manifest.json`, SHA-256 `8728e30d23ced3cbe9ac6b5de420f812866292e972f688e3f138711320115170`, retains its 117 artifacts. New private replay/native BI identities and checksums are recorded in `docs/delivery/COHORT_GENERALIZATION_RESULTS.json`; these are exploratory evidence, not publication approval. Public Git excludes all generated financial data and model outputs.

## 8. Files Changed

Added configuration: `config/delivery_universe.toml`.

Added code: `src/labgdd/delivery_config.py` (scope validation); `src/labgdd/processing/cohort_delivery.py` (coverage, population, scalar sector and grouped metrics); `scripts/cohort_delivery.py` (orchestration and separately gated executor); `scripts/verify_cohort_legacy.py` (exact offline replay).

Modified code: `scripts/delivery_sprint.py` (ML parameters); `src/labgdd/adapters/alpaca_websocket.py` (configured scope); `scripts/build_powerbi_project.py` (19-table cohort model and pinned inputs).

Added tests: `tests/integration/test_cohort_delivery.py` and `tests/integration/test_cohort_native.py`. Modified `.github/workflows/checks.yml` only to include fast cohort tests; Linux-only CI remains.

Added reporting: `reporting/powerbi/CohortMeasures.dax`, `reporting/powerbi/COHORT_REPORT.md`; modified `reporting/powerbi/TypedDeliveryTable.pq` and `reporting/powerbi/README.md`. Original measures remain unchanged.

Added documentation: `docs/architecture/COHORT_DELIVERY.md`, `docs/delivery/COHORT_EXPANSION_INVENTORY.proposed.json`, `docs/delivery/COHORT_GENERALIZATION_RESULTS.json`, `docs/delivery/COHORT_HARDCODING_AUDIT.json`, and this `docs/handoffs/TASK_COHORT_GENERALIZATION_HANDOFF.md`. Modified `README.md` and `docs/delivery/REPRODUCTION_GUIDE.md`. No repository files were removed. Generated data, container logs, replay outputs and PBIP projects remain ignored under V2-owned paths.

## 9. Validation Evidence

Actual executed checks:

- `python -m ruff format --check .`: 162 Python files formatted; `python -m ruff check .`: passed.
- `python -m mypy`: strict typing passed, 161 source files.
- `python -m pip check`: passed.
- Final local focused integration command: `python -m pytest -q tests/integration/test_cohort_delivery.py tests/integration/test_delivery_sprint.py tests/integration/test_academic_submission.py tests/integration/test_alpaca_websocket.py`: 62 passed in 47.29 seconds (Windows local tooling, not Windows CI). Earlier narrower selection passed 54 tests before the final completion-status regression.
- Native Linux `tests/integration/test_cohort_native.py::test_native_bronze_silver_gold_and_sector_parity`: 1 passed in 163.18 seconds, no skips. All four horizons compared using numerical tolerances 1e-12 absolute/1e-10 relative, with exact eligibility/reason/null checks.
- `python -m scripts.verify_cohort_legacy`: exact old/current numerical replay and immutable artifact checks; passed, including direct stored Parquet features, JSON models/metrics and every prediction CSV field. Final replay `data/exploratory/cohort_generalization_validation/run=032ed5b7-d647-45d4-a28f-9466bf7c7ad5/manifest.json`, SHA-256 `c047ee83db690505f462a96f9009b7073dfa7adb2c3243136bbed467d13c2d31`.
- `python -m build --no-isolation`, followed by clean wheel smoke with repository PYTHONPATH removed: passed after final package-source changes, including imports, module/console CLIs and installed dependency consistency.
- `python scripts/check_repository.py`, its `--staged` variant and `git diff --cached --check`: passed; scanner inspected exact index bytes and confirmed no credentials/forbidden artifacts. Final no-network Linux index-snapshot pytest passed 252 tests in 51.84 seconds with zero skips, including the completion-status regression. The command used the same nine core unit files and four integration files listed in `.github/workflows/checks.yml`; isolated container security checks passed for 378 files. Production image dependencies were unchanged.
- GitHub Actions: [run 48188141914](https://github.com/1211882/LABGDD/actions/runs/48188141914), exact implementation SHA above; Ubuntu job `147908549057` completed successfully at 2026-12-08T23:36:54Z. All 18 steps passed, including Ruff, strict typing, focused pytest, dependency consistency, build, clean wheel smoke, offline CLIs and repository security. Job duration 82 seconds. No Windows CI was enabled. The documentation-only receipt matches ignored workflow paths and does not change the tested source.
- Final audit: all 89 file fingerprints match committed blobs; all 20 final replay artifacts match their manifest checksums.
- Native Power BI: 19 tables, 26 measures, 36 one-direction many-to-one relationships; 128 DAX checks passed. Extra native DAX confirmed 30 symbols/six sectors and blank ineligible sector finance. Final project: `data/submission/powerbi=a93fb70d-20df-443d-8d0c-6392bdf3f9eb/`. No PBIX or visual certification is claimed.

Material intermediate failures were corrected: isolated Spark required explicit localhost identity; an INT96 test configuration was correctly rejected and changed to TIMESTAMP_MICROS; synthetic OHLC prices were rounded to valid provider precision; collected Spark timestamps were normalized to UTC in tests; a relative Power Query path and all-null availability column types were corrected. The direct stored-model comparison initially treated Python tuples and JSON arrays as different; comparison now normalizes only serialization structure without numerical rounding. A final BI review also removed implicit completion: missing, partial and failed export statuses are rejected before creating a project, with a regression test. No financial validator was weakened. Full scientific suite was not rerun because this task requested focused checks.

## 10. Quantitative Results

Existing data: 32,682 bars / 32,760 requested scheduled minutes; 78 missing (AAPL 1, MSFT 77). Legacy replay preserves 131,040 feature rows/sample identities, 12 fitted model records, 64,032 predictions/errors and 36 prior per-symbol/pooled metric records. The full selected research schedule has 491,400 nominal symbol-minutes and 1,260 symbol-sessions, including 1,176 unrequested symbol-sessions. Those unrequested symbols are not provider failures. Exploratory sector exports have 30,240 windows, 302,400 pair rows and zero eligible real sector windows.

Synthetic native fixture: ten symbols in two complete sectors, three sessions; 11,700 expected minutes, 11,308 canonical observations, 392 missing. It includes a wholly absent XOM session, one missing CVX minute, an MSFT conflicting key and an exact AAPL duplicate. This is synthetic test evidence, not real provider coverage.

## 11. Architecture Decisions

Retained the modular monolith, accepted engines, financial definitions and external authority boundaries. Historical two-symbol acquisition/processing scripts remain fixed evidence profiles rather than being rewritten or enlarged. New wrappers parameterize their reusable engines. Research expectations remain independent of observations. Unknown invalid-record counts remain null unless independently established. No ADR or registry status was changed.

## 12. Security and Governance

No Alpaca authentication, additional acquisition, production authorization, financial publication or registry activation occurred. Credentials were not printed, copied, staged or included in reports. `.env` remains ignored/untracked and the credential template blank. The proposed executor requires fresh exact inventory/hash/operator consent, uses existing bounded transports and storage, and is absent from the default processing CLI. Dummy credentials/transport are used only in isolated tests. Existing consumed approvals cannot authorize the expansion. Source evidence, reference audit and Bronze/Silver/Gold authority registries remain unchanged.

## 13. Problems and Limitations

Only AAPL/MSFT have real observations in this delivery. No complete real sector exists. Historical listing, sector membership and provider correction finality remain unproven; IEX is venue-specific. The native Individual Gold observed-series path does not invent wholly absent groups: separate expected coverage and full sector populations represent them. An entirely empty study fails closed in the inherited physical Silver contract. Reporting/sector reference processing is bounded in memory, not an unbounded production scalability claim. Native Power BI model/DAX checks do not certify every visual, theme or PBIX. Private evidence must accompany academic submission; it is deliberately not uploaded to GitHub.

## 14. Current Project State

Configured full-universe/subset orchestration and synthetic multi-sector native parity are implemented and tested. Existing two-symbol numerical evidence is preserved. Sector-aware native BI imports are verified. No six-sector real model conclusion, new authoritative dataset, publication or acquisition is implied.

## 15. Recommended Next Step

Review the exact remaining-symbol proposal before execution. SHA-256: `e7ca6c5c8737380506cdaf350a3b247c41e997ab276c863e5ecbf56ad4706ddf`. It proposes 28 remaining symbols over 42 September/October sessions, 458,640 nominal bars, 42 logical requests, 84 nominal pages, maximum 210 pages/630 attempts in 21 two-session batches. Estimated Bronze storage is 96,657,871 bytes, not a guarantee. Caps remain 32 MiB received/128 MiB written per batch; global dispatch remains at most 60 attempts/minute with 429 handling. Proposed operator `DESKTOP-41LDUJB\Deus`; destination `data/exploratory/cohort_expansion/`; IEX/1Min/raw; additional cost ceiling $0. Require fresh entitlement, private academic use/no redistribution, operator/destination/scope/cost consent and verified capacity before execution. Do not execute automatically.

## 16. Decisions Requiring Approval

Expanded acquisition authorization remains pending. Research classification has not been independently validated or promoted. Real sector publication, any later milestone and production authority remain outside scope. Native PBIX save and final human visual review remain manual delivery tasks.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main, implementation baseline `f7a5dbd562981e2c9d728abae4d770cd42ca6391` plus its final handoff receipt, and read this handoff, `docs/architecture/COHORT_DELIVERY.md`, `config/delivery_universe.toml`, the proposal and results JSON. Reuse explicitly named verified manifests; never select the newest directory. Existing full-cohort mapping and original fixed profiles must remain intact. Processing command: `python -m scripts.cohort_delivery --bronze-index <explicit-index.json> --index-sha256 <verified-hash> --retrospective-development` in the existing Linux Spark environment. Proposal creation/processing does not authorize requests. Rerun focused tests only when relevant changes justify them. Do not modify LABGDD_NEW, approved registries, frozen evidence or November holdout; do not begin another phase.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
