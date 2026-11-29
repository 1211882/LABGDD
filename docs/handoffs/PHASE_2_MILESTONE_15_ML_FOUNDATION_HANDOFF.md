# LABGDD V2 - Milestone 15 ML Foundation Handoff

Date: 2026-11-29. VERIFIED denotes executed or inspected evidence; REPORTED denotes inherited evidence.

## 1. Executive Summary

**Phase:** Phase 2, Milestone 15. **Status:** Completed: implementation, all required validation, and normal implementation commit/push delivered. Architecture acceptance remains pending.

Implemented a versioned individual-stock volatility ML foundation: causal feature/forward-target candidates, explicit point-in-time availability, chronological purging/embargo, deterministic synthetic-only baselines, training-only regime thresholds, and aligned offline evaluation. Native Spark projects explicitly approved Expected-Series Gold into read-only candidates. The real pilot supplies retrospective contract evidence, not training evidence: historical availability is unknown and all real financial feature vectors remain null. ADR 021 remains **Proposed**. No real forecasting performance, authoritative ML publication, or subsequent milestone is claimed.

## 2. Repository and Git State

Canonical repository: `C:\Users\Deus\Documents\LABGDD`; branch `main`. Starting clean HEAD: `b4e462dbbd48a1e7275ac46b6dfcfd930ff03b6b`. Origin: `https://github.com/1211882/LABGDD.git`. Initial fetch verified normal fast-forward ancestry. No pre-existing unrelated changes.

Implementation commit/current implementation HEAD: `da6a95b5229abb70b349b8d32139b5e81b1975ee`, message `feat(ml): establish volatility forecasting foundation`. Normal push succeeded (`b4e462db..da6a95b5 main -> main`); `git ls-remote origin refs/heads/main` and local `origin/main` both independently matched the full implementation SHA. Working tree was clean after that push. A fresh pre-commit fetch found origin/main equal to the starting baseline, with normal fast-forward ancestry. Ten intended files only; no unrelated changes.

A separately validated documentation-only follow-up records final evidence. Its enclosing commit cannot contain its own SHA; final response records that commit, push verification and final cleanliness. No tags, history rewriting, rebase, reset or force-push. Historical `LABGDD_NEW` was not modified.

## 3. Initial State and Dependencies

Read `AGENTS.md`, accepted ADRs 014-020, relevant Phase 0/1/2 and Milestone 13/14 handoffs, architecture/data/measurement/calendar contracts, project context and forward plan. Existing approved Expected-Series Gold v2 already provides individual adjacent-close returns and independent research expectations. Reused `processing.approved_sector.project_approved_expected_gold` as the verified file boundary; no Sector measurements are features.

VERIFIED local Python 3.11.9 and dedicated Linux Python 3.11.18, Spark 4.3.0, PyArrow 21.0.0, exchange_calendars 4.11.2 environment. No dependency/lock/package-version/production-image changes. Baselines use standard-library QR.

