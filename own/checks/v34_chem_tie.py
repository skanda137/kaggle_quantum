"""Find the competing assignments near the npz point and check the overlap-sum gradient. argv: as check."""
import sys
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from v34_chem_model import Model
M = Model(*sys.argv[1:4]); w, W = M.inp.w.copy(), M.inp.W.copy()
o = M.eval(w, W); p0 = o["perm"]
S0, g0 = M.overlap_sum(o, p0)
rng = np.random.default_rng(1); alts = {}
for t in range(12):
    dw = rng.standard_normal(w.shape) * (w != 0); dW = rng.standard_normal(W.shape); n = np.sqrt((dw**2).sum() + (dW**2).sum())
    for h in (1e-8, -1e-8, 1e-7, -1e-7):
        oo = M.eval(w + h*dw/n, W + h*dW/n, grad=False)
        if not np.array_equal(oo["perm"], p0):
            key = tuple(oo["perm"]); alts.setdefault(key, []).append((t, h, oo["error_1"]))
print(f"S(perm0) = {S0:.15f}; distinct alternative assignments hit: {len(alts)}")
for key, hits in alts.items():
    pa = np.array(key); rows = np.flatnonzero(pa != p0)
    Sa = M.overlap_sum(o, pa, grad=False)
    print(f"  alt differs on rows {rows.tolist()}: S(alt) at point = {Sa:.15f}, S0 - S(alt) = {S0 - Sa:.3e}; e1 there {[round(h[2], 9) for h in hits[:3]]}")
# gradient check of overlap sum (perm fixed)
dw = rng.standard_normal(w.shape) * (w != 0); dW = rng.standard_normal(W.shape); n = np.sqrt((dw**2).sum() + (dW**2).sum()); dw /= n; dW /= n
h = 1e-9
Sp = M.overlap_sum(M.eval(w + h*dw, W + h*dW, grad=False), p0, grad=False); Sm = M.overlap_sum(M.eval(w - h*dw, W - h*dW, grad=False), p0, grad=False)
print(f"overlap-sum grad: analytic {(g0[0]*dw).sum() + (g0[1]*dW).sum():.6e} fd {(Sp - Sm)/(2*h):.6e}")
