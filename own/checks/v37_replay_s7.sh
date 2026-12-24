#!/bin/bash
# v37 replay on dqi 8cc4841a (the be07f825 set). Fixed salts only; mirrors v32_replay_s5.sh. Files checked by sha256 first.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; V=~/qcc/runs/v37; FAILD=~/qcc/runs/dqi_fail
NEW=~/qcc/dl/s7_20261224/unz/dqi.kmb; A245=~/qcc/dl/s5_20261223/unz/dqi.kmb
APEX=~/qcc/dl/apex_20261214/unz/dqi.kmb; OURS=~/qcc/dataset_raw/ozertuu_33_62344/dqi.kmb
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
chk() { local s; s=$(sha256sum "$1" | cut -c1-8); [ "$s" = "$2" ] || { echo "SHA MISMATCH $1: $s != $2"; exit 1; }; echo "sha ok $2 $1"; }
chk $NEW 8cc4841a; chk $A245 a245d193; chk $APEX de246c6a; chk $OURS 3fb3bafb
mkdir -p $V
targs() { ~/qcc/.venv/bin/python -I -c "import json,sys; t=json.load(open(sys.argv[1])); print(' '.join(f\"{x['salt']}:{x['batch']}:{x['shot']}\" for k,v in t.items() if k.startswith(sys.argv[2]) for x in v))" "$1" "$2"; }
fullsha() { ~/qcc/.venv/bin/python -I -c "import json,sys; print([k for k in json.load(open(sys.argv[1])) if k.startswith(sys.argv[2])][0])" "$1" "$2"; }
echo "$(date -Is) A: per-shot records for 8cc4841a's own failing draws (draw-01 2, draw-02 2, draw-03 1)"
for s in draw-01 draw-02 draw-03; do bash $O/dqi/failure_survey.sh s7 $NEW $s; done
( cd / && ~/qcc/.venv/bin/python -I $O/checks/v23_collect.py $V/targets_s7.json \
    "$FAILD/s7_8cc4841a_draw-01.json:$HOME/qcc/dl/s7_20261224/v/dqi_draw-01.json" \
    "$FAILD/s7_8cc4841a_draw-02.json:$HOME/qcc/dl/s7_20261224/v/dqi_draw-02.json" \
    "$FAILD/s7_8cc4841a_draw-03.json:$HOME/qcc/dl/s7_20261224/v/dqi_draw-03.json" )
echo "$(date -Is) B: replay the 30 known failing inputs on 8cc4841a (v23 26 + ecf0e293 2 + a245d193 2)"
for A in 3fb3bafb 568a1a59 b183c793 de246c6a; do
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $NEW $(fullsha ~/qcc/runs/v23/targets.json $A) 0 $V/replay_${A}_on_s7.json $(targs ~/qcc/runs/v23/targets.json $A) | grep SUMMARY
done
R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $NEW $(fullsha ~/qcc/runs/v25/targets_new.json ecf0e293) 0 $V/replay_ecf0e293_on_s7.json $(targs ~/qcc/runs/v25/targets_new.json ecf0e293) | grep SUMMARY
R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $NEW $(fullsha ~/qcc/runs/v32/targets_s5.json a245d193) 0 $V/replay_a245d193_on_s7.json $(targs ~/qcc/runs/v32/targets_s5.json a245d193) | grep SUMMARY
echo "$(date -Is) C: replay 8cc4841a's own failing inputs on 8cc4841a, a245d193, de246c6a and 3fb3bafb"
TN=$(targs $V/targets_s7.json 8cc4841a); SN=$(fullsha $V/targets_s7.json 8cc4841a)
for lbl in s7:$NEW a245:$A245 apex:$APEX ours:$OURS; do
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py ${lbl#*:} $SN 0 $V/replay_8cc4841a_on_${lbl%%:*}.json $TN | grep SUMMARY
done
echo "$(date -Is) done"
