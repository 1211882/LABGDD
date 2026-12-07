# LABGDD V2 — Existing VM Console and Python Prerequisite Handoff

Date: 2026-12-07. VERIFIED means directly inspected/executed in this task; REPORTED means
the user's statement. No market-data execution or production trust is activated.

## 1. Executive Summary

Status: Partial. Direct PC-to-VirtualBox console access and the Python prerequisite are
completed; production deployment remains blocked by administrator/operator role overlap.
The actual guest is Ubuntu 24.04.4 LTS. User-authorized CPython 3.11.18 was built from
checksum-verified official source and installed separately from system Python. The user
confirmed that the current administrator will also perform acquisitions, which does not
meet accepted ADR 026's independent-custody boundary. No scientific contract changed.

## 2. Repository and Git State

Canonical repository: C:\Users\Deus\Documents\LABGDD, main. This console follow-up started
clean at `91af37d37bc2ea3aaba821fcfd4bbd347dedbf9c`; origin fetch/push is
https://github.com/1211882/LABGDD.git. Fetch confirmed matching origin/main. The original
deployment request's `22cf25d284759968cb3449882be769db7628948e` was followed by the already
documented existing-VM discovery commits; application source remains unchanged.
Implementation commit `47df265cf6cc2ba1657b24baa8fbacb8d7274daf`,
`feat(deploy): prepare Python on existing VirtualBox VM`, contains exactly the four files
listed below. After fetch/ancestry validation, normal push `91af37d3..47df265c` succeeded;
HEAD, origin/main and `git ls-remote` matched and the tree was clean at that checkpoint.
This delivery receipt is a separately validated documentation-only commit; its own SHA
cannot be embedded here, so the final response records the final HEAD/remote SHA and status.
No tags, unrelated changes, history rewriting or LABGDD_NEW modifications.

## 3. Initial State and Dependencies

Read canonical AGENTS, accepted ADR 026, HISTORICAL_PILOT_RELEASE.md, Linux/existing-VM
operations documents and deployment preparation/discovery handoffs. Existing protected
helper, hash-locked runtime, wheel and disabled trust templates remain the implementation.
Host tooling: VirtualBox 7.2.22r175245, Windows OpenSSH, Git Bash and existing Python 3.11.9
validation environment. Earlier container tests are inherited evidence, not guest tests.
The earlier VM UUID no longer resolved; re-discovery identified one current running LABGDD
VM, UUID `d81fba48-af26-420b-8fda-45db1a8a54f6`, four CPUs, 10392 MiB configured memory.

## 4. Implementation Details

Added `deploy/historical-pilot/install_python311.sh`, an administrator-only Ubuntu 24.04
prerequisite installer. It fixes PATH/umask, rejects unsafe parent ownership/modes/symlinks
and existing target installation, uses configured signed OS repositories for compiler/library
dependencies, and downloads official Python source over HTTPS. SHA256 is checked before
extraction/build. `make altinstall` targets `/opt/labgdd/python/3.11.18`; system Python is
preserved. Private build logs/source are retained; failed partial targets are never removed
or overwritten automatically. Script SHA256 executed:
`b3be2754248179b12faaa8e2873ca2791bfd5334af6f2b12a797c2042167a45c`.
The user authenticated locally; the checked script ran once through sudo with a clean
environment. No application, operator account, SSH service, trust or ledger was installed.

## 5. Architecture and Data Flow

Use the existing VM only. Host-side VBoxManage console screenshots and keyboard input
enabled read-only guest inspection and the authorized prerequisite installation without an
SSH endpoint. No VM power, network, clipboard-sharing or host-key configuration changed.
Future application deployment must reuse the root-owned copied-interpreter venv, reviewed
wheel, fixed sudo helper and protected trust/SQLite design. Do not equate root-owned files
with independent administration when the acquisition operator also controls root/hypervisor.

## 6. Scientific and Mathematical Contracts

