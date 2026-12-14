"""Op-level diff of two dqi .kmb files (read-only mmap). argv: <dir with kmb_layout.py> <a.kmb> <b.kmb>
Prints header/register equality, section lengths, and for the opcode section the common prefix/suffix and the
differing window. Inside the window each op is decoded to (opcode, operands) from the operand streams and the
two windows are compared as multisets: equal multisets = reordering only; otherwise the added/removed ops."""
import collections, mmap, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse

def load(p):
    f = open(p, "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    hdr, regs, secs = parse(m)
    arr = {sid: np.frombuffer(m, dtype=np.uint8 if sid == 1 else np.uint32, count=ln if sid == 1 else ln // 4, offset=o)
           for sid, (o, ln) in secs.items() if sid in (1, 2, 3, 4, 5, 6, 7, 8, 9)}
    return m, hdr, regs, secs, arr

ma, ha, ra, sa, A = load(sys.argv[2]); mb, hb, rb, sb, B = load(sys.argv[3])
print("header equal:", {k: ha[k] == hb[k] for k in ha})
print("registers equal:", ra == rb)
for sid in sorted(set(sa) | set(sb)):
    la, lb = sa.get(sid, (0, 0))[1], sb.get(sid, (0, 0))[1]
    same = la == lb and ma[sa[sid][0]:sa[sid][0] + la] == mb[sb[sid][0]:sb[sid][0] + lb]
    print(f"section {sid:>2}: len a {la:>12,} b {lb:>12,} diff {lb - la:>+8,} identical {same}")

def masks(op):
    cls = op & 0x70
    return {"q3": cls == 0x30, "q2": cls == 0x20, "q1": (cls == 0x10) | (cls == 0x50),
            "bit": (cls == 0x40) | (cls == 0x50), "cond": (op & 0x80) != 0}

oa, ob = A[1], B[1]
n = min(len(oa), len(ob))
neq = np.flatnonzero(oa[:n] != ob[:n])
pre = int(neq[0]) if len(neq) else n
k = 0
CH = 1 << 20
while k < n - pre:  # common suffix, chunked
    m_ = min(CH, n - pre - k)
    x = oa[len(oa) - k - m_: len(oa) - k][::-1]; y = ob[len(ob) - k - m_: len(ob) - k][::-1]
    d = np.flatnonzero(x != y)
    if len(d): k += int(d[0]); break
    k += m_
suf = k
wa, wb = (pre, len(oa) - suf), (pre, len(ob) - suf)
print(f"ops a {len(oa):,} b {len(ob):,}; common prefix {pre:,}; common suffix {suf:,}")
print(f"differing window: a ops [{wa[0]:,}, {wa[1]:,}) n={wa[1]-wa[0]:,}; b ops [{wb[0]:,}, {wb[1]:,}) n={wb[1]-wb[0]:,}")
print(f"first differing op index {pre:,}; last differing op index a {wa[1]-1:,} b {wb[1]-1:,}")

def decode(op, S, lo, hi):
    out = []
    M = masks(op)
    start = {kk: int(np.count_nonzero(v[:lo])) for kk, v in M.items()}
    cur = dict(start)
    for i in range(lo, hi):
        o = int(op[i]); cls = o & 0x70; t = [hex(o)]
        if cls == 0x30: j = cur["q3"]; t += [int(S[2][j]), int(S[3][j]), int(S[4][j])]; cur["q3"] += 1
        if cls == 0x20: j = cur["q2"]; t += [int(S[5][j]), int(S[6][j])]; cur["q2"] += 1
        if cls in (0x10, 0x50): j = cur["q1"]; t += [int(S[7][j])]; cur["q1"] += 1
        if cls in (0x40, 0x50): j = cur["bit"]; t += ["b%d" % int(S[8][j])]; cur["bit"] += 1
        if o & 0x80: j = cur["cond"]; t += ["c%d" % int(S[9][j])]; cur["cond"] += 1
        out.append(tuple(t))
    return out

if wa[1] - wa[0] > 3_000_000 or wb[1] - wb[0] > 3_000_000:
    print("window too large to decode op by op; opcode histograms only")
    ha_ = collections.Counter(oa[wa[0]:wa[1]].tolist()); hb_ = collections.Counter(ob[wb[0]:wb[1]].tolist())
    for c in sorted(set(ha_) | set(hb_)): print(f"  opcode {c:#04x}: a {ha_[c]:,} b {hb_[c]:,} diff {hb_[c]-ha_[c]:+,}")
    # greedy resync on the opcode sequence: after a mismatch, find the nearest point where the next G opcodes agree
    G, L = 64, 4000
    i, j, hunks = wa[0], wb[0], []
    while i < wa[1] and j < wb[1]:
        m_ = min(CH, wa[1] - i, wb[1] - j)
        d = np.flatnonzero(oa[i:i + m_] != ob[j:j + m_])
        if not len(d): i += m_; j += m_; continue
        i += int(d[0]); j += int(d[0])
        key = {}
        for e in range(L):
            key.setdefault(ob[j + e: j + e + G].tobytes(), e)
        best = None
        for dd in range(L):
            e = key.get(oa[i + dd: i + dd + G].tobytes())
            if e is not None and (best is None or dd + e < sum(best)): best = (dd, e)
            if best is not None and dd > sum(best): break
        if best is None: raise SystemExit(f"no resync within {L} ops at a {i} b {j}")
        hunks.append((i, best[0], j, best[1])); i += best[0]; j += best[1]
    print(f"hunks (greedy opcode resync, {G}-gram anchor): {len(hunks)}; ops removed {sum(h[1] for h in hunks):,}, ops added {sum(h[3] for h in hunks):,}")
    print(f"  first hunk at a op {hunks[0][0]:,}; last hunk at a op {hunks[-1][0]:,}")
    sizes = collections.Counter((h[1], h[3]) for h in hunks)
    print("  (removed, added) size counts:", dict(sizes.most_common(12)))
    rem = collections.Counter(); add = collections.Counter()
    for a0, na, b0, nb in hunks:
        rem.update(oa[a0:a0 + na].tolist()); add.update(ob[b0:b0 + nb].tolist())
    print("  removed opcodes:", {hex(k): v for k, v in sorted(rem.items())})
    print("  added opcodes:", {hex(k): v for k, v in sorted(add.items())})
    sys.exit(0)
da, db = decode(oa, A, *wa), decode(ob, B, *wb)
ca, cb = collections.Counter(da), collections.Counter(db)
print("window multisets equal (pure reordering):", ca == cb)
pos = sum(abs(x != y) for x, y in zip(da, db))
print(f"positions differing inside window (aligned): {pos:,}")
ha_ = collections.Counter(t[0] for t in da); hb_ = collections.Counter(t[0] for t in db)
for c in sorted(set(ha_) | set(hb_)): print(f"  opcode {c}: a {ha_[c]:,} b {hb_[c]:,} diff {hb_[c]-ha_[c]:+,}")
rem, add = ca - cb, cb - ca
print(f"ops only in a (removed): {sum(rem.values()):,}; only in b (added): {sum(add.values()):,}")
print("  removed by opcode:", dict(collections.Counter(t[0] for t in rem.elements())))
print("  added by opcode:", dict(collections.Counter(t[0] for t in add.elements())))
print("  sample removed:", list(rem.elements())[:8]); print("  sample added:", list(add.elements())[:8])
