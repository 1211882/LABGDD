# LABGDD V2 — Single-Owner VM Security Review and Deployment Preparation

Date: 2026-12-07. VERIFIED denotes executed inspection/tests; REPORTED denotes user statements;
PROPOSED never means accepted or authorized. Password rotation is REPORTED **not performed**.

## 1. Executive Summary

Status: Completed for assessment and preparation; actual VM application deployment remains
pending. A single-owner academic deployment is feasible under an explicitly reduced threat
model, assuming a cooperative owner and excluding malicious administrator/hypervisor control.
Prepared ADR027 as Proposed, without altering accepted ADR026 or application behavior.
Prepared exact inert-installation and offline acceptance commands; no administrator actions
were applied. Existing Python was verified, not reinstalled. Real acquisition remains blocked.

## 2. Repository and Git State

Canonical repository C:\Users\Deus\Documents\LABGDD, main, initially clean at
`d88bdd5878a001358f66b830a53336914a4f1acc`. Origin:
https://github.com/1211882/LABGDD.git. Only four bounded documentation files are intended.
Reviewed documentation commit `d41de3b20b6bd3193f3110158376acf9d8333b3b`,
`docs(deploy): propose single-owner academic threat model`, contains exactly the four files
listed below. Normal push `d88bdd58..d41de3b2` succeeded after fetch/ancestry validation;
HEAD, origin/main and remote refs/heads/main matched and the tree was clean. This handoff's
delivery receipt is a separately validated documentation-only commit; its own SHA cannot
be embedded, so the final response records the final HEAD/remote identity and status.
No unrelated changes, tags, history rewrite, financial registry updates or LABGDD_NEW changes.

## 3. Initial State and Dependencies

Read AGENTS, accepted ADR026, existing-VM/deployment/release runbooks and latest console
handoff. Inherited source-bound wheel, ten-package runtime lock, fixed helper, restricted
sudoers, disabled public trust templates and installation verifier. User confirms the same
person administers Windows/VirtualBox and will acquire. User explicitly reports the exposed
VM password has not been changed; no password/hash/shadow data was requested or inspected.

## 4. Implementation Details

Added Proposed `docs/decisions/027-single-owner-academic-deployment.md` and the executable
command recipe in `docs/operations/HISTORICAL_PILOT_SINGLE_OWNER_PREPARATION.md`. The latter
is documentation, not an automatically executed installer. It provides staging inventory,
checksum and path guards, locked non-login labgdd-pilot account creation, root-owned copied
venv/wheel/dependencies/config/helper, restricted sudoers, private persistent state directory,
operator-owned output and disabled trust templates. Real ledger initialization is omitted
deliberately. Existing installations/state must not be overwritten. Added a pointer from
existing-VM operations documentation; historical evidence is preserved.

## 5. Architecture and Data Flow

Existing VM only; no new VM, service, production container, network rule or architecture layer.
Root-protected application/config/helper → authenticated non-root UID → restricted helper →
protected durable ledger remains the proposed deployment mechanism. Exact-scope signed
authorization, expiry/revocation, reservation/consume-before-effects and fail-closed recovery
are retained. The human owner can bypass administrator-controlled mechanisms; no independent
administration or signing custody is claimed. Profile `single-owner-academic-v1` is descriptive
proposal metadata, not a runtime switch or activation flag.

## 6. Scientific and Mathematical Contracts

No financial formulas, measurement2.0.0, H={5,15,30,60}, RV=sqrt(sum(r²)), missingness,
UTC/XNYS semantics, declared 30-symbol/six-sector cohort, acquisition inventory or ML
governance changed. Pilot remains AAPL/MSFT on2026-09-15 and2026-10-30, IEX/1Min/raw,
two logical requests/1560 nominal slots and existing limits. No acquisition, training,
holdout access, Sector output or publication occurred. Historical membership/PIT limitations
and all twelve operational approvals remain unresolved by this deployment review.

## 7. Data Contracts and Provenance

