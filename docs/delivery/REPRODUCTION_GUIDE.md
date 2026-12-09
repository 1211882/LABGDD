# Latest real-cohort delivery

Use [Full-cohort delivery](FULL_COHORT_DELIVERY.md) for the executed 30-company study and exact manifests. Earlier two-symbol recipes below remain historical evidence.

# Configured cohort generalization

Use `config/delivery_universe.toml` and the existing project30-symbol/six-sector mapping.
Read docs/architecture/COHORT_DELIVERY.md. Generate a NEW proposal path with:
`python -m scripts.cohort_delivery --propose docs/delivery/<new-proposal>.json`.
This never reads credentials or makes requests. Do not execute the expansion proposal
without separately confirming exact inventory/hash/operator/destination/use/cost.

Process existing owned Bronze with explicit hashes:
`python -m scripts.cohort_delivery --bronze-index <index.json> --index-sha256 <hash> --retrospective-development`.
The index format and native Linux Spark prerequisites are in the architecture guide.
No latest-folder discovery. Native transforms retain UTC/TIMESTAMP_MICROS and immutable
output identities. The offline reporting boundary is explicitly bounded, not unbounded ML.

`python -m scripts.verify_cohort_legacy` recomputes development diagnostics for exact
comparison with canonical Git baseline a4304a503997039d483816117707c4c43fd5000f;
it performs no acquisition/publication and does not access November. Successful selected
result: `data/exploratory/cohort_generalization_validation/run=1ed69d25-27fe-435c-b265-8a3214de5b0b/manifest.json`.
Its exact hash is in COHORT_GENERALIZATION_RESULTS.json. Existing feature IDs, parameters,
predictions/errors and metrics matched exactly; original16export artifacts were unchanged.

Build sector-aware BI with `python -m scripts.build_powerbi_project --delivery-manifest <manifest> --manifest-sha256 <hash>`.
Selected final project: `data/submission/powerbi=2df1e804-69a6-4b5a-b6db-df5bc0319fed/`.
19tables/26measures/36single-direction relationships and128native DAX contexts were checked.
Thirty configured symbols are not30observed symbols: only AAPL/MSFT have real data here.
The provider coverage denominator is32760requested minutes, separate from491400research
minutes;1176unrequested symbol-sessions are not provider failures. Sector finance stays BLANK.

The earlier two-symbol delivery/streaming instructions below remain historical profiles.

# Native BI and WebSocket closure

Use existing pinned private evidence; never reacquire or refit.
`python -m scripts.build_powerbi_project` creates a fresh PBIP after verifying all15
input CSVs against the pinned previous package manifest. Selected project:
`data/submission/powerbi=959aa157-5fb0-4c20-90bd-4123711765fd/LABGDD.pbip`.
Desktop2.160.1233.0 imported/refreshed it. Native DAX128contexts and84symbol/date
checks passed. Reopen PBIP, refresh locally and run scripts/verify_powerbi_native.ps1
with that Desktop model's local port, pinned dax_expected.csv and fresh owned
EvidenceOutput. Native Save As PBIX and final theme/visual review remain manual.

Offline protocol demonstration: `python -m scripts.run_streaming_delivery`.
Only a loopback WebSocket uses dummy credentials. Synthetic rows stay distinct
from historical replay and actual live data. Optional websockets==15.0.1 is
hash-locked; the base package retains zero mandatory runtime dependencies.

`python -m scripts.run_streaming_delivery --live-authorized --seconds 120`
was executed once under separate explicit consent on December8,21:10:04-21:12:04UTC:
1connection, authenticated/subscribed,3control frames,0bars. DO NOT repeat it as
ordinary reproduction. New live execution requires explicit scope/entitlement/cost
authorization. Existing process/project.env credential loading is reused without
logging. Bounds: AAPL/MSFT IEX bars only, maximum300s,2connections,1000frames/events,
64queued events,65536bytes/frame; fail closed on overflow. No automatic publication.

Grafana `/d/labgdd-streaming` separates `authenticated_live_iex` connection evidence
from `simulated_websocket`; original replay remains `/d/labgdd-delivery`.
Zero live samples means undefined latency, not measured zero. Event age is not
network latency. Historical source hashes describe the old executed bytes, never
later source changes. Old packages/renders/captures remain preserved.

Earlier offline audit/report instructions follow.

# Final delivery reproduction guide

## Academic submission QA and native report

