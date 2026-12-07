# Existing VM: single-owner deployment preparation

2026-12-07. Preparation only. ADR 027 is Proposed; ADR 026 is not amended. No commands in
the administrator sections below were executed by this task. Review/authorize them before
use. No production trust, release, ledger initialization, acquisition or publication follows.

## Verified readiness and security gate

Current VM LABGDD: `d81fba48-af26-420b-8fda-45db1a8a54f6`, four CPUs, 10392 MiB RAM,
NAT. Actual guest is Ubuntu 24.04.4 LTS. Rechecked existing interpreter
`/opt/labgdd/python/3.11.18/bin/python3.11`: 3.11.18, SQLite3.45.1, ssl import successful.
System Python remains3.12.3. Application/trust/ledger roots are absent from unprivileged
inspection. Do not reinstall Python. The user confirmed the password has **not** been
rotated since the previous console exposure. Change it locally with `passwd` before
operational deployment; never send it in chat or automation logs. No password data was read.

Read ADR027's assurance matrix. Accepting same ownership is an architecture decision,
not evidence of independent administration. Keep real authority disabled pending that review.

## Staging inventory (public files only)

Prepare an offline Linux x86-64/CPython3.11 wheelhouse using the unchanged runtime lock:

```sh
python3.11 -m pip download --only-binary=:all: --require-hashes \
  -r deploy/historical-pilot/requirements.lock -d reviewed-wheelhouse
```

Run this in a trusted Linux packager environment, not with Windows-native wheel selection.
Transfer to administrator-controlled staging `/root/labgdd-pilot-stage` using a separately
reviewed transfer method. This is an example of a chosen staging path, not an existing path.
Never copy .git, .env, private keys, signed releases, datasets or whole development environments.
Staging must contain exactly the reviewed application wheel, `reviewed-wheelhouse/`, assets
from `deploy/historical-pilot/`, and these seven byte-identical public files in `config/`:

```text
project.toml
ml_historical_protocol.proposed.toml
research_scope.expanded.proposed.toml
ml_acquisition_resources.proposed.toml
research_universe.toml
ml_experiment_preregistration.proposed.toml
ml_acquisition_pilot.proposed.toml
```

Expected wheel SHA256: `12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710`.
Runtime lock SHA256: `c3ede4e14a08225c9fe44cc845a531834002193c17975a968e4812855bd978b3`.
Application source SHA256: `0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c`.
Verify configuration bytes against the exact canonical commit inventory, not merely names.
Root must own staging and its entire parent chain; no group/world writes or symlinks.

## Administrator actions for review: inert installation only

Execute as root from an administrator-controlled terminal, with a clean environment and
reviewed staging. These commands create accounts/files and install packages; they require
separate approval. Stop on any existing target, UID/name conflict, checksum mismatch or
unexpected configuration. Never delete or overwrite existing installations or state to retry.
The proposed account name is `labgdd-pilot`; it is not already assigned or independently held.

```sh
set -eu
umask 022
PATH=/usr/sbin:/usr/bin:/sbin:/bin
export PATH
stage=/root/labgdd-pilot-stage
test "$(id -u)" = 0
test -d "$stage"
for parent in / /opt /opt/labgdd /opt/labgdd/python /usr /usr/local \
  /usr/local/libexec /etc /etc/sudoers.d /var /var/lib /var/lib/labgdd; do
  test ! -L "$parent"
  if [ -e "$parent" ]; then
    test -d "$parent"
    test "$(stat -c %u "$parent")" = 0
    test -z "$(find "$parent" -maxdepth 0 -perm /022 -print)"
  fi
done
test ! -e /opt/labgdd/pilot && test ! -L /opt/labgdd/pilot
test ! -e /etc/labgdd && test ! -L /etc/labgdd
test ! -e /var/lib/labgdd/pilot && test ! -L /var/lib/labgdd/pilot
test ! -e /etc/sudoers.d/labgdd-pilot && test ! -L /etc/sudoers.d/labgdd-pilot
test ! -e /usr/local/libexec/labgdd-pilot-authority
test ! -L /usr/local/libexec/labgdd-pilot-authority
if getent passwd labgdd-pilot >/dev/null || getent group labgdd-pilot >/dev/null; then
  echo 'Account already exists: review rather than reuse automatically' >&2
  exit 2
fi
printf '%s\n' \
  '12e58357cfb38ab2bae08332aae51e03199ac59a3816d040f0b0c1c395223710  labgdd_v2-0.4.0-py3-none-any.whl' \
  'c3ede4e14a08225c9fe44cc845a531834002193c17975a968e4812855bd978b3  assets/requirements.lock' \
  | (cd "$stage" && sha256sum --check --strict -)
groupadd labgdd-pilot
useradd --gid labgdd-pilot --no-create-home --home-dir /nonexistent \
  --shell /usr/sbin/nologin labgdd-pilot
install -d -o root -g root -m 0755 /opt/labgdd/pilot/project/config
/opt/labgdd/python/3.11.18/bin/python3.11 -I -m venv --copies /opt/labgdd/pilot/venv
/opt/labgdd/pilot/venv/bin/python -I -m pip install --no-index --no-compile \
  --find-links="$stage/reviewed-wheelhouse" --require-hashes -r "$stage/assets/requirements.lock"
/opt/labgdd/pilot/venv/bin/python -I -m pip install --no-index --no-deps --no-compile \
  "$stage/labgdd_v2-0.4.0-py3-none-any.whl"
/opt/labgdd/pilot/venv/bin/python -I -m pip check
for name in project.toml ml_historical_protocol.proposed.toml \
  research_scope.expanded.proposed.toml ml_acquisition_resources.proposed.toml \
  research_universe.toml ml_experiment_preregistration.proposed.toml \
  ml_acquisition_pilot.proposed.toml; do
  install -o root -g root -m 0644 "$stage/config/$name" /opt/labgdd/pilot/project/config/
  cmp "$stage/config/$name" "/opt/labgdd/pilot/project/config/$name"
done
install -d -o root -g root -m 0755 /usr/local/libexec /etc/labgdd/releases
install -d -o root -g root -m 0700 /var/lib/labgdd/pilot
install -d -o labgdd-pilot -g labgdd-pilot -m 0700 /opt/labgdd/pilot/project/data
install -o root -g root -m 0755 "$stage/assets/labgdd-pilot-authority" /usr/local/libexec/
install -o root -g root -m 0644 "$stage/assets/verify_installation.py" /opt/labgdd/pilot/
install -o root -g root -m 0644 "$stage/assets/pilot-release.json.template" /etc/labgdd/pilot-release.json
install -o root -g root -m 0644 "$stage/assets/allowed-signers.template" /etc/labgdd/allowed-signers
```

