"""Final word contents as combos of output-AND atoms: matrix C (35 x P_out) structure. argv: <kmx>"""
import sys, collections
import numpy as np
lines = [l.split() for l in open(sys.argv[1]) if l.strip()]
state = {}
for q in range(11): state[q] = {("a", q)}
for q in range(11, 46): state[q] = {("w", q - 11)}
for q in range(46, 128): state[q] = set()
n = 0; kind = {}
for p in lines:
    op = p[0]
    qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
    if op == "CX": state[qs[1]] = state[qs[1]] ^ state[qs[0]]
    elif op == "CCX":
        a, b, t = qs; kind[n] = "O" if 11 <= t < 46 else "I"; state[t] = state[t] ^ {("g", n)}; n += 1
outs = [i for i in range(n) if kind[i] == "O"]; col = {g: j for j, g in enumerate(outs)}
C = np.zeros((35, len(outs)), dtype=np.uint8); other = collections.Counter()
for w in range(35):
    for k, v in state[11 + w]:
        if k == "g" and kind[v] == "O": C[w, col[v]] = 1
        else: other[k + (kind[v] if k == "g" else "")] += 1
# GF2 rank
M = C.copy(); r = 0
for c in range(M.shape[1]):
    piv = [i for i in range(r, 35) if M[i, c]]
    if not piv: continue
    M[[r, piv[0]]] = M[[piv[0], r]]
    for i in range(35):
        if i != r and M[i, c]: M[i] ^= M[r]
    r += 1
print("C shape", C.shape, "rank", r, "| row weights", sorted(C.sum(1).tolist()))
print("column weights (words per product):", sorted(collections.Counter(C.sum(0).tolist()).items()))
print("other atoms in final words (should be only the expected old-word identity):", dict(other))
print("ancillas clean at end:", all(not state[q] for q in range(46, 128)))
