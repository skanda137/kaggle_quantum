#!/bin/bash
# v40: export the loader XAGs (own code), then configure, build and run the mockturtle driver inside the sandbox.
set -euo pipefail
MT=~/qcc/dl/mockturtle_20261224/src; B=~/qcc/build/own_v40; S=/mnt/c/Users/HP/kaggle_quantum/own/chem
N=~/qcc/dl/s7_20261224/unz/dfthcsos/submission.npz
SB=~/qcc/own/sandbox/run_isolated.sh
mkdir -p $B/xag $B/mt_src $B/mt_build $B/out
[ "$(git -C $MT rev-parse HEAD)" = a113aa4491ffa6eac8ca99a93d81c365a45358d7 ] || { echo "mockturtle commit mismatch"; exit 1; }
cp $S/v40_mt/CMakeLists.txt $S/v40_mt/v40_mt.cpp $B/mt_src/
[ -s $B/xag/k14.pat ] || ( cd / && ~/qcc/.venv/bin/python -I $S/v40_xag_io.py export $N ~/qcc/runs/v39/kmx $B/xag )
if [ ! -x $B/mt_build/v40_mt ]; then
  $SB /usr/bin/cmake -S $B/mt_src -B $B/mt_build -DMT_SRC=$MT > $B/mt_build/cmake.log 2>&1 || { tail -30 $B/mt_build/cmake.log; exit 1; }
  $SB /usr/bin/make -C $B/mt_build -j8 v40_mt > $B/mt_build/make.log 2>&1 || { grep -m20 -E "error" $B/mt_build/make.log; exit 1; }
fi
ls -la $B/mt_build/v40_mt
