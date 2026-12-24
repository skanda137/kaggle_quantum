#!/bin/bash
# v41: build and run the exhaustive invsqrt value scan (default file: the be07f825 / hybrid invsqrt 064a11bf).
set -euo pipefail
B=~/qcc/build/own_v41/inv; O=~/qcc/runs/v41; mkdir -p $B $O
f=${1:-$HOME/qcc/build/hybrid_20261224/files/invsqrt.kmb}
g++ -O2 -march=native -std=c++17 -o $B/v41_inv_scan /mnt/c/Users/HP/kaggle_quantum/own/invsqrt/v41_inv_scan.cpp
s=$(sha256sum $f | cut -c1-8); echo "== $f $s"
/usr/bin/time -f "%e s %M KB" $B/v41_inv_scan $f $O/inv_scan_$s.txt ${2:-8} 2>&1 | tee $O/inv_scan_$s.log
