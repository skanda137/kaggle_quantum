#!/bin/bash
# Advisor brief v45: per-salt summary of the official outputs for V22 and H, and the GM table (v37_gm.py) with V22's
# chemistry and invsqrt and each dqi's 5 fixed draws (V22's dqi, H's f49a1192, and for reference 8cc4841a).
# Also checks that H's outputs equal, field for field, the outputs for the same bytes and salt: chem and invsqrt
# vs V22's runs, dqi vs the v41 runs of the aeb4a965 set.
set -euo pipefail
C=~/qcc/data/competition; D22=~/qcc/dl/v22_20261231/v; HV=~/qcc/build/h_20261231.v
cd / && ~/qcc/.venv/bin/python -I -c "
import json, sys
for lab, d in (('v22', sys.argv[1]), ('h', sys.argv[2])):
    for t in ('chem', 'invsqrt', 'dqi'):
        for s in ('empty', 'draw-01', 'draw-02', 'draw-03', 'draw-04'):
            j = json.load(open(f'{d}/{t}_{s}.json'))
            if t == 'chem':
                x = (j['status'], f\"{j['score']:.2f}\", j['toffoli_count'], j['num_qubits'], j['lambda_eff'], j['resources']['angles_toffoli_per_pass'], j['metrics']['error_1'], j['metrics']['error_2'])
            elif t == 'invsqrt':
                x = (j['status'], f\"{j['score']:.3f}\", j['toffoli_count'], j['num_qubits'], j['verified_shots'], j['worst_error_over_tolerance'], j['circuit_sha256'][:8])
            else:
                x = (j['status'], j['circuit_sha256'][:8], 'Q', j['num_qubits'], 'T', j['toffoli_count'], 'value', j['value_errors'], 'phase', j['phase_errors'], 'score', j['score'])
            print(lab, t, s, *x)
" $D22 $HV
cd / && ~/qcc/.venv/bin/python -I -c "
import json, sys
d22, hv, p = sys.argv[1:4]
for t, ref in (('chem', d22), ('invsqrt', d22), ('dqi', p)):
    for s in ('empty', 'draw-01', 'draw-02', 'draw-03', 'draw-04'):
        a, b = json.load(open(f'{hv}/{t}_{s}.json')), json.load(open(f'{ref}/{t}_{s}.json'))
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print('H', t, s, 'identical to same-bytes run' if not diff else f'DIFFERS in {diff}')
" $D22 $HV $HOME/qcc/build/pub_33946/v
~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/checks/v37_gm.py $C/kickmix $C/verifiers/dqi/verify_submission_dqi.py \
  $D22/chem_empty.json $D22/invsqrt_empty.json v22=$D22 h=$HV s7=$HOME/qcc/dl/s7_20261224/v
