#!/bin/bash
# v44 step 3: one progress line for results.md from the chem_codesign run (elapsed, class lines, alive or ended).
set -uo pipefail
SB=~/qcc/runs/v44/sb; L=$SB/codesign_stdout.txt
S=$(grep -o 'search start .*' ~/qcc/runs/v44/codesign.log | tail -1 | cut -d' ' -f3-)
H=$(( ( $(date +%s) - $(date -d "$S" +%s) ) / 60 ))
ALIVE=$(pgrep -f v44_csrun >/dev/null && echo running || echo ended)
CLS=$(grep -E '^(word_ccx|ancilla_mbu|cx_toggle):' $L | tr '\n' ';' | sed 's/;$//')
NREF=$(grep -c '^refit ' $L); NVER=$(grep -c '^verify ' $L)
printf -- '- %s: codesign %s, elapsed %dh%02dm; classes screened: %s; refits %s, verifies %s\n' \
  "$(date '+%F %H:%M')" "$ALIVE" $((H/60)) $((H%60)) "${CLS:-none finished yet}" "$NREF" "$NVER"
