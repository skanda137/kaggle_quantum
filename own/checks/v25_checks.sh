#!/bin/bash
# v25: safety checks on dqi ecf0e293. Fixed salts only.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; V=~/qcc/runs/v25; FAILD=~/qcc/runs/dqi_fail
NEW=~/qcc/dl/kink_20261216/unz/dqi.kmb; APEX=~/qcc/dl/apex_20261214/unz/dqi.kmb
OURS=~/qcc/dataset_raw/ozertuu_33_62344/dqi.kmb
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
mkdir -p $V

echo "$(date -Is) A: per-shot records for the new file's own failing draws"
for s in draw-01 draw-04; do bash $O/dqi/failure_survey.sh new $NEW $s; done
( cd / && ~/qcc/.venv/bin/python -I $O/checks/v23_collect.py $V/targets_new.json \
    "$FAILD/new_ecf0e293_draw-01.json:$HOME/qcc/dl/kink_20261216/v/dqi_draw-01.json" \
    "$FAILD/new_ecf0e293_draw-04.json:$HOME/qcc/dl/kink_20261216/v/dqi_draw-04.json" )

echo "$(date -Is) B: replay the v23 known failing inputs on the new file"
targs() { ~/qcc/.venv/bin/python -I -c "import json,sys; t=json.load(open(sys.argv[1])); print(' '.join(f\"{x['salt']}:{x['batch']}:{x['shot']}\" for k,v in t.items() if k.startswith(sys.argv[2]) for x in v))" "$1" "$2"; }
fullsha() { ~/qcc/.venv/bin/python -I -c "import json,sys; print([k for k in json.load(open(sys.argv[1])) if k.startswith(sys.argv[2])][0])" "$1" "$2"; }
for A in 3fb3bafb 568a1a59 b183c793 de246c6a; do
  T=$(targs ~/qcc/runs/v23/targets.json $A)
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $NEW $(fullsha ~/qcc/runs/v23/targets.json $A) 0 $V/replay_${A}_on_new.json $T | grep SUMMARY
done

echo "$(date -Is) C: replay the new file's own failing inputs on the other two files"
TN=$(targs $V/targets_new.json ecf0e293); SN=$(fullsha $V/targets_new.json ecf0e293)
for lbl in new:$NEW apex:$APEX ours:$OURS; do
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py ${lbl#*:} $SN 0 $V/replay_ecf0e293_on_${lbl%%:*}.json $TN | grep SUMMARY
done
echo "$(date -Is) done"
