#!/bin/bash
# Usage: salt_survey.sh <label> <dqi.kmb> <results.md> <salt>...
# One verifier job at a time. Resumable: skips salts that already have a result line.
# A verifier verdict (PASS, or its own JSON FAIL) is recorded; a crash (no JSON) is
# logged to the .err file only, and the loop stops.
set -uo pipefail
LABEL=$1; KMB=$2; RES=$3; shift 3
C=~/qcc/data/competition
RUNS=~/qcc/runs/dqi_survey; mkdir -p "$RUNS"
FILE_SHA=$(sha256sum "$KMB" | cut -c1-8)
for SALT in "$@"; do
  KEY="| $LABEL | $FILE_SHA | $SALT |"
  if grep -qF "$KEY" "$RES" 2>/dev/null; then echo "skip $SALT"; continue; fi
  OUT="$RUNS/${LABEL}_${FILE_SHA}_${SALT}.json"
  echo "$(date -Is) start $LABEL $SALT"
  T0=$(date +%s)
  ( cd / && ~/qcc/own/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I ~/qcc/own/checks/run_verifier.py \
      "$C/kickmix" "$C/verifiers/dqi/verify_submission_dqi.py" "$KMB" --format kmb --salt "$SALT" --max-workers 1 ) \
      > "$OUT" 2> "$OUT.err"
  RC=$?; MIN=$(( ($(date +%s) - T0) / 60 ))
  if ! LINE=$(~/qcc/.venv/bin/python -I - "$OUT" "$KEY" "$MIN" "$KMB" <<'PY'
import hashlib, json, sys
out, key, mins, kmb = sys.argv[1:]
try:
    d = json.load(open(out))
except Exception:
    sys.exit(1)
if d.get("status") != "PASS":
    print(f"{key} VERIFIER FAIL | | | | | | {mins} | {d.get('error','')[:160]} |"); sys.exit()
fh = hashlib.sha256(open(kmb, "rb").read()).hexdigest()
same = "yes" if d["circuit_sha256"] == fh else "NO"
print(f"{key} {d['value_errors']}+{d['phase_errors']} | {d['toffoli_count']:.3f} | {d['score']:.2f} | "
      f"{d['effective_error_rate']:.3e} | {d['repetition_factor']:.5f} | | {mins} | canonical={same} |")
PY
  ); then
    echo "CRASH on $SALT (rc=$RC, ${MIN} min); see $OUT.err"; tail -5 "$OUT.err"; exit 1
  fi
  echo "$LINE" >> "$RES"; echo "$LINE"
done
