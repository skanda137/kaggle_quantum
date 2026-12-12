# v20 chemistry shape sensitivity and accuracy slack (2026-12-12, read-only, tables only)

Script: own/checks/chem_shape_sens.py (official scoreinfra.costs_prepare, unchanged, mirroring verify.heuristic_costs). Held fixed: loaders (6,450 Toffolis for 2 passes, 35 persistent + 82 temporary qubits) and lambda_eff 46.8615. Both would change in a real refit; this table prices the formula terms only. GM column: change in GM from the chemistry factor alone, at GM 33.62344.

## 1. Single-step neighbours of (R, B, C) = (9, 127, 45): T 12,872, Q 405

| shape | T | dT | Q | dQ | T x Q vs current | GM |
|---|---|---|---|---|---|---|
| (8, 127, 45) | 12,474 | -398 | 404 | -1 | 0.9667 | +0.382 |
| (9, 126, 45) | 12,870 | -2 | 405 | 0 | 0.9998 | +0.002 |
| (9, 125, 45) | 12,868 | -4 | 405 | 0 | 0.9997 | +0.003 |
| (9, 124, 45) | 12,866 | -6 | 405 | 0 | 0.9995 | +0.005 |
| (9, 123, 45) | 12,864 | -8 | 405 | 0 | 0.9994 | +0.007 |
| (9, 122, 45) | 12,862 | -10 | 405 | 0 | 0.9992 | +0.009 |
| (9, 121, 45) | 12,860 | -12 | 405 | 0 | 0.9991 | +0.010 |
| (9, 120, 45) | 12,858 | -14 | 405 | 0 | 0.9989 | +0.012 |
| (9, 119, 45) | 12,856 | -16 | 405 | 0 | 0.9988 | +0.014 |
| (9, 127, 44) | 12,791 | -81 | 405 | 0 | 0.9937 | +0.071 |
| (9, 127, 43) | 12,712 | -160 | 405 | 0 | 0.9876 | +0.140 |
| (9, 127, 42) | 12,633 | -239 | 405 | 0 | 0.9814 | +0.211 |

Shape reduction needed for -15.9% chemistry cost (T x Q <= 0.841, lambda fixed), first shape reaching it on each axis alone:

| axis | shape | T | Q | T x Q | GM |
|---|---|---|---|---|---|
| R | (4, 127, 45) | 10,836 | 400 | 0.8314 | +2.134 |
| B | (9, 63, 45) | 11,099 | 386 | 0.8218 | +2.273 |
| C | (9, 127, 20) | 10,836 | 402 | 0.8356 | +2.075 |

## 2. Accuracy slack at the current shape

Official chemistry verifier on the byte-identical 33.62 chemistry set (submission sha 3a80287f, salts swap-01..03, all identical):

| metric | value | limit | slack |
|---|---|---|---|
| error_1 | 19.9999999600 mHa | 20 mHa (`ERROR_1_THRESHOLD`) | 4.0e-8 mHa |
| error_2 | 19.9999999617 mHa | 20 mHa (`ERROR_2_THRESHOLD`) | 3.8e-8 mHa |

Both errors sit at the limit: the current factorization has no accuracy slack at this shape. Any smaller shape needs a refit that meets 20 mHa from scratch; the earlier C=44 test (one term dropped, no refit) gave 1,343-5,107 mHa.

## 3. Comparison with chemistry set 2bcbcb08

Not done: the notebook output with that set is not on this machine (newest file in Downloads is from 2026-12-05). Needs the downloaded files.
