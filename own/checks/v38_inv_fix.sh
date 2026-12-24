#!/bin/bash
# v38: fix each of the 33 rotations of invsqrt 064a11bf at m*pi/4 (m = 1..7) and refit the rest, on the v37 probe.
# Controls: base (must give 44,650,119) and 16:0 (must equal v37's drop of rotation 16: -65,427,629).
# 4 workers, one line per case appended as it finishes; resumable (cases already in a worker's file are skipped).
set -euo pipefail
O=/mnt/c/Users/HP/kaggle_quantum/own/checks; V=~/qcc/runs/v38; PR=~/qcc/runs/v37/probe_hybrid.npz; PY=~/qcc/.venv/bin/python
mkdir -p $V
todo() { local f=$1; shift; for c in "$@"; do local k=${c%%:*} m=${c#*:}; [ "$c" = base ] && m=-
  [ -s "$f" ] && grep -q "^$k	$m	" "$f" && continue; echo -n "$c "; done; }
cases() { local w=$1; for k in $(seq $w 4 32); do for m in 1 2 3 4 5 6 7; do echo -n "$k:$m "; done; done; }
run_w() { local w=$1; shift; local f=$V/fix_w$w.tsv; local cs; cs=$(todo $f "$@"); [ -z "$cs" ] && return 0
  ( cd / && $PY -I $O/v38_inv_fix.py $PR 064a11bf $f $cs ) > $V/fix_w$w.log 2>&1; }
run_w 0 base 16:0 $(cases 0) & p0=$!
run_w 1 $(cases 1) & p1=$!
run_w 2 $(cases 2) & p2=$!
run_w 3 $(cases 3) & p3=$!
rc=0; for p in $p0 $p1 $p2 $p3; do wait $p || rc=1; done
cat $V/fix_w*.tsv | grep -v -E '^(#|k	)' | sort -t$'\t' -k1,1V -k2,2V > $V/fix_all.tsv
echo "rows $(wc -l < $V/fix_all.tsv) (expect 233: base + 16:0 + 33*7)"; exit $rc