Reverified source SHA256 `0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c`
and reviewed wheel SHA256 `12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710`.
Unchanged runtime lock identity is
`c3ede4e14a08225c9fe44cc845a531834002193c17975a968e4812855bd978b3`.
No frozen data/registry/schema/config changes. Future staging must include exactly the seven
public acquisition_production._CONFIGS files, pinned wheel and hash-locked Linux wheelhouse;
never .env, private keys, signed releases, datasets or entire environments. Configuration
bytes require exact committed inventory comparison, not filename matching alone.

## 8. Files Changed

- `docs/decisions/027-single-owner-academic-deployment.md`: Proposed reduced threat model.
- `docs/operations/HISTORICAL_PILOT_SINGLE_OWNER_PREPARATION.md`: complete administrator
  command recipe, effects, staging requirements, guards and actual-VM acceptance checks.
- `docs/operations/HISTORICAL_PILOT_EXISTING_VM.md`: explicit proposal/readiness pointer.
- `docs/handoffs/TASK_SINGLE_OWNER_VM_REVIEW_HANDOFF.md`: this self-contained record.

No application/test/deployment script changed. Temporary console screenshots and isolated
fixture artifacts are outside Git. Disposable fixture containers and task-owned volumes
were removed; the pre-existing test image was reused without rebuilding it.

## 9. Validation Evidence

VM: `VBoxManage list runningvms`, `showvminfo`, inspected console `hostnamectl`, and a
read-only Python subprocess using `/opt/labgdd/python/3.11.18/bin/python3.11 -I -B -c ...`.
Verified Python3.11.18, SQLite3.45.1, ssl import and unchanged system Python3.12.3.
Unprivileged inspection found no application/trust/ledger roots. No root commands or
password prompts were issued; interpreter session closed and terminal cleared afterward.

Linux tests, reused image with `--network none`, canonical source mounted read-only and
PYTHONDONTWRITEBYTECODE=1/PYTHONPATH=/review/src:
`python -m pytest -q -p no:cacheprovider --basetemp=/tmp/labgdd-single-owner-tests
tests/unit/test_pilot_deployment_assets.py tests/integration/test_pilot_release.py`:
**26 passed in276.12s, zero skips**. Includes dummy signatures, invalid/expired/revoked/
replayed grants, authenticated UID, disk state, competing/interrupted processes and preflight.

Existing `scripts/probe_pilot_deployment.py consume` then `restart` passed in two separate
network-disabled disposable containers, with three shared temporary trust/state/output
volumes, root setup and actual unprivileged helper calls. Protected installed wheel verifier,
dependency pins/ownership, unconfigured/missing-state denial, denied protected writes,
restricted sudo, single-use and retained state/replay denial passed. These are isolated
Linux fixture results, not installation or restart proof for the actual Ubuntu VM.

Four runbook sh blocks passed Linux `/bin/sh -n` using UTF8/LF stdin; administrator commands
were parsed only. Initial fixture setup mistakes (PowerShell array concatenation; global
Python instead of protected installed venv) failed before substantive checks and were
corrected. An initial shell-check pipe translated LF to CRLF; byte stdin fixed the check.
No application code was changed to accommodate these harness errors.

Full scientific suite, new build, broad Ruff/mypy and actual-VM application/permission/
preflight/restart tests were not run: application/scientific behavior is unchanged and VM
installation awaits approval. Fast Linux-only CI was not modified.
`python scripts/check_repository.py --staged`:312 index files passed;
`python scripts/check_repository.py`:312 candidate files passed. `git diff --check` and
`git diff --cached --check` passed. Exact four-file staged inventory, all17 handoff sections,
Proposed ADR027 and byte-unchanged accepted ADR026 were verified. Fetch/ancestry check matched
origin/main before delivery. No science/config/CI/source paths changed.
GitHub API queries for documentation commit d41de3b2 returned zero matching workflow runs
at inspection; no new hosted-CI success is claimed. The fast Linux-only workflow is unchanged.

## 10. Quantitative Results

