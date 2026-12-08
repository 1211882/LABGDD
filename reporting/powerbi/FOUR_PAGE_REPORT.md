# Four-page Power BI Desktop implementation

Desktop2.160.1233.0 imported/refreshed the native PBIP and128native DAX contexts passed.
PBIX save/reopen and exhaustive visual acceptance remain unverified. These instructions
govern remaining manual review. Use only a verified submission folder.

## Model, queries and relationships

Set text parameter `DeliveryFolder` to `data/submission/run=<explicit UUID>/private_data/`.
Create functions `LoadDeliveryCsv` and `TypedDeliveryTable` from their .pq files.
For each CSV below create a query with the CSV basename, using `TypedDeliveryTable("name.csv")`:

`canonical_prices`, `coverage`, `returns`, `rolling`, `fixed`, `feature_candidates`,
`predictions`, `model_status`, `model_comparisons_symbol`, `model_comparisons_all`,
`qa_summary`, `dim_symbol`, `dim_date`, `dim_horizon`, `dim_model`.

Do not import the combined model_comparisons.csv into the model. Its ALL and per-symbol
rows describe overlapping populations. The prepared files separate these populations.
Do not disable errors or replace nulls with zero. Numeric conversion is en-US; UTC timestamps
stay datetimezone during import. For chart axes add a separate UTC datetime via
DateTimeZone.RemoveZone after explicit UTC normalization. Do not convert through local time.

Dimension keys must be unique/non-null. Relate each applicable dimension to facts as 1:many,
single direction: dim_symbol[symbol], dim_date[session_id], dim_horizon[horizon],
dim_model[model]. `returns`/`canonical_prices` have no horizon/model relationship.
Keep `qa_summary` disconnected and title its cards GLOBAL. Keep `model_comparisons_all`
disconnected from dim_symbol: ALL is a summary label, not a third stock.
Disable Auto Date/Time; no fact-to-fact, bidirectional or many-to-many relationships.

Create each measure in Measures.dax separately. Error measures deliberately return BLANK
when more than one horizon/model is selected, preventing misleading pooled totals. The
strict-PIT count explicitly converts an empty eligible subset to zero; source data is not
zero-filled. Native DAX runtime remains a manual validation step; expected arithmetic is
independently reconciled in the submission audit.

## Layout and pages (16:9, 1280 by 720)

Use the theme JSON. Every page: 76px title/banner, bottom 40px provenance/limitations;
cards at y=100,h=85; primary charts y=210,h=380; filters in the right 200px column.
Persistent banner: EXPLORATORY / RETROSPECTIVE / IEX / NOT STRICT PIT / NOT PUBLISHED.
All dates below refer to 2026; no November data may be loaded.

### 1. Data Overview

Cards: Real Bars=32682; Expected Minutes=32760; Coverage Fraction=99.7619%; Missing Minutes=78.
Table by dim_symbol: AAPL16379 observed/1missing; MSFT16303/77missing; 16380expected each.
Coverage heatmap/matrix: dim_date rows, dim_symbol columns, Coverage Fraction color scale.
Date range: September1-October30,42sessions, September14 excluded. Symbols: AAPL/MSFT.
Footnote: project-declared Technology classification; not six-sector historical evidence.
Filters: symbol multi-select/date range. Do not average daily coverage percentages: use DIVIDE
of summed observed/expected minutes, including early-close lengths if a future dataset has them.

### 2. Market and Volatility Analysis

Line: canonical_prices event_time UTC, close, legend symbol. Do not sum closing prices.
Histogram: eligible returns only, close_to_close_log_return bins, count. If creating fixed
numeric bins use an explicit width (e.g.0.0005), and disclose it in the title.
Line: rolling window_end UTC, rolling_return_volatility, eligible=true.
Line: fixed window_end UTC, realized_volatility, eligible=true.
Filters: single-select horizon; symbol/date. Use symbol small multiples or separate lines;
never add volatility across symbols, windows or horizons. Show missing/null gaps.

### 3. Machine Learning

Clustered columns: horizon axis, model legend, Paired MAE; separate RMSE chart.
Matrix: model and horizon, Paired Samples/MAE/RMSE; grand-total error cells remain BLANK.
Line overlay: prediction origin UTC, Actual Forward RV and Predicted Forward RV.
Overlay filters: one symbol, one session, one horizon, one model; default AAPL/October19/H5/HAR.
Use Edit interactions so the overlay model selector does not hide other models in comparison
charts. Matrix comparisons must reconcile to all36 rows in the aggregate evidence JSON,
not averages of summary RMSE values. Per-horizon paired sample counts/model:
H5=5848,H15=5597,H30=5264,H60=4635. No extra paired exclusions.
Explain32 training sessions throughOctober16;10validation dates October19-30;
training-only scaling, no shuffled split, no November test, unknown original availability.
Do not label HAR differences statistically significant or report trading profitability.

### 4. Data Engineering Quality

Global cards: Bronze Records Global=32682; Real Bars(unfiltered)=32682;
Invalid Observations Global=0; New Delivery Authorities Global=0; Strict PIT Candidates=0.
Do not apply slicers to global QA cards, or label them as global when other charts filter.
Reconciliation table:32760expected-78absent=32682observed; returns32521eligible;
rolling115538eligible; fixed9827eligible. Show reason counts from eligible=false facts.
Provenance text: capture ff4f4002..., processing c72233dc..., export40f07218..., measurement2.0.0.
Replay metrics are separate execution evidence, not market observations or live subscriptions.
Use the actual Grafana dashboard and measured replay result from the submission evidence;
do not bind a fabricated realtime ticker or infer ingestion latency from historical event ages.

## Final native validation (still manual)

Compare every card to audit.json, all36 MAE/RMSE comparisons to the prepared CSVs, and inspect
single-symbol/date/horizon/model slices. Verify blank invalid values remain blank, mixed
horizon/model error totals are BLANK, and strict-PIT is0. Save a new LABGDD_V2_Final.pbix
locally under the private submission folder. Reopen it offline and confirm refresh paths.
Native Desktop execution, formatting and screenshots cannot be certified by the Python audit.
