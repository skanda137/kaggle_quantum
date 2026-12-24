#!/bin/bash
# v40 step 4: run the mockturtle driver (sandboxed) per loader, then check every stage on the care set (own checker).
# Resumable: a loader with a finished log is skipped. argv: loader indices.
set -euo pipefail
B=~/qcc/build/own_v40; S=/mnt/c/Users/HP/kaggle_quantum/own/chem
N=~/qcc/dl/s7_20261224/unz/dfthcsos/submission.npz; SB=~/qcc/own/sandbox/run_isolated.sh
for k in "$@"; do
  L=$B/out/k$k.log
  if [ ! -s $L.done ]; then
    echo "$(date -Is) k$k start"
    ( /usr/bin/time -v timeout 3600 $SB $B/mt_build/v40_mt $B/xag/k$k.xag $B/xag/k$k.pat $B/out/k$k ) > $L 2> $L.time || { echo "k$k driver failed rc=$?"; tail -5 $L.time; }
    cp $L $L.done
  fi
  cat $L; grep -E "Elapsed|Maximum resident" $L.time || true
  ( cd / && ~/qcc/.venv/bin/python -I $S/v40_xag_io.py check $N $k $B/out/k$k.s*.net ) || echo "k$k CHECK FAILED"
done
