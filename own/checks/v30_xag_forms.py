"""Rank structure of the AND control forms of a loader XAG. argv: <scratch_dir> <kmx>"""
import sys, collections
import numpy as np
sys.path.insert(0, sys.argv[1])
from gf2 import Basis
lines = [l.split() for l in open(sys.argv[2]) if l.strip()]
atoms = {}
def aid(name):
    if name not in atoms: atoms[name] = len(atoms)
    return atoms[name]
state = {}
for q in range(11): state[q] = {aid(f"a{q}")}
for q in range(11, 46): state[q] = {aid(f"w{q-11}")}
for q in range(46, 128): state[q] = set()
ands = []
for p in lines:
    op = p[0]
    if op in ("APPEND_TO_REGISTER", "REGISTER"): continue
    qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
    if op == "CX": state[qs[1]] = state[qs[1]] ^ state[qs[0]]
    elif op == "CCX":
        a, b, t = qs; nid = aid(f"g{len(ands)}"); ands.append((set(state[a]), set(state[b]), t))
        state[t] = state[t] ^ {nid}
NA = len(atoms); W = (NA + 63) // 64
def vec(s):
    v = np.zeros(W, dtype=np.uint64)
    for i in s: v[i // 64] |= np.uint64(1 << (63 - i % 64))
    return v
out = [x for x in ands if 11 <= x[2] < 46]; inter = [x for x in ands if x[2] >= 46]
for label, grp in (("intermediate", inter), ("output", out)):
    bu, bv, ball = Basis(W), Basis(W), Basis(W)
    for u, v, t in grp:
        bu.add(vec(u)); bv.add(vec(v)); ball.add(vec(u)); ball.add(vec(v))
    print(f"{label} products: {len(grp)}; rank of first-control forms {bu.dim}, second-control forms {bv.dim}, both {ball.dim}")
# per output word: how many products target it, and do targets of same word share a control?
byw = collections.defaultdict(list)
for u, v, t in out: byw[t].append((frozenset(u), frozenset(v)))
print("products per word target:", sorted(collections.Counter(len(x) for x in byw.values()).items()))
ctr = collections.Counter()
for u, v, t in out: ctr[frozenset(u)] += 1; ctr[frozenset(v)] += 1
print("most repeated single control form among output products:", ctr.most_common(3)[0][1] if ctr else None)
