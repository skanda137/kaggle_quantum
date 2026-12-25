#!/bin/bash
set -euo pipefail
NPZ=~/qcc/build/pub_33946/unz/dfthcsos/submission.npz
O=~/qcc/runs/v44
cd / && ~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/chem/v44_word_price.py ~/qcc/data/competition/verifiers ~/qcc/data/competition/kickmix $NPZ $O/c44_contrib.npz.ckpt.npz $O/word_price.txt
