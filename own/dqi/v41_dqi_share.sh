#!/bin/bash
# v41: build and run the whole-file product-sharing search on a DQI file (default: be07f825's dqi 8cc4841a).
set -euo pipefail
B=~/qcc/build/own_v41/dqi; O=~/qcc/runs/v41; mkdir -p $B $O
f=${1:-$HOME/qcc/dl/s7_20261224/unz/dqi.kmb}
g++ -O2 -std=c++17 -o $B/v41_dqi_share /mnt/c/Users/HP/kaggle_quantum/own/dqi/v41_dqi_share.cpp
s=$(sha256sum $f | cut -c1-8); echo "== $f $s"
/usr/bin/time -f "%e s %M KB" $B/v41_dqi_share $f $O/share_pairs_$s.txt ${2:-5000000} 2>&1 | tee $O/share_$s.log
