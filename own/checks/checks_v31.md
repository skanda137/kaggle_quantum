# checks_v31 — Jake repo source check and the 33.82 set's adoption checks (2026-12-23)

Downloads (untrusted, each copied into a new empty dir, extracted with Python zipfile, no unsafe member paths):
- `Downloads\verifiable-quantum-circuit-compilation-main.zip` sha256 55d735a4… → `~/qcc/dl/jake_20261223/` (Apache-2.0, 529 members). Nothing built or run.
- `Downloads\submission (5).zip` sha256 69bc45e5381712d1c81c6bfd682c94031bc3ab312326587cfd9735f90efba4cd → `~/qcc/dl/s5_20261223/`. No notebook came with it, so the author and licence are unknown.

## B5. Grep of Jake's repo

| hit | text |
|---|---|
| docs/dqi/lane-dqi2.md:9 | "## Brief 7, direction 1: the split Thiele chain. KILLED on day 1 (Dec 4)" |
| docs/dqi/lane-dqi2.md:11–13 | "**Kill**: the per-pair coefficients are generic in L, proved algebraically and measured on 5,000 patterns." |
| docs/dqi/research-decoders-2026.md:90–97 | the original lead with "about −8.9k Toffolis each way (est.), −5.6% of T" and "Against it: the per-pair coefficient h_i(α_j) of the present chain is a generic element of L." |
| PLAN.md:401–416 | "Dec 4, 07:05: every rebuild brief is closed; no task has a priced path to a gain"; "DQI (brief 7): directions 1 to 3 DRY" |
| docs/invsqrt/lane-invsqrt.md:429–470 | "No zero-cost 35 exists for this circuit"; "MAIN alone costs at least 18 + 3 + 3 + 3.34 + 18 ≈ 45 Toffolis a shot against the kill line of +20 and the break-even of +47.7" |
| docs/invsqrt/w35-map.md (end) | "No public invsqrt has ever run below 36 qubits" |
| PLAN.md:375 | "invsqrt: the 35-qubit lead closed" |
| PLAN.md:418–437 | sign gauge already tried: "the first new loader is emitted and proved at 221 Toffolis (loader 8 of a dealt, re-gauged table; Flouro's are 199 to 205)" |

So the −5.6% / 34.29 lead is dead in its author's own notes, and so is 35-qubit invsqrt. B6 (building the generators) was not run because there is no lead left to build towards.

## B7. The 33.82 set (`submission (5).zip`)

Files against apex: the 15 loaders are byte-identical. Changed: `dqi.kmb` a245d193… (1,165,358,296 B, 211.9M ops, 900 qubits), `invsqrt.kmb` 823de962… (36 qubits, 30,978 instr, 1,744 static Toffolis against 1,783), `dfthcsos/submission.npz` c51abff3…

Official verifiers, unmodified, on the saved files at the 5 fixed salts. All 15 runs PASS.

| salt | chem cost | invsqrt cost (worst err/tol) | dqi value+phase fails | dqi mean T | GM | apex dqi fails on the same salt |
|---|---|---|---|---|---|---|
| '' | 244,109,794.94 | 59,181.63 (0.99981) | 0+0 | 315,701.1 | 33.82494 | 2+0 |
| draw-01 | same | 59,181.65 | 1+0 | 315,698.4 | 33.77341 | 0+0 |
| draw-02 | same | 59,181.66 | 0+0 | 315,695.2 | 33.82515 | 2+0 |
| draw-03 | same | 59,181.66 | 0+0 | 315,696.1 | 33.82511 | 1+0 |
| draw-04 | same | 59,181.67 | 1+0 | 315,694.1 | 33.77356 | 0+0 |

Chemistry error_1 0.019999999989, error_2 0.019999999990, λ_eff 46.862093. GM is 33.825 at 0 dqi failures and 33.773 at 1. The apex set on its own draws scores 33.636 at 0 failures.

Failing-input replay (`own/dqi/identity_test.py`, original seeds):

| inputs replayed on a245d193 | kind | fail on a245d193 |
|---|---|---|
| ecf0e293's phase-error input (draw-01 b260 s66) | phase | **pass** |
| ecf0e293's value input (draw-04 b268 s197) | value | pass |
| 3fb3bafb (15 value inputs) | value | 2 fail (survey-07 b157 s92, draw-04 b221 s181) |
| 568a1a59 (3) | value | 0 |
| b183c793 (3) | value | 0 |
| de246c6a, the apex dqi (5) | value | 3 fail ('' b315 s12, draw-02 b349 s94, draw-03 b182 s144) |
| a245d193's own 2 failures (draw-01 b119 s94 w31, draw-04 b69 s176 w30) | value | 2 fail; both **pass** on apex de246c6a and on the original 3fb3bafb |

Phase errors on a245d193: 0 in 5 draws (512,000 shots), and it passes the one known phase-error input. Every failure is a value error.

On the adoption rule: the rule says "fail exactly the known failing inputs and nothing new", and that letter assumes the same circuit. a245d193 is a different decoder (211.9M ops against 132M), so it fails a different set of inputs. It fails 2 inputs our files pass, and passes 23 of the 28 inputs our files fail. The rule's purpose was to catch a systematic bug (ecf0e293's phase error). Here no phase error appears anywhere, and the known phase input passes.