Inherited CI runs [46293433440](https://github.com/1211882/LABGDD/actions/runs/46293433440) and [46293656569](https://github.com/1211882/LABGDD/actions/runs/46293656569) were initially in progress; subsequent GitHub API verification found both completed successfully on Ubuntu and Windows. Implementation CI [46300798029](https://github.com/1211882/LABGDD/actions/runs/46300798029), exact SHA `da6a95b5229abb70b349b8d32139b5e81b1975ee`: VERIFIED Ubuntu and Windows both **in progress**, no conclusion at the 2026-11-29 19:25 UTC query. This is not a CI success claim. The complete independent Linux suite passed; Windows is not awaited, as instructed. Final-response CI observations may be newer than this committed snapshot.

## 4. Implementation Details

`ml.volatility` adds immutable `MLLineage`, `MLSession`, `MLReturn`, `MLRow`, deterministic identities and `build_synthetic_dataset`. Independent expected slots retain every origin/horizon, missing/unrequested observations and session boundaries. Typed contracts reject contradictory eligibility, duplicate/foreign/off-grid observations, nonfinite values, forged temporal bounds and availability before event/capture.

`processing.ml_volatility` adds exact input schemas, synthetic-only native transformations, and `project_approved_ml_candidates`. Native joins/windows compute trailing and future values without UDFs or financial-row collection. Approved projection preserves source evidence classification, sets unavailable historical availability to null, eagerly checkpoints candidates, then rechecks Gold/Silver authority, registries, research and executing source.

`ml.forecasting` adds chronological splits, expanding backtests, training-only persistence/mean/intraday HAR-type fitting, explicit insufficient/rank-deficient states, forecasts, aligned MAE/RMSE, and training-only regime quantiles. Negative/nonfinite forecasts remain unavailable. No imputation, random split, heldout normalization or silent sample removal.

## 5. Architecture and Data Flow

Explicit approved Gold identity -> verified independent expectations/returns -> session-local native feature/target grid -> PIT eligibility/nulls -> read-only, unpublished candidates. Synthetic counterpart -> explicit split/exclusion inventory -> training-only fit -> validation/holdout forecasts -> aligned synthetic evaluation.

Input authority and source evidence classification remain separate. Arbitrary caller-built frames cannot acquire approved authority: public scalar/frame builders are synthetic-only; the real adapter owns registry/file validation. Existing byte-verified detached projection and 256 MiB snapshot bound are inherited. Candidate checkpoints are private Spark resources released when Spark stops; there is no durable ML writer, publication resolver or large-scale training claim. Future execution must revalidate authority.

## 6. Scientific and Mathematical Contracts

Measurement specification **2.0.0 is unchanged**. Origins are completed scheduled one-minute bar closes. For H in {5,15,30,60}, forward target is `sqrt(sum(r_u^2))` over endpoints `t+1min,...,t+Hmin`, interval `(t,t+H]`, requiring H+1 adjacent same-session closes including C_t. `target_start` denotes the first included return endpoint. No demeaning, annualization, percent conversion, filling or overnight linkage.

The twelve features are latest completed return, trailing RV and RV^2 at four horizons, trailing-five mean/sample standard deviation, and session fraction. Complete features require sixty adjacent valid returns/61 closes; earliest origin is open+61 minutes. Trailing RV has a new ML identifier; it does not relabel approved Gold rolling sample SD or fixed-window anchors. Independent parity tolerance is absolute 1e-12/relative 1e-10; keys/nulls/counts must agree exactly.

All financial features are null when history, expectation or PIT availability is invalid. Partial availability cannot certify a feature timestamp. Complete future financial labels may exist with unknown label availability; they cannot enter fitting/evaluation until independently known by the partition cutoff. Nominal ineligible windows may extend outside sessions; calculations never borrow another session's observations.

Chronological origins use explicit half-open partitions. Validation/test start after the preceding cutoff plus embargo (default sixty minutes); targets ending after their own cutoff are purged. Every excluded ID/reason remains recorded. Require two eligible training sessions, one validation and one holdout session, no shared session, and twenty fit rows. These are engineering guards, not scientific adequacy criteria. All preprocessing uses training only.

Persistence uses same-H trailing RV. Training mean uses eligible training labels. Intraday HAR-type OLS uses RV5/15/30/60 and intercept, pooled over supplied individual-symbol rows per horizon; it is not conventional daily HAR. Twice-reorthogonalized QR operates on training-standardized columns with dimensionless rank tolerance `1e-12*sqrt(n)`. Real fitting is explicitly forbidden here.

Regimes use linear-interpolated training q1/3 and q2/3: LOW below, NORMAL inclusive, HIGH above. Constant labels may collapse classes. Classification metrics and scientific threshold calibration remain future contracts. MAE/RMSE require exact source/model/split/sample/origin/target alignment.

## 7. Data Contracts and Provenance

Versions: `ml-volatility-dataset-v1`, `ml-trailing-rv-features-v1`, `ml-forward-realized-volatility-v1`, `ml-sample-identity-v1`, `ml-chronological-purged-split-v1`, `ml-intraday-baselines-v1`, `ml-regression-evaluation-v1`, `ml-train-quantile-regimes-v1`.

Rows retain exact Gold dataset/run/manifest, registry/input processing/configuration, research/expected-plan/XNYS calendar and executing ML fingerprints; symbol/session, UTC origin, horizon/windows, values, eligibility, reasons and availability. Dataset identity binds lineage and fixed definitions; sample SHA-256 binds version, dataset, symbol, session, six-microsecond UTC origin and horizon. Row fingerprints bind contents; model/evaluation identities bind training/split/parameters. Synthetic seed: 42.

Final staged processing-source SHA-256: `2eb0519a28a357f07f8f7ad8e96fc77cb32504558155bdbeecb909dc6a5c5361`.

Real input: `gold-study-cohort-20260914-multisymbol-expected-v1`, run `39ab367c-c6d2-480d-8c94-f35f767ed289`, manifest `d97b0e48c8463b6a97aa58e576e7f24998b4246f496fabaa286982177ab605b2`. Upstream Silver: `silver-pilot-five-symbol-20260914-v1`, run `f9d4bcc6-5a51-4c37-8d74-86cf9cee1ca2`, manifest `f0ff790cfe0200e94c407010cfc4f2a8bfe93110d580f751b9f934095f9a15f8`. Approved lineage/research/calendar are freshly checked by the integration. Unknown evidence classification remains unspecified; approval does not invent historical availability.

## 8. Files Changed

Added:

- `src/labgdd/ml/__init__.py`: ML package boundary.
- `src/labgdd/ml/volatility.py`: immutable contracts, identities and scalar reference.
- `src/labgdd/ml/forecasting.py`: splits, baselines, regimes and evaluation.
- `src/labgdd/processing/ml_volatility.py`: native windows and approved read-only adapter.
- `tests/unit/test_ml_volatility.py`: independent arithmetic and adversarial leakage/split/fitting tests.
- `tests/integration/test_ml_volatility.py`: native parity, calendar/replay/schema and optional real pilot.
- `docs/decisions/021-ml-volatility-foundation.md`: Proposed scientific/architecture contract.
- `docs/architecture/PHASE2_ML_FOUNDATION.md`: interfaces, usage and limits.
- `docs/handoffs/PHASE_2_MILESTONE_15_ML_FOUNDATION_HANDOFF.md`: this report.

Modified `scripts/smoke_wheel.py` to import the new modules in an isolated zero-runtime-dependency installation. No files removed. No existing financial/authorization/staging implementation, accepted ADR, registry, configuration or frozen artifact changed. Build/test/log products are temporary and excluded from Git.

## 9. Validation Evidence

VERIFIED completed final-source checks:

| Command | Actual result |
| --- | --- |
| `python -m ruff format --check --no-cache .` | 108 files formatted |
| `python -m ruff check --no-cache .` | Passed |
| `python -m mypy --cache-dir <temporary cache>` | No issues, 108 files |
| `python -m pytest tests/unit/test_ml_volatility.py -q -p no:cacheprovider` | 51 passed in 23.59s |
| `python -m pip check` | No broken requirements |
| `python -m build --no-isolation <indexed snapshot>` | sdist/wheel 0.4.0 built |
| `python scripts/smoke_wheel.py <snapshot>/dist/labgdd_v2-0.4.0-py3-none-any.whl --config config/project.toml` | Clean offline installation/imports, module/console CLI and pip check passed |
| `python scripts/check_repository.py` / `--staged` | 229 candidate/index files passed |
| `git diff --check` / `git diff --cached --check` | Passed |

Complete final Linux command `python -m pytest -q -p no:cacheprovider` in dedicated `labgdd-portability-test:with-git`: **791 passed, zero skips, nine warnings in 2030.72s (33m50s)**. Network disabled; exact indexed source and canonical financial data mounted read-only. This includes all eleven final ML native tests, all fifty-one ML unit tests, independent Python/Spark parity and existing Gold/Sector/publication/authority regressions. Nine warnings concern the future PySpark `DataFrame.toJSON` return type; none was suppressed.

Preliminary dedicated Linux command `python -m pytest tests/integration/test_ml_volatility.py -x -q -s -p no:cacheprovider`: 9 passed in 81.42s, zero skips. This predates final type/session guards, autumn-DST and partial-availability extensions; the successful 791-test final-source run supersedes it. Final native coverage includes winter/summer sessions, spring/autumn DST, early close, all four horizons, missing/late/unknown/partial availability, partition replay, input schema/null/type/identity contradictions and exact approved real projection. Intermediate units passed 41/43/49 cases as coverage expanded. Four implementation mypy errors involving tuple unpacking and fourteen test annotation/narrowing errors were corrected; Ruff import/zip-strictness findings were corrected without weakening checks. No test disabled or failure suppressed.

Exact working/index/snapshot/wheel ML-source bytes match. Wheel excludes tests/data/models/secrets; SHA-256 `a275b95add2ff8d4750325591438404a05f674391922117b92ca45bc1c9fbbbd`. Successful INFO stderr was rendered by PowerShell as NativeCommandError; exit zero and final smoke success were verified. A documentation-only follow-up check initially failed on Windows default cp1252 decoding; the handoff encoding was repaired and explicit UTF-8 decoding/checks rerun. Tested implementation bytes were unchanged.

## 10. Quantitative Results

Final full-suite real read-only projection VERIFIED: **46,800** candidates (30*390*4), **3,960** mathematically complete history rows, **zero** PIT-eligible feature vectors, **5,117** eligible future financial targets. Availability remains unknown; no real training/evaluation. REPORTED inherited observations: AAPL/MSFT/NVDA 390 each, JPM 371, XOM 320; 89 requested missing minutes and 25 unrequested symbols are distinct. Nothing is filled.

An executed synthetic-only command imported `tests.unit.test_ml_volatility.fixture/definition` and called split->fit->forecast->evaluate for each model/horizon. Six fixture sessions produce 3,120 rows: 1,040 training, 520 validation, 520 test, 1,040 explicitly excluded. For H=5/15/30/60 respectively: 130/110/80/20 fit rows, 65/55/40/10 eligible holdout forecasts, 5/15/30/60 missing targets, 65/75/90/120 unavailable forecasts, zero unavailable labels. Missingness categories overlap.

Rounded **synthetic-only** MAE/RMSE:

| H | Persistence | Training mean | Intraday HAR-type |
| --- | --- | --- | --- |
| 5 | .0003761845 / .0005647428 | .0005034406 / .0006184450 | .0003303046 / .0004125076 |
| 15 | .0010269525 / .0012591918 | .0007150118 / .0008385494 | .0003235601 / .0003886058 |
| 30 | .0011682231 / .0012798566 | .0005048751 / .0006013085 | .0000887880 / .0001109848 |
| 60 | .0009766764 / .0009813521 | .0000385603 / .0000430500 | .0000170101 / .0000222963 |

These deterministic repeated-seed fixture results verify software, not scientific generalization or a real model ranking.

## 11. Architecture Decisions

ADR 021 stays **Proposed**. Expected Gold v2 initially supplies individual measurements and independent missing-slot expectations. Separate legacy Individual Gold v1 ingestion and volume features are deferred rather than inventing missing availability or changing frozen schemas. New ML sampling identifiers preserve existing Gold estimands. Standard-library baselines avoid new services/dependencies. Native projection supports financial computation at scale; Python fitting is lightweight synthetic methodology only. Sector ML needs independently eligible historical sector evidence.

## 12. Security and Governance

No credential reads, Alpaca calls, new acquisition, frozen-data mutation, real fitting, authoritative ML publication, registry activation or Sector authorization/staging changes. `.env` verified ignored/untracked; blank template and repository/index scanners passed. No secret values in outputs or reports. Dedicated test environment is offline and does not add development dependencies to production images.

Gold registry raw SHA-256 `2f9aaf217ead86fea588dc6fb25f4faa9e4ceb8ed832545218ecf9ac95badf51`; Silver `969309c9d1df647095351cd7069f6be19c97d09940cd07f816f2bcf71affdc2a`: both byte-identical to starting HEAD. Implementation, testing, execution authorization, architecture acceptance and publication remain separate. Authorized Git delivery is normal fast-forward only.

## 13. Problems and Limitations

One-session pilot cannot support independent training/selection/holdout evaluation. Historical availability/revisions, provider correction finality, consolidated coverage, listing/entity/sector membership remain unverified. IEX is venue-specific; absent bars do not prove exchange-wide absence. Real fitting remains prohibited even if additional files appear.

No volume adapter, conventional daily HAR, classification metrics, advanced ML, hyperparameter selection, experiment ledger, model registry, binary persistence or authoritative ML publication. Engineering minimums do not establish scientific adequacy. Local/shared-filesystem checkpoint trust and snapshot bounds remain. All required local/Linux validation passed and implementation Git delivery is verified. New GitHub CI remains pending at the recorded query. No architecture acceptance or publication approval is inferred.

## 14. Current Project State

Versioned ML foundation implemented and verified by the complete 791-test offline Linux suite plus packaging, typing, style and security gates. Existing authorities and financial measurements preserved. Retrospective pilot candidates are aligned but PIT-blocked. ADR 021 is Proposed; no model/publication/scientific forecast claim exists.

## 15. Recommended Next Step

Independently review ADR 021 and the causal sampling/split methodology. Acceptance requires review of leakage guards, availability semantics, target alignment and scientific evaluation design. Multi-session acquisition and reliable historical availability need separate scope/authorization. Do not acquire data or start another milestone automatically.

## 16. Decisions Requiring Approval

ADR 021 acceptance; independent availability/revision evidence; additional acquisition scope; scientific sample adequacy, split/hyperparameter and one-use holdout policy; future legacy/volume/sector integration; classification methodology; authoritative ML dataset/model publication or deployment. Synthetic results and declared present-day classifications cannot prove historical or predictive validity.

## 17. Next-Agent Continuation Instructions

Work only in canonical `LABGDD/main`; verify actual HEAD/origin and the final delivery status in this report. Starting baseline is `b4e462dbbd48a1e7275ac46b6dfcfd930ff03b6b`. Read `AGENTS.md`, ADRs 014-020, Proposed ADR 021, this handoff and the measurement/source-authority contracts. Never modify `LABGDD_NEW`.

Use exact approved source identities; never newest-directory discovery or arbitrary approved-labeled frames. Preserve feature endpoints<=origin, target endpoints>origin, full expected minute grids, session partitions, complete sixty-return history and complete H-return labels, explicit availability, purging/embargo and training-only preprocessing. Do not fill gaps, infer availability from event time, substitute sample SD for RV, fit heldout data or train on the real pilot.

Rerun the listed checks when changes warrant them. Linux Spark runs offline with frozen data read-only; absent optional real evidence may skip, present-invalid evidence must fail. Preserve financial, authority, staging and registry contracts. No automatic acquisition/publication/deployment, advanced ML, streaming, dashboard or next milestone.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
