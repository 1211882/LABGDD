# LABGDD V2 - Milestone 15 Independent ML Architecture Review Handoff

Date: 2026-11-29. VERIFIED means inspected/executed; REPORTED means inherited evidence.

## 1. Executive Summary

Phase 2 Milestone 15 independent architecture review. Status: Completed: review, corrections, final validation and authorized normal commit/push delivered. Reviewed target/feature arithmetic, point-in-time availability, chronological splitting, baselines, evaluation, Spark and approved-input boundaries. Ten initial adversarial cases reproduced five validation-defect groups; two further numerical probes reproduced overflow/underflow in error evaluation. These defects concern caller-built contract coherence and numerical evaluation, not evidence of real-pilot training or altered published financial results. Bounded fixes preserve financial measurement 2.0.0 and all immutable financial evidence. ADR 021 is Accepted for the bounded foundation; acceptance validates no real forecasting accuracy or execution permission. No real training, acquisition, ML publication or Milestone 16.

## 2. Repository and Git State

Canonical `C:\Users\Deus\Documents\LABGDD`, branch `main`, initially clean at `ce62b6508b557762f3920bbfe8982d887470f43d`. Origin fetch URL `https://github.com/1211882/LABGDD.git`; initial fetch confirmed origin/main equals HEAD. No pre-existing unrelated changes. Review/source commit `8adecf2fcd4079a344c2eb80de7b6ece53795149`, message `fix(ml): validate volatility forecasting and leakage contracts`, committed the exact seven reviewed files. Fresh fetch verified normal ancestry; push succeeded `ce62b650..8adecf2f main -> main`. Local HEAD, origin/main and independent `git ls-remote origin refs/heads/main` matched the full source SHA; working tree was clean. A separately validated documentation-only follow-up records these outcomes. Its enclosing commit/push identity and final clean state are recorded in the final response because it cannot contain its own SHA. No tags, force-push, reset, rebase or historical rewrite. Historical `LABGDD_NEW` untouched. An enclosing handoff commit cannot contain its own SHA; final response will record it.

## 3. Initial State and Dependencies

Read AGENTS.md, ADRs 014-020 and Proposed ADR 021, previous Milestone 15 handoff and ML architecture, financial/data/calendar/authority/projection contracts and available context/forward plan. Inherited implementation had 791 reported passing Linux tests. This review independently added new failing adversaries rather than relying on that count.

