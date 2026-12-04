#!/bin/bash
# Run a command with no network (new user+net namespace) and an empty environment.
# Usage: run_isolated.sh <cmd> [args...]
set -euo pipefail
exec unshare -rn env -i PATH=/usr/bin:/bin HOME=/nonexistent LANG=C.UTF-8 "$@"
