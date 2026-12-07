# Historical pilot: deployment to the existing VirtualBox VM

Date: 2026-12-07. User-selected target: the existing Oracle VirtualBox VM. No new VM,
container production environment, replacement OS or additional infrastructure is authorized.
This document supersedes the earlier *proposal* to select a dedicated Debian VM/host;
accepted ADR 026 and its trust boundary are unchanged. Reuse deploy/historical-pilot assets.

## 1. Verified local discovery and access blocker

Canonical repository was clean on main at 22cf25d284759968cb3449882be769db7628948e;
fetched origin/main matched. Origin is https://github.com/1211882/LABGDD.git.
Windows OpenSSH is available. Neither the user .ssh/config nor the system ssh_config
exists; project documentation contains preparation examples, not an actual SSH endpoint.
No .env, private SSH key or production Alpaca credential was read.

The user identified Oracle VirtualBox. Read-only VBoxManage 7.2.22r175245 commands found
exactly one registered/running VM:

| Property | Verified host-side metadata |
| --- | --- |
| Name | LABGDD |
| UUID | 4ddd033b-6c86-4252-a942-d2ad52485203 |
| State | running; no power/state change requested |
| Resources | 1 vCPU, 2048 MiB configured RAM; guest free memory/space unknown |
| Network | NIC1 NAT, cable connected; NIC2/NIC3 absent; zero NAT forwarding rules |
| Configured OS label | Ubuntu 24.10 (Oracular Oriole), 64-bit; **not proof of actual guest OS** |
| Guest metadata | Specific OS product/release and interface 0/1/2 IPv4 guest properties returned No value set |
| Host custody | VM configuration owned by current Windows account; its relationship to the future acquisition operator is unconfirmed |

No discovered endpoint, login username or independently verified host key was available.
No SSH connection was attempted: guessing a guest IP, default login, SSH port or accepted
host key would not identify the approved target safely. Zero forwarding rules does not prove
all possible network paths impossible; no approved reachable path was established here.
The user will configure and provide access. No second VM or Docker production path is used.

## 2. User console checks on that existing VM

Open the console of the registered LABGDD VM. Run the provided
`deploy/historical-pilot/inspect_existing_vm.sh` there as the actual login user, or inspect
and run its commands manually. It reports OS, Python 3.11/SQLite, SSH/sudo availability,
current UID/groups, selected path ownership and filesystem/capacity metadata. It does not
install software, open the ledger, dump environment variables or contact Alpaca.
absent_or_inaccessible is intentionally not an assertion that a private path is absent.

Also obtain locally (do not publish passwords/private keys):