No financial formulas, schemas, eligibility, missingness, measurement 2.0.0, H={5,15,30,60},
RV=sqrt(sum(r²)), UTC/XNYS semantics or declared 30-symbol/six-sector cohort changed.
The proposed historical pilot remains AAPL/MSFT on 2026-09-15 and 2026-10-30, IEX/1Min/raw,
two logical requests and 1560 nominal slots, with existing request/resource limits. It was
not executed. Historical membership and provider-finality limitations remain unchanged.

## 7. Data Contracts and Provenance

Reverified unchanged application source SHA256:
`0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c`.
Reviewed wheel SHA256: `12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710`.
Runtime lock: `c3ede4e14a08225c9fe44cc845a531834002193c17975a968e4812855bd978b3`.
Proposed package: `f5fe546a39ebdf54f48db68ace1485711d98a23f124b6afe74ef0d6cf41c0cbe`.
These are content identities, not execution grants. No datasets/manifests/registries changed.
Official Python 3.11.18 XZ SHA256:
`9120e0a653868f6e3698d36cdd99e5a58903ec9469e448f21d98f7b16d8fa290`;
source: https://www.python.org/downloads/release/python-31118/.

## 8. Files Changed

- Added `deploy/historical-pilot/install_python311.sh`: bounded prerequisite installation.
- Updated `docs/operations/HISTORICAL_PILOT_EXISTING_VM.md`: current UUID/guest facts,
  installation evidence and custody blocker; earlier observations retained as historical.
- Updated `docs/operations/HISTORICAL_PILOT_LINUX_DEPLOYMENT.md`: actual Ubuntu guest and
  separate Python installer reference; prior Debian fixture is not the deployed OS.
- Added this `docs/handoffs/TASK_HISTORICAL_PILOT_VM_CONSOLE_ACCESS_HANDOFF.md`.

Temporary screenshots, guest build directories/logs and installed interpreter are runtime
artifacts outside Git. No credentials, .env, datasets, environments or build products staged.

## 9. Validation Evidence

Passed host checks: `python -m pytest -q -p no:cacheprovider
tests/unit/test_pilot_deployment_assets.py`: 3 passed in 1.43s; Git Bash `bash -n
deploy/historical-pilot/install_python311.sh`; non-admin script execution: expected exit 2,
administrator_required. `python scripts/check_repository.py --staged` passed 309 index
files; `python scripts/check_repository.py` passed 309 candidate files. `git diff --check`
and `git diff --cached --check` passed. Exact four-file staged inventory, installer bytes
matching the executed SHA256, LF, executable mode100755 and all17 handoff sections passed.

Executed guest checks: `hostnamectl`, `id`, `which python3 python3.11 ssh sshd sudo`, `df`,
`lsblk`, `ip address`, `systemctl status ssh`, `apt-cache policy python3.11`, selected lstat,
`findmnt -n -o FSTYPE,SOURCE,TARGET /`, `sudo -n true` and local `sudo -v`.
Initial Python3.11 lookup failed and ssh.service was absent; these were actual prerequisites,
not evidence of an application defect. The installer returned 0; official archive checksum,
required imports ssl/sqlite3/ctypes/bz2/lzma/zlib/readline/venv and installed `pip check` passed.
An independent prefix metadata scan found zero unsafe entries. System Python stayed 3.12.3.
After cached authentication invalidation, `sudo -n true` returned1, as intended.

Console keyboard layout initially distorted punctuation; cancelled before execution.
Later diagnostics had SyntaxError/invalid-hex failures from input transport; paced chunks
and Unicode punctuation entry corrected diagnostics without rerunning installation.
An old temporary state JSON required PowerShell's encoding-aware reader, not a deployment fix.
Full scientific tests, new application build/install, Spark/container tests, complete OS
vulnerability audit, actual-VM application verifier, authority fixtures, restart/durability
tests and operational application preflight were not executed. No application source changed.
Fast Linux-only CI was preserved. Implementation run47897379107, Ubuntu `checks` job
146903501682, initially in_progress, subsequently completed with conclusion success, verified
through the GitHub API for the exact implementation SHA:
https://github.com/1211882/LABGDD/actions/runs/47897379107.
The handoff-only delivery receipt is excluded by the unchanged workflow's paths-ignore.

## 10. Quantitative Results

