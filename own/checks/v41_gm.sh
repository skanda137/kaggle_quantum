#!/bin/bash
# v41 step 3: per-salt summary of the 33.94667 download's official outputs and the GM table (v37_gm.py) vs 8cc4841a, a245d193.
set -euo pipefail
C=~/qcc/data/competition; D=~/qcc/build/pub_33946/v
cd / && ~/qcc/.venv/bin/python -I -c "
import json, sys
d, old = sys.argv[1], sys.argv[2]
for t in ('chem', 'invsqrt', 'dqi'):
    for s in ('empty', 'draw-01', 'draw-02', 'draw-03', 'draw-04'):
        j = json.load(open(f'{d}/{t}_{s}.json'))
        o = json.load(open(f'{old}/{t}_{s}.json'))
        if t == 'chem':
            x = (j['status'], j['score'], j['toffoli_count'], j['num_qubits'], j['lambda_eff'], j['resources']['angles_toffoli_per_pass'], j['metrics']['error_1'], j['metrics']['error_2'])
            print(t, s, *x, 'be07f825 score', o['score'])
        elif t == 'invsqrt':
            print(t, s, j['status'], j['score'], j['toffoli_count'], j['worst_error_over_tolerance'], 'same as be07f825:', j['score'] == o['score'] and j['toffoli_count'] == o['toffoli_count'])
        else:
            print(t, s, j['status'], j['circuit_sha256'][:8], 'Q', j['num_qubits'], 'T', j['toffoli_count'], 'max', j['max_toffoli_count'], 'value', j['value_errors'], 'phase', j['phase_errors'], 'score', j['score'])
" $D ~/qcc/dl/s7_20261224/v
~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/checks/v37_gm.py $C/kickmix $C/verifiers/dqi/verify_submission_dqi.py \
  $D/chem_empty.json $D/invsqrt_empty.json new=$D s7=$HOME/qcc/dl/s7_20261224/v a245=$HOME/qcc/dl/s5_20261223/v
