# v37 checks — hybrid verified by identity, DQI replay on 8cc4841a, rotations rerun, 2026-12-24

Scripts: `v37_replay_s7.sh`, `v37_inv_probe.py`, `v37_inv_drop.py`, `v37_inv_rot.sh`, `v37_gm.py`. Run outputs are in `~/qcc/runs/v37` (logs `replay_s7.log`, `rot.log`; tables `drop_all.tsv`, `drop_w{0..3}.tsv`; replay JSONs). Tags: **[measured]** = read from a run on disk; **[derived]** = computed from measured numbers; **[assumed]** = not checked.

## 1. The hybrid's 3 files, and where each passed on the 5 fixed salts

Hybrid zip `~/qcc/build/hybrid_20261224/submission.zip`, sha256 d7b414bf4f830850b78445feb975697d8ed2080df1c082173a83020e781d2d66 [measured].

| file in the hybrid | full sha256 | passed on '' / draw-01..04 | evidence |
|---|---|---|---|
| `invsqrt.kmb` | 064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb | PASS ×5, run on the hybrid's own saved file [measured] | `~/qcc/build/hybrid_20261224/v/invsqrt_*.json`; equal field for field to `~/qcc/dl/s7_20261224/v/invsqrt_*.json` (the new set). Not in `results.md` before this round: logged now in "## v36" |
| `dfthcsos/` (15 loaders + `submission.npz` 0fd9ad9c1d4ad2d4a29a2347d23c9231e0cbb806f90de6d29512e3166f3d3881; loader shas in `checks_v36.md`) | as listed | PASS ×5, run on the hybrid's own saved files [measured] | `~/qcc/build/hybrid_20261224/v/chem_*.json`; equal to `~/qcc/dl/s7_20261224/v/chem_*.json`. Logged now in "## v36" |
| `dqi.kmb` | a245d193675198e073675895a0bff2b2877d027625ad53ed8438a9f6113d5cb1 | '' PASS on the hybrid's file [measured]; draw-01..04 PASS on the same bytes in v31 [measured], carried over by identity [derived] | `results.md` line 444 ("All 15 official runs on the 5 fixed salts PASS … dqi value failures 2 in 5 draws"); per-salt table in `checks_v31.md` §B7; JSONs `~/qcc/dl/s5_20261223/v/dqi_*.json` |

Why identity is enough: the DQI verifier seeds from the circuit's own sha256 plus the salt (verify_submission_dqi.py:24–26, `_initial_seed` at :300–304). The hybrid's salt-'' DQI output equals the v31 one field for field, and so do all 10 chemistry and invsqrt outputs against the new set's [measured]. The hybrid verification run was stopped during DQI draw-01, after 11 of 15 outputs; the 4 missing DQI draws are the v31 ones. **The hybrid is verified by identity.**

## 2. The count: 8 finished, and 7 left, not 6

When the run was resumed after the WSL restart, 8 outputs were complete: chem and invsqrt on '', draw-01, draw-02, draw-03 [measured, file listing]. Chem draw-04 had started at 23:50:14 and was killed by the restart, leaving a 0-byte `chem_draw-04.json.tmp`, so it had to run again. So 7 were left: chem draw-04, invsqrt draw-04 and DQI ×5. I wrote "the last invsqrt salt and the five DQI salts" (6) and left out the chem rerun. 8 + 7 = 15.

## 3. DQI failing-input replay on 8cc4841a

Script `v37_replay_s7.sh`; log `~/qcc/runs/v37/replay_s7.log`. All four dqi files were checked by sha256 before use [measured].

**The list size: 26 or 28 is now 30.** `~/qcc/runs/v23/targets.json` holds 26 inputs (15 from 3fb3bafb, 3 from the swapped copy 568a1a59, 3 from v51 b183c793, 5 from de246c6a). `~/qcc/runs/v25/targets_new.json` adds ecf0e293's 2 (one phase, one value), which makes 28. `~/qcc/runs/v32/targets_s5.json` adds a245d193's 2, which makes 30. "26" in `results.md` (v23, v25) and "28" in `checks_v31.md` were both right when written [measured]. 8cc4841a's own failing draws add 5 more (`~/qcc/runs/v37/targets_s7.json`, gated against the official totals by `v23_collect.py`). That is 35 inputs in all.

8cc4841a's own failing inputs, from per-shot records of its fixed draws [measured]:

