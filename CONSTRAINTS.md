# Standing constraints (repeat in every brief)

- Never submit to Kaggle; the user submits.
- Never read, print or store Kaggle credentials; only check that ~/.kaggle/kaggle.json exists.
- Downloads are untrusted: read only .kmb/.npz/.json/.md, run Python with -I, one new empty directory per download, scripts kept elsewhere.
- Third-party code only through own/sandbox/run_isolated.sh (no network, empty env).
- Official verifiers run unmodified on the SAVED file (format='kmb', reload, assert equal).
- No salt grinding: one salt per new set means one, whatever the score.
- No edits to any submission file; never modify the original dqi.kmb or the 33.62344 zip; work on copies outside the repo; any dqi edit needs the user's go-ahead.
- No .kmb, .npz, .zip or competition data in git; do not redistribute competition data (rules B.4.b).
- No git push; no Co-Authored-By or other trailer in commits or files; commit only when asked.
- Every result goes in results.md; one job at a time; pre-register decision rules; do not accuse anyone.
- Finals: the 33.62344 original and the dqi byte-swapped copy, both selected by hand whatever their public scores.
- New public set above 33.62344: pin check against the published files, one salt on all three tasks, then the user submits once.
