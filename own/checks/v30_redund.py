"""Per loader: rank of [const, address bits, old words, all AND outputs] over the care set; redundant ANDs = count - (rank gain).
Also: duplicate control functions among ANDs (same truth table up to complement). argv: <scratch> <tables.npz> <kmx>..."""
import sys, re
import numpy as np
sys.path.insert(0, sys.argv[1])
from gf2 import pack, Basis
d = np.load(sys.argv[2]); words = d["words"]; nv = int(d["nv"]); J = int(d["J"]); b = int(d["brot"])
pad = np.zeros((nv, 15 * J), dtype=np.int64); pad[:, :words.shape[1]] = words
bat = pad.reshape(nv, 15, J); A = np.arange(nv)
bits = lambda tab: [((tab[:, j] >> i) & 1).astype(bool) for j in range(J) for i in range(b)]
for path in sys.argv[3:]:
    k = int(re.search(r"angle_k_(\d+)", path).group(1))
    prev = bat[:, k - 1, :] if k > 0 else np.zeros((nv, J), np.int64)
    st = {q: ((A >> q) & 1).astype(bool) for q in range(11)}
    pb = bits(prev)
    for q in range(35): st[11 + q] = pb[q].copy()
    for q in range(46, 128): st[q] = np.zeros(nv, bool)
    prods, ctl = [], []
    for p in open(path):
        p = p.split()
        if not p: continue
        op = p[0]; qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
        if op == "CX": st[qs[1]] = st[qs[1]] ^ st[qs[0]]
        elif op == "X": st[qs[0]] = ~st[qs[0]]
        elif op == "CCX":
            a, bb, t = qs; pr = st[a] & st[bb]; prods.append(pr); ctl.append((st[a].copy(), st[bb].copy())); st[t] = st[t] ^ pr
        elif op == "HMR":
            pass
    base = [np.ones(nv, bool)] + [((A >> q) & 1).astype(bool) for q in range(11)] + pb
    Bb = Basis(pack(np.stack(base, 1)).shape[1])
    for v in pack(np.stack(base, 1)): Bb.add(v)
    r0 = Bb.dim; gains = 0
    for v in pack(np.stack(prods, 1)): gains += Bb.add(v)
    # duplicate control functions (up to complement) across different ANDs
    seen = {}; dup = 0
    for j, (u, v) in enumerate(ctl):
        for f in (u, v):
            key = min(f.tobytes(), (~f).tobytes())
            if key in seen and seen[key] != j: dup += 1
            seen.setdefault(key, j)
    print(f"loader {k:>2}: ANDs {len(prods)}, base rank {r0}, independent AND outputs {gains}, redundant {len(prods) - gains}, shared control functions {dup}")
