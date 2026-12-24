# v40 — don't-care AND minimisation of the chemistry loaders (2026-12-24)

Goal: −32 Toffolis per pass on the 15 chemistry loaders of the 33.94 set (be07f825), which is +0.056 GM (33.9436 → 34.00).
**Result: the gate passes, but no pass removes a single AND (3,217 → 3,217). Nothing was re-emitted, verified, staged or submitted.**
Every number is tagged [measured], [derived] or [quoted]. Outputs are in `~/qcc/runs/v40/` and `~/qcc/build/own_v40/`.
Input: `~/qcc/dl/s7_20261224/unz/dfthcsos/submission.npz`, sha256 0fd9ad9c…; the loaders are the v39 kmx dumps `~/qcc/runs/v39/kmx/new_<k>.kmx`.

## Gate 1 — where the 1,219 rows come from: fixed by our factorization, not by test data (PASS)

Official verifier `dfthcsos/verify.py` (sha256 0775be7a…) and `scoreinfra/circuits.py` [quoted]:
- `verify.py:193–197`, `num_vectors`: "``N + R*B``: the one-body rows followed by the two-body rows." It is computed as `rank_r, bases_b, _ = self.w.shape; return self.num_orbitals + rank_r * bases_b`. N = 76 is the packaged FCIDUMP, and R, B are the shape of *our* submitted `W`, so 76 + 9·127 = 1,219.
- `circuits.py:498`: `addresses = np.tile(np.arange(num_vectors, dtype=np.int64), repeats)`. Every address 0 … 1,218 is simulated, 64 shots each; there is no address sampling.
- `circuits.py:522–531`, `reset_between_circuits(batch)`: before circuit k+1 the word registers are set to the batch that circuit k just loaded, so the incoming word state is our own table.
- `verify.py:584–590` and `circuits.py:29–34`: the salt only enters `initial_seed(submission_sha256(...), salt)`, the seed of the HMR measurement outcomes.
- README:268–279: "Every address is written into `selection` and the family is run forward … and then in reverse." README:285–286: passing is "not a proof of exact correctness on every branch or every target-register input".

So the care set is a function of the submission alone. Every salt, public or private, applies the same inputs and differs only in the measurement outcomes.

**An extra fact the brief did not have** (`circuits.py:543–551`): the reverse traversal runs the *same* circuit k (`sim.do(circuits[k])`) on words = batch k and requires batch k−1. So each loader has two care patterns per address [quoted].

## Gate 2 — reachable patterns per loader (script `own/chem/v40_care.py`, log `~/qcc/runs/v40/care.log`)

Care set of loader k: C_k = {(a, W_{k−1}(a))} ∪ {(a, W_k(a))}, a < 1,219, W_{−1} = 0, over the 46 AND-network inputs (11 address bits and 35 word bits).

| k | ANDs | fwd patterns | rev patterns | union | delta = 0 rows | ANDs reading word bits | ANDs in span of earlier signals on C_k |
|---|---|---|---|---|---|---|---|
| 0 | 243 | 1,219 | 1,219 | 2,438 | 0 | 0 | 0 |
| 1 | 238 | 1,219 | 1,219 | 2,438 | 0 | 90 | 0 |
| 2 | 205 | 1,219 | 1,219 | 2,438 | 0 | 135 | 0 |
| 3 | 200 | 1,219 | 1,219 | 2,438 | 0 | 145 | 0 |
| 4 | 205 | 1,219 | 1,219 | 2,438 | 0 | 136 | 0 |
| 5 | 239 | 1,219 | 1,219 | 2,438 | 0 | 84 | 0 |
| 6 | 205 | 1,219 | 1,219 | 2,438 | 0 | 152 | 0 |
| 7 | 238 | 1,219 | 1,219 | 2,438 | 0 | 89 | 0 |
| 8 | 205 | 1,219 | 1,219 | 2,438 | 0 | 152 | 0 |
| 9 | 199 | 1,219 | 1,219 | 2,438 | 0 | 143 | 0 |
| 10 | 199 | 1,219 | 1,219 | 2,438 | 0 | 144 | 0 |
| 11 | 238 | 1,219 | 1,219 | 2,438 | 0 | 95 | 0 |
| 12 | 205 | 1,219 | 1,219 | 2,438 | 0 | 152 | 0 |
| 13 | 199 | 1,219 | 1,219 | 2,438 | 0 | 129 | 0 |
| 14 | 199 | 1,219 | 1,219 | 2,438 | 0 | 144 | 0 |

