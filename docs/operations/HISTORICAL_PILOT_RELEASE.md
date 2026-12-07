# Historical pilot release: operator runbook

Status: architecture/offline implementation only. No production trust is installed, no
real release is signed, and no market request is authorized by this document. Windows can
plan and report preflight; this release's privileged execution boundary requires Linux.

## 1. Review the exact release, outside the application

Use the final committed source and regenerated
`docs/research/MILESTONE_18_PILOT_APPROVAL_PACKAGE.proposed.json`. A source change invalidates
earlier approval. The proposal is not an authorization. The independently responsible
reviewer must inspect `acquisition_production._prepare(ExecutionIntent(...))`'s entire binding
on the intended host: source, seven configuration hashes, pilot/parent/request identities,
calendar, limits, absolute output root and OS operator `uid:<positive UID>`.

Only AAPL/MSFT, 2026-09-15 and 2026-10-30, regular XNYS 13:30-20:00 UTC, inclusive provider
end 19:59:59.999999 UTC, session-date asof, IEX/1Min/raw/10000/asc are proposed. Two logical
requests, 1,560 nominal symbol-minute slots; maximum 10 pages, 30 HTTP attempts, 1,200 seconds,
32 MiB admitted response bodies, 128 MiB cumulative writes, 16 MiB per response, 64 KiB
diagnostic reserve and 64 MiB free-space margin. No Sep14 reacquisition or November holdout.
Missing bars remain missing. Body/write quotas are not total network/filesystem allocation.
The 1,200-second budget governs the shared capture engine, not total planning/approval/
credential-initialization wall time. Helper calls have separate timeouts and grants expire;
this is not an end-to-end hard wall-clock service guarantee.

Resolve **all twelve** `acquisition_pilot.REQUIREMENTS`, with independent evidence references:
exact inventory; provider entitlement/licensing; cost exposure; runtime ceilings; research
use; unverified membership status; output location; immutable policy; availability
limitations; correction/reacquisition; responsible operator; explicit execution permission.
Do not treat a checklist/hash, passing tests or this runbook as human approval.

