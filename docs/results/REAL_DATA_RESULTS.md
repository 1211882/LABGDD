# Final delivery: verified real historical data

2026-12-08. **Real exploratory observations, not synthetic fixtures or approved publication.**

The user explicitly authorized the exact40-session inventory with SHA256
`eec65e0ba7da8ad449b627057c29c313ddcf90a67c146f49b08ff2a6a1c49e27`.
AAPL/MSFT only, IEX/1Min/raw, session-date asof, limit10000, sortasc, XNYS regular sessions
[13:30,20:00)UTC. September14 excluded; September15/October30 existing pilot reused.
40 new logical requests,40 HTTP attempts,40 terminal pages. No retries, scope changes,
trading/account probes or November requests. New observations: AAPL15599,MSFT15523=31122.
Received3274133 bytes. 480 capture artifacts totaling6558927 bytes verified by SHA256;
31122 distinct observation identities independently reconstructed from response provenance.
Per-session limits and20 two-session batch ceilings were retained. No paid changes;
account licensing/storage rights are user-attested, not independently proven.

Combined with1560 existing bars, native Spark produced32682 unique canonical bars out of
32760 scheduled slots across84 symbol-sessions. AAPL16379/16380 (1 absent minute),
MSFT16303/16380 (77 absent minutes). Aggregate coverage99.7619%. No invalid OHLCV, duplicates,
conflicts, quarantine or out-of-session rows. Provider absence is venue-specific and does
not prove exchange-wide absence. No imputation, zero-fill or cross-session return bridging.

| Dataset | Rows | Eligible | Ineligible reasons |
| --- | ---: | ---: | --- |
| Returns |32760|32521|84 session_boundary,78 missing_close,77 nonconsecutive_bars|
| Rolling sample SD |130704|115538|8904 insufficient_history,6262 incomplete_return_window|
| Fixed RV |10080|9827|253 incomplete_fixed_window|

All4 horizons and every eligible/null/reason result matched the scalar Python reference.
Maximum absolute numerical difference3.762723639610943e-16; rel1e-10/abs1e-12 tolerances.
Physical Parquet and original/derived manifest inventories were checksum-verified.
Native Spark uses UTC and physical TIMESTAMP_MICROS; membership is declared research,
not independently verified historical listing/sector evidence. No Sector Gold calculated.

## Exact selection (never newest directory)

- Capture execution:ff4f4002-c8b6-430a-9b5f-fbebfa466e11, under
  data/exploratory/final_delivery_history/. Collection manifestSHA256:
  `1cdd8d134a7c64b7dd16d9b0fb5a59191d2492c66edb636220ebcec210b4b69f`.
- Silver dataset:delivery-aapl-msft-sepoct-v1, run:c72233dc-2d0a-4c11-a09b-88a4ca78aa2b.
  ManifestSHA256:`24e5a88aa053122e8a3544a57f88947ba3853916cc4abdfd67182c81be079440`.
- Measurements same run, under data/exploratory/measurements/. ManifestSHA256:
  `3e82244b8768c3557f4e3251ec8b203cfc2fe8608075a2755e5a954d27b506a2`.
- Export run:40f07218-43ae-422b-8d82-da40c4de84a8, under data/delivery/.
- Original1560-bar pilot and its frozen selected derived run remain unchanged;
  FIRST_REAL_ALPACA_ACQUISITION.md documents exact reused identities.

Full40 Bronze child manifest identities/checksums, source/script fingerprints, aggregate
counts and error metrics are in FINAL_DELIVERY_EVIDENCE.json. No raw or derived row-level
market series are committed or redistributed. All new evidence is exploratory/non-authoritative.
No active financial registry or original source implementation changed.
