"""v35: rotation-angle LP with a free global phase constant (upper bound for the flip trick). Same cutting-plane LP
as v34_inv_lp.py; E'(x) = E(x) + sum_k d_k v_k(x) + c. argv: <probe.npz>"""
import sys, math
import numpy as np
from scipy.optimize import linprog
P = np.load(sys.argv[1]); E = P["E"].astype(np.int64); tol = P["tol"].astype(np.int64); VB = P["V"]
K = len(P["rot_angles"]); N = len(E); SC = 2.0 ** -20
Vb = ((VB[:, None] >> np.arange(K, dtype=np.uint64)) & np.uint64(1)).astype(np.float64)
Vc = np.hstack([Vb, np.ones((N, 1))])
def rot_T(m, n): return n * (0.56 * math.log2(1 / (math.pi * m / 2**64 / n)) + 5.3)
def solve(Vm):
    S = np.unique(np.concatenate([np.argsort(tol - np.abs(E))[:4000], np.random.default_rng(0).choice(N, 4000, replace=False)]))
    for it in range(80):
        A = Vm[S]; t = tol[S] * SC; e = E[S] * SC; nv = A.shape[1]
        r = linprog(np.r_[np.zeros(nv), -1], A_ub=np.vstack([np.hstack([A, np.ones((len(S), 1))]), np.hstack([-A, np.ones((len(S), 1))])]),
                    b_ub=np.r_[t - e, t + e], bounds=[(None, None)] * (nv + 1), method="highs")
        assert r.status == 0, r.message
        d = np.round(r.x[:nv] / SC)
        mg = tol - np.abs(E + (Vm @ d).astype(np.int64)); lp_m = r.x[-1] / SC
        if mg.min() >= lp_m - max(1e-6 * abs(lp_m), 64): return d, int(mg.min())
        S = np.unique(np.concatenate([S, np.argsort(mg)[:3000]]))
    raise RuntimeError("no convergence")
m0 = int((tol - np.abs(E)).min())
_, m1 = solve(Vb); d2, m2 = solve(Vc)
for lab, m in (("as is", m0), ("refit, no constant", m1), ("refit + free constant", m2)):
    print(f"{lab:24s} min margin {m:>12,} units  rotation T {rot_T(m, K):.3f}  Toffoli-eq saved vs as-is {(rot_T(m0, K) - rot_T(m, K)) / 4:.3f}")
print(f"optimal constant c = {d2[-1]:.0f} units = {d2[-1] / 2**64:.6e} turns")