[measured] All 15 decoded XAGs (v39 decoder) give the right words forward and reverse on all 2,438 patterns, restore the selection and leave every ancilla clean.
The last column is the strongest zero-AND don't-care test: an AND whose value vector on C_k lies in the GF(2) span of the constant, the 46 inputs and the earlier ANDs could be replaced by CX gates. **Zero of 3,217 qualify** [measured, exact rank over all care patterns].

## Step 3 — XAG extraction and round trip (script `own/chem/v40_xag_io.py`)

Each loader is exported as a combinational XAG with 46 PIs, one AND per CCX and 35 POs (the final word forms), together with a pattern file holding the 2,438 care patterns.
The checker simulates any network dump on the care set. The exported networks (stage s0) are correct on all 35 outputs × 2,438 patterns for all 15 loaders [measured].

## Step 4 — mockturtle passes (driver `own/chem/v40_mt/v40_mt.cpp`, runner `run.sh`, table `~/qcc/build/own_v40/stage_ands.txt`)

**Source.** mockturtle, github.com/lsils/mockturtle, commit a113aa4491ffa6eac8ca99a93d81c365a45358d7 (2026-12-01), MIT licence. It was cloned as data into `~/qcc/dl/mockturtle_20261224/`. Configure, build and every run went through `~/qcc/own/sandbox/run_isolated.sh`, with no network. Each loader takes 5–7 s and 165 MB.

**Stages**, each run on the previous stage's output:
- s1 `xag_constant_fanin_optimization`
- s2 `xag_dont_cares_optimization` (full-space SDC)
- s3 `resubstitution_minmc_withDC` (window SDC, XOR free, max_pis 8)
- s4 `cut_rewriting` with `future::xag_minmc_resynthesis` and `mc_cost`, 6-cuts, `use_dont_cares`
- s5 `sim_resubstitution` on a `dont_care_view` whose EXCDC network is "input is not a care pattern" (61–64k gates), with the care patterns as simulation patterns. This is the only mockturtle pass that takes external don't cares.

AND counts per loader [measured]:

| k | s0 | s1 | s2 | s3 | s4 | s5 |
|---|---|---|---|---|---|---|
| 0 | 243 | 243 | 243 | 243 | 243 | 244 |
| 1 | 238 | 238 | 238 | 238 | 238 | 239 |
| 2 | 205 | 205 | 205 | 205 | 205 | 208 |
| 3 | 200 | 200 | 200 | 200 | 200 | 202 |
| 4 | 205 | 205 | 205 | 205 | 205 | 205 |
| 5 | 239 | 239 | 239 | 239 | 239 | 239 |
| 6 | 205 | 205 | 205 | 205 | 205 | 209 |
| 7 | 238 | 238 | 238 | 238 | 238 | 238 |
| 8 | 205 | 205 | 205 | 205 | 205 | 207 |
| 9 | 199 | 199 | 199 | 199 | 199 | 200 |
| 10 | 199 | 199 | 199 | 199 | 199 | 200 |
| 11 | 238 | 238 | 238 | 238 | 238 | 238 |
| 12 | 205 | 205 | 205 | 205 | 205 | 207 |
| 13 | 199 | 199 | 199 | 199 | 199 | 201 |
| 14 | 199 | 199 | 199 | 199 | 199 | 200 |
| **sum** | **3,217** | **3,217** | **3,217** | **3,217** | **3,217** | **3,237** |

- Every stage network of every loader is correct on its care set (0 wrong outputs, own checker) [measured].
- s5 is size-driven, with an AND and an XOR costing the same. It trades XORs for ANDs: +20 ANDs, a few XORs fewer.
- The s4 warnings "cannot find repr 0 / 8888888888888888" are cut functions that are linear or a single AND. These cannot be improved, so the warnings are harmless.
- Loaders 5 and 11 were run first (step 7) and show 0 change.

**Limit of the tool [derived].** mockturtle has no AND-count pass that uses external don't cares. s1–s4 are full-space, and s5 counts all gates. I covered that gap with two exact own tests on the full care set:
- **Zero-AND resub:** replace an AND by XORs of existing signals. 0 found (gate 2 table).
- **One-AND resub:** replace an AND plus the ANDs used only inside its cone by one new AND. The saving is bounded by the AND-only MFFC sizes (script `own/chem/v40_mffc.py`, log `~/qcc/runs/v40/mffc.log`). **Every maximal AND-MFFC has size 1 in all 15 loaders, so the ceiling is 0** [measured].
  - Structure behind this, measured on k5 and k9: the 82–144 feature ANDs each feed 25–88 later ANDs, the 95–117 output ANDs feed only outputs, and every AND reaches an output.

