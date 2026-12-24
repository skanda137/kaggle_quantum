# v41 checks — adoption of the public 33.94667 set (aeb4a965), 2026-12-24

Scripts: `v41_stage.sh` (step 1), `v41_adopt.sh` (steps 2, 3, 5), `v41_follow.sh` (new-draw failures), `v41_gm.sh` (GM table, via `v37_gm.py`); `own/dqi/v41_dqi_share.{cpp,sh}`. Outputs: `~/qcc/build/pub_33946/` (download.zip, unz/, v/), `~/qcc/runs/v41/` (adopt.log, follow.log, replay_*.json, targets_33946.json, share_*.log), `~/qcc/runs/dqi_fail/p33946_f49a1192_draw-0{1,3,4}.json`. Tags: **[measured]** = read from a run on disk; **[derived]** = computed from measured numbers.

Source: the public notebook "QCC Phase Checks and Shorter XOR Networks" (Atakan Aldemir; read as JSON text only, sha256 aa69ecc4…, never executed). Its output zip was downloaded by the user.

## 1. Files

Zip `Downloads\submission.zip`, 92,921,107 B, sha256 **aeb4a9650b2167e71a88c00c2dc7313d9d256e86bc66aecdda04f254de70f25f**. Copied to `~/qcc/build/pub_33946/download.zip` (sha re-checked) and extracted with path checks [measured].

| member | sha256 | vs be07f825 |
|---|---|---|
| `invsqrt.kmb` | 064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb | same |
| `dfthcsos/submission.npz` | 0fd9ad9c1d4ad2d4a29a2347d23c9231e0cbb806f90de6d29512e3166f3d3881 | same |
| `dqi.kmb` (1,002,128,979 B) | f49a11922191ac96babec2aff5e42f61efa242c877b688cd8ce1cdfeb6e23170 | new (was 8cc4841a) |
| `dfthcsos/angle_k_0..14.kmb` | k0 5a6210db, k1 80d6f1b9, k2 1ba887c0, k3 bf0ec367, k4 77c33af4, k5 76f65d82, k6 f8745e6c, k7 47bdc9a0, k8 8c61b5f7, k9 3337cf74, k10 be870496, k11 66fe6735, k12 a10d5726, k13 191737e1, k14 bfbe0239 | all 15 new |

## 2. DQI adoption checks on f49a1192

**Replay of the 35 known failing inputs** (original inputs and simulator seeds, `identity_test.py`) [measured]: it fails **12**, exactly the 12 that 8cc4841a and a245d193 fail (checks_v37 §3).

| inputs | n | fail on f49a1192 |
|---|---|---|
| 3fb3bafb's | 15 | 2 (survey-07 b157 s92, draw-04 b221 s181) |
| 568a1a59's | 3 | 0 |
| b183c793's | 3 | 0 |
| de246c6a's | 5 | 3 ('' b315 s12, draw-02 b349 s94, draw-03 b182 s144) |
| ecf0e293's (1 phase, 1 value) | 2 | 0 (the phase input passes) |
| a245d193's | 2 | 2 |
| 8cc4841a's | 5 | 5 |
| **total** | **35** | **12** |

**Its own 5 fixed draws** (official verifier on the saved file) [measured]: value failures 0 / 1 / 0 / 1 / 1, phase errors 0 in every draw. Per-shot records gated against the official totals (`v23_collect.py`):

| draw | batch | shot | kind | error weight | fails on f49a1192 (control) | fails on 8cc4841a | fails on a245d193 |
|---|---|---|---|---|---|---|---|
| draw-01 | 141 | 204 | value | 32 | yes | yes | yes |
| draw-03 | 157 | 26 | value | 31 | yes | yes | yes |
| draw-04 | 303 | 57 | value | 23 | yes | yes | yes |

