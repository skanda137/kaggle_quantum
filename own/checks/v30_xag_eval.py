"""Classically evaluate a loader over all care addresses; report weights of AND control functions.
argv: <kmx> <tables.npz> <k>"""
import sys, collections
import numpy as np
lines = [l.split() for l in open(sys.argv[1]) if l.strip()]
d = np.load(sys.argv[2]); k = int(sys.argv[3]); words = d["words"]; nv = int(d["nv"]); J = int(d["J"]); b = int(d["brot"])
pad = np.zeros((nv, 15 * J), dtype=np.int64); pad[:, :words.shape[1]] = words
bat = pad.reshape(nv, 15, J)
prev = bat[:, k - 1, :] if k > 0 else np.zeros((nv, J), np.int64)
cur = bat[:, k, :]
A = np.arange(nv)
def regbits(tab, order):
    return [((tab[:, j] >> i) & 1).astype(bool) for j in range(J) for i in (range(b) if order == "lsb" else range(b - 1, -1, -1))]
st = {}
for q in range(11): st[q] = ((A >> q) & 1).astype(bool)
for order in ("lsb", "msb"):
    pb = regbits(prev, order)
    for q in range(35): st[11 + q] = pb[q].copy()
    for q in range(46, 128): st[q] = np.zeros(nv, bool)
    ctl = []
    for p in lines:
        op = p[0]
        qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
        if op == "CX": st[qs[1]] = st[qs[1]] ^ st[qs[0]]
        elif op == "X": st[qs[0]] = ~st[qs[0]]
        elif op == "CCX":
            a, bb, t = qs; ctl.append((st[a].copy(), st[bb].copy(), t)); st[t] = st[t] ^ (st[a] & st[bb])
    cb = regbits(cur, order)
    ok = all(np.array_equal(st[11 + q], cb[q]) for q in range(35))
    print(order, "final words == batch[k]:", ok)
    if ok: break
wt = lambda x: int(x.sum())
I = [(u, v) for u, v, t in ctl if t >= 46]; O = [(u, v) for u, v, t in ctl if t < 46]
for name, grp in (("intermediate", I), ("output", O)):
    ws = sorted((min(wt(u), wt(v)), max(wt(u), wt(v)), wt(u & v)) for u, v in grp)
    print(name, "min-weight control:", [x[0] for x in ws][:40], "...")
    print(name, "product weights:", sorted(x[2] for x in ws)[:40], "... max", max(x[2] for x in ws))
