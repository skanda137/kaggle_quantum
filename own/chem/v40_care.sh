#!/bin/bash
# v40 gate step 2/3: reachable patterns and XAG round trip of the 15 loaders of the 33.94 set (be07f825).
set -euo pipefail
N=~/qcc/dl/s7_20261224/unz/dfthcsos/submission.npz; O=~/qcc/runs/v40; mkdir -p $O
sha256sum $N
cd / && ~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/chem/v40_care.py $N ~/qcc/runs/v39/kmx $O/care.json 2>&1 | tee $O/care.log
