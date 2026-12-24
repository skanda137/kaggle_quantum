#!/bin/bash
# v40c: build the value simulator and run it on a DQI file. argv: <kmb> <max shots>
set -euo pipefail
B=~/qcc/build/own_v40/dqi; O=~/qcc/runs/v40
g++ -O3 -march=native -std=c++17 -o $B/v40_dqi_sim /mnt/c/Users/HP/kaggle_quantum/own/dqi/v40_dqi_sim.cpp
s=$(sha256sum $1 | cut -c1-8)
/usr/bin/time -f "%e s %M KB" $B/v40_dqi_sim $1 $B/inputs_8192.bin $B/flags_${s}_$2.bin $2 | tee $O/dqi_sim_${s}_$2.txt
