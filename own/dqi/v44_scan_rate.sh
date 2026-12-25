#!/bin/bash
set -euo pipefail
K=~/qcc/build/pub_33946/unz/dqi.kmb
echo "f49a11922191ac96babec2aff5e42f61efa242c877b688cd8ce1cdfeb6e23170  $K" | sha256sum -c
B=~/qcc/build/own_v44/dqi; O=~/qcc/runs/v44; mkdir -p $B $O
g++ -O3 -march=native -std=c++17 -o $B/v44_dqi_rate /mnt/c/Users/HP/kaggle_quantum/own/dqi/v44_dqi_rate.cpp
$B/v44_dqi_rate $K ~/qcc/build/own_v40/dqi/inputs_8192.bin $O/flags_typ_rate.bin 8192 $O/execs_typ.bin 2>/dev/null | tee $O/rate.txt
cd / && ~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/dqi/v44_scan_rate.py $K $O/execs_typ.bin 8192 124919070 16299960 | tee -a $O/rate.txt
