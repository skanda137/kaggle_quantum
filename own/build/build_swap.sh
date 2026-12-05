#!/bin/bash
# Build the dqi byte-swapped copy of the 33.62344 set and verify it. Outside the repo; nothing submitted.
set -euo pipefail
B=~/qcc/build/swap_20261205; [ -e "$B" ] && { echo "exists: $B"; exit 1; }; mkdir -p "$B"
C=~/qcc/data/competition; K=$C/kickmix; SRC=~/qcc/dataset_raw/ozertuu_33_62344; O=~/qcc/own
R() { ( cd / && $O/sandbox/run_isolated.sh ~/qcc/.venv/bin/python -I "$@" ); }
echo "$(date -Is) 1 rebuild swap"; sha256sum $SRC/dqi.kmb
R $O/dqi/swap_test.py $K $O/dqi $SRC/dqi.kmb $B/swap --keep | tail -3
sha256sum $SRC/dqi.kmb $B/swap/dqi_swapped.kmb
[ "$(sha256sum < $B/swap/dqi_swapped.kmb | cut -c1-8)" = 568a1a59 ] || { echo "SHA MISMATCH"; exit 1; }
echo "$(date -Is) 2 stage and pack"; mkdir -p $B/stage/dfthcsos
cp $SRC/invsqrt.kmb $B/stage/; cp $SRC/dfthcsos/* $B/stage/dfthcsos/; mv $B/swap/dqi_swapped.kmb $B/stage/dqi.kmb
R $O/build/pack_zip.py $SRC/submission.zip /mnt/c/Users/HP/kaggle_quantum/pins_33_62344.json $B/stage $B/submission.zip dqi.kmb
rm -rf $B/stage; ls -l $B/submission.zip; sha256sum $B/submission.zip
mkdir $B/unz; ( cd $B/unz && ~/qcc/.venv/bin/python -I -m zipfile -e $B/submission.zip . )
echo "$(date -Is) 3 reload check"; R $O/build/reload_check.py $K $B/unz/dqi.kmb
echo "$(date -Is) 4 verifiers"
for s in swap-01 swap-02 swap-03; do
  R $O/checks/run_verifier.py $K $C/verifiers/dqi/verify_submission_dqi.py $B/unz/dqi.kmb --format kmb --salt $s --max-workers 1 > $B/dqi_$s.json
  R $O/checks/run_verifier.py $K $C/verifiers/invsqrt/verify_submission_invsqrt.py $B/unz/invsqrt.kmb --format kmb --salt $s > $B/invsqrt_$s.json
  R $O/checks/run_verifier.py $K $C/verifiers/dfthcsos/verify.py $B/unz/dfthcsos --salt $s > $B/chem_$s.json
  echo "$(date -Is) salt $s done"
done
echo "$(date -Is) 5 identity test"
R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $B/unz/dqi.kmb b183c793b6b7c7a2a246b7756958cbdad943abc3350dcf0ff61c8857bb441e3d 0 $B/identity_v51.json survey-02:291:6 survey-04:397:114 survey-06:343:193
R $O/dqi/identity_test.py $K $C/verifiers/dqi/verify_submission_dqi.py $B/unz/dqi.kmb 3fb3bafb43fe78f55c2d3f8b8ca996dd20738f177992cef3fca227b481ffcc0f 0 $B/identity_o3362.json survey-01:209:17
sha256sum $SRC/dqi.kmb $SRC/submission.zip
echo "$(date -Is) ALL DONE"
