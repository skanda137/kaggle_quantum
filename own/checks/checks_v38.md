# v38 — invsqrt 064a11bf: can a rotation be fixed at a multiple of π/4? (2026-12-24)

Circuit tested: invsqrt 064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb (`~/qcc/build/hybrid_20261224/files/invsqrt.kmb`, the new set's and the hybrid's invsqrt). Probe: v37's `~/qcc/runs/v37/probe_hybrid.npz`, which stores and checks that sha. Scripts: `own/checks/v38_inv_fix.{py,sh}` and `own/checks/v38_lattice.py`. Outputs: `~/qcc/runs/v38/` (`fix_all.tsv` sha256 18d9341a6682cc1a9703c762df6a2e88fb07c0441041e608f10e32d0a3555c91, `lattice.log`).
Each statement is tagged [measured], [derived] or [code quote].

**Result: no rotation can be fixed at any multiple of π/4.** All 231 cases (33 rotations × m = 1..7) are infeasible, and every LP finished optimal. The closest is rotation 25 at m = 7, at 9.3×10⁸ times the limit. All 33 angles are small (between −π/8 and 0), so the nearest π/4 multiple is always 0, which is v37's drop test (best 1.104×). The rotation route is closed. Nothing was built.

## 1. Pricing and gate angles

[code quote] `verifiers/invsqrt/verify_submission_invsqrt.py` (sha256 ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a):

```
31    Z_POW        Clifford angles are free, T angles cost 1 T, other angles cost
32                 `0.56 log2(1/eps) + 5.3` T each (mixed fallback synthesis,
...
39    C            Toffolis + T / 4.
65  T_PER_TOFFOLI = 4
140 def z_pow_class(half_turns: Fraction) -> str:
141     if half_turns % Fraction(1, 2) == 0:
142         return 'clifford'
143     if half_turns % Fraction(1, 4) == 0:
144         return 't'
145     return 'rotation'
148 def rotation_t_count(eps: float) -> float:
149     return 0.56 * math.log2(1 / eps) + 5.3
316     # Cost. Each rotation may add `2 eps` radians; `n_rot * 2 eps <= 2 pi min_margin`.
320     eps = math.pi * min_margin / 2**64 / n_rot if n_rot else None
323     t_count = t_base + (n_rot * rotation_t_count(eps) if n_rot else 0)
324     toffolis = toffoli_count + t_count / T_PER_TOFFOLI
```
In the cost, `t_base` is `stats.num_t_like` and `n_rot` is `stats.num_z_pow(min_clifford_hierarchy_level=4)`, both as means per shot (lines 302–304, 318–319).

**Gate definitions** [measured, kickmix 0.1, one simulated shot]:
- kickmix has no named `T`, `T_DAG`, `S` or `S_DAG` operation; parsing one fails with "unknown operation name". The only phase gates are `Z` and `Z_POW q a`.
- `Z_POW q a` leaves |0⟩ unchanged and puts phase `a` half turns (e^{iπa}) on |1⟩.
- Classification of the exponents tried:

| Gate | Phase on \|1⟩ | Meaning | num_t_like | Rotations |
|---|---|---|---|---|
| `Z_POW 0.25`, `0.75`, `1.25`, `1.75` | π/4, 3π/4, 5π/4, 7π/4 | T-type | 1 | 0 |
| `Z_POW 0.5` | π/2 | S | 0 | 0 |
| `Z` | π | Z | 0 | 0 |
| `Z_POW 0.3` (control) | 0.3π | rotation | 0 | 1 |

- The kmx parser needs a decimal point, so `Z_POW q0 1` is refused and `1.0` or `Z` is used instead.

**Angle convention** [derived]:
- m·π/4 radians is the Z_POW exponent m/4 half turns, which is m/8 turn, or m·2^61 units of 2^-64 turn (`half_turns_to_units`).
- Odd m costs exactly 1 T (0.25 Toffoli-eq). Even m is Clifford and free.
- So every multiple of π/4 can be built for at most 1 T, and step 1 passes.

## 2. Is the v37 solver global?

**Yes, for the model, and the model is exact modulo 1 turn.**

