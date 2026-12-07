# Historical pilot operational readiness and approval closure

Assessment date: 2026-12-07. Status: **BLOCKED BY EXTERNAL DEPENDENCIES**.
This is a documentation-only operational assessment, not acquisition permission.
Canonical repository: `C:\Users\Deus\Documents\LABGDD`, `main`, starting clean at
`deb3179cece9f8fc718ebebd8331beed4490cd5c`; fetched origin/main matched that commit.
Origin: `https://github.com/1211882/LABGDD.git`. LABGDD_NEW was not modified.
ADRs 024–026 remain Accepted for their bounded offline-tested architecture.

## 1. Verified environment

Read-only inspection found Docker Desktop's Linux engine, context `desktop-linux`, endpoint
`npipe:////./pipe/dockerDesktopLinuxEngine`. `docker ps` listed no running containers.
`wsl --list --verbose` listed only running WSL2 `docker-desktop`; no separately managed
user Linux distribution was listed. Do not repurpose Docker Desktop's internal distro.

The existing **test** image `labgdd-authority-test:review` has identity
`sha256:0bd0aaf499277e3f179fab988aca08ebaffb7307b3e07b592ad5b584e353e046`.
An ephemeral probe used `--read-only --network none --user 10001`; it installed nothing,
mounted only canonical source read-only, created no keys/state and was removed on exit.

| Check | Actual observation | Operational implication |
| --- | --- | --- |
| OS/principal | Debian GNU/Linux 12 bookworm; UID/GID 10001 | Linux capability exists; UID 10001 is an image test account, not an assigned production operator. |
| Python/runtime | CPython 3.11.18, SQLite 3.40.1; PyArrow 21.0.0, exchange_calendars 4.11.2, tzdata 2025.2; Spark 4.3.0 also installed | Acquisition dependencies exist in a test image. No Spark execution is needed for this pilot. |
| OpenSSH/sudo | OpenSSH 9.2p1 Debian-2+deb12u10; sudo 1.9.13p3 | Binaries present, root-owned; ssh-keygen 0755 and sudo 4755. `sudo -n -l` exited 1; no verified helper permission. |
| Existing installation | Root-owned installed source has 37 Python files, SHA256 `53f848a18cd536524488cab101df39e082600b50e8771c172540f40458bed0f5`; no pilot_release.py | The inherited package is obsolete for this release. Do not execute it or mistake current PYTHONPATH imports for an updated protected installation. |
| Current source probe | Read-only canonical mount imports source SHA256 `0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c` | Inspection used current code. The Windows bind reports mode 0777; it is not suitable for privileged helper imports. Read-only mount access alone is not independent ownership. |
| Production trust | `/etc/labgdd/pilot-release.json`, `/usr/local/libexec/labgdd-pilot-authority`, `/var/lib/labgdd/pilot/authority.sqlite` absent in image | No protected deployment or durable authorization state is configured there. |
| Persistent runtime | Test overlay root; no running production container or dedicated production deployment identified | Disposable containers and the existing local source-snapshot Docker volume do not establish persistent production trust. |

The current Windows principal can use the Docker engine. Its administrative/daemon access
must not be delegated to the acquisition principal in a future independently protected
deployment. Container UID 0 ownership is insufficient if that same operator can replace
the image, helper, trust mounts or ledger through the host/daemon. Separation of custody
has not been established here; no hostile-admin protection is claimed by ADR 026.

## 2. Actual read-only preflight

Executed from the canonical repository with the existing locked CPython 3.11.9 tooling
interpreter, canonical `PYTHONPATH=src` and bytecode writes disabled:

```text
python -m labgdd.runners.acquisition_preflight --config config/project.toml --operator unassigned
```

**Exit 2**, status `blocked`; approval `trusted_deployment_unconfigured`; all twelve
approval items `unverified`; single-use/revocation status `missing`. Technically implemented
is true; configuration is `unconfigured_or_untrusted`; external approval is `missing`;
independent source review is not attested by protected configuration; ready/execution/
production/publication are false. Credential values and .env were not read. No recognized
credential environment names were present in that process; this does not assess the .env
file or justify requesting new credentials.

Exact binding SHA256:
`659b32d95ddddb1dde5cd317591362aff35bd2e95f1652ebd551a07a9c018961`.
The complete actual JSON result is preserved in Appendix A, without adding an approval.

