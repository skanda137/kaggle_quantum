"""Check v34_chem_model against the unmodified verifier and finite differences. argv: <verifiers> <kickmix> <npz>"""
import sys, time
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from v34_chem_model import Model
t0 = time.time(); M = Model(*sys.argv[1:4]); print(f"load {time.time()-t0:.1f}s")
w, W = M.inp.w.copy(), M.inp.W.copy()
t0 = time.time(); o = M.eval(w, W); print(f"eval {time.time()-t0:.1f}s")
r = M.reference(w, W)
for k in ("error_1", "error_2", "Lambda", "E_gap", "lambda_eff"): print(f"  {k:10s} model {o[k]:.15g}  verifier {r[k]:.15g}  diff {o[k]-r[k]:.2e}")
print(f"  zeros in w: {(w == 0).sum()} of {w.size}; zeros in wB: {((W + w.sum(1)) == 0).sum()}")
rng = np.random.default_rng(0)
for name in ("e1", "e2", "Lambda", "gap", "leff"):
    key = {"e1": ("g_e1", "error_1"), "e2": ("g_e2", "error_2"), "Lambda": ("g_Lambda", "Lambda"), "gap": ("g_gap", "E_gap"), "leff": ("g_leff", "lambda_eff")}[name]
    gw, gW = o[key[0]]
    dw = rng.standard_normal(w.shape) * (w != 0); dW = rng.standard_normal(W.shape)
    h = 1e-7 / np.sqrt((dw ** 2).sum() + (dW ** 2).sum())
    fp = M.eval(w + h * dw, W + h * dW, grad=False)[key[1]]; fm = M.eval(w - h * dw, W - h * dW, grad=False)[key[1]]
    fd = (fp - fm) / (2 * h); an = (gw * dw).sum() + (gW * dW).sum()
    print(f"  grad {name:6s} analytic {an:.8e}  fd {fd:.8e}  rel {abs(an-fd)/max(abs(fd),1e-30):.1e}")