1. **The solver itself.** The program is convex: an LP maximising min_x (tol(x) − |residual(x)|), linear in the 32 free angles and the constant. HiGHS solves it to its global optimum [code: `scipy.optimize.linprog(method="highs")`; all 233 runs returned status 0].
   - The LP is solved on a subset S of x, so its optimum is an upper bound on the margin over all x.
   - The loop stops only when the solution reaches that bound on all 3,133,452 x (to within max(1e-6·|bound|, 64 units)), so the result is the optimum over all x.
   - An infeasible verdict needs only the bound: if the bound on S is negative, no angle setting can work.
   - [measured] In every one of the 233 runs, lp_bound equals margin_all_x to the unit or to 1e-6 relative.
2. **The controls reproduce.** The refit with nothing changed gives 44,650,119 units, against the file's own 44,650,118. The case k = 16, m = 0 gives −65,427,629, which equals v37's drop of rotation 16 [measured].
3. **The phase is linear in the angles.** kickmix tracks each shot as a basis state plus a phase, and Z_POW is diagonal, so the phase is θ(x) = Σ_k a_k·v_k(x) + (angle-independent terms) [derived]. The probe reproduces the verifier's worst error/limit (0.998744 at x = 957) and its eps 2.3043e-13 (v37 §5) [measured].
4. **One shot per x is a relaxation.**
   - The circuit has 1,261 `HMR` measurements and 1,172 conditional blocks [measured: op count of the kmx], so a rotation bit can depend on random outcomes.
   - The probe has one shot per x (seed 1), a subset of the verifier's shots, so the LP sees fewer constraints than the verifier. Infeasible on the probe therefore means infeasible for the verifier [derived].
   - The free global constant is also a relaxation, because the file has no gate that applies one [derived].