GitHub implementation run 46300798029 independently VERIFIED completed/success on Ubuntu and Windows. Documentation run 46301008574 initially had Ubuntu success and Windows in progress; a fresh API query at 19:57 UTC VERIFIED both completed/success. Neither inherited run has a blocking failure. Windows was not awaited. New review CI [46309192845](https://github.com/1211882/LABGDD/actions/runs/46309192845) binds exact SHA `8adecf2fcd4079a344c2eb80de7b6ece53795149`; at the 2026-11-29 20:55 UTC API query Ubuntu and Windows were both in progress with no conclusion. This is not a CI success claim. Final-response observations may be newer than this committed snapshot.

Use existing Python 3.11.9 local environment and dedicated Linux Python 3.11.18/Spark 4.3.0/PyArrow 21.0.0/calendar 4.11.2 image. No dependencies, locks, package version, production image or infrastructure added.

## 4. Implementation Details

Reproduced and corrected:

1. `ml.forecasting.evaluate` lacked the fit-time guard present in `forecast`. Rebound forecasts from a future-fitted model could produce metrics. Evaluation now also requires partition.start >= model.fit_as_of. Severity: high chronology-integrity defect.
2. `SplitResult` accepted independently changed sufficiency/definition copies. Its constructor now reconstructs roles, source/split identities, interval bounds, excluded-ID coherence and session sufficiency. Partition fingerprints bind dataset/start/cutoff, not only row contents. Severity: medium structural integrity.
3. `Forecast` accepted float horizon aliases, invalid SHA identities, contradictory target endpoints and empty unavailable reasons. Constructors now validate exact integer horizon, identities, UTC/end alignment and nonblank reasons. Severity: medium contract integrity.
4. `RegimeThresholds` accepted NaN, negative and reversed boundaries. It now validates version, horizon, training fingerprint, finite ordered nonnegative float bounds; classification rejects invalid values. Severity: medium label-contract integrity.
5. `MLRow` allowed feature availability before its latest feature event. It now validates session/symbol and known availability chronology/completeness, plus nonblank reasons. Severity: medium evidence integrity.

6. `evaluate` directly squared errors: finite constant errors 1e155 yielded RMSE infinity; errors 1e-200 yielded zero. Scaled error norms now preserve finite MAE/RMSE without changing either formula. Eight all-horizon regressions cover both magnitudes. Severity: medium numerical correctness.

Removed one redundant regime-session predicate while touching that validation. No financial formula or native calculation engine was changed. Coherent caller-built Python records remain claims; these checks are not authenticated provenance or a malicious-code sandbox.

## 5. Architecture and Data Flow

Preserve exact approved Expected Gold v2 -> verified independent expectations/individual returns -> native session-local ML candidates. The file-owning adapter resolves Gold/Silver, validates manifest/inventory/checksums, independently regenerates research/XNYS evidence, snapshots verified bytes, eagerly materializes private checkpoints and rechecks source/registry/research after materialization. Public arbitrary-frame/reference builders remain synthetic-only. No newest-directory discovery.

Synthetic data -> explicit chronological split/exclusion inventory -> training-only normalization/fitting/thresholds -> forecasts -> aligned evaluation. Baselines remain separate from financial publication and Sector authorization/staging. Real availability is unknown, so real feature vectors remain null. No writer or durable ML/model publication exists.

## 6. Scientific and Mathematical Contracts

Measurement 2.0.0 unchanged. For H in {5,15,30,60}, origin t is a completed scheduled minute-bar close. Target is sqrt(sum(r_(t+j)^2,j=1..H)) on (t,t+H], using H adjacent returns/H+1 same-session closes. First endpoint t+1min; last t+Hmin. No demeaning, annualization, filling or overnight linking. Missing future returns make target null/ineligible; the last valid origin is close-H.

Twelve features: latest completed return; trailing RV and RV^2 at four horizons; trailing-five mean and sample SD (denominator 4); session fraction. All need sixty adjacent valid returns/61 closes; first valid origin open+61min. Positive close-path fixtures independently derive all arithmetic and boundaries. Trailing RV is not Gold rolling sample SD. Returns/means are dimensionless log returns; RV/sample SD are unannualized log-return volatility, RV^2 is summed squared log returns, and session fraction is unitless. Trailing RV^2 is summed without division by the horizon.

Features need every input available by origin; partial/unknown/late evidence is explicit and ineligible. Financial target validity does not establish label availability. Fitting/evaluation additionally require known labels by their cutoff. Future labels/values cannot change historical predictors, scalers or thresholds.

Splits use half-open origin intervals, target-end purging and default embargo 60. At cutoff b, training targets end <=b. Next origin v>=b+60 has feature-return endpoints starting v-59>=b+1: no overlap with retained training target returns. Its first known price may be C_b. This is causal separation for current windows, not statistical independence or a universal embargo. Shared sessions block sufficiency. All excluded IDs/reasons remain explicit.

Persistence uses same-H trailing RV; mean uses training labels; intraday HAR-type OLS uses RV5/15/30/60, intercept and training-only standardization with twice-reorthogonalized QR. Rank tolerance 1e-12*sqrt(n) is dimensionless after scaling; rank-deficient fits and negative/nonfinite predictions are unavailable, never clipped. Analytical response fixtures validate coefficients/predictions independently at all H, not market performance. Regimes use train-only interpolated q1/3 and q2/3; NORMAL includes boundaries. Evaluation binds exact dataset/sample/origin/horizon/target/split/model inventory; sample identity includes symbol/session.

## 7. Data Contracts and Provenance

Keep `ml-volatility-dataset-v1`, feature/target/sample/split/baseline/evaluation/regime v1 identifiers. These unpersisted ML contracts are tightened during initial review; partition/model training fingerprints intentionally change. No frozen Gold/Silver/Sector schema or identity changes.

Executing processing-source SHA256: `8b02fe43d847d92c43fa3e6ac9166421bb2e529b2f8550a972fbf3835caf58a0`.

Exact approved pilot Gold: `gold-study-cohort-20260914-multisymbol-expected-v1`, run `39ab367c-c6d2-480d-8c94-f35f767ed289`, manifest `d97b0e48c8463b6a97aa58e576e7f24998b4246f496fabaa286982177ab605b2`. Silver: `silver-pilot-five-symbol-20260914-v1`, run `f9d4bcc6-5a51-4c37-8d74-86cf9cee1ca2`, manifest `f0ff790cfe0200e94c407010cfc4f2a8bfe93110d580f751b9f934095f9a15f8`.

Rows bind source/configuration/registry/research/plan/calendar/ML fingerprints. Approval and evidence classification remain separate. Original availability/revision history is not invented from event times, snapshot creation or capture order.

## 8. Files Changed

Modified `src/labgdd/ml/forecasting.py` (chronology, split/forecast/regime validation and fingerprints), `src/labgdd/ml/volatility.py` (row/session/availability validation), `docs/decisions/021-ml-volatility-foundation.md` (review findings and scientific prerequisites), `docs/architecture/PHASE2_ML_FOUNDATION.md` (validation and embargo reasoning).

Added `tests/unit/test_ml_review.py` (independent/adversarial scalar review), `tests/integration/test_ml_review.py` (shuffle, future corrections, missing/corrupt authority and freshness tests), and this `docs/handoffs/PHASE_2_MILESTONE_15_FINAL_ARCHITECTURE_REVIEW_HANDOFF.md`.

Seven intended files. No removals. No accepted ADRs 014-020, existing publication configuration/registry, frozen dataset, lock or existing native financial implementation changed. Logs, snapshots, builds and test artifacts remain temporary/ignored.

## 9. Validation Evidence

Initial synthetic reproducer command `python -m pytest tests/unit/test_ml_review.py -q -p no:cacheprovider`: ten failed in 5.53s, all expected rejection tests demonstrating accepted invalid states. After fixes, initial focused combined units: 61 passed in 31.48s. Expanded command including `tests/unit/test_ml_volatility.py`: 92 passed in 66.31s. After the numerical correction, the final focused command passed **100 tests in 73.24s**. These are executed results, not assumed from the inherited suite.

Strict mypy initially found five test-only annotation/import issues; corrected without weakening checks. Ruff formatting/import findings and one explicit fixture binding were corrected. Final focused lint passed; strict mypy passed 110 files. Preliminary focused native command `python -m pytest tests/integration/test_ml_review.py tests/integration/test_ml_volatility.py -x -q -s -p no:cacheprovider`: **16 passed in 125.39s**, zero skips, before the final numerical evaluation change. The native financial engine is unchanged; the successful final full-source run includes these sixteen tests again. Final Ruff format/check passed, strict mypy passed 110 files, `python -m pip check` found no broken requirements. `python scripts/check_repository.py` and `--staged` passed 232 candidate/index files. Whitespace checks passed. Preliminary build and clean-wheel smoke passed. Formatting/lint/strict typing were rerun successfully after the numerical fix; final-source packaging/clean-wheel/security/dependency checks were rerun successfully; **final complete offline pytest passed 845 tests, zero skips, nine warnings in 1888.83s (31m28s)**. The nine warnings concern the future PySpark DataFrame.toJSON return type and were not suppressed.

Actual packaging commands: `python -m build --no-isolation <indexed temporary snapshot>` and `python scripts/smoke_wheel.py <snapshot>/dist/labgdd_v2-0.4.0-py3-none-any.whl --config config/project.toml`. The smoke verified isolated offline installation, imports, module/console CLI and dependency consistency. The preliminary wheel matched its snapshot (SHA256 `34eaf08a10c8e15fcac390eaf23d4a3f6ef69e035cf5a8fe016c88262bedb523`); the corrected final-source build and clean-wheel smoke subsequently passed. Final wheel SHA256 is `2bb0e87c22d47eb64ae63ac9682842cb652f76c2f9e8e4e1b9d328d83b63c2b7`; final source/index/snapshot/wheel parity and exclusion of data/models/secrets were verified. No tests/data/model/secret artifacts in the wheel. Full command: `python -m pytest -q -p no:cacheprovider` in `labgdd-portability-test:with-git`, network none and source/financial mounts read-only.

The first full Linux run was deliberately stopped with exit 137 after the numerical probes exposed a genuine defect. It is superseded and not a passing validation result. The successful fresh exact-source full run used `labgdd-m15-review-final-v2-b6plvhv3` in temporary storage; its log is `labgdd-m15-review-final-v2.log`. It includes all 100 ML unit tests, 16 ML native tests and existing approved Gold/Sector/authority regressions. The superseded log is preserved separately, not reported as a pass.

Tests use network-disabled dedicated Linux environments, exact indexed source and frozen data read-only. New tests simulate post-materialization implementation/registry changes via monkeypatches; actual approved files are never changed. Absent optional exact real evidence may skip; present-invalid fails. No test disabled, tolerance relaxed or failure suppressed. A preflight fetch was not executed when automatic approval review hit a usage quota; after user resumption, the normal approved path succeeded without bypassing controls.

## 10. Quantitative Results

Final independent scalar units: **100 passed**. Eight numerical cases verify finite MAE/RMSE for errors 1e155 and 1e-200 at all four horizons. Numerical probes independently printed MAE/RMSE 1e155/infinity and 1e-200/zero before correction. Analytical HAR fixtures at all four horizons require coefficient/forecast agreement within 1e-12; passed. All twelve features and exact first/last eligible boundaries independently match close-derived arithmetic. All-horizon purge/embargo, unauthorized real fitting, negative prediction nullability and identity adversaries pass.

This review independently VERIFIED the real read-only projection: **46,800 candidates, 3,960 complete mathematical histories, 5,117 financial targets, zero PIT-eligible feature vectors**. All sixteen native tests passed, including exact pilot counts and post-materialization authority checks. Existing pilot bar counts AAPL/MSFT/NVDA 390 each, JPM 371, XOM 320 remain inherited, not newly acquired. Unrequested symbols are not provider failures. No scientific forecasting score is reported.

## 11. Architecture Decisions

ADR021 is **Accepted**, after final source review and all required gates passed. Review accepts no real prediction claim. Preserve modular monolith, independent native/scalar paths, zero mandatory ML runtime dependencies, exact source authority, explicit missingness and PIT blockers. No complex models, daily-HAR relabeling, volume invention, Sector inputs, authoritative ML storage or new service.

## 12. Security and Governance

No financial credential values read or exposed; no financial API calls, acquisition, real fitting/evaluation, dataset mutation, registry activation, Sector staging/authorization changes or historical-repository edits. Git network operations are within explicit authorization. Frozen financial data mounted read-only; production image unchanged. Repository and index scanners passed 232 files, including the blank credential template and historical reference integrity. Approved Gold registry SHA256 `2f9aaf217ead86fea588dc6fb25f4faa9e4ceb8ed832545218ecf9ac95badf51` and Silver `969309c9d1df647095351cd7069f6be19c97d09940cd07f816f2bcf71affdc2a` are byte-identical to starting HEAD. No generated financial/model artifacts staged.

## 13. Problems and Limitations

All six reproduced defect groups are corrected and verified by the final 845-test Linux suite and focused/static/package/security checks. No known blocking correctness issue remains within this bounded foundation; new GitHub CI is pending at the recorded query. One-session pilot cannot supply independently valid training/selection/holdout evidence. Mathematical history, historical availability, supervised eligibility, engineering dataset sufficiency and scientific experiment validity are separate levels.

Two training sessions and twenty fit rows are engineering guards, not statistical adequacy. Future approved acquisition needs preregistered multi-session train/validation/untouched holdout periods, justified calendar/regime coverage and prospective stability/power assessment; no universal sufficient session count is invented. Require independent original/revision identity, capture/availability and cutoff/correction attestations. IEX is venue-specific, historical membership unverified and provider finality unproven. No real model comparison is warranted. At the exact bar-close origin, positive delivery latency for the latest return also blocks the full feature vector; more history alone cannot repair this. A future real experiment may need a separately reviewed, versioned decision-time/lag policy and corresponding target alignment. Never backdate availability or silently reinterpret the current clock.

## 14. Current Project State

Bounded ML corrections implemented and independently verified by the final complete Linux suite. Existing Gold/Silver/Sector authority and formulas preserved. ADR021 Accepted for bounded contracts/synthetic methodology only. No real training publication or forecasting accuracy exists.

## 15. Recommended Next Step

Separately design an evidence/availability and preregistered scientific evaluation protocol. Any acquisition, new publication or next milestone needs fresh authorization. Do not execute it automatically.

## 16. Decisions Requiring Approval

No decision blocks this bounded ADR acceptance. Real historical acquisition scope and availability attestations, sample adequacy/power, actual decision-time/delivery-latency policy, model-selection and one-use holdout rules, future model comparison, ML publication/deployment and Sector integration remain separate future decisions.

## 17. Next-Agent Continuation Instructions

Work exclusively in canonical LABGDD/main starting `ce62b6508b557762f3920bbfe8982d887470f43d` plus this review; verify final actual HEAD/remote/clean state. Delivered source/review commit is `8adecf2fcd4079a344c2eb80de7b6ece53795149`; the final response records its documentation follow-up. Check new CI conclusions before further changes; never infer pending success. Never modify LABGDD_NEW. Read AGENTS.md, ADR021, this report, ML architecture and approved financial/authority contracts. Reuse exact Gold/Silver identities; never latest-directory discovery or arbitrary approved-labeled frames.

Preserve causal windows, full expected grids, per-session calculation, complete history/targets, explicit availability and all unavailable rows/reasons. No filling, event-time availability substitution, sample-SD/RV confusion, heldout fitting or real-pilot training. Local scalar commands explicitly set PYTHONPATH to canonical src; clean-wheel checks clear it and run outside the repository. Rerun listed gates when source changes; optional absent evidence may skip, present corruption must fail. No authenticated market requests, publication activation, complex ML, streaming, dashboards or Milestone 16.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED