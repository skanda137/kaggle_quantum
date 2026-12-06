# v18 cost breakdown of the 33.62344 set (2026-12-06, read-only, counts only)

Sources: official verifier outputs on the swapped-copy build (salts swap-01..03; chemistry and invsqrt byte-identical to pins_33_62344.json), the chemistry verifier's `resources` dict, own/invsqrt/stage_profile.py and own/checks/dqi_profile.py (static counts from the pinned files).

Target: +2.0 GM from 33.62 means x1.0595 on GM, x1.189 on the product of ratios, i.e. one task's cost x0.841 (-15.9%).

## 1. Task totals and unit prices

| task | Q | Toffolis (mean per shot) | other factor | cost | baseline | ratio |
|---|---|---|---|---|---|---|
| chemistry (cost = lambda_eff * T * Q) | 405 | 12,872 | lambda_eff 46.8615 | 244,296,643 | 3,355,599,588 | 13.736 |
| dqi (cost = R * Q^2 * T) | 900 | 316,112 (static 318,962) | R 1.19126 (0 fail) / 1.19673 (1 fail) | 3.0505e11 / 3.0642e11 | 2.4439e13 | 80.12 / 79.76 |
| invsqrt (cost = Q * C) | 36 | 1,433.25 (static 1,762) | C 1,670.2 T-eq (33 rotations, T 4.5) | 60,127.75 | 2,077,880 | 34.558 |

GM 33.62 at 0 dqi failures, 33.578 at 1 (the three swap salts).

Unit prices at GM 33.62 (handoff values confirmed): invsqrt qubit +0.317, invsqrt T-eq +0.0067, dqi qubit +0.025, 1,000 dqi Toffolis +0.036, chemistry qubit +0.028, chemistry Toffoli +0.00087, 1% chemistry lambda +0.113.

Needed for +2.0 alone (exact, not linearised): invsqrt -5.72 qubits or -265.6 T-eq; dqi -74.6 qubits or -50,260 Toffolis; chemistry -64.4 qubits, -2,047 Toffolis or -15.9% lambda. Mismatch with the handoff: it gave 55k dqi Toffolis, about 80 dqi qubits and 2,300 chemistry Toffolis by dividing 2.0 by the unit price; the exact figures are smaller because the gain is convex. Same conclusion.

## 2-3. Components, share, and the cut each would need alone

Flag = the needed cut is under 50% of the component's own size (arithmetically possible; says nothing about feasibility).

### Chemistry (Toffolis 12,872; Q = persistent 118 + max temporary 287)

| component | Toffolis | share | cut needed alone | flag |
|---|---|---|---|---|
| angle loaders, 2 passes x 3,225 | 6,450 | 50.1% | 31.7% | yes |
| inner state prep | 4,137 | 32.1% | 49.5% | yes (barely) |
| Givens rotations | 1,950 | 15.1% | 105% | no |
| outer state prep | 335 | 2.6% | (under 10%) | - |

| qubit component | qubits | share of Q | cut needed alone (64.4) | flag |
|---|---|---|---|---|
| temporary (inner state prep 287; loaders 82) | 287 | 70.9% | 22.4% | yes |
| persistent (loaders 35, state prep 83) | 118 | 29.1% | 54.6% | no |

lambda_eff: -15.9% needed (flag yes; lambda is its own factor).

### invsqrt (C = 1,670.2 T-eq: Toffolis 1,433.25, rotations 235.9, T 1.1)

Stages are inferred (no named work registers). Conditional Toffolis run on 34.4% of shots on average (1,433.25 = 1,261 unconditional + 0.344 x 501 conditional); that fraction is applied evenly to each stage.

| component | static 3q (uncond + cond) | expected T-eq | share of C | cut needed alone (265.6) | flag |
|---|---|---|---|---|---|
| A forward arithmetic (lines 0-10,174) | 622 + 1 | 622.3 | 37.3% | 42.7% | yes |
| D lines 23,000-end | 412 + 158 | 466.4 | 27.9% | 57.0% | no |
| rotations (33 x 7.15 T-eq) | - | 235.9 | 14.1% | 113% | no |
| C lines 12,000-23,000 | 113 + 339 | 229.6 | 13.7% | 116% | no |
| B rotation block, Toffolis (10,174-12,000) | 114 + 3 | 115.0 | 6.9% | (under 10%) | - |

| qubit component | qubits | cut needed alone (5.72) | flag |
|---|---|---|---|
| x input register (fixed width 22) | 22 | - | - |
| work qubits q22-q35 | 14 | 41% | yes (but v17 Phase 0: all 36 live at 298 checkpoints in all 4 stages) |

### dqi (T 316,112; Q 900)

Named components (syndrome / EEA decoder / rest) cannot be read from the file: the only registers are S0-S69 (840 qubits, 12 each) and E0-E4094 (49,140 classical bits). Ops 0-82,247,929 (62% of ops) are classical bit operations with zero Toffolis. The quantum part (ops 82.2M-132.0M) has its 318,962 static 3-qubit ops spread with no window of 2.5% of ops above 13.9% (40-window profile: windows 24-39, largest 13.88%, 11.64%, 9.98%). No window alone could give +2.0 (each would need over 100% of itself).

| qubit component | qubits | share of Q | cut needed alone (74.6) | flag |
|---|---|---|---|---|
| S syndrome registers (70 x 12, problem size) | 840 | 93.3% | 8.9% | yes, but this is the problem's register width |
| other (work) qubits | 60 | 6.7% | 124% | no |

Toffolis: -50,260 (15.9%) needed; not attributable to a named component.

## Summary of flags
Chemistry: loaders (31.7% cut), inner state prep (49.5%), temporary qubits (22.4%), lambda_eff (15.9%). invsqrt: stage A Toffolis (42.7%), work qubits (41%, contradicted by v17 Phase 0). dqi: none attributable; the syndrome-width flag concerns a fixed problem register.
