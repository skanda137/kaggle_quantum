# v27 — Toffoli cluster census and E-bit semantics (apex dqi, read-only)

File: `~/qcc/dl/apex_20261214/unz/dqi.kmb`, sha256 `de246c6aac93e971d46258b0a556933ad56beb9ef889d8310aa628b28a2ac470`.
Read-only mmap; no file written, no circuit built. Scripts: `v27_census.py`, `v27_shape2.py`, `v27_which.py`.

Clusters = runs of Toffoli-class ops (`opcode & 0x70 == 0x30`) split at gaps > 100 ops, each taken as
`[first Toffoli, last Toffoli]`. 60,120 clusters, 318,924 static Toffolis, mean per shot 316,094.0400292969
(ratio 0.991127).

## 0. A decoding bug in v27's own first run, and its blast radius

Every op with bit `0x80` set consumes one entry from stream 9, `PUSH_CONDITION` (`0x81`) included:
`0x80`-set ops number 140 + 11,287,095 + 338,679 + 5,586 + 1,619,728 + 1,408,570 + 313,542 + 1,589 + 441
+ 563,940 + 2,067 + 53,641,980 + 146 = 69,183,503 = stream 9's length exactly. The first run excluded
`0x81` and so misread conditions after the first `PUSH` inside a cluster. Fixed; all tables below are from
the corrected run. The affected numbers were the condition operands only — Toffoli counts and shares come
from the opcode stream and were unchanged, as were §1's top-15 rows (none of those clusters contains a
`PUSH`) and the whole opcode-only census.

## 1. Cluster census

### 1a. Normalized by operand pattern (qubits and bits renamed by first appearance)

7,295 distinct shapes. "gated" = Toffolis sitting at condition nesting depth > 0.

| # | instances | Toff/inst | ops/inst | Toffolis | share of 318,924 | gated |
|---|---|---|---|---|---|---|
| 0 | 4,024 | 11 | 32 | 44,264 | 13.88% | 44,264 |
| 1 | 37,737 | 1 | 1 | 37,737 | 11.83% | 252 |
| 2 | 2,243 | 2 | 5 | 4,486 | 1.41% | 0 |
| 3 | 1,461 | 2 | 5 | 2,922 | 0.92% | 0 |
| 4 | 1 | 2,871 | 35,064 | 2,871 | 0.90% | 0 |
| 5 | 1,270 | 2 | 5 | 2,540 | 0.80% | 0 |
| 6 | 971 | 2 | 5 | 1,942 | 0.61% | 0 |
| 7 | 887 | 2 | 5 | 1,774 | 0.56% | 0 |
| 8 | 1,582 | 1 | 1 | 1,582 | 0.50% | 0 |
| 9 | 539 | 2 | 5 | 1,078 | 0.34% | 0 |
| 10 | 20 | 42 | 1,518 | 840 | 0.26% | 0 |
| 11 | 1 | 836 | 21,076 | 836 | 0.26% | 0 |
| 12 | 1 | 826 | 22,200 | 826 | 0.26% | 0 |
| 13 | 1 | 825 | 20,641 | 825 | 0.26% | 0 |
| 14 | 1 | 782 | 19,264 | 782 | 0.25% | 0 |

Top 15 cover 105,305 of 318,924 (33.02%). Shapes needed for 50% / 90% of all Toffolis: **242 / 2,945**.

### 1b. Normalized by opcode sequence only (operands ignored)

5,396 distinct shapes. This merges rows 2/3/5/6/7/9 above, which are one gadget wired six ways.