Output `C:\Users\Deus\Documents\LABGDD\data\historical_pilots` does not exist and
execution_collisions is empty. The existing data parent is owned by
`DESKTOP-41LDUJB\Deus`. C: is healthy NTFS. Preflight observed 36,550,729,728 free bytes
against 201,326,592 required bytes and reported ancestor write access true. It performed
no write probe. These are point-in-time observations, not reservation, Linux UID ownership,
durability or locking proofs. The Linux overlay separately reported 994,465,292,288 free
bytes; virtual overlay capacity must not be substituted for backing-host capacity.

## 3. Exact pilot and source-bound identity

| Session | Symbols | UTC start | Internal exclusive close | Provider inclusive end | Nominal slots |
| --- | --- | --- | --- | --- | --- |
| 2026-09-15 | AAPL,MSFT | 13:30:00 | 20:00:00 | 19:59:59.999999 | 780 |
| 2026-10-30 | AAPL,MSFT | 13:30:00 | 20:00:00 | 19:59:59.999999 | 780 |

XNYS regular sessions; IEX, 1Min, raw, limit 10000, sort asc, session-date asof. Two requests,
1,560 nominal symbol-minute slots; no Sep14 reacquisition, additional symbols or November
holdout. At most 5 pages/request and 3 attempts/page, bounded globally by 10 pages / 30 attempts.
Socket timeout 15s, capture duration 1,200s, received bodies 33,554,432B, cumulative writes
134,217,728B, individual response 16,777,216B, diagnostic reserve 65,536B and free-space
margin 67,108,864B. Capture duration excludes planning/approval/credential initialization;
cooperative timeouts are not forcible process termination. Missing bars are never filled.

The saved proposed package was independently rebuilt **in memory**, compared byte-for-byte
and left unchanged: `docs/research/MILESTONE_18_PILOT_APPROVAL_PACKAGE.proposed.json`,
3,603 bytes, SHA256 `f5fe546a39ebdf54f48db68ace1485711d98a23f124b6afe74ef0d6cf41c0cbe`.

| Identity | SHA256 |
| --- | --- |
| Source | `0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c` |
| Pilot | `f9ea7c7ebdbb850c72c06e0e510da14329c0f5bef27412d73470239244c597e0` |
| Parent plan | `fadfa9ce0ff36d195404070e0936f1d5e93a4c60664269ddc6362d26f2c723e5` |
| Study | `f64cc6f4037514715a8e13bfced5f14b6b6184cc3dc35dad3da92f5052a08391` |
| Runtime limits | `561b02ca3741c134df4aec8b597baabf1e7218264513bfe29a02686cface18d5` |
| Proposed decision | `6bc524a34fb80d67203b336deb26e948a1b492c18258997266164bc77697fb12` |

Request IDs: Sep15 `b78111fe2347e61894554570a6300b4527940975c6a5efeacb3dae23a3645060`;
Oct30 `28db071edd596fb3adbb9f91ba3bb004b6bc4071292024cda04281bd19d801d1`.
The prior validated wheel is still available outside Git, SHA256 rechecked here:
`12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710`.
Its source identity matches the reviewed release. A newly built wheel must be independently
verified rather than assumed byte-identical. No build/install was performed in this task.

## 4. External approval closure checklist

No actual role holder, signature or approval has been assigned by this assessment. Owners
below are required roles, not invented people. Each row remains execution-blocking even
when its technical implementation is verified. Public provider documentation referenced
by the existing runbook is general interface evidence, not account rights or approval;
no provider HTTP request, including an entitlement probe, was made here.

