# Power BI delivery implementation

No PBIX was created: Power BI Desktop/native editing was unavailable. The actual generated
CSV/Parquet exports remain in the explicitly selected local `data/delivery/run=<uuid>/`.
Raw provider data and derived proprietary series are not redistributed in Git.

1. Verify the run's manifest artifact SHA-256 values before importing. Set a text parameter
   `DeliveryFolder` to that exact absolute run directory. Never select newest by filename.
2. Create function `LoadDeliveryCsv` from `LoadDeliveryCsv.pq`. Call it for `coverage.csv`,
   `returns.csv`, `rolling.csv`, `fixed.csv`, `feature_candidates.csv`, `predictions.csv`,
   `model_comparisons.csv`, `model_status.csv`, `dim_symbol.csv`, `dim_date.csv`,
   `dim_horizon.csv`. Import as separate tables. UTF-8 BOM, comma delimiter, decimal dot.
3. Set symbol/sector/model/session_id/sample_id/reason to text, horizon/counts to whole
   numbers, financial values/errors to decimal numbers, eligibility booleans to logical.
   For numeric conversion use **Change Type → Using Locale → English (United States)**,
   regardless of the Desktop display locale. CSV decimals use a dot; Portuguese defaults
   must not reinterpret it as a thousands separator. Equivalent M is
   `Table.TransformColumnTypes(Source, {{"prediction", type number}}, "en-US")`.
   Parse Python CSV `True`/`False` case-insensitively. Parse UTC timestamps with
   `DateTimeZone.FromText`; preserve UTC when making chart timestamps. Empty fields are NULL,
   never zero. Empty model files with headers indicate blocked training, not zero error.
4. Relate dim_symbol[symbol] and dim_date[session_id] one-to-many, single direction, to
   each fact table. Relate dim_horizon[horizon] to rolling/fixed/candidates/predictions/
   comparisons/status. Do not join facts to facts or create bidirectional relationships.
   Sector is a declared research attribute on dim_symbol, NOT historically verified.
   Split model_comparisons into per-symbol rows and a separate ALL summary table before
   relating symbols; ALL is an aggregate label, not a third symbol. Never total both levels.
   Do not combine prediction-level and summary comparison metrics into the same measure.
5. Add measures from Measures.dax. Keep single-select model/horizon slicers for errors.
   Calculate pooled MAE/RMSE from individual paired errors; never average subgroup RMSEs.
   Volatility is nonadditive: use explicit line/median/distribution measures, never SUM(RV).
6. Build pages: (a) coverage by symbol/date with missing counts; (b) UTC returns histogram
   and rolling SD/fixed RV over time; (c) paired model MAE/RMSE by horizon and symbol;
   (d) prediction versus actual, sorted symbol/origin; (e) lineage and limitations.
   Show `model_status` including exclusions, not just successful models.
7. Place a prominent label on every page: **EXPLORATORY RETROSPECTIVE DEVELOPMENT ? NOT
   STRICT POINT-IN-TIME, NOT FINAL HOLDOUT, NOT APPROVED FINANCIAL PUBLICATION**.
   Both symbols are Technology; no six-sector population claim or sector metrics are justified.
8. Reconcile coverage totals, null eligibility and per-horizon comparison counts against
   the selected run manifest. Do not import November observations or holdout labels.

Expected deliverable is an import-ready model recipe plus genuine local exports, not a
claimed finished PBIX. The final analyst must open Desktop, implement pages, reconcile
numbers and save the PBIX locally. Original availability timestamps remain unknown.