| draw | batch | shot | kind | error weight |
|---|---|---|---|---|
| draw-01 | 372 | 3 | value | 32 |
| draw-01 | 394 | 159 | value | 30 |
| draw-02 | 280 | 185 | value | 34 |
| draw-02 | 332 | 97 | value | 30 |
| draw-03 | 397 | 71 | value | 28 |

Replay, original inputs and simulator seeds (`identity_test.py`) [measured]:

| inputs | n | fail on 8cc4841a | fail on a245d193 | fail on de246c6a | fail on 3fb3bafb |
|---|---|---|---|---|---|
| 3fb3bafb's | 15 | 2 (survey-07 b157 s92 w16, draw-04 b221 s181 w16) | the same 2 (v32) | 15 (v23) | 15 |
| 568a1a59's | 3 | 0 | 0 | 3 | 3 |
| b183c793's | 3 | 0 | 0 | 3 | 3 |
| de246c6a's | 5 | 3 ('' b315 s12 w17, draw-02 b349 s94 w16, draw-03 b182 s144 w17) | the same 3 | 5 | 5 |
| ecf0e293's (1 phase, 1 value) | 2 | 0 | 0 | 1 (the value input, draw-04 b268 s197; v25) | 1 (same) |
| a245d193's | 2 | **2** | 2 | 0 | 0 |
| 8cc4841a's own | 5 | 5 | **5** | 1 (draw-02 b280 s185 w34) | 1 (same) |
| **total** | **35** | **12** | **12** | | |

