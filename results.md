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
