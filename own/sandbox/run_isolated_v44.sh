#!/bin/bash
# v44 sandbox (our code). Runs a command with bubblewrap:
#  - every namespace unshared (no network: own net namespace with no interfaces; own pid/ipc/uts/user/cgroup);
#  - the whole filesystem read-only; /mnt (Windows drives, WSL mounts) and /run (WSL interop socket) hidden;
#  - fresh /dev, /proc, empty tmpfs /tmp, /var/tmp, /dev/shm; empty environment;
#  - the only writable place is SANDBOX_DIR, seen inside as /tmp/sb; optional READONLY_DIR seen as /tmp/ro.
# Usage: run_isolated_v44.sh SANDBOX_DIR READONLY_DIR|- command args...   (paths in the command: /tmp/sb/..., /tmp/ro/...)
set -euo pipefail
SB=$(cd "$1" && pwd); RO=$2; shift 2
EXTRA=()
[ "$RO" != "-" ] && EXTRA=(--ro-bind "$(cd "$RO" && pwd)" /tmp/ro)
mkdir -p "$SB/tmp"
exec bwrap --unshare-all --die-with-parent --new-session --clearenv \
  --ro-bind / / --dev /dev --proc /proc \
  --tmpfs /tmp --tmpfs /var/tmp --tmpfs /dev/shm --tmpfs /run --tmpfs /mnt \
  --bind "$SB" /tmp/sb "${EXTRA[@]}" --chdir /tmp/sb \
  --setenv HOME /tmp/sb --setenv PATH /usr/bin:/bin --setenv PYTHONDONTWRITEBYTECODE 1 --setenv TMPDIR /tmp/sb/tmp \
  "$@"
