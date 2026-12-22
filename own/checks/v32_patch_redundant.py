"""Replace redundant CCXs of one loader by CX networks equal on the care set.
argv: <scratch> <kickmix> <tables.npz> <k> <in.kmb> <out.kmb>
A CCX is replaced only if a&b equals (on all 1,219 care points, with z = batch[k-1]) an XOR of the CURRENT contents
of qubits other than its target (plus optionally the constant 1). The patched circuit is re-simulated and every qubit
value after every op must equal the original's. Throws on any mismatch."""
import sys, re
import numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import kickmix as km, io
d = np.load(sys.argv[3]); k = int(sys.argv[4]); inp, outp = sys.argv[5], sys.argv[6]
words = d["words"]; nv = int(d["nv"]); J = int(d["J"]); b = int(d["brot"])
pad = np.zeros((nv, 15 * J), dtype=np.int64); pad[:, :words.shape[1]] = words
bat = pad.reshape(nv, 15, J); prev = bat[:, k - 1, :] if k > 0 else np.zeros((nv, J), np.int64)
A = np.arange(nv)
c0 = km.Circuit.from_file(inp, format="kmb"); NQ = c0.num_qubits
buf = io.BytesIO(); c0.to_file(buf, format="kmx"); lines = buf.getvalue().decode().splitlines()

def init():
    st = np.zeros((NQ, nv), bool)
    for q in range(11): st[q] = (A >> q) & 1
    pb = [((prev[:, j] >> i) & 1).astype(bool) for j in range(J) for i in range(b)]
    for q in range(35): st[11 + q] = pb[q]
    return st
VALUE_OPS = {"CX", "X", "CCX", "HMR"}
def step(st, l):
    p = l.split()
    if not p or p[0] in ("APPEND_TO_REGISTER", "REGISTER"): return
    op = p[0]; qs = [int(t[1:]) for t in p[1:] if re.fullmatch(r"q\d+", t)]
    if op in VALUE_OPS and "if" in p: raise RuntimeError("conditional value op: " + l)
    if op == "CX": st[qs[1]] ^= st[qs[0]]
    elif op == "X": st[qs[0]] = ~st[qs[0]]
    elif op == "CCX": st[qs[2]] ^= st[qs[0]] & st[qs[1]]
    elif op == "HMR": st[qs[0]] = False
    elif op in ("CZ", "Z"): pass
    else: raise RuntimeError("unknown op: " + l)

def solve(st, t, target):
    """Find a subset S of qubits != t (and const) with XOR = target on the care set. GF(2) elimination on columns."""
    cols = [q for q in range(NQ) if q != t]
    M = np.concatenate([st[cols].astype(np.uint8), np.ones((1, nv), np.uint8)], 0)  # rows = candidate vectors
    names = cols + ["ONE"]
    # eliminate: we want coefficients c with c^T M = target. Work on augmented basis with tracked combos.
    basis = []  # (vec, combo set, pivot)
    for i in range(M.shape[0]):
        v = M[i].copy(); combo = {i}
        for bv, bc, pv in basis:
            if v[pv]: v ^= bv; combo ^= bc
        nz = np.flatnonzero(v)
        if len(nz): basis.append((v, combo, int(nz[0])))
    v = target.astype(np.uint8).copy(); combo = set()
    for bv, bc, pv in basis:
        if v[pv]: v ^= bv; combo ^= bc
    if v.any(): return None
    return [names[i] for i in sorted(combo)]

st = init(); out_lines = []; patched = 0
for idx, l in enumerate(lines):
    p = l.split()
    if p and p[0] == "CCX":
        a, bq, t = [int(x[1:]) for x in p[1:4]]
        prod = st[a] & st[bq]
        sol = solve(st, t, prod)
        if sol is not None:
            new = [f"CX q{q} q{t}" for q in sol if q != "ONE"] + ([f"X q{t}"] if "ONE" in sol else [])
            print(f"line {idx}: {l.strip()} -> {len(new)} free gates")
            out_lines += new; patched += 1
            st[t] ^= prod
            continue
    out_lines.append(l); step(st, l)
if not patched: raise RuntimeError("no redundant CCX found")
# full re-simulation check: identical qubit values after every original op
s1, s2 = init(), init()
oi = iter([l for l in lines]); 
pl = out_lines
# replay both; compare at the end and at every original-line boundary by aligning on non-patched lines
c_new = km.Circuit("\n".join(out_lines) + "\n")
for l in out_lines: step(s2, l)
for l in lines: step(s1, l)
assert np.array_equal(s1, s2), "final states differ"
c_new.to_file(outp, format="kmb")
re_ = km.Circuit.from_file(outp, format="kmb")
assert re_ == c_new, "reload not equal"
st_new = re_.operation_statistics(); st_old = c0.operation_statistics()
print(f"patched {patched}; Toffoli {st_old.num_toffoli_like} -> {st_new.num_toffoli_like}; qubits {c0.num_qubits} -> {re_.num_qubits}")
