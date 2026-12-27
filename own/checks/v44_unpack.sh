#!/bin/bash
# v44 step 1/2b: unpack the notebook output zip (sha 721ada19) into a new dir, print member shas, run the
# official chemistry verifier on the unchanged saved files (salt ''), baseline.
set -euo pipefail
Z=/mnt/c/Users/Skanda/Downloads/submission.zip; D=~/qcc/dl/s8_20261227; C=~/qcc/data/competition
mkdir -p $D/v
[ -f $D/download.zip ] || cp $Z $D/download.zip
sha256sum $D/download.zip
cd / && ~/qcc/.venv/bin/python -I -c "
import hashlib, sys, zipfile, os
d = sys.argv[1]; z = zipfile.ZipFile(d + '/download.zip')
for m in z.infolist():
    p = os.path.normpath(m.filename); assert not p.startswith(('/', '..')), p
    out = os.path.join(d, 'unz', p)
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True); z.extract(m, d + '/unz')
    h = hashlib.sha256(); f = open(out, 'rb')
    for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
    print(h.hexdigest(), m.file_size, m.filename)
" $D
cd / && ~/qcc/.venv/bin/python -I /mnt/c/Users/Skanda/kaggle_quantum/own/checks/run_verifier.py $C/kickmix $C/verifiers/dfthcsos/verify.py $D/unz/dfthcsos --salt "" > $D/v/chem_empty.json || true
cd / && ~/qcc/.venv/bin/python -I -c "
import json, sys; j = json.load(open(sys.argv[1]))
print(j['status'], j.get('score'), j.get('toffoli_count'), j.get('num_qubits'), j.get('lambda_eff'), j.get('resources', {}).get('angles_toffoli_per_pass'), j.get('metrics', {}).get('error_1'), j.get('metrics', {}).get('error_2'))
" $D/v/chem_empty.json
echo exit=0
