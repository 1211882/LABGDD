# Milestone 15: Accepted individual volatility ML foundation

See accepted ADR021. Prior accepted ADRs 014-020, authority registries and frozen datasets are unchanged.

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


## Independent review boundaries

`SplitResult` verifies copied partition/split/sufficiency state against its definition;
`Partition.fingerprint` binds dataset, start and cutoff as well as exact ordered rows.
`evaluate` rejects models fitted after the prediction partition starts, matching
`forecast`. Forecast identities/horizons/endpoints/reasons, regime bounds and ML-row
availability chronology fail closed. Coherent caller-built records remain claims,
not file authority. Existing real fitting remains prohibited.

At cutoff b, purge keeps target endpoints <=b. With embargo60 and next origin v>=b+60,
its sixty-return feature window starts with endpoint v-59>=b+1. No training-label
return is in that feature window; the known boundary close may be shared. This is
specific to the accepted sixty-return/session-local features and H<=60. It proves
neither independence of nearby financial samples nor universal embargo sufficiency.
Same-session partition reuse blocks an eligible experiment regardless of embargo.

Additional authorized historical sessions must support preregistered chronological
train/validation/untouched holdout intervals and justified regime/calendar coverage.
Independent original/revision availability attestations and frozen model-selection
rules are prerequisites. Engineering minimums are not scientific adequacy. Review
ADR021 separately from real accuracy, acquisition or publication approval.

The exact bar-close origin requires r_t to be available at that instant. Positive
delivery latency keeps the current complete feature vector ineligible. More history
alone cannot fix this; future real experiments may require a separately versioned
decision-time/lag policy. Never backdate availability or silently change target clocks.

ADR021 accepted after final independent review: 845 offline Linux tests passed with
zero skips in 1888.83s. Acceptance covers this bounded foundation and no real accuracy,
training authorization, publication or next milestone. See the final review handoff.
