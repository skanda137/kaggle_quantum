# v36 checks — the 33.94 set, our levers on it, and the hybrid, 2026-12-24

Brief v34 calls this file `checks_v34.md`. The number v34 was already used here (the `v34_*` scripts; `checks_v35.md` covers v34–v35), so this is v36.

Scripts: `v36_verify_s7.sh`, `v36_inv_probe.py`, `v36_inv_drop.py`, `v36_chem_mix.sh`, `own/build/v36_build_hybrid.py`, `v36_verify_hybrid.sh`, `v36_gm.py`. Run outputs are in `~/qcc/runs/v36`, `~/qcc/dl/s7_20261224/v`, `~/qcc/build/chemmix_20261224` and `~/qcc/build/hybrid_20261224/v`.

## The new public set (`Downloads\submission (5).zip`, sha256 be07f82555b4b182b010caa38b01d0cfe6f965a32d3ad2bca62475a193a67709)

All 18 members differ from the 33.83 set (edb5f77c…).

| task | 33.83 set | new set | GM |
|---|---|---|---|
| invsqrt | d7c2b757, 59,153.34; 1,405.25 Toffolis/shot, T base 1.0 | 064a11bf, 58,597.44; 1,388.66 Toffolis/shot, T base 5.5 | +0.107 |
| chem | 12,862 Toffolis, 3,220/pass, npz c51abff3, 244,109,794.94 | 12,856 Toffolis, 3,217/pass, npz 0fd9ad9c, 243,995,920.30 | +0.005 |
| dqi | a245d193, mean T 315,697.0, Q 900 | 8cc4841a, mean T 315,663.4, Q 900 | +0.001 |

Official verifiers (unmodified, saved files, format kmb), 5 fixed salts, `~/qcc/dl/s7_20261224/v` (measured):

| salt | chem cost | invsqrt cost | invsqrt worst err/tol | dqi mean T | dqi fails (value+phase) | dqi source | GM |
|---|---|---|---|---|---|---|---|
| '' | 243,995,920.30 | 58,597.439 | 0.99874 | 315,665.1 | 0+0 | 8cc4841a | 33.94355 |
| draw-01 | 243,995,920.30 | 58,597.437 | 0.99874 | 315,665.1 | 2+0 | 8cc4841a | 33.84790 |
| draw-02 | 243,995,920.30 | 58,597.455 | 0.99874 | 315,660.3 | 2+0 | 8cc4841a | 33.84806 |
| draw-03 | 243,995,920.30 | 58,597.471 | 0.99874 | 315,661.3 | 1+0 | 8cc4841a | 33.89187 |
| draw-04 | 243,995,920.30 | 58,597.445 | 0.99874 | 315,665.4 | 0+0 | 8cc4841a | 33.94353 |

DQI failures (value + phase) in the 5 fixed draws:

| file | '' | draw-01 | draw-02 | draw-03 | draw-04 | total |
|---|---|---|---|---|---|---|
| 8cc4841a (new set) | 0+0 | 2+0 | 2+0 | 1+0 | 0+0 | 5 |
| a245d193 (33.82 and 33.83 sets) | 0+0 | 1+0 | 0+0 | 0+0 | 1+0 | 2 |

| adoption check | new set as downloaded | hybrid |
|---|---|---|
| official verifiers, 5 fixed salts | PASS | PASS (by identity, below) |
| phase errors | 0 | 0 |
| failing-input replay on its DQI | not run in v36; run in v37 (`checks_v37.md`) | done on a245d193 in v31 (`checks_v31.md`) |

## Our levers on the new set

| lever | result |
|---|---|
| invsqrt angle refit, free global constant, all 3,133,452 x | margin 44,650,118 units as is, 44,650,116 refit: gain 0 |
| drop one rotation, refit the other 32 and the constant | 9 measured infeasible (k = 16, 25–32); the other 24 unproven in v36 (output not saved); all 33 rerun in v37 |
| duplicate, complementary or constant rotation columns | none; rank of [V \| 1] = 34 |
| merge the 8 T gates into rotations | not possible; upper bound was +0.009 GM |
| loader mix: new set with loader k from the 33.83 set's family, official verifier, salt '' | 3,218/pass for k = 0, 1, 7 (cost 244,033,878.59); 3,217/pass for the other 12 (243,995,920.30, equal to the new set): no gain |
| old npz with the new loaders | λ_eff lower by 4.6e-8: not built |

Rotation drop: feasible only if the best margin is > 0.

| k | best margin (units of 2^-64 turn) |
|---|---|
| 16 | −65,427,629 (the best of all 33) |
| 25 | −5.76e17 |
| 26 | −3.60e16 |
| 27 | −2.25e15 |
| 28 | −2,085,506,144 |
| 29 | −5.50e11 |
| 30 | −3.43e10 |
| 31 | −8.80e12 |
| 32 | −1.41e14 |
| 0–15, 17–24 | **unproven**: the first run's per-k output was not saved (only its best, k = 16, was carried over). Rerun in v37. |

The first run stopped at k = 25 (HiGHS status 15). With per-problem scaling, 25–32 ran and k = 16 reproduced exactly (`drop_rest.txt`).

## The hybrid

