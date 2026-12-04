#!/bin/bash
# Usage: failure_survey.sh <label> <dqi.kmb> <salt>...
# One harness job at a time, isolated; resumable (skips salts with an existing JSON).
set -uo pipefail
LABEL=$1; KMB=$2; shift 2
C=~/qcc/data/competition
OUTD=~/qcc/runs/dqi_fail; mkdir -p "$OUTD"
SHA=$(sha256sum "$KMB" | cut -c1-8)
for SALT in "$@"; do
  OUT="$OUTD/${LABEL}_${SHA}_${SALT}.json"
  [ -s "$OUT" ] && { echo "skip $SALT"; continue; }
  echo "$(date -Is) start $LABEL $SALT"
  ( cd / && ~/qcc/own/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I ~/qcc/own/dqi/failure_patterns.py \
      "$C/kickmix" "$C/verifiers/dqi/verify_submission_dqi.py" "$KMB" "$SALT" "$OUT.tmp" ) 2> "$OUT.err" \
    && mv "$OUT.tmp" "$OUT" || { echo "CRASH $SALT"; tail -5 "$OUT.err"; exit 1; }
done