- **8cc4841a and a245d193 fail exactly the same inputs:** all 35, with no input that separates them [measured].
- **New failing inputs:** relative to apex and the original, 8cc4841a has the same 6 "new" ones a245d193 has (a245d193's 2, plus 4 of its own 5) [measured]. Relative to a245d193 it has none.
- **Phase errors:** 0 in its 5 draws, and it passes the known phase input (ecf0e293 draw-01 b260 s66) [measured].
- **Adoption:** 8cc4841a meets the adoption rule exactly as a245d193 did in v31 [derived].
- **The 5-vs-2 gap is draw luck.** Every failure in the fixed draws (8cc4841a 5, a245d193 2) fails on both files. Each file's draws are seeded from its own sha256, so the two files sampled different inputs. On the inputs both were given, they behave the same. That is the same finding as v23 for apex vs the original [derived].
- **Failure rate:** pooled over the two files' 10 fixed draws, it is 7 failures in 10 draws, 0.7 per draw (Poisson 95% roughly 0.28–1.44) [derived].

Per dqi file, with the new set's chemistry and invsqrt (`v37_gm.py`; R(n) from the verifier's own functions and checked against every output's R) [derived from measured costs]:

| dqi sha | qubits | mean Toffolis (5 draws) | failures '' / d1 / d2 / d3 / d4 | phase errors | GM 0 fail | GM 1 fail | GM 2 fail | GM at own measured rate | GM at the pooled 0.7/draw |
|---|---|---|---|---|---|---|---|---|---|
| 8cc4841a (new set) | 900 | 315,663.4 | 0 / 2 / 2 / 1 / 0 | 0 | 33.94361 | 33.89180 | 33.84796 | 33.89528 (1.0/draw) | **33.90882** |
| a245d193 (hybrid) | 900 | 315,697.0 | 0 / 1 / 0 / 0 / 1 | 0 | 33.94240 | 33.89060 | 33.84676 | 33.92228 (0.4/draw) | 33.90761 |
| de246c6a (apex dqi, the advisor's "B") | 900 | 316,096.1 | 2 / 0 / 2 / 1 / 0 | 0 | 33.92811 | 33.87633 | 33.83250 | 33.87981 (1.0/draw) | — (different failure set) |

**Consequence:**
- At equal failure rates, 8cc4841a is ahead of a245d193 by 33.6 mean Toffolis, about +0.0012 GM on every failure count [derived]. The v36 reason to prefer the hybrid (2 vs 5 failures) does not survive this replay.
- de246c6a fails a different input set (it passes 4 of 8cc4841a's 5 and both of a245d193's, and fails ecf0e293's value input, which both of them pass), so its draws are independent of the other two. a245d193 and 8cc4841a share their failing inputs, but not their draws, because each file's draw comes from its own sha256.

## 4. What one phase error does (verifier quotes)

`verify_submission_dqi.py` (official, unmodified, sha f14274bc…):

- :13–16 "With `k = value_errors + phase_errors` failed shots out of `N = num_shots`, the one-sided Clopper-Pearson upper bound `eps_plus` … must satisfy `eps_plus < 1/16`, and the score is `R(eps_plus) * Q^2 * T`"
- :389–390 `val_err = reg_diff.any(axis=0) | junk.any(axis=0)` / `phase_err = (phase_flipped ^ phases) & ~val_err`
- :406–414 `total_errors = value_errors + phase_errors` … `eps_plus = clopper_pearson_upper_bound(total_errors, num_shots, …)` / `if eps_plus >= 1 / 16: raise AssertionError(…)`

So one phase error is one failed shot, exactly like a value error, and a shot is never counted as both (`& ~val_err`) [measured, code]. The file is rejected only when the total pushes `eps_plus` to 1/16. With N = 102,400 shots, that takes 5,414 failed shots (5,413 gives eps_plus 0.062496) [derived with the verifier's own function]. The "0 phase errors" adoption check is our own rule, because a phase error was the sign of ecf0e293's systematic bug (v25). The verifier has no such rule.

## 5. Rotation drop test, rerun on the hybrid's invsqrt

- **Circuit tested:** 064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb, `~/qcc/build/hybrid_20261224/files/invsqrt.kmb`, with the sha checked by `v37_inv_probe.py` and stored in `probe_hybrid.npz` [measured]. The v36 probe (`~/qcc/runs/v36/probe_new.npz`, which recorded no sha) has identical E, V and angles, so the v36 test was on the same circuit [measured].
- **Probe vs verifier:** worst error/limit 0.998744 at x = 957 and eps 2.3043e-13, the same as the verifier (0.9987437, worst_x 957, rotation_eps 2.304299e-13) [measured]. The verifier gives worst error/limit 0.99874 on each of the 5 fixed salts (`checks_v36.md`) [measured].
- **Status of the v36 results:** k = 16 and 25–32 were measured in v36. The other 24 were **unproven** in v36 (no per-k output saved), and all 33 are now measured below.
- **Numerical fix:** per-problem scale SC = min(2^-20, 1e6 / max|E_k|), kept from v36. Every LP below finished `optimal`, and in each case the LP bound and the margin reached on all 3,133,452 x agree within 1e-6 relative [measured].
- **Controls:** drop nothing and refit all 33 plus the constant gives 44,650,119 units, against the file's 44,650,118 (v36's refit gave 44,650,116), so the solver reproduces the optimum [measured]. k = 16 and k = 25–32 reproduce v36 `drop_rest.txt` exactly [measured].

Feasible means margin > 0, which is the same as worst error/limit ≤ 1. Units are 2^-64 turn.

| k | angle (half turns) | LP status | best margin (units) | worst err / limit | feasible |
|---|---|---|---|---|---|
| 0 | +2.000000 | optimal | -1,015,496,920 | 2.612 | no |
| 1 | +2.000000 | optimal | -17,128,215,655 | 28.41 | no |
| 2 | +1.999999 | optimal | -4,397,983,986,681 | 7081 | no |
| 3 | +2.000000 | optimal | -274,815,054,839 | 443.2 | no |
| 4 | +1.999756 | optimal | -1,125,899,822,072,901 | 1.813e+06 | no |
| 5 | +1.999985 | optimal | -70,368,676,268,813 | 1.133e+05 | no |
| 6 | +1.937500 | optimal | -288,230,371,673,950,912 | 4.64e+08 | no |
| 7 | +1.996094 | optimal | -18,014,406,711,100,548 | 2.9e+07 | no |
| 8 | +1.968750 | optimal | -144,115,188,042,307,216 | 2.32e+08 | no |
| 9 | +1.998047 | optimal | -9,007,204,583,554,372 | 1.45e+07 | no |
| 10 | +2.000000 | optimal | -462,493,733 | 1.738 | no |
| 11 | +2.000000 | optimal | -8,525,409,483 | 14.65 | no |
| 12 | +2.000000 | optimal | -2,198,960,775,149 | 3541 | no |
| 13 | +2.000000 | optimal | -137,374,482,020 | 222 | no |
| 14 | +1.999878 | optimal | -562,949,885,446,505 | 9.063e+05 | no |
| 15 | +1.999992 | optimal | -35,184,309,449,570 | 5.665e+04 | no |
| 16 | +2.000000 | optimal | -65,427,629 | 1.104 | no |
| 17 | +1.984375 | optimal | -72,057,620,500,250,096 | 1.16e+08 | no |
| 18 | +1.999023 | optimal | -4,503,599,403,153,479 | 7.251e+06 | no |
| 19 | +2.000000 | optimal | -203,017,215 | 1.323 | no |
| 20 | +2.000000 | optimal | -4,234,053,740 | 7.731 | no |
| 21 | +2.000000 | optimal | -1,099,457,000,414 | 1771 | no |
| 22 | +2.000000 | optimal | -68,660,834,485 | 111.4 | no |
| 23 | +1.999939 | optimal | -281,474,902,830,663 | 4.532e+05 | no |
| 24 | +1.999996 | optimal | -17,592,129,109,817 | 2.832e+04 | no |
| 25 | +1.875000 | optimal | -576,460,744,046,975,040 | 9.281e+08 | no |
| 26 | +1.992188 | optimal | -36,028,821,221,661,432 | 5.8e+07 | no |
| 27 | +1.999512 | optimal | -2,251,799,726,179,908 | 3.625e+06 | no |
| 28 | +2.000000 | optimal | -2,085,506,144 | 4.33 | no |
| 29 | +2.000000 | optimal | -549,691,403,638 | 885.8 | no |
| 30 | +2.000000 | optimal | -34,292,518,175 | 56.08 | no |
| 31 | +1.999998 | optimal | -8,796,025,959,781 | 1.416e+04 | no |
| 32 | +1.999969 | optimal | -140,737,439,608,626 | 2.266e+05 | no |
| base | - | optimal | 44,650,119 | 0.9987 | yes |

(`base` = the control, nothing dropped.) [measured, `~/qcc/runs/v37/drop_all.tsv`]

- **Result:** **no single rotation can be removed** [measured]. The closest is k = 16, at 1.104 × the limit.
- **Saved-file verification (brief step 4):** not run, because no removal is feasible, so no file was built.
- **Pairs:** every pair is infeasible [derived]. Dropping {k, j} is dropping k with angle j forced to 0, a restriction of the single-k problem, so its best margin is no larger than drop-k's, which is negative for every k.
- **Not searched [assumed irrelevant]:** refits that use the mod-1-turn wrap other than by whole-turn shifts of single angles.

## 6. invsqrt baseline: 59,153 or 59,182

Official verifier outputs, salt '' [measured]:

| set (zip sha) | invsqrt sha | Q | mean Toffolis | T base | rotations | rotation eps | Toffoli-eq | cost | worst err/tol |
|---|---|---|---|---|---|---|---|---|---|
| 33.82 (69bc45e5) | 823de962… | 36 | 1,405.24957 | 1.0 | 33 | 2.05639e-13 | 1,643.93424 | 59,181.6325 | 0.99981 |
| 33.83 (edb5f77c) | d7c2b757… | 36 | 1,405.24990 | 1.0 | 33 | 2.31384e-13 | 1,643.14837 | 59,153.3413 | 0.99874 |
| 33.94 (be07f825) = hybrid | 064a11bf… | 36 | 1,388.65563 | 5.49996 | 33 | 2.30430e-13 | 1,627.70663 | 58,597.4386 | 0.99874 |

- **Both numbers are right, for different files.** 59,181.63 belongs to the 33.82 set and 59,153.34 to the 33.83 set. The 33.94 set was compared with the 33.83 set (edb5f77c), its immediate predecessor, so 59,153 is the right baseline for "+0.107 GM" [measured].
- **Where "16.5" came from:** it was the drop in mean Toffolis per shot, not in Toffoli-equivalents. The drop is 1,405.24990 → 1,388.65563 = 16.594 (the census model gave 16.54). Toffoli-equivalents fell only 15.442, because T base rose by 4.49996 T = 1.125 Toffoli-eq (T_PER_TOFFOLI = 4, verifier :65). The rotation cost added another 0.027 (eps 2.3138e-13 → 2.3043e-13). 16.594 − 1.125 − 0.027 = 15.442 [derived]. The report's error was calling a Toffoli count a saving in Toffoli-equivalents.
- **The 33.942 prediction uses no baseline.** It is the hybrid's own measured costs (58,597.44 invsqrt, 243,995,920.30 chem, a245d193 dqi). The measured hybrid GM on salt '' is 33.94225 [measured]. So "only 59,182 reproduces 33.942" does not hold.
