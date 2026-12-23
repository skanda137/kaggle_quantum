#!/bin/bash
# v35: official invsqrt verifier on the 33.83 download (only invsqrt.kmb differs from the 33.82 set), 5 fixed salts.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; D=~/qcc/dl/s6_20261223
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
mkdir -p $D/v
for s in "" draw-01 draw-02 draw-03 draw-04; do
  n=${s:-empty}
  echo "$(date -Is) salt=$n invsqrt"
  R $O/checks/run_verifier.py $K $C/verifiers/invsqrt/verify_submission_invsqrt.py $D/unz/invsqrt.kmb --format kmb --salt "$s" > $D/v/invsqrt_$n.json
done
cd / && ~/qcc/.venv/bin/python -I -c "
import json,sys
for n in ['empty','draw-01','draw-02','draw-03','draw-04']:
    d=json.load(open(sys.argv[1]+'/invsqrt_'+n+'.json')); print(n, d['status'], round(d['score'],3), d['toffoli_count'], d['t_count'], d['rotation_count'], d['worst_error_over_tolerance'], d['circuit_sha256'][:16])
" $D/v
