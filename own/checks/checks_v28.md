# v28 — ladder instance identity census (apex dqi, read-only)

File: `~/qcc/dl/apex_20261214/unz/dqi.kmb`, sha256 `de246c6aac93e971d46258b0a556933ad56beb9ef889d8310aa628b28a2ac470`.
Read-only mmap; no file written, no circuit built. Scripts `v28_ladder.py`, `v28_anc.py`; full log
`~/qcc/runs/v28_ladder.log`, per-instance arrays `~/qcc/runs/v28_ladder.npz` (both outside the repo).

## 0. Which clusters are "shape 0"

| 11-Toffoli clusters | 4,054 |
|---|---|
| distinct opcode strings among them | 26 |
| the canonical 32-op ladder | **4,025** |
| other 11-Toffoli clusters | 29, of 289–577 ops, CX-heavy (4×331, 2×289, 1×408, 1×333, 1×577, …) |

All tables below cover the 4,025 canonical instances. The 29 others are a different gadget that happens
to carry 11 Toffolis and are excluded.

Extraction is positional, not by register class: rung 1 is `CCX(c1, c2) -> a1`, rungs 2–10 are
`CCX(a_{k-1}, c_{k+1}) -> a_k`, the last op is `CCZ(a10, c12) -> target`. Each instance is asserted to
have 12 distinct controls, 10 distinct intermediates, 21 Z gates and a carry equal to the previous
intermediate, or the run throws.

## 1. Per-instance record — three consecutive instances

| field | instance at ops [99,738,153, 99,738,184] |
|---|---|
| 12 controls, in order | S65[0], S65[1], S65[2], S65[3], S65[4], S65[5], S65[6], S65[7], S65[8], S65[9], S65[10], S65[11] |
| CCZ target | S11[0] |
| 10 intermediates | anc30, anc15, anc168, anc85, anc261, anc83, anc48, anc97, anc162, anc81 |
| 21 Z qubits | S65[1], S65[0], then S65[2..11] twice each, then S65[11] |
| condition stack | scratch[49158] |

| field | instance at ops [99,738,566, 99,738,597] |
|---|---|
| 12 controls, in order | S61[0] … S61[11] |
| CCZ target | S15[0] |
| 10 intermediates | anc30, anc15, anc168, anc85, anc261, anc83, anc48, anc97, anc162, anc81 |
| 21 Z qubits | S61[1], S61[0], then S61[2..11] twice each, then S61[11] |
| condition stack | scratch[49159] |

| field | instance at ops [99,738,993, 99,739,024] |
|---|---|
| 12 controls, in order | S56[0] … S56[11] |
| CCZ target | S10[0] |
| 10 intermediates | anc30, anc15, anc168, anc85, anc261, anc83, anc48, anc97, anc162, anc81 |
| 21 Z qubits | S56[1], S56[0], then S56[2..11] twice each, then S56[11] |
| condition stack | scratch[49158] |

Every Z gate lands on the instance's own control register. The condition nesting depth over the whole
Toffoli region reaches 4; 515,340 PUSH ops occur in the region.

## 2. Distinct (control tuple, CCZ target) pairs

| measure | value |
|---|---|
| canonical instances | 4,025 |
| **distinct (control tuple, target) pairs** | **33** |
| distinct control tuples | 32 |
| distinct CCZ targets | 32 |
| pairs occurring exactly once | 1 |
| instances per pair | 126–128 for the 32 repeating pairs |

Top 20 by instance count:

| # | instances | controls → CCZ target |
|---|---|---|
| 0 | 128 | S61[0..11] → S15[0] |
| 1 | 128 | S53[0..11] → S23[0] |
| 2 | 128 | S32[0..11] → S34[0] |
| 3 | 128 | S33[0..11] → S43[0] |
| 4 | 128 | S21[0..11] → S55[0] |
| 5 | 127 | S56[0..11] → S10[0] |
| 6 | 127 | S57[0..11] → S19[0] |
| 7 | 127 | S48[0..11] → S18[0] |
| 8 | 127 | S45[0..11] → S31[0] |
| 9 | 127 | S41[0..11] → S35[0] |
| 10 | 127 | S28[0..11] → S38[0] |
| 11 | 127 | S8[0..11] → S58[0] |
| 12 | 126 | S65[0..11] → S11[0] |
| 13 | 126 | S37[0..11] → S39[0] |
| 14 | 126 | S29[0..11] → S47[0] |
| 15 | 126 | S16[0..11] → S50[0] |
| 16 | 126 | S17[0..11] → S59[0] |
| 17 | 126 | S12[0..11] → S54[0] |
| 18 | 126 | S9[0..11] → S67[0] |
| 19 | 126 | anc78, anc63, anc131, anc328, anc280, anc217, anc40, anc67, anc44, anc72, anc243, anc115 → S7[0] |

