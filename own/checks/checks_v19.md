# v19 evidence checks (2026-12-06, read-only, facts only)

## Check 1: dqi syndrome qubits (33.62 dqi, sha 3fb3bafb…)

Verifier text (verifiers/dqi/verify_submission_dqi.py, docstring lines 7-11):
> Registers (little-endian, width `b`, pairwise disjoint, no other registers allowed):
>     S0..S{n-1}  Quantum syndrome registers (`km.q`). Hold `S_i = sum_j e_j alpha^{(i+1) j}`.
>     E0..E{m-1}  Classical MBUC outcome registers (`km.b`). Hold `M_0..M_{m-1}` on input.
>
> Contract: on each shot, `S0..S{n-1}` must be restored, all other qubits must return to |0> …

Enforced in `validate_registers` (lines 205-230): register names must be exactly S0..S69 and E0..E4094; each S register must be `degree` (12) qubits, each E register 12 classical bits; S qubits must not overlap. `run_batch` writes the sampled syndromes into the S qubits before `sim.do(circuit)`, reads them back after and counts any difference as a value error; every qubit outside S is read as junk. The score uses `circuit.num_qubits`, which includes all S qubits.

So the S registers are both the input and the output: 70 x 12 = 840 distinct qubits are required by the contract, and they count towards Q. Q >= 840 for any valid circuit.

| item | value |
|---|---|
| S registers / qubits / distinct | 70 / 840 / 840 |
| first quantum op (ops before are classical bit ops) | 82,247,929 |
| first touch of the S registers | 82,247,929 to 82,255,143 |
| last touch of the S registers | 132,045,314 to 132,045,994 (circuit ends at 132,046,043) |
| S registers inside their first-last span, 41 even points over the quantum part | 1, then 70 at all 39 interior points, then 0 |
| non-S qubits | 60; first touch 82,255,946-82,300,410, last touch 131,968,020-132,042,853 |

Arithmetic: at the contract floor Q = 840 (no other qubits), Q^2 falls by (840/900)^2 = 0.871, i.e. -12.9% dqi cost, short of the -15.9% needed for +2.0 alone. The 8.9% cut in syndrome qubits from the v18 report is not available: the register width is set by the verifier.

## Check 2: chemistry 287 temporary qubits

These are not circuit qubits. `heuristic_costs` in verifiers/dfthcsos/verify.py computes them from `SpinFreeData_V1(R, B, C, N=76, chi=KEEP_BITS=10, beta=brot)` (scoreinfra/costs_prepare.py) using only the shape of W (R=9, B=127, C=45) and brot=7. The qubit total is persistent + max(temporaries): loaders 35 + 82 (batch_size 5 x brot 7 persistent; from the circuits), outer state prep 40 + 90, inner state prep 43 + 287 (formula). Q = 35 + 40 + 43 + max(82, 90, 287) = 405.

| role | persistent | temporary | source |
|---|---|---|---|
| angle loaders (15 circuits, max 128 qubits incl. 11 selection) | 35 | 82 | circuits |
| outer state prep | 40 | 90 | formula |
| inner state prep (QROAM + uniform terms) | 43 | 287 | formula |
| total counted | 118 | 287 (max) | |

First/last use and peak live per stage are not defined for the formula terms; only the loader circuits exist as circuits, and their 82 temporaries sit under the 287 maximum.

The only size parameter inside the formula is the inner QROAM block exponent k. The model sets it itself (`find_qroam_size_to_minimize_global_temp_ancilla`, `optimize_qubits=True`): start at the Toffoli-optimal k (6 here, b2 = 18), step down until the QROAM temporaries are below beta*(N-1) = 525. For this shape that gives k = 4. A submission cannot set k; it follows from R, B, C and brot.

Tabulated with the official module unchanged (own/checks/chem_qroam_curve.py), loaders fixed at 6,450 Toffolis / 35 + 82 qubits:

| k | inner T | inner temp | total T | Q | T x Q | vs current |
|---|---|---|---|---|---|---|
| 0 | 52,467 | 21 | 61,202 | 208 | 12,730,016 | +144% |
| 1 | 26,565 | 38 | 35,300 | 208 | 7,342,400 | +41% |
| 2 | 13,641 | 73 | 22,376 | 208 | 4,654,208 | -10.7% |
| 3 | 7,233 | 144 | 15,968 | 262 | 4,183,616 | -19.7% |
| 4 (model, current) | 4,137 | 287 | 12,872 | 405 | 5,213,160 | 0 |
| 5 | 2,805 | 574 | 11,540 | 692 | 7,985,680 | +53% |
| 6 | 2,571 | 1,149 | 11,306 | 1,267 | 14,324,702 | +175% |

The current point is not the T x Q minimum of the formula (k = 3 would be 19.7% lower), but k is chosen inside the scoring model, not by the submission.

Loader batching: the loaders use batch_size 5 (persistent 35 = 5 x 7, 15 circuits). Toffolis per pass at other batch sizes cannot be read from the circuit; they would need loaders built for that batch size. Not tabulated.
