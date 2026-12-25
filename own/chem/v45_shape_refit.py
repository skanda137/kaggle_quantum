"""v45: least error_2 of chemistry shape neighbours at the current angle words, by our own L-BFGS on w.
Shapes: B = 127 - k (drop the k least damaging vectors per rho, ranked by error_2 with the vector's weights zeroed and no
refit; nested), C = 45 or 46 (46 adds one copy per rho, started at 1e-3 times a random sign pattern), brot 7 or 6
(6: every word re-rounded to the nearest even 7-bit word, i.e. the nearest 6-bit word). Checkpoints every 50 calls.
argv: <verifiers> <kickmix> <submission.npz> <rank.npz> <k> <C> <brot> <iters> <out prefix>"""
import sys, os, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, "/mnt/c/Users/HP/kaggle_quantum/own/checks")
from v34_chem_model import Model
M = Model(*sys.argv[1:4]); rankf = sys.argv[4]; k, Ct, brot, iters, pre = int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]), sys.argv[9]
R, B, C, N = M.R, M.B, M.C, M.N
DM = M.DM; T = M.T
words = M.words.copy()
if brot == 6:
    words = (np.round(words / 2.0).astype(np.int64) * 2) % 128          # nearest 6-bit word, kept on the 7-bit scale
u_all = DM.reconstruct_u_vectors(words / 64.0, M.edges); u_all /= np.linalg.norm(u_all, axis=1, keepdims=True)
u = u_all[N:].reshape(R, B, N)
U2 = np.einsum("rbp,rbq->rbpq", u, u).reshape(R, B, N * N)
def e2g(w, U2s):
    Xa = np.einsum("rbk,rbc->rck", U2s, w).reshape(-1, N * N)
    TX = Xa @ T; G = Xa @ Xa.T
    e2 = float(np.linalg.norm(Xa.T @ Xa - T))
    gX = (2.0 / e2) * ((G @ Xa) - TX).reshape(R, -1, N * N)
    return e2, np.einsum("rck,rbk->rbc", gX, U2s)
w0 = M.inp.w.copy()
# ranking of vectors by no-refit damage, computed once with the 7-bit words (shared by all runs)
if not os.path.exists(rankf):
    dmg = np.zeros((R, B))
    for r in range(R):
        for b in range(B):
            w1 = w0.copy(); w1[r, b, :] = 0; dmg[r, b] = e2g(w1, U2)[0]
        print(f"rank rho {r} done", flush=True)
    np.savez(rankf, dmg=dmg)
dmg = np.load(rankf)["dmg"]
keep = np.sort(np.argsort(dmg, axis=1)[:, k:], axis=1)                 # drop the k smallest-damage vectors per rho
U2s = np.stack([U2[r, keep[r]] for r in range(R)])
w = np.stack([w0[r, keep[r]] for r in range(R)])                        # (R, B-k, 45)
if Ct == 46:
    rng = np.random.default_rng(46)
    w = np.concatenate([w, 1e-3 * rng.choice([-1.0, 1.0], size=(R, B - k, 1))], axis=2)
ck = pre + ".ckpt.npz"
if os.path.exists(ck): w = np.load(ck)["w"]; print("resumed", flush=True)
e, _ = e2g(w, U2s); print(f"shape B={B-k} C={Ct} brot={brot}: start e2 {e:.9f}", flush=True)
t0 = time.time(); calls = [0]
def f(x):
    e, g = e2g(x.reshape(w.shape), U2s); calls[0] += 1
    if calls[0] % 50 == 0:
        print(f"  call {calls[0]} e2 {e:.9f} {time.time()-t0:.0f}s", flush=True)
        np.savez(ck + ".tmp.npz", w=x.reshape(w.shape)); os.replace(ck + ".tmp.npz", ck)
    return e, g.ravel()
res = minimize(f, w.ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=iters, maxcor=30, gtol=1e-12, ftol=1e-15))
w = res.x.reshape(w.shape); e, _ = e2g(w, U2s)
np.savez(ck + ".tmp.npz", w=w); os.replace(ck + ".tmp.npz", ck)
print(f"RESULT B={B-k} C={Ct} brot={brot}: e2 {e:.9f} after {res.nit} iterations ({res.message})", flush=True)
