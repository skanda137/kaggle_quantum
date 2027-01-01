#!/bin/bash
# Advisor brief v45: wait until a zip with V22's sha256 (7351d523...) is in Downloads (only *.zip files are hashed, each
# name+size+mtime once), then run stage -> run -> gm in order, appending to ~/qcc/runs/v45_v22/go.log. Resumable.
set -euo pipefail
DL=/mnt/c/Users/HP/Downloads; W=/mnt/c/Users/HP/kaggle_quantum/own/checks; V=~/qcc/runs/v45_v22; L=$V/go.log
V22ZIP=7351d523e67da6d8def0d527c276d77325a4861303d4a7badb8b3291dfa36b8e
mkdir -p $V
declare -A seen
while :; do
  hit=
  for f in "$DL"/*.zip; do
    k="$f|$(stat -c '%s|%Y' "$f")"; [ -n "${seen[$k]:-}" ] && continue; seen[$k]=1
    [ "$(sha256sum "$f" | cut -d' ' -f1)" = "$V22ZIP" ] && { hit=$f; break; }
  done
  [ -n "$hit" ] && break
  sleep 60
done
echo "$(date -Is) V22 zip found: $hit" | tee -a $L
for s in v45_stage.sh v45_run.sh v45_gm.sh; do
  echo "$(date -Is) === $s" | tee -a $L
  bash $W/$s 2>&1 | tee -a $L
done
echo "$(date -Is) === all done" | tee -a $L
