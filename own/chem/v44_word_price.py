"""v44 lead A step 2: price single angle-word changes at the C = 44 refit. For every two-body row (rho, b) and every
word j, the exact change of error_2^2 when word j moves by +-1 (weights fixed), and the best combination within one
row restricted to one loader batch (5 columns) by greedy accumulation. Uses
  ||R + Delta||^2 - ||R||^2 = 2 <R, Delta> + ||Delta||^2,  Delta = a d^T + d a^T + s d d^T
with d = vec(u'u'^T - uu^T), a = sum_c w_c x_c, s = sum_c w_c^2 (X_c for the row's rho).
argv: <verifiers> <kickmix> <submission.npz> <c44.npz> <out.txt>"""
import sys, time
import numpy as np
sys.path.insert(0, "/mnt/c/Users/HP/kaggle_quantum/own/checks")
from v34_chem_model import Model
M = Model(*sys.argv[1:4]); z = np.load(sys.argv[4]); out = open(sys.argv[5], "w")
w = z["w"]; R, B, C = w.shape; N = M.N; T = M.T
DM = M.DM
words = M.words.copy(); edges = M.edges
def vecs(wd): 
    u = DM.reconstruct_u_vectors(wd / 64.0, edges); return u / np.linalg.norm(u, axis=1, keepdims=True)
U_all = vecs(words); u = U_all[N:].reshape(R, B, N)
X = np.einsum("rbp,rbq,rbc->rcpq", u, u, w).reshape(R, C, N * N)
Xa = X.reshape(-1, N * N)
R2x = (Xa @ Xa.T) @ Xa - Xa @ T                                # R2 x_i, R2 = Xa^T Xa - T
e2sq = float(np.sum((Xa.T @ Xa - T) ** 2)); print(f"e2 at C=44 refit {np.sqrt(e2sq):.9f}", file=out, flush=True)
R2xr = R2x.reshape(R, C, N * N)
need = e2sq - 0.02 ** 2
print(f"e2^2 to remove for 20 mHa: {need*1e6:.3f} mHa^2", file=out, flush=True)
res = []
t0 = time.time()
for r in range(R):
    for b in range(B):
        row = N + r * B + b
        wc = w[r, b]                                            # (C,)
        a = wc @ X[r]; s = float(wc @ wc); R2a = wc @ R2xr[r]
        uu = np.outer(u[r, b], u[r, b]).ravel()
        cands = []
        for j in range(N - 1):
            for dlt in (-1, 1):
                wd = words[row].copy(); wd[j] = (wd[j] + dlt) % 128
                v = DM.reconstruct_u_vectors(wd[None] / 64.0, edges)[0]; v /= np.linalg.norm(v)
                d = np.outer(v, v).ravel() - uu
                Xd = Xa @ d; dTd = float(d @ (T @ d)) if False else None
                Td = T @ d
                dR2d = float(Xd @ Xd - d @ Td)
                ad = float(a @ d); dd = float(d @ d)
                inner = 2 * float(R2a @ d) + s * dR2d
                nrm = 2 * float(a @ a) * dd + 2 * ad * ad + s * s * dd * dd + 4 * s * ad * dd
                cands.append((2 * inner + nrm, j, dlt))
        cands.sort()
        best = cands[0]
        res.append((best[0], r, b, best[1], best[2]))
        if b == 0: print(f"rho {r} row {row}: best single change {best[0]*1e6:.4f} mHa^2  ({time.time()-t0:.0f}s)", file=out, flush=True)
res.sort()
print("best 30 single-word changes (d e2^2 in mHa^2, rho, b, word, step):", file=out)
for x in res[:30]: print(f"  {x[0]*1e6:.4f} {x[1]} {x[2]} {x[3]} {x[4]:+d}", file=out)
print(f"sum of the best change of each row over the 30 best rows: {sum(x[0] for x in res[:30])*1e6:.3f} mHa^2 (need -{need*1e6:.3f})", file=out)
