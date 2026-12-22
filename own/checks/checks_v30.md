# checks_v30 — chemistry sign freedom (A) and source check (B), 2026-12-22

Read-only. No circuit built, nothing staged, nothing submitted.

## Provenance of the two Jake quotes questioned by the advisor

| claim | source as recorded in this session | seen by me directly? |
|---|---|---|
| "A split Thiele chain ... about −8.9k Toffolis each way (est.), −5.6% of T; a K×K pair would be about −34k each way, −21%." Caveat: "the per-pair coefficient h_i(α_j) of the present chain is a generic element of L." | `docs/dqi/research-decoders-2026.md` in github.com/jakedamico/verifiable-quantum-circuit-compilation, as quoted by a web-fetch agent | no; second-hand, file and line unverified |
| Family C (35 qubits), "57,650 to 60,030 (−4.1% to −0.2%); middle 58,980 ... Prediction only. Needs two early digits synthesised." | `docs/invsqrt/` (rebuild-no-brief.md / w35-map.md family table), fetched from raw.githubusercontent.com | no; second-hand |

Both are Jake's own estimates, never built. They are not on the repo front page, which matches the advisor's reading of the README. Treat them as unverified until step B5 greps the zip.

## A1. Where the verifier reads the tables and defines the error

All in `~/qcc/data/competition/verifiers/dfthcsos/`.

| step | file:line | what it does |
|---|---|---|
| words from circuits | verify.py:584 | `words, layout, toffoli = recover_words_from_circuits(...)` (simulates the loaders) |
| words → vectors | scoreinfra/dfthc_math.py:430 | `u_all = reconstruct_u_vectors(words / (1 << (brot - 1)), edges)` (Givens tree applied to e_0) |
| two-body use of u | dfthc_math.py:84 and the einsum below it | rows normalised, then `X = Σ_b w_b u_b u_bᵀ`; u enters only as u uᵀ |
| one-body use of u | dfthc_math.py:186 | rows matched to exact eigenvectors of h1_prime by `linear_sum_assignment` on \|overlap\|; docstring: "The rows may be permuted or sign-flipped" |
| reference data | dfthc_math.py:299–300 | `oei`, `tei` from the FCIDUMP |
| error_1 | dfthc_math.py:216–220 | `‖H1_THC(submitted) − H1_THC‖_F` |
| error_2 | dfthc_math.py:336–344 | `‖Σ X⊗X − (S⊗I + I⊗S)/2 − tei‖_F` |
| limits | verify.py:122–123, 528–534 | `ERROR_1_THRESHOLD = ERROR_2_THRESHOLD = 0.020` |

Answer: the errors compare the reconstructed Hamiltonian to the FCIDUMP integrals, never to an original angle table. Both depend on u only through u uᵀ (two-body) and through \|overlap\| plus u uᵀ (one-body), so they are invariant under u → −u.

Caveat (advisor's point, agreed): the symmetry is exact in real arithmetic, but cos/sin of a flipped word are different float evaluations. The slack is 4.1e-11 Ha on error_1 (0.01999999995900041), so any flipped table must be re-scored on the official verifier and show zero movement at that scale. Not run here, because A stops at step 3.

## A2. Loader Toffolis as a share of chemistry T (apex, T = 12,862)

The brief's 12,872 is the 33.62344 set's figure; apex is 12,862.

| loader | per pass | both passes | share of 12,862 |
|---|---|---|---|
| 0 | 244 | 488 | 3.79% |
| 1 | 239 | 478 | 3.72% |
| 2 | 205 | 410 | 3.19% |
| 3 | 200 | 400 | 3.11% |
| 4 | 205 | 410 | 3.19% |
| 5 | 239 | 478 | 3.72% |
| 6 | 205 | 410 | 3.19% |
| 7 | 239 | 478 | 3.72% |
| 8 | 205 | 410 | 3.19% |
| 9 | 199 | 398 | 3.09% |
| 10 | 199 | 398 | 3.09% |
| 11 | 238 | 476 | 3.70% |
| 12 | 205 | 410 | 3.19% |
| 13 | 199 | 398 | 3.09% |
| 14 | 199 | 398 | 3.09% |
| **total** | **3,220** | **6,440** | **50.07%** |

Loaders are half of T. The "≤ 8% of loader target dimensions" upper bound is therefore ≤ 515 Toffolis, against the ~409 needed for 34.0 (3.18% of 12,862). That holds only if the bound is fully reached and the compiler is as good as the current one.

## A3. Which compiler produced our loaders

- The apex notebook (`~/qcc/dl/apex_20261214/notebook.ipynb`, read as JSON) credits chemistry, cell 6 line 2, to: "`goodpjw2008`, `maoxin123`, `kalidenaiarys`, `dennis6886`, `atakanaldemir`, `mizeroluckygall`, and `avazaku` (12,862 T cost-surface refit)". The 2026-12-12 notebook read attributes the 3,220-Toffoli loaders to maoxin123.
- The download contains only the 15 `angle_k_*.kmb`, `submission.npz`, `dqi.kmb` and `invsqrt.kmb`. There is no compiler source, credits file or licence on disk. Zikuanqi's notes attribute this loader family to an unpublished "shared XOR-AND DAG + prefix features" compiler.
- **No compiler source is on disk. Per the brief, A stops here; step 4 was not run.**

## B. Source check

`C:\Users\HP\Downloads\jake_repo\` and `C:\Users\HP\Downloads\gpj_3379\` do not exist yet (checked 2026-12-22). Steps 5–7 were not run; waiting for the downloads.
