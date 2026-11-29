# Milestone 15: Proposed individual volatility ML foundation

See Proposed ADR021. No accepted ADR, authority registry or frozen dataset changes.

- `ml.volatility`: immutable MLLineage/MLSession/MLReturn/MLRow, deterministic IDs,
  `build_synthetic_dataset` independent mathematical/availability reference.
- `processing.ml_volatility`: `transform_synthetic_ml` native exact-grid windows;
  `project_approved_ml_candidates` explicit read-only Expected Gold v2 integration.
- `ml.forecasting`: `chronological_split`, `expanding_backtests`, `fit_baseline`,
  `forecast`, `evaluate`, `fit_regime_thresholds` train-only lightweight logic.

Origin is a completed scheduled bar close; target (origin,origin+H] contains exactly
H future adjacent returns, not rolling sample SD. Features use 60 trailing eligible
known-at-origin returns; first valid history at open+61min. Every origin/horizon is
retained with reasons. Late/unknown availability makes features null, not zero.
Financial target validity does not establish label availability at fitting time.

The file owner reuses approved expected Gold projection/checksums/XNYS research and
Silver lineage. It returns native candidate frames, no training publication. Real
historical availability is unknown: all pilot PIT features are blocked. No source
flag, event-time substitution or invented correction finality makes them available.
Legacy Gold v1/volume/sector features are deferred. Source evidence classification
is preserved separately from authority. Never choose the newest filesystem directory.

Chronological partitions explicitly purge target overlap and apply embargo; records
excluded by policy retain IDs/reasons. Require independent sessions and train-only
scalers/quantiles. Persistence, train mean and intraday multi-horizon HAR-type OLS
are synthetic-validation baselines, not daily HAR or real performance. Real fitting
is forbidden; one-session evaluation remains insufficient. Negative predictions and
rank deficiency are explicit unavailable states. Classification metrics are future work.

No acquisition, feature store, model registry, binary artifact writer, service,
Sector publication/authorization change, streaming, dashboard or next milestone.
