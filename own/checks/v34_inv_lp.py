"""v34: refit invsqrt rotation angles to maximise the verifier's minimum phase margin (exact LP by cutting planes).
New error E'(x) = E(x) + sum_k d_k v_k(x) (units 2^-64 turns; d_k integer). Constraint |E'(x)| <= tol(x) - m for every
x in [1, max_x]; maximise m. Optionally rotation k is dropped (d_k = -angle_k). The rotation cost model is the
verifier's: n * (0.56 log2(1/eps) + 5.3) T with eps = pi * m / 2^64 / n.
argv: <probe.npz> <out.npz> [drop scan: 0|1]"""
import sys, math, time
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
P = np.load(sys.argv[1]); E = P["E"].astype(np.int64); tol = P["tol"].astype(np.int64); VB = P["V"]
ang = [Fraction(str(a)) for a in P["rot_angles"]]; K = len(ang)
units = [a / 2 * 2**64 for a in ang]                      # Z_POW a half-turns -> a/2 turns -> units
Vb = ((VB[:, None] >> np.arange(K, dtype=np.uint64)) & np.uint64(1)).astype(np.float64)   # (MAXX, K)
N = len(E); SC = 2.0**-20                                   # LP works in units of 2^-44 turns

def exact(d):
    out = np.zeros(N, dtype=np.int64)
    for k in range(K):
        if d[k]: out += np.where(VB >> np.uint64(k) & np.uint64(1), np.int64(d[k]), np.int64(0))
    return out
def rot_T(m, n):
    eps = math.pi * m / 2**64 / n
    return n * (0.56 * math.log2(1 / eps) + 5.3)

def solve(fixed, verbose=False):
    """fixed: dict k -> fixed integer d_k. Returns (int d vector, exact min margin)."""
    free = [k for k in range(K) if k not in fixed]
    base = E + exact(np.array([fixed.get(k, 0) for k in range(K)], dtype=np.int64))
    S = np.argsort(tol - np.abs(base))[:4000]
    S = np.unique(np.concatenate([S, np.random.default_rng(0).choice(N, 4000, replace=False)]))
    for it in range(60):
        A = Vb[S][:, free]; t = tol[S].astype(np.float64) * SC; e = base[S].astype(np.float64) * SC
        nf = len(free)
        A_ub = np.vstack([np.hstack([A, np.ones((len(S), 1))]), np.hstack([-A, np.ones((len(S), 1))])])
        b_ub = np.concatenate([t - e, t + e])
        c = np.zeros(nf + 1); c[-1] = -1
        r = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=[(None, None)] * (nf + 1), method="highs")
        assert r.status == 0, r.message
        d = np.zeros(K, dtype=np.int64)
        for j, k in enumerate(free): d[k] = int(round(r.x[j] / SC))
        for k, v in fixed.items(): d[k] = v
        mg = tol - np.abs(E + exact(d))
        lp_m = r.x[-1] / SC; true_m = int(mg.min())
        if verbose: print(f"    it {it}: |S| {len(S)}, LP m {lp_m:.4e}, exact min margin {true_m:.4e}", flush=True)
        if true_m >= lp_m - max(1e-6 * abs(lp_m), 64): return d, true_m
        S = np.unique(np.concatenate([S, np.argsort(mg)[:3000]]))
    raise RuntimeError("cutting planes did not converge")

m0 = int((tol - np.abs(E)).min())
print(f"current: K {K}, min margin {m0} units ({m0 / 2**64:.4e} turns), rotation T {rot_T(m0, K):.3f}")
t0 = time.time()
d, m = solve({}, verbose=True)
print(f"refit all {K}: min margin {m} units ({m / 2**64:.4e} turns, x{m / m0:.2f}), rotation T {rot_T(m, K):.3f} "
      f"(saves {(rot_T(m0, K) - rot_T(m, K)) / 4:.3f} Toffoli-eq)  [{time.time() - t0:.0f}s]")
best = (rot_T(m, K), (), d, m)
if len(sys.argv) > 3 and sys.argv[3] == "1":
    print("drop scan (one rotation removed, rest refit):")
    for k in sorted(range(K), key=lambda k: abs(units[k])):
        fk = -int(round(units[k]))
        dk, mk = solve({k: fk})
        if mk <= 0:
            print(f"  drop k={k:2d} (line {int(P['rot_lines'][k])}, angle {float(ang[k]):.3e}): infeasible, min margin {mk:.3e}"); continue
        T = rot_T(mk, K - 1)
        print(f"  drop k={k:2d} (line {int(P['rot_lines'][k])}, angle {float(ang[k]):.3e}): min margin {mk:.4e}, rotation T {T:.3f}, "
              f"saves {(rot_T(m0, K) - T) / 4:.3f} Toffoli-eq", flush=True)
        if T < best[0]: best = (T, (k,), dk, mk)
T, drop, d, m = best
print(f"BEST: drop {drop}, min margin {m}, rotation T {T:.3f}, saves {(rot_T(m0, K) - T) / 4:.3f} Toffoli-eq vs current")
new_ang = [None if k in drop else ang[k] + Fraction(int(d[k]) * 2, 2**64) for k in range(K)]
np.savez(sys.argv[2], d=d, drop=np.array(drop, dtype=np.int64), margin=m,
         new_angles=np.array([("DROP" if a is None else f"{a.numerator}/{a.denominator}") for a in new_ang]),
         rot_lines=P["rot_lines"])
