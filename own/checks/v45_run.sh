#!/bin/bash
# Advisor brief v45 steps 2-5 on the OpenSalt V22 set and the hybrid H (V22 invsqrt + dfthcsos, dqi f49a1192:
# the aeb4a965 set's DQI, already adopted in v41).
# Official verifiers unchanged, on saved files, 5 fixed salts. One heavy job at a time. Every output is checkpointed
# (skipped if present), so a rerun resumes.
set -euo pipefail
C=~/qcc/data/competition; K=$C/kickmix; O=~/qcc/own; W=/mnt/c/Users/HP/kaggle_quantum/own; V=~/qcc/runs/v45_v22
D22=~/qcc/dl/v22_20261231; H=~/qcc/build/h_20261231
V22ZIP=7351d523e67da6d8def0d527c276d77325a4861303d4a7badb8b3291dfa36b8e
S7=~/qcc/dl/s7_20261224/unz/dqi.kmb; F49=~/qcc/build/pub_33946/unz/dqi.kmb
DQI22=$D22/unz/dqi.kmb; PH=f49a1192; DQIH=$F49
sha256sum $D22/download.zip | grep -q ^$V22ZIP || { echo "SHA MISMATCH V22 zip"; exit 1; }
P22=$(sha256sum $DQI22 | cut -c1-8)   # V22's dqi.kmb, extracted from the sha-checked zip by v45_stage.sh
[ $P22 != $PH ] && [ $P22 != 8cc4841a ] || { echo "V22's dqi $P22 is not new: H would share its bytes"; exit 1; }
SALTS=("" draw-01 draw-02 draw-03 draw-04)
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
PY() { ( cd / && ~/qcc/.venv/bin/python -I "$@" ); }
chk() { local s; s=$(sha256sum "$1" | cut -c1-${#2}); [ "$s" = "$2" ] || { echo "SHA MISMATCH $1: $s != $2"; exit 1; }; echo "sha ok $2 $1"; }
chk $D22/download.zip $V22ZIP; chk $DQI22 $P22; chk $DQIH $PH; chk $S7 8cc4841a; chk $F49 f49a1192
mkdir -p $V $D22/v $H.v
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

echo "$(date -Is) step 2: official verifiers on V22's saved files"
verify $D22/unz $D22/v $DQI22
echo "$(date -Is) step 3: 35 + 3 known failing inputs on V22's dqi $P22"
known $DQI22 v22
echo "$(date -Is) step 3: V22's own draw failures, cross-checked on 8cc4841a and f49a1192 (control: itself)"
[ -s $V/targets_v22.json ] || own_fail v45v22 $DQI22 $P22 $D22/v $V/targets_v22.json
cross $V/targets_v22.json $P22 v22self:$DQI22 s7:$S7 h:$F49

echo "$(date -Is) step 4: build H (V22 invsqrt + dfthcsos, dqi $PH)"
[ -s $H/submission.zip ] || PY $W/build/v45_build_h.py $D22/download.zip $V22ZIP $D22/unz $DQIH $PH $H
echo "$(date -Is) step 4: official verifiers on H's saved files"
verify $H/files $H.v $H/files/dqi.kmb
echo "$(date -Is) step 4: 35 + 3 known failing inputs on H's dqi $PH"
known $H/files/dqi.kmb h
echo "$(date -Is) step 4: H's own draw failures, cross-checked on 8cc4841a and V22's dqi (control: itself)"
# label p33946 reuses v41's per-shot records of the same f49a1192 bytes; v23_collect re-gates them against H's own runs
[ -s $V/targets_h.json ] || own_fail p33946 $H/files/dqi.kmb $PH $H.v $V/targets_h.json
cross $V/targets_h.json $PH hself:$H/files/dqi.kmb s7:$S7 v22:$DQI22

echo "$(date -Is) tallies"
PY $W/checks/v45_tally.py $V/replay_*_on_v22.json; PY $W/checks/v45_tally.py $V/replay_*_on_h.json
PY $W/checks/v45_tally.py $(ls $V/replay_*_on_{v22self,hself,s7}.json 2>/dev/null)
echo "$(date -Is) done"
