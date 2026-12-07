#!/bin/sh
# Read-only guest inventory. No installation, signing, environment dump or provider probe.
set -eu
if [ "$(uname -s)" != Linux ]; then
    printf '%s\n' 'existing_vm_audit_requires_linux_guest'
    exit 2
fi
printf '%s\n' '=== Guest OS (not the VirtualBox configured OS label) ==='
if [ -r /etc/os-release ]; then
    sed -n '/^PRETTY_NAME=/p; /^VERSION_ID=/p; /^ID=/p' /etc/os-release
fi
uname -r
uname -m
printf 'login_uid='; id -u
printf 'login_groups='; id -Gn
printf '%s\n' 'Role independence and administrator authorization require external confirmation.'
printf '%s\n' '=== Existing executables; nothing is installed ==='
for executable in python3.11 ssh sshd sudo findmnt df; do
    if command -v "$executable" >/dev/null 2>&1; then
        command -v "$executable"
    else
        printf 'missing=%s\n' "$executable"
    fi
done
if command -v python3.11 >/dev/null 2>&1; then
    python3.11 -I -B -c 'import sys,sqlite3; print("python="+sys.version.split()[0]); print("sqlite="+sqlite3.sqlite_version)'
fi
if command -v ssh >/dev/null 2>&1; then ssh -V 2>&1; fi
if command -v sudo >/dev/null 2>&1; then
    if sudo -n -l >/dev/null 2>&1; then
        printf '%s\n' 'sudo_policy_query=available; administrator must review exact grants locally'
    else
        printf '%s\n' 'sudo_policy_query=unavailable_or_authentication_required'
    fi
fi
printf '%s\n' '=== Path metadata; no file contents or SQLite databases are read ==='
for path in /opt /var/lib /opt/labgdd/pilot/venv /opt/labgdd/pilot/project/config \
    /opt/labgdd/pilot/project/data /usr/local/libexec/labgdd-pilot-authority \
    /etc/labgdd /etc/labgdd/pilot-release.json /var/lib/labgdd/pilot \
    /var/lib/labgdd/pilot/authority.sqlite; do
    if [ -e "$path" ] || [ -L "$path" ]; then
        stat -c '%n uid=%u gid=%g mode=%a type=%F' -- "$path" || true
    else
        printf 'absent_or_inaccessible=%s\n' "$path"
    fi
done
printf '%s\n' '=== Filesystem and capacity observations, not durability proof ==='
for path in /opt /var/lib; do
    if command -v findmnt >/dev/null 2>&1; then
        findmnt -n -o FSTYPE,TARGET --target "$path" || true
    fi
    df -B1 --output=size,avail,pcent,target -- "$path" || true
done
printf '%s\n' 'No credentials, provider probes, project/state writes or consumption performed.'
# End of guest audit.
