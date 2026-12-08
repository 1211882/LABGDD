# Configured exploratory cohort delivery

This delivery generalizes orchestration, not the approved financial architecture.
It reuses `AlpacaREST`, `acquire_historical`, immutable Bronze, `process_silver`,
`transform_individual_gold`, the scalar Sector Gold reference and the existing
retrospective feature/baseline implementation. No authority registry changes.

## Configuration and research classification

`config/project.toml` remains the sole 30-symbol/six-sector mapping. Neither that
mapping nor the original September14 research reference was changed.
`config/delivery_universe.toml` selects symbols/sectors, calendar dates/exclusions,
chronological training/validation, target horizons and baseline models. Empty
selections mean the full configured cohort. A selected subset never shrinks the
sector denominator: a Technology subset still requires all five configured members.

`research_scope.expanded.proposed.toml` is explicitly a **proposed research
declaration**, not independent listing/entity/sector evidence or publication
approval. The loader requires its exact constituent mapping to equal project.toml.
Intervals must cover the selected study; November holdout dates remain prohibited.
Configuration and reference content, selected schedule and data inputs contribute
to deterministic fingerprints. Provider calendar provenance remains distinct
from the selected-session subset; exclusions do not forge a new calendar version.

## Historical profiles and general entry point

`acquire_delivery_inventory.py`, `process_delivery_batch.py`, prior handoffs,
reports and pinned QA retain their original scope, identities and executed byte
history. Consumed approvals are never enlarged. `delivery_sprint` retains its
historical defaults but accepts configurable ML periods, horizons and models.
The new configured orchestrator is `python -m scripts.cohort_delivery`.
This is not another Spark transformation engine.

An explicit Bronze index contains only:

```json
{"schema_version":"explicit-bronze-input-index-v1","manifests":[{"path":"exploratory/<exact-path>/manifest.json","sha256":"<verified-sha256>"}]}
```

Paths resolve below project data; only owned exploratory evidence is accepted.
Every manifest, physical inventory and checksum is validated. Request symbols
and exact XNYS UTC sessions come from the acquisition metadata, independently of
whether the provider returned observations. No latest-directory discovery.

```powershell
python -m scripts.cohort_delivery --bronze-index <index.json> --index-sha256 <verified-hash> --retrospective-development
```

Run with the existing Linux Spark environment, UTC and TIMESTAMP_MICROS. Native
Silver/Gold persistence is exclusive and uses distinct run identities. Distributed
transforms never collect to the Spark driver. The offline reporting boundary reads
persisted Arrow records under an explicit 600,000-observation bound; this is a
bounded academic workflow, not an unbounded production scale claim.

## Missingness and sector eligibility

Coverage spans the configured symbol/session cross-product even when an entire
symbol-session is absent. `unrequested` differs from `requested_no_observations`.
Unrequested coverage and provider-missing counts are null; observations=0 is a
count, never a valid zero price/return. Canonical duplicates/conflicts are rejected
at reporting boundaries, while original Bronze/Silver evidence is retained.

Exploratory sector exports use `sector-complete-population-v1` and the existing
policy/reason precedence. All expected sector members remain in the denominator.
No substitution, imputation, threshold calibration or authoritative publication.
Strict historical mode cannot be satisfied by the declared classification.
Pairwise correlations, HHI and effective breadth reuse the accepted scalar formulas.
The bounded synthetic integration also compares these to the native Spark engine.
Real unapproved inputs are never relabelled as synthetic or approved to access a
different authority path. Individual native outputs remain observed-series
arithmetic; they are not a newly approved Expected-Series Gold publication.

## ML and BI

Features group by symbol/session, retain the accepted twelve-feature definition,
and generate selected target horizons. Shared HAR lag inputs remain the accepted
four lags even if fewer forecast horizons are selected. Train-only scaling,
session-local targets, chronological target cutoffs and unknown original availability
remain intact. Per-symbol, sector-grouped and pooled errors use common paired rows.
Sector-grouped individual forecast errors are not sector portfolio predictions.

`CohortMeasures.dax` excludes unrequested rows from the provider coverage denominator
and exposes research expectations separately. The sector dimension filters symbol
facts through `dim_symbol`; sector-grain facts have their own direct relationship,
avoiding duplicate filter paths. Sector finance remains BLANK when ineligible.
`build_powerbi_project --delivery-manifest ... --manifest-sha256 ...` supports the
new schema while preserving the original pinned two-symbol default. Native BI
types come from the existing typed Power Query contract, including all-null values.

## Expansion proposal and authorization

`docs/delivery/COHORT_EXPANSION_INVENTORY.proposed.json` proposes the remaining28
symbols over42sessions; it is **not authorized**. No live request is needed to
prepare or process fixtures. `acquire_proposed_inventory` is deliberately absent
from the default CLI and requires fresh exact inventory/hash/operator/chat approval
before it can use the existing bounded HTTP/storage mechanism. It retains the
two-session, 10-page/30-attempt,32MiB received/128MiB written limits per batch.
Account entitlement, cost, rate limit, private storage/use and operator consent
must be confirmed for that exact expansion. Previous pilot consents are consumed.

The proposed96.7MB Bronze size is an empirical estimate from prior evidence, not
a storage guarantee. IEX absence is venue-specific and does not establish an
exchange-wide absence; provider correction finality remains unproven.
