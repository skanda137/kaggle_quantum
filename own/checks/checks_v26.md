# v26 — dqi per-position decomposition (apex dqi, read-only)

File: `~/qcc/dl/apex_20261214/unz/dqi.kmb`, sha256 `de246c6aac93e971d46258b0a556933ad56beb9ef889d8310aa628b28a2ac470`.
Read-only mmap throughout; no file written, no circuit built. Scripts: `v26_spans.py`, `v26_period.py`,
`v26_blocks.py`, `v26_unit.py`.

## 0. Cost model confirmed from the file itself

| quantity | value | source |
|---|---|---|
| ops in section 1 | 132,045,809 | header stat 0 |
| static 3-qubit-class ops (`& 0x70 == 0x30`) | 318,924 | opcode scan = `max_toffoli_count` |
| mean Toffolis per shot | 316,094.0400292969 | verifier JSON = (CCX 31,692,234,378 + CCZ 675,795,321)/102,400 |
| qubits Q | 900 | header |
| R(ε⁺) | 1.2013880602795501 | verifier JSON |
| cost check | 1.2013880602795501 × 900² × 316,094.0400292969 = 307,598,800,549.5 | verifier `score` 307,598,800,549.546 |

T in `R·Q²·T` is the **mean** Toffoli count. The 132M ops do not enter the cost; only 316,094 of them do.

| per-position figure | value |
|---|---|
| static Toffolis / 4,095 | 77.88 |
| mean Toffolis / 4,095 | 77.19 |

## 1. Per-E_k spans — the premise does not hold

`E_k` owns classical bits `[12k, 12k+12)` exactly (checked for all 4,095 registers against
`E_k = arange(12k, 12k+12)`). The 4,095 E registers cover bits 0..49,139 of the file's 691,947 bits.

| measure | min | median | mean | max |
|---|---|---|---|---|
| first op touching E_k | 0 | 920,931 | 927,175 | 1,717,969 |
| last op touching E_k | 82,241,542 | 102,154,160 | 101,868,365 | 132,045,806 |
| span length (ops) | 82,107,252 | 101,204,814 | 100,941,191 | 132,045,807 |
| ops touching E_k | 79 | 107 | 127 | 48,698 |
| static Toffolis in span | 0 | 148,635 | 146,576 | 318,924 |

| fact | value |
|---|---|
| ops referencing any E bit | 520,389 of 132,045,809 (0.39%) |
| …as a bit operand (stream 8, a write) | 48 |
| …as a condition (stream 9, a read) | 520,341 |
| spans overlapping the next span in start order | 4,094 of 4,094 |
| distinct span lengths | 4,094 of 4,095 |
| union of all 4,095 spans | 1 interval, 132,045,807 ops (100.00% of the file) |
| sum of per-span Toffolis ÷ file total | 1,882× |

Every E register is written 0–1 times and read ~127 times, all first reads inside ops 0–1.7M and all
last reads after op 82.2M. `E_k` is therefore an **input** register (the verifier injects the syndrome each
shot; the circuit only reads it), not a per-position scratch register. Its span is the whole circuit, so
E spans cannot delimit per-position blocks and items 1–4 as literally written have no block to measure.
The remaining sections answer the same questions against the structure the file actually has.

## 2. Is the op stream a repeat of one block?

Probe windows of the opcode byte stream searched verbatim:

| probe at | width 64 | width 256 | width 1024 |
|---|---|---|---|
| op 13,204,580 | 4 | 1 | 1 |
| op 39,613,742 | >20,000 (gap 74) | >20,000 (gap 74) | >20,000 (gap 74) |
| op 66,022,904 | >20,000 (gap 74) | >20,000 (gap 74) | >20,000 (gap 74) |
| op 92,432,066 | >20,000 (gap 1) | 30 | 1 |
| op 118,841,228 | 605 | 12 | 4 |

The repeat is a **74-op period**, not a 4,095-fold block. Its content:

| the 74-op period | count |
|---|---|
| `BIT_STORE0` conditional (`0xc2`) | 45 |
| `PUSH_CONDITION` (`0x81`) | 10 |
| `POP_CONDITION` (`0x01`) | 10 |
| `BIT_INVERT` (`0x40`) | 9 |
| **quantum gates** | **0** |
| **Toffoli-class ops** | **0** |

| extent | value |
|---|---|
| longest single run of the period | ops [36,280,708, 46,357,362) = 10,076,654 ops = 136,171 periods |
| non-overlapping occurrences in the file | 953,245 = 70,540,130 ops = **53.42% of the file** |

Self-similarity of a 4M-op segment under a shift of 4,095 ops: 49.34% equal (4,096: 34.66%; 12: 40.51%;
2,016: 32.77%) — no 4,095-aligned periodicity.

## 3. Where the Toffolis are, and the recurring unit

