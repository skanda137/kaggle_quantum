#!/bin/bash
# v46: stage the three zips the user downloaded on 2027-01-01, each by full sha256 into its own empty dir; extract with
# path checks (v45_unzip.py) against aeb4a965's members; print every .json member (v45_reports.py) and list text members.
set -euo pipefail
DL=/mnt/c/Users/HP/Downloads; O=/mnt/c/Users/HP/kaggle_quantum/own/checks
PY() { ( cd / && ~/qcc/.venv/bin/python -I "$@" ); }
stage() {  # <download name> <full sha256> <dest dir>
  local got
  got=$(sha256sum "$DL/$1" | cut -d' ' -f1); [ "$got" = "$2" ] || { echo "SHA MISMATCH $1 $got"; exit 1; }
  if [ -e "$3" ] && [ ! -f "$3/download.zip" ]; then echo "$3 exists and is not ours"; exit 1; fi
  mkdir -p "$3"; [ -f "$3/download.zip" ] || cp "$DL/$1" "$3/download.zip"
  got=$(sha256sum "$3/download.zip" | cut -d' ' -f1); [ "$got" = "$2" ] || { echo "SHA MISMATCH copy $got"; exit 1; }
  echo "== $1 -> $3, sha256 $got"
  PY $O/v45_unzip.py "$3/download.zip" "$3/unz" ~/qcc/build/pub_33946/unz aeb4a965
  PY $O/v45_reports.py "$3/unz"
  find "$3/unz" -type f \( -name '*.md' -o -name '*.txt' \) -printf '%s %P\n'
}
stage "submission (1).zip" 6c2471a79cadd2b8e78dfb54642b1d43c1dbc0550b51997600e7f9d4b4102a30 ~/qcc/dl/z1_20270101
stage "submission (2).zip" cc34fff42da2d3b5b55734141f3872f676cb24529815a247a138c27673b5a354 ~/qcc/dl/z2_20270101
stage "submission (3).zip" e94688ff61f77dd87c71a72d3643af85d81c0148dd2ad6ebe7aceda671c8aea1 ~/qcc/dl/z3_20270101
