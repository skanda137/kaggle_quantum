# v32 checks — invsqrt census (read-only), 2026-12-23

New invsqrt = 823de962… (from the 33.82 set). Old invsqrt = e7528f5d… (apex set, 60,112). Scripts: `v32_inv_ops.py` (opcode histogram), `v32_inv_rate.py` (per-Toffoli execution rate), `v32_inv_census.py` (shapes and diff), `v32_inv_show.py` (instance listings), `v32_inv_dead.py` (dead Toffolis). Outputs are in `~/qcc/runs/v33/`. No circuit was modified or verified anew. The verifier figures are from the v31 runs (salt '').

## 1. Zip identity

| file | sha256 | bytes |
|---|---|---|
| `Downloads\submission.zip` (the download formerly named `submission (5).zip`; it is now the only file of that size in Downloads) | 69bc45e5381712d1c81c6bfd682c94031bc3ab312326587cfd9735f90efba4cd | 93,293,755 |
| `~/qcc/dl/s5_20261223/download.zip` (the copy every v31 verifier run used) | 69bc45e5381712d1c81c6bfd682c94031bc3ab312326587cfd9735f90efba4cd | 93,293,755 |

Equal (asserted by sha256sum).

## 2. Cost split

| | new 823de962 | old e7528f5d |
|---|---|---|
| Q (qubits) | 36 | 36 |
| static Toffoli-like (CCX + CSWAP + CCZ) | 1,744 (1,652 + 60 + 32) | 1,783 (1,701 + 54 + 28) |
| mean Toffolis per shot (verifier) | 1,405.2496 | 1,432.8120 |
| mean Toffolis per shot (coin model, 2^20 samples) | 1,405.2651 | 1,432.8011 |
| T base (per shot) / 4 | 1.0000 / 4 = 0.2500 | 4.4996 / 4 = 1.1249 |
| rotations | 33 | 33 |
| rotation eps | 2.0564e-13 | 3.0347e-13 |
| T per rotation (0.56 log2(1/eps) + 5.3) | 28.9012 | 28.5868 |
| rotation T / 4 | 953.739 / 4 = 238.435 | 943.363 / 4 = 235.841 |
| Toffoli-equivalent (sum) | 1,643.9342 (verifier 1,643.9342) | 1,669.7777 (verifier 1,669.7777) |
| score Q × C | 59,181.63 | 60,112.00 |
| worst error / tolerance | 0.99981 (x = 27) | 0.99882 (x = 484) |
| HMR | 1,468 | 1,614 |
| ops | 30,978 | 35,541 |

The verifier scores rotation eps from the smallest margin seen. Each halving of the margin costs 33 × 0.56 / 4 = 4.62 Toffoli-equivalents. The new file's tighter margin costs +2.59 Toffoli-equivalents in rotations against the old one.

Coin model: classical bits are written only by `HMR` (fair coin, independent of x) and `BIT_INVERT`. Every condition is `if b<k>` on such bits, so the mean Toffolis per shot do not depend on x. The model reproduces the verifier within 0.016 (new) and 0.011 (old) Toffolis, inside Monte Carlo error (about 0.02).

Execution-rate classes (new): 1,268 Toffolis always run, 132 at 0.5, 338 between 0.02 and 0.63, and 6 never in 2^20 samples (lines 21029, 21036, 21044, 21058, 21070, 21102). Old: 1,293 always, 202 at 0.5, 240 between 0.06 and 0.88, 48 never.

## 3. Top 15 shapes, new file

Cluster = run of Toffoli-like ops with no gap over 16 lines, from first to last Toffoli. Qubits and bits are renamed by first appearance, so a shape is an exact gate sequence on an operand pattern. The circuit has 465 clusters and 190 distinct shapes. The circuit has one register (`x`, q0–q21); q22–q35 are unnamed scratch. Roles are read from the first instance's listing (x bits used, carry pattern, phase gates).