New set with `dqi.kmb` replaced by a245d193. Zip `~/qcc/build/hybrid_20261224/submission.zip`, 73,047,484 bytes, sha256 `d7b414bf4f830850b78445feb975697d8ed2080df1c082173a83020e781d2d66`. The other 17 members are byte-identical to the new set's, and `dqi.kmb` is identical to the 33.82 set's.

| member | sha256 |
|---|---|
| `dfthcsos/angle_k_0.kmb` | 8270fee2e5fa5a59851a0a5dc0248e5bc67c4c50c97ae4a19ea063cb226d9691 |
| `dfthcsos/angle_k_1.kmb` | 7a58751fb1a9ff727a771377716a4062b98d84add174676e6b8e6cbd5c39e48c |
| `dfthcsos/angle_k_10.kmb` | eb6f9516a332f5eaa6240d5942f7f48e6e2d1b7190f4d8a2ad61a335251d5ad7 |
| `dfthcsos/angle_k_11.kmb` | 9010d0aadc80fc47323db23bcc4b592ed7f3bb18cc454d146e711c1b6154890e |
| `dfthcsos/angle_k_12.kmb` | ad9fc4e2f79101a53149ebf540ab84c3ee257afd85e06da15f689d88b3a65f8d |
| `dfthcsos/angle_k_13.kmb` | bd2b8f37fdf08d13bc886532d11dbc5148dc2d0e919cee35f225e1d72aed29c4 |
| `dfthcsos/angle_k_14.kmb` | ad7390e5c57c66b22b328d34f479a560d27ebe30c3631dfdcacac252db728e0c |
| `dfthcsos/angle_k_2.kmb` | f3bb54f8abd6ac7cf2c3429ad193258f26964a8f1f9b9f175592ea8ba4b91be9 |
| `dfthcsos/angle_k_3.kmb` | e8245d445243d8ef250e5da0730ab4d3407573d291b2d7ae5ecbde460eed3cf9 |
| `dfthcsos/angle_k_4.kmb` | c0535f7234603a48583c22cd5ae78acae4f2606d13b578c1a9dece43d90e540a |
| `dfthcsos/angle_k_5.kmb` | 3c6a00fbe14adbbb6fbce33f405a0ccba4f50341bcc7afd5b102f612c02ecf70 |
| `dfthcsos/angle_k_6.kmb` | 520026a8fee5b4750c35e9f058532c03459104444fee0e3028947af3923165f7 |
| `dfthcsos/angle_k_7.kmb` | 947eb7e75d72cfc3b5e36f981e00e4b1515eeed90351faf8e67d86c0bd2ce314 |
| `dfthcsos/angle_k_8.kmb` | fe99e584a0ecc534062046e68b534209a2c302aaa67a09e3ddf1535285ff86af |
| `dfthcsos/angle_k_9.kmb` | 6fd33bd619cbd6138b5c8b46cea9dd17016666f711a71172704e54a04430fd92 |
| `dfthcsos/submission.npz` | 0fd9ad9c1d4ad2d4a29a2347d23c9231e0cbb806f90de6d29512e3166f3d3881 |
| `dqi.kmb` | a245d193675198e073675895a0bff2b2877d027625ad53ed8438a9f6113d5cb1 |
| `invsqrt.kmb` | 064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb |

Official verifiers on the hybrid's saved files (`~/qcc/build/hybrid_20261224/v`). The chemistry and invsqrt runs on all 5 salts and the DQI run on salt '' were made on the hybrid (measured). Every one of those 11 outputs equals, field for field, the output for the same bytes and salt in `~/qcc/dl/s7_20261224/v` (chem, invsqrt) or `~/qcc/dl/s5_20261223/v` (dqi): the verifier seeds from the circuit sha256 plus the salt (verify_submission_dqi.py:24–26, 300–304), so equal bytes give the same draw. The DQI run was stopped on 2026-12-24 after salt '' (v37 step 1); draws 01–04 are the v31 runs on the same a245d193 bytes (derived by identity).

| salt | chem cost | invsqrt cost | invsqrt worst err/tol | dqi mean T | dqi fails (value+phase) | dqi source | GM |
|---|---|---|---|---|---|---|---|
| '' | 243,995,920.30 | 58,597.439 | 0.99874 | 315,701.1 | 0+0 | hybrid run | 33.94225 |
| draw-01 | 243,995,920.30 | 58,597.437 | 0.99874 | 315,698.4 | 1+0 | v31 run, same a245d193 bytes | 33.89055 |
| draw-02 | 243,995,920.30 | 58,597.455 | 0.99874 | 315,695.2 | 0+0 | v31 run, same a245d193 bytes | 33.94246 |
| draw-03 | 243,995,920.30 | 58,597.471 | 0.99874 | 315,696.1 | 0+0 | v31 run, same a245d193 bytes | 33.94243 |
| draw-04 | 243,995,920.30 | 58,597.445 | 0.99874 | 315,694.1 | 1+0 | v31 run, same a245d193 bytes | 33.89070 |

Hybrid GM: 33.94225 on '' (0 failures). At the 5-draw mean T (315,697.0): 33.94240 at 0 failures, 33.89060 at 1, 33.84676 at 2 (derived, `v37_gm.py`).

DQI bytes of the candidate finals (two finals must differ here):

| candidate | dqi sha |
|---|---|
| apex 33.63550 | de246c6a |
| original 33.62344 | 3fb3bafb |
| hybrid, 33.82 set, 33.83 set | a245d193 |
| new 33.94 set | 8cc4841a |
