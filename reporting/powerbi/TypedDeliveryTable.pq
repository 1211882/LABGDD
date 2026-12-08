// Function name: TypedDeliveryTable. DeliveryFolder is an explicit verified private_data path.
// Create one query per documented CSV: e.g. TypedDeliveryTable("predictions.csv").
(filename as text) as table =>
let
    Raw = LoadDeliveryCsv(filename),
    Names = Table.ColumnNames(Raw),
    IntegerNames = {"horizon", "volume", "expected_minutes", "observed_minutes", "missing_minutes",
        "expected_bars", "observed_bars", "expected_returns", "observed_returns", "samples",
        "train_rows", "training_sessions", "validation_rows", "paired_samples", "paired_excluded",
        "real_bars", "scheduled_slots", "missing", "invalid", "eligible_returns", "eligible_rolling",
        "eligible_fixed", "predictions", "strict_pit_eligible", "new_delivery_authorities",
        "verified_capture_artifacts", "expected_members", "historically_verified_members",
        "acquisition_scope_members", "observed_members", "canonical_valid_members",
        "financially_eligible_members", "missing_members", "excluded_members", "expected_pairs", "valid_pairs"},
    NumberNames = {"open", "high", "low", "close", "coverage", "intrabar_log_return",
        "close_to_close_log_return", "rolling_return_volatility", "realized_variance",
        "realized_volatility", "prediction", "actual", "absolute_error", "squared_error", "MAE", "RMSE",
        "target", "lag_return_1", "lag_rv_5", "lag_rv_15", "lag_rv_30", "lag_rv_60",
        "lag_rvar_5", "lag_rvar_15", "lag_rvar_30", "lag_rvar_60", "mean_return_5",
        "sample_sd_return_5", "session_fraction", "sector_realized_variance",
        "sector_realized_volatility", "portfolio_realized_variance", "portfolio_realized_volatility",
        "mean_log_return_realized_volatility", "volatility_dispersion", "mean_pairwise_correlation",
        "volatility_concentration_hhi", "volatility_effective_breadth", "volatility_breadth", "value"},
    // strict_pit_eligible is logical in candidates but integer in the one-row qa_summary.
    LogicalNames = {"eligible", "strict_pit_ready", "history_complete", "target_eligible",
        "retrospective_eligible", "paired_evaluation_eligible", "final_test_evaluated",
        "reliable_performance_claim", "publication_authorized", "acquisition_scope", "membership_applicable"} &
        (if filename = "feature_candidates.csv" then {"strict_pit_eligible"} else {}),
    Integers = List.Difference(List.Intersect({Names, IntegerNames}), LogicalNames),
    Numbers = List.Intersect({Names, NumberNames}),
    Numeric = Table.TransformColumnTypes(Raw,
        List.Transform(Integers, each {_, Int64.Type}) & List.Transform(Numbers, each {_, type number}), "en-US"),
    BooleanColumns = List.Intersect({Names, LogicalNames}),
    Booleans = Table.TransformColumns(Numeric, List.Transform(BooleanColumns, (name) =>
        {name, (value) => if value = null then null else if Text.Lower(value) = "true" then true
            else if Text.Lower(value) = "false" then false else error "Invalid logical value", type logical})),
    TimestampNames = {"event_time", "bar_end", "session_open", "session_close", "return_end",
        "window_start", "window_end", "membership_valid_from", "membership_valid_to", "origin",
        "target_start", "target_end", "feature_window_start", "feature_window_end",
        "feature_available_at", "target_available_at"},
    Timestamps = Table.TransformColumns(Booleans,
        List.Transform(List.Intersect({Names, TimestampNames}), (name) =>
        {name, (value) => if value = null then null else DateTimeZone.SwitchZone(
            DateTimeZone.FromText(value, [Culture="en-US"]), 0), type datetimezone}))
in
    Timestamps