| Required approval / domain | Current state and evidence | Missing evidence / exact closing action | Responsible role | Without API credentials? | Blocks? |
| --- | --- | --- | --- | --- | --- |
| exact_inventory / release | Unverified approval; exact package comparison and request inventory pass | Independently review and sign only the two sessions/two symbols and final host-specific binding | Independent release reviewer | Yes | Yes |
| provider_entitlement_licensing / account | Unverified; no account evidence inspected | Obtain account-specific confirmation of US historical API and IEX access for both dates/symbols; document subscription/rate limits, retention/distribution restrictions | Alpaca account owner with provider support | Attestation/portal evidence can avoid API keys; actual API acceptance remains untested until separately authorized | Yes |
| cost_exposure / account | Unverified; request/page/byte ceilings known | Record applicable fees/restrictions, maximum acceptable cost and stop policy; account owner approves | Account/budget owner | Yes via account/provider terms; no cost inferred from public plans | Yes |
| runtime_ceilings / infrastructure | Unverified approval; accepted limits and prior offline tests exist | Approve exact quotas/timeouts, intended deployment capacity and monitoring; do not increase limits automatically | Runtime administrator and operator | Yes | Yes |
| research_use / research-account | Unverified; intended retrospective infrastructure purpose documented | Approve permitted academic use/retention/distribution and explicitly exclude performance claims and real fitting | Research supervisor and account/license owner | Yes via independent evidence; no API request required | Yes |
| membership_status / research | Unverified; unchanged 30-symbol/six-sector classification, pilot 2-symbol subset | Acknowledge declared/unverified historical listing/entity/sector status; do not fabricate historical membership approval | Scientific reviewer | Yes | Yes |
| output_location / infrastructure | Unverified; Windows proposed path absent, NTFS parent known | Select final persistent Linux-owned project/output path, map actual UID, approve normalized binding and verify ownership/capacity/locking/durability assumptions | Storage administrator | Yes; write/restart checks need separate provisioning authorization | Yes |
| immutable_policy / infrastructure | Unverified approval; exclusive UUID capture and checksums already tested | Approve preservation of complete/partial evidence, retention/access controls, no overwrite/resume and pending-only output | Data custodian | Yes | Yes |
| availability_limitations / research | Unverified approval; ADR022 and strict_pit_ready=false | Sign acknowledgement that backfill receipt now is not original knowledge, IEX is venue-specific and missing bars remain missing | Scientific reviewer | Yes | Yes |
| correction_reacquisition / research-operations | Unverified approval; new-reference/new-UUID recovery implemented | Approve snapshot/correction limitations, explicit supersession review and new authorization for retries/reacquisition; no provider finality assumption | Data custodian and scientific reviewer | Yes for policy; actual provider correction behavior remains unproven | Yes |
| responsible_operator / infrastructure | Unverified; caller unassigned; UID 10001 exists only as image fixture | Name accountable operator and independent administrator/reviewer; authenticate actual positive UID; prove operator cannot edit privileged assets or control their daemon/storage | Release owner and Linux administrator | Yes | Yes |
| execution_authorization / governance | Missing; this task forbids real execution | Obtain explicit separate human authorization for final exact binding, after prerequisites; independent signer attests the exact ordered twelve requirements | Human authorizer and independent signer | Yes; no signing or consumption now | Yes |

## 5. Infrastructure closure requirements

| Requirement | Current evidence/state | Exact closing action / owner | Without API keys? | Blocks? |
| --- | --- | --- | --- | --- |
| Approved Linux runtime | Docker test capability only; internal WSL distro only | Administrator designates an approved independently controlled Linux deployment; do not silently select/modify Docker Desktop internals | Yes | Yes |
| Protected reviewed installation | Test image's installed package is stale; mounted source is 0777 | Install verified 0.4.0 wheel and pinned ingestion dependencies into root-controlled Python 3.11 environment; verify source hash and all interpreter/import/dependency parents | Yes | Yes |
| Independent signing custody | No production key/public trust inspected or provisioned | Independent approver supplies separately controlled verification key; administrator installs only approved public trust after explicit authorization | Yes | Yes |
| Helper/sudo/OS principal | Helper absent; sudo list exit 1 | Administrator installs fixed root-owned helper, exact operator UID and constrained NOSETENV/env_reset sudo rule; validate with visudo | Yes | Yes |
| Persistent single-use/revocation state | No ledger; existing source volume is not an authority ledger | Administrator designates protected local storage, unique ledger instance and explicit one-time initialization; verify retained state across controlled restart without resetting it | Yes; separate privileged provisioning authorization required | Yes |
| Persistent capture ownership | No production Linux output; Windows free capacity is only observational | Administrator verifies final output owner, no symlinks, retention, filesystem semantics/backing free capacity and exclusive-create behavior separately from ledger custody | Yes | Yes |

Do not install from an executor-writable editable checkout, use the Windows bind as root
helper code, reuse test keys or repurpose the source-snapshot volume as a production ledger.
No production filesystem write, fsync/locking/restart test or ownership change was performed.
Reliability and independent custody require operational verification, not another database
or acquisition framework. No release-blocking application defect was established here.

