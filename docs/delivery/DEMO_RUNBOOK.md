# Closure demo addendum

Open the existing native PBIP in Desktop; use source private_data paths explicitly.
128native DAX contexts and84symbol/date checks passed. Native PBIX conversion/reopen
and exhaustive visual review remain manual. Show separate Grafana dashboard
http://127.0.0.1:13000/d/labgdd-streaming for actual connection vs simulation metrics.
The authorized IEX session authenticated/subscribed but received0bars; never imply
synthetic or historical bars came from that session. Run only offline
`python -m scripts.run_streaming_delivery` for a repeatable loopback protocol demo.
A new authenticated session requires new authorization. The existing real historical
replay remains the reliable financial-data fallback. Original seven-minute sequence:

# Seven-minute academic demonstration

Run only in canonical `C:\Users\Deus\Documents\LABGDD`, with the existing Python3.11
environment and pinned local data. Do not execute an acquisition command or load credentials.
No November labels, publication activation or model refit is needed.

## Before the session

1. Verify the selected package's submission-manifest.json against every file. Resolve the
   explicit package path from FINAL_SUBMISSION_CHECKLIST.md; never choose a newest directory.
2. Open the generated PDF. Confirm its cover/date, two result tables and six figures.
3. Use the existing environment with PYTHONPATH pointing to canonical src and project root.
4. Start only the existing demo:

```powershell
docker compose --env-file deploy/delivery-observability/compose.env.example -f deploy/delivery-observability/compose.yml up -d
```

5. Open http://127.0.0.1:13000/d/labgdd-delivery in your own browser. Anonymous access is
   Viewer-only and loopback. If unavailable, check /api/health and Prometheus /-/ready.
6. If a manually assembled PBIX exists, open it and reconcile cards before presenting.
   Otherwise explicitly present the Power BI fallback assets and verified expected values.

## Timed sequence

| Time | Show | State accurately |
| --- | --- | --- |
|0:00-0:45|audit.json and pinned manifest references|32682real bars;32760scheduled;78absent;zero new authorities|
|0:45-2:00|Silver/measurement schemas, results table and lineage|Native Spark transformations were executed previously; this demo reads immutable outputs|
|2:00-3:15|12aggregate model/horizon comparisons and figure|32training/10validation sessions; paired retrospective errors; no significance/PIT/final-test claim|
|3:15-4:15|Run historical replay command|1560real pilot bars plus15deliberately injected copies; not live Alpaca|
|4:15-5:30|Actual Grafana dashboard and metrics endpoint|Current exporter heartbeat; last-job snapshots, queue/backpressure/processing delay|
|5:30-6:30|Native PBIX only if actually built; otherwise four-page blueprint, M/DAX and dax_expected.csv|No PBIX was created by this automated task; no native DAX runtime was available|
|6:30-7:00|Limitations/checklist|Two Technology symbols; venue-specific IEX; unknown availability; no published delivery datasets|

Replay command:

```powershell
.venv/Scripts/python -m scripts.delivery_sprint replay
```

Expected content:1575received,1560unique processed,15injected duplicates dropped,0failures.
Timing/backpressure vary with scheduling and deliberate consumer delay; do not use them as a
production benchmark. Event time is historical; receipt and completion timestamps are current.
No live subscription or reconnect behavior is demonstrated. No Kafka/Spark streaming claim.

## Failure plan and shutdown

- Missing/altered manifest: stop; do not reacquire or regenerate evidence silently.
- Grafana unavailable: show actual API evidence, report the current failure and restart only
  this demo. Never fabricate a screenshot. Prior screenshots were blocked by approval policy.
- Power BI unavailable: show exact import assets and report the remaining native-authoring gap.
- Do not run training, historical acquisition, production authorization or registry commands.

```powershell
docker compose --env-file deploy/delivery-observability/compose.env.example -f deploy/delivery-observability/compose.yml down
```

Stop/start and replay/API checks were executed during QA. Screenshot acquisition was blocked
by automatic approval review. An actual live-streaming requirement remains a research gap
unless the course rubric explicitly accepts historical replay; the rubric was not supplied.
