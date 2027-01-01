#!/bin/bash
# v46: adoption checks on the new public set Z1 (Downloads "submission (1).zip", 6c2471a7...; chem 3,188/pass on npz 0fd9ad9c,
# invsqrt c821176a, dqi 0ace79af, shared by all three new zips) and the hybrid H = Z1 invsqrt + dfthcsos + dqi f49a1192.
# Same steps as v45_run.sh. Official verifiers unchanged, on saved files, 5 fixed salts. One heavy job at a time.
# Every output is checkpointed (skipped if present), so a rerun resumes.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; W=/mnt/c/Users/HP/kaggle_quantum/own; V=~/qcc/runs/v46
DZ=~/qcc/dl/z1_20270101; H=~/qcc/build/h_20270101
ZZIP=6c2471a79cadd2b8e78dfb54642b1d43c1dbc0550b51997600e7f9d4b4102a30
S7=~/qcc/dl/s7_20261224/unz/dqi.kmb; F49=~/qcc/build/pub_33946/unz/dqi.kmb
DQIZ=$DZ/unz/dqi.kmb; PZ=0ace79af; PH=f49a1192
SALTS=("" draw-01 draw-02 draw-03 draw-04)
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
PY() { ( cd / && ~/qcc/.venv/bin/python -I "$@" ); }
chk() { local s; s=$(sha256sum "$1" | cut -c1-${#2}); [ "$s" = "$2" ] || { echo "SHA MISMATCH $1: $s != $2"; exit 1; }; echo "sha ok $2 $1"; }
chk $DZ/download.zip $ZZIP; chk $DQIZ $PZ; chk $DZ/unz/invsqrt.kmb c821176a; chk $S7 8cc4841a; chk $F49 $PH
mkdir -p $V $DZ/v $H.v
run() { local out=$1; shift; if [ -s "$out" ]; then echo "skip $out"; return; fi; R "$@" > "$out.tmp" && mv "$out.tmp" "$out"; }
targs() { PY -c "import json,sys; t=json.load(open(sys.argv[1])); print(' '.join(f\"{x['salt']}:{x['batch']}:{x['shot']}\" for k,v in t.items() if k.startswith(sys.argv[2]) for x in v))" "$1" "$2"; }
fullsha() { PY -c "import json,sys; print([k for k in json.load(open(sys.argv[1])) if k.startswith(sys.argv[2])][0])" "$1" "$2"; }
rep() {  # <dqi.kmb> <label> <targets json> <source sha8>
  local out=$V/replay_${4}_on_${2}.json
  if [ -s "$out" ]; then echo "skip $out"; return; fi
  R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $1 $(fullsha $3 $4) 0 $out.tmp $(targs $3 $4) | grep SUMMARY
  mv $out.tmp $out
}
KNOWN=(v23/targets.json:3fb3bafb v23/targets.json:568a1a59 v23/targets.json:b183c793 v23/targets.json:de246c6a
       v25/targets_new.json:ecf0e293 v32/targets_s5.json:a245d193 v37/targets_s7.json:8cc4841a v41/targets_33946.json:f49a1192)
known() {  # <dqi.kmb> <label>: replay the 35 + 3 known failing inputs
  local t; for t in "${KNOWN[@]}"; do echo "-- ${t#*:} on $2"; rep $1 $2 ~/qcc/runs/${t%%:*} ${t#*:}; done
}
verify() {  # <files dir> <out dir> <dqi.kmb>
  local s n
  for s in "${SALTS[@]}"; do
    n=${s:-empty}
    echo "$(date -Is) salt=$n chem";    run $2/chem_$n.json $O/checks/run_verifier.py $K $C/verifiers/dfthcsos/verify.py $1/dfthcsos --salt "$s"
    echo "$(date -Is) salt=$n invsqrt"; run $2/invsqrt_$n.json $O/checks/run_verifier.py $K $C/verifiers/invsqrt/verify_submission_invsqrt.py $1/invsqrt.kmb --format kmb --salt "$s"
  done
  for s in "${SALTS[@]}"; do
    n=${s:-empty}
    echo "$(date -Is) salt=$n dqi";     run $2/dqi_$n.json $O/checks/run_verifier.py $K $C/verifiers/dqi/verify_submission_dqi.py $3 --format kmb --salt "$s" --max-workers 1
  done
}
own_fail() {  # <label> <dqi.kmb> <sha8> <official out dir> <targets out>: per-shot records of the file's own failing draws
  local s n f pairs=()
  for s in "${SALTS[@]}"; do
    n=${s:-empty}
    f=$(PY -c "import json,sys; j=json.load(open(sys.argv[1])); print(j['value_errors']+j['phase_errors'])" $4/dqi_$n.json)
    echo "$1 salt=$n failures=$f"
    [ "$f" = 0 ] && continue
    bash $O/dqi/failure_survey.sh $1 $2 "$s"
    pairs+=("$HOME/qcc/runs/dqi_fail/${1}_${3}_$s.json:$4/dqi_$n.json")
  done
  if [ ${#pairs[@]} = 0 ]; then echo "$1: no failures in the 5 fixed draws"; echo '{}' > $5; return; fi
  PY $O/checks/v23_collect.py $5 "${pairs[@]}"
}
cross() {  # <targets json> <source sha8> <label:dqi.kmb>...: replay a file's own failing inputs on other files
  local t=$1 src=$2 l; shift 2
  [ "$(cat $t)" = "{}" ] && { echo "no own failures of $src to cross-check"; return; }
  for l in "$@"; do echo "-- $src's own failures on ${l%%:*}"; rep ${l#*:} ${l%%:*} $t $src; done
}

echo "$(date -Is) A: 35 + 3 known failing inputs on Z1's dqi $PZ"
known $DQIZ z1
echo "$(date -Is) B: official verifiers on Z1's saved files"
verify $DZ/unz $DZ/v $DQIZ
echo "$(date -Is) C: Z1's own draw failures, cross-checked on 8cc4841a and f49a1192 (control: itself)"
[ -s $V/targets_z1.json ] || own_fail v46z1 $DQIZ $PZ $DZ/v $V/targets_z1.json
cross $V/targets_z1.json $PZ z1self:$DQIZ s7:$S7 h:$F49

echo "$(date -Is) D: build H (Z1 invsqrt + dfthcsos, dqi $PH)"
[ -s $H/submission.zip ] || PY $W/build/v45_build_h.py $DZ/download.zip $ZZIP $DZ/unz $F49 $PH $H
echo "$(date -Is) E: official verifiers on H's saved files"
verify $H/files $H.v $H/files/dqi.kmb
echo "$(date -Is) F: 35 + 3 known failing inputs on H's dqi $PH"
known $H/files/dqi.kmb h
echo "$(date -Is) G: H's own draw failures, cross-checked on 8cc4841a and Z1's dqi (control: itself)"
# label p33946 reuses v41's per-shot records of the same f49a1192 bytes; v23_collect re-gates them against H's own runs
[ -s $V/targets_h.json ] || own_fail p33946 $H/files/dqi.kmb $PH $H.v $V/targets_h.json
cross $V/targets_h.json $PH hself:$H/files/dqi.kmb s7:$S7 z1:$DQIZ

echo "$(date -Is) tallies"
PY $W/checks/v45_tally.py $V/replay_*_on_z1.json; PY $W/checks/v45_tally.py $V/replay_*_on_h.json
PY $W/checks/v45_tally.py $(ls $V/replay_*_on_{z1self,hself,s7}.json 2>/dev/null)
echo "$(date -Is) done"