| fact | value |
|---|---|
| first Toffoli-class op | op 82,255,946 (62.29% into the file) |
| last Toffoli-class op | op 131,887,180 |
| ops before the first Toffoli | 82,255,946 — **zero Toffolis in the first 62.29% of the file** |
| opcode split | CCX 311,778; CCZ 5,116; CCZ conditional 1,589; CCX conditional 441 |
| gaps between consecutive Toffolis | min 1, median 19, mean 156, max 1,353,753 |

Op 82,255,946 is the same index at which all 60 ancillas first come alive (v24 §2/§3), so the whole
quantum part of the circuit starts there.

Clusters, splitting the Toffoli index list at gaps > 100 ops (60,120 clusters, mean size 5.3):

| cluster size | clusters | Toffolis | share |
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
| 126 | 29 | 3,654 | 1.15% |
| 31 | 108 | 3,348 | 1.05% |

The dominant unit is **11 Toffolis in 32 ops**, 4,054 of them (≈ one per position; 4,054 vs 4,095):

```
CCX Z Z Z  CCX Z Z  CCX Z Z  CCX Z Z  CCX Z Z  CCX Z Z  CCX Z Z  CCX Z Z  CCX Z Z  CCX Z Z  CCZ
```

= 10 × CCX + 1 × CCZ + 21 × Z. Of 4,000 sampled size-11 units, **17 distinct opcode strings**, the top
shape occurring 3,980×. Eleven Toffolis on twelve controls is the textbook ladder for a single
12-controlled gate, i.e. a lookup addressed by one 12-bit field element.

### Searched-for signatures: none present

| target | clusters of exactly that size (gap > 100) | gap > 1,000 | gap > 10,000 | tightest window holding that many Toffolis |
|---|---|---|---|---|
| 51 (hand-tuned F_2^12 multiplier, Ref. [12]) | 2 | 0 | 0 | 150 ops |
| 63 (Karatsuba multiplier) | 2 | 0 | 0 | 287 ops |
| 315 | 0 | 0 | 0 | 3,620 ops |
| 351 (Itoh–Tsujii inversion) | 0 | 0 | 0 | 4,072 ops |

4 clusters of 60,120 match 51 or 63, i.e. 0.007% — consistent with chance at these sizes, and none survives
a coarser split. There is **no 63-Toffoli multiplier and no 351-Toffoli inversion anywhere in the file**.

One median-sized dense block (cluster #103 at gap > 10,000), ops [100,224,701, 100,237,203], 12,503 ops,
330 Toffolis:

| gate | count |
|---|---|
| BIT_STORE0 conditional | 5,453 |
| CX conditional | 2,552 |
| Z | 1,355 |
| BIT_INVERT | 1,015 |
| PUSH_CONDITION | 348 |
| POP_CONDITION | 348 |
| BIT_STORE0 | 319 |
| CCX | 300 |
| HMR | 290 |
| CZ conditional | 290 |
| R | 203 |
| CCZ | 30 |
| classically conditioned ops | 8,643 of 12,503 |

Sub-split at gap > 50 and at gap > 200 both give 30 sub-blocks of exactly 11 Toffolis.

## 4. Fraction of Toffolis inside versus outside per-position blocks

| region | ops | share of file | static Toffolis | share of Toffolis |
|---|---|---|---|---|
| before the first Toffoli (ops 0 – 82,255,945) | 82,255,946 | 62.29% | 0 | 0.00% |
| the quantum part (ops 82,255,946 – 131,887,180) | 49,631,235 | 37.59% | 318,924 | 100.00% |
| union of the 4,095 E spans | 132,045,807 | 100.00% | 318,924 | 100.00% |
| union of the E spans' middle-90% touch ranges | 104,646,825 | 79.25% | 171,130 | 53.66% |
| the 74-op classical period | 70,540,130 | 53.42% | 0 | 0.00% |

## 5. Price of a Toffoli, from the apex set's own numbers

GM 33.63550, T 316,094.04, d(GM)/GM = −(1/3)·dT/T:

| change | ΔGM |
|---|---|
| −1,000 mean Toffolis | +0.0355 |
| −1 Toffoli per position (−4,095) | +0.1452 |
| 33.63550 → 34.0 | −10,060 Toffolis = −2.46 per position = −3.18% of T |
| 33.63550 → 36.40105 (#1) | −66,746 Toffolis = −16.3 per position = −21.1% of T |

## 6. What this closes

A 51-Toffoli multiplier replacing a 63-Toffoli Karatsuba multiplier would save 12 Toffolis per position.
Neither is in the file: the whole per-position budget is 77.88 static Toffolis, and the per-position
unit is an 11-Toffoli 12-control ladder. The 62.29% of the file preceding the first Toffoli is pure
classical bit arithmetic (`BIT_STORE0` under `PUSH_CONDITION`), which costs nothing under `R·Q²·T`.
This lineage has already moved the field arithmetic out of the quantum circuit; there is no inversion
and no multiplier left to optimize. Maximum saving available from the multiplier route: **0**.