- **New failing inputs:** none. Every failure of f49a1192 also fails on 8cc4841a and a245d193, and on the 35 known inputs it fails exactly what they fail [measured].
- **Failure rate:** f49a1192 had 3 in 5 draws (0.6 per draw). Pooled over the three files' 15 fixed draws, which share one failure set, it is 10 in 15 = 0.67 per draw, against the earlier 0.7 [derived].

| dqi sha | qubits | mean Toffolis (5 draws) | static Toffoli-like | failures '' / d1 / d2 / d3 / d4 | phase errors |
|---|---|---|---|---|---|
| **f49a1192 (new)** | 900 | **315,578.9** | 317,453 | 0 / 1 / 0 / 1 / 1 | 0 |
| 8cc4841a (be07f825) | 900 | 315,663.4 | 317,537 | 0 / 2 / 2 / 1 / 0 | 0 |
| a245d193 (hybrid) | 900 | 315,697.0 | — | 0 / 1 / 0 / 0 / 1 | 0 |

f49a1192 runs 84.5 fewer mean Toffolis than 8cc4841a [derived].

## 3. Official verifiers, all three saved files, 5 fixed salts [measured]

- **Chemistry:** PASS ×5. Cost 243,995,920.296 on every salt, identical to be07f825: 12,856 Toffolis, 405 qubits, 3,217 loader Toffolis per pass, λ_eff 46.8620926, error_1 = error_2 = 0.019999999. The rewritten loaders load the same words.
- **invsqrt:** PASS ×5. Every salt is equal to be07f825's output (same bytes). Cost 58,597.44, worst err/tol 0.99874.
- **dqi:** PASS ×5, as in §2.

GM (`v37_gm.py`; R(n) from the verifier's own functions, checked against each output) [derived]:

| dqi | GM 0 fail | GM 1 fail | GM 2 fail | GM at own rate | GM at the pooled 0.67/draw |
|---|---|---|---|---|---|
| **f49a1192 (new set)** | **33.94663** | 33.89483 | 33.85098 | 33.91687 (0.6) | ≈33.912 |
| 8cc4841a (be07f825) | 33.94361 | 33.89180 | 33.84796 | 33.89528 (1.0) | ≈33.909 |
| a245d193 (hybrid) | 33.94240 | 33.89060 | 33.84676 | 33.92228 (0.4) | ≈33.908 |

The 0-failure value 33.94663 matches the public 33.94667 (the '' draw was clean). The gain over be07f825 is +0.0030 at every failure count [derived].

## 4. Adoption

Rule: fails no input outside the known list, 0 phase errors, a cost gain, and every failure in its own draws also fails on 8cc4841a. **All met: ADOPTED** [derived].

Copied to `C:\Users\HP\kaggle_finals\submission_33946.zip`, sha256 **aeb4a9650b2167e71a88c00c2dc7313d9d256e86bc66aecdda04f254de70f25f** (re-hashed after copy) [measured].

Finals, per the advisor: the new set (aeb4a965, dqi f49a1192) plus submission 22 (be07f825, dqi 8cc4841a), dropping the hybrid (23). The two DQI files differ in bytes, so their draws are independent, though they share one failure set.

## 5. Product-sharing scan on f49a1192 [measured]

267,414 unconditioned CCX (= 8cc4841a's 267,498 − 84) and 3,779 repeat products. **0 movable** (HMR on the pulled-back set 2,484, CZ 854, Toffoli control 441). 0 products sit in one wire or the XOR of two. The notebook took all 84.

## 6. Also this round (before the brief)

- Whole-file sharing on 8cc4841a: 84 movable = the public 84, which validates the search (`v41_dqi_share`).
- invsqrt 064a11bf exhaustive scan (`own/invsqrt/v41_inv_scan`, every x × 16 seeds): the mean of 1,388.655 matches the verifier. Never-fires, control-never-0, AND-equals-wire and uncompute are all 0.
- 34.0 from 33.94663 still needs +0.053 GM (≈1,480 DQI Toffolis, ≈7.7 invsqrt Teq or ≈60 chemistry Toffolis). No named lead remains.
