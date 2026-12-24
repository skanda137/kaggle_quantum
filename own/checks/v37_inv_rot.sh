#!/bin/bash
# v37: probe the hybrid's invsqrt (064a11bf) and run the drop-one test on all 33 rotations, 4 independent workers,
# each appending one line per rotation to its own file as it finishes. Resumable: rotations already in a file are skipped.
set -euo pipefail
C=~/qcc/data/competition; O=/mnt/c/Users/HP/kaggle_quantum/own/checks; V=~/qcc/runs/v37
KMB=~/qcc/build/hybrid_20261224/files/invsqrt.kmb; PR=$V/probe_hybrid.npz; PY=~/qcc/.venv/bin/python
mkdir -p $V
if [ ! -s $PR ]; then
  ( cd / && $PY -I $O/v37_inv_probe.py $C/kickmix $C/verifiers/invsqrt/verify_submission_invsqrt.py $KMB 1 $PR.tmp.npz 064a11bf ) && mv $PR.tmp.npz $PR
fi
( cd / && $PY -I -c "import numpy as np,sys; a=np.load(sys.argv[1]); b=np.load(sys.argv[2]); print('probe vs v36 probe_new: E equal', np.array_equal(a['E'],b['E']), 'V equal', np.array_equal(a['V'],b['V']), 'angles equal', np.array_equal(a['rot_angles'],b['rot_angles']))" $PR ~/qcc/runs/v36/probe_new.npz )
todo() { local f=$1; shift; for k in "$@"; do [ -s "$f" ] && grep -q "^$k	" "$f" && continue; echo -n "$k "; done; }
run_w() { local w=$1; shift; local f=$V/drop_w$w.tsv; local ks; ks=$(todo $f "$@"); [ -z "$ks" ] && return 0
  ( cd / && $PY -I $O/v37_inv_drop.py $PR 064a11bf $f $ks ) > $V/drop_w$w.log 2>&1; }
run_w 0 base 0 4 8 12 16 20 24 28 32 & p0=$!
run_w 1 1 5 9 13 17 21 25 29 & p1=$!
run_w 2 2 6 10 14 18 22 26 30 & p2=$!
run_w 3 3 7 11 15 19 23 27 31 & p3=$!
rc=0; for p in $p0 $p1 $p2 $p3; do wait $p || rc=1; done
cat $V/drop_w*.tsv | grep -v -E '^(#|k	)' | sort -t$'\t' -k1,1V > $V/drop_all.tsv
echo "rows $(wc -l < $V/drop_all.tsv) (expect 34: base + 33)"; exit $rc
