# v34–v35 checks — redesign search and the 33.83 set, 2026-12-23

Scripts: `v34_zpow_ctx.py`, `v34_inv_probe.py`, `v34_inv_lp.py`, `v34_inv_mbu_find.py`, `v34_npz_diff.py`, `v34_chem_model.py`, `v34_chem_check.py`, `v34_chem_e1.py`, `v34_chem_kkt.py`, `v34_chem_kkt2.py`, `v34_chem_tie.py`, `v34_chem_opt.py`, `v35_kmx_diff.py`, `v35_inv_lpc.py`, `v35_inv_extra.py`, `v35_verify_s6.sh`. Run outputs are in `~/qcc/runs/v34`, `~/qcc/runs/v35` and `~/qcc/build/chemopt_20261223`.

## invsqrt (on 823de962, the 33.82 set)

| lever | result |
|---|---|
| probe: phase error and the 33 rotation bits for every x | reproduces the verifier (min margin 39,846,485 units at x = 383,949; eps 2.0564e-13); identical on two coin seeds |
| angle LP, no constant (cutting planes, all x) | optimum = current margin (gain 0) |
| drop one rotation, rest refit | infeasible for all 33 (smallest angle short by 6.5e7 units) |
| pure-uncompute Toffolis → HMR + CZ fixup | 0 (the 12 compute/uncompute pairs are the in-place controlled-XOR undo, targets hold other data) |
| fold the single T into a rotation | no: q19 is reset (HMR 10581) between the T (10580) and the next rotation (10588) |
| width 35 | 519 of 3,887 depth-0 checkpoints have all 36 qubits live |
| angle LP with a free global constant | margin 44,835,455 (×1.125): −0.786 Toffoli-eq, the bound for the flip trick below |
| one extra rotation on an input bit x_i (with constant) | margin ×1.000 to ×1.052; every case costs ≥ 7.06 Toffoli-eq more |

## The 33.83 download (`Downloads\submission (5).zip`, sha256 edb5f77c12b81c23b4503f72bc2b0138f0cf4fd4184520cbc7be9bfa0660b3a8)

- **What changed.** Only `invsqrt.kmb` (d7c2b757…); the other 17 files are byte-identical to the 33.82 set.
- **The change.** Every rotation `Z_POW q a` becomes `X q; Z_POW q (2 − a′); X q`. That applies a′ to the bit plus a constant −a′, so the set of flipped rotations is a free global phase offset, and the angles are refit around it. Toffolis, rotation count and gates are otherwise unchanged (+70 X, +1 Z_POW, +4 CX).
- **Margin.** 44,834,995 units (×1.125); the free-constant LP bound is 44,835,455. The file is at the bound: a refit gains 0.00007 Toffoli-eq.

Official verifier on the saved file (`run_verifier.py`, format kmb), 5 fixed salts. Chemistry and DQI bytes equal the 33.82 set's, and their seeds come from their own bytes, so their v31 results carry over.

| salt | invsqrt cost | Toffolis/shot | T base | rotations | worst err/tol | GM (33.82 set → 33.83 set) |
|---|---|---|---|---|---|---|
| '' | 59,153.341 | 1,405.2499 | 1.0 | 33 | 0.99874 | 33.82494 → 33.83033 |
| draw-01 | 59,153.318 | 1,405.2492 | 1.0 | 33 | 0.99874 | 33.77341 → 33.77880 |
| draw-02 | 59,153.303 | 1,405.2488 | 1.0 | 33 | 0.99874 | 33.82515 → 33.83055 |
| draw-03 | 59,153.354 | 1,405.2503 | 1.0 | 33 | 0.99874 | 33.82511 → 33.83050 |
| draw-04 | 59,153.339 | 1,405.2498 | 1.0 | 33 | 0.99874 | 33.77356 → 33.77895 |

All PASS. The DQI file is the same a245d193 as the 33.82 set, so the two sets share their DQI draw.

## Chemistry refit (W, H2_I only; loaders and angle words fixed)

| check | result |
|---|---|
| model vs verifier at the 33.82/33.83 npz | error_1, error_2, Λ, E_gap, λ_eff equal (≤ 5e-17 on the errors) |
| analytic gradients vs finite differences | e2, Λ, gap, λ_eff within 1e-7 relative; e1 matches at h ≤ 1e-9 |
| error_1 along a random direction | jumps to 0.02005 / 0.0200025 for steps ≥ 1e-8: the row-to-eigenvector assignment flips |
| competing assignments at the point | swaps 7↔23 and 51↔73, cycle 7→14→23, and others; overlap-sum margin 7.501e-8 for each pair |
| KKT residual, constraints e1, e2, gap | 2.5e-4 of the gradient (descent direction exists) |
| … plus the pair ties | 2.1e-4 |
| feasible-direction optimiser with every competing assignment as a tie constraint, 3 w_B entries held at 0, margins at the input's own values | no step lowers λ_eff: along the projected direction λ_eff rises 8e-12 to 1e-9 at every step size; the point is a local optimum of the full problem |