## 6. Provider/account requirements

The account owner must provide non-secret evidence of historical US stock-bars API access,
IEX entitlement, both sessions/symbols being covered, effective subscription/rate limits,
research/retention/distribution rights, restrictions and fees. Record who checked what and
when, with evidence references outside secret storage. Historical coverage does not guarantee
every minute has a bar, exchange-wide completeness or correction finality. If actual account
acceptance cannot be proven without a request, leave it explicitly unverified until separately
authorized execution. Do not broaden dates/feed/subscription or make a speculative probe.
No credential validity, rotation status or account-specific rights were verified here.

## 7. Minimum Linux operator and signing procedure

These are **future actions requiring separate authorization**. Reuse
`docs/operations/HISTORICAL_PILOT_RELEASE.md` and ADR 026; no infrastructure below was created.

1. **Administrator-controlled installation.** Select the approved Linux host/runtime and
   actual positive operator UID. A possible deployment layout is root-owned
   `/opt/labgdd/pilot/venv` and `/opt/labgdd/pilot/project`, with only project/data owned by
   the operator. This layout is proposed, not selected or provisioned. Install the verified
   wheel with that protected interpreter using `python -m pip install --no-index --no-deps
   <reviewed-wheel>` after provisioning the exact pinned ingestion dependency closure from
   existing reviewed lock material and a verified offline wheelhouse. Reuse an approved
   existing dependency environment only after checking its ownership and pinned versions;
   do not install the full Spark/development-tool closure merely to acquire these bars.
   Do not resolve unpinned extras or introduce a new lock/framework in this task. Verify
   all 66 installed source modules reproduce the recorded source hash. Administrators must
   secure the interpreter and dependencies, not only the top-level package directory.
2. **Persistent custody.** Choose separate protected ledger storage and operator-owned
   output storage. Ledger directory mode 0700 root-owned; initialize its new file exactly
   once with `pilot_release.initialize_ledger(Path(...), ledger_instance)` as administrator.
   File mode 0600, reliable local locking/fsync, unique pinned instance. Never automatically
   recreate/restore/reset a lost ledger. Do not delegate daemon/root control over it to the
   operator. Validate storage/restart assumptions only under future provisioning permission.
3. **Trust/helper.** Administrator provisions exact root-protected
   `/etc/labgdd/pilot-release.json`, allowed_signers and release directory per runbook schema.
   Pin current source, actual issuer, operator UID, ledger instance and independent review
   reference. Install `/usr/local/libexec/labgdd-pilot-authority` as a root-owned wrapper
   invoking the protected interpreter with `-I -m labgdd.runners.pilot_authority`. A narrow
   validated sudoers rule permits only this helper's verify/consume commands, with env_reset
   and NOSETENV; never arbitrary Python, shells, config paths or revoke. SUDO_UID supplied
   by sudo authenticates the original caller; an operator string is not authentication.
4. **Review final host-specific scope.** Using installed current code and the exact final
   configuration, call `acquisition_production._prepare(ExecutionIntent(...))` read-only.
   Independently compare every source/config/calendar/request/limit/path/operator field.
   The Windows binding above cannot be reused for a different Linux path/operator. The
   checked-in proposal stays unchanged; a host-specific binding is external release evidence.
   Resolve all twelve approval decisions with real role holders and evidence.
5. **Independent signing.** Only after human approvals and explicit execution permission,
   an independent signer reviews canonical full `ml-pilot-signed-release-v1` bytes and signs
   outside the application using SSHSIG namespace labgdd-historical-pilot-v1. Unique public
   reference, actual issuer/operator, exact binding/hash, ordered REQUIREMENTS, independent
   review reference and UTC issue/expiry of positive lifetime<=1h are mandatory. The
   administrator installs only approved JSON/signature/public-key assets at protected paths.
   No private key or real authorization belongs in Git; do not generate/sign one now.
6. **Verification without consumption.** As actual operator, run:

   ```text
   <protected-python> -m labgdd.runners.acquisition_preflight --config <project>/config/project.toml --operator uid:<UID> --approval-reference <reference>
   ```

   This remains read-only/exit 2 and never declares secret validity or executes. Require
   exact protected-source attestation, configuration and signature/scope/expiry/operator/
   revocation/unused verification; inspect every other capacity and approval condition.
   A positive signature is not automatic execution permission. Secret environment names
   may be listed, never values; no .env loader is added.