Account is password-locked/non-login, with no administrative supplementary groups. Root can
launch offline checks as it; do not delegate `runuser` or a shell to the acquisition account.
Empty 0700 state directory is not an initialized ledger. UID0/unattested/comment-only trust
templates deliberately deny execution. Do not initialize a real SQLite ledger in this step.

Review and install only the existing narrowly scoped helper rule:

```sh
sed 's/__OPERATOR_NAME__/labgdd-pilot/g' "$stage/assets/sudoers.template" > "$stage/sudoers.rendered"
chmod 0440 "$stage/sudoers.rendered"
visudo -cf "$stage/sudoers.rendered"
install -o root -g root -m 0440 "$stage/sudoers.rendered" /etc/sudoers.d/labgdd-pilot
visudo -c
id labgdd-pilot
sudo -l -U labgdd-pilot
```

Inspect exact grants locally: only helper verify/consume, no raw Python/shell/revoke/-E,
no alternate sudo or docker/lxd/disk/libvirt administrative access. Do not publish host policy
contents indiscriminately. Verify every protected ancestor before use; `install -d` is not a
substitute for a parent-chain/ACL/mount review. No scheduler, service or automatic startup.

## Offline acceptance on the actual VM after authorized installation

```sh
runuser -u labgdd-pilot -- /opt/labgdd/pilot/venv/bin/python -I \
  /opt/labgdd/pilot/verify_installation.py --project /opt/labgdd/pilot/project --expect-unconfigured
operator_uid=$(id -u labgdd-pilot)
set +e
runuser -u labgdd-pilot -- /opt/labgdd/pilot/venv/bin/python -I -m labgdd.runners.acquisition_preflight \
  --config /opt/labgdd/pilot/project/config/project.toml \
  --output-root /opt/labgdd/pilot/project/data/historical_pilots --operator "uid:$operator_uid"
status=$?
set -e
test "$status" = 2
test ! -e /var/lib/labgdd/pilot/authority.sqlite
```

Verifier must report source/pins/ownership verified, trust unconfigured and execution/
publication false. Inspect preflight JSON for blocked stages, all approval decisions and
unchanged scope, not just exit2 (invalid configuration also returns2). No UUID/output/provider
request may appear. Do not set real credential variables or load .env. Record ACLs/mounts,
non-root denied writes and output ownership. Test synthetic consumption/replay/persistence
only in an isolated fixture, never by placing dummy trust at production /etc/labgdd paths.
Actual-VM process-restart and storage checks remain required after deployment; container
replacement tests do not establish this VM's durability, and no VM reboot is authorized here.

## Remaining release gates

Confirm local password rotation, explicitly review ADR027 and approve inert administrator
actions. Perform actual-VM installation/permission/preflight tests. Separately decide real
trust/ledger/signing custody under the approved assurance label, all twelve operational
approvals, account entitlement/research/cost decisions and exact acquisition permission.
No real key generation, signed release or authority activation is authorized by this runbook.