| # | instances | Toff/inst | ops/inst | Toffolis | share | gate sequence |
|---|---|---|---|---|---|---|
| 0 | 4,025 | 11 | 32 | 44,275 | 13.88% | Z×21, CCX×10, CCZ×1 |
| 1 | 37,737 | 1 | 1 | 37,737 | 11.83% | CCX×1 |
| 2 | 7,861 | 2 | 5 | 15,722 | 4.93% | CX×3, CCX×2 |
| 3 | 1 | 2,871 | 35,064 | 2,871 | 0.90% | CX×32,163, CCX×2,871, Z×30 |
| 4 | 1,582 | 1 | 1 | 1,582 | 0.50% | CCZ conditional ×1 |
| 5 | 20 | 42 | 1,518 | 840 | 0.26% | CX×1,476, CCX×42 |
| 6 | 1 | 836 | 21,076 | 836 | 0.26% | CX×20,240, CCX×836 |
| 7 | 1 | 826 | 22,200 | 826 | 0.26% | CX×21,374, CCX×826 |
| 8 | 1 | 825 | 20,641 | 825 | 0.26% | CX×19,816, CCX×825 |
| 9 | 1 | 782 | 19,264 | 782 | 0.25% | CX×18,482, CCX×782 |
| 10 | 1 | 742 | 18,989 | 742 | 0.23% | CX×18,247, CCX×742 |
| 11 | 7 | 100 | 3,608 | 700 | 0.22% | CX×3,487, CCX×100, SWAP×13, CZ cond ×4, HMR×2 |
| 12 | 7 | 99 | 5,472 | 693 | 0.22% | CX×4,981, POP_COND×196, CZ×196, CCX×99 |
| 13 | 1 | 657 | 15,565 | 657 | 0.21% | CX×14,908, CCX×657 |
| 14 | 321 | 2 | 6 | 642 | 0.20% | CX×4, CCX×2 |

Top 20 cover 112,778 of 318,924 (35.36%). Shapes needed for 50% / 90%: **213 / 2,702**.

### 1c. By cluster size

| Toffolis per cluster | clusters | Toffolis | share |
|---|---|---|---|
| 11 | 4,054 | 44,594 | 13.98% |
| 1 | 39,570 | 39,570 | 12.41% |
| 99 | 254 | 25,146 | 7.88% |
| 26 | 777 | 20,202 | 6.33% |
| 2 | 9,313 | 18,626 | 5.84% |
| 42 | 377 | 15,834 | 4.96% |
| 70 | 142 | 9,940 | 3.12% |
| 5 | 1,402 | 7,010 | 2.20% |
| 84 | 78 | 6,552 | 2.05% |
| 25 | 231 | 5,775 | 1.81% |
| 198 | 27 | 5,346 | 1.68% |
| 24 | 187 | 4,488 | 1.41% |

### 1d. Mean executions per shot

Per-shape mean executions are **not** separable from the verifier's output, which reports only aggregate
counts. What the file gives:

| quantity | value |
|---|---|
| static Toffoli-class ops | 318,924 |
| mean per shot (verifier) | 316,094.0400292969 |
| difference | 2,829.96 Toffolis not executed on an average shot |
| Toffolis at condition nesting depth > 0 ("gated") | 49,089 (15.39%) |
| Toffolis at depth 0 (always execute) | 269,835 (84.61%) |
| implied mean execution rate of the gated ones | (49,089 − 2,829.96)/49,089 = **94.24%** |
| shape 0's share of all gated Toffolis | 44,264 of 49,089 = 90.1% |

## 2. The top 3 shapes in detail

### Shape 0 — 4,024 instances × 11 Toffolis, 13.88%: a 12-controlled gate on one syndrome register

First instance ops [99,738,153, 99,738,184], 32 ops, condition nesting depth 1 at entry.
Gates: Z×21, CCX×10, CCZ×1.

| operand class | count |
|---|---|
| qubits read as controls | S × 12, ancilla × 10 |
| qubits written as targets | S × 22, ancilla × 10 |
| classical bits read as conditions | none |
| classical bits written | none |

```
CCX q100(S),q410(S) -> q30(anc)      Z q410(S)  Z q100(S)  Z q453(S)
CCX q30(anc),q453(S) -> q15(anc)     Z q453(S)  Z q279(S)
CCX q15(anc),q279(S) -> q168(anc)    Z q279(S)  Z q164(S)
CCX q168(anc),q164(S) -> q85(anc)    Z q164(S)  Z q354(S)
CCX q85(anc),q354(S) -> q261(anc)    Z q354(S)  Z q247(S)
CCX q261(anc),q247(S) -> q83(anc)    Z q247(S)  Z q199(S)
CCX q83(anc),q199(S) -> q48(anc)     Z q199(S)  Z q625(S)
CCX q48(anc),q625(S) -> q97(anc)     Z q625(S)  Z q171(S)
CCX q97(anc),q171(S) -> q162(anc)    Z q171(S)  Z q228(S)
CCX q162(anc),q228(S) -> q81(anc)    Z q228(S)  Z q245(S)
CCZ q81(anc),q245(S) -> q688(S)
```

