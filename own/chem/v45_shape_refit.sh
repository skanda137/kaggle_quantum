#!/bin/bash
# v45: run the shape refits one after another (one heavy job). Each skips if its RESULT line exists.
set -euo pipefail
NPZ=~/qcc/build/pub_33946/unz/dfthcsos/submission.npz
echo "0fd9ad9c $(sha256sum $NPZ | cut -c1-8)"
O=~/qcc/runs/v45; mkdir -p $O
V=~/qcc/data/competition/verifiers; K=~/qcc/data/competition/kickmix
cd /
for spec in "1 45 7" "2 45 7" "3 46 7" "4 46 7" "0 45 6" "0 46 6"; do
  set -- $spec; P=$O/refit_k$1_C$2_b$3
  grep -q RESULT $P.log 2>/dev/null && continue
  ~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/chem/v45_shape_refit.py $V $K $NPZ $O/rank.npz $1 $2 $3 ${ITERS:-1500} $P >> $P.log 2>&1
done
grep -h RESULT $O/refit_*.log
