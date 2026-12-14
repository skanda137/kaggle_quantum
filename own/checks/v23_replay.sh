#!/bin/bash
# v23 dqi replay queue. Fixed salts only: '' draw-01..04 (new runs) and the salts of earlier draws (survey-*, swap-*).
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; V=~/qcc/runs/v23
OURS=~/qcc/dataset_raw/ozertuu_33_62344/dqi.kmb; APEX=~/qcc/dl/apex_20261214/unz/dqi.kmb
FAILD=~/qcc/runs/dqi_fail
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
mkdir -p $V
FIXED=("" draw-01 draw-02 draw-03 draw-04)

echo "$(date -Is) A: official verifier, our dqi 3fb3bafb, 5 fixed salts"
for s in "${FIXED[@]}"; do
  f=$V/ours_${s:-empty}.json; [ -s $f ] && continue
  R $O/checks/run_verifier.py $K $C/verifiers/dqi/verify_submission_dqi.py $OURS --format kmb --salt "$s" --max-workers 1 > $f.tmp && mv $f.tmp $f
  echo "$(date -Is) ours '$s' done"
done

echo "$(date -Is) B: swapped dqi 568a1a59 extracted from our build zip"
if [ ! -s $V/swap_dqi/dqi.kmb ]; then
  mkdir -p $V/swap_dqi
  ( cd / && ~/qcc/.venv/bin/python -I -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extract('dqi.kmb', sys.argv[2])" ~/qcc/build/swap_20261205/submission.zip $V/swap_dqi )
fi
sha256sum $V/swap_dqi/dqi.kmb | grep -q ^568a1a59 || { echo "swap dqi sha mismatch"; exit 1; }

nfail() { ~/qcc/.venv/bin/python -I -c "import json,sys; d=json.load(open(sys.argv[1])); print(d['value_errors']+d['phase_errors'])" "$1"; }
PAIRS=()
echo "$(date -Is) C: per-shot failure records on failing draws"
for s in survey-02 survey-03 survey-04 survey-05 survey-07 survey-08; do
  bash $O/dqi/failure_survey.sh o3362 $OURS $s
  PAIRS+=("$FAILD/o3362_3fb3bafb_$s.json:$HOME/qcc/runs/dqi_survey/o3362_3fb3bafb_$s.json")
done
PAIRS+=("$FAILD/o3362_3fb3bafb_survey-01.json:$HOME/qcc/runs/dqi_survey/o3362_3fb3bafb_survey-01.json")
for s in swap-01 swap-02 swap-03; do
  bash $O/dqi/failure_survey.sh swap $V/swap_dqi/dqi.kmb $s
  PAIRS+=("$FAILD/swap_568a1a59_$s.json:$HOME/qcc/build/swap_20261205/dqi_$s.json")
done
for s in "${FIXED[@]}"; do
  if [ "$(nfail $V/ours_${s:-empty}.json)" != 0 ]; then
    bash $O/dqi/failure_survey.sh o3362 $OURS "$s"; PAIRS+=("$FAILD/o3362_3fb3bafb_$s.json:$V/ours_${s:-empty}.json"); fi
  if [ "$(nfail ~/qcc/dl/apex_20261214/v/dqi_${s:-empty}.json)" != 0 ]; then
    bash $O/dqi/failure_survey.sh apex $APEX "$s"; PAIRS+=("$FAILD/apex_de246c6a_$s.json:$HOME/qcc/dl/apex_20261214/v/dqi_${s:-empty}.json"); fi
done
for s in survey-02 survey-04 survey-06; do PAIRS+=("$FAILD/v51_b183c793_$s.json:$FAILD/v51_b183c793_$s.json"); done

echo "$(date -Is) D: collect + gate"
( cd / && ~/qcc/.venv/bin/python -I $O/checks/v23_collect.py $V/targets.json "${PAIRS[@]}" )

echo "$(date -Is) E: replay"
targs() { ~/qcc/.venv/bin/python -I -c "import json,sys; t=json.load(open(sys.argv[1])); print(' '.join(f\"{x['salt']}:{x['batch']}:{x['shot']}\" for k,v in t.items() if k.startswith(sys.argv[2]) for x in v))" $V/targets.json "$1"; }
fullsha() { ~/qcc/.venv/bin/python -I -c "import json,sys; print([k for k in json.load(open(sys.argv[1])) if k.startswith(sys.argv[2])][0])" $V/targets.json "$1"; }
for A in 3fb3bafb 568a1a59 b183c793; do
  T=$(targs $A); [ -z "$T" ] && continue
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $APEX $(fullsha $A) 0 $V/replay_${A}_on_apex.json $T | grep SUMMARY
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $OURS $(fullsha $A) 0 $V/replay_${A}_on_ours.json $T | grep SUMMARY
done
T=$(targs de246c6a)
if [ -n "$T" ]; then
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $OURS $(fullsha de246c6a) 0 $V/replay_de246c6a_on_ours.json $T | grep SUMMARY
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $APEX $(fullsha de246c6a) 0 $V/replay_de246c6a_on_apex.json $T | grep SUMMARY
fi
echo "$(date -Is) done"
