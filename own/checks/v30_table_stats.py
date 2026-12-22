"""For each loader table: residual rank of its 35 targets modulo low-degree address features (+ old words).
argv: <scratch_dir> <tables.npz>"""
import sys, itertools
import numpy as np
sys.path.insert(0, sys.argv[1])
from gf2 import pack, Basis
d = np.load(sys.argv[2]); delta = d["delta"]; words = d["words"]; nv = int(d["nv"]); J = int(d["J"]); b = int(d["brot"])
K = delta.shape[1]
A = np.arange(nv)
abits = np.stack([(A >> i) & 1 for i in range(11)], axis=1).astype(bool)
pad = np.zeros((nv, K * J), dtype=np.int64); pad[:, :75] = words
batches = pad.reshape(nv, K, J)
def bits_of(tab):  # (nv, J) ints -> (nv, J*b) bool
    return np.stack([(tab[:, j] >> i) & 1 for j in range(J) for i in range(b)], axis=1).astype(bool)
def monomials(deg):
    cols = [np.ones(nv, bool)]
    for dd in range(1, deg + 1):
        for c in itertools.combinations(range(11), dd):
            cols.append(np.all(abits[:, list(c)], axis=1))
    return np.stack(cols, axis=1)
M = {dg: pack(monomials(dg)) for dg in (2, 3, 4, 5)}
print("care points", nv, "| monomial dims:", {dg: M[dg].shape[0] for dg in M})
print(" k | entropy/word (bits) | residual rank of 35 targets mod: deg2  deg3  deg4  deg5 | +old words deg3")
for k in range(K):
    T = pack(bits_of(delta[:, k, :]))
    ent = []
    for j in range(J):
        _, cnt = np.unique(batches[:, k, j], return_counts=True); p = cnt / cnt.sum(); ent.append(-(p * np.log2(p)).sum())
    res = []
    for dg in (2, 3, 4, 5):
        B = Basis(M[dg].shape[1])
        for v in M[dg]: B.add(v)
        base = B.dim
        for v in T: B.add(v)
        res.append(B.dim - base)
    B = Basis(M[3].shape[1])
    for v in M[3]: B.add(v)
    if k > 0:
        for v in pack(bits_of(batches[:, k - 1, :])): B.add(v)
    base = B.dim
    for v in T: B.add(v)
    print(f"{k:>2} | {np.mean(ent):>6.3f} (min {min(ent):.2f}) | {res[0]:>5} {res[1]:>5} {res[2]:>5} {res[3]:>5} | {B.dim - base:>5}")
