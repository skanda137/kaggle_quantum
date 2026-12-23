"""v36: drop-one-rotation test with a free global constant. E_k(x) = E(x) - a_k v_k(x) (mod 1 turn), then refit the
other 32 angles and the constant by the cutting-plane LP; feasible iff the refit margin is > 0. Scale per problem: SC = min(2^-20, 1e6 / max|E_k|); a fixed 2^-20 left residuals of ~1e11 in the LP and HiGHS
stopped with status Unknown at k = 25. argv: <probe.npz> [k ...]"""
import sys
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
P = np.load(sys.argv[1]); E = P["E"].astype(np.int64); tol = P["tol"].astype(np.int64); VB = P["V"]
ang = [Fraction(str(a)) for a in P["rot_angles"]]; K = len(ang); N = len(E)
Vb = ((VB[:, None] >> np.arange(K, dtype=np.uint64)) & np.uint64(1)).astype(np.float64)
def units(a):  # Z_POW exponent a = a/2 turns -> signed units of 2^-64 turns
    u = int(round(a * 2 ** 63)) % 2 ** 64
    return u - 2 ** 64 if u >= 2 ** 63 else u
def best_margin(Ek, Vm):
    SC = min(2.0 ** -20, 1e6 / float(np.abs(Ek).max()))
    S = np.unique(np.concatenate([np.argsort(tol - np.abs(Ek))[:4000], np.random.default_rng(0).choice(N, 4000, replace=False)]))
    for it in range(80):
        A = Vm[S]; t = tol[S] * SC; e = Ek[S] * SC; nv = A.shape[1]
        r = linprog(np.r_[np.zeros(nv), -1], A_ub=np.vstack([np.hstack([A, np.ones((len(S), 1))]), np.hstack([-A, np.ones((len(S), 1))])]),
                    b_ub=np.r_[t - e, t + e], bounds=[(None, None)] * (nv + 1), method="highs")
        assert r.status == 0, r.message
        d = r.x[:nv] / SC; mg = tol - np.abs(Ek + Vm @ d); lp_m = r.x[-1] / SC
        if mg.min() >= lp_m - max(1e-6 * abs(lp_m), 64): return float(mg.min())
        S = np.unique(np.concatenate([S, np.argsort(mg)[:3000]]))
    raise RuntimeError("no convergence")
cols = Vb.T
dup = [(i, j) for i in range(K) for j in range(i + 1, K) if np.array_equal(cols[i], cols[j]) or np.array_equal(cols[i], 1 - cols[j])]
const = [k for k in range(K) if cols[k].min() == cols[k].max()]
print("equal/complement column pairs:", dup, " constant columns:", const)
print("rank of [V | 1]:", np.linalg.matrix_rank(np.hstack([Vb[np.random.default_rng(1).choice(N, 20000, replace=False)], np.ones((20000, 1))])))
res = []
for k in ([int(a) for a in sys.argv[2:]] or range(K)):
    Ek = E.astype(np.float64) - units(ang[k]) * Vb[:, k]
    m = best_margin(Ek, np.hstack([np.delete(Vb, k, axis=1), np.ones((N, 1))]))
    res.append((m, k)); print(f"drop {k:2d} angle {float(ang[k]):+.3e}  best margin {m:,.0f}", flush=True)
print("best:", max(res), "feasible:", [k for m, k in res if m > 0])
