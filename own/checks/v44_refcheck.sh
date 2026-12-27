#!/bin/bash
# v44 step 0: official chemistry verifier on the competition sample submission; must reproduce REF chem 3355599588.3155375.
set -euo pipefail
C=~/qcc/data/competition; O=~/qcc/runs/v44; mkdir -p $O
cd / && ~/qcc/.venv/bin/python -I /mnt/c/Users/Skanda/kaggle_quantum/own/checks/run_verifier.py $C/kickmix $C/verifiers/dfthcsos/verify.py $C/sample_submission/dfthcsos --salt "" > $O/sample_chem.json || true
~/qcc/.venv/bin/python -I -c "
import json,sys; j=json.load(open(sys.argv[1])); print(j['status'], repr(j.get('score')), j.get('toffoli_count'), j.get('num_qubits'))
print('REF match:', j.get('score') == 3355599588.3155375)" $O/sample_chem.json
