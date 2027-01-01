#!/bin/bash
# v46: own DQI probes on the new public dqi 0ace79af (run after the v46 verifier job; one heavy job at a time):
# whole-file product sharing (v41), static redundant-CCX scan (v40), Toffoli block layout vs f49a1192 (v42).
set -euo pipefail
Z=~/qcc/dl/z1_20270101/unz/dqi.kmb; F49=~/qcc/build/pub_33946/unz/dqi.kmb; W=/mnt/c/Users/HP/kaggle_quantum/own/dqi
V=~/qcc/runs/v46; B=~/qcc/build/own_v40/dqi; mkdir -p $V $B
s=$(sha256sum $Z | cut -c1-8); [ "$s" = 0ace79af ] || { echo "SHA MISMATCH $s"; exit 1; }
echo "$(date -Is) product sharing"; [ -s ~/qcc/runs/v41/share_$s.log ] || bash $W/v41_dqi_share.sh $Z 200000000
echo "$(date -Is) redundant-CCX scan"
[ -x $B/v40_dqi_scan ] || g++ -O2 -std=c++17 -o $B/v40_dqi_scan $W/v40_dqi_scan.cpp
[ -s $V/dqi_scan_$s.txt ] || /usr/bin/time -f "%e s %M KB" $B/v40_dqi_scan $Z $B/uncompute_$s.idx 2>&1 | tee $V/dqi_scan_$s.txt
echo "$(date -Is) Toffoli layout"
fs=$(sha256sum $F49 | cut -d' ' -f1); zs=$(sha256sum $Z | cut -d' ' -f1)
for p in "$Z:$zs:z" "$F49:$fs:f49"; do
  IFS=: read -r f h l <<< "$p"
  [ -s $V/prof_${l}_100000.txt ] || ( cd / && ~/qcc/.venv/bin/python -I $W/v42_tof_profile.py $f $h 100000 $V/prof_${l}_100000.txt )
done
head -40 $V/prof_z_100000.txt; echo ...; head -40 $V/prof_f49_100000.txt
echo "$(date -Is) done"
