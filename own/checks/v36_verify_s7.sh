#!/bin/bash
# v36: official verifiers on the 33.94 download (be07f825), 5 fixed salts, all three tasks.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; D=~/qcc/dl/s7_20261224
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
mkdir -p $D/v
run() { local out=$1; shift; if [ -s "$out" ]; then echo "skip $out"; return; fi; R "$@" > "$out.tmp" && mv "$out.tmp" "$out"; }
for s in "" draw-01 draw-02 draw-03 draw-04; do
  n=${s:-empty}
  echo "$(date -Is) salt=$n chem";    run $D/v/chem_$n.json $O/checks/run_verifier.py $K $C/verifiers/dfthcsos/verify.py $D/unz/dfthcsos --salt "$s"
  echo "$(date -Is) salt=$n invsqrt"; run $D/v/invsqrt_$n.json $O/checks/run_verifier.py $K $C/verifiers/invsqrt/verify_submission_invsqrt.py $D/unz/invsqrt.kmb --format kmb --salt "$s"
done
for s in "" draw-01 draw-02 draw-03 draw-04; do
  n=${s:-empty}
  echo "$(date -Is) salt=$n dqi";     run $D/v/dqi_$n.json $O/checks/run_verifier.py $K $C/verifiers/dqi/verify_submission_dqi.py $D/unz/dqi.kmb --format kmb --salt "$s" --max-workers 1
done
echo "$(date -Is) done"