Use only canonical LABGDD and an existing hash-locked Python3.11 environment. No credentials,
additional acquisition, model refit, November labels or publication activation are required.
An independent audit and private export preparation were executed with:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
$env:PYTHONPATH="$PWD/src;$PWD"
.venv/Scripts/python -m scripts.prepare_academic_submission
```

This verifies exact pinned inputs, every exported financial value, feature/target bounds,
training-only parameters and all36error groups. It creates a new owned `data/submission/run=UUID`
and private BI CSVs including canonical prices. It never trains a model or accesses a provider.
The selected audit root is `run=54ffc18a-e0af-438c-a893-55c5b473d55f`.

Microsoft Word16 was available; Power BI Desktop/connected PBIX authoring was not. Native
report rendering uses scripts/render_academic_delivery.ps1 with the explicit submission root
and audit SHA-256. It creates fresh render/run=UUID outputs, not overwritten documents.
The renderer accepts optional VerifiedFiguresManifest/FiguresManifestSha256 arguments to
reuse six checksum-verified figures bound to the same audit, without recalculating models.
Windows .NET Charting and Word COM are authoring tools, not application dependencies.

```powershell
$submission='data/submission/run=54ffc18a-e0af-438c-a893-55c5b473d55f'
$auditHash=(Get-FileHash -LiteralPath "$submission/audit.json" -Algorithm SHA256).Hash.ToLowerInvariant()
./scripts/render_academic_delivery.ps1 -SubmissionRoot $submission -AuditSha256 $auditHash
```

Initial COM argument conversion/cleanup problems were corrected with scalar path variables,
by-reference close options and inventorying after Word closes. Completed final rendering
was executed successfully. Old recovery/partial render folders remain preserved and must
not be selected for submission. Native DAX and Power BI visual execution remain untested.

Finalize only an explicitly selected completed render, using its manifest SHA-256:

```powershell
.venv/Scripts/python -m scripts.finalize_academic_submission --submission <exact-submission-root> --render <exact-complete-render-root> --render-sha256 <verified-render-manifest-sha256> --bundle-id <new-UUID>
```

Replace placeholders with the explicit identities in FINAL_SUBMISSION_CHECKLIST.md and the
academic QA handoff. This command verifies the DOCX/PDF, six figures, BI dimensions and every
DAX measure's arithmetic expectation; it copies only allowlisted files into a new private
bundle and records all checksums. Arithmetic reconciliation does not execute the native DAX
engine. It rejects extra/private files and refuses existing output identities.

The package contains a ten-page PDF, native DOCX, six figures, results, BI assets, dashboard
configuration, instructions and private derived CSVs. Startup commands still run from the
canonical repository: copied observability configuration is evidence, not a standalone backend.
Follow PRIVATE_DATA_TRANSFER.md before moving data. No transfer or upload was performed.
Browser screenshot automation was blocked by automatic approval review; actual API evidence,
not an invented screenshot, is delivered. Use DEMO_RUNBOOK.md for the offline presentation.

December 8, 2026. Run from canonical `C:\Users\Deus\Documents\LABGDD`.
Never modify LABGDD_NEW. Reuse existing data; acquisition authorization is already consumed.
Do not run the acquisition script again as reproduction. Additional requests require approval.

## Tooling

Python 3.11; task tooling 3.11.9 Windows, native runtime 3.11.18 Linux, Spark 4.3.0,
Java 21.0.13+9, Arrow 21.0.0, exchange_calendars 4.11.2. Dependency pins are unchanged.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install --require-hashes -r requirements-dev.lock
.venv/Scripts/python -m pip install --no-build-isolation --no-deps -e .
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$PWD/src;$PWD"
```

Linux uses `.venv/bin/python`, `PYTHONPATH="$PWD/src:$PWD"`. Offline commands never need
credentials. Never display `.env`, mount it into offline containers, or redirect imports
into LABGDD_NEW.

## Explicit input and native batch

Capture: `data/exploratory/final_delivery_history/execution=ff4f4002-c8b6-430a-9b5f-fbebfa466e11/manifest.json`.
SHA-256: `1cdd8d134a7c64b7dd16d9b0fb5a59191d2492c66edb636220ebcec210b4b69f`.
The original pilot is separately pinned inside the script. No newest-directory discovery.
Raw data is not on GitHub: another machine requires an authorized private transfer and
checksum verification, never silent reacquisition.

Actual native invocation with the existing local verification runtime:

```powershell
docker run --rm --hostname localhost --network none `
 --mount "type=bind,source=$PWD/src,target=/review/src,readonly" `
 --mount "type=bind,source=$PWD/config,target=/review/config,readonly" `
 --mount "type=bind,source=$PWD/scripts/process_delivery_batch.py,target=/review/process.py,readonly" `
 --mount "type=bind,source=$PWD/data/exploratory,target=/exploratory" `
 --env PYTHONDONTWRITEBYTECODE=1 --env PYTHONPATH=/review/src --env SPARK_LOCAL_IP=127.0.0.1 `
 --entrypoint python labgdd-pilot-deployment:review /review/process.py `
 --data-root /exploratory `
 --collection /exploratory/final_delivery_history/execution=ff4f4002-c8b6-430a-9b5f-fbebfa466e11/manifest.json `
 --collection-sha256 1cdd8d134a7c64b7dd16d9b0fb5a59191d2492c66edb636220ebcec210b4b69f
