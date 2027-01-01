#!/bin/bash
set -euo pipefail
D=~/qcc/dl/opensalt_20261227; mkdir -p $D/src
[ -f $D/opensalt-vqcc.ipynb ] || cp /mnt/c/Users/Skanda/Downloads/opensalt-vqcc.ipynb $D/
cd / && ~/qcc/.venv/bin/python -I /mnt/c/Users/Skanda/kaggle_quantum/own/checks/v44_extract.py $D/opensalt-vqcc.ipynb $D/src 13 25
