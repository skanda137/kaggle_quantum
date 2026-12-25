#!/bin/bash
set -euo pipefail
NPZ=~/qcc/build/pub_33946/unz/dfthcsos/submission.npz
echo "0fd9ad9c  $(sha256sum $NPZ | cut -c1-8)"
O=~/qcc/runs/v44; mkdir -p $O
cd / && ~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/chem/v44_c44_probe.py ~/qcc/data/competition/verifiers ~/qcc/data/competition/kickmix $NPZ $1 $2 $O/c44_$1.npz 2>&1 | tee -a $O/c44_$1.log
