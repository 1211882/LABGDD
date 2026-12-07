#!/bin/sh
# Administrator-run prerequisite for the existing Ubuntu 24.04 VM only.
# No application installation, trust initialization, keys or provider requests.
set -eu
umask 022
PATH=/usr/sbin:/usr/bin:/sbin:/bin
export PATH
if [ "$(id -u)" != 0 ]; then
    printf '%s\n' 'administrator_required' >&2
    exit 2
fi
if [ "$(uname -s)" != Linux ]; then
    printf '%s\n' 'linux_required' >&2
    exit 2
fi
. /etc/os-release
if [ "$ID" != ubuntu ] || [ "$VERSION_ID" != 24.04 ]; then
    printf '%s\n' 'review_required_for_other_distribution' >&2
    exit 2
fi
prefix=/opt/labgdd/python/3.11.18
for path in /opt /opt/labgdd /opt/labgdd/python "$prefix"; do
    if [ -L "$path" ]; then
        printf '%s\n' 'installation_path_symlink_rejected' >&2
        exit 2
    fi
    if [ -e "$path" ]; then
        if [ "$(stat -c %u "$path")" != 0 ] ||
            [ -n "$(find "$path" -maxdepth 0 -perm /022 -print)" ]; then
            printf '%s\n' 'installation_parent_not_protected' >&2
            exit 2
        fi
    fi
done
if [ -e "$prefix" ]; then
    printf '%s\n' 'existing_installation_preserved_review_before_retry' >&2
    exit 2
fi
# Use configured, signed OS repositories; never add a PPA or replace system Python.
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    build-essential ca-certificates curl xz-utils libssl-dev zlib1g-dev \
    libbz2-dev libreadline-dev libsqlite3-dev libffi-dev liblzma-dev libncursesw5-dev
build_dir=$(mktemp -d /var/tmp/labgdd-python311.XXXXXXXX)
chmod 0700 "$build_dir"
printf 'build_directory=%s\n' "$build_dir"
cd "$build_dir"
curl --fail --show-error --location --proto '=https' --proto-redir '=https' \
    --connect-timeout 15 --max-time 300 --output Python-3.11.18.tar.xz \
    https://www.python.org/ftp/python/3.11.18/Python-3.11.18.tar.xz
printf '%s\n' \
    '9120e0a653868f6e3698d36cdd99e5a58903ec9469e448f21d98f7b16d8fa290  Python-3.11.18.tar.xz' \
    | sha256sum --check --strict -
tar --extract --xz --file Python-3.11.18.tar.xz --no-same-owner
cd Python-3.11.18
./configure --prefix="$prefix" --with-ensurepip=install > ../configure.log 2>&1
make -j2 > ../build.log 2>&1
make altinstall > ../install.log 2>&1
"$prefix/bin/python3.11" -I -B -c \
    'import sys,ssl,sqlite3,ctypes,bz2,lzma,zlib,readline,venv; assert sys.version_info[:3] == (3,11,18); print(sys.version); print(ssl.OPENSSL_VERSION); print("sqlite="+sqlite3.sqlite_version)'
"$prefix/bin/python3.11" -I -B -m pip check
printf '%s\n' 'python311_prerequisite_installed_application_and_trust_not_installed'
# Preserve build logs and source for inspection; no automatic deletion or overwrite.