5. **Mod 1 turn.**
   - Phases count only modulo 1 turn, but the LP asks for a small real residual.
   - Each probed shot has a 0/1 pattern (v_0..v_32, 1): 3,133,451 distinct patterns in 3,133,452 shots. Their integer row lattice is Z^34 (rank 34, all Hermite pivots 1, reached after 804,033 patterns) [measured, `v38_lattice.py`].
   - So any mod-1 solution n(p) + small is integer-linear, n = m·p, and becomes an LP solution after shifting angles by whole turns, which are the same gates [derived].
   - For the fixed rotation, whose shift δ is set to the smallest lift in [−½, ½) turn: the feasible set of shifts is an interval that contains 0, because the LP is convex. If any other lift δ' (|δ'| ≥ ½) were feasible, the interval [0, δ'] would hold 4 of the 8 smallest-lift targets m = 0..7. But all 8 are infeasible (m = 0 from v37, m = 1..7 here), so no lift is feasible [derived].

**Limits:**
- Only the 33 rotation angles and a constant are varied. The gate structure, the 5.5 mean T gates per shot and the Clifford phases are held fixed.
- Rewriting other gates was not searched.

## 3. Sweep: each rotation fixed at m·π/4, m = 1..7, the other 32 refit

- Run: 4 workers, one line per case saved as it finished (`~/qcc/runs/v38/fix_w{0..3}.tsv`, merged into `fix_all.tsv`); 233 rows.
- [measured] All 233 statuses are `optimal`; 0 of 231 cases are feasible.
- Below is each rotation's best m, which always gives the smallest |δ|. The other 6 values of m are worse in every rotation (full rows in `fix_all.tsv`).

| rot | now (half turns) | best m | δ (turns) | worst err/limit | | rot | now | best m | δ | worst err/limit |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | +2.000000 | 1 | +0.125000 | 1.856e9 | | 17 | +1.984375 | 7 | −0.117188 | 1.740e9 |
| 1 | +2.000000 | 1 | +0.125000 | 1.856e9 | | 18 | +1.999023 | 7 | −0.124512 | 1.849e9 |
| 2 | +1.999999 | 7 | −0.125000 | 1.856e9 | | 19 | +2.000000 | 1 | +0.125000 | 1.856e9 |
| 3 | +2.000000 | 1 | +0.125000 | 1.856e9 | | 20 | +2.000000 | 1 | +0.125000 | 1.856e9 |
| 4 | +1.999756 | 7 | −0.124878 | 1.854e9 | | 21 | +2.000000 | 1 | +0.125000 | 1.856e9 |
| 5 | +1.999985 | 7 | −0.124992 | 1.856e9 | | 22 | +2.000000 | 1 | +0.125000 | 1.856e9 |
| 6 | +1.937500 | 7 | −0.093750 | 1.392e9 | | 23 | +1.999939 | 7 | −0.124969 | 1.856e9 |
| 7 | +1.996094 | 7 | −0.123047 | 1.827e9 | | 24 | +1.999996 | 7 | −0.124998 | 1.856e9 |
| 8 | +1.968750 | 7 | −0.109375 | 1.624e9 | | 25 | +1.875000 | 7 | −0.062500 | 9.281e8 |
| 9 | +1.998047 | 7 | −0.124023 | 1.842e9 | | 26 | +1.992188 | 7 | −0.121094 | 1.798e9 |
| 10 | +2.000000 | 1 | +0.125000 | 1.856e9 | | 27 | +1.999512 | 7 | −0.124756 | 1.853e9 |
| 11 | +2.000000 | 1 | +0.125000 | 1.856e9 | | 28 | +2.000000 | 1 | +0.125000 | 1.856e9 |
| 12 | +2.000000 | 7 | −0.125000 | 1.856e9 | | 29 | +2.000000 | 1 | +0.125000 | 1.856e9 |
| 13 | +2.000000 | 1 | +0.125000 | 1.856e9 | | 30 | +2.000000 | 1 | +0.125000 | 1.856e9 |
| 14 | +1.999878 | 7 | −0.124939 | 1.855e9 | | 31 | +1.999998 | 7 | −0.124999 | 1.856e9 |
| 15 | +1.999992 | 7 | −0.124996 | 1.856e9 | | 32 | +1.999969 | 7 | −0.124985 | 1.856e9 |
| 16 | +2.000000 | 1 | +0.125000 | 1.856e9 | | | | | | |

Notes on the table:
- "now" is the current exponent, printed to 6 decimals; values shown as +2.000000 are below 2 by less than 5e-7.
- 2 half turns is one full turn, the same as 0. So every angle lies in (−π/8, 0]: these are small correction rotations, and the nearest π/4 multiple is 0.
- [derived] In every case the LP's best margin is about −|δ|/2. The other 32 bits cannot absorb a shift of v_k at all, so the best constant splits the error in half. Example: rotation 25 has δ = −1/16 turn and margin −5.76e17 units = −1/32 turn.

## 4. Pairs

Not run: no single case is at or below 1.0.

## 5. Build and verify

Not run: no passing case. No .kmb was written, and the official verifier was not run.

## 6. The 5 closest cases (m = 1..7)

| Rank | Rotation | m | Fixed exponent | δ (turns) | lp_bound = margin (units) | worst err/limit | Status |
|---|---|---|---|---|---|---|---|
| 1 | 25 | 7 | 1.75 (7π/4, 1 T) | −0.062500 | −576,460,760,876,464,384 | 9.28071e8 | optimal |
| 2 | 6 | 7 | 1.75 | −0.093750 | −864,691,128,620,353,152 | 1.39211e9 | optimal |
| 3 | 8 | 7 | 1.75 | −0.109375 | −1,008,806,332,420,144,896 | 1.62413e9 | optimal |
| 4 | 17 | 7 | 1.75 | −0.117188 | −1,080,863,911,419,416,960 | 1.74013e9 | optimal |
| 5 | 26 | 7 | 1.75 | −0.121094 | −1,116,892,733,151,443,712 | 1.79814e9 | optimal |

- For comparison, the m = 0 cases (dropping the rotation, angle 0, v37) are all far closer. The best is rotation 16 at 1.104, and it is still infeasible.
- **The rotation route is closed** [derived]. It fails for all 33 rotations, for all 8 multiples of π/4 and for all lifts, under a model that is exact modulo 1 turn and relaxed relative to the verifier (one shot per x, a free constant).