A saving therefore needs a different set of feature ANDs, i.e. a new global search over the care set. That is the public author's compiler problem, not a local rewrite.

## Steps 5–7

Not run: no loader improved, so there is nothing to re-emit or verify. The loader, ancilla and qubit counts are unchanged because no file was written.

## On the advisor's points

- **"Lead 2's no gap doesn't follow."** Agreed. 398 is the cost of a standard construction, not a lower bound. v40 measured the local gap directly: 0 by every local test, with the care set used.
- **"−1 per loader means the loaders aren't minimal."** True globally (the public compiler's re-run found new graphs). The −1s came from fresh global searches, and nothing local is left.
- **"The private board risk."** It does not exist for chemistry. The care set is fixed by the submission and is identical under every salt (gate 1).

## GM

Measured gain 0 Toffolis per pass, i.e. +0.000 GM. Nothing was built into a .kmb, staged in `kaggle_submit` or submitted.

## v40b — after "try it even at 2%": three more routes, all ≈ 0 (2026-12-24)

**1. Chemistry loaders, global merge moves with the public feature ANDs fixed** (script `own/chem/v40_merge.{py,sh}`, log `~/qcc/runs/v40/merge.log`).
With the features fixed, k output ANDs can be replaced by k−1 only if their usage columns (the output bits they feed, as 35-bit vectors) are linearly dependent [derived]. Then the needed pair or subset sums must each be a single AND modulo everything else; for a fixed operand u this is an exact GF(2) solve.
- **2 → 1:** in all 15 loaders every output AND has a distinct usage column (95–123 distinct per loader), so there are 0 candidates [measured].
- **3 → 2:** dependent triples (U₁ ⊕ U₂ = U₃) number 0 in loaders 0, 1, 5, 7 and 11, and 27–42 in each other loader. Loader 9 had 34 triples, 61,676 candidate operands and 0 merges [measured].
- **Building block:** 0 of 60 random output pairs of loader 9 have a pair sum that is a single AND mod S, with a pool of 891 candidate operands [measured]. Larger k → k−1 moves need the same building block, so the output stage is locally optimal with these features. Lower chemistry cost now needs new features, i.e. a new compiler. Jake's lane already built one: best 221 against the public 199 (results.md line 443).

**2. Chemistry λ.** Closed: E_gap is at its floor, so λ_eff is saturated, and the (w, W) refit is at a local optimum (results.md lines 32 and 461). Loader workspace (≤ 82) is below the 287 temporary qubits of the formula (`verify.py:472–519`), so loader qubits are free and not a lever.

**3. DQI static and sampled Toffoli redundancy** (own code `own/dqi/v40_dqi_scan.cpp`, `v40_dqi_sim.cpp`, `v40_dqi_inputs.py`; logs `~/qcc/runs/v40/dqi_scan_*.txt`, `dqi_sim_*`).
- **Opcode census** of 8cc4841a [measured]: CCX 311,064, CCZ 6,473, CX 50.3M, CX-if 1.0M, HMR 90,560. There are no H and no Z_POW, so every value is an exact XOR-AND function of the inputs.
- **Symbolic scan** (Zobrist-hashed GF(2) forms with memoised AND atoms, all 174M ops, 69 s):
  - On both 8cc4841a and a245d193, 0 CCX/CCZ have a constant control, equal or complementary controls, or a target that exactly holds the AND before the gate (an uncompute that HMR could do for free) [measured].
  - Ancillas end at 0 symbolically. The syndrome restore is a functional identity (decode, then re-encode) that syntax cannot see, so this test is sound but incomplete.
- **Sampled test:** a bit-parallel value simulator (own code) ran on inputs from the official `sample_shots` (probe seed 40401, not a scoring salt); every shot passed the value self-check.

  | shots | control never 1 | control never 0 | controls never differ | CCX target never 1 after |
  |---|---|---|---|---|
  | 1,024 | 172 | 3 | 2 | 27 |
  | 8,192 | 64 | 0 | 0 | 21 |

  The candidates shrink as shots grow, so they are mostly rare events. Even all 85 at 8,192 shots = 85 Toffolis = +0.003 GM, against the 1,570 needed. **Closed.**

**Net: no route found; GM +0.000.** Nothing built, staged or submitted.
