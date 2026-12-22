#!/bin/bash
# v32 replay on dqi a245d193 (submission (5)). Fixed salts only; mirrors own/checks/v25_checks.sh.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; V=~/qcc/runs/v32; FAILD=~/qcc/runs/dqi_fail
NEW=~/qcc/dl/s5_20261223/unz/dqi.kmb; APEX=~/qcc/dl/apex_20261214/unz/dqi.kmb
OURS=~/qcc/dataset_raw/ozertuu_33_62344/dqi.kmb
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
mkdir -p $V
ls ~/qcc/runs/v23/targets.json ~/qcc/runs/v25/targets_new.json
echo "$(date -Is) A: per-shot records for the new file's own failing draws"
for s in draw-01 draw-04; do bash $O/dqi/failure_survey.sh s5 $NEW $s; done
( cd / && ~/qcc/.venv/bin/python -I $O/checks/v23_collect.py $V/targets_s5.json \
    "$FAILD/s5_a245d193_draw-01.json:$HOME/qcc/dl/s5_20261223/v/dqi_draw-01.json" \
    "$FAILD/s5_a245d193_draw-04.json:$HOME/qcc/dl/s5_20261223/v/dqi_draw-04.json" )
targs() { ~/qcc/.venv/bin/python -I -c "import json,sys; t=json.load(open(sys.argv[1])); print(' '.join(f\"{x['salt']}:{x['batch']}:{x['shot']}\" for k,v in t.items() if k.startswith(sys.argv[2]) for x in v))" "$1" "$2"; }
fullsha() { ~/qcc/.venv/bin/python -I -c "import json,sys; print([k for k in json.load(open(sys.argv[1])) if k.startswith(sys.argv[2])][0])" "$1" "$2"; }
echo "$(date -Is) B: replay the known failing inputs (v23 + ecf0e293's) on the new file"
for A in 3fb3bafb 568a1a59 b183c793 de246c6a; do
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $NEW $(fullsha ~/qcc/runs/v23/targets.json $A) 0 $V/replay_${A}_on_s5.json $(targs ~/qcc/runs/v23/targets.json $A) | grep SUMMARY
done
R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $NEW $(fullsha ~/qcc/runs/v25/targets_new.json ecf0e293) 0 $V/replay_ecf0e293_on_s5.json $(targs ~/qcc/runs/v25/targets_new.json ecf0e293) | grep SUMMARY
echo "$(date -Is) C: replay the new file's own failing inputs on the new, apex and original files"
TN=$(targs $V/targets_s5.json a245d193); SN=$(fullsha $V/targets_s5.json a245d193)
for lbl in s5:$NEW apex:$APEX ours:$OURS; do
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py ${lbl#*:} $SN 0 $V/replay_a245d193_on_${lbl%%:*}.json $TN | grep SUMMARY
done
echo "$(date -Is) done"
