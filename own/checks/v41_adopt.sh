#!/bin/bash
# v41 steps 2, 3, 5 on the 33.94667 download (aeb4a965): replay the 35 known failing DQI inputs on dqi f49a1192,
# official verifiers on all three saved files over the 5 fixed salts, then the product-sharing scan.
# Every output is checkpointed (skip if present), so a rerun resumes.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; V=~/qcc/runs/v41; D=~/qcc/build/pub_33946
DQI=$D/unz/dqi.kmb
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
chk() { local s; s=$(sha256sum "$1" | cut -c1-8); [ "$s" = "$2" ] || { echo "SHA MISMATCH $1: $s != $2"; exit 1; }; echo "sha ok $2 $1"; }
chk $DQI f49a1192; chk $D/unz/invsqrt.kmb 064a11bf; chk $D/unz/dfthcsos/submission.npz 0fd9ad9c
mkdir -p $V $D/v
targs() { ~/qcc/.venv/bin/python -I -c "import json,sys; t=json.load(open(sys.argv[1])); print(' '.join(f\"{x['salt']}:{x['batch']}:{x['shot']}\" for k,v in t.items() if k.startswith(sys.argv[2]) for x in v))" "$1" "$2"; }
fullsha() { ~/qcc/.venv/bin/python -I -c "import json,sys; print([k for k in json.load(open(sys.argv[1])) if k.startswith(sys.argv[2])][0])" "$1" "$2"; }
run() { local out=$1; shift; if [ -s "$out" ]; then echo "skip $out"; return; fi; R "$@" > "$out.tmp" && mv "$out.tmp" "$out"; }
rep() {  # <targets json> <source sha8>
  local out=$V/replay_${2}_on_f49a1192.json
  if [ -s "$out" ]; then echo "skip $out"; return; fi
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $DQI $(fullsha $1 $2) 0 $out $(targs $1 $2) | grep SUMMARY
}
echo "$(date -Is) A: replay the 35 known failing inputs on f49a1192"
for A in 3fb3bafb 568a1a59 b183c793 de246c6a; do echo "-- $A"; rep ~/qcc/runs/v23/targets.json $A; done
echo "-- ecf0e293"; rep ~/qcc/runs/v25/targets_new.json ecf0e293
echo "-- a245d193"; rep ~/qcc/runs/v32/targets_s5.json a245d193
echo "-- 8cc4841a"; rep ~/qcc/runs/v37/targets_s7.json 8cc4841a
echo "$(date -Is) B: official chem + invsqrt, 5 fixed salts"
for s in "" draw-01 draw-02 draw-03 draw-04; do
  n=${s:-empty}
  echo "$(date -Is) salt=$n chem";    run $D/v/chem_$n.json $O/checks/run_verifier.py $K $C/verifiers/dfthcsos/verify.py $D/unz/dfthcsos --salt "$s"
  echo "$(date -Is) salt=$n invsqrt"; run $D/v/invsqrt_$n.json $O/checks/run_verifier.py $K $C/verifiers/invsqrt/verify_submission_invsqrt.py $D/unz/invsqrt.kmb --format kmb --salt "$s"
done
echo "$(date -Is) C: official dqi, 5 fixed salts"
for s in "" draw-01 draw-02 draw-03 draw-04; do
  n=${s:-empty}
  echo "$(date -Is) salt=$n dqi";     run $D/v/dqi_$n.json $O/checks/run_verifier.py $K $C/verifiers/dqi/verify_submission_dqi.py $DQI --format kmb --salt "$s" --max-workers 1
done
echo "$(date -Is) D: product-sharing scan on f49a1192"
[ -s $V/share_f49a1192.log ] || bash /mnt/c/Users/HP/kaggle_quantum/own/dqi/v41_dqi_share.sh $DQI 200000000
echo "$(date -Is) done"