32 of the 33 control tuples are one whole syndrome register in bit order `S*[0..11]`; one tuple is
12 ancillas. **The instances are not distinct — they share qubits heavily**, about 127 instances per
(control, target) pair.

### Intermediates

| measure | value |
|---|---|
| distinct intermediate tuples across 4,025 instances | 2 |
| the dominant tuple | anc30, anc15, anc168, anc85, anc261, anc83, anc48, anc97, anc162, anc81 — **4,024 instances** |
| the other | the same 10 ancillas permuted — 1 instance |
| distinct ancillas used as an intermediate anywhere | **10** |

All 4,025 instances share one set of 10 ladder ancillas.

## 3. Writes to the 13 qubits between consecutive instances of the same pair

A write = an op naming one of the 13 qubits (12 controls + CCZ target) as a target:
CCX → stream 4, CX → stream 6, SWAP → streams 5 and 6, X / R / HMR → stream 7.
Diagonal gates (Z, CZ, CCZ) and use as a control are not counted.
The top 5 pairs cover 65 distinct qubits.

| pair | instances | gaps | **gaps with zero writes** | total writes | writes/gap min | median | max | opcodes seen |
|---|---|---|---|---|---|---|---|---|
| S61[0..11] → S15[0] | 128 | 127 | **0 of 127** | 62,725 | 408 | 501 | 549 | CX only |
| S53[0..11] → S23[0] | 128 | 127 | **0 of 127** | 63,631 | 427 | 502 | 553 | CX only |
| S32[0..11] → S34[0] | 128 | 127 | **0 of 127** | 70,695 | 442 | 558 | 623 | CX only |
| S33[0..11] → S43[0] | 128 | 127 | **0 of 127** | 54,416 | 364 | 432 | 474 | CX only |
| S21[0..11] → S55[0] | 128 | 127 | **0 of 127** | 55,901 | 375 | 443 | 481 | CX only |

First 8 gaps of pair 0 (`S61[0..11] → S15[0]`):

| gap | ops apart | writes |
|---|---|---|
| 99,738,598 → 99,771,584 | 32,986 | 411 CX |
| 99,771,616 → 99,807,715 | 36,099 | 480 CX |
| 99,807,747 → 99,845,233 | 37,486 | 489 CX |
| 99,845,265 → 99,881,426 | 36,161 | 461 CX |
| 99,881,458 → 99,920,424 | 38,966 | 519 CX |
| 99,920,456 → 99,959,012 | 38,556 | 488 CX |
| 99,959,044 → 99,997,417 | 38,373 | 545 CX |
| 99,997,449 → 100,035,937 | 38,488 | 539 CX |

**Not one gap, in any of the five pairs, is free of writes to the gate's own qubits.** Consecutive
instances of the same pair sit 33,000–39,000 ops apart with 364–623 CX gates rewriting the very
register they are controlled on.

### The shared ladder ancillas

| measure | value |
|---|---|
| write-ops in the file landing on the 10 shared ancillas | 750,789 — CX×615,154, CCX×46,988, HMR×41,633, R×28,773, SWAP×12,700, X×5,541 |
| writes to them inside an instance | exactly 10, every instance (the 10 CCX rungs) |
| writes to them between consecutive instances in global order | **exactly 17, in every one of the 4,024 gaps** (min = median = max = 17) |
| gaps with zero such writes | 0 of 4,024 |

The ladder is not uncomputed inside the cluster; a fixed 17-op cleanup on the shared ancillas runs
between every pair of consecutive instances.

## 4. Condition bits

| measure | value |
|---|---|
| **distinct condition bit ids across all 4,025 instances** | **2** |
| E bits among them | 0 |
| scratch bits among them | 2 — scratch[49158] and scratch[49159] |
| id range | 49,158–49,159, just past the E range (E bits end at 49,139) |
| writes per condition bit over the whole file | 27,062 and 27,372 |
| bits written exactly once | **0 of 2** |
| bits never written | 0 of 2 |
| bits whose first write is after their first use here | 0 of 2 |

Each of the two condition bits is rewritten roughly 27,000 times across the file, so the bit's value at
one instance is not the value at the next; it is recomputed in between.

## 5. Instances by number of active conditions

| active conditions | instances |
|---|---|
| 0 | 0 |
| 1 | **4,025** |
| 2 or more | 0 |

Every canonical instance sits under exactly one condition bit, one of the two above.

## 6. Price, for reference

| change | value |
|---|---|
| all 4,025 ladders removed | −44,275 static Toffolis = 13.88% of 318,924, worth ≈ +1.57 GM |
| instances needed for 33.63550 → 34.0 | −10,060 Toffolis ÷ 11 ≈ **915 instances** |
| instances with a write-free gap to their pair-predecessor | **0** |
