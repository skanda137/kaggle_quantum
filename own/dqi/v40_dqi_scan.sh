#!/bin/bash
# v40c: build and run the static Toffoli redundancy scan on both DQI candidates (8cc4841a new set, a245d193 hybrid).
set -euo pipefail
B=~/qcc/build/own_v40/dqi; O=~/qcc/runs/v40; mkdir -p $B $O
g++ -O2 -std=c++17 -o $B/v40_dqi_scan /mnt/c/Users/HP/kaggle_quantum/own/dqi/v40_dqi_scan.cpp
for f in ~/qcc/dl/s7_20261224/unz/dqi.kmb ~/qcc/build/hybrid_20261224/files/dqi.kmb; do
  s=$(sha256sum $f | cut -c1-8); echo "== $f $s"
  /usr/bin/time -f "%e s %M KB" $B/v40_dqi_scan $f $B/uncompute_$s.idx | tee $O/dqi_scan_$s.txt
done
