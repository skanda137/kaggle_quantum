#!/bin/bash
# v40b: 2 -> 1 AND merge search, resumable per loader. argv: loader indices.
set -euo pipefail
N=~/qcc/dl/s7_20261224/unz/dfthcsos/submission.npz; O=~/qcc/runs/v40; mkdir -p $O
cd / && ~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/chem/v40_merge.py $N ~/qcc/build/own_v40/xag $O/merge.jsonl "$@" 2>&1 | tee -a $O/merge.log