| # | shape | inst | Tof/inst | ops/inst | static | expected | share | x-bits/inst | scratch/inst | stage | role |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 5240e000 | 13 | 8 | 49 | 104 | 104.00 | 7.40% | 15.8 | 3.2 | pre | ripple-carry adder over x8–x21, each carry uncomputed by HMR |
| 1 | 17b66a33 | 12 | 9 | 95 | 108 | 102.01 | 7.26% | 16.0 | 5.0 | post | adder uncompute with HMR + conditional Z/CZ fixups |
| 2 | cab1b28b | 9 | 8 | 43 | 72 | 72.00 | 5.12% | 15.9 | 8.1 | post | ripple-carry adder, carry out into x |
| 3 | 5e3c4f71 | 115 | 1 | 1 | 115 | 66.18 | 4.71% | 1.6 | 1.4 | pre 14, rot 1, post 100 | isolated AND (no other Toffoli within 16 lines; mixed roles) |
| 4 | 8a64de97 | 11 | 6 | 31 | 66 | 66.00 | 4.70% | 11.9 | 6.1 | pre | adder / comparator, carry out CCX into an x bit |
| 5 | 73b72ccc | 24 | 2 | 7 | 48 | 43.00 | 3.06% | 3.5 | 3.5 | pre 18, post 6 | 2-step carry fragment |
| 6 | c0d5eafb | 9 | 4 | 19 | 36 | 36.00 | 2.56% | 7.2 | 4.8 | pre | 4-step adder, carry out into x |
| 7 | c1d2926f | 1 | 28 | 151 | 28 | 28.00 | 1.99% | 20.0 | 10.0 | post | barrel shifter (24 CSWAP with CX parity fans) |
| 8 | ea93e3d9 | 1 | 21 | 45 | 21 | 21.00 | 1.49% | 18.0 | 12.0 | rot | controlled swap / controlled-XOR network on one control (rotation prep) |
| 9 | c2dcdfc9 | 2 | 10 | 58 | 20 | 20.00 | 1.42% | 21.0 | 9.0 | pre | ripple-carry adder over x1–x21 |
| 10 | f2b580f2 | 1 | 20 | 60 | 20 | 20.00 | 1.42% | 19.0 | 12.0 | post | controlled swap network (inverse of #8) |
| 11 | 0e1d758a | 2 | 9 | 50 | 18 | 18.00 | 1.28% | 18.0 | 8.0 | pre 1, post 1 | ripple-carry adder |
| 12 | a6d6bc59 | 6 | 3 | 13 | 18 | 18.00 | 1.28% | 4.5 | 5.5 | pre | 3-step carry chain into an x bit |
| 13 | 997faf08 | 1 | 17 | 112 | 17 | 17.00 | 1.21% | 19.0 | 12.0 | rot | phase application: bit products → Z_POW → HMR uncompute with conditional CZ |
| 14 | 133cd2a1 | 1 | 16 | 58 | 16 | 16.00 | 1.14% | 16.0 | 10.0 | pre | leading-zero flags: pairwise NOR of x bits chained into unary flags |

The top 15 cover 647.19 of 1,405.27 expected Toffolis (46.05%). Stage = position relative to the Z_POW lines (new: lines 10110–10852). Static and expected by stage: pre 618 / 618.00, rot 86 / 85.00, post 1,040 / 702.27.

The same census at an 8-line gap yields 751 clusters and 155 shapes. Its largest shape is the isolated AND (344 instances, 254.90 expected). The adders keep the same ranks.

## 4. Old → new diff

The two files differ in layout. The old one spreads its 33 rotations over lines 10174–35562, interleaved with uncompute. The new one applies all 33 within lines 10110–10852 and then uncomputes. Comparable split: before the first Z_POW, and from it on.

| stage | old static | new static | Δ static | old expected | new expected | Δ expected |
|---|---|---|---|---|---|---|
| before first Z_POW | 623 | 618 | −5 | 622.50 | 618.00 | −4.50 |
| from first Z_POW on | 1,160 | 1,126 | −34 | 810.30 | 787.27 | −23.03 |
| total | 1,783 | 1,744 | −39 | 1,432.80 | 1,405.27 | −27.54 (verifier −27.56) |

Toffoli-equivalent change −25.84 = Toffolis −27.56, T base −0.87, rotations +2.59.

Shape level (16-line gap): old 156 shapes, new 190, common 12. Expected Toffolis in common shapes: old 185.62, new 82.15. Expected Toffolis in shapes only in the old file: 1,247.18. Only in the new file: 1,323.11. Shapes that lost Toffolis, largest first:

| shape | role (from listing) | old inst × Tof | new inst × Tof | Δ expected |
|---|---|---|---|---|
| 9787e72f | ripple-carry adder with HMR carries (pre) | 24 × 8 | 0 | −192.00 |
| 99ef40bc | adder uncompute with conditional Z fixups | 8 × 8 | 0 | −64.00 |
| 0cae4e2b | adder uncompute with fixups, BIT_INVERT | 13 × 4 | 0 | −45.50 |
| 95dfcd41 | adder with HMR carries (pre) | 3 × 11 | 0 | −33.00 |
| 258ec940 | adder (pre) | 3 × 10 | 0 | −30.00 |
| b36eb7f9 | adder (rotation zone) | 3 × 10 | 0 | −30.00 |
| f3369e10 | controlled swap network (rotation zone) | 1 × 30 | 0 | −30.00 |
| 78006c68 | adder (pre) | 4 × 7 | 0 | −28.00 |
| 8e457fe4 | carry fragment (rotation zone) | 13 × 2 | 0 | −26.00 |
| 680cfbe2 | single conditional AND (`CCX … if b`) | 88 × 1 | 28 × 1 | −24.10 |

Largest gains: 5240e000 +104.00, 17b66a33 +102.01, cab1b28b +72.00, 8a64de97 +66.00, 73b72ccc +43.00, c0d5eafb +36.00, c1d2926f +28.00. The shape diff is mostly replacement (12 common shapes), so it does not isolate the saving; the stage table does.

## 5. Dead Toffolis

Definition (brief): a Toffoli whose result is never read before its qubit is measured or reset.

| check | new 823de962 | old e7528f5d |
|---|---|---|
| Toffoli-like ops processed | 1,744 | 1,783 |
| CCZ (phase only, no result qubit) | 32 | 28 |
| CCX / CSWAP results followed | 1,712 | 1,755 |
| constant-control Toffolis | 0 | 0 |
| (B) literal: target reset by an unconditional HMR before any read | **0** | **0** |
| (B) planted control (CCX → HMR, CZ fixup) found | yes, line 0 of 1 | yes |
| (A) symbolic: product never reaches a phase or the final state | **0** | **0** |
| (A) planted controls found (expect lines 0, 3, 5) | 0, 3, 5 | 0, 3, 5 |
| (A) final state not symbolically closed (residual atoms counted as roots) | x q0–q21, scratch q22, 23, 26, 27, 28, 32, 33 | x q0–q21, scratch q22, 25–29, 31, 34 |

The planted controls are inserted in memory before the first op; the file is not changed. They are (i) one dead AND discarded by `HMR` with a CZ fixup, (ii) a compute/uncompute pair around an unrelated CX, and (iii) an AND read by `Z`, which must stay live. (A) finds (i) and (ii), and (B) finds (i), which is the expected split. (A) is conservative: the XOR-set algebra cannot prove the final state restored, so residual atoms count as reads. It can miss a dead Toffoli but cannot invent one.

First read of each result, new file (B). The 1,652 CCX: CX source 934, Z 365, CCX control 217, CZ 79, Z_POW 27, CCZ 14, CSWAP 14, conditional HMR 2. The 60 CSWAP (two targets each): CX+CX 22, CSWAP+CSWAP 23, CX+CSWAP 7, with a CCX read 6, with a CZ read 2.

The 2 cases "next touched by a conditional HMR" are counted as read, so they are not proven dead:

| line | op | rate | what follows on the target q25 |
|---|---|---|---|
| 14671 | `CCX q32 q28 q25 if b287` | 0.1872 | writes at 14674, 14876–14879, 15063, 15295; `HMR q25 b338 if b336` at 15311; read by `CX q25 q11` at 15327 inside `if b339` |
| 14876 | `CCX q32 q28 q25 if b286` | 0.1871 | same path |

Combined expected executions: 0.374 Toffolis per shot.

The script asserts the planted lines exactly and that the planted run finds the same dead set outside the planted region. The counts per file (0 and 0) are printed, with the per-class verdicts above.
