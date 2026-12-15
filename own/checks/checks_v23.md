# v23 dqi checks: apex de246c6a vs ours 3fb3bafb (2026-12-14)

Scripts: own/checks/dqi_opdiff.py, own/checks/v23_replay.sh, own/checks/v23_collect.py (with own/dqi/failure_patterns.py, failure_survey.sh, identity_test.py). Salts used: the 5 fixed salts ('', draw-01..04) and the salts of earlier draws (survey-*, swap-*). No new salts.

## 1. Offset between local GM and public scores

R(k) at N = 102,400 shots, log2_delta -128 (verifier's own functions): k=0 1.191260, k=1 1.196731, k=2 1.201388.

| set | chem ratio | invsqrt ratio | dqi ratio k=0 | GM k=0 | GM k=1 | GM k=2 | public | implied dqi ratio | implied R |
|---|---|---|---|---|---|---|---|---|---|
| ours 33.62344 | 13.73576 | 34.55775 | 80.1231 | 33.62936 | 33.57803 | 33.53459 | 33.62344 | 80.0808 | 1.191890 |
| apex 33.63550 | 13.74623 | 34.56681 | 80.1278 | 33.64150 | 33.59016 | 33.54670 | 33.63550 | 80.0849 | 1.191898 |

Both public scores sit at the same factor 0.99947 on the cost product below the local k=0 value (-0.0059 GM).

**Cause (corrected 2026-12-14, after the advisor's note):** our invsqrt reference cost 2,077,880 is wrong. The official value is 2,076,774.233715282 (= 260 x 7,987.593; the Kink notebook's REF, whose dqi 24,439,463,583,672.93 and chemistry 3,355,599,588.316 match ours). Ours came from the paper's rounded C, 260 x 7,988 = 2,076,880, then mistyped as 2,077,880 (results.md line 29; line 145's ratio 34.541 was computed with 2,076,880). Ratio 1.000532 = the whole offset. The advisor's 34.548 is right (2,076,774 / 60,112.00); my "slip" call above was wrong.

With the official constant, k=0 GM: ours 33.62339 (public 33.62344), apex 33.63553 (public 33.63550). Both public draws had 0 dqi failures. Corrected k=1 / k=2: ours 33.57207 / 33.52864, apex 33.58420 / 33.54075. The +0.012 gap is unchanged.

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

## 5. Failure structure (v23_fail_struct.py, 28 draws with per-shot records, 2,867,200 shots, 26 failures)

| error weight | shots | failures |
|---|---|---|
| 16 | 3 | 3 |
| 17 | 2 | 2 |
| 18 | 9 | 0 |
| 19 | 21 | 0 |
| 20-26 | 85,888 | 0 |
| 27-29 | 558,631 | 3 |
| 30-35 | 2,222,646 | 18 |

- Two classes. Weight <= 17: 5 of 5 shots fail, on three different files (3fb3bafb, de246c6a), so every sampled shot of weight 16-17 fails (deterministic). Weight >= 27: 21 failures in 2.78M shots (~7.5e-6 per shot), spread over weights 27-35 with no peak. Weights 18-26: 0 in ~86k.
- Rates per draw (102,400 shots): low-weight class ~0.18, high-weight class ~0.75.
- Common to all 26: value errors, all 70 syndrome registers wrong (389-442 of 840 bits), 0 dirty ancillas, error positions spread over the whole range (min 1-646, max 3,509-4,091), no repeated error value.
- Ceiling of a fix for the low-weight class only: 0.18 x 0.05 = +0.009 GM per draw, break-even fix cost ~250 mean Toffolis. No feature found that separates the high-weight failures from passing shots of the same weight.

### 5a. Correction to section 5 (selection bias)
Per-shot records exist only for draws chosen because they had failures (5 zero-failure draws have none), so section 5's shot totals over-represent rare failing shots: weight 16 shows 3 shots against 0.37 expected. Unbiased rates come from the verifier's sampling law (optimal_dqi_weights squared, m 4095, max_errors 35): P(weight <= 15) = 3.0e-8 (0.003 per draw), P(16) = 1.28e-7, P(17) = 6.14e-7, P(18) = 2.70e-6, P(19) = 1.09e-5. Weight <= 17: 7.7e-7 per shot = 0.078 per draw. With 5 of 5 sampled weight-16/17 shots failing, the low-weight class is ~0.08 failures per draw (fix ceiling ~+0.004 GM); the high-weight class carries the rest (~0.92 of 1.0 per draw). Edge observed between weight 17 (5/5 fail) and 18 (0/9); not readable from the circuit (unlabelled native gates). Stopped here.

### 5b. Correction to 5a (2026-12-15)
5a blames selection bias for the excess of weight 16-17 shots. That is mostly wrong: the 28 recorded draws include 7 zero-failure v51 draws, and only 5 of 33 draws lack records. Expected weight <= 17 shots: 2.2 in 28 draws, 2.6 in 33; observed 5 (P about 7% and 12%). The excess is mostly luck. The 0.078 per draw stands: it is computed from the verifier's sampling law, not estimated from the counts, and it caps this class's failure rate.
