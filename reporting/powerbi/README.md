# Configured cohort reporting

The explicit-manifest branch supports the configured cohort, sector filters and
separate eligible sector facts. Read [COHORT_REPORT.md](COHORT_REPORT.md).
The older native closure/pinned project guide below remains historical evidence.

# Native closure update - December8,2026

Desktop Store2.160.1233.0 imported/refreshed and saved the native project:
`data/submission/powerbi=959aa157-5fb0-4c20-90bd-4123711765fd/LABGDD.pbip`.
128native DAX contexts,84symbol/date checks and26 single-direction many-to-one
relationships passed. A .pbix has not been located/reopened; project import is not
PBIX completion. Shortest remaining procedure: open that PBIP, review all4pages,
apply theme.json if absent, review interactions using FOUR_PAGE_REPORT.md, then
File > Save As > Browse this device > Power BI report (*.pbix). Close/reopen that
actual file and rerun verify_powerbi_native.ps1 with the reopened local engine
port, pinned dax_expected.csv and a new owned evidence path. Never rename an
extension to claim conversion. Do not publish/upload private provider data.

The earlier CSV import guide follows as historical context.

# Power BI final academic delivery

**Native PBIX authoring and native M/DAX execution were unavailable in this session.**
These are implementation assets and independently reconciled expected arithmetic,
not a claim that a finished PBIX or validated native report exists.

Start with [FOUR_PAGE_REPORT.md](FOUR_PAGE_REPORT.md). It specifies the exact four pages,
tables, relationships, filters, visuals, units and remaining native validation steps.

## Use the prepared submission data

Set DeliveryFolder to the explicit verified submission package's **private_data** directory,
not the older data/delivery export root. Preparation adds canonical_prices, dim_model and
qa_summary and separates ALL versus per-symbol comparisons. These additions are required
by the current DAX and four-page model. The older export alone is insufficient.

Create functions LoadDeliveryCsv and TypedDeliveryTable from their .pq files. Create each
documented table with TypedDeliveryTable("name.csv"). Use en-US numeric conversion even on
a Portuguese Desktop; preserve UTC and nulls. Never replace missing financial values by zero.

Do not import combined model_comparisons.csv. Only model_comparisons_symbol.csv and
model_comparisons_all.csv are provided in the final package, preventing overlapping totals.
ALL is an aggregate label, not a third stock. Dimension keys are unique and relationships
must be single-direction 1:many, without fact-to-fact or bidirectional relationships.

Create the twenty measures in Measures.dax separately. Error measures require one horizon
and one model; mixed totals are deliberately BLANK. Strict-PIT empty eligibility displays0
through COALESCE. Global QA cards remain disconnected and visibly labeled GLOBAL.
Use results/dax_expected.csv for all twenty measures, all36MAE/RMSE groups and mixed-context
guards. Arithmetic reconciliation does not certify native row/filter context or rendering.

Import theme.json and build Data Overview, Market and Volatility Analysis, Machine Learning,
and Data Engineering Quality. Every page states EXPLORATORY / RETROSPECTIVE / IEX /
NOT STRICT PIT / NOT PUBLISHED. Only AAPL/MSFT and project-declared Technology are represented.

The final analyst must assemble/save/reopen the PBIX in Desktop and verify every card/slicer/
chart against pinned evidence. Do not claim six-sector conclusions, strict PIT, significance,
live streaming or authoritative publication. Never import November data or publicly upload series.

Microsoft documents [COUNTROWS empty-set BLANK behavior](https://learn.microsoft.com/en-us/dax/countrows-function-dax),
[COALESCE](https://learn.microsoft.com/en-us/dax/coalesce-function-dax), and
[explicit-culture type conversion](https://learn.microsoft.com/en-us/powerquery-m/table-transformcolumntypes).
