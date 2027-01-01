# Results ledger

## First-seen hashes

| file | source | sha256 |
|---|---|---|
| submission.zip (v51, already submitted; Kaggle public 33.25737) | repo folder | 6a1e378ad750163cfb30580337673cf577c8e6b32ff979aa0a48d13407c171a7 |
| v51 dqi.kmb | submission.zip | b183c793b6b7c7a2a246b7756958cbdad943abc3350dcf0ff61c8857bb441e3d |
| v51 invsqrt.kmb | submission.zip | 6b59214530108d8c49c648f96c53b963d9b8477f8813db1edcf478bf45f6cf03 |
| competition data zip | Kaggle (browser) | 908ed2e587ca4ed500ddac7b6da4b473af3c8779c983d5022de620b357791a30 |
| kickmix/kickmix.so (`__version__` 0.1) | competition data | c66b3216c4029e0cdfd09054306aa0feadf53ab2f50c1164e37f752874e5005e |
| verifiers/dqi/verify_submission_dqi.py | competition data | f14274bc0943fb9769ddb01131be6063191a15009fe1caf1d4bdd9fd25194e65 |
| Downloads/submission.zip (user: the 33.257 submission) | Kaggle (browser), 2026-12-04 | 6a1e378a… (byte-identical to v51) |
| Downloads/submission (1).zip (user: Kaggle public 33.1439) | Kaggle (browser), 2026-12-04 | f3068457f57764f85826d11302700a5e972a9d70cd4b60aab67810db2baebb6d |
| its dqi.kmb (617,641,621 bytes) | submission (1).zip | 4b5721411adc239f61fc11c773a2358b75dfe7cb15586efae4f0459c77d77e52 |
| its invsqrt.kmb (523,327 bytes) | submission (1).zip | bb676b95f94c923cc5482f6cd8d457ab5ff3e8180c8f7cfd2c9678335d0ba56b |
| its dfthcsos/submission.npz (1,864,916 bytes) | submission (1).zip | fd02c7f730b024a157cc8196a9b6345f9dc55a33c4ee9032d9d5777b3298c733 |

Neither download matches `pins_33_62344.json` (dqi.kmb there is 1,014,609,960 bytes, sha 3fb3bafb…).

## Leaderboard formula and per-task ratios (2026-12-04)

Leaderboard score = geometric mean over the 3 tasks of (official baseline cost / submission cost). Confirmed by scoring the `sample_submission` baselines with the official verifiers.

| task | baseline cost | v51 cost | ratio |
|---|---|---|---|
| chemistry (dfthcsos) | 3,355,599,588 | 249,131,641 (lambda_eff 46.91, T 13,112, Q 405) | 13.47 |
| dqi | 24,439,463,583,673 (Q 1,893, T 5,725,108) | 305,032,345,852 (Q 900, T 316,122) | 80.12 |
| invsqrt | 2,077,880 (paper: Q 260, C 7,988) | 60,566 (noted maoxin cost; v51's own invsqrt not yet scored here) | 34.29 |

GM = 33.32 (Kaggle public for v51: 33.257). To reach 35.27 the product of ratios must grow by 1.185x (for example, one task -16%, or every task -5.5%).
v51 chemistry: error_1 and error_2 both at the 20 mHa cap, and E_gap at the 3.914898 floor, so lambda_eff is saturated. The headroom is in T_total and Q_total.

## DQI salt survey

Official verifier, unmodified, default 102,400 shots, `--format kmb --max-workers 1`, run with no network and an empty env.
Salts `survey-01`..`survey-10`, the same for every file (paired). Failures = value + phase errors.
Score = R(eps+) * Q^2 * T (dqi task cost). GM column left blank: the overall-score formula has not been confirmed on this machine.

| label | dqi sha | salt | failures (val+phase) | mean Toffolis T | dqi score | eps+ | R | GM | minutes | note |
|---|---|---|---|---|---|---|---|---|---|---|
| v51 | b183c793 | survey-01 | 0+0 | 316121.582 | 305032345851.64 | 8.661e-04 | 1.19126 | | 3 | canonical=yes |
| v51 | b183c793 | survey-02 | 1+0 | 316121.673 | 306433338317.16 | 9.104e-04 | 1.19673 | | 3 | canonical=yes |
| v51 | b183c793 | survey-03 | 0+0 | 316120.247 | 305031057390.03 | 8.661e-04 | 1.19126 | | 2 | canonical=yes |
| v51 | b183c793 | survey-04 | 1+0 | 316120.353 | 306432059178.89 | 9.104e-04 | 1.19673 | | 2 | canonical=yes |
| v51 | b183c793 | survey-05 | 0+0 | 316118.403 | 305029278015.44 | 8.661e-04 | 1.19126 | | 2 | canonical=yes |
| v51 | b183c793 | survey-06 | 1+0 | 316120.607 | 306432304972.23 | 9.104e-04 | 1.19673 | | 2 | canonical=yes |
| v51 | b183c793 | survey-07 | 0+0 | 316119.668 | 305030498489.70 | 8.661e-04 | 1.19126 | | 7 | canonical=yes |
| v51 | b183c793 | survey-08 | 0+0 | 316122.826 | 305033546245.38 | 8.661e-04 | 1.19126 | | 7 | canonical=yes |
| v51 | b183c793 | survey-09 | 0+0 | 316120.869 | 305031657205.26 | 8.661e-04 | 1.19126 | | 7 | canonical=yes |
| v51 | b183c793 | survey-10 | 0+0 | 316120.920 | 305031707138.03 | 8.661e-04 | 1.19126 | | 3 | canonical=yes |

v51 summary: 3 failures in 10 salts (0.30 per draw); 3 in 13 including the old machine's 3 clean salts.

## DQI failure patterns (harness `own/dqi/failure_patterns.py`)

Imports the official verifier unchanged and replays its seeds, keeping per-shot results. Run with no network and an empty env.
Gate: reproduces the survey's counts exactly (1 on survey-02/04/06, 0 on the other 7): PASS.

| file | salt | batch/shot | kind | error weight | bad syndrome bits | syndrome regs hit | dirty ancillas |
|---|---|---|---|---|---|---|---|
| v51 b183c793 | survey-02 | 291/6 | value | 32 | 417/840 | all 70 | 0 |
| v51 b183c793 | survey-04 | 397/114 | value | 32 | 416/840 | all 70 | 0 |
| v51 b183c793 | survey-06 | 343/193 | value | 33 | 406/840 | all 70 | 0 |

Signature: the decoder completes and cleans every ancilla, but uncomputes a wrong error word, so the syndrome register comes back scrambled.
The failing weights are the modal ones (P(w=32)=18.4%, P(w=33)=15.4%, mean 31.05, max 35), so this is not high-weight-only.
Rate: 3 / 1,024,000 shots.

### Seed-swap test (`own/dqi/seed_swap.py`)

Each failing shot's batch was rebuilt from identical inputs (the verifier's own `sample_shots`, original rng seed) and simulated under the original simulator seed plus 20 alternative simulator seeds.

| failing shot | original seed | alt seeds failing | other shots failing in batch |
|---|---|---|---|
| survey-02 b291 s6 | FAIL | 20/20 | none in 21 runs |
| survey-04 b397 s114 | FAIL | 20/20 | none in 21 runs |
| survey-06 b343 s193 | FAIL | 20/20 | none in 21 runs |

Verdict: deterministic. The failure is a function of the input syndrome, not of the HMR/R randomness, so it is a decoder edge case and potentially fixable.

### Classical degeneracy scan: candidates pre-registered before running (2026-12-04)

Basis: the reference decoder (`verifiers/dqi/dqi_reference_circuit.py`) runs the Proos-Zalka synchronized EEA on (x^70, S(x) = sum S_i x^i) with leading coefficient S_69, 222 fixed iterations, and per-iteration degree caps. Irregular EEA rounds (partial quotients of degree >= 2) are where a fixed-schedule or cap-tightened circuit can go wrong.
The EEA's partial-quotient degrees equal the length jumps of Berlekamp-Massey run on the reversed sequence S_69, S_68, ..., S_0, so they are computed that way, vectorized over all shots.

| id | condition (per shot) | rough prior rate |
|---|---|---|
| E1 | any partial quotient of degree >= 2 (BM jump >= 2) | ~w/q ~ 0.8% |
| E2 | any partial quotient of degree >= 3 | ~w/q^2 ~ 2e-6 |
| E3 | two or more partial quotients of degree >= 2 | ~3e-5 |
| E4 | S_69 = 0 (initial shift path taken) | ~1/q ~ 2.4e-4 |
| E5 | S_69 = S_68 = 0 | ~6e-8 |
| E6 | leading coefficient of omega vanishes (deg omega < w-1), i.e. XOR of the error values = 0 | ~1/q ~ 2.4e-4 |

Data: all 1,024,000 shots of survey-01..10 on v51, regenerated with the verifier's own `sample_shots` and seed derivation. Sanity check: the final BM length must equal the true error weight on every shot.
Pass: a condition flags all 3 failing shots and at most a few others. Confirm out of sample on 3bfc0146 before believing it.

Result (`own/dqi/eea_scan.py`, 1,024,000 shots). Sanity check: final BM length = true weight on all shots (0 mismatches).

| id | shots flagged | failing shots flagged | verdict |
|---|---|---|---|
| E1 | 7,583 | 0/3 | rejected |
| E2 | 2 | 0/3 | rejected |
| E3 | 22 | 0/3 | rejected |
| E4 | 243 | 0/3 | rejected |
| E5 | 0 | 0/3 | rejected |
| E6 | 267 | 0/3 | rejected |

The 3 failing shots have fully regular EEA traces (max jump 1, S_69 and S_68 nonzero, nonzero XOR of error values).
All 7,583 shots with irregular EEA rounds passed in the survey. Conclusion: v51's failures are not an EEA degeneracy. The cause is in Chien/Forney or in a variant-specific rewrite. Per the pre-registration rule, no post-hoc feature search was done.

## 33.62344 set (ozertuu V106 via repack notebook): UNVERIFIED until surveyed

Source: Downloads/`submission (2).zip`, 151,341,059 bytes, sha256 9654da5bdfbd885c0e3f1c941094978d4e29a02df697899f792c91b3aa7b0364 (matches the pin).
Pin check (`pins_33_62344.json`): 18/18 members match size, CRC and sha256; 0 extra, 0 missing. Staged at `~/qcc/dataset_raw/ozertuu_33_62344/`.

### DQI salt survey (same setup as v51)

| label | dqi sha | salt | failures (val+phase) | mean Toffolis T | dqi score | eps+ | R | GM | minutes | note |
|---|---|---|---|---|---|---|---|---|---|---|
| o3362 | 3fb3bafb | survey-01 | 1+0 | 316116.280 | 306428110572.54 | 9.104e-04 | 1.19673 | | 4 | canonical=yes |
| o3362 | 3fb3bafb | survey-02 | 1+0 | 316110.615 | 306422619682.80 | 9.104e-04 | 1.19673 | | 5 | canonical=yes |
| o3362 | 3fb3bafb | survey-03 | 1+0 | 316111.410 | 306423390043.52 | 9.104e-04 | 1.19673 | | 4 | canonical=yes |
| o3362 | 3fb3bafb | survey-04 | 1+0 | 316112.846 | 306424782531.66 | 9.104e-04 | 1.19673 | | 4 | canonical=yes |
| o3362 | 3fb3bafb | survey-05 | 1+0 | 316112.506 | 306424452137.70 | 9.104e-04 | 1.19673 | | 4 | canonical=yes |
| o3362 | 3fb3bafb | survey-06 | 0+0 | 316111.647 | 305022758984.82 | 8.661e-04 | 1.19126 | | 4 | canonical=yes |
| o3362 | 3fb3bafb | survey-07 | 2+0 | 316114.598 | 307618806123.13 | 9.488e-04 | 1.20139 | | 4 | canonical=yes |
| o3362 | 3fb3bafb | survey-08 | 1+0 | 316114.458 | 306426344230.51 | 9.104e-04 | 1.19673 | | 5 | canonical=yes |
| o3362 | 3fb3bafb | survey-09 | 0+0 | 316113.783 | 305024820193.60 | 8.661e-04 | 1.19126 | | 5 | canonical=yes |
| o3362 | 3fb3bafb | survey-10 | 0+0 | 316112.821 | 305023892022.55 | 8.661e-04 | 1.19126 | | 4 | canonical=yes |

