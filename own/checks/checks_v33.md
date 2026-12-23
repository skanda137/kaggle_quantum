# v33 — Jake's DQI generator probe, 2026-12-23

Source: Jake's repo, staged earlier at `~/qcc/dl/jake_20261223/unz/verifiable-quantum-circuit-compilation-main/` (Apache-2.0). Read as text only. Nothing built or run.

## Step 0: handoff scan

Grep of `own/HANDOFF_2026-12-23.md` for token/key/password/kaggle.json/co-author strings and long hex:
- one hit, line 113, the rule sentence forbidding co-author lines;
- one hex string, the 33.83 zip sha256.

Clean. The file was already committed by the user as `51c5429` ("handoff"), so there was nothing to commit.

## Step 1: docs/dqi keyword lines

Pattern `ancilla|qubit|\b60\b|\b900\b|freeze|frozen|\blive\b`, case-insensitive, over `docs/dqi/*.md`: 505 lines in 17 files. The full list is in `~/qcc/runs/v33_docs_hits.txt` (outside the repo).

| file | hits |
|---|---|
| public.md | 119 |
| headroom.md | 68 |
| lane-dqi.md | 59 |
| lane-dqi4.md | 57 |
| research.md | 44 |
| kit-algebra.md | 35 |
| brief-4-narrow.md | 22 |
| kit-convert.md | 19 |
| lane-dqi2.md | 17 |
| brief-1-exact900.md, lane-dqi3.md | 14 each |
| brief-6-readable.md, brief-7-architecture.md | 8 each |
| brief-5-blocks.md | 7 |
| research-decoders-2026.md | 6 |
| brief-2-kernels.md, brief-3-return.md | 4 each |

Lines that answer the ancilla question (quoted):

- brief-4-narrow.md:20–21: "Q enters the cost squared, so **one qubit is 0.22% of the DQI cost, about 700 Toffolis a shot** (headroom.md: 1 qubit ≈ 702 Toffolis at Q 900)."
- brief-4-narrow.md:36: "The peak can come down by k qubits at under 700 Toffolis a qubit of recompute." (the brief's hypothesis)
- lane-dqi4.md:29: "**Family N has run dry on its own terms: every k is priced at over 2,000 Toffolis a qubit against 702.**"
- lane-dqi4.md:30–35 (the reason):
  - "The scan holds 890 values (840 bank + 50 carried) and its AND ladder takes 10 more, at every one of 4,025 positions."
  - "None of the 890 can be rebuilt by replay from what is left (full rank 891 of 891 …), so the scan narrows only in the ladder: 0.5 Toffolis a position a qubit, 2,009 a qubit."
- lane-dqi4.md:214–222, price table for a peak of 900 − k:

| k | scan (4,025 runs) | prefix blocks D and N | total | per qubit |
|--:|--:|--:|--:|--:|
| 1 | 2,009 (ladder) | about 400 | ≥ 2,409 | ≥ 2,409 |
| 2 to 5 | 2,009 k | ≥ 400 k | ≥ 2,409 k | ≥ 2,409 |
| 6 to 10 | > 2,009 k | | | > 2,409 |

  "The scan's column alone is 2.9 times what a qubit is worth, at every k."
- lane-dqi4.md:236–238: each of the 50 carried values "is a deep product of convert's Euclid: replayed back to inputs that are still there at the scan, each costs **at least 1,276 Toffolis**".
- lane-dqi4.md:264–267: "4,545 at 900 … the base was laid out against a 900 ceiling and uses it wherever it can."
- lane-dqi4.md:3: "**Lane retired Dec 3**".
- lane-dqi.md:10–11: "Families P (the base descended), G (Liston's line) and the E question are closed with evidence (… P DRY 16:19, G DRY for good 16:34 …)".
- README.md:56–59: "**dqi:** none of the redesigns we priced beat the best public decoder … Those redesigns included cheaper GF(2¹²) multipliers, a cheaper return trip, other widths, blocked decoding and the other public lines. The leaders probably run a different decoder, and we found none in the literature".

Their base is 3fb3bafb (the 33.62344 dqi). Our current dqi a245d193 is also a 900-qubit file, but I have not profiled its ancillas. The v24 figure (all 60 live for 99.91% of ops) was measured on an earlier file of the line, so the price table above is evidence about the line, not a measurement of a245d193.

## Steps 2–4: build gen/dqi — not run

| check | result |
|---|---|
| what `gen/dqi/replay.cc` is | "our DQI circuit, generated from a licensed public base … re-emits it instruction by instruction … With no replacement the output has the base's SHA-256" (replay.cc:1–9). It takes the base `.kmb` as input (`--from <base.kmb>`); it is not a from-scratch generator. |
| bases in its table | 3fb3bafb… (replay.cc:84) and 4b572141… (replay.cc:86). Neither de246c6a, ecf0e293 nor a245d193 is in it; those would need `--any-base`, which its own comment says not to use for candidates. |
| other gen/dqi programs | analysis tools only: dump, failshots, kern, kern_div, mu_frames, nar_cone, nar_life, phases, ranges, seams, tofsig |
| build prerequisites | `vendor/` (kickmix C++ source) is missing. `scripts/fetch_kickmix.sh` clones github.com/quantumlib/Qualtran at pin f559b12a, which needs network; run_isolated.sh has none. The CMake build also requires the `mold` linker (not installed) and `-march=znver5`. |

Kill criterion (no sha match) is met before building:
- replay can only reproduce the base it is handed, so a match carries no information;
- the source holds no ancilla structure beyond the base netlist plus patch headers;
- the question the probe was meant to open is already answered in lane-dqi4.md: ≥ 2,409 Toffolis per qubit against 702.

Stopped.