7. **Explicit execution and consumption.** Only after separate authorization, supply existing
   credentials securely to the operator's process using established environment conventions,
   without logging/printing them. Invoke `acquisition_pilot.execute_production(intent)` once
   with the exact installed `ExecutionIntent`. It performs fresh verification and durable
   consume internally, then verifies again before credential loading/provider effects.
   **Do not manually consume first**: that burns the reference and the public entry will
   reject a replay. No separate execution CLI or second capture engine is needed.
8. **Monitoring.** Retain controlled ProductionResult status/error, execution UUID/manifest
   path, approved scope/limits, attempt/page/byte counts and independent inspection outcome.
   Do not echo environment values, authorization bytes or raw provider bodies into console
   logs/Git. Monitor capture deadline/disk margin; use reviewed cancellation handling. An
   abrupt process stop or helper timeout is ambiguous, not a reason to retry the same grant.

## 8. Immutable storage, inspection and recovery

Capture and ledger are separate: only the privileged helper can mutate authority state;
the operator owns newly exclusive `execution=<UUID>` capture trees. Never overwrite an
earlier complete/partial capture, resume in place or select the newest directory as authority.
The helper durably reserves the reference before UUID assignment, then rechecks and commits
consumed UUID before reply. Missing/corrupt/wrong-instance state denies. Neither a directory
nor a completed manifest grants publication or proof of historical PIT.

After any failure/ambiguous reply: stop; administrator investigates and revokes the old
reference by calling the fixed helper directly as root with `revoke <reference>` and no
delegated SUDO_UID. The operator is not delegated revoke. Do not reset the ledger, reuse
the reference/UUID or silently enlarge quotas. Obtain a fresh independently signed reference
and new UUID only after explicit recovery authorization. A crash before any durable record
can leave no trace; absent state is not proof no call occurred. Admin rollback/root compromise
and unreliable filesystem/hardware are outside the accepted single-host guarantee.

The orchestrator already performs `acquisition_execution.inspect_execution` and returns
failure if inspection fails, while preserving immutable capture. Independent reviewer must
pin exact execution/manifest SHA, pilot, limits and companion audit context, then call that
same read-only inspector. Its default context is legacy synthetic: real provider evidence
requires the recorded `_CaptureContext('provider_capture', canonical_authorization_json)`;
never relabel fixtures or pass a synthetic default to real evidence. Check manifests,
original observations, timestamps, inventories/physical Parquet, checksums and scope counts.
Corroborate the audit digest/UUID with protected signed release and administrator-held
consumption/revocation evidence. Mechanical inspection is not authentication or approval.
Original availability, missingness and correction finality remain separate scientific limits.
All outputs remain pending; no Silver/Gold registry activation, real fitting or holdout use.

## 9. Exact remaining blockers

No independently controlled approved Linux deployment is selected; the inherited image's
installed code is stale; no protected source-matching installation/helper/sudo policy,
assigned operator or independently controlled signing/public trust exists; no persistent
protected ledger/output configuration has been verified; all twelve external approvals,
provider/account rights/cost decisions and explicit execution permission are absent.
No new application defect was proven; these are operational/governance gaps. Prior offline
M20 validation remains historical evidence and was not unnecessarily rerun.

## 10. Next explicitly authorized action

Request a **bounded administrator provisioning authorization** naming the Linux deployment,
independent administrator, actual operator UID and persistent storage/custody model. It
should cover only protected reviewed installation, public trust/helper/sudo/ledger setup
and bounded storage/permission verification; private signing custody is assigned separately.
It must explicitly exclude Alpaca requests, real release signing/consumption, market outputs,
publication and ML. After that work is separately reviewed, close account/research decisions
and seek exact pilot execution authorization. No action is performed automatically.

## Appendix A. Actual preflight JSON

The following is the observed stdout JSON (terminal newline omitted); it is a report,
not an authorization. Filesystem capacity and process environment-name presence are
point-in-time observations. No secret values appear.

