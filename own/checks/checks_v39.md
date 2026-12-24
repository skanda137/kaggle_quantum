# v39 — own gains on top of the 33.94 set (be07f825): leads 1–6 (2026-12-24)

Goal: our own verified set at ≥ 34.00 on a clean draw, which is +0.0564 GM over be07f825 (33.9436).
**Result: no lead produced a gain; nothing was built, verified or submitted.** Every number is tagged [measured], [derived] or [assumed]. Outputs are in `~/qcc/runs/v39/`.

## Step 0 — finals copies

| file | sha256 [measured] |
|---|---|
| `C:\Users\HP\kaggle_finals\submission.zip` (copy of `Downloads\submission (5).zip`) | be07f82555b4b182b010caa38b01d0cfe6f965a32d3ad2bca62475a193a67709 — OK |
| `C:\Users\HP\kaggle_finals\hybrid_d7b414bf.zip` (copy of `~/qcc/build/hybrid_20261224/submission.zip`) | d7b414bf4f830850b78445feb975697d8ed2080df1c082173a83020e781d2d66 — OK |

`Downloads\submission.zip` (69bc45e5) was not touched.

## Ranking of the leads by GM per hour (done after a first look at each)

| lead | ceiling if it works | cost | done here |
|---|---|---|---|
| 1 diff (chem, dqi) | chem: loaders 5 and 11, −1 AND each = +0.0035 [derived]; dqi: +0.001 [derived] | 1 h | yes: no transferable pattern |
| 2 loader vs QROM bound | 0 (every loader is below the bound) | 10 min | yes |
| 4 invsqrt 35 qubits | +0.32 GM (36/35 qubits, at equal Teq) [derived] | 1 h for the census | yes: the CX-only route is closed |
| 3 chem R = 8 | ≈ +0.39 if λ and the loaders held (−398 Toffolis, −1 qubit) [derived] | go/no-go 10 min; a full refit takes days | go/no-go only: NO-GO |
| 6 search | — | 30 min | yes: nothing new to apply |
| 5 dqi failure root cause | +0.036 expected, 0 to the clean draw | days (no reference intermediate states) | not run; prior evidence cited |

## Lead 1 — what changed from the 33.82 set (69bc45e5) and a245d193

**Chemistry** (scripts `v39_loader_profile.py`, `v39_xag.py`, `v39_xag_cmp.py`):
- **The decoder is checked.** Every loader was decoded symbolically into its XOR-AND graph (atoms: 11 address bits, 35 old-word bits, AND nodes; HMR resets the qubit). Each decoded graph reproduces batch k on all 1,219 addresses, restores the selection and leaves every ancilla clean [measured, 30 loaders].
- **Where the 3 Toffolis per pass came from:** loader 0 (244 → 243), loader 1 (239 → 238) and loader 7 (239 → 238) [measured, static counts = verifier counts 3,220 / 3,217].
- **How:** these three are new AND graphs. Of their AND truth tables, 7, 2 and 0 match the old graphs, and the rest differ (237, 237 and 239 old-only). The other 12 loaders have AND sets identical to the old ones (205/205, 200/200 and so on); only their CX/SWAP wiring was re-emitted, and the new style restores the selection with a SWAP permutation [measured].
  - So the saving is a re-run of the public author's (unpublished) search compiler on 3 of the 5 "hard" loaders (144 ancilla ANDs + 95 into words). It is not a local gate pattern.
  - Hard loaders 5 and 11 kept their old graphs. Applying "the same change" to them would need that compiler. Ceiling: 2 ANDs per pass = 4 Toffolis = +0.0035 GM [derived].
- **Feature sharing across loaders: no.** Only the first ~6 ancilla ANDs (on a0–a3 and old-word bits) are shared between ordinary loaders: 7, 6 and 6 shared tables among loaders 2, 3 and 9, and 1 with loader 0. The ~76 others form a per-loader chain over a4–a10 [measured]. Larger batches (J = 6, sharing features) are therefore not a free win. They would also cut the ancilla room under the 128-qubit cap from 82 to 75, and the ordinary loaders already use all 82 [measured: 82 ancilla ANDs, 128 qubits].

**dqi 8cc4841a vs a245d193** (`dqi_opdiff.py`; RSS 3.0 GB):
- **The whole file is re-emitted:**
  - ops 211,911,715 → 173,777,910 (−18%);
  - PUSH/POP_CONDITION −16.0M each;
  - CX −7.1M, conditioned CX (0xc2) +14.1M;
  - static 3-qubit ops +720 (0x30 +72, 0x31 +648).

  The common prefix is 49,152 ops, there is no common suffix, and the files cannot be re-synchronised within 4,000 ops [measured].
- **The −34 mean Toffolis come from different conditioning,** with more static Toffolis but fewer executed. They cannot be pinned to one gadget. Even repeated ten times elsewhere, it would be worth ~0.012 GM [derived]. Not pursued.

## Lead 2 — each loader against the QROM / select-swap bound

- From the official cost model (`costs_prepare.QR`, `QI`) for one loader table, L = 1,219 rows × 35 bits [measured]:
  - select-swap QROM: 398 Toffolis (k = 3);
  - unary-iteration QROM: 1,218;
  - measurement uncompute: 70.
- The loaders cost 199–243. **Every loader is 155–199 Toffolis BELOW the select-swap construction**, so no loader has a gap of 5 or more to rebuild [derived].
- A counting estimate for a random 35 × 1,219 table in this circuit form is ≈ 148 ANDs [derived: Σ 2(48+i) + 35(48+T) ≥ 42,665 bits], so a theoretical gap of 51–95 per loader exists.
  - v30 found that the good loaders already solve their output layer jointly (MinRank-type).
  - v32 found no AND in any loader that is linear in earlier signals on the care set.
  - Closing that gap needs a better search compiler than the public one, which is research-scale [assumed].