```text
cat /etc/os-release
id -u
id -Gn
systemctl is-active ssh
sudo ss -lntp
sudo ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

The last command reads a **public** host key and prints its fingerprint, not a private key.
If the SSH service/public key is absent, an authorized administrator must decide how to
configure access on this VM. Do not generate keys or install/start services automatically.
Provide the actual SSH login username, listening port, reachable endpoint and independently
confirmed host-key fingerprint. Do not provide private keys or passwords in chat/Git.

## 3. Existing NAT access, only if the user chooses it

If NAT remains the chosen network, the user may authorize/configure a localhost-only SSH
forward on the existing running VM. Replace both ports with actually chosen/verified values;
the following is an **unexecuted example**, not an existing rule:

```text
VBoxManage controlvm 4ddd033b-6c86-4252-a942-d2ad52485203 natpf1 "labgdd-ssh,tcp,127.0.0.1,<chosen-unused-host-port>,,<actual-guest-ssh-port>"
```

Do not delete/replace existing rules, add a bridged/host-only adapter or expose SSH on all
host interfaces automatically. The user may supply another verified existing access path
instead. After forwarding is explicitly configured, localhost:<actual-host-port> is the
endpoint; it is not assumed to be configured today.

Render `deploy/historical-pilot/ssh_config.template` into local **untracked** connection
configuration. Replace hostname, port, account and known-hosts-file placeholders only after
verification. Populate the referenced known-hosts file using the independently verified VM
public host key. ssh-keyscan alone is not independent authentication. Keep StrictHostKeyChecking
enabled, no agent forwarding, proxies, local commands or automatic host-key acceptance.
If collecting a key from the verified endpoint, compare its fingerprint with the independent
console result before adding it to the local known-hosts file; never trust the scan alone.
The template contains no real endpoint or credential. Use an existing approved SSH agent/key;
do not upload or copy private keys into the repository. BatchMode fails rather than prompting
or exposing an interactive password in an automation log.

Once the target and key are verified, the bounded first SSH action is read-only guest
inspection, e.g. `ssh -F <local-config> labgdd-existing-vm 'uname -s'`. Do not provision merely
because a login succeeds. Review login role, exact sudo grants and administrator authorization.

## 4. Guest suitability and independent custody gate

Actual distribution/version, maintained Python 3.11, OpenSSH/sudo, persistent local filesystem,
space/memory, existing packages/users and selected path ownership remain **UNVERIFIED**.
The configured Ubuntu 24.10 label must not be interpreted as tested Debian12 or as a current
support/patch assertion. Do not assume its default Python is3.11, add a third-party package
repository or reimage/upgrade the guest automatically. The administrator must select an
approved Python 3.11 installation compatible with the **actual** OS and maintenance policy.
Missing compatibility/support requires a documented decision, not a replacement VM.

Confirm who controls Windows, VirtualBox/VM storage/snapshots and guest root, and who will
operate acquisition. Separate Linux UIDs do not establish independent people/custody when
the acquisition operator can replace the disk, boot another image, reset root or roll back
the ledger. Independence cannot be established from the available metadata. If the operator
retains those controls, report the limitation; do not claim ADR 026's production boundary
secure or silently relax the requirement. No live host-control changes were made.

Only future authorized HTTPS443 to data.alpaca.markets is needed by existing acquisition
transport; actual egress/DNS/TLS availability and provider/account rights are not tested here.
No Alpaca request, DNS or TLS entitlement probe is authorized by this deployment task.

## 5. Installation sequence after access and administrator authorization

Reuse HISTORICAL_PILOT_LINUX_DEPLOYMENT.md sections3–6 and existing assets; adapt only the
approved OS/Python prerequisite procedure to the verified existing guest. Do not create
another runtime elsewhere. In order:

1. Establish actual independent administrator/operator/signer roles and custody. Record the
   authorized provisioning scope; guest sudo capability alone is not human authorization.
2. Verify sufficient backing capacity, persistent local storage, ownership, locking/fsync
   assumptions and restart behavior on this VM. Separate private root ledger custody from
   operator-owned capture output. Do not use a Windows shared 0777 folder for privileged code
   or the ledger. Do not run VM snapshot rollback as an authority recovery mechanism.
3. Transfer reviewed wheel, ten-package hash-locked wheelhouse, assets and exact seven
   public `_CONFIGS` files to administrator-controlled staging, excluding .env/data/keys.
4. Install a new root-owned copied-interpreter Python 3.11 venv at /opt/labgdd/pilot/venv.
   Install requirements.lock with --no-index/--require-hashes and the reviewed wheel with
   --no-index/--no-deps. Do not use an editable/untrusted existing installation.
5. Verify wheel SHA256 and installed source, root-owned interpreter/import/dependency paths,
   then run pip check and the existing read-only verifier as actual unprivileged operator.
6. Create the dedicated non-admin operator and persistent project/data directory; protect
   project/config, fixed helper, public templates and narrowly rendered sudoers. Use visudo.
   No arbitrary shell/Python/revoke/environment-preservation delegation.
7. Leave UID 0/unattested/comment-only trust templates disabled. Initializing production
   trust/ledger or real approval material requires an explicit separately reviewed scope;
   do not auto-initialize a ledger during startup, reset an existing instance or invent
   an issuer, public key or independent source-review attestation.
8. Once installed, run existing read-only preflight with the actual UID. Without external
   approval it must remain blocked. Signed synthetic fixtures may be tested only in an
   isolated approved test location, never by adding fixture trust to the production root.

No steps above were applied to the guest: access/roles/administrator authorization were
not supplied. No production signing key, real release, consumption, acquisition, financial
registry, training or holdout activity is part of provisioning.
Existing guest applications, ledgers and data are unknown. If found, preserve and inspect
them before any authorized installation; do not overwrite/reset a deployment or clean/migrate
legacy datasets merely to make the new setup fit.

## 6. Exact reviewed identities and unchanged pilot

Source SHA256: `0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c`.
Wheel: labgdd_v2-0.4.0-py3-none-any.whl, SHA256
`12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710`.
Runtime lock: `c3ede4e14a08225c9fe44cc845a531834002193c17975a968e4812855bd978b3`.
Proposed package: `f5fe546a39ebdf54f48db68ace1485711d98a23f124b6afe74ef0d6cf41c0cbe`.
Pilot remains AAPL/MSFT on 2026-09-15 and 2026-10-30, XNYS 13:30–20:00UTC/inclusive
19:59:59.999999, IEX/1Min/raw/asof-session-date/10000/asc, two requests/1,560 nominal slots,
max 10 pages/30 attempts/1,200s/32MiB received/128MiB writes. No source or scientific contract
changed. Current VM installation/configuration identities are unknown until guest access.

## 7. Current outcome and remaining user tasks

**VM discovered; deployment BLOCKED by missing verified SSH access and role/custody evidence.**
The existing VM is running, but suitability, installation, ownership, trust and persistent
storage security have not been verified inside it. User tasks: collect console audit and
public fingerprint, configure/provide one verified access path and login, identify actual
administrator/operator/host control and authorize the bounded provisioning scope. Subsequent
provider/research/cost decisions and exact acquisition permission remain separate. No
additional infrastructure, authenticated market request or pilot execution is performed.
