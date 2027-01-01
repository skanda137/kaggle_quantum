#!/bin/bash
# v46: copy zip 1 (as downloaded) and H into the stage folder C:\Users\HP\kaggle_finals (kaggle_submit stays empty),
# re-hash both copies.
set -euo pipefail
F=/mnt/c/Users/HP/kaggle_finals
ZZIP=6c2471a79cadd2b8e78dfb54642b1d43c1dbc0550b51997600e7f9d4b4102a30
HZIP=${1:?H zip sha256 from the v45_build_h.py output}
cp_chk() { local got; got=$(sha256sum "$1" | cut -d' ' -f1); [ "$got" = "$3" ] || { echo "SHA MISMATCH $1 $got"; exit 1; }
  [ -e "$2" ] && { echo "$2 already exists"; exit 1; }
  cp "$1" "$2"; got=$(sha256sum "$2" | cut -d' ' -f1); [ "$got" = "$3" ] || { echo "SHA MISMATCH copy $2 $got"; exit 1; }
  echo "$got $(stat -c %s "$2") $2"; }
cp_chk ~/qcc/dl/z1_20270101/download.zip $F/final_z1.zip $ZZIP
cp_chk ~/qcc/build/h_20270101/submission.zip $F/final_h.zip $HZIP
