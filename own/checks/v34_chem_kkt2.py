"""KKT residual with the tie constraints added (pairwise swaps 7<->23, 51<->73, and their union). argv: as check."""
import sys
import numpy as np
from scipy.optimize import nnls
sys.path.insert(0, __import__("os").path.dirname(__file__))
from v34_chem_model import Model
M = Model(*sys.argv[1:4]); w, W = M.inp.w.copy(), M.inp.W.copy()
o = M.eval(w, W); p0 = o["perm"]; mask = (w != 0)
def flat(g): return np.concatenate([(g[0] * mask).ravel(), g[1].ravel()])
S0, gS0 = M.overlap_sum(o, p0)
cons = {"e1": flat(o["g_e1"]), "e2": flat(o["g_e2"]), "-gap": -flat(o["g_gap"])}
for a, b in ((7, 23), (51, 73)):
    pa = p0.copy(); pa[a], pa[b] = p0[b], p0[a]
    Sa, gSa = M.overlap_sum(o, pa)
    cons[f"tie{a}-{b}"] = flat(gSa) - flat(gS0)        # constraint S_alt - S0 <= -margin
f = flat(o["g_leff"])
names = list(cons); A = np.stack([cons[k] for k in names])
for sub in (names[:3], names):
    As = np.stack([cons[k] for k in sub])
    mu, rn = nnls(As.T, -f, maxiter=10000)            # nonnegative multipliers: f + A^T mu = 0
    print(f"constraints {sub}: multipliers {np.round(mu, 6).tolist()}; residual {rn:.4e} (|grad f| {np.linalg.norm(f):.4e}, ratio {rn/np.linalg.norm(f):.2e})")
