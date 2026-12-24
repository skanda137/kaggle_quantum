#!/bin/bash
# v42: value-simulate DQI f49a1192 on typical inputs and on forced weights; per-gate flags per input set.
set -euo pipefail
K=~/qcc/build/pub_33946/unz/dqi.kmb
echo "f49a11922191ac96babec2aff5e42f61efa242c877b688cd8ce1cdfeb6e23170  $K" | sha256sum -c
B=~/qcc/build/own_v40/dqi; O=~/qcc/runs/v42; mkdir -p $O
VER=~/qcc/data/competition/verifiers/dqi/verify_submission_dqi.py; KM=~/qcc/data/competition/kickmix
cd /
for w in 16 17 18 19 20 21; do
  [ -f $O/in_w$w.bin ] || ~/qcc/.venv/bin/python -I /mnt/c/Users/HP/kaggle_quantum/own/dqi/v42_inputs.py $VER $KM 1024 $((42000+w)) $w $O/in_w$w.bin
done
for s in typ w16 w17 w18 w19 w20 w21; do
  in=$O/in_$s.bin; [ $s = typ ] && in=$B/inputs_8192.bin
  [ -f $O/flags_$s.bin ] || $B/v40_dqi_sim $K $in $O/flags_$s.bin 8192 2>/dev/null | tee $O/sim_$s.txt
done
