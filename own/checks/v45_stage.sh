#!/bin/bash
# Advisor brief v45 step 1: find the OpenSalt V22 output zip (7351d523...) in Downloads by sha256 (only *.zip files are
# hashed), copy it into its own empty dir, extract with path checks, print member shas against a
# reference set, and print any .json reports inside.
set -euo pipefail
DL=/mnt/c/Users/HP/Downloads
V22=7351d523e67da6d8def0d527c276d77325a4861303d4a7badb8b3291dfa36b8e
O=/mnt/c/Users/HP/kaggle_quantum/own/checks
PY() { ( cd / && ~/qcc/.venv/bin/python -I "$@" ); }
find_zip() {  # <sha prefix>: first zip in Downloads whose sha256 starts with it
  local f
  for f in "$DL"/*.zip; do [ "$(sha256sum "$f" | cut -c1-${#1})" = "$1" ] && { echo "$f"; return; }; done
  echo "NOT FOUND: no zip in Downloads with sha256 $1..." >&2; exit 1
}
stage() {  # <sha prefix> <dest dir> <ref unz dir> <ref label>
  local src got
  src=$(find_zip "$1"); echo "found $src"
  if [ -e "$2" ] && [ ! -f "$2/download.zip" ]; then echo "$2 exists and is not ours"; exit 1; fi
  mkdir -p "$2"; [ -f "$2/download.zip" ] || cp "$src" "$2/download.zip"
  got=$(sha256sum "$2/download.zip" | cut -d' ' -f1)
  [ "${got:0:${#1}}" = "$1" ] || { echo "SHA MISMATCH copy $got"; exit 1; }
  echo "zip $got $(stat -c %s "$2/download.zip") B"
  PY $O/v45_unzip.py "$2/download.zip" "$2/unz" "$3" "$4"
  PY $O/v45_reports.py "$2/unz"
}
echo "== OpenSalt V22 vs aeb4a965 (our 33.94667 set)"
stage $V22 ~/qcc/dl/v22_20261231 ~/qcc/build/pub_33946/unz aeb4a965
echo "== dqi.kmb $(sha256sum ~/qcc/dl/v22_20261231/unz/dqi.kmb | cut -c1-8) (known: f49a1192 aeb4a965 set, 8cc4841a be07f825 set, a245d193, de246c6a, 3fb3bafb)"
