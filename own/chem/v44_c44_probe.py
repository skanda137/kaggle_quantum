"""v44 lead A step 1: least error_2 at C = 44 with the current angle words. Drops one copy per rho (by a rule) and
minimises error_2 over the remaining lowercase weights w (L-BFGS; error_2 does not depend on W). Uses the verifier's
own load_inputs and, at the end, its evaluate_dfthc_angle_words for the reported number.
argv: <verifiers> <kickmix> <submission.npz> <rule: norm|contrib> <iters> <out.npz>"""
import sys, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, "/mnt/c/Users/HP/kaggle_quantum/own/checks")
from v34_chem_model import Model
M = Model(*sys.argv[1:4]); rule, iters, out = sys.argv[4], int(sys.argv[5]), sys.argv[6]
R, B, C, N = M.R, M.B, M.C, M.N
u = M.u; T = M.T
w0 = M.inp.w.copy(); W0 = M.inp.W.copy()
U2 = np.einsum("rbp,rbq->rbpq", u, u).reshape(R, B, N * N)        # u u^T per vector, flattened

def e2_and_grad(w):
    Xa = np.einsum("rbk,rbc->rck", U2, w).reshape(-1, N * N)       # (R*C', N^2)
    TX = Xa @ T                                                    # T symmetric
    G = Xa @ Xa.T
    e2sq = float(np.sum(T * T) - 2 * np.sum(TX * Xa) + np.sum(G * G)) if False else None
    R2x = (G @ Xa) - TX                                            # R2 x_i
    e2 = float(np.linalg.norm(Xa.T @ Xa - T))
    gX = (2.0 / e2) * R2x.reshape(R, -1, N * N)
    g = np.einsum("rck,rbk->rbc", gX, U2)
    return e2, g

base = M.eval(w0, W0, grad=False)
print("C=45 start:", {k: base[k] for k in ("error_1", "error_2", "Lambda", "E_gap", "lambda_eff")}, flush=True)
e2s, _ = e2_and_grad(w0); print(f"own e2 at start {e2s:.12g}", flush=True)

import os
ck = out + ".ckpt.npz"
X = M.X(w0).reshape(R, C, -1)
if os.path.exists(ck):
    drop = np.load(ck)["drop"]; print("resuming from", ck, flush=True)
elif rule == "norm":
    drop = np.argmin(np.linalg.norm(X, axis=2), axis=1)
else:   # contrib: copy whose removal raises e2 least (one at a time, no refit), per rho
    drop = []
    for r in range(R):
        best = None
        for c in range(C):
            w1 = w0.copy(); w1[r, :, c] = 0
            e, _ = e2_and_grad(w1)
            if best is None or e < best[0]: best = (e, c)
        drop.append(best[1]); print(f"rho {r}: drop c={best[1]} e2(no refit) {best[0]:.6f}", flush=True)
    drop = np.array(drop)
keep = np.array([[c for c in range(C) if c != drop[r]] for r in range(R)])
w = np.stack([w0[r][:, keep[r]] for r in range(R)])                # (R,B,C-1)
Wk = np.stack([W0[r][keep[r]] for r in range(R)])
if os.path.exists(ck): w = np.load(ck)["w"]
else: np.savez(ck + ".tmp.npz", w=w, drop=drop); os.replace(ck + ".tmp.npz", ck)
e, _ = e2_and_grad(w); print(f"C=44 start e2 {e:.6f}", flush=True)
t0 = time.time(); calls = [0]
def f(x):
    e, g = e2_and_grad(x.reshape(w.shape)); calls[0] += 1
    if calls[0] % 50 == 0:
        print(f"  call {calls[0]} e2 {e:.9f} {time.time()-t0:.0f}s", flush=True)
        np.savez(ck + ".tmp.npz", w=x.reshape(w.shape), drop=drop); os.replace(ck + ".tmp.npz", ck)
    return e, g.ravel()
res = minimize(f, w.ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=iters, maxcor=30, gtol=1e-12, ftol=1e-15))
w = res.x.reshape(w.shape)
e, _ = e2_and_grad(w)
print(f"C=44 refit e2 {e:.9f} after {res.nit} iterations ({res.message})", flush=True)
r = M.DM.evaluate_dfthc_angle_words(M.words, w, Wk, M.inp.S, M.inp.beta_1, M.inp.ref, brot=M.brot,
                                    tree_edges=M.edges, energy_upper=M.inp.energy_upper)
print("verifier metrics at C=44 (W carried, not refit):", r, flush=True)
np.savez(out, w=w, W=Wk, drop=drop)
