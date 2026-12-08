# Sector-aware cohort import

Use the explicit, checksummed `exploratory-cohort-export-v1` manifest with
`python -m scripts.build_powerbi_project --delivery-manifest <path> --manifest-sha256 <hash>`.
The original no-argument builder remains the pinned historical delivery profile.
Do not select a directory by recency or rename PBIP to PBIX.

The general project imports19tables, uses26measures and adds a sector-coverage page
to the four existing individual/ML/quality pages. New tables are dim_sector,
sector_windows, sector_pairs and model_comparisons_sector. The latter summarizes
individual forecast errors by declared research sector, not sector predictions.
All three comparison populations (symbol, sector, ALL) remain separate overlapping
summaries; never sum their sample counts together or average subgroup RMSEs.

Relationships: dim_sector -> dim_symbol -> individual facts, all one-direction.
Sector-grain facts connect directly to dim_sector/date/horizon, without a symbol
relationship. No fact-to-fact, bidirectional or many-to-many links. Existing
symbol/date/model/horizon filters continue to work. Sector finance measures require
one window identity and eligible=true; missing/unsupported values stay BLANK.

Provider coverage is observed/requested expected minutes. Expected Research Minutes
includes the entire configured population; Unrequested Symbol Sessions is separate.
Unavailable sectors have explicit dimension status and no valid financial zero.
Technology-only real observations cannot support complete-sector claims.

Keep the original theme and retrospective/non-PIT notices. Verify all charts and
interactions in Desktop before human submission; native numeric validation does
not certify every visual. No new PBIX/publication is implied by project generation.
