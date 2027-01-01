#!/bin/bash
# v46: phase-error probe (v37_inv_probe.py) of the new invsqrt c821176a, compared with the v37 probe of 064a11bf.
# If E (phase error per x), V (rotation bits per x) and the angles are equal, the v37 drop-one results carry over.
set -euo pipefail
C=~/qcc/data/competition; O=/mnt/c/Users/HP/kaggle_quantum/own/checks; V=~/qcc/runs/v46; PY=~/qcc/.venv/bin/python
KMB=~/qcc/dl/z1_20270101/unz/invsqrt.kmb; PR=$V/probe_c821176a.npz
if [ ! -s $PR ]; then
  ( cd / && ~/qcc/own/sandbox/run_isolated.sh $PY -I $O/v37_inv_probe.py $C/kickmix $C/verifiers/invsqrt/verify_submission_invsqrt.py $KMB 1 $PR.tmp.npz c821176a ) | tail -3
  mv $PR.tmp.npz $PR
fi
( cd / && $PY -I -c "
import numpy as np, sys
a, b = np.load(sys.argv[1]), np.load(sys.argv[2])
print('E equal', np.array_equal(a['E'], b['E']), '| V equal', np.array_equal(a['V'], b['V']), '| angles equal', np.array_equal(a['rot_angles'], b['rot_angles']), '| tol equal', np.array_equal(a['tol'], b['tol']))
for n, p in (('new', a), ('old', b)):
    m = p['tol'].astype(np.int64) - np.abs(p['E']); print(n, 'min margin', m.min(), 'worst err/tol', (np.abs(p['E']) / p['tol']).max())
" $PR ~/qcc/runs/v37/probe_hybrid.npz )
