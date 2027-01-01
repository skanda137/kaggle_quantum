#!/bin/bash
# v46: per-loader static Toffoli counts (v39_loader_profile.py, sandboxed) for aeb4a965, be07f825 and the three new sets.
set -euo pipefail
C=~/qcc/data/competition; O=~/qcc/own; W=/mnt/c/Users/HP/kaggle_quantum/own/checks
( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I $W/v39_loader_profile.py $C/kickmix \
    aeb4a965=$HOME/qcc/build/pub_33946/unz/dfthcsos be07f825=$HOME/qcc/dl/s7_20261224/unz/dfthcsos \
    z1=$HOME/qcc/dl/z1_20270101/unz/dfthcsos z2=$HOME/qcc/dl/z2_20270101/unz/dfthcsos z3=$HOME/qcc/dl/z3_20270101/unz/dfthcsos ) \
  | tee ~/qcc/runs/v46_profile.txt
