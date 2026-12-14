# v23 dqi checks: apex de246c6a vs ours 3fb3bafb (2026-12-14)

Scripts: own/checks/dqi_opdiff.py, own/checks/v23_replay.sh, own/checks/v23_collect.py (with own/dqi/failure_patterns.py, failure_survey.sh, identity_test.py). Salts used: the 5 fixed salts ('', draw-01..04) and the salts of earlier draws (survey-*, swap-*). No new salts.

## 1. Offset between local GM and public scores

R(k) at N = 102,400 shots, log2_delta -128 (verifier's own functions): k=0 1.191260, k=1 1.196731, k=2 1.201388.

| set | chem ratio | invsqrt ratio | dqi ratio k=0 | GM k=0 | GM k=1 | GM k=2 | public | implied dqi ratio | implied R |
|---|---|---|---|---|---|---|---|---|---|
| ours 33.62344 | 13.73576 | 34.55775 | 80.1231 | 33.62936 | 33.57803 | 33.53459 | 33.62344 | 80.0808 | 1.191890 |
| apex 33.63550 | 13.74623 | 34.56681 | 80.1278 | 33.64150 | 33.59016 | 33.54670 | 33.63550 | 80.0849 | 1.191898 |

Both public scores sit at the same factor 0.99947 on the cost product below the local k=0 value (-0.0059 GM); one failure would be -0.46% on dqi. The offset is common to both sets, so it does not change the +0.012 gap. The public scores alone cannot say which task's term carries it (k=0 at N ~ 101,800 shots would give it on dqi; a slightly different scorer baseline would too). The advisor's 34.548 for apex invsqrt is not 2,077,880 / 60,112.00 = 34.567.

## 2. Replay of known failing inputs

Failing shots recorded with failure_patterns.py; each draw's totals gated equal to the official verifier's totals (all passed). Replay = identity_test.py: the other circuit run on the exact inputs and original simulator seed of the failing shot.

| source file | draws | failing shots | kind | weights | fail on ours 3fb3bafb | fail on apex de246c6a |
|---|---|---|---|---|---|---|
| ours 3fb3bafb | survey-01..10, '', draw-01..04 (15) | 15 | all value | 16-34 | 15/15 | 15/15 |
| swapped 568a1a59 | swap-01..03 | 3 | all value | 32, 33, 35 | 3/3 | 3/3 |
| v51 b183c793 | survey-02, 04, 06 | 3 | all value | 32, 32, 33 | 3/3 | 3/3 |
| apex de246c6a | '', draw-02, draw-03 | 5 | all value | 16, 16, 17, 27, 34 | 5/5 | 5/5 |

Every known failing input fails on both files (26 inputs, both directions, 0 exceptions). The two files share the same input-determined defect; no failing input was found that separates them.

## 3. Op-level diff (dqi_opdiff.py, original 3fb3bafb -> apex de246c6a)

- Registers identical; nbits and header stats differ. Sections: opcodes -234, 3-qubit streams -152 B each, 2-qubit +60 B, 1-qubit -1,396 B, bit +332 B, condition +404 B.
- Ops 132,046,043 -> 132,045,809. Common prefix 115,938,925 ops, common suffix 187,936 ops. First differing op 115,938,925; last 131,858,106 (a) / 131,857,872 (b).
- Greedy opcode resync (64-gram anchors): 16 hunks, 3,058 ops removed, 2,824 added. Hunk sizes (removed, added): (68, 76) x9, (254, 116) x3, (537, 597) x3, (73, 1) x1.
- Net opcode change in the window: 3-qubit 0x31 -72, 0x30 -11; 1-qubit 0x11 -360; CX -7; HMR 0x50 +11, bit ops 0x40 +36, 0x41 +36; PUSH/POP condition +33 each; conditional 0xa0 +23, 0xb1 +45.
- Classification: logic change (gadget rewrite: three-qubit gates replaced by measurement plus classically conditioned gates), repeated as a template; not peephole-only.

## 4. Failures per fixed salt (official verifier)

| salt | ours 3fb3bafb | apex de246c6a |
|---|---|---|
| '' | 1 | 2 |
| draw-01 | 1 | 0 |
| draw-02 | 2 | 2 |
| draw-03 | 2 | 1 |
| draw-04 | 1 | 0 |
| total | 7 / 5 draws | 5 / 5 draws |

All value errors, 0 phase errors. Ours over all 18 draws: 18 failures (1.0 per draw). Apex: 5 in 5 (1.0 per draw). Mean Toffolis per draw: ours 316,111-316,114, apex 316,094-316,099 (-17).
