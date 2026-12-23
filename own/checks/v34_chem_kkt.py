"""KKT residual of lambda_eff at the given npz against the smooth active constraints e1, e2, gap. argv: as check."""
import sys
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from v34_chem_model import Model
M = Model(*sys.argv[1:4]); w, W = M.inp.w.copy(), M.inp.W.copy()
o = M.eval(w, W); r = M.reference(w, W)
print({k: (o[k], r[k], o[k] - r[k]) for k in ("E_gap", "lambda_eff")})
mask = (w != 0)
def flat(g): return np.concatenate([(g[0] * mask).ravel(), g[1].ravel()])
f = flat(o["g_leff"]); A = np.stack([flat(o["g_e1"]), flat(o["g_e2"]), -flat(o["g_gap"])])
mu, *_ = np.linalg.lstsq(A.T, -f, rcond=None)
res = f + A.T @ mu
print("multipliers (e1, e2, -gap):", mu, "(all >= 0 means descent blocked by these constraints)")
print(f"|grad f| {np.linalg.norm(f):.4e}; KKT residual |P grad f| {np.linalg.norm(res):.4e} (ratio {np.linalg.norm(res)/np.linalg.norm(f):.3e})")
print(f"first-order lambda_eff decrease per unit step along -P grad: {np.linalg.norm(res):.4e}")
