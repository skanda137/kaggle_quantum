# checks v46 (2027-01-01): three new public zips, zip 1 (Z1) and hybrid H as the finals pair

V22's zip 7351d523 never reached this machine, so the v45 checks ran on zip 1 instead. Z1 has the same dqi and invsqrt bytes as the V22-class sets. All results below come from the official verifiers on saved files, the 5 fixed salts ('' and draw-01..04), and full invsqrt shots (200,540,928).

## Inputs (identified by sha256)
| zip | sha256 | dqi | invsqrt | npz | loaders |
|---|---|---|---|---|---|
| Z1 `submission (1).zip` | 6c2471a79cadd2b8e78dfb54642b1d43c1dbc0550b51997600e7f9d4b4102a30 | 0ace79af (980,611,517 B) | c821176a | 0fd9ad9c (ours) | 14 new, k0 ours |
| Z2 `submission (2).zip` | cc34fff42da2d3b5b55734141f3872f676cb24529815a247a138c27673b5a354 | 0ace79af | c821176a | 5a0f9d21 (new) | all new |
| Z3 `submission (3).zip` | e94688ff61f77dd87c71a72d3643af85d81c0148dd2ad6ebe7aceda671c8aea1 | 0ace79af | c821176a | 0fd9ad9c | all new (smaller files) |

- None of the zips has .json reports. All three have the same DQI and invsqrt bytes, so their different claimed methods only change the chemistry loaders.
- Full shas: dqi 0ace79afe56467951eb891743bb7fe2946393da5f4d7aefb32f8e48a600d83fe; invsqrt c821176aab85ad06070ca202c02bc91e0e0747f5c20cdcd89730e6c2b361481e.

## Chemistry
- Salt '':
  - Z1 and Z3 PASS at 242,895,129.74.
  - Z2 PASS at 242,895,129.51 (a GM difference of about 1e-8).
  - T 12,798 (3,188 per pass), Q 405, λ_eff 46.86209260, error_1 and error_2 both 0.0199999990.
  - Ours was 243,995,920.30 at 3,217 per pass.
- Toffolis per loader are the same in all three: 243 237 202 197 202 236 202 237 202 197 198 237 202 198 198.
  - Every position is at or below both aeb4a965 and be07f825.
  - A per-loader mix of our old loaders with the new ones therefore gains 0.

## invsqrt c821176a
- Versus 064a11bf: same 36 qubits, same 1,543 static Toffoli-like gates, same 33 rotation angles. CSWAP drops 53 → 6 and CZ-if rises 1,269 → 1,807.
- The measurement-uncompute detector (`v46_inv_uncomp.py`) finds 0 UNCOMPUTE and 0 NOOP among 1,283 depth-0 CCX. 064a11bf also gives 0.
- The probe (`v37_inv_probe.py`) gives E, V, tol and angles identical to 064a11bf (min margin 44,650,118, worst 0.998744). The v37/v38 rotation results therefore carry over.
- invsqrt is closed for our tools.

## Official verifiers, Z1 (saved files, 5 salts)
- chem: PASS ×5 at 242,895,129.74.
- invsqrt: PASS ×5, scores 58,449.106 / .115 / .110 / .131 / .087, T 1,384.535, worst 0.998744, full shots.
- dqi 0ace79af: PASS ×5, Q 900, mean T 315,381.7, phase errors 0. Value failures '' / d1 / d2 / d3 / d4 = 0 / 0 / 1 / 0 / 0. The single failure is draw-02 batch 198 shot 79 (weight 30).

## H = Z1 chem + invsqrt + dqi f49a1192
- Built by `own/build/v45_build_h.py` from Z1's download and f49a1192 (`~/qcc/build/pub_33946/unz/dqi.kmb`).
- 18 members re-read and matched.
- `submission.zip` is 93,122,477 B, sha256 652b250dcb443db9a7de88917a08304d741d99072e4eddcd8348d92f6ddcc624.
- Official verifiers on H's saved files, all 15 outputs (3 tasks × 5 salts): PASS, and each one is identical field-for-field to the same-bytes run. Chem and invsqrt match Z1; dqi matches the v41 runs of f49a1192.
- dqi f49a1192: mean T 315,578.9. Value failures 0 / 1 / 0 / 1 / 1, phase errors 0.

## DQI failures per draw (value+phase)
| dqi | '' | d1 | d2 | d3 | d4 | total |
|---|---|---|---|---|---|---|
| 0ace79af (Z1) | 0 | 0 | 1 | 0 | 0 | 1 |
| f49a1192 (H) | 0 | 1 | 0 | 1 | 1 | 3 |
| 8cc4841a (ref) | 0 | 2 | 2 | 1 | 0 | 5 |

## Replays (identity_test, phase 0 everywhere)
- The 38 known failing inputs on 0ace79af: 5 fail.
  - 3fb3bafb: survey-07 b157 s92, draw-04 b221 s181.
  - de246c6a: '' b315 s12, draw-02 b349 s94, draw-03 b182 s144.
  - 0ace79af passes all of a245d193's 2, 8cc4841a's 5 and f49a1192's 3.
- The same inputs on f49a1192 fail 15 of 38: the 5 above plus a245d193's 2, 8cc4841a's 5 and its own 3. f49a1192 passes 0ace79af's own failure (d2 b198 s79).
- Outside the 5 shared failures, the two DQIs' failures do not overlap. This is why the pair makes sense as two finals.

## GM (chem 242,895,129.74, invsqrt 58,449.106; `v37_gm.py`)
| set | dqi | mean T | GM 0 fail | GM 1 fail | GM 2 fail | fails/draw seen | GM at that rate |
|---|---|---|---|---|---|---|---|
| zip 1 | 0ace79af | 315,381.7 | 34.03367 | 33.98172 | 33.93776 | 0.2 | 34.02343 |
| H | f49a1192 | 315,578.9 | 34.02657 | 33.97464 | 33.93069 | 0.6 | 33.99674 |
| (ref) | 8cc4841a | 315,663.4 | 34.02354 | 33.97161 | 33.92766 | 1.0 | 33.97510 |

## Staged (C:\Users\HP\kaggle_finals; kaggle_submit stays empty)
- `final_z1.zip`: 6c2471a79cadd2b8e78dfb54642b1d43c1dbc0550b51997600e7f9d4b4102a30, 104,600,110 B (Z1 as downloaded).
- `final_h.zip`: 652b250dcb443db9a7de88917a08304d741d99072e4eddcd8348d92f6ddcc624, 93,122,477 B.
- Both copies were re-hashed after the copy. The two sets use different DQI bytes.

## Not done / open
- 34.1 was not reached. Nothing of our own beats these sets:
  - chem: the loader mix gains 0;
  - invsqrt: closed;
  - DQI: 0ace79af is 197 Toffolis below f49a1192.
- `own/dqi/v46_dqi_probes.sh` (own DQI probes on 0ace79af) was written but not run, because the brief said to stop after the report.
- Z2 and Z3 were checked on chemistry, salt '' only. Their DQI and invsqrt bytes are Z1's.