Current VM LABGDD UUID `d81fba48-af26-420b-8fda-45db1a8a54f6`, four CPUs,10392MiB configured
RAM, NAT, actual Ubuntu24.04.4 LTS. Python prerequisite remains installed. Zero VM administrator
changes, real credentials accessed, Alpaca requests, acquired records or financial publications.
One dummy consumed UUID `6ed4f54c-5583-40cf-bf1b-d89463918a14`; replacement-process probe
retained the output marker and consumed claim with unchanged ledger checksum and denied replay.
All three successful-run fixture volumes and three earlier failed-setup volumes were removed;
the initial invalid-name attempt created no volume. No fixture trust was installed on the VM.

## 11. Architecture Decisions

ADR026 remains Accepted and unchanged. ADR027 is Proposed, requiring explicit acceptance
before changing deployment assumptions. Same-owner signatures could later attest owner
intent, not independent review. A future deployment review record must state role overlap
and exclusions; do not forge an independent source-review reference. If existing metadata
cannot represent that honestly, seek a separately reviewed compatibility change before use.
Rejected: separate-UID-as-independent-person claims, removed signatures/ledger, local hashes
as independent truth, relaxed root permissions and new production infrastructure.

## 12. Security and Governance

Accidental edits: reduced by permissions, fingerprints and exclusive identities. Non-root
process compromise: protected files/ledger resist direct mutation with narrow sudo, subject
to kernel/sudo correctness. Credentials: remain absent here; a credential-bearing worker,
same-UID peer or root may read them. An untrusted worker can directly call Alpaca/exfiltrate
credentials, bypass application budgets or alter its writable outputs. This helper is not
a network sandbox. Auditability supports reproducibility under cooperative custody, not
administrator-resistant history. Malicious root/VM owner can replace code/keys, change time
or roll back state; no independent custody, WORM or non-repudiation guarantee is made.
No real key, approval, ledger or publication activated. Password rotation remains outstanding.

## 13. Problems and Limitations

Actual-VM application/runtime dependencies/operator/helper/storage/trust are not installed.
Container persistence does not establish VM reboot, fsync, hardware or snapshot safety.
Current root/Python prerequisite checks do not constitute a complete OS security audit.
ADR027 acceptance and local password rotation are operational prerequisites. Retaining one
owner excludes malicious administrator protection; no configuration flag can restore it.

## 14. Current Project State

Assessment and exact installation preparation are complete and validated offline. Actual VM
has the verified Python prerequisite only. Existing release code and frozen scientific
evidence remain unchanged. Production authority remains disabled; no execution/publication
permission is inferred from this task, fixture success or the new Proposed ADR.

## 15. Recommended Next Step

Review ADR027 and rotate the VM password locally, then approve the bounded inert installation
recipe. Its four shell blocks specify account/venv/pins/config/data/state/helper/sudoers
creation and read-only verifier/preflight checks. Key acceptance commands are:

```sh
runuser -u labgdd-pilot -- /opt/labgdd/pilot/venv/bin/python -I \
  /opt/labgdd/pilot/verify_installation.py --project /opt/labgdd/pilot/project --expect-unconfigured
```

Then run `labgdd.runners.acquisition_preflight` with the exact installed config, persistent
output and actual positive operator UID; require blocked JSON and exit2, absent real ledger,
no UUID/provider/output creation. Exit2 alone also covers invalid input and is insufficient.
No real keys/trust/ledger initialization or acquisition belongs in this next inert step.

## 16. Decisions Requiring Approval

Explicitly accept/reject ADR027's reduced guarantees; authorize root staging/account/app/
permission changes after password rotation. Later real trust/ledger/signing assumptions,
all twelve operational decisions and exact acquisition permission require separate review.
Do not silently amend ADR026 or interpret this task's request as acceptance of Proposed ADR027.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main; read AGENTS, ADR026/Proposed027 and the single-owner/existing-VM/
release/deployment runbooks. Re-discover VM UUID before access. Reuse Python3.11.18 and known
wheel/source hashes; do not rebuild/reinstall blindly. No real secrets in stdin/CLI/logs,
no dummy fixtures in production trust paths, no overwrite/reset of existing state, no
automatic approval or acquisition. Clearly separate actual-VM checks, container fixtures
and user-reported password status. Preserve LABGDD_NEW, fast Linux-only CI, frozen data,
acquisition inventory, formulas and ML governance. Do not start another milestone.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED
