# v21 refit notebooks, read as JSON only (2026-12-12; no code executed)

Files (each copied into its own new folder under ~/qcc/dl/):
- google-quantum-ai-public-input-chemistry-refit.ipynb, sha256 0ac1dea3…, 10 cells, title "Google Quantum AI | Refit the Scored Portfolio". Note: the brief asked for mzishran/google-quantum-ai-chemistry-refit-frontier; this file's name and title differ, so it may be another notebook.
- qcc-past-the-one-norm-kink-lb-33-63200.ipynb, sha256 7496fee0…, 13 cells, title "QCC | Past the One-Norm Kink | LB 33.63200".

## Does either try R below 9?
No. Both read the shape from the existing table and keep it:
- Past the One-Norm Kink, cell 11 line 41: `self.R, self.B, self.C = R, B, C = z['W'].shape`; line 38: "lambda_eff and the three gates of a table at fixed words, differentiable in (W, H2_I)"; line 66 unpacks only W (R x B x C) and H2_I (R x C). Cell 4 line 5: "chemistry: Q · T · λ_eff, with Q and T fixed by the loaders and the table's shape".
- Refit the Scored Portfolio, cell 2: "Search from the scored V22 weights"; cell 3 optimises the existing weights (variables reshaped to the existing point, cell 3 lines 149, 194, 202). No rank, shape or R value is set anywhere (searched for rank, R=, (9,127, shape).

## Objective and solver
| notebook | variables | objective | constraints | solver |
|---|---|---|---|---|
| Refit the Scored Portfolio | W, H2_I at fixed shape and words | lambda_eff (cell 3 lines 128-136) | error_1, error_2 <= 0.02 - error_margin; E_gap >= floor + gap_margin (cell 4 line 67) | own `optimize` (cell 3 line 168): gradient steps with Newton projection onto the constraints, a smoothing schedule, polish; scipy `linear_sum_assignment` for eigenvalue matching |
| Past the One-Norm Kink | W, H2_I at fixed shape and words | lambda_eff with a smoothed one-norm sqrt(w^2+eps^2)-eps, then the exact one-norm (cell 11 lines 59-63) | error_1 = error_2 = 0.02 - 4e-11, E_gap = floor + 2e-11 (cell 11 lines 9, 14, 62) | torch float64; reduced-gradient L-BFGS with Armijo steps and projection back onto the constraints (lines 82-123), then OWL-QN on the exact one-norm (lines 131-170) |

## What R = 8 would need
- The verifier's angle-word table has N + R*B rows (verify.py lines 195, 280-286): 76 + 9 x 127 = 1,219 now; R = 8 gives 1,092. The loader circuits load that table, so R = 8 needs new loader circuits for the smaller table, plus a new W (8 x 127 x 45) and H2_I (8 x 45). The refit code takes the words as fixed input, so it cannot drop a rank by itself.
- Break-even: by the formula, R 9 -> 8 gives T x Q 0.9667 (v20). The gain holds only if lambda_eff rises by less than 1/0.9667 - 1 = 3.4%.

## Other fact in the files
Past the One-Norm Kink, cell 1: version 12 (10 December) uses maoxin123's 3,220-Toffoli loaders with refit weights: lambda_eff 46.862378336, chemistry cost 244,111,283.61, "33.63200 (expected)", reported public LB 33.63200. Our chemistry cost is 244,296,643 (loaders 3,225 per pass). Not verified here: its 18 files are not on this machine.
