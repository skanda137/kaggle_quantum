#!/bin/bash
# v41 follow-up: per-shot records of f49a1192's own failing fixed draws, gated against the official totals, then replay
# those inputs on 8cc4841a and a245d193 (each must fail there too: "no new failing class"). Resumable.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; V=~/qcc/runs/v41; D=~/qcc/build/pub_33946; FAILD=~/qcc/runs/dqi_fail
DQI=$D/unz/dqi.kmb; S7=~/qcc/dl/s7_20261224/unz/dqi.kmb; A245=~/qcc/dl/s5_20261223/unz/dqi.kmb
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
chk() { local s; s=$(sha256sum "$1" | cut -c1-8); [ "$s" = "$2" ] || { echo "SHA MISMATCH $1: $s != $2"; exit 1; }; echo "sha ok $2 $1"; }
chk $DQI f49a1192; chk $S7 8cc4841a; chk $A245 a245d193
pairs=()
for s in "" draw-01 draw-02 draw-03 draw-04; do
  n=${s:-empty}; J=$D/v/dqi_$n.json
  f=$(~/qcc/.venv/bin/python -I -c "import json,sys; j=json.load(open(sys.argv[1])); print(j['value_errors']+j['phase_errors'])" $J)
  echo "salt=$n failures=$f"
  [ "$f" = 0 ] && continue
  bash $O/dqi/failure_survey.sh p33946 $DQI "$s"
  pairs+=("$FAILD/p33946_f49a1192_$s.json:$J")
done
if [ ${#pairs[@]} = 0 ]; then echo "no failures in the 5 fixed draws"; exit 0; fi
( cd / && ~/qcc/.venv/bin/python -I $O/checks/v23_collect.py $V/targets_33946.json "${pairs[@]}" )
targs() { ~/qcc/.venv/bin/python -I -c "import json,sys; t=json.load(open(sys.argv[1])); print(' '.join(f\"{x['salt']}:{x['batch']}:{x['shot']}\" for k,v in t.items() if k.startswith(sys.argv[2]) for x in v))" "$1" "$2"; }
fullsha() { ~/qcc/.venv/bin/python -I -c "import json,sys; print([k for k in json.load(open(sys.argv[1])) if k.startswith(sys.argv[2])][0])" "$1" "$2"; }
TN=$(targs $V/targets_33946.json f49a1192); SN=$(fullsha $V/targets_33946.json f49a1192)
for lbl in self:$DQI s7:$S7 a245:$A245; do
  echo "-- replay f49a1192's own failing inputs on ${lbl%%:*}"
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py ${lbl#*:} $SN 0 $V/replay_f49a1192_on_${lbl%%:*}.json $TN | grep SUMMARY
done
echo "$(date -Is) done"
