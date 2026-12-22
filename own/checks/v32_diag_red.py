"""Which CCX is redundant (span of base + all earlier AND outputs), which earlier ANDs its combination needs,
and whether those are still held at that time; also free ancillas at that time. argv: <scratch> <kickmix> <tables> <k> <kmb>"""
import sys, re, io
import numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import kickmix as km
d = np.load(sys.argv[3]); k = int(sys.argv[4])
words = d["words"]; nv = int(d["nv"]); J = int(d["J"]); b = int(d["brot"])
pad = np.zeros((nv, 15 * J), dtype=np.int64); pad[:, :words.shape[1]] = words
bat = pad.reshape(nv, 15, J); prev = bat[:, k - 1, :]
A = np.arange(nv)
c0 = km.Circuit.from_file(sys.argv[5], format="kmb"); NQ = c0.num_qubits
buf = io.BytesIO(); c0.to_file(buf, format="kmx"); lines = buf.getvalue().decode().splitlines()
st = np.zeros((NQ, nv), bool)
for q in range(11): st[q] = (A >> q) & 1
pb = [((prev[:, j] >> i) & 1).astype(bool) for j in range(J) for i in range(b)]
for q in range(35): st[11 + q] = pb[q]
base = [np.ones(nv, bool)] + [st[q].copy() for q in range(46)]
vecs = list(base); labels = ["base"] * len(base)   # history
prods = []; held_at = []
def in_span(vs, t):
    M = np.array(vs, dtype=np.uint8); basis = []
    for i, v in enumerate(M):
        v = v.copy(); combo = {i}
        for bv, bc, pv in basis:
            if v[pv]: v ^= bv; combo ^= bc
        nz = np.flatnonzero(v)
        if len(nz): basis.append((v, combo, int(nz[0])))
    v = t.astype(np.uint8).copy(); combo = set()
    for bv, bc, pv in basis:
        if v[pv]: v ^= bv; combo ^= bc
    return None if v.any() else combo
j = 0
for idx, l in enumerate(lines):
    p = l.split()
    if not p or p[0] in ("APPEND_TO_REGISTER", "REGISTER"): continue
    op = p[0]; qs = [int(t[1:]) for t in p[1:] if re.fullmatch(r"q\d+", t)]
    if op == "CX": st[qs[1]] ^= st[qs[0]]
    elif op == "X": st[qs[0]] = ~st[qs[0]]
    elif op == "HMR": st[qs[0]] = False
    elif op == "CCX":
        a, bb, t = qs; pr = st[a] & st[bb]
        combo = in_span(vecs, pr)
        if combo is not None:
            need = sorted(labels[i] for i in combo if labels[i] != "base")
            free = sum(1 for q in range(46, NQ) if not st[q].any() and q != t)
            print(f"AND #{j} (line {idx}: {l.strip()}) redundant; needs earlier ANDs {need}; zero ancillas now (excluding target): {free}")
        vecs.append(pr); labels.append(j); st[t] ^= pr; j += 1