```

Every run creates a fresh UUID with error-if-exists writes and full scalar comparison.
The reviewed local image ID is
`sha256:91765b2abf4fa5895f98850cbf272138184c8401a165847dbcf2de462eb43a8c`.
It is a verification runtime, not production trust or a publicly distributed image.
A clean-machine alternative is building existing `docker/spark-batch/Dockerfile`:
`docker build -f docker/spark-batch/Dockerfile -t labgdd-delivery-runtime:local .`, then
substituting that image in the command and Compose exporter. This alternative build was
not executed in this sprint. Its pinned bases/requirements-batch.lock govern dependencies;
use the separate Dockerfile.test for pytest, never add development tools to production.

## Features, baselines and exports

```powershell
.venv/Scripts/python -m scripts.delivery_sprint build --index data/exploratory/measurements/run=c72233dc-2d0a-4c11-a09b-88a4ca78aa2b/manifest.json --retrospective-development
```

The explicit flag enables counterfactual bar-close availability assumptions for diagnostics
only. Without it models are BLOCKED. Availability clocks stay null and strict-PIT flags
false. November is not loaded. A build creates a new immutable `data/delivery/run=UUID`.
Verify every artifact against its manifest. Comparisons use the same common valid samples
across all three models. No tuning or clipping.

Selected delivery export: `run=40f07218-43ae-422b-8d82-da40c4de84a8`. Repeated runs differ in
UUID/manifest time; compare logical rows/configuration, not manifest bytes. Use
`reporting/powerbi/README.md` for UTF-8 CSV types, relationships, measures and pages.
No PBIX was created. Local SVG files show fixed RV and three H5 prediction/actual overlays
(first 500 paired rows). Do not commit proprietary series or model binaries.

For standalone scientific PNGs with UTC axes, the existing Windows .NET Charting renderer
requires no new Python dependency. This exact command was executed successfully:

```powershell
./scripts/plot_delivery.ps1 -ExportDirectory data/delivery/run=40f07218-43ae-422b-8d82-da40c4de84a8 -ManifestSha256 61e935d01859925175488c99ebc2cd55bb0b4da28c3a5b12b3093ab056d004b5
```

It verifies every input artifact, then creates a fresh immutable figures directory. Selected
result: `data/delivery/figures/run=2fc50295-ba9b-430f-bfb1-cb9042153b7a/`, three 1600×900
prediction/actual PNGs for AAPL H5 on October 19 (325 paired observations/model). This renderer
is Windows-only; cross-platform SVGs remain available. No original export is modified.

## Monitoring and explicitly historical replay

```powershell
docker compose --env-file deploy/delivery-observability/compose.env.example -f deploy/delivery-observability/compose.yml config --quiet
docker compose --env-file deploy/delivery-observability/compose.env.example -f deploy/delivery-observability/compose.yml up -d
.venv/Scripts/python -m scripts.delivery_sprint replay
```

Compose uses its explicit credential-free env file, never project `.env`. Source/script and
runtime snapshots mount read-only. Cached Prometheus/Grafana digests are pinned. Ports bind
loopback. Anonymous Grafana Viewer is intentional for local academic demonstration, not
Internet hosting; no administrator is provisioned.

- Grafana: http://127.0.0.1:13000/d/labgdd-delivery
- Prometheus: http://127.0.0.1:19090; `up{job="labgdd-delivery"}` should equal 1.
- Exporter: http://127.0.0.1:19100/metrics; `/health` confirms live_alpaca=false.
- Validate: `docker exec labgdd-delivery-prometheus-1 promtool check config /etc/prometheus/prometheus.yml`.
- Stop: `docker compose --env-file deploy/delivery-observability/compose.env.example -f deploy/delivery-observability/compose.yml down`.

Replay uses the pinned 1,560-bar pilot: finite content, nondeterministic execution timing.
Queue capacity 64; exact copies every 100 records exercise deduplication. Expected 1,575
received/1,560 unique/15 injected copies/zero failures. Event time is historical; receipt
and completion are actual replay clocks. Queue-wait includes bounded admission blocking;
processing latency includes the explicit consumer delay. This is not a live WebSocket,
reconnect implementation, Kafka cluster or market-time ingestion-latency measurement.
Exporter heartbeat is current; job metrics describe last completed runs. Missing snapshots
mean unavailable, never successful zero-record jobs. No host-reboot auto-start or acquisition.

## Validation

Run Ruff format/check, strict mypy, focused `tests/integration/test_delivery_sprint.py`,
pip check, build and `scripts/check_repository.py`. Clear inherited PYTHONPATH before
`scripts/smoke_wheel.py` to avoid pip mistaking checkout metadata for an installed package.
Full Linux tests use a read-only repository mount, disabled network and `/tmp` basetemp.
The handoff records actual outcomes; fast CI smoke is not a substitute for full validation.

For native-filesystem tests, a tar of tracked/nonignored candidate files was extracted
inside an isolated Linux test container. A temporary Git index was initialized there for
ignore/checkout tests. The canonical Git repository was not initialized or rewritten.
Windows-mounted full testing was interrupted for filesystem latency; an attempted local
history clone encountered ownership checks and expensive history transfer before tests.
The final suite uses the isolated snapshot, not those interrupted attempts.

Three newly executed operational scripts and the exact authorized inventory are marked
`-text` in `.gitattributes` because their raw-byte SHA-256 values are already bound to
authorization or immutable exploratory manifests.
This preserves those exact executed bytes across checkouts. Existing application Python
LF rules and all source/configuration identities remain unchanged. Do not normalize these
three files and then claim an old execution fingerprint describes the new bytes.