## Lead 3 — chemistry rank R = 8 (go/no-go only; `own/chem/v39_rank_drop.py`)

Rule (as for C = 44 on 2026-12-05): drop one rank with no refit, using the official `load_inputs` + `evaluate_words`; stop if the errors are far above 100 mHa.

| | rows | heuristic Toffolis (outer / inner / Givens) | persistent / temp qubits |
|---|---|---|---|
| R = 9 (now) | 1,219 | 335 / 4,137 / 1,950 | 83 / 287 |
| R = 8 | 1,092 | 320 / 3,754 / 1,950 | 82 / 287 |

Control: R = 9 gives error_1 = error_2 = 19.999999 mHa and λ_eff 46.862093, matching the verifier [measured].

| drop | error_1 (mHa) | error_2 (mHa) | λ_eff |
|---|---|---|---|
| best: ρ = 8 | 6,945.6 | 1,084.0 | 227.63 |
| range over all 9 | 6,946 to 25,433 | 1,084 to 4,305 | 213.1 to 306.2 |

- **Verdict: NO-GO.** error_2 is 54–215× the limit, worse than C = 44 (15–39× on error_2) [measured].
- R = 8 would save 398 heuristic Toffolis and 1 qubit, plus whatever the 10% smaller tables save in the loaders [derived]. Reaching it needs a full refit of U, W and H2_I followed by 15 new loaders. Our tools refit only W and H2_I at fixed U and fixed words (v34).
- Not attempted.

## Lead 4 — invsqrt at 35 qubits, new circuit 064a11bf

- **Liveness** (`own/invsqrt/liveness.py`, unchanged; 69,632 inputs; probes every 20th top-level boundary, 1,092 checkpoints) [measured]:
  - 177 checkpoints have all 36 qubits live, in 108 separate stretches from line 1,865 to 30,922;
  - per tenth of the circuit: 4, 11, 14, 25, 14, 12, 5, 12, 10, 1;
  - longest stretch: 9 checkpoints;
  - peak live scratch 14 of 14; at least 19 of 22 x bits live (x is used as workspace).
- **Can CX gates alone free a qubit?** (`own/invsqrt/v39_inv_rank.py`)
  - Method: the GF(2) affine rank of the 36 qubit values over 66,560 shots at each checkpoint.
  - [measured] 165 of 1,092 checkpoints have 36 independent bits (affine rank 37), in 105 separate stretches with a median gap of 184 lines. More shots can only raise the rank.
  - So no CX-only (linear) change of basis holds those states in 35 qubits. Each such stretch needs a value erased (HMR) and recomputed with Toffolis.
  - The budget is ~45 Teq in total (1/36 of 1,627.7) for ~105 stretches, under 0.5 Teq each [derived].
- **The cheap route is closed.** Only a 35-qubit redesign of the arithmetic remains. Jake's Family C estimate (57,650–60,030, never built) does not beat 58,597 at its midpoint [assumed: his notes, second-hand].

## Lead 5 — the dqi failures (not run)

Prior measured evidence, in results.md and checks_v23 / v25 / v37:
- the high-weight failures (w 27–35) show no separating feature in 2.87M per-shot records;
- the pre-registered EEA-degeneracy scan over 1.02M shots found the failing shots' EEA traces regular;
- each failing shot ends with a completed decoder, clean ancillas and all 70 syndrome registers wrong, which points after the EEA (Chien/Forney or a variant rewrite);
- the failures are fixed by the input: a245d193 and 8cc4841a fail the same 12 of 35 inputs.

A root cause needs the decoder's intermediate registers traced through 174M ops, and the optimised circuit has no reference states to compare them with. The upside is about +0.036 in expectation and 0 to the clean-draw score. Ranked last; not started.

## Lead 6 — public sources

| source | licence | what it gives us |
|---|---|---|
| [Google announcement](https://opensource.googleblog.com/2026/10/announcing-verifiable-quantum-circuit-compilation-competition-on-kaggle.html) | baselines and verifiers Apache-2.0 | nothing new |
| [arXiv 2610.23832](https://arxiv.org/abs/2610.23832) (Khattar et al., the competition paper) | CC BY 4.0 | reference constructions only. Chemistry: XOR streaming of batches, parent-before-child Givens order, sibling order a free parameter (changes the tables, so it needs new loaders). invsqrt: normalisation + cubic + one Newton step. dqi: synchronized EEA, Karatsuba 63 / Itoh–Tsujii 315 (not used by our files, v26–28). No best-known costs. (Read through a fetch agent's summary for most sections.) |
| [Agnuxo1/qvc-chemistry-compiler](https://github.com/Agnuxo1/qvc-chemistry-compiler) | unknown (README returned 404) | self-reported public score 26.94, far below 33.94; not useful |
| mockturtle XAG optimisation ([docs](https://mockturtle.readthedocs.io/en/stable/algorithms/xag_optimization.html)); Testa et al., DATE 2020, [ePrint 2020/706](https://eprint.iacr.org/2020/706) | paper CC BY; library licence not confirmed by the search | AND-count reduction (resubstitution, constant-fanin and don't-care optimisation, MC rewriting). It proves equivalence over all 2^46 loader inputs, so it cannot use our 1,219-point care set, where the public graphs were optimised. Not downloaded or run: low expected value [assumed]. |

## Status

- No lead reaches the +0.0564 target.
- The best remaining ceiling is +0.0035 (loaders 5 and 11 −1 AND each), and that needs a compiler we do not have.
- Nothing was built under `~/qcc/build/own_v39/`, nothing was verified, and nothing was staged in `kaggle_submit` or submitted.