Guest Ubuntu 24.04.4 LTS, Linux 7.0.0-44-generic, x86-64; vboxuser UID/GID1000 with sudo.
Installed CPython3.11.18/GCC13.3.0, OpenSSL3.0.13, SQLite3.45.1. Prefix scan:10528 entries,
zero non-root or non-symlink group/world-write violations; direct user write access false.
Root storage:ext4,/dev/sda2; after installation 26238750720 bytes total,
17793310720 available,29% used. Guest NAT address10.0.2.15/24 is not a verified host SSH
endpoint. No forwarding rule or SSH server configured. Zero Alpaca requests/acquired records.

## 11. Architecture Decisions

ADR026 remains Accepted for architecture/offline integration. The official source build
avoids adding a third-party Python repository or replacing system Python; Python documentation
recommends altinstall: https://docs.python.org/3.11/using/unix.html#building-python.
No new VM, Docker production environment, service, signing system or weakened trust model.
Same-person administration/acquisition is a reported limitation, not an accepted exception.

## 12. Security and Governance

No Alpaca credentials/.env/private SSH keys were read, printed, loaded or committed. The
administrator entered authentication only in the VM. Extra input after the prompt returned
became visible in Python; values were not repeated or saved in repository files. Its local
temporary screenshot was deleted and bare numeric history entries removed from the active
interpreter. This cannot revoke exposure: rotate that VM password locally before production.
Cached sudo authentication was invalidated after installation with `sudo -k`; a subsequent
captured `sudo -n true` returned1. The Python session was closed and terminal cleared.
Root file ownership provides
direct filesystem restrictions only; the same person's administrator access can bypass them.
No production key, approval, ledger instance, grant consumption or publication was created.

## 13. Problems and Limitations

Blocking: the user will administer and acquire, violating independent custody. A second UID
alone does not solve host/root/snapshot control. Password rotation remains a security action.
Application venv/wheel/helper, dedicated restricted operator, protected trust/ledger and
output directory are not provisioned. Persistent ext4 capacity is observed, not a restart,
fsync/locking, backup or hostile-admin rollback guarantee. OS package patch status and human
custody require separate review. Console automation can lose/reorder input; hash-check all
future transferred installation bytes and verify actual results before proceeding.

## 14. Current Project State

Existing ingestion/authority code and offline evidence remain unchanged. VM console access
and the separate Python prerequisite are verified. No installed LABGDD runtime or production
authorization capability is claimed on this VM. Real acquisition, financial publication,
model training and holdout activity remain unexecuted and unauthorized by this task.

## 15. Recommended Next Step

Resolve administration/operator custody on the existing VM and rotate the VM password.
Then authorize a named restricted account/storage provisioning scope and deploy the reviewed
wheel/runtime using the existing runbook. Acceptance requires actual installation ownership,
unconfigured denial/preflight and isolated persistence/single-use checks. Do not initialize
real trust/approval material or execute acquisition as part of prerequisite setup.

## 16. Decisions Requiring Approval

Independent custody assignment is unresolved. Retaining one unrestricted person requires
explicit architecture/security review of a different threat model; do not silently waive
ADR026. Production signing/trust/ledger provisioning and exact acquisition permission remain
separate authorizations. No new environment is proposed.

## 17. Next-Agent Continuation Instructions

Use canonical LABGDD/main and read AGENTS, ADR026, HISTORICAL_PILOT_EXISTING_VM.md,
HISTORICAL_PILOT_LINUX_DEPLOYMENT.md and HISTORICAL_PILOT_RELEASE.md. Re-discover the current
UUID before console access; never use retired4ddd033b-6c86-4252-a942-d2ad52485203 blindly.
Reuse `/opt/labgdd/python/3.11.18/bin/python3.11`; do not rerun installer against its existing
target or delete build evidence. Record role overlap honestly; preserve fixed source/config
identities and fail-closed production behavior. Do not modify LABGDD_NEW, CI scope, financial
contracts or frozen publications. No real credentials/keys/approvals, acquisition, ML,
holdout access or automatic milestone progression. Stop on custody/validation conflicts.

**Review status:** BLOCKED

**Next phase:** NOT STARTED
