#!/bin/bash
# v46: per-salt summary of the official outputs for zip 1 (Z1) and H, H's identity with the same-bytes runs, the known-input
# replay tallies, and the GM table (v37_gm.py) with Z1's chemistry and invsqrt and each dqi's 5 fixed draws
# (0ace79af = Z1, f49a1192 = H; 8cc4841a for reference).
set -euo pipefail
C=~/qcc/data/competition; DZ=~/qcc/dl/z1_20270101/v; HV=~/qcc/build/h_20270101.v; V=~/qcc/runs/v46
W=/mnt/c/Users/HP/kaggle_quantum/own/checks
cd / && ~/qcc/.venv/bin/python -I -c "
import json, sys
for lab, d in (('z1', sys.argv[1]), ('h', sys.argv[2])):
    for t in ('chem', 'invsqrt', 'dqi'):
        for s in ('empty', 'draw-01', 'draw-02', 'draw-03', 'draw-04'):
            j = json.load(open(f'{d}/{t}_{s}.json'))
            if t == 'chem':
                x = (j['status'], f\"{j['score']:.2f}\", j['toffoli_count'], j['num_qubits'], j['lambda_eff'], j['metrics']['error_1'], j['metrics']['error_2'])
            elif t == 'invsqrt':
                x = (j['status'], f\"{j['score']:.3f}\", j['toffoli_count'], j['num_qubits'], j['verified_shots'], j['worst_error_over_tolerance'], j['circuit_sha256'][:8])
            else:
                x = (j['status'], j['circuit_sha256'][:8], 'Q', j['num_qubits'], 'T', j['toffoli_count'], 'value', j['value_errors'], 'phase', j['phase_errors'], 'score', j['score'])
            print(lab, t, s, *x)
" $DZ $HV
cd / && ~/qcc/.venv/bin/python -I -c "
import json, sys
dz, hv, p = sys.argv[1:4]
for t, ref in (('chem', dz), ('invsqrt', dz), ('dqi', p)):
    for s in ('empty', 'draw-01', 'draw-02', 'draw-03', 'draw-04'):
        a, b = json.load(open(f'{hv}/{t}_{s}.json')), json.load(open(f'{ref}/{t}_{s}.json'))
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print('H', t, s, 'identical to same-bytes run' if not diff else f'DIFFERS in {diff}')
" $DZ $HV $HOME/qcc/build/pub_33946/v
echo "== replay tallies (38 known inputs + own-draw failures)"
cd / && ~/qcc/.venv/bin/python -I $W/v45_tally.py $V/replay_*_on_z1.json
cd / && ~/qcc/.venv/bin/python -I $W/v45_tally.py $V/replay_*_on_h.json
cd / && ~/qcc/.venv/bin/python -I $W/v45_tally.py $(ls $V/replay_*_on_{z1self,hself,s7}.json 2>/dev/null)
echo "== GM"
~/qcc/.venv/bin/python -I $W/v37_gm.py $C/kickmix $C/verifiers/dqi/verify_submission_dqi.py \
  $DZ/chem_empty.json $DZ/invsqrt_empty.json z1=$DZ h=$HV s7=$HOME/qcc/dl/s7_20261224/v
