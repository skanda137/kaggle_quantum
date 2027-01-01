#!/bin/bash
# v46: official chemistry verifier, salt '', on the three new sets' saved dfthcsos dirs; print cost terms and the
# per-loader resource fields the verifier reports.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
ps aux | grep '[v]45_go' || echo "no v45_go process"
for z in z1 z2 z3; do
  D=~/qcc/dl/${z}_20270101; mkdir -p $D/v
  [ -s $D/v/chem_empty.json ] || { R $O/checks/run_verifier.py $K $C/verifiers/dfthcsos/verify.py $D/unz/dfthcsos --salt "" > $D/v/chem_empty.json.tmp && mv $D/v/chem_empty.json.tmp $D/v/chem_empty.json; }
done
cd / && ~/qcc/.venv/bin/python -I -c "
import json, sys
for p in sys.argv[1:]:
    j = json.load(open(p)); r = j['resources']
    print(p.split('/')[-3], j['status'], f\"cost {j['score']:,.2f}\", 'T', j['toffoli_count'], 'Q', j['num_qubits'], 'lam', j['lambda_eff'], 'err', j['metrics']['error_1'], j['metrics']['error_2'])
    print('   resources:', {k: (v if not isinstance(v, (list, dict)) else (v if len(str(v)) < 400 else type(v).__name__ + str(len(v)))) for k, v in r.items()})
" ~/qcc/build/pub_33946/v/chem_empty.json ~/qcc/dl/z1_20270101/v/chem_empty.json ~/qcc/dl/z2_20270101/v/chem_empty.json ~/qcc/dl/z3_20270101/v/chem_empty.json