```json
{"ancestor_write_access_reported": true, "approval_requirements": {"availability_limitations": "unverified", "correction_reacquisition": "unverified", "cost_exposure": "unverified", "exact_inventory": "unverified", "execution_authorization": "unverified", "immutable_policy": "unverified", "membership_status": "unverified", "output_location": "unverified", "provider_entitlement_licensing": "unverified", "research_use": "unverified", "responsible_operator": "unverified", "runtime_ceilings": "unverified"}, "approval_status": "trusted_deployment_unconfigured", "binding": {"adjustment": "raw", "calendars": ["{\"applicability\": \"common_regular_session_benchmark\", \"calendar\": \"XNYS\", \"historical_listing_membership\": \"unverified_not_sector_enriched\", \"minute_side\": \"left\", \"override_version\": \"none\", \"provider\": \"exchange_calendars\", \"requested_end\": \"2026-09-15\", \"requested_start\": \"2026-09-15\", \"schedule_sha256\": \"0f76a9c5b0ba3922084566fdaedf81828bed4b5af210432f1092a722ae82f10c\", \"sessions\": [{\"close\": \"2026-09-15T20:00:00+00:00\", \"open\": \"2026-09-15T13:30:00+00:00\", \"session\": \"2026-09-15\"}], \"timezone\": \"America/New_York\", \"timezone_sha256\": \"d7f2206b3a45989fc9ad63d558922532fa7352280d5f87176bf1db79cb1d1fa9\", \"tzdata_version\": \"2025.2\", \"version\": \"4.11.2\"}", "{\"applicability\": \"common_regular_session_benchmark\", \"calendar\": \"XNYS\", \"historical_listing_membership\": \"unverified_not_sector_enriched\", \"minute_side\": \"left\", \"override_version\": \"none\", \"provider\": \"exchange_calendars\", \"requested_end\": \"2026-10-30\", \"requested_start\": \"2026-10-30\", \"schedule_sha256\": \"fe90b7e8d8c68d2930c0c88efc7d27da5fa8fe286209aa67e8f4c5cd4b4da8df\", \"sessions\": [{\"close\": \"2026-10-30T20:00:00+00:00\", \"open\": \"2026-10-30T13:30:00+00:00\", \"session\": \"2026-10-30\"}], \"timezone\": \"America/New_York\", \"timezone_sha256\": \"d7f2206b3a45989fc9ad63d558922532fa7352280d5f87176bf1db79cb1d1fa9\", \"tzdata_version\": \"2025.2\", \"version\": \"4.11.2\"}"], "configuration": {"ml_acquisition_pilot.proposed.toml": "284b2ceb948d6ceb1b652df254def40235c10c6e425f0f31695df9de3c689a80", "ml_acquisition_resources.proposed.toml": "cf3f5de32a051a6db3f0b254d58100d62d4e5946c716909af434362cf2d45432", "ml_experiment_preregistration.proposed.toml": "4c4f578fd8e82602dcb38c7b54858ccc9df30e84950eeaf4a5c53dcef66db385", "ml_historical_protocol.proposed.toml": "2809763a29c26b5fe02d11abbad746c569aa5975c9fe3f267a819325fe81958f", "project.toml": "3e876b3a5c4bd33ea71a9db79eb71bf0abcc2e1e5a263fc516ec2970bd0c6aae", "research_scope.expanded.proposed.toml": "76422b497b8cca7845c5f0dd59eb172044023debefd7ee2169cdbf268f1ce2d5", "research_universe.toml": "84bf9ab5f33ac3cda6eb096ba35b3342de32560e251c504af8158251195b02e3"}, "feed": "iex", "limits": {"diagnostic_reserve_bytes": 65536, "max_attempts": 30, "max_duration_seconds": 1200, "max_logical_requests": 2, "max_pages": 10, "max_received_bytes": 33554432, "max_response_bytes": 16777216, "max_written_bytes": 134217728, "min_free_bytes": 67108864}, "operator": "unassigned", "output_root": "C:\\Users\\Deus\\Documents\\LABGDD\\data\\historical_pilots", "pilot": {"execution_authorized": false, "membership_approved": false, "membership_status": "proposed_not_approved", "parent_plan_sha256": "fadfa9ce0ff36d195404070e0936f1d5e93a4c60664269ddc6362d26f2c723e5", "parent_scope_sha256": "f7c4f0b2fbfbab6bbcab157f8fc93f30aa6c6f606752f965aeec273bef0b8c40", "parent_scope_version": "study-cohort-expanded-proposed-v1", "pilot_sha256": "f9ea7c7ebdbb850c72c06e0e510da14329c0f5bef27412d73470239244c597e0", "publication_authorized": false, "requests": [{"parent_request_id": "de2666dcb940d58c9be7f805d7a20dec1194efc7d64b4d2de75243cfb9272130", "pilot_sha256": "f9ea7c7ebdbb850c72c06e0e510da14329c0f5bef27412d73470239244c597e0", "request": {"adjustment": "raw", "dataset_version": "mlpilot-20260915-f9ea7c7ebdbb", "end": "2026-09-15T20:00:00+00:00", "feed": "iex", "max_attempts": 3, "max_pages": 5, "start": "2026-09-15T13:30:00+00:00", "symbol_asof": "2026-09-15", "symbols": ["AAPL", "MSFT"], "timeframe": "1Min", "timeout_seconds": 15}, "request_id": "b78111fe2347e61894554570a6300b4527940975c6a5efeacb3dae23a3645060", "session_calendar_sha256": "0f76a9c5b0ba3922084566fdaedf81828bed4b5af210432f1092a722ae82f10c"}, {"parent_request_id": "5c53819fcac0042e239183108482fe489376b72202f2a5f6378c2e1ff665b110", "pilot_sha256": "f9ea7c7ebdbb850c72c06e0e510da14329c0f5bef27412d73470239244c597e0", "request": {"adjustment": "raw", "dataset_version": "mlpilot-20261030-f9ea7c7ebdbb", "end": "2026-10-30T20:00:00+00:00", "feed": "iex", "max_attempts": 3, "max_pages": 5, "start": "2026-10-30T13:30:00+00:00", "symbol_asof": "2026-10-30", "symbols": ["AAPL", "MSFT"], "timeframe": "1Min", "timeout_seconds": 15}, "request_id": "28db071edd596fb3adbb9f91ba3bb004b6bc4071292024cda04281bd19d801d1", "session_calendar_sha256": "fe90b7e8d8c68d2930c0c88efc7d27da5fa8fe286209aa67e8f4c5cd4b4da8df"}], "schema_version": "ml-acquisition-pilot-v1", "selection": {"purpose": "infrastructure_verification", "sessions": ["2026-09-15", "2026-10-30"], "status": "proposed_not_authorized", "symbols": ["AAPL", "MSFT"]}, "status": "proposed_not_authorized", "strict_pit_ready": false}, "provider": "alpaca", "publication_authorized": false, "recovery": "new_authorization_and_uuid_no_resume", "required_approvals": ["exact_inventory", "provider_entitlement_licensing", "cost_exposure", "runtime_ceilings", "research_use", "membership_status", "output_location", "immutable_policy", "availability_limitations", "correction_reacquisition", "responsible_operator", "execution_authorization"], "schema_version": "ml-pilot-execution-binding-v1", "source_sha256": "0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c", "strict_pit_ready": false, "timeframe": "1Min"}, "binding_sha256": "659b32d95ddddb1dde5cd317591362aff35bd2e95f1652ebd551a07a9c018961", "blockers": ["exact_inventory", "provider_entitlement_licensing", "cost_exposure", "runtime_ceilings", "research_use", "membership_status", "output_location", "immutable_policy", "availability_limitations", "correction_reacquisition", "responsible_operator", "execution_authorization"], "capacity_sufficient": true, "credential_environment_names_present": [], "credential_values": "unread_nonemptiness_and_validity_unverified", "execution_authorized": false, "execution_collisions": [], "expected_slots": 1560, "filesystem_free_bytes": 36550729728, "output_exists": false, "pilot_sha256": "f9ea7c7ebdbb850c72c06e0e510da14329c0f5bef27412d73470239244c597e0", "production_enabled": false, "publication_authorized": false, "release_stages": {"credential_validation": "deferred_until_authorized_execution_values_unread", "external_approval": "missing", "independent_validation": "not_attested_by_trusted_configuration", "operational_configuration": "unconfigured_or_untrusted", "ready_to_execute": false, "technically_implemented": true}, "required_free_bytes": 201326592, "single_use_revocation_status": "missing", "status": "blocked", "write_probe_performed": false}
```
