#!/bin/bash
# Advisor brief v45 step 5: copy V22 (as published) and H into the stage folder for this machine, re-hash both copies.
set -euo pipefail
F=/mnt/c/Users/HP/kaggle_finals
V22ZIP=7351d523e67da6d8def0d527c276d77325a4861303d4a7badb8b3291dfa36b8e
HZIP=${1:?H zip sha256 from the v45_build_h.py output}
cp_chk() { local got; got=$(sha256sum "$1" | cut -d' ' -f1); [ "$got" = "$3" ] || { echo "SHA MISMATCH $1 $got"; exit 1; }
  [ -e "$2" ] && { echo "$2 already exists"; exit 1; }
  cp "$1" "$2"; got=$(sha256sum "$2" | cut -d' ' -f1); [ "$got" = "$3" ] || { echo "SHA MISMATCH copy $2 $got"; exit 1; }
  echo "$got $(stat -c %s "$2") $2"; }
cp_chk ~/qcc/dl/v22_20261231/download.zip $F/final_v22.zip $V22ZIP
cp_chk ~/qcc/build/h_20261231/submission.zip $F/final_h.zip $HZIP
