#!/bin/bash
# v36: per-loader swap test. For each k, the new set (s7) with angle_k_k.kmb taken from the apex family (same angle
# words 42f2a3ed); official chemistry verifier, salt ''. Files are copied, never edited.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; B=~/qcc/build/chemmix_20261224
NEW=~/qcc/dl/s7_20261224/unz/dfthcsos; OLD=~/qcc/dl/s6_20261223/unz/dfthcsos
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
mkdir -p $B
for k in $(seq 0 14); do
  d=$B/k$k/dfthcsos; mkdir -p $d; cp $NEW/* $d/; cp $OLD/angle_k_$k.kmb $d/angle_k_$k.kmb
  R $O/checks/run_verifier.py $K $C/verifiers/dfthcsos/verify.py $d --salt "" > $B/k$k.json
  cd / && ~/qcc/.venv/bin/python -I -c "import json,sys;d=json.load(open(sys.argv[1]));r=d['resources'];print(sys.argv[2],d['status'],r['angles_toffoli_per_pass'],r['qubits'],d['lambda_eff'],d['score'])" $B/k$k.json k$k
done
