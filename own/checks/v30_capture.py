"""Capture curve: after the j-th AND, how many target dims (delta bits) lie in span(base signals + products so far)?
argv: <scratch> <kmx> <tables.npz> <k>"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from gf2 import pack, Basis
lines = [l.split() for l in open(sys.argv[2]) if l.strip()]
d = np.load(sys.argv[3]); k = int(sys.argv[4]); words = d["words"]; nv = int(d["nv"]); J = int(d["J"]); b = int(d["brot"])
pad = np.zeros((nv, 15 * J), dtype=np.int64); pad[:, :words.shape[1]] = words
bat = pad.reshape(nv, 15, J)
prev = bat[:, k - 1, :] if k > 0 else np.zeros((nv, J), np.int64); cur = bat[:, k, :]
A = np.arange(nv)
bits = lambda tab: [((tab[:, j] >> i) & 1).astype(bool) for j in range(J) for i in range(b)]
st = {q: ((A >> q) & 1).astype(bool) for q in range(11)}
pb = bits(prev)
for q in range(35): st[11 + q] = pb[q].copy()
for q in range(46, 128): st[q] = np.zeros(nv, bool)
prods = []; kinds = []
for p in lines:
    op = p[0]; qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
    if op == "CX": st[qs[1]] = st[qs[1]] ^ st[qs[0]]
    elif op == "X": st[qs[0]] = ~st[qs[0]]
    elif op == "CCX":
        a, bb, t = qs; pr = st[a] & st[bb]; prods.append(pr); kinds.append("O" if t < 46 else "I"); st[t] = st[t] ^ pr
base = [np.ones(nv, bool)] + [((A >> q) & 1).astype(bool) for q in range(11)] + pb
targets = [x ^ y for x, y in zip(bits(cur), pb)]
P = pack(np.stack(base, 1)); Pp = pack(np.stack(prods, 1)); Tt = pack(np.stack(targets, 1))
W = P.shape[1]
B = Basis(W)
for v in P: B.add(v)
# captured dims = dim(B) + dim(T) - dim(B + T)
def captured(B):
    C = Basis(W); C.rows = [r.copy() for r in B.rows]; C.piv = list(B.piv)
    before = C.dim
    for v in Tt: C.add(v)
    return 35 - (C.dim - before)
print("targets: rank", Basis(W).dim if False else "", "captured by base:", captured(B))
out = []
for j, v in enumerate(Pp):
    B.add(v)
    if j % 5 == 4 or j == len(Pp) - 1 or kinds[j] != kinds[j - 1]:
        out.append(f"{j+1}{kinds[j]}:{captured(B)}")
print(" ".join(out))
