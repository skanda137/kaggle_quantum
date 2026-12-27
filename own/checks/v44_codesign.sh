#!/bin/bash
# v44 step 3: OpenSalt chem_codesign (third-party, Apache-2.0) on the 721ada19 chemistry family, only inside
# run_isolated_v44.sh, CPU, hard cap 24 h. Outputs: SB/codesign/ (codesign_log.json, best/), SB/codesign_*.{json,err}.
set -euo pipefail
RO=~/qcc/runs/v44/ro; SB=~/qcc/runs/v44/sb
cp /mnt/c/Users/Skanda/kaggle_quantum/own/checks/v44_csrun.py $RO/
R="bash /mnt/c/Users/Skanda/kaggle_quantum/own/sandbox/run_isolated_v44.sh $SB $RO /usr/bin/env VQCC_COMP=/tmp/ro/data/competition /home/skanda/qcc/.venv/bin/python -u -I /tmp/ro/v44_csrun.py /tmp/ro/src"
[ -s $SB/codesign_metrics.json ] || { echo "metrics start $(date '+%F %T')"
$R metrics /tmp/ro/family --threads 14 > $SB/codesign_metrics.json 2> $SB/codesign_metrics.err || echo "metrics rc=$?"; }
echo "search start $(date '+%F %T')"
rm -rf $SB/codesign; timeout 24h $R search /tmp/ro/family /tmp/sb/codesign --minutes 1440 --threads 14 > $SB/codesign_stdout.txt 2> $SB/codesign_search.err || echo "search rc=$?"
echo "search end $(date '+%F %T')"
echo exit=0
