"""v28 (read-only): identity census of the 11-Toffoli ladder instances in a dqi .kmb, actual operand ids.
argv: <dir with kmb_layout.py> <dqi.kmb> <out.npz>
"""
import collections, mmap, struct, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse
NAME = {0x00: "NEG", 0x01: "POP_COND", 0x10: "X", 0x11: "Z", 0x12: "R", 0x20: "CZ", 0x21: "CX",
        0x22: "SWAP", 0x30: "CCZ", 0x31: "CCX", 0x40: "BIT_INVERT", 0x41: "BIT_STORE1",
        0x42: "BIT_STORE0", 0x50: "HMR"}
def nm(op): return "PUSH_COND" if op == 0x81 else NAME.get(op & 0x7F, f"op0x{op:02x}") + ("|c" if op & 0x80 else "")

f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
NQ = hdr["nq"]; NE = sum(1 for n_, _ in regs if n_.startswith("E")); NBE = NE * 12
off = 104; owner = {}
for name, count in regs:
    flag, ln = struct.unpack_from("<2Q", m, off)
    name_len, cnt = struct.unpack_from("<2I", m, off + 16)
    vals = np.frombuffer(m, dtype=np.uint32, count=cnt, offset=off + 24 + name_len)
    if name.startswith("S"):
        for i, v in enumerate(vals): owner[int(v) & 0x7FFFFFFF] = (name, i)
    off += 16 + ln
def qn(q): return f"{owner[q][0]}[{owner[q][1]}]" if q in owner else f"anc{q}"
def bn(b): return f"E{b//12}[{b%12}]" if b < NBE else f"scratch[{b}]"