Verify in the actual Alpaca account, without assuming public documentation proves rights:
US historical stock-bars API access; IEX entitlement; both sessions/symbols being available;
subscription/rate limits; academic/research retention/use/distribution rights; fees and
restrictions. Record an explicit cost ceiling and stop policy. Public docs describe
[stock-bars pagination and inclusive bounds](https://docs.alpaca.markets/us/reference/stockbars),
[general subscriptions](https://docs.alpaca.markets/us/docs/about-market-data-api) and
[IEX versus consolidated data](https://docs.alpaca.markets/us/docs/market-data-faq).
They do not establish this account's entitlements, complete minutes or correction finality.

## 2. Administrator provisions the separate trust boundary

This is a future authorized administrator operation, **not performed by this task**.
Use a reviewed root-owned Python installation, package and dependencies in an environment
the acquisition UID cannot alter. Install `/usr/local/libexec/labgdd-pilot-authority` as a
root-owned executable wrapper invoking that interpreter with `-I -m
labgdd.runners.pilot_authority`. Its entire interpreter/import/dependency path must be
independently protected; do not run a privileged helper from an executor-writable checkout,
editable installation or user-writable virtual environment. Pin and inspect the deployed
wheel/source against the reviewed source fingerprint. Protect OS accounts, clock and sudo.

Provision root-owned, non-symlink public verification assets and parents, with no group/world
write permission: `/etc/labgdd/pilot-release.json`, an allowed-signers file and release
directory. The acquisition process must run as an unprivileged positive UID, never root.
Install OpenSSH `ssh-keygen` at `/usr/bin/ssh-keygen` and sudo at `/usr/bin/sudo` from trusted
OS packages. No Python cryptography dependency or signing API is introduced.

Protected configuration has exactly these keys (values below are placeholders):

```json
{"schema_version":"ml-pilot-trust-v1","issuer":"independent-reviewer","operator_uid":10001,"source_sha256":"FINAL_REVIEWED_SOURCE_SHA256","ledger_instance":"UNIQUE_ADMIN_LEDGER_ID","allowed_signers":"/etc/labgdd/allowed-signers","release_root":"/etc/labgdd/releases","ledger":"/var/lib/labgdd/pilot/authority.sqlite","review_reference":"INDEPENDENT_VALIDATION_REFERENCE"}
```

Create the private root-owned ledger directory with mode 0700 on reliable local storage.
As administrator, explicitly initialize the ledger **once** using
`pilot_release.initialize_ledger(Path(...), ledger_instance)`; it refuses an existing file.
The resulting file is mode 0600. Verify/consume/preflight never create or repair missing
state. Backups must not permit rollback of live consumption state. Do not copy a fresh
ledger over an old one or reuse a lost instance. SQLite is an embedded local file, not a
database service. Its FULL synchronous rollback-journal transactions depend on working
filesystem locking/fsync and hardware; network filesystems and administrative rollback
are outside this tested guarantee.

Configure and validate a narrow sudoers rule for the acquisition UID allowing only the
fixed helper's `verify *` and `consume *` commands as root, noninteractive. Require
`env_reset`, NOSETENV, trusted fixed executable/interpreter paths; do not delegate `revoke`,
shells, Python itself, arbitrary environment assignment or config paths. Review with
`visudo -c`. Sudo supplies the authenticated original `SUDO_UID`; caller operator strings
cannot authenticate. Root configuration may attest source review, never fabricate it.

## 3. Independent reviewer signs only after approvals

The signer controls a key outside the application. Do not generate or store a production
private key in this repository. Provision only its public key into the protected
allowed-signers file using principal equal to `issuer` and
`namespaces="labgdd-historical-pilot-v1"`. The choice uses documented
[OpenSSH detached signature verification](https://man.openbsd.org/ssh-keygen.1).

Construct the exact canonical JSON (`sector_policy._canonical(payload) + "\n"`, UTF-8)
with keys: `schema_version=ml-pilot-signed-release-v1`, unique public `reference`, `issuer`,
`operator=uid:<UID>`, UTC `issued_at`/`expires_at` (positive lifetime <=1h), `approvals`
(the exact ordered twelve REQUIREMENTS), independent `review_reference`, full `_prepare`
`binding`, and `binding_sha256=sector_execution._digest(binding)`. No credential belongs
in the binding. Independently inspect the actual bytes and destination before signing.

Outside the application, the reviewer uses:

```text
ssh-keygen -Y sign -f <independently-controlled-key> -n labgdd-historical-pilot-v1 <reference>.json
```

Administrator installs only reviewed `<reference>.json` and `<reference>.json.sig` under
the protected release directory. Never place private keys or real signed releases in Git.
No arbitrary local JSON/CLI flag/environment variable can choose another trust root.

## 4. Read-only preflight and separately authorized execution

From the reviewed deployment with ingestion dependencies:

```text
python -m labgdd.runners.acquisition_preflight --config config/project.toml --operator uid:<UID> --approval-reference <reference>
```

Preflight verifies without consuming, creating UUIDs/directories or opening provider
transport. It iterates only credential environment **names**, never values or `.env`.
Exit 2/status blocked is intentional: readiness and credential validity are not inferred
from code/tests/signatures. Reported source-review attestation, configuration and external
approval are separate stages. A signed checklist attests the reviewer's decisions, not
an independently measured provider entitlement. Capacity/os.access is not a write test
or proof of output ownership. Administrator must verify intended local output ownership,
free space, durable writes and exact path separately, without changing scope.

Only after separate explicit acquisition authorization, provision secrets into the
execution process environment by the existing convention; never copy them to the helper,
Git or reports. `Credentials.from_environment` reads values only after fresh signature,
scope, operator, revocation and durable consumption checks. The reviewed public interface
is `acquisition_pilot.execute_production(ExecutionIntent(...))`; no new activation CLI is
provided. Do not call it as part of this review. A failed credential loader burns the grant.

## 5. Consumption, revocation and recovery

The root helper verifies signature/current UTC/operator/source and reads the private
ledger. `BEGIN IMMEDIATE` serializes consumption. First FULL commit durably reserves the
reference with no UUID; second transaction rechecks signature/revocation, assigns UUID4
and commits consumption before replying. Concurrent callers cannot both consume.
Verification of a consumed grant requires its exact assigned UUID and signed-byte digest.
Use reliable local filesystems; see [SQLite atomic commit](https://www.sqlite.org/atomiccommit.html).

Administrator can call the helper's `revoke <reference>` directly as root, without a
delegated SUDO_UID. The execution UID is not allowed this operation. Revocation is checked
before effects, every dispatch and completion/inspection; it cannot retract bytes already
received. Bounds/timeouts are cooperative, not hard process termination guarantees.

Any interruption/timeout/unknown reply is ambiguous. Stop; administrator inspects and
revokes the old reference. A durable reserved or consumed reference is never reused. If
the helper died before any durable reservation, the absence of a row cannot prove that a
call never happened; policy still requires revocation and a separately signed new release.
Missing/corrupt/wrong-instance state blocks. Do not reset state, automatically retry the
old grant, resume destructively, overwrite captures or infer success from a directory.
Recovery requires independent resolution, new reference and new execution UUID.

Inspect preserved raw bodies/Bronze/companion manifests and checksums independently.
Failed inspection returns failure while retaining immutable capture. Complete capture is
pending evidence, not publication approval. All strict PIT flags remain false: retrieval
now does not prove original historical availability. No automatic Silver/Gold registry,
Sector publication, ML training or holdout use follows. Stop for review after the pilot.