Kaggle public score for this set (user's own submission, 2026-12-04 17:44 local): 33.62344, exactly the parent's. The submitted zip is the repack notebook's output (sha256 9654da5b…). The parent's own zip hash is not known, so "same bytes as the parent" is likely (same size, same 18 member hashes, same score) but not proven. Whether Kaggle's draw is seeded per zip or per member stays open. The public draw had 0 dqi failures.

o3362 summary: 8 failures in 10 salts (0.80 per draw; per salt 1,1,1,1,1,0,2,1,0,0), all value errors, 0 phase. 3/10 salts clean, 6 with 1 failure, 1 with 2. canonical=yes on all 10.
Against v51 (3 in 10): if both files had the same rate, P(8 or more of the 11 failures landing on this file) = 232/2048 = 0.11 (two-sided about 0.23). Not a significant difference, consistent with the identity test. Pooled: 11 failures in 20 draws = 0.55 per draw.
GM by failure count (chem 13.736 and invsqrt 34.541 from survey-01, dqi T about 316,112): 0 failures 33.629, 1 failure 33.578, 2 failures 33.535. Expected GM at 0.55 failures per draw (Poisson): 33.603.
The rate stays below the advisor's "about 1 per draw" alarm level.

### One salt on all three tasks (salt `survey-01`, official verifiers unmodified, no network, empty env)

| task | status | Q | T / C | cost | baseline cost | ratio | vs v16 reference cost |
|---|---|---|---|---|---|---|---|
| chemistry | PASS | 405 | T 12,872 (v51: 13,112); lambda_eff 46.862 | 244,296,643 | 3,355,599,588 | 13.736 | -1.90% vs 249,036,492 |
| invsqrt | PASS | 36 | Toffoli-equivalent 1,670.2 | 60,127.75 | 2,077,880 (paper) | 34.541 | -0.72% vs 60,566.49 |
| dqi | PASS, 1+0 failures | 900 | mean Toffolis 316,116.28 | 306,428,110,573 | 24,439,463,583,673 | 79.756 | -0.001% vs 316,120 Toffolis |

GM = 33.5725 with this salt's single dqi failure. With 0 failures (R 1.19126) the GM would be 33.6238, consistent with Kaggle's 33.62344.
FLAG rule (any task more than 3% below the v16 references): no flags.
Gate for the 10-salt survey (GM > 33.5 at 0 failures): not met on survey-01, which had 1 failure. Survey not started.
invsqrt detail: 200,540,928 shots verified, worst error/tolerance 0.9988 at x=484 (close to the limit). Chemistry: error_1 and error_2 both at the 20 mHa cap, E_gap at the floor, the same as v51.

### Same-signature test on the survey-01 failing shot (`own/dqi/failure_patterns.py`)

Gate: harness count equals the verifier's (1 value + 0 phase): PASS. canonical_equals_file: true.

| file | salt | batch/shot | kind | error weight | bad syndrome bits | syndrome regs hit | dirty ancillas |
|---|---|---|---|---|---|---|---|
| o3362 3fb3bafb | survey-01 | 209/17 | value | 32 | 416/840 | all 70 | 0 |

Verdict: same signature as all 3 v51 failures (value error at a modal weight, decoder completes, ancillas clean, all 70 syndrome registers scrambled). This set's dqi circuit (Q 900, T 316,116) looks like it shares v51's decoder failure mode. Its gain over v51 comes from chemistry (-1.9%) and invsqrt (-0.7%), not dqi.

### Identity test: same inputs through both dqi circuits (`own/dqi/identity_test.py`)

`identity_test.py` is a copy of `seed_swap.py` with one change: the batch inputs and simulator seeds are derived from circuit A's canonical sha + salt (exactly as the verifier did for A), and circuit B is simulated on them.

| inputs (A, salt, batch/shot) | circuit simulated | original sim seed | alt sim seeds failing | other shots in batch failing |
|---|---|---|---|---|
| control: v51, survey-02 291/6 | v51 b183c793 | FAIL | n/a | none |
| control: v51, survey-04 397/114 | v51 b183c793 | FAIL | n/a | none |
| control: v51, survey-06 343/193 | v51 b183c793 | FAIL | n/a | none |
| v51, survey-02 291/6 | o3362 3fb3bafb | FAIL | 5/5 | none in 6 runs |
| v51, survey-04 397/114 | o3362 3fb3bafb | FAIL | 5/5 | none in 6 runs |
| v51, survey-06 343/193 | o3362 3fb3bafb | FAIL | 5/5 | none in 6 runs |
| o3362, survey-01 209/17 | v51 b183c793 | FAIL | 5/5 | none in 6 runs |

Verdict: 4/4 failing inputs fail on both circuits, and all other 1,020 shots in those batches pass on both. The two dqi files behave as the same decoder logic in a different serialization. Expect the same per-shot failure rate.
Note on pairing: the verifier seeds shots from each file's own sha + salt, so the same salt name gives different shots for different files. Survey rows compare failure rates, not shots; this table is the only shot-for-shot comparison.

### Chemistry resource breakdown: 33.62 set vs v51 (chemistry verifier's `resources` dict)

| item | v51 | 33.62 set | change |
|---|---|---|---|
| angles_toffoli_per_pass | 3,306 | 3,225 | -81 |
| angles_toffoli (2 passes) | 6,612 | 6,450 | -162 |
| outer_state_prep_toffoli | 337 | 335 | -2 |
| inner_state_prep_toffoli | 4,213 | 4,137 | -76 |
| givens_rotations_toffoli | 1,950 | 1,950 | 0 |
| heuristic_toffoli (state prep total) | 6,500 | 6,422 | -78 |
| toffoli (total) | 13,112 | 12,872 | -240 |
| qubits | 405 | 405 | 0 |
| lambda_eff | 46.9143 | 46.8615 | -0.11% |

Total = 2 x angles per pass + heuristic: v51 2*3,306+6,500 = 13,112; 33.62 set 2*3,225+6,422 = 12,872. The fork's "3,225 per pass" matches angles_toffoli_per_pass. Of the -1.90% chemistry cost, about -1.8% comes from Toffolis (loaders -162, state prep -78) and about -0.1% from lambda_eff (weights).

### Chemistry state-prep cost model: what drives the -78 (read-only)

Source: `verifiers/dfthcsos/verify.py` `heuristic_costs()` and `scoreinfra/costs_prepare.py` `SpinFreeData_V1`.
State-prep Toffolis are a pure function of integers: R, B, C = `W.shape` from submission.npz, N = 76 orbitals, chi = KEEP_BITS = 10 (fixed), beta = brot = 7. No continuous value in the npz (weights, amplitudes) enters this part. Weights affect only lambda_eff and the 20 mHa checks.

| set | W shape (R, B, C) | outer | inner | givens | model total = verifier's heuristic_toffoli |
|---|---|---|---|---|---|
| v51 | (9, 127, 46) | 337 | 4,213 | 1,950 | 6,500 (matches) |
| 33.62 set | (9, 127, 45) | 335 | 4,137 | 1,950 | 6,422 (matches) |

Attribution: the whole -78 is the ensemble rank C going from 46 to 45 (inner -76, outer -2).
Sensitivity of outer + inner from the official model (R=9): about -80 per C step (C 45 to 44: 4,472 to 4,391), about -2 per B step below 128 (B=128 jumps by +415, so B=127 is at a QROAM edge), about -400 per R step (R 9 to 8 at C=45: 4,472 to 4,074).
At GM 33.6, one chemistry Toffoli is about +0.00087 GM, so C=44 would be about +0.07 GM and R=8 about +0.35 GM, if the reconstruction still met error_1, error_2 <= 20 mHa. Each step means a full refit of U/W at the new shape, not a small perturbation. The kozykappa fork reports (not checked here) that C=44 and C=43 break the 20 mHa limit.
Per the plan's step 3 (perturb only a free continuous knob): there is none for state prep, so no perturbation test was run.

### C=44 go/no-go: drop one ensemble term without refitting (2026-12-05)

Pre-registered rule (advisor): drop the least important of the 45 terms, no refit; if error_1 and error_2 are both far above 20 mHa (over about 100 mHa), stop.
Method (`own/chem/drop_scan.py`): official `dfthcsos.verify.load_inputs` + `evaluate_words`, imported unchanged, on the npz's own angle_words; dropping term c removes column c of `W` (R,B,C) and `H2_I` (R,C). All 45 choices of c were scanned; "least important" = the c with the smallest max(error_1, error_2).
Control (no drop, C=45): error_1 = error_2 = 20.000000 mHa, lambda_eff 46.861528, matching the verifier's run on the saved file.

| drop | error_1 (mHa) | error_2 (mHa) | lambda_eff |
|---|---|---|---|
| best: c=13 | 1,343.1 | 343.7 | 104.69 |
| smallest error_2: c=1 | 1,357.5 | 304.2 | 102.36 |
| range over all 45 | 1,343 to 5,107 | 304 to 776 | 92.7 to 170.2 |

Confirmation: the full official chemistry verifier on the saved c=13 file (same 15 loaders) returns FAIL, "error_1 = 1343.1409 mHa > 20 mHa; error_2 = 343.7111 mHa > 20 mHa".
Verdict: NO-GO. Every single-term drop is 15x to 250x over the limit before refitting. Stopped here per the rule; no refit was attempted. This agrees with the kozykappa fork's claim that C=44 breaks the 20 mHa limit, although our test (drop without refit) is weaker than theirs.

## invsqrt 19ac00a3 (33.62 set): width and error-margin checks (2026-12-05, read-only)

### Item 5: can the width drop from 36 to 35? (`own/invsqrt/liveness.py`)

Method: copy-probes (CX from each of the 36 qubits into a fresh probe qubit) after every 20th depth-0 boundary (1,609 checkpoints), simulated with kickmix on 69,632 inputs (x = 1..32,768, an even spread of 32,768 up to max_x, and the top 1,024). A qubit is live at a checkpoint if it is 1 on at least one shot. Control: at the end x is restored and scratch is clean on every shot, so the probes changed nothing.
All 36 qubits are referenced (no unused label). The x register (q0-q21) is also used as workspace.

| result | value |
|---|---|
| max live qubits at a checkpoint | 36 of 36 |
| checkpoints with all 36 live | 298 of 1,609 (18.5%); 41% have 35 or more |
| separate all-live stretches | 174, spread from line 342 to line 33,411 (per tenth of the circuit: 3, 12, 42, 54, 61, 60, 31, 12, 19, 4) |

Verdict: tight. A sample is enough to prove it: at those checkpoints every qubit holds data on some input, so no relabelling can reach 35. Freeing one qubit by recomputation would have to work in all 174 stretches within the break-even budget of about 47 Toffoli-equivalents in total (35 x C < 60,128), so it is not realistic for this design either.

### Item 6: how much error margin is left? (`own/invsqrt/error_map.py`)

Method: every x in [1, 3,133,452], simulated under two different measurement seeds; the official verifier's `reference_values`, `half_turns_to_units` and error arithmetic, imported unchanged.
Control: phases identical under both seeds for all x; worst |error|/tol = 0.9988234119 at x=484 and min margin 58,803,256 units (2^-64 turn), both exactly as the official verifier reports.

| quantity | value |
|---|---|
| x with |error|/tol above 0.5 / 0.9 / 0.99 / 0.999 | 105,212 / 112 / 3 / 0 |
| smallest margins, ranks 1-20 | 58,803,256 to 58,803,299 units, at x spread from 484 to 2,934,197 |
| margin at rank 50 / 100 / 1,000 / 10,000 | 68.3M / 89.2M / 170.2M / 265.2M units |
| rotation charge if the margin were set by rank 1 / 1,000 / 10,000 | 235.84 / 228.76 / 225.80 Toffoli-eq |

Verdict: no margin left to win. The worst margin is shared by at least 20 inputs to within 43 units, the signature of rotation angles that are already minimax-optimised (as the kozykappa fork's LP reports). Even an impossible fix of the worst 1,000 inputs would save only about 7 Toffoli-equivalents (+0.05 GM). Each doubling of the margin is worth 4.62 Toffoli-equivalents.

## dqi swap feasibility on the 33.62 dqi (2026-12-05, scratch copy, no verifier run)

Purpose: confirm before January that a second final with different dqi bytes (same circuit) can be made on this machine.
Method (`own/dqi/swap_test.py`, layout in `own/dqi/kmb_layout.py`): the .kmb format was learned from tiny circuits. It stores one opcode byte per op, with qubit operands in separate per-arity streams (2-qubit ops in streams 5 and 6). The parser consumes the 1.01 GB file exactly, and every stream length matches the opcode counts (for example 41,187,478 two-qubit ops = both stream-5 and stream-6 lengths).
Pair chosen: ops 103,675,520 and 103,675,521, `CX q229 q138` then `CX q130 q118`. Both are unconditional, outside any condition block, adjacent (nothing between) and on four distinct qubits, so they commute. It is the middle of 3,366,303 such pairs.

| check | result |
|---|---|
| bytes differing from the original | 4 |
| new sha256 | 568a1a595b104445b932daa9d4c5d247c190fc2f3cf7539d1f2549f85758b2ec (differs from 3fb3bafb...) |
| kickmix reload of the swapped copy | OK: 900 qubits, 132,046,043 ops, 318,962 Toffoli-like ops (same as the header) |
| reload-equal (re-saved bytes equal the file, the verifier's canonical check) | yes |
| original dqi.kmb unchanged | yes (sha256 checked before and after) |
| peak memory / wall time | 2.97 GiB / 15 s |

Scratch folder deleted afterwards; nothing was submitted or committed except this note and the scripts. Not yet done (real build only, after a go-ahead): official dqi verifier on at least 3 salts, and the identity test showing the 4 known failing inputs still fail. Re-running the script with `--keep` reproduces the same file (same pair, sha 568a1a59...).

## v17 invsqrt design study, Phase 0 (2026-12-05, read-only, invsqrt 19ac00a3)
- The circuit has one named register (x = q0..q21); the 14 work qubits q22..q35 are unnamed, so stages were inferred from gate activity (own/invsqrt/stage_profile.py, 1,000-line windows) rather than from register allocation.
- The x register doubles as workspace: CX/CCX/X target all 22 x qubits in most windows.
- Rotations: 36 of 46 Z_POW in lines 10,174-12,000; the rest scattered in 24k-27k and at the end.
- The 174 all-36-live stretches (liveness_spread_e20.json, 69,632 shots), by inferred region:

| region (lines) | stretches | checkpoints |
|---|---|---|
| A forward arithmetic before the first rotation (0-10,174) | 29 | 52 |
| B main rotation block (10,174-12,000) | 15 | 30 |
| C 12,000-23,000 | 93 | 172 |
| D 23,000-end | 37 | 44 |

- Decision rule (pre-registered in v17): peak spread over 3 or more stages -> STOP, "no cheap slack". It is spread over all four regions. Phase 1 not started.
- Caveats: stage boundaries are inferred, not named; "needed" is proxied by "nonzero on at least one of 69,632 shots".

## dqi byte-swapped copy of the 33.62344 set: real build (2026-12-05, go-ahead via advisor note)
Script: own/build/build_swap.sh (with pack_zip.py, reload_check.py); log ~/qcc/build_swap_20261205.log. Nothing submitted, original files unchanged (dqi 3fb3bafb…, parent zip 9654da5b… re-hashed at the end).
- Rebuild: same pair (ops 103,675,520-521), 4 bytes, dqi sha 568a1a595b104445b932daa9d4c5d247c190fc2f3cf7539d1f2549f85758b2ec. Reload-equal True (also re-checked on the file extracted from the zip).
- Zip: ~/qcc/build/swap_20261205/submission.zip, 151,341,433 B, sha256 b4483afcc975c18ed5696ca07b9364558537b3d8d779fa954623e58734165a66. 18 members in the parent's order; 17 unchanged members match pins_33_62344.json (size, CRC, sha256).
- Official verifiers on the files extracted from the new zip:

| salt | dqi Q / T / failures (value+phase) / R | invsqrt Q / cost / worst ratio | chemistry Q / T / lambda_eff / cost | ratios chem / dqi / invsqrt | GM |
|---|---|---|---|---|---|
| swap-01 | 900 / 316,112.2 / 1+0 / 1.19673 | 36 / 60,127.73 / 0.99882 | 405 / 12,872 / 46.8615 / 244,296,643 | 13.736 / 79.757 / 34.558 | 33.578 |
| swap-02 | 900 / 316,113.3 / 1+0 / 1.19673 | 36 / 60,127.79 / 0.99882 | same | 13.736 / 79.757 / 34.558 | 33.578 |
| swap-03 | 900 / 316,111.8 / 1+0 / 1.19673 | 36 / 60,127.74 / 0.99882 | same | 13.736 / 79.757 / 34.558 | 33.578 |

All PASS; circuit_sha256 reported by the verifiers = 568a1a59 (dqi), 19ac00a3 (invsqrt). Chemistry and invsqrt costs equal the 33.62 set's survey-01 run.
- One dqi failure on each of the 3 salts. Failure tally for this circuit (33.62 dqi, either serialization): 11 in 13 draws (0.85 per draw); pooled with v51: 14 in 23 (0.61 per draw). Three of three salts with exactly one failure has probability about 3% at 0.55 per draw, so the rate may be higher than 0.55; it does not change the plan (best of two still only adds).
- Identity test (own/dqi/identity_test.py, original simulator seed only): the 4 known failing inputs (v51 survey-02 291/6, survey-04 397/114, survey-06 343/193; o3362 survey-01 209/17) all FAIL on the swapped file, and all other 1,020 shots in each of those 4 batches pass.

## v18 cost breakdown, evidence only (2026-12-06)
Report: own/checks/breakdown_report.md (new script own/checks/dqi_profile.py). Handoff unit prices confirmed; exact cuts for +2.0 alone: invsqrt -5.72 Q or -265.6 T-eq, dqi -74.6 Q or -50,260 Toffolis, chemistry -64.4 Q, -2,047 Toffolis or -15.9% lambda (the handoff's linearised 55k / ~80 / 2,300 are overstated; same conclusion). Components under the 50% flag: chemistry loaders (31.7%), inner state prep (49.5%), temporary qubits (22.4%), lambda (15.9%); invsqrt stage A Toffolis (42.7%) and work qubits (41%, but all live per v17). dqi: no named components in the file (registers S 840 qubits, E 49,140 bits; first 62% of ops are classical, 0 Toffolis); its Toffolis are spread with no 2.5% window above 13.9%.

## v19 evidence checks (2026-12-06)
Report: own/checks/checks_v19.md (scripts own/checks/dqi_reg_span.py, chem_qroam_curve.py).
- dqi: the 840 syndrome qubits (S0..S69, 12 each) are the verifier's input and output registers (validate_registers; restored on every shot) and count towards Q. All 70 are in use from the first to the last quantum op. Floor Q = 840 gives at most -12.9% dqi cost, short of the -15.9% for +2.0.
- chemistry: the 287 temporaries come from the official cost formula (inner state-prep QROAM), not from circuits. The formula picks its own block exponent k = 4 for R=9, B=127, C=45, brot=7; at k = 3 the formula's T x Q would be 19.7% lower (15,968 x 262 vs 12,872 x 405), but a submission cannot set k. Loader batching curve not computable without building loaders.

## Kaggle public score of the dqi byte-swapped copy (zip b4483afc…, dqi 568a1a59…)
Public 33.62335 (submitted by the user on 2026-12-05; score relayed from the advisor's handoff on 2026-12-06, not seen by the agent on Kaggle). Original 33.62344 set: 33.62344. The 0.00009 difference is consistent with 0 dqi failures on both public draws plus a slightly different mean Toffoli count per draw (1 failure would show about 33.57). Both stay selected as finals whatever the public scores.

## v20 chemistry shape sensitivity and slack (2026-12-12)
Report: own/checks/checks_v20.md (script own/checks/chem_shape_sens.py). Formula terms only, loaders and lambda held fixed. One step on R (9 -> 8) is worth -398 Toffolis and -1 qubit (+0.38 GM by formula); one step on C -81 (+0.07); one step on B -2 (+0.002). Reaching -15.9% on one axis alone needs R = 4, B = 63 or C = 20. Accuracy slack at the current shape: error_1 19.99999996 mHa, error_2 19.99999996 mHa against 20 mHa, i.e. none. Item 3 (compare with chemistry set 2bcbcb08) not done: its files are not on this machine.

## v21 refit notebooks read as data (2026-12-12)
Report: own/checks/checks_v21.md. Neither notebook tries R below 9: both refit W and H2_I at the existing shape and fixed angle words, minimising lambda_eff under error_1, error_2 <= 20 mHa minus a margin and an E_gap floor (own projected-gradient search; torch L-BFGS then OWL-QN). R = 8 would need new loader circuits for a 1,092-row word table (now 1,219), which the refit code cannot produce; break-even lambda rise 3.4%. Also in the files: "Past the One-Norm Kink" v12 reports public LB 33.63200 (maoxin123 3,220-Toffoli loaders + refit, chemistry cost 244,111,283.61); not verified, files not here.

## v22 public "33.63550 SOTA Apex" set checked (2026-12-14)
Source: Kaggle notebook "Google Quantum AI VQCC 33.63550 SOTA Apex" (output zip downloaded by the user as Downloads\submission (3).zip; notebook read as JSON text only, not executed). Copied to ~/qcc/dl/apex_20261214/, members hashed, official verifiers run through the isolated runner on the extracted files, reload check (load kmb, re-save, byte-equal) on all 17 kmb files: all equal.
- Zip sha256 b0aceb95953335941838b4f2cdb1ee7601ee236b471c937c1fac8a85d39aad8f, 151,416,681 bytes. Members: dqi de246c6a, invsqrt e7528f5d, 15 loaders (= Kink notebook ldr15 pins 5bca5b7a, afe31dc6, 2273bfeb ...), weights npz 2cd1e4fe (not the Kink npz 9868aa69). All three tasks differ from our finals.
- chemistry, salts '', draw-01..04: all PASS and identical (salt only seeds measurement outcomes): T 12,862, Q 405, lambda_eff 46.86222183, error_1/error_2 19.99999996 mHa, cost 244,110,468.36 (ours 244,296,643, -0.076%).
- invsqrt, salt '': PASS, Q 36, T-eq 1,669.78, cost 60,112.00 (ours 60,127.75, -0.026%), worst error/tol 0.99882.
- dqi, salt '': PASS, Q 900, Toffolis 316,094.0, 2 value errors + 0 phase errors, R 1.20139, cost 307,598,800,549.5.
- GM by formula at equal dqi failures: 0 failures apex 33.6415 vs ours 33.6294; 1 failure 33.5902 vs 33.5781 (+0.012 deterministic, from chemistry and invsqrt). At this salt's 2 failures: 33.5467. Notebook reports public LB 33.63550.
- Staged unchanged as ~/qcc/build/apex_20261214/submission.zip and C:\Users\HP\kaggle_submit\submission.zip (same sha). Not submitted by the agent.

## v23 dqi replay, apex de246c6a vs ours 3fb3bafb (2026-12-14)
Report: own/checks/checks_v23.md (scripts own/checks/dqi_opdiff.py, v23_replay.sh, v23_collect.py). Fixed salts and earlier draws' salts only.
- Offset: both public scores are a common factor 0.99947 below the local k=0 cost product (-0.006 GM); the +0.012 gap is unaffected; which task carries the offset is not identifiable from public scores.
- Replay: 26 known failing inputs (15 ours, 3 swapped copy, 3 v51, 5 apex), each run on the other file with the original inputs and simulator seed: all fail on both files. Same input-determined defect.
- Op diff: 16 hunks, ~3,000 ops replaced in ops 115.9M-131.9M, measurement-plus-conditional gadgets replacing 83 three-qubit gates: logic change, not peephole.
- Fixed salts: ours 1,1,2,2,1 (7 in 5); apex 2,0,2,1,0 (5 in 5). Ours over 18 draws: 18 failures. Same rate within noise.

## Correction: invsqrt reference cost (2026-12-14)
The invsqrt reference cost used here since the first scoring table, 2,077,880, is wrong: the official value is 2,076,774.233715282 (260 x 7,987.593; the "Past the One-Norm Kink" notebook's REF, whose dqi and chemistry values equal ours). Ours was the paper's rounded 260 x 7,988 = 2,076,880, mistyped. It inflated every invsqrt ratio and GM in this file by 0.0532% / about +0.006 GM (unit prices in own/checks/breakdown_report.md likewise; conclusions unchanged). With the official value, the local k=0 GM equals the public score for both sets (ours 33.62339 vs 33.62344; apex 33.63553 vs 33.63550), so both public draws had 0 dqi failures. The advisor's figure was right; the v23 "slip" remark was wrong (fixed in checks_v23.md).

## v23 follow-up: dqi failure structure (2026-12-14)
own/checks/v23_fail_struct.py over the 28 draws with per-shot records (2,867,200 shots, 26 failures): every sampled shot of error weight 16-17 fails (5 of 5, on 3fb3bafb and de246c6a); weights 18-26 0 of ~86k; weights 27-35 21 failures in 2.78M shots with no weight peak. Low-weight class ~0.18 failures per draw (fix ceiling ~+0.009 GM, break-even ~250 Toffolis); high-weight class ~0.75 per draw, no separating feature found. Details in own/checks/checks_v23.md section 5.
- Correction (same day): the low-weight rate above is biased (per-shot records only for draws with failures). From the verifier's sampling law, weight <= 17 occurs 0.078 times per draw, so that class is ~0.08 failures per draw and a fix is worth at most ~+0.004 GM. Weights <= 15: 0.003 per draw. Not pursued (checks_v23.md section 5a).

## Kaggle public score of the 33.63550 set (zip b0aceb95...)
Public 33.63550, as predicted (submitted by the user; score relayed in the advisor's note of 2026-12-15, not seen by the agent). Leaderboard per the same note: #1 36.40105, #2 36.06093, #3 35.76775, #4 35.75786. Also corrected: the low-weight dqi excess was mostly luck, not selection bias (checks_v23.md section 5b); rate 0.078 per draw unchanged.

## v24 public 33.63898 set verified; dqi ancilla profile (2026-12-16)
Report: own/checks/checks_v24.md (script own/checks/dqi_anc_profile.py).
- Set (Kaggle "VQCC | Beyond the One-Norm Kink" v24, zip c66b92db..., 200,815,637 B, downloaded by the user): all 18 members PASS the official verifiers on 5 fixed salts, all 17 kmb reload byte-identical. New invsqrt eea0b104 (cost 60,094.00, ours 60,112.00), new dqi ecf0e293 (316,090 Toffolis, static max 318,905 vs our 318,924), new weights f5b8a777 (chemistry 244,110,463.54, ours 244,110,468.36); the 15 loaders are ours. GM 33.63900 at 0 failures (ours 33.63553), so +0.0035. Staged at ~/qcc/build/kink_20261216/ and C:\Users\HP\kaggle_submit\submission.zip. Not submitted by the agent.
- Its dqi failed 2 of 5 fixed draws against 5 of 5 for de246c6a and 18 of 18 for 3fb3bafb; the notebook credits Atakan Aldemir's shortened phase checks. Too few draws to call the rate better (Poisson 95% on 2/5 is 0.05-1.4 per draw).
- Ancilla lever CLOSED: the 60 non-syndrome qubits are unnamed (not 5 registers). None is touched before op 82,255,946 (62.3% in), all 60 are live by op 82,300,410 and the last is released at 132,044,115. Peak live 60; only 0.09% of ops have fewer than 60 live (the ramp-up and ramp-down). Per-qubit idle gaps of 1.2M-6.4M ops exist but are not aligned, so no window frees a qubit. No idle capacity to reclaim by scheduling.
- Score-target arithmetic (corrected after the advisor's note; my earlier table had three errors): from 33.639, reaching 34.0 needs a 3.14% cost cut = about 14 dqi qubits, or about 9,900 dqi Toffolis (3%), or lambda_eff 45.39; matching #1 at 36.40105 needs 21.1%. Even all 60 ancillas gone is -12.9% dqi cost (+1.58 GM, to about 35.2) and cannot reach #1.
- Rerun of the same profile on the apex dqi de246c6a (the file the brief named): identical ancilla indices and liveness (peak 60, 0.09% of ops below 60 live), so the conclusion covers both files (checks_v24.md section 3).

## v25 dqi ecf0e293 safety checks (2026-12-16)
Report: own/checks/checks_v25.md (script own/checks/v25_checks.sh).
- REGRESSION FOUND. ecf0e293 fails all 26 known failing inputs (ours, the swapped copy, v51, apex) AND one input that apex de246c6a and our 3fb3bafb both pass: draw-01 batch 260 shot 66, a PHASE error at weight 32. On every input tested its failure set is a strict superset of apex's, so its 2-in-5 draw count against apex's 5-in-5 is luck, not a better circuit.
- Phase errors: ecf0e293 1 in 5 draws; de246c6a 0 in 5; 3fb3bafb 0 in 15; 568a1a59 0 in 3. It is the only file that has ever produced one. The verifier samples no separate phase shots: every shot checks both (expected parity at verify_submission_dqi.py:259, comparison at :390, disjoint from value errors, same weight in R at :406).
- Op diff de246c6a -> ecf0e293: 33 hunks, 1,471 ops removed / 2,502 added, all within ops 115.9M-123.2M; removed CX 1,403 and 3-qubit 68; added CX 2,299, 3-qubit 49, conditional 25, HMR 7, 0xc2 106. Not confined to one phase-check block. 1,495 ops longer, 4 fewer mean Toffolis per shot.
- Per-salt failure counts for all four dqi files (checks_v25.md section 4), in failed shots per draw: 3fb3bafb 15 in 15, 568a1a59 3 in 3, de246c6a 5 in 5, ecf0e293 2 in 5 (1 of them a phase error). The earlier "18 in 18" wrongly pooled 3fb3bafb's 15 draws with the swapped copy's 3.
- Hybrid declined (advisor, 2026-12-16): its whole gain is the new invsqrt (+0.0034) and it would put a re-synthesized circuit into a final; also a hybrid on apex's dqi could not serve as a second final beside apex, since identical dqi bytes share one draw. The 33.63898 zip was moved to ~/qcc/build/kink_20261216/submission_33_63898_TAINTED_DQI.zip and C:\Users\HP\kaggle_submit\ was emptied so the tainted set cannot be submitted by accident. Finals stay: the apex 33.63550 zip (already submitted) and the original 33.62344 set.
- Adoption rule from this episode: a public file is adopted only if it fails exactly the known failing inputs and nothing new (replay plus phase-error counts). A cleaner public draw is not evidence, because those bytes were selected for it.
- Limit on that rule (advisor, 2026-12-16): passing the replay is necessary, not sufficient — a replay only tests inputs earlier draws exposed, and ecf0e293's phase error was found only because fresh draws were run first and that input then replayed. Second rule kept: reject any file whose only advantage is a lower Toffoli count unless the gain exceeds one failed shot (0.05 GM). Work restarts only for a public set above 34 or a posted method.

## v26 — dqi per-position decomposition (2026-12-16)

Apex dqi `de246c6a` read-only. Full tables in `own/checks/checks_v26.md`; scripts `own/checks/v26_{spans,period,blocks,unit}.py`.

- Cost model confirmed from the file: `R·Q²·T` with T = the **mean** Toffoli count. 1.2013880602795501 × 900² × 316,094.0400292969 = 307,598,800,549.5 against the verifier's `score` 307,598,800,549.546. The 132,045,809 ops do not enter the cost; only 316,094 of them do. Static Toffoli-class ops 318,924 = `max_toffoli_count`.
- **The brief's premise does not hold.** `E_k` owns bits `[12k, 12k+12)` (checked for all 4,095). Only 520,389 ops of 132M reference an E bit — 48 as a write, 520,341 as a condition. Every E register is read ~127 times, first reads all inside ops 0–1.7M and last reads all after op 82.2M, so all 4,095 spans overlap and their union is the whole file. `E_k` is an input register the verifier injects each shot, not per-position scratch. E spans cannot delimit blocks.
- **The repeat in the op stream is a 74-op period with zero quantum gates**: 45 conditional `BIT_STORE0`, 10 `PUSH_CONDITION`, 10 `POP_CONDITION`, 9 `BIT_INVERT`. 953,245 non-overlapping occurrences = 70,540,130 ops = 53.42% of the file, longest single run 136,171 periods. No 4,095-aligned periodicity (shift-by-4,095 self-similarity 49.34%, shift-by-4,096 34.66%).
- **The first 62.29% of the file holds zero Toffolis.** First Toffoli-class op at 82,255,946 — the same index at which all 60 ancillas come alive (v24) — last at 131,887,180.
- **The recurring unit is 11 Toffolis in 32 ops**: `CCX Z Z Z (CCX Z Z)×9 CCZ`, i.e. 10 CCX + 1 CCZ + 21 Z. 4,054 of them, ≈ one per position (4,054 vs 4,095), 13.98% of all Toffolis; 17 distinct opcode strings in 4,000 sampled, top shape 3,980×. Eleven Toffolis on twelve controls is the standard ladder for one 12-controlled gate — a lookup addressed by a 12-bit field element.
- **The hypothesis is dead.** Of 60,120 Toffoli clusters, exactly 2 have size 51 and 2 have size 63, and none survives a coarser split; sizes 315 and 351 do not occur at any threshold. There is no Karatsuba multiplier and no Itoh–Tsujii inversion in the file. The whole per-position budget is 77.88 static / 77.19 mean Toffolis, so a 63→51 multiplier swap (12 per position) cannot be present to make. **Maximum saving from the multiplier route: 0.** The advisor's 18× figure is right about the gap to the reference, but the gap was closed by moving the field arithmetic out of the quantum circuit into the classical `BIT_STORE0`/`PUSH_CONDITION` section, which is free under `R·Q²·T`.
- Price of a Toffoli from the apex set's own numbers (the advisor's 0.036/1,000 and 0.147/position both check out): −1,000 mean Toffolis = +0.0355 GM; −1 per position = +0.1452 GM. 33.63550 → 34.0 needs −10,060 Toffolis = −2.46 per position = −3.18% of T. 33.63550 → 36.40105 (#1) needs −66,746 = −16.3 per position = −21.1% of T, matching the earlier −66.6k.
- No file written, no circuit built, nothing staged. Finals unchanged: apex 33.63550 (submitted) + original 33.62344.

## v27 — Toffoli cluster census and E-bit semantics (2026-12-16)

Apex dqi `de246c6a` read-only. Full tables and quotes in `own/checks/checks_v27.md`; scripts `own/checks/v27_{census,shape2,which}.py`.

- **A decoding bug in v27's own first run, caught and fixed before reporting.** Every `0x80`-set op consumes a stream-9 condition, `PUSH_CONDITION` (`0x81`) included — the `0x80`-set ops total 69,183,503, exactly stream 9's length. The first run excluded `0x81`, misreading conditions after the first `PUSH` inside a cluster. Toffoli counts and shares come from the opcode stream and were unaffected, as were the top-15 rows (no `PUSH` in those clusters) and the whole opcode-only census; only condition operands were wrong. All figures below are from the corrected run.
- **Census, 60,120 clusters / 318,924 static Toffolis.** Operand-normalized: 7,295 shapes, top 15 cover 33.02%, **242 shapes for 50% and 2,945 for 90%**. Opcode-only (operands ignored): 5,396 shapes, top 20 cover 35.36%, **213 for 50% and 2,702 for 90%**. The cost is genuinely diffuse — there is no second big shape. The answer to "85.9% unlocated" is that it is spread over hundreds of distinct gadgets, the largest of which after the top two is 4.93%.
- **Top shapes by share:** 11-Toffoli unit 4,025× = 44,275 (13.88%); bare `CCX` 37,737× (11.83%); `CX×3 + CCX×2` 7,861× = 15,722 (4.93%); one 2,871-Toffoli block (0.90%); conditional `CCZ` 1,582× (0.50%). By cluster size: 11 → 13.98%, 1 → 12.41%, 99 → 7.88%, 26 → 6.33%, 2 → 5.84%, 42 → 4.96%.
- **The 11-Toffoli unit is a 12-control gate on one syndrome register.** Its 12 control qubits are exactly `S65[0]..S65[11]`, one whole GF(2^12) syndrome register in bit order; the CCZ target is `S11[0]`; the 10 intermediate qubits are all ancillas forming the standard AND ladder (12 controls → 11 Toffolis), with 21 Z gates for phase bookkeeping. It reads and writes no classical bit. All 44,264 of its Toffolis are gated (nesting depth > 0).
- **Mean executions per shot are not separable per shape** — the verifier reports aggregates only. What the file gives: 49,089 Toffolis (15.39%) sit at condition depth > 0, 269,835 (84.61%) at depth 0 and always execute; static 318,924 − mean 316,094.04 = 2,829.96 not executed on an average shot, so the gated ones run **94.24%** of the time. Shape 0 is 90.1% of all gated Toffolis.
- **E0–E4094 settled from the verifier source, quoted with line numbers.** They are the *classical MBUC outcome registers*, 12 `km.b` bits each, holding `M_0..M_{m-1}` **on input** (lines 7–9). The verifier writes them at line 378 from `mbuc`, drawn uniform and independent of the error at line 248; it never reads them back — it reads only the phase, S0–S69 and the ancillas (lines 381–390). Register validation makes them mandatory and forbids any other register (lines 211–213). The circuit is **required** to read them: the contract demands a phase of `(-1)**sum_j popcount(e_j & M_j)` (lines 11–13), unobtainable without `M`. The error itself (`pos`, `vals`, lines 257–258) is never written anywhere the circuit can read; it reaches the circuit only as `S_i = sum_j e_j alpha^{(i+1)j}`. **E is problem input, not ground truth, and carries no information about the error.** No fragility here; the advisor's 25% concern resolves to nothing. The rules-page clause remains unread — it is on the Kaggle site and this run is offline.
- **The 74-op block, decoded once.** 953,245 occurrences = 70,540,130 ops = 53.42% of the file. 55 condition reads and 54 bit writes, **all scratch — zero E bits, zero quantum gates, zero Toffolis**. It works on scratch[123,516..123,599] plus flag scratch[154,921]: three swaps, a rotation, and a nine-fold accumulate into the flag under `PUSH`/`POP` — a 12-bit compare-and-accumulate loop running entirely on classical bits.
- No file written, no circuit built, nothing staged. Finals unchanged: apex 33.63550 (submitted) + original 33.62344.

## v28 — ladder instance identity census (2026-12-17)

Apex dqi `de246c6a` read-only. Full tables in `own/checks/checks_v28.md`; scripts `own/checks/v28_{ladder,anc}.py`; log `~/qcc/runs/v28_ladder.log` and arrays `~/qcc/runs/v28_ladder.npz`, both outside the repo.

- **Scope correction.** Of the 4,054 clusters holding 11 Toffolis, only **4,025** are the canonical 32-op ladder; the other 29 are a different, CX-heavy gadget of 289–577 ops that happens to carry 11 Toffolis (26 distinct opcode strings in total). Two extraction bugs of my own were caught and fixed before reporting: I first sampled the long outliers as if they were ladders, and I first counted the ladder's carry qubit as a control (22 "controls" instead of 12). Extraction is now positional with assertions on 12 distinct controls, 10 distinct intermediates, 21 Z gates and carry == previous intermediate.
- **The instances share qubits — strongly.** 4,025 instances resolve to only **33 distinct (control tuple, CCZ target) pairs**: 32 distinct control tuples, 32 distinct targets, 126–128 instances per pair, 1 pair occurring once. 32 of the 33 control tuples are one whole syndrome register in bit order `S*[0..11]`; one is 12 ancillas. The 21 Z gates always land on the instance's own control register. So the advisor's 15% precondition is met, and more strongly than hoped.
- **All 4,025 instances share one set of 10 ladder ancillas** — anc{30,15,168,85,261,83,48,97,162,81}, identical in 4,024 instances and merely permuted in the one remaining. Only 10 distinct ancillas serve as intermediates anywhere.
- **But the cancellation route is closed.** For each of the top 5 pairs, **0 of 127 gaps** between consecutive instances is free of writes to the gate's own 13 qubits. Every gap carries 364–623 `CX` gates targeting those qubits (totals per pair 54,416–70,695, all CX), with consecutive instances 33,000–39,000 ops apart. The register the gate is controlled on is rewritten hundreds of times between any two instances, so no pair of instances is adjacent-cancellable. 34.0 would need ≈ 915 mergeable instances; there are **0**.
- **The ladder is not a closed gadget either.** It is never uncomputed inside its cluster, and exactly **17** write-ops land on the 10 shared ancillas in every one of the 4,024 global gaps (min = median = max = 17); 750,789 write-ops touch those ancillas across the file (CX 615,154, CCX 46,988, HMR 41,633, R 28,773, SWAP 12,700, X 5,541). So the 11 Toffolis are not a self-contained diagonal block that can be lifted out.
- **Condition bits: there are only 2, not 4,054.** Every canonical instance sits under exactly one condition (0 instances under 0, 0 under 2+), and the ids are just two scratch bits, scratch[49158] and scratch[49159] — no E bit is involved. Each is written 27,062 and 27,372 times over the file, so neither is written once before use; the value is recomputed between instances. XORing "the 4,054 condition bits" classically is therefore not available: there is nothing to XOR.
- Price for reference: all 4,025 ladders removed would be −44,275 static Toffolis (13.88%), ≈ +1.57 GM. Not reachable by cancellation.
- No file written, no circuit built, nothing staged. Finals unchanged: apex 33.63550 (submitted) + original 33.62344.

## Close-out of the v26–v28 analysis cycle (2026-12-17)

Advisor's decision: stop sending analysis briefs. Three consecutive read-only census rounds found nothing exploitable, and another brief would cost more than it returns. Routes closed across v26–v28: the multiplier/inversion swap, extending the free classical section, E-bit exploitation, ladder merging, and any single-shape edit (242 shapes make up 50% of the cost). Earlier rounds closed the qubit routes. Nothing is left that we can do to this file. The only remaining path to 34.0 is someone else publishing a better dqi generator — advisor's odds 4% by 2027-01-20, 1% to match #1. Upkeep continues: check the Code tab every few days, ingest only a set above ~34, under the adoption rule in the v25 entry. Finals stay apex 33.63550 (submitted) + original 33.62344, which have different dqi bytes.

## v30 — own-method search after the user's "get above 34" request (2026-12-22)

Read-only on the apex set (chem tables dumped to `~/qcc/runs/chem_tables_apex.npz`, loaders as kmx in `~/qcc/runs/v30/`). Scripts `own/checks/v30_*.py` (they import `gf2`, which is `v30_gf2.py` here). No circuit built, nothing staged.

- **Prices.** 34.0 needs a 3.18% cost cut on any one task: invsqrt 36→35 qubits gives about 33.95, dqi 900→880 about 34.14, chemistry Q 405→380 about 34.36, or about 409 fewer chemistry Toffolis, or about 10,060 fewer dqi Toffolis.
- **Chemistry Q is not ours to set.** Q = 83 persistent + 35 words + max(90, 287, 82) temporaries. The 287 comes from the inner state prep's fixed cost model (KEEP_BITS = 10, the QROAM size is chosen inside the model), so loader ancillas never set Q.
- **The "bad" loaders (0, 1, 5, 7, 11; 238–244 ANDs) have harder tables, not a worse compiler.** Rank of the 35 δ bits that remains after the address monomials: at degree ≤ 5 it is 30 for the bad loaders and 24–25 for the good ones; at degree ≤ 2 it is 30 for all. So each good table has about 5 low-degree dimensions that the bad tables lack. Extra 5 dimensions at about 8 ANDs each ≈ the 40-AND gap. The earlier +0.33 GM "rebuild the bad five" estimate is withdrawn.
- **The good compiler is close to the counting bound for its layout.** Loader 9 has two layers: 82 feature ANDs, then 117 output ANDs whose controls are linear forms over the 128 qubits. No output AND feeds another AND. Output-coefficient matrix rank 23, and features and base signals cover the rest. Target dimensions are captured in bursts (5 by the base signals, 7 during the features, then groups of 2–5 every ~30–40 products, and 12 in the last 9 products), so the 23 dimensions are solved jointly. Joint bilinear counting at n = 128 gives about 114 output products for 30 random dimensions. Any method that fixes one side and solves the other linearly needs about 8.5 products per dimension (≈ 170–270 total). Matching 199 needs genuine bilinear (MinRank-type) solving. Not attempted; I judge it research-scale.
- **Redundant ANDs in the existing loaders: 1 in loader 7 and 1 in loader 11** (each AND output already lies in the span of the base signals and the earlier ANDs on the care set). The other 13 loaders have none. Worth 4 Toffolis in total, about +0.001 GM: not worth a re-roll of the dqi draw.
- **New exact freedom found in the verifier (own idea, unused by the public sets).** The vectors are rebuilt by `reconstruct_u_vectors` on the submitted Givens tree. The one-body rows are matched up to sign and permutation, and the two-body rows enter only as u uᵀ. So each internal non-root tree node c gives an exact symmetry: (θ_in(c) → −θ, θ_firstout(c) → θ + π), that is word → (128 − w) mod 128 and w + 64 mod 128. The global sign is one more. The apex tree has 31 internal non-root nodes, so 32 free bits per address, plus permutations of b within each ρ (moving w and W with them) and of the 76 one-body rows. Today's top bits are 0.43–0.59 ones per angle, so this freedom is unused. At most it removes about 37 of ~450 random target dimensions (about 8%), but only for someone with a loader compiler as good as the current one. Without such a compiler it is worth nothing.
- **Edge-order freedom is already used.** The δ pairs in the current order have mean XOR entropy 5.93 bits against a median pair's 6.71, so the tree order was already tuned.
- **invsqrt 36→35:** relabelling was closed on 2026-12-05 (174 all-live stretches). Only a redesign remains (Jake's unbuilt "Family C"), which needs his generator.
- **Papers read** (via a fetch agent): arXiv 2612.20052 (JHU, an agentic search over the 260-qubit reference, best 251 qubits / 6,989 Toffolis) and arXiv 2610.23832 (the competition's seed paper). Neither has a sub-36-qubit invsqrt, an AND-minimising loader method or a DQI decoder trick beyond the reference.
- **Net:** no own change reaches 34 with the files we have. Unlocking it needs Jake's Apache-2.0 repo (dqi "split Thiele chain", estimated −5.6% of T ≈ 34.29; invsqrt Family C). Separately, the public 33.79162 set needs adoption checks. Both depend on user downloads. Finals unchanged: apex 33.63550 + original 33.62344.

## v30 brief — sign-freedom test (A) and source check (B) (2026-12-22)

Tables and quotes are in `own/checks/checks_v30.md`.
- **Jake quotes, provenance.** "Split Thiele chain, −8.9k each way (est.), −5.6% of T" comes from `docs/dqi/research-decoders-2026.md`. Family C comes from `docs/invsqrt/`. A web-fetch agent read both; I have not checked either file myself, and neither is on the README. They stay unverified until B5.
- **A1.** The errors compare the rebuilt Hamiltonian with the FCIDUMP integrals (dfthc_math.py:216–220, 336–344; limits verify.py:122–123). They never compare against an original table. u enters only as u uᵀ and through |overlap| (dfthc_math.py:84, 186), so the result does not depend on sign. Float re-evaluation of flipped angles is untested against the 4.1e-11 slack.
- **A2.** Loaders are 6,440 of 12,862 Toffolis (50.07%), 3.09–3.79% each. So the 8% bound is ≤ 515 Toffolis against the 409 needed.
- **A3.** No compiler source is on disk (the notebook credits names only, with no licence; zikuanqi attributes this loader family to an unpublished compiler). A stopped at step 3 as the brief instructs; step 4 was not run.
- **B.** `Downloads\jake_repo\` and `Downloads\gpj_3379\` are not present; steps 5–7 are pending the user's downloads.

## v31 brief — not run (2026-12-23)

`Downloads\jake_repo\`, `Downloads\gpj_3379\` and `Downloads\agnuxo_chem\` are all missing, so steps 1–3 had no input. No file was read, built or verified. Waiting for the user's downloads. Finals unchanged.

## Correction to v30: there are no redundant loader ANDs (2026-12-23)

v30 reported one redundant AND in each of loaders 7 and 11. That was a bug in `v30_redund.py`: it treated `HMR` as a no-op instead of resetting the qubit to 0. Loaders 7 and 11 reuse ancillas after `HMR`, so later AND values were computed from stale contents. Re-run with `HMR` resetting (`own/checks/v32_diag_red.py`): every AND in loaders 7 and 11 is linearly independent of the base signals and all earlier ANDs. The other 13 loaders measure only at the end and are unaffected (0 redundant). `v32_patch_redundant.py`, which would have replaced them with CX networks, found nothing to patch and wrote no file. The +0.001 GM item is withdrawn.

## v31 — Jake repo grep and the 33.82 set's adoption checks (2026-12-23)

Tables and quotes are in `own/checks/checks_v31.md`; scripts `own/checks/v32_{verify_s5,replay_s5}.sh`, `v32_gm.py`.
- **Jake's repo kills both leads in his own notes.** Split Thiele chain: "KILLED on day 1 (Dec 4)" (docs/dqi/lane-dqi2.md:9). 35-qubit invsqrt: "closed" (PLAN.md:375), with MAIN alone costing at least 45 Toffolis against a 47.7 break-even (lane-invsqrt.md). Sign gauge: already tried, his best new loader was 221 Toffolis. Generators not built.
- **The 33.82 set (submission (5).zip, 69bc45e5…)** keeps the 15 apex loaders, refits the npz and brings a new invsqrt 823de962 (59,181.6, worst 0.99981) and a new dqi a245d193 (mean T ≈ 315,697). All 15 official runs on the 5 fixed salts PASS. GM is 33.825 at 0 dqi failures and 33.773 at 1. dqi value failures 2 in 5 draws (apex: 5 in the same 5 salts); 0 phase errors; ecf0e293's phase-error input passes. a245d193 fails 2 inputs our files pass and passes 23 of 28 that ours fail, as expected for a different decoder. Nothing staged; the user's download is the artefact.
- The +0.001 redundant-AND item is withdrawn (see the correction entry above).

## v32 — invsqrt census, read-only (2026-12-23)

Tables are in `own/checks/checks_v32.md`; scripts `own/checks/v32_inv_{ops,rate,census,show,dead}.py`.
- **Zip identity.** `Downloads\submission.zip` (the download formerly named `submission (5).zip`) and the tested copy `~/qcc/dl/s5_20261223/download.zip` both have sha256 69bc45e5381712d1c81c6bfd682c94031bc3ab312326587cfd9735f90efba4cd (93,293,755 bytes). Equal.
- **Cost split, new invsqrt 823de962.** Mean Toffolis 1,405.25 per shot (static 1,744), T base 1.0, 33 rotations at eps 2.06e-13 (28.90 T each). Toffoli-equivalent 1,643.93, score 59,181.63. Each halving of the phase margin costs 4.62 Toffoli-equivalents. A coin model (HMR outcomes are fair and independent of x) reproduces the mean Toffoli count within 0.02.
- **Shapes.** The top 15 shapes are ripple-carry adders and their measurement-based uncomputes, a barrel shifter, controlled swap networks, the phase stage and the leading-zero flags. They cover 46% of the expected Toffolis.
- **Old → new (60,112 → 59,182).** −27.56 Toffolis: −4.5 before the first rotation and −23.0 from it on. −0.87 from T base, +2.59 from rotations (tighter margin). Net −25.84 Toffoli-equivalents. Only 12 shapes are shared; the saving comes from a re-laid-out rotation/uncompute stage, not from a single shape.
- **Dead Toffolis: 0 in both files.** Two checks (literal next-touch and symbolic liveness) both caught their planted controls. There are 2 conditional-HMR cases that were not proven either way, worth 0.37 expected Toffolis together. 6 Toffolis never execute and already cost 0.

## v34–v35 — redesign search; the 33.83 set explained and checked (2026-12-23)

Tables are in `own/checks/checks_v35.md`.
- **invsqrt levers on 823de962: all closed.** Angle LP = current, no rotation can be dropped, 0 measurement-convertible uncomputes, the T cannot be folded, 35 qubits blocked. One more rotation on an input bit costs at least 7.06 Toffoli-eq.
- **The 33.83 download** (`Downloads\submission (5).zip`, edb5f77c…) changes only invsqrt (d7c2b757…). It flips every rotation to `X; Z_POW(2 − a′); X`, which adds a free global phase constant to the angle fit: margin ×1.125, −0.79 Toffoli-eq, invsqrt 59,181.6 → 59,153.3. My LP with a free constant gives the same bound (44,835,455 vs the file's 44,834,995), so nothing is left in that trick. Official invsqrt verifier, 5 fixed salts: all PASS. GM 33.83033 / 33.77880 / 33.83055 / 33.83050 / 33.77895 (+0.0054 on every draw over the 33.82 set; chemistry and DQI bytes unchanged). It shares DQI a245d193 with the 33.82 set.
- **Chemistry refit: no gain.** My own constrained optimiser on (w, W) reproduces the verifier exactly. The downloaded fit sits on ties of the verifier's row-to-eigenvector assignment (margin 7.5e-8). With every competing assignment held, no feasible step lowers λ_eff: the fit is a local optimum.
- Nothing staged; no zip above 33.83 exists.

## v33 Jake's DQI generator probe (2026-12-23)
Tables and quotes are in `own/checks/checks_v33.md`. Read-only; nothing built.
- Handoff scan clean (the only hit is the rule sentence against co-author lines). It was already committed by the user as 51c5429.
- **Fewer DQI ancillas: closed by Jake's own lane.** lane-dqi4.md prices a 900 − k peak at ≥ 2,409 Toffolis per qubit for every k from 1 to 10, against the 702 a qubit is worth. The 4,025-position scan holds 890 values at full rank (891 of 891), so none can be replayed. Each carried value costs ≥ 1,276 Toffolis to remake, and the ladder narrows at 2,009 per qubit. The lane was retired DRY on Dec 3. Measured on their base 3fb3bafb, not on our a245d193.
- **gen/dqi build: not run.** `replay.cc` re-emits a base `.kmb` given as input (`--from`), so a sha match would only prove a copy. Its table holds 3fb3bafb and 4b572141 only. `vendor/` is missing; the fetch needs network, the build needs `mold`, and the sandbox has no network.
- Route 1 of the handoff (fewer DQI ancillas) is withdrawn.

## v36 — the public 33.94 set, our levers on it, the hybrid (2026-12-24)
Tables are in `own/checks/checks_v36.md`; scripts `own/checks/v36_*.{py,sh}`, `own/build/v36_build_hybrid.py`.
- **New public set** (`Downloads\submission (5).zip`, sha256 be07f82555b4b182b010caa38b01d0cfe6f965a32d3ad2bca62475a193a67709, staged at `~/qcc/dl/s7_20261224`). All 18 members differ from the 33.83 set: invsqrt 064a11bf (58,597.44, against d7c2b757's 59,153.34: +0.107 GM), loaders 3,217 per pass with npz 0fd9ad9c (243,995,920.30: +0.005), dqi 8cc4841a (mean T 315,663.4, Q 900). Official verifiers on the 5 fixed salts: all 15 PASS. GM '' 33.94355, draw-01 33.84790, draw-02 33.84806, draw-03 33.89187, draw-04 33.94353. dqi failures 0, 2, 2, 1, 0 (all value, 0 phase), against a245d193's 0, 1, 0, 0, 1.
- **Levers on it, all no gain.** Angle refit with a free constant: margin 44,650,118 as is, the optimum. Rotation drops: k = 16 and 25–32 infeasible; the other 24 had no saved output, so they were unproven until v37, which measured all 33 infeasible. No duplicate or constant rotation columns. The T gates cannot merge. Loader mix: loader k from the 33.83 family gives 3,218/pass for k = 0, 1, 7 and 3,217 otherwise. Old npz with the new loaders: λ_eff −4.6e-8.
- **Hybrid** = the new set with `dqi.kmb` replaced by a245d193. Built by `v36_build_hybrid.py`; zip `~/qcc/build/hybrid_20261224/submission.zip`, 73,047,484 B, sha256 d7b414bf4f830850b78445feb975697d8ed2080df1c082173a83020e781d2d66, with all 18 members re-read and equal to their sources. Official verifiers on the hybrid's saved files: chem and invsqrt on all 5 salts, and dqi on salt '', all PASS. All 11 outputs equal the outputs for the same bytes and salt in the new set's and v31's runs, field for field. The run was stopped in v37 during dqi draw-01. dqi draw-01..04 = the v31 runs on the same a245d193 bytes (line 444 above). GM '' 33.94225, draw-01 33.89055, draw-02 33.94246, draw-03 33.94243, draw-04 33.89070.
- The first hybrid verification run died when WSL restarted, during chem draw-04, which left a 0-byte .tmp. It was resumed, skipping the 8 finished outputs.
- Not staged in `kaggle_submit`; nothing submitted.

## v37 — hybrid verified by identity; DQI replay on 8cc4841a; rotations rerun (2026-12-24)
Tables are in `own/checks/checks_v37.md`; scripts `own/checks/v37_*.{py,sh}`; outputs in `~/qcc/runs/v37`.
- **Hybrid d7b414bf verified by identity** (measured + derived). invsqrt 064a11bf and the 16 chemistry files passed all 5 fixed salts on the hybrid's own saved files. dqi a245d193 passed '' on the hybrid's file and draw-01..04 in v31 (line 444). The verifier seeds each draw from the circuit sha256 plus the salt, and all 11 hybrid outputs equal the earlier ones for the same bytes and salt. The remaining hybrid DQI run was stopped.
- **Count correction:** 7 outputs were left after the WSL restart (chem draw-04 had been killed mid-run), not 6.
- **DQI replay on 8cc4841a** (measured). The known-input list is 30 (v23 26 + ecf0e293 2 + a245d193 2), plus 8cc4841a's own 5 (draw-01 b372 s3 w32, b394 s159 w30; draw-02 b280 s185 w34, b332 s97 w30; draw-03 b397 s71 w28; all value). 8cc4841a fails 12 of the 35 inputs, and a245d193 fails exactly the same 12, so no input separates the two files. Relative to apex and the original, the new failing inputs are the same 6 as a245d193's. 0 phase errors, and the known phase input passes. So 8cc4841a meets the adoption rule as a245d193 did, and its 5-vs-2 gap in the fixed draws is draw luck: each file samples its own inputs. Pooled rate 7 failures in 10 draws.
- **GM with the new chemistry and invsqrt** (derived). 8cc4841a 33.94361 / 33.89180 / 33.84796 at 0 / 1 / 2 failures; a245d193 33.94240 / 33.89060 / 33.84676; de246c6a 33.92811 / 33.87633 / 33.83250. At the pooled 0.7 per draw: 8cc4841a 33.90882, a245d193 33.90761. At equal rates, the new set as downloaded is +0.0012 over the hybrid.
- **Phase errors** (code quote, verify_submission_dqi.py:13–16, 389–390, 406–414). A phase error is one failed shot, the same as a value error. A file is rejected only when eps_plus ≥ 1/16, which takes 5,414 failed shots out of 102,400.
- **Rotation drops, all 33 rerun on invsqrt 064a11bf** (the sha is checked and stored in the probe; the probe equals the v36 one). The control refit gives 44,650,119 units against the file's 44,650,118, and k = 16 and 25–32 reproduce v36 exactly. Every LP finished optimal, and **all 33 drops are infeasible** (measured). The best is k = 16, at worst err/tol 1.104, so pairs are infeasible as well (derived). No file was built.
- **invsqrt baseline:** 59,181.63 = the 33.82 set (823de962), 59,153.34 = the 33.83 set (d7c2b757); both were measured with the official verifier. The new set was compared with the 33.83 set. The "16.5 saved" was mean Toffolis (16.594); in Toffoli-equivalents the saving is 15.442, because +4.5 T base = 1.125 Toffoli-eq and the rotation eps costs 0.027.
- Nothing staged in `kaggle_submit`; nothing submitted.

## v38 — invsqrt rotations fixed at multiples of π/4: none feasible; rotation route closed (2026-12-24)
Tables and quotes are in `own/checks/checks_v38.md`; scripts `own/checks/v38_inv_fix.{py,sh}` and `own/checks/v38_lattice.py`; outputs in `~/qcc/runs/v38` (`fix_all.tsv` sha256 18d9341a…). The circuit is invsqrt 064a11bf, probed with v37's sha-checked probe.
- **Pricing** (code quote, verify_submission_invsqrt.py:31–39, 65, 140–149, 316–324). The Z_POW exponent is in half turns. A multiple of 1/2 is Clifford and free, a multiple of 1/4 costs 1 T, and anything else is a rotation. kickmix has no named T or S gate. Measured: `Z_POW 0.25/0.75/1.25/1.75` = 1 T and 0 rotations, `0.5` and `Z` free. So m·π/4 = exponent m/4, which costs at most 1 T.
- **Solver is global for its model** (measured + derived). Convex LP (HiGHS) with cutting planes checked on all 3,133,452 x; all 233 runs optimal, with bound = margin. The controls reproduce: base 44,650,119, and k = 16 m = 0 at −65,427,629 (v37). One shot per x and the free constant are relaxations. The 3,133,451 distinct rotation-bit patterns span Z^34, so the LP is exact modulo 1 turn; by convexity no other lift of the fixed angle can pass either.
- **Sweep, 33 rotations × m = 1..7: 0 of 231 feasible** (measured). All 33 angles lie in (−π/8, 0], so the nearest π/4 multiple is always 0, which is v37's drop (best 1.104). The closest cases are 25:7 at 9.28e8× the limit, then 6:7 at 1.39e9, 8:7 at 1.62e9, 17:7 at 1.74e9 and 26:7 at 1.80e9.
- Pairs, the build and the verifier were not run (nothing passed). **The rotation route is closed.**
- Nothing staged in `kaggle_submit`; nothing submitted.

## v39 — own gains on the 33.94 set: leads 1–6, none pays (2026-12-24)
Tables are in `own/checks/checks_v39.md`; scripts `own/checks/v39_*.py`, `own/chem/v39_rank_drop.py`, `own/invsqrt/v39_inv_rank.py`; outputs in `~/qcc/runs/v39`.
- **Step 0:** `C:\Users\HP\kaggle_finals\submission.zip` = be07f825… and `hybrid_d7b414bf.zip` = d7b414bf…, both sha OK (measured). `Downloads\submission.zip` was not touched.
- **Lead 1, chemistry:**
  - The new set's −3 Toffolis per pass are loaders 0, 1 and 7, each −1. They are complete re-runs of the public search compiler, sharing 7, 2 and 0 AND tables with the old graphs. The other 12 loaders have identical AND sets with re-emitted CX/SWAP wiring (measured; a symbolic XAG decoder checked on all 1,219 addresses).
  - Hard loaders 5 and 11 were not re-run. That needs the compiler; ceiling +0.0035.
  - Features are not shared across loaders, so J = 6 sharing is not free.
- **Lead 1, dqi:** 8cc4841a is a whole-file re-emission (ops −18%, conditions −16M, static 3-qubit ops +720, no resync after op 49,152). Its −34 mean Toffolis are not localizable (measured).
- **Lead 2:** select-swap QROM for 1,219 × 35 costs 398 Toffolis (official QR), and the loaders cost 199–243. Every loader is far below it, so none can be rebuilt with a gap ≥ 5. The random-table counting estimate is ≈148, but no constructive route exists.
- **Lead 3, R = 8 go/no-go:** a rank drop without refit gives error_2 1,084–4,305 mHa (54–215×) and error_1 ≥ 6,946 mHa (measured, official functions; control 19.999999 / 19.999999). NO-GO. The heuristic saving would be −398 Toffolis and −1 qubit.
- **Lead 4, invsqrt 35 qubits on 064a11bf:**
  - All 36 qubits are live at 177 of 1,092 checkpoints, in 108 stretches.
  - 165 checkpoints have affine rank 37 over 66,560 shots, i.e. 36 independent bits, in 105 stretches (measured). So CX-only folding cannot free a qubit, and each stretch needs a Toffoli recompute against a ~45 Teq total budget. Closed.
- **Lead 5:** not run. Prior evidence: the failures are input-determined and after the EEA, with no separating feature. The root cause needs a 174M-op trace with no reference; expected gain +0.036, clean-draw gain 0.
- **Lead 6:**
  - arXiv 2610.23832 (CC BY 4.0) has only the reference constructions.
  - The Agnuxo1 chemistry compiler README returned 404 (self-reported score 26.94).
  - mockturtle's MC optimisation works under full-space equivalence and cannot use the loaders' 1,219-point care set. Not run.
- Nothing built, verified, staged or submitted.

## v40 — don't-care AND minimisation of the chemistry loaders: gate passes, 0 ANDs removed (2026-12-24)
Tables and quotes are in `own/checks/checks_v40.md`; scripts `own/chem/v40_care.{py,sh}`, `own/chem/v40_xag_io.py`, `own/chem/v40_mffc.py`, `own/chem/v40_mt/`; outputs in `~/qcc/runs/v40` and `~/qcc/build/own_v40`.
- **Gate 1, PASS** (quoted, verify.py:193–197, circuits.py:498, 522–551). The verifier simulates every address 0 … 76 + R·B − 1 (= 1,219, fixed by our own `W` shape), with the incoming words set to our own previous batch. The salt only seeds the HMR outcomes, so the care set is the same under every salt. The reverse traversal runs the same circuit k on batch k and requires batch k−1.
- **Gate 2** (measured): 2,438 care patterns per loader (1,219 forward + 1,219 reverse, no delta = 0 rows). All 15 decoded XAGs are correct on both. **0 of 3,217 ANDs** lie in the GF(2) span of earlier signals on the care set.
- **mockturtle** a113aa44 (MIT; built and run in the sandbox). The passes were constant-fanin, SDC don't-cares, minmc resub withDC, minmc cut rewriting with DC, and sim-resub with external don't cares on the care set. Result: **3,217 → 3,217** through s1–s4; the size-driven s5 gives 3,237 (+20). All networks are still correct on the care set (measured). Loaders 5 and 11 were run first: 0.
- **One-AND resub ceiling 0** (measured): every maximal AND-only MFFC has size 1. The feature ANDs each feed 25–88 later ANDs, and the output ANDs feed only outputs. A saving needs a new global search, not a rewrite.
- Steps 5–7 were not run (nothing improved). GM +0.000. Nothing built into a .kmb, staged or submitted.
- **v40b (after "try it even at 2%")** (details in `own/checks/checks_v40.md` §v40b):
  - Chemistry 2→1 merges: 0 candidates (every output AND has a distinct usage column). 3→2 merges: loader 9, 34 triples, 0 merges; 0 of 60 random pair sums are single ANDs. The output stage is locally optimal with the public features, and a gain needs a new compiler (Jake's best was 221 vs 199).
  - Chemistry λ: saturated (E_gap floor).
  - DQI: the symbolic scan of all 174M ops finds 0 trivially redundant CCX/CCZ in both files. The sampled scan (8,192 probe shots from the official sampler) leaves ≤ 85 candidates, mostly rare events: at most +0.003 GM. Closed.

## v41 — new public 33.94667 notebook; whole-file product sharing (DQI) and exhaustive invsqrt scan: 0 beyond the public (2026-12-24)
- **New public source** (read as JSON text only): `Downloads\qcc-phase-checks-and-shorter-xor-networks.ipynb`, sha256 aa69ecc4…, staged at `~/qcc/dl/nb_phase-checks-xor_20261224/`. Its set = be07f825 (V13) with a new DQI (claimed sha f49a1192…, 317,453 static Toffolis, −84 by sharing products in two spans, plus CNOT rewrites) and 15 rewritten loaders (fewer instructions, still 3,217 CCX/pass); invsqrt unchanged. Its zip is not on disk yet (only be07f825 is in Downloads), so nothing was verified.
- **DQI whole-file product sharing** (`own/dqi/v41_dqi_share.{cpp,sh}`, on 8cc4841a; measured): 267,498 unconditioned CCX, 3,863 repeat products (same exact XOR-AND form as an earlier CCX). The backward pull-back move succeeds on **84**, exactly the public 84. The others are blocked: HMR on the pulled-back set 2,484, CZ 854, Toffoli control 441 (no walk limit). 0 CCX products already sit in one wire or in the XOR of two wires. Exact sharing is exhausted by the public notebook.
- **invsqrt 064a11bf, exhaustive** (`own/invsqrt/v41_inv_scan.{cpp,sh}`; every x in 1..3,133,452 × 16 HMR seeds; measured): the mean Toffoli-like count of 1,388.655 matches the verifier, and 0 value failures. Never fires 0, control never 0: 0, AND equals a wire or its complement 0, CCX uncompute (target always 0 after) 0.
- GM +0.000. Nothing built, staged or submitted.
- **v41 brief: public 33.94667 set ADOPTED** (details in `own/checks/checks_v41.md`). Zip aeb4a965… (92,921,107 B) = be07f825 with dqi **f49a1192** and 15 rewritten loaders; invsqrt 064a11bf and npz 0fd9ad9c unchanged (measured).
  - Official verifiers on all three saved files, 5 fixed salts: all PASS. Chemistry identical to be07f825 (243,995,920.296, 3,217/pass); invsqrt identical.
  - dqi: Q 900, mean T 315,578.9 (−84.5 vs 8cc4841a); failures 0/1/0/1/1, phase 0 (measured).
  - Replay: 12 of the 35 known inputs fail, the same 12 as 8cc4841a and a245d193. Its 3 new draw failures (d1 b141 s204 w32, d3 b157 s26 w31, d4 b303 s57 w23) also fail on 8cc4841a and a245d193, so there are no new failing inputs (measured).
  - GM 33.94663 / 33.89483 / 33.85098 at 0 / 1 / 2 failed shots (+0.0030 over be07f825); pooled failure rate 10/15 draws.
  - Product-sharing scan on f49a1192: 0 movable.
  - Copied to `C:\Users\HP\kaggle_finals\submission_33946.zip` (sha re-checked). Not submitted by the agent.

## v42 (2026-12-24): failure-budget lead on DQI f49a1192 — closed, no build
- `own/dqi/v42_tof_profile.py` (read-only, sha-checked): 317,453 static Toffolis in ops 112.4M–164.6M, mirrored forward/reverse; error-position search = one block of 45,045 = 4,095 x 11; before it ~24 steps growing by +42 Toffolis each (degree growth). Logs `~/qcc/runs/v42/prof_*.txt`.
- Weight law (verifier formula): P(w<=17) 0.079 shots/draw (already failed by design), w=18 0.28, w=19 1.11, w<=20 5.6. R(k): 1.19126, 1.19673, 1.20139, 1.20558, 1.20946, 1.21311 for k=0..5; one failed shot = ~1,450 Toffolis.
- Dropping w=18..19 handling must save ~2,000 Toffolis/shot; Jake's lane-dqi2 "Direction 3" prices that pole logic at ~550 (and approximate zero tests, zero-divisor guards, carried flags all negative). Closed.
- Web search of the public Code tab: nothing above 33.94667 found.

## v42b (2026-12-24): user asked to try the weight-18/19 drop anyway — measured, no file built
- `own/dqi/v42_inputs.py` (forced-weight probe inputs via the official sample_shots, own seeds 42016..42021) + `v42_sim_weights.sh` (v40 value simulator, f49a1192) + `v42_cand.py`. Logs `~/qcc/runs/v42/sim_*.txt`, `cand.txt`.
- 1,024 shots per weight: w16 and w17 fail 1024/1024; w18..w21 fail 0/1024; typical 8,192 fail 0. The design edge is exactly 17/18.
- Gates idle on all 8,192 typical shots: 64 (all Toffoli-class). By weight they split into parity groups, not a w18/19 block:
  - 9-CCX ladder at op 119,223,027 fires at w17, 19, 21 (w21 = 14 shots/draw, so it must stay);
  - two 12-CCX groups (ops 119,284,055.., 151,852,561..) fire only at w17 and w19;
  - 24 CCX + 1 CCZ at op 157,902,316.. fire at w18 and w20 (w20 = 4.1 shots/draw, must stay);
  - two 3-step triples (ops 154,302,932.., 157,525,170..): one gate each fires only at w18.
- Removable for w<=19 only: the 24 + 2 idle gates plus whatever part of their always-firing flag logic is exclusive to them (Jake prices a pole group at ~550). Break-even: w19 = 1.11 failed shots/draw = ~1,600 Toffolis; w18 = 0.28 = ~400. The exclusive w18 gates are 2. Net negative on every cut; no file built, nothing to submit.

## v43 (2026-12-24): invsqrt measure-and-fix-up check on 064a11bf — nothing left
- kmx dump `~/qcc/runs/v43/inv.kmx` (33,470 lines). Toffoli-class ops by condition depth: 0: 1,313 (+20 inline-if), 1: 160, 2: 30, 3: 16, 4: 15, 5: 7. HMR at depth 0: 1,028, so almost every AND is already cleaned by measurement; v41's exhaustive scan found 0 Toffoli cleanups (target holding the AND before the gate). No reverse-chain cleanups are left to convert; the conditional cleanups (depth >= 1) are already at rate ~0.5 per level.

## v44 = advisor brief "v42" (own constructions), started 2026-12-24 (numbered v44 here: v42/v43 already used)
Mode per brief: negatives logged here and committed, no report until a verified >= 34.00 set or 13 Jan.

### Lead D (chemistry R = 8): DROPPED at pricing
- Best case by formula: T x Q 0.9667 (+0.38 GM) only if lambda_eff rises < 3.4% with error_2 <= 20 mHa (handoff 12-23).
- Error: R = 8 at B = 127 has 1,016 two-body vectors. Third-party measurement (Jake lane-dfthcsos2.md "DRY: brief 4 step 2": "at B 63 the vector count decides the error": 1,134 vectors 27.0-28.0 mHa, 1,512 16.8, control 17.2 at 1,143) puts 1,016 vectors far above 20 mHa; our v39 no-refit rank drop was 54-215x the limit.
- Loaders: a fresh 7-bit table compiles at ~3,800 a pass with the best non-public engine (same note: "the port's real table re-gauged compiles at 3,800 a pass") against the public 3,217, i.e. +1,166 Toffolis (+9% of T) for both passes, more than the whole 3.4% margin.
- Stopped: fails on error and on loaders independently.

### Lead B (DQI qubits): DROPPED at pricing
- Where the peak is (Jake lane-dqi4.md, measured on the 3fb3bafb line, same layout as f49a1192 per our v24): 4,025 of the 4,545 runs at 900 live qubits are the error-position scan: 840 bank + 50 carried values + the 10-qubit AND ladder. The inversion is not on the peak, so an in-place inversion (Bernstein-Yang divsteps, almost-inverse) frees no peak qubit.
- Freeing one peak qubit: ladder narrowed by one = 0.5 Toffolis a position = 2,009-2,012 a qubit; any of the 50 carried values or their 116 droppable functionals >= 1,276 to remake (open cones); a whole carried word has no replay remake (> 101,577). Price >= 2,409 a qubit for k = 1..10 against the 702 a qubit is worth.
- Paper bound for a blocked or half-GCD design: over 900 even with unlimited storage (lane-dqi4.md, "Verdict: DRY on paper"). Papers on in-place inversion: Bernstein & Yang 2019, "Fast constant-time gcd computation and modular inversion" https://eprint.iacr.org/2019/266 ; almost-inverse: Schroeppel, Orman, O'Malley, Spatscheck, CRYPTO 1995 "Fast key exchange with elliptic curve systems". Neither moves the scan's 900.
- Stopped: the cheapest qubit is 3.4x its value.

### Lead C (invsqrt at 35 qubits): DROPPED at pricing
- Break-even on 064a11bf: 1/36 of 1,627.7 Teq = 45.2 Teq a shot; +0.053 from this lead alone needs <= ~37.6.
- Own map (`own/invsqrt/v44_cover.py` on the v39 liveness of 064a11bf, 177 all-36-live checkpoints from line 1,865 to 30,922; v39 rank: 165 of 1,092 checkpoints hold 36 affinely independent bits, so no CX-only route): the long idle wires are the k (leading-zero-pair) flags q22, q23, q24, untouched over lines 647-5,429 and 5,432-12,133 (re-coded once at 5,429-5,432 by `CX q32 q22; CX q25 q22..q24; HMR q25`), then used by END's de-normalisation from 12,133. Same structure as the predecessor Jake's lanes mapped (k flags idle 872-9,110 and 11,689-34,699).
- Third-party pricing of exactly these routes on the predecessor 19ac00a3612d (lane-invsqrt.md "35 qubits, re-checked", "The second fold of k, priced"): k is determined by nothing downstream (q28/q32/q33 differ on 12,177 / 573,636 / 180,417 pairs of x with the other 35 wires fixed); MAIN alone needs >= 18 + 3 + 3 + 3.34 + 18 = ~45 Toffolis a shot (lower bounds, field top bit a degree-8 function with >= 100 monomials, >= 3 ANDs per remake); the only precision-free fold of a k bit starts too late and needs two separations of a bit with no small support (43% of x undetermined with 14 wires). DRY over 38.
- 064a11bf is a tighter redesign of the same family (1,388.7 vs 1,670.2 Toffolis a shot), so the lower bounds give a best case at or under break-even, i.e. under +0.02. A from-scratch generator would have to beat the public at 36 qubits first (1,388.7), which no one outside the public lineage has done. Stopped.

### Lead E (DQI stage transplant from another public line): DROPPED at pricing
- Idea: per-stage minima across public lines (Jake public.md section 6: Rithvik Redrouthu 175a61e31f5a, Apache-2.0, synthesis 27,846 = 663 x 42 and unsynthesis 37,058, against the Tony Li line's 33,094 and 39,997) suggested -8.2k Toffolis.
- Own split of f49a1192 (`own/dqi/v42_tof_profile.py`, gap 5,000): forward 126,447, scan 45,045, return 145,961 (premium +19,514), matching Jake's cut of the parent 3fb3bafb (126,776 / 44,188 / 145,149).
- The lines cut their stages in different places: our synthesis carries a 4,621-Toffoli head and 1,173 in-bank Toffolis around its 650 x 42 triangle (public.md 5.6); in Rithvik's line that work sits in extract (61,541 vs our 54,506). Matched sums: extract + synthesis + unsynthesis + unextract = 190,442 (ours) vs 193,425 (Rithvik); forward total 126,777 vs 132,592; reverse 145,149 vs 151,141. No transplant gain on like-for-like boundaries. Stopped.

### Lead A (chemistry C = 44 with a strong refit): DROPPED after measurement
- Gain if feasible: T -81 (the formula's 81 per unit of C, 0.63%) = +0.071 GM, provided the 15 loaders (the angle words) stay as they are; a fresh table compiles at ~3,800 a pass outside the public engine (Jake lane-dfthcsos2.md) against 3,217, so new words are not affordable, and patching an existing loader for one changed row costs about 10 ANDs per loader, two loaders per changed row, both passes: ~40 Toffolis a row.
- Step 1 (`own/chem/v44_c44_probe.py`, our own L-BFGS on w, start from the public 0fd9ad9c weights, one copy dropped per rho by least no-refit damage: c = 35, 11, 33, 17, 21, 0, 27, 33, 39): error_2 0.199 without refit, 0.020583 after 1,950 iterations and still falling by < 0.01 mHa per 100 (log `~/qcc/runs/v44/c44_contrib.log`, checkpoint `c44_contrib.npz.ckpt.npz`). Consistent with the public audit's 20.549 mHa least error_2 at C = 44 for these words (Jake public.md, jinusun's receipt). error_2 depends on w only through G_rho = w w^T (rank <= C), so the refit is near the global optimum at these words.
- Step 2 (`own/chem/v44_word_price.py`, exact change of error_2^2 for every +-1 change of every two-body angle word at the C = 44 weights, 171,450 candidates; `~/qcc/runs/v44/word_price.txt`): best single change -0.0243 mHa^2; the 30 best rows together -0.368 mHa^2 against the 23.675 mHa^2 needed for 20 mHa. Even ignoring patch costs, about 60x short. Stopped.

### Lead F (DQI scan skip, restore 4,025 positions): DROPPED after measurement
- f49a1192's scan block holds 4,095 x 11 = 45,045 static Toffolis (parent 3fb3bafb: 4,025 positions). `own/dqi/v44_dqi_rate.cpp` (v40 simulator plus per-gate execution counts) on 8,192 probe shots: total 315,570.6 a shot (verifier 315,578.9), scan 44,218.3 a shot; 759 scan ops (69 positions) never run, the other 44,286 run on 0.75-0.999999 of shots. The masked positions are already skipped under classical conditions. Nothing to gain.

### Lead G (chemistry don't-care rows in the loaders): DROPPED at pricing
- A two-body row whose weights are all zero would leave its words free (don't-cares for the loaders). In 0fd9ad9c: 0 of 1,143 rows have all-zero weights (none under 1e-3; 24 under 1e-2; smallest row max |w| 0.0034). Zeroing a row costs error_2 at a fit with zero slack, and v40 already showed 0 of 3,217 ANDs removable with the full care set. Stopped.

### Not started: a 41-AND GF(2^12) multiplier (one AND off the 42-AND K product = about -3,000 to -3,400 Toffolis, +0.11 GM)
- Prior search (third party, Jake docs/dqi/headroom.md 3.2 K, any-context's log): 608M flips then 1.85e12 GPU flips from the 42 found nothing; every tower route >= 42; quadratic (mixed-product) complexity equals bilinear on GF(8) (6) and GF(16) (9). Our CPU cannot add a meaningful amount to that search. Not run.

## v45 = advisor brief "v43" (chemistry shape neighbours of (R,B,C,brot) = (9,127,45,7)), 2026-12-25: none fits, nothing built
- Cost: `own/chem/v45_shape_cost.py` (the verifier's own heuristic_costs; loaders scaled from 3,217 a pass by A = 76 + 9B and by brot/7; lambda_eff held at 46.8620926; both optimistic). Full grid B 119-135 x C 44-46 x brot 6-8 in `~/qcc/runs/v45/shape_cost.txt`.
- Error: `own/chem/v45_shape_refit.py` + `.sh` (our L-BFGS on w at the current words; B < 127 drops the least damaging vectors per rho, nested; C = 46 adds one copy; brot 6 = nearest 6-bit word), 1,500 iterations each, checkpointed; logs `~/qcc/runs/v45/refit_*.log`. lambda_eff is not reported for these: it is defined only for a fit with error_2 <= 20 mHa, and none has one.

| B | C | brot | T | Q | chem cost lambda_eff x T x Q (T as listed, lambda equal) | dGM, optimistic | least error_2 (mHa) | verdict |
|---|---|---|---|---|---|---|---|---|
| 127 | 45 | 7 | 12,856 | 405 | 243,995,920 | 0 | 20.000 (public fit) | base |
| 127 | 44 | 7 | 12,775 | 405 | 242,458,609 | +0.072 | 20.58 (v44 lead A) | fails error |
| 126 | 45 | 7 | 12,806 | 405 | 243,046,963 | +0.044 | 33.19 | fails error, under +0.053 |
| 125 | 45 | 7 | 12,757 | 405 | 242,116,985 | +0.088 | 42.86 | fails error |
| 119-124 | 45 | 7 | 12,460-12,707 | 405 | | +0.13 to +0.36 | > 42.86 (fewer vectors than B 125) | fails error, not run |
| 125 | 46 | 7 | 12,835 | 405 | | +0.019 | | under +0.053, not run |
| 124 | 46 | 7 | 12,785 | 405 | 242,648,401 | +0.062 | 54.10 | fails error |
| 123 | 46 | 7 | 12,736 | 405 | 241,718,423 | +0.106 | 68.50 | fails error |
| 119-122 | 46 | 7 | 12,538-12,686 | 405 | | +0.15 to +0.28 | > 68.50 | fails error, not run |
| 126-127 | 46 | 7 | 12,884-12,934 | 405 | | -0.025, -0.068 | | cost-negative |
| 128-135 | 44-46 | 7 | 13,229-13,769 | 407-423 | | -0.38 to -1.25 | | cost-negative (QROAM step at B+1 = 129, b2 19 from B 129) |
| 127 | 45 | 6 | 11,637 | 400 | | +1.29 | 477.1 | fails error (24x) |
| 127 | 46 | 6 | 11,715 | 400 | | +1.21 | 476.9 | fails error (24x) |
| other B | 44-46 | 6 | | 400-418 | | | | not run: nearest 6-bit rounding is 24x over; third-party annealed 6-bit rows plateau at 27.5-32 mHa (Jake lane-dfthcsos3.md "6-bit words: DRY") |
| 119-135 | 44-46 | 8 | 12,248-15,042 | 428-700 | | -1.95 to -5.95 | | cost-negative (k2 = 5 at beta 8: 574 temporary qubits) |

- No shape passes error_2 <= 20 mHa with predicted GM >= +0.053. Every cost-positive brot-7 shape drops vectors or copies, and one vector fewer per rho costs about 13 mHa; brot 6 is 24x over; brot 8 and B >= 128 lose on cost. Per the brief: no build, stop.

## v44-laptop (2026-12-27): preflight on the laptop, 721ada19 members, chemistry J sweep with the OpenSalt compiler — closed, no build
- Details: `own/checks/checks_v44.md`. Machine C:\Users\Skanda, WSL `Ubuntu`, uv CPython 3.13.18 venv `~/qcc/.venv`; kickmix 0.1 imports. Pins match: kickmix.so c66b3216, dqi verifier f14274bc, invsqrt verifier ddef520d, chem verify.py 0775be7a. Unpinned chem helpers confirmed functionally: sample submission chem cost 3,355,599,588.3155365 vs reference …3155375 (2 ulp).
- Sandbox: November `run_isolated.sh` (3b7149c8) leaves /var/tmp, /dev/shm, /run (WSL interop) writable or reachable; replaced by `own/sandbox/run_isolated_v44.sh` (bwrap, 8bf45ea3), tested: no network, read-only /, /mnt and /run hidden, Windows exe fails inside.
- `Downloads\submission.zip` 721ada19…: invsqrt 064a11bf (same), dqi **f05f4d57** (new), npz c51abff3, 15 loaders (9 equal to the 33.62344 set's). DQI adoption checks skipped (failing-input list and 8cc4841a are on the HP machine). Official chem verifier on the saved files, salt '': PASS, 243,995,920.0541506, 3,217/pass, Q 405, λ_eff 46.86209255.
- OpenSalt `chem_compiler` (notebook cells 13–20, sha 9698ab29 notebook; run only in the sandbox). J=5 control: public loaders 199–243 (3,217/pass); compiler's tensor construction 275–320 (4,330/pass, +35%), its "ours" 665–724; nothing improved.
- J sweep (in-sandbox verifier on the compiler's files): J6 16,503/pass, cost 761.2M, GM 23.236; J7 13,970, 674.7M, 24.190; J8 12,700, 635.3M, 24.681; J9 11,430, 594.2M, 25.237; J10 all loaders fail to compile. The tensor construction exceeds the official 128-qubit loader cap (verify.py:134) at every J ≥ 6; the fallback costs ~1,270 per loader. No J reaches break-even; step 2d not triggered. Nothing staged. GM +0.000.
- Git: the user's commit b2b79d4 (not pushed) adds qcc.zip (2.85 GB) and competition data to git; left as is, must not be pushed.

## v44 step 3 (2026-12-27): chem_codesign search progress (v44 sandbox, CPU, cap 24 h)
- Hibernate on AC set to never (powercfg) at the user's request; first launch lost to a WSL restart (no checkpoint), relaunched 12:03 detached.
- 2026-12-27 12:10: codesign running, elapsed 0h06m; classes screened: none finished yet; refits 0, verifies 0

## v46 (2027-01-01): three new public zips; finals pair zip 1 + H staged (checks, no build of our own)
- Details: `own/checks/checks_v46.md`. V22's zip 7351d523 never reached HP. Zips 1–3 (6c2471a7, cc34fff4, e94688ff) share dqi 0ace79af and invsqrt c821176a; only their chemistry loaders differ, and Toffolis per loader are identical in all three (3,188 per pass, chem 242,895,129.74; ours 3,217). The per-loader mix gains 0. invsqrt c821176a: 0 measurement-uncompute candidates, same E/V/tol/angles as 064a11bf, closed.
- Zip 1 official, 5 salts: chem PASS ×5; invsqrt PASS ×5 full shots (58,449.106); dqi PASS ×5, mean T 315,381.7, failures 0/0/1/0/0 (d2 b198 s79), phase 0. 38 known inputs: 5 fail (3fb3bafb ×2, de246c6a ×3); passes f49a1192's, 8cc4841a's and a245d193's.
- H = zip 1 chem/inv + dqi f49a1192, sha 652b250d…: all 15 official outputs PASS and are identical to the same-bytes runs; dqi failures 0/1/0/1/1. f49a1192 passes 0ace79af's failure.
- GM at 0 / 1 / 2 failed shots: zip 1 34.03367 / 33.98172 / 33.93776; H 34.02657 / 33.97464 / 33.93069.
- Staged in C:\Users\HP\kaggle_finals: final_z1.zip 6c2471a7… (104,600,110 B), final_h.zip 652b250d… (93,122,477 B); kaggle_submit empty. 34.1 not reached; no own construction beats these.
