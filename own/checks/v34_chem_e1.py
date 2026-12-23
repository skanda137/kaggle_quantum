"""Probe error_1 smoothness: eigen gaps of h1_prime and e1 along a direction at several step sizes. argv: as check."""
import sys
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from v34_chem_model import Model
M = Model(*sys.argv[1:4]); w, W = M.inp.w.copy(), M.inp.W.copy()
X = M.X(w); h1p = M.A - np.einsum("rc,rcpq->pq", W, X)
lam, E = np.linalg.eigh(h1p); g = np.diff(lam)
print("smallest eigen gaps:", np.sort(g)[:8], "at", np.argsort(g)[:8])
ov = np.abs(M.V1 @ E); print("assignment overlap min/2nd-best ratio:", end=" ")
s = np.sort(ov, axis=1); print(np.sort(s[:, -1])[:4], "max 2nd", np.sort(s[:, -2])[-4:])
rng = np.random.default_rng(0)
dw = rng.standard_normal(w.shape) * (w != 0); dW = rng.standard_normal(W.shape); n = np.sqrt((dw**2).sum() + (dW**2).sum()); dw /= n; dW /= n
o = M.eval(w, W); an = (o["g_e1"][0] * dw).sum() + (o["g_e1"][1] * dW).sum()
for h in (1e-4, 1e-5, 1e-6, 1e-7, 1e-8, 1e-9, 1e-10):
    fp = M.eval(w + h*dw, W + h*dW, grad=False)["error_1"]; fm = M.eval(w - h*dw, W - h*dW, grad=False)["error_1"]
    print(f"  h {h:.0e}: e1(+) {fp:.15f} e1(-) {fm:.15f} fd {(fp-fm)/(2*h):.6e} analytic {an:.6e}")