ops = np.frombuffer(m, dtype=np.uint8, count=secs[1][1], offset=secs[1][0]); N = len(ops)
ST = {i: np.frombuffer(m, dtype=np.uint32, count=secs[i][1] // 4, offset=secs[i][0]) for i in (2,3,4,5,6,7,8,9)}
cls = ops & 0x70
T = np.flatnonzero(cls == 0x30).astype(np.int64); TOT = len(T)
A0, A1 = int(T[0]), int(T[-1])

base = dict.fromkeys((2, 5, 7, 8, 9), 0); depth0 = 0
for a in range(0, A0, 8_000_000):
    b = min(a + 8_000_000, A0); c = ops[a:b]; cl = c & 0x70
    base[2] += int((cl == 0x30).sum()); base[5] += int((cl == 0x20).sum())
    base[7] += int(((cl == 0x10) | (cl == 0x50)).sum())
    base[8] += int(((cl == 0x40) | (cl == 0x50)).sum())
    base[9] += int((c & 0x80).astype(bool).sum())
    depth0 += int((c == 0x81).sum()) - int((c == 0x01).sum())
if depth0 != 0: raise SystemExit(f"nesting depth at the first Toffoli is {depth0}, expected 0")
W = ops[A0:A1 + 1]; WC = W & 0x70
cum = {2: np.cumsum(WC == 0x30, dtype=np.int64), 5: np.cumsum(WC == 0x20, dtype=np.int64),
       7: np.cumsum((WC == 0x10) | (WC == 0x50), dtype=np.int64),
       8: np.cumsum((WC == 0x40) | (WC == 0x50), dtype=np.int64),
       9: np.cumsum((W & 0x80).astype(bool), dtype=np.int64)}
dep = depth0 + np.cumsum((W == 0x81).astype(np.int64) - (W == 0x01).astype(np.int64))
print(f"region [{A0:,}, {A1:,}]; condition nesting depth: max {int(dep.max())}, at region start {depth0}")

# PUSH index -> (op, level, condition bit), grouped by level, for stack reconstruction
pidx = np.flatnonzero(W == 0x81).astype(np.int64)
plev = dep[pidx]
pbit = ST[9][base[9] + cum[9][pidx] - 1]
bylev = {}
for L in range(1, int(dep.max()) + 1):
    s = pidx[plev == L]
    bylev[L] = (s, pbit[plev == L])
print(f"PUSH ops in the region {len(pidx):,}; levels present {sorted(bylev)}")
def stack_at(p):                      # p is region-relative
    out = []
    for L in range(1, int(dep[p]) + 1):
        s, bb = bylev[L]
        j = np.searchsorted(s, p, "right") - 1
        if j < 0: raise SystemExit(f"no PUSH at level {L} before region op {p}")
        out.append(int(bb[j]))
    return out

cut = np.flatnonzero(np.diff(T) > 100)
st = np.concatenate([[0], cut + 1]); en = np.concatenate([cut, [TOT - 1]])
sz = en - st + 1
sel = np.flatnonzero(sz == 11)
print(f"clusters with exactly 11 Toffolis: {len(sel):,}")

shapes = collections.Counter()
for i in sel.tolist():
    a, b = int(T[st[i]]), int(T[en[i]]) + 1
    shapes[bytes(ops[a:b])] += 1
CANON = shapes.most_common(1)[0][0]
print(f"distinct opcode strings among the 11-Toffoli clusters: {len(shapes)}")
for s_, n_ in shapes.most_common(6):
    print(f"   {n_:>6,} x {len(s_)} ops: " + " ".join(nm(x) for x in s_[:8]) + (" ..." if len(s_) > 8 else ""))
print(f"canonical ladder = the {shapes[CANON]:,} instances of the {len(CANON)}-op string; "
      f"{len(sel)-shapes[CANON]} other 11-Toffoli clusters are excluded below")

rows = []
for i in sel.tolist():
    a, b = int(T[st[i]]), int(T[en[i]]) + 1
    ra = a - A0
    seg = ops[a:b]
    if bytes(seg) != CANON: continue
    o2 = base[2] + (int(cum[2][ra - 1]) if ra else 0)
    o7 = base[7] + (int(cum[7][ra - 1]) if ra else 0)
    ctrl, inter, zq, targ = [], [], [], None
    for opb in seg.tolist():
        c = opb & 0x70
        if c == 0x30:
            q0 = int(ST[2][o2]) & 0x7FFFFFFF; q1 = int(ST[3][o2]) & 0x7FFFFFFF; q2 = int(ST[4][o2]) & 0x7FFFFFFF
            o2 += 1
            if not inter and targ is None:
                ctrl += [q0, q1]                       # first CCX: two fresh controls
            else:
                if q0 != inter[-1]:
                    raise SystemExit(f"ladder at {a}: carry q{q0} is not the previous intermediate q{inter[-1]}")
                ctrl.append(q1)                        # later rungs: carry + one fresh control
            if (opb & 0x7F) == 0x31: inter.append(q2)
            else: targ = q2
        elif c in (0x10, 0x50):
            zq.append(int(ST[7][o7]) & 0x7FFFFFFF); o7 += 1
    if len(ctrl) != 12 or len(inter) != 10 or len(zq) != 21 or targ is None:
        raise SystemExit(f"instance at {a}: {len(ctrl)} controls, {len(inter)} inter, {len(zq)} Z, target {targ}")
    if len(set(ctrl)) != 12: raise SystemExit(f"instance at {a}: controls repeat {ctrl}")
    if len(set(inter)) != 10: raise SystemExit(f"instance at {a}: intermediates repeat {inter}")
    rows.append((a, b, tuple(ctrl), targ, tuple(inter), tuple(zq), tuple(stack_at(ra))))
print(f"canonical instances parsed: {len(rows):,}")

print("\n=== item 1: per-instance record (first 3 of %d) ===" % len(rows))
for a, b, cs, tg, inter, zq, stk in rows[:3]:
    print(f"  ops [{a:,}, {b-1:,}]")
    print(f"    12 controls in order: {[qn(q) for q in cs]}")
    print(f"    CCZ target: {qn(tg)}")
    print(f"    10 intermediates: {[qn(q) for q in inter]}")
    print(f"    21 Z qubits: {[qn(q) for q in zq]}")
    print(f"    condition stack: {[bn(x) for x in stk]}")

print("\n=== item 5: instances by number of active conditions ===")
cc = collections.Counter(len(r[6]) for r in rows)
for k in sorted(cc): print(f"  {k} condition(s): {cc[k]:,} instances")

print("\n=== item 2: distinct (control tuple, CCZ target) pairs ===")
pairs = collections.Counter((r[2], r[3]) for r in rows)
print(f"  instances {len(rows):,}; distinct pairs {len(pairs):,}")
print(f"  distinct control tuples {len({r[2] for r in rows}):,}; distinct CCZ targets {len({r[3] for r in rows}):,}")
print(f"  pairs occurring once: {sum(1 for v in pairs.values() if v == 1):,}")
print(f"\n  {'#':>3} {'count':>6}  control register(s) -> CCZ target")
for i, ((cs, tg), n) in enumerate(pairs.most_common(20)):
    if all(q in owner for q in cs) and len({owner[q][0] for q in cs}) == 1:
        bits = [owner[q][1] for q in cs]
        tidy = f"{owner[cs[0]][0]}[{bits[0]}..{bits[-1]}]"
    else:
        tidy = ",".join(qn(q) for q in cs)
    print(f"  {i:>3} {n:>6}  {tidy} -> {qn(tg)}")

np.savez(sys.argv[3],
         span=np.array([(r[0], r[1]) for r in rows], dtype=np.int64),
         ctrl=np.array([r[2] for r in rows], dtype=np.int32),
         targ=np.array([r[3] for r in rows], dtype=np.int32),
         inter=np.array([r[4] for r in rows], dtype=np.int32),
         zq=np.array([r[5] for r in rows], dtype=np.int32),
         stack0=np.array([r[6][0] for r in rows], dtype=np.int64))
print(f"\nsaved {sys.argv[3]}")

print("\n=== intermediates: are the same 10 ancillas reused? ===")
iset = collections.Counter(r[4] for r in rows)
print(f"  distinct intermediate tuples: {len(iset)}")
for t, n in iset.most_common(5): print(f"    {n:>6,} x {[qn(q) for q in t]}")
print(f"  distinct ancillas used as intermediates anywhere: {len({q for r in rows for q in r[4]})}")

print("\n=== item 3: writes to the 13 qubits between consecutive instances of the same pair ===")
WR = {0x31: (4,), 0x21: (6,), 0x22: (5, 6), 0x10: (7,), 0x12: (7,), 0x50: (7,)}
top5 = [k for k, _ in pairs.most_common(5)]
qset = sorted({q for cs, tg in top5 for q in (list(cs) + [tg])})
print(f"  top 5 pairs cover {len(qset)} distinct qubits")
qsel = np.zeros(NQ, dtype=bool); qsel[qset] = True
hits = collections.defaultdict(list)
p2 = p5 = p7 = 0
for a in range(0, N, 8_000_000):
    b = min(a + 8_000_000, N); c = ops[a:b]; cl = c & 0x70
    n2 = int((cl == 0x30).sum()); n5 = int((cl == 0x20).sum()); n7 = int(((cl == 0x10) | (cl == 0x50)).sum())
    for base_op, sid, pbase, nn, mask in ((0x31, 4, p2, n2, (c & 0x7F) == 0x31),
                                          (0x21, 6, p5, n5, (c & 0x7F) == 0x21),
                                          (0x22, 5, p5, n5, (c & 0x7F) == 0x22),
                                          (0x22, 6, p5, n5, (c & 0x7F) == 0x22),
                                          (0x10, 7, p7, n7, (c & 0x7F) == 0x10),
                                          (0x12, 7, p7, n7, (c & 0x7F) == 0x12),
                                          (0x50, 7, p7, n7, (c & 0x7F) == 0x50)):
        grp = {4: (cl == 0x30), 6: (cl == 0x20), 5: (cl == 0x20), 7: ((cl == 0x10) | (cl == 0x50))}[sid]
        sub = mask[grp]
        if not sub.any(): continue
        q = (ST[sid][pbase:pbase + int(grp.sum())][sub] & 0x7FFFFFFF)
        k = qsel[q]
        if not k.any(): continue
        pos = a + np.flatnonzero(grp)[sub][k].astype(np.int64)
        for qq, pp in zip(q[k].tolist(), pos.tolist()): hits[qq].append((pp, base_op))
    p2 += n2; p5 += n5; p7 += n7
for q in hits: hits[q].sort()
tot_w = sum(len(v) for v in hits.values())
print(f"  write-ops landing on those qubits anywhere in the file: {tot_w:,}")
by_pair = {}
for rank, key in enumerate(top5):
    cs, tg = key
    thirteen = list(cs) + [tg]
    inst = sorted((r[0], r[1]) for r in rows if (r[2], r[3]) == key)
    gaps, zero = [], 0
    for (a1, b1), (a2, b2) in zip(inst, inst[1:]):
        cnt = collections.Counter()
        for q in thirteen:
            arr = hits.get(q, [])
            lo = np.searchsorted([x[0] for x in arr], b1)
            hi = np.searchsorted([x[0] for x in arr], a2)
            for pp, oc in arr[lo:hi]: cnt[nm(oc)] += 1
        gaps.append((b1, a2, sum(cnt.values()), dict(cnt)))
        if sum(cnt.values()) == 0: zero += 1
    by_pair[key] = gaps
    lbl = (f"{owner[cs[0]][0]}[0..11]" if all(q in owner for q in cs) and len({owner[q][0] for q in cs}) == 1
           else ",".join(qn(q) for q in cs))
    agg = collections.Counter()
    for _, _, _, d in gaps: agg.update(d)
    print(f"\n  pair {rank}: {lbl} -> {qn(tg)}; {len(inst):,} instances, {len(gaps):,} gaps")
    print(f"    gaps with ZERO writes to any of the 13 qubits: {zero:,} of {len(gaps):,}")
    print(f"    total writes across all gaps: {sum(agg.values()):,}  " + (", ".join(f"{k}x{v:,}" for k, v in agg.most_common()) or "none"))
    ws = [g[2] for g in gaps]
    print(f"    writes per gap: min {min(ws):,} median {int(np.median(ws)):,} max {max(ws):,}")
    print("    first 8 gaps (ops between, writes):")
    for b1, a2, n_, d in gaps[:8]:
        print(f"      [{b1:,} -> {a2:,}] {a2-b1:>9,} ops apart, {n_:>6,} writes " + (", ".join(f"{k}x{v}" for k, v in sorted(d.items())) or ""))

print("\n=== item 4: condition bits used by these instances ===")
allb = sorted({x for r in rows for x in r[6]})
print(f"  distinct condition bit ids across all instances: {len(allb):,}")
print(f"  of which E bits: {sum(1 for x in allb if x < NBE):,}; scratch bits: {sum(1 for x in allb if x >= NBE):,}")
if allb:
    print(f"  id range {allb[0]:,}..{allb[-1]:,}; sample {[bn(x) for x in allb[:6]]}")
bsel = np.zeros(hdr["nbits"], dtype=bool); bsel[allb] = True
wc = np.zeros(hdr["nbits"], dtype=np.int64); firstw = np.full(hdr["nbits"], N, dtype=np.int64)
p8 = 0
for a in range(0, N, 8_000_000):
    b = min(a + 8_000_000, N); c = ops[a:b]; cl = c & 0x70
    mk = (cl == 0x40) | (cl == 0x50); n8 = int(mk.sum())
    bb = ST[8][p8:p8 + n8]
    k = bsel[bb]
    if k.any():
        pos = a + np.flatnonzero(mk).astype(np.int64)
        bk = bb[k].astype(np.int64); pk = pos[k]
        wc += np.bincount(bk, minlength=hdr["nbits"])
        np.minimum.at(firstw, bk, pk)
    p8 += n8
if p8 != len(ST[8]): raise SystemExit(f"stream 8 drift {p8}/{len(ST[8])}")
w = wc[allb]
print(f"  writes per condition bit: min {w.min():,} median {np.median(w):,.0f} mean {w.mean():,.1f} max {w.max():,}")
print(f"  bits written exactly once: {int((w == 1).sum()):,} of {len(allb):,}; never written: {int((w == 0).sum()):,}")
firstuse = {}
for r in rows:
    for x in r[6]: firstuse[x] = min(firstuse.get(x, N), r[0])
bad = [x for x in allb if firstw[x] > firstuse[x]]
print(f"  bits whose first write is AFTER their first use here: {len(bad):,}")