The 12 control qubits are, in order, **exactly `S65[0], S65[1], …, S65[11]`** — one whole syndrome register
in bit order. The CCZ target is `S11[0]`. The 10 intermediate qubits are all ancillas.
So the unit is a single 12-control gate conditioned on one GF(2^12) syndrome element, with the
10 ancillas forming the standard AND ladder (12 controls → 11 Toffolis) and the 21 Z gates supplying
the phase bookkeeping. It is not uncomputed inside the cluster, so the ladder is unwound elsewhere.

### Shape 1 — 37,737 instances × 1 Toffoli, 11.83%

First instance op 82,255,946 (the file's very first Toffoli), depth 0. One `CCX`.

| operand class | count |
|---|---|
| qubits read as controls | S × 2 |
| qubits written as targets | ancilla × 1 |
| classical bits | none, read or written |

```
CCX q61(S),q522(S) -> q2(anc)
```

### Shape 2 — 2,243 instances × 2 Toffolis, 1.41% (7,861 instances / 4.93% when operands are ignored)

First instance ops [82,274,849, 82,274,853], depth 0. CX×3, CCX×2.

| operand class | count |
|---|---|
| qubits read as controls | ancilla × 4, S × 3 |
| qubits written as targets | ancilla × 4, S × 1 |
| classical bits | none, read or written |

```
CCX q879(S),q123(anc) -> q83(anc)
CX  q210(anc) -> q83(anc)
CX  q879(S) -> q659(S)
CX  q123(anc) -> q7(anc)
CCX q659(S),q7(anc) -> q210(anc)
```

None of the top three reads or writes a classical bit at all.

## 3. What E0–E4094 are — quoted

### The verifier

`~/qcc/data/competition/verifiers/dqi/verify_submission_dqi.py`:

Line 1:
> `"""Verifier for Benchmark II: DQI Reed-Solomon MBUC syndrome decoder (arXiv:2408.08292, arXiv:2510.10967).`

Lines 7–9:
> ```
> Registers (little-endian, width `b`, pairwise disjoint, no other registers allowed):
>     S0..S{n-1}  Quantum syndrome registers (`km.q`). Hold `S_i = sum_j e_j alpha^{(i+1) j}`.
>     E0..E{m-1}  Classical MBUC outcome registers (`km.b`). Hold `M_0..M_{m-1}` on input.
> ```

Lines 11–13:
> ```
> Contract: on each shot, `S0..S{n-1}` must be restored, all other qubits must return to |0>,
> and the global phase must be multiplied by `(-1) ** sum_j popcount(e_j & M_j)`. `Z_POW` gates
> are not allowed.
> ```

Lines 20–23 (the test distribution):
> ```
> then picks `k` uniform positions in `0..m-1`
> with uniform nonzero values in `GF(2^b)` and uniform independent `M_j in GF(2^b)`.
> ```

Line 211–213, register validation — E registers are mandatory and nothing else may exist:
> ```python
>     e_names = [f'E{j}' for j in range(spec.m)]
>     if len(registers) != circuit.num_registers or set(registers) != set(s_names) | set(e_names):
>         raise ValueError('Registers must be exactly S0..S{n-1} and E0..E{m-1}.')
> ```

Line 227 — E must be classical bits, 12 per register:
> ```python
>     mbuc_bits = collect(e_names, km.b, 'classical bits')
> ```

Line 248 — what is drawn into E, independently of the error:
> ```python
>     mbuc = rng.integers(0, max_value, size=(num_shots, spec.m), endpoint=True, dtype=np.int64)
> ```

Lines 257–259 — the error is drawn separately, and `M` only enters the expected phase:
> ```python
>         pos = rng.choice(spec.m, size=k, replace=False)
>         vals = rng.integers(1, max_value, size=k, endpoint=True, dtype=np.int64)
>         ...
>         phases[shot] = sum(int(x).bit_count() for x in vals & mbuc[shot, pos]) & 1 == 1
> ```

Line 378 — the verifier **writes** E before running the circuit:
> ```python
>         sim.write_across_shots(mbuc_array, to_bits(mbuc, spec.degree))
> ```

Lines 381–390 — what the verifier **reads back**: the phase, the syndrome registers and the ancillas.
E is never read back:
> ```python
>         phase_flipped = sim.read_phase_flipped_across_shots()
>         reg_diff = sim.read_across_shots(syndrome_array) ^ input_syndromes
>         junk = (
>             sim.read_across_shots(ancilla_qubits)
>             ...
>         val_err = reg_diff.any(axis=0) | junk.any(axis=0)
>         phase_err = (phase_flipped ^ phases) & ~val_err
> ```

### Reading of those quotes

| question | answer | source |
|---|---|---|
| What does the verifier write into E0–E4094? | the MBUC measurement outcomes `M_0..M_{m-1}`, 12 classical bits each, drawn uniform and **independent** of the error | lines 9, 22, 248, 378 |
| What does it read afterwards? | nothing from E. Only the global phase, S0–S69 and the ancillas | lines 381–390 |
| Is the circuit allowed to read them? | yes, and it must: the required phase is `(-1)**sum_j popcount(e_j & M_j)`, which cannot be produced without reading `M` | lines 11–13 |

The error itself (`pos`, `vals` at lines 257–258) is never written into any register the circuit can read;
it reaches the circuit only through `S_i = sum_j e_j alpha^{(i+1) j}` in the quantum registers (line 8).
`M` is drawn at line 248 independently of `pos`/`vals`, so E carries no information about the error.
E is problem input, not ground truth. Reading it 520,341 times as a condition is the contract being met,
not a leak.

### The rules page clause on valid circuits

Not checked here: the competition rules page is on the Kaggle site and this run is offline and read-only.
That clause is on the user's list.

## 4. The repeated 74-op block, once, with its bit registers

953,245 non-overlapping occurrences = 70,540,130 ops = 53.42% of the file. Zero quantum gates.
All bits it touches are scratch; it never touches an E bit.

| idx | opcode | operands |
|---|---|---|
| 0–4 | BIT_STORE0 cond | write scratch[123523+i] if scratch[123547+i], i = 0..4 |
| 5 | BIT_STORE0 cond | write scratch[123540] if scratch[123516] |
| 6 | BIT_STORE0 cond | write scratch[123516] if scratch[123540] |
| 7 | BIT_STORE0 cond | write scratch[123540] if scratch[123516] |
| 8 | BIT_STORE0 cond | write scratch[123541] if scratch[123517] |
| 9 | BIT_STORE0 cond | write scratch[123517] if scratch[123541] |
| 10 | BIT_STORE0 cond | write scratch[123541] if scratch[123517] |
| 11 | BIT_STORE0 cond | write scratch[123542] if scratch[123518] |
| 12 | BIT_STORE0 cond | write scratch[123518] if scratch[123542] |
| 13 | BIT_STORE0 cond | write scratch[123542] if scratch[123518] |
| 14 | POP_CONDITION | — |
| 15–23 | BIT_STORE0 cond | write scratch[123543+i] if scratch[123519+i] (i = 0..3), then write scratch[123547+i] if scratch[123523+i] (i = 0..4) |
| 24 | BIT_INVERT | write scratch[154921] |
| 25 | BIT_STORE0 cond | write scratch[123591] if scratch[123567] |
| 26 | PUSH_CONDITION | if scratch[123591] |
| 27 | BIT_STORE0 cond | write scratch[154921] if scratch[123567] |
| 28 | POP_CONDITION | — |
| 29–68 | ×8 repeats of | `BIT_STORE0 cond write scratch[123592+i] if scratch[123568+i]` / `PUSH_CONDITION if scratch[123592+i]` / `BIT_INVERT write scratch[154921]` / `BIT_STORE0 cond write scratch[154921] if scratch[123568+i]` / `POP_CONDITION`, i = 0..7 |
| 69 | PUSH_CONDITION | if scratch[154921] |
| 70–73 | BIT_STORE0 cond | write scratch[123567+i] if scratch[123591+i], i = 0..3 |

| totals for one block | value |
|---|---|
| bits read as conditions | 55, all scratch |
| bits written | 54, all scratch |
| E bits touched | 0 |
| quantum gates | 0 |
| Toffolis | 0 |

The bits involved are the contiguous windows scratch[123,516..123,599] and the single flag scratch[154,921].
Three swaps (idx 5–13), a three-step rotation pattern, and a nine-fold accumulate into one flag under
`PUSH`/`POP` — the shape of a 12-bit compare-and-accumulate loop running entirely on classical bits.
