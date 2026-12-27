#!/bin/bash
# v44 step 2a-c: OpenSalt chem_compiler (Apache-2.0, third-party) at J = 5..10 on the 721ada19 chemistry family,
# only inside run_isolated_v44.sh. Read-only inputs in RO, outputs in SB/J<J>/ + SB/J<J>.json (skips finished J).
set -euo pipefail
RO=~/qcc/runs/v44/ro; SB=~/qcc/runs/v44/sb; mkdir -p $RO $SB
if [ ! -f $RO/.ready ]; then
  rm -rf $RO/*; cp -r ~/qcc/dl/opensalt_20261227/src $RO/src
  mkdir -p $RO/data/competition; cp -r ~/qcc/data/competition/kickmix ~/qcc/data/competition/verifiers $RO/data/competition/
  cp -r ~/qcc/dl/s8_20261227/unz/dfthcsos $RO/family; cp /mnt/c/Users/Skanda/kaggle_quantum/own/checks/v44_ccrun.py $RO/
  touch $RO/.ready
fi
PY=/home/skanda/qcc/.venv/bin/python
for J in ${JS:-5 6 7 8 9 10}; do
  [ -f $SB/J$J.json ] && { echo "J$J done already"; continue; }
  echo "J$J start $(date +%T)"
  bash /mnt/c/Users/Skanda/kaggle_quantum/own/sandbox/run_isolated_v44.sh $SB $RO \
    /usr/bin/env VQCC_COMP=/tmp/ro/data/competition $PY -I /tmp/ro/v44_ccrun.py /tmp/ro/src \
    compile /tmp/ro/family /tmp/sb/J$J --J $J --workers 6 --budget ${BUDGET:-20} > $SB/J$J.part 2> $SB/J$J.err || echo "J$J rc=$?"
  mv $SB/J$J.part $SB/J$J.json; echo "J$J end $(date +%T)"
done
echo exit=0
