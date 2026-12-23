"""v35: does one more rotation on a free bit (an input bit x_i) or one rotation fewer pay, with a free constant?
Rotation cost uses the verifier's formula with n rotations. argv: <probe.npz>"""
import sys, math
import numpy as np
from scipy.optimize import linprog
P = np.load(sys.argv[1]); E = P["E"].astype(np.int64); tol = P["tol"].astype(np.int64); VB = P["V"]
ang = np.array([float(__import__("fractions").Fraction(str(a))) for a in P["rot_angles"]])
K = len(ang); N = len(E); SC = 2.0 ** -20
Vb = ((VB[:, None] >> np.arange(K, dtype=np.uint64)) & np.uint64(1)).astype(np.float64)
x = np.arange(1, N + 1, dtype=np.int64)
def rot_T(m, n): return n * (0.56 * math.log2(1 / (math.pi * m / 2**64 / n)) + 5.3)
def solve(Vm, base):
    S = np.unique(np.concatenate([np.argsort(tol - np.abs(base))[:4000], np.random.default_rng(0).choice(N, 4000, replace=False)]))
    for it in range(80):
        A = Vm[S]; t = tol[S] * SC; e = base[S] * SC; nv = A.shape[1]
        r = linprog(np.r_[np.zeros(nv), -1], A_ub=np.vstack([np.hstack([A, np.ones((len(S), 1))]), np.hstack([-A, np.ones((len(S), 1))])]),
                    b_ub=np.r_[t - e, t + e], bounds=[(None, None)] * (nv + 1), method="highs")
        assert r.status == 0, r.message
        d = np.round(r.x[:nv] / SC); mg = tol - np.abs(base + (Vm @ d).astype(np.int64)); lp_m = r.x[-1] / SC
        if mg.min() >= lp_m - max(1e-6 * abs(lp_m), 64): return int(mg.min())
        S = np.unique(np.concatenate([S, np.argsort(mg)[:3000]]))
    raise RuntimeError("no convergence")
one = np.ones((N, 1))
m0 = solve(np.hstack([Vb, one]), E); T0 = rot_T(m0, K)
print(f"base (33 rotations + constant): margin {m0:,}  rotation T {T0:.3f}")
for k in np.argsort(ang)[:3]:
    base = E - np.round(ang[k] / 2 * 2**64 * Vb[:, k]).astype(np.int64)
    mk = solve(np.hstack([np.delete(Vb, k, 1), one]), base)
    print(f"drop k={k} (angle {ang[k]:.3e}): margin {mk:,}" + (f"  rotation T {rot_T(mk, K - 1):.3f}  saves {(T0 - rot_T(mk, K - 1)) / 4:+.3f} Toffoli-eq" if mk > 0 else "  INFEASIBLE"))
best = None
for i in range(22):
    col = ((x >> i) & 1).astype(np.float64)[:, None]
    mi = solve(np.hstack([Vb, col, one]), E); Ti = rot_T(mi, K + 1)
    print(f"add rotation on x{i}: margin {mi:,} (x{mi / m0:.3f})  rotation T {Ti:.3f}  saves {(T0 - Ti) / 4:+.3f} Toffoli-eq", flush=True)
