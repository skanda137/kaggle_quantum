"""v27 items 1, 2, 4 (read-only): normalized Toffoli-cluster census of a dqi .kmb.
argv: <dir with kmb_layout.py> <dqi.kmb>
Clusters = runs of Toffoli-class ops split at gaps > 100 ops, each extended to [first, last] Toffoli.
Normalization renames qubits and classical bits by first appearance inside the cluster, so two
instances hash alike iff they are the same gate sequence on the same operand pattern.
"""
import collections, hashlib, mmap, struct, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse

NAME = {0x01: "POP_COND", 0x81: "PUSH_COND", 0x80: "PUSH_COND", 0x10: "X", 0x11: "Z", 0x12: "R", 0x20: "CZ", 0x21: "CX", 0x22: "SWAP",
        0x30: "CCZ", 0x31: "CCX", 0x40: "BIT_INVERT", 0x41: "BIT_STORE1", 0x42: "BIT_STORE0", 0x50: "HMR"}
def nm(op): return (NAME[op] if op in (0x80, 0x81) else NAME.get(op & 0x7F, f"op0x{op:02x}") + ("|c" if op & 0x80 else ""))

f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
NQ = hdr["nq"]; NE = sum(1 for n_, _ in regs if n_.startswith("E")); NBE = NE * 12
off = 104; sq = set()
for name, count in regs:
    flag, ln = struct.unpack_from("<2Q", m, off)
    name_len, cnt = struct.unpack_from("<2I", m, off + 16)
    vals = np.frombuffer(m, dtype=np.uint32, count=cnt, offset=off + 24 + name_len)
    if name.startswith("S"): sq.update((int(v) & 0x7FFFFFFF) for v in vals)
    off += 16 + ln
ANC = sorted(set(range(NQ)) - sq)
anc_set = set(ANC)
print(f"qubits {NQ}: S-named {len(sq)}, ancillas {len(ANC)}; E bits 0..{NBE-1} of {hdr['nbits']:,}")

ops = np.frombuffer(m, dtype=np.uint8, count=secs[1][1], offset=secs[1][0]); N = len(ops)
ST = {i: np.frombuffer(m, dtype=np.uint32, count=secs[i][1] // 4, offset=secs[i][0]) for i in (2,3,4,5,6,7,8,9)}
cls = ops & 0x70
T = np.flatnonzero(cls == 0x30).astype(np.int64)
TOT, MEAN = len(T), 316094.0400292969
A0, A1 = int(T[0]), int(T[-1])

# stream offsets at A0, by chunked scan of ops[0:A0]
base = dict.fromkeys((2, 5, 7, 8, 9), 0)
depth0 = 0
for a in range(0, A0, 8_000_000):
    b = min(a + 8_000_000, A0); c = ops[a:b]; cl = c & 0x70
    base[2] += int((cl == 0x30).sum()); base[5] += int((cl == 0x20).sum())
    base[7] += int(((cl == 0x10) | (cl == 0x50)).sum())
    base[8] += int(((cl == 0x40) | (cl == 0x50)).sum())
    base[9] += int((c & 0x80).astype(bool).sum())
    depth0 += int((c == 0x81).sum()) - int((c == 0x01).sum())
print(f"stream offsets at the first Toffoli (op {A0:,}): {base}; condition nesting depth there {depth0}")

W = ops[A0:A1 + 1]; WC = W & 0x70
cum = {2: np.cumsum(WC == 0x30, dtype=np.int64), 5: np.cumsum(WC == 0x20, dtype=np.int64),
       7: np.cumsum((WC == 0x10) | (WC == 0x50), dtype=np.int64),
       8: np.cumsum((WC == 0x40) | (WC == 0x50), dtype=np.int64),
       9: np.cumsum((W & 0x80).astype(bool), dtype=np.int64)}
depth = depth0 + np.cumsum((W == 0x81).astype(np.int64) - (W == 0x01).astype(np.int64))
SIG = {0x30: ((2, 3, 4), None), 0x20: ((5, 6), None), 0x10: ((7,), None), 0x50: ((7,), 8), 0x40: ((), 8)}
KEY = {0x30: 2, 0x20: 5, 0x10: 7, 0x50: 7, 0x40: 8}

cut = np.flatnonzero(np.diff(T) > 100)
st = np.concatenate([[0], cut + 1]); en = np.concatenate([cut, [TOT - 1]])
print(f"clusters {len(st):,}; Toffolis {TOT:,}; mean per shot {MEAN:,.2f} (ratio {MEAN/TOT:.6f})")

shapes = collections.defaultdict(lambda: [0, 0, 0, 0])   # count, toffolis, ops, gated toffolis
first_inst = {}
for i in range(len(st)):
    a, b = int(T[st[i]]), int(T[en[i]]) + 1
    ra, rb = a - A0, b - A0
    o8 = base[8] + (int(cum[8][ra - 1]) if ra else 0)
    o9 = base[9] + (int(cum[9][ra - 1]) if ra else 0)
    o3 = {k: base[k] + (int(cum[k][ra - 1]) if ra else 0) for k in (2, 5, 7)}
    seg = W[ra:rb]
    qmap, bmap, out = {}, {}, bytearray()
    for j, opb in enumerate(seg.tolist()):
        c = opb & 0x70
        out.append(opb)
        if c in SIG:
            qs, bs = SIG[c]
            for sid in qs:
                v = int(ST[sid][o3[KEY[c]] + 0]) & 0x7FFFFFFF if False else int(ST[sid][o3[KEY[c]]]) & 0x7FFFFFFF
                out += qmap.setdefault(v, len(qmap)).to_bytes(2, "little")
            if bs is not None:
                v = int(ST[8][o8]); out += bmap.setdefault(v, len(bmap)).to_bytes(3, "little")
                o8 += 1
            if c in (0x30, 0x20, 0x10, 0x50): o3[KEY[c]] += 1
        if opb & 0x80:
            v = int(ST[9][o9]); out += bmap.setdefault(v, len(bmap)).to_bytes(3, "little"); o9 += 1
    h = hashlib.blake2b(bytes(out), digest_size=16).digest()
    s = shapes[h]
    nt = int(en[i] - st[i] + 1)
    s[0] += 1; s[1] += nt; s[2] += rb - ra
    s[3] += int((depth[np.arange(ra, rb)][ (seg & 0x70) == 0x30 ] > 0).sum())
    if h not in first_inst: first_inst[h] = (a, b)
print(f"distinct normalized shapes: {len(shapes):,}")

print("\n=== item 1: top 15 shapes by total static Toffoli share ===")
print(f"{'#':>3} {'instances':>10} {'Toff/inst':>10} {'ops/inst':>10} {'Toffolis':>10} {'share':>8} {'gated':>8}")
order = sorted(shapes.items(), key=lambda kv: -kv[1][1])
cumsh = 0
for i, (h, (cn, nt, no, gd)) in enumerate(order[:15]):
    cumsh += nt
    print(f"{i:>3} {cn:>10,} {nt//cn:>10} {no//cn:>10} {nt:>10,} {100*nt/TOT:>7.2f}% {gd:>8,}")
print(f"top 15 cover {cumsh:,} of {TOT:,} Toffolis ({100*cumsh/TOT:.2f}%)")
gd_all = sum(v[3] for v in shapes.values())
print(f"Toffolis inside a conditional region (nesting depth > 0): {gd_all:,} of {TOT:,} ({100*gd_all/TOT:.2f}%)")
print(f"static {TOT:,} - mean {MEAN:,.2f} = {TOT-MEAN:,.2f} Toffolis never executed on an average shot")
print(f"shapes needed to cover 50% / 90% of Toffolis: ", end="")
c2 = 0
for k, lim in ((0.5, 0), (0.9, 0)):
    pass
acc, n50, n90 = 0, None, None
for i, (h, v) in enumerate(order):
    acc += v[1]
    if n50 is None and acc >= 0.5 * TOT: n50 = i + 1
    if n90 is None and acc >= 0.9 * TOT: n90 = i + 1
print(f"{n50:,} / {n90:,}")

print("\n=== item 2: the top 3 shapes in detail ===")
for rank, (h, (cn, nt, no, gd)) in enumerate(order[:3]):
    a, b = first_inst[h]
    seg = ops[a:b]
    print(f"\n--- shape {rank}: {cn:,} instances x {nt//cn} Toffolis in {no//cn} ops = {nt:,} ({100*nt/TOT:.2f}%) ---")
    print(f"  first instance at ops [{a:,}, {b-1:,}]; condition nesting depth at entry {int(depth[a-A0])}")
    print("  gates: " + ", ".join(f"{k}x{v}" for k, v in collections.Counter(nm(x) for x in seg.tolist()).most_common()))
    ra = a - A0
    o8 = base[8] + (int(cum[8][ra - 1]) if ra else 0); o9 = base[9] + (int(cum[9][ra - 1]) if ra else 0)
    o3 = {k: base[k] + (int(cum[k][ra - 1]) if ra else 0) for k in (2, 5, 7)}
    ctrl_q, targ_q, rbits, wbits = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    lines = []
    for opb in seg.tolist():
        c = opb & 0x70; parts = [nm(opb)]
        def qcls(v): return "S" if v in sq else ("anc" if v in anc_set else "?")
        def bcls(v): return "E" if v < NBE else "scratch"
        if c == 0x30:
            qs = [int(ST[s][o3[2]]) & 0x7FFFFFFF for s in (2, 3, 4)]; o3[2] += 1
            ctrl_q[qcls(qs[0])] += 1; ctrl_q[qcls(qs[1])] += 1; targ_q[qcls(qs[2])] += 1
            parts.append(f"q{qs[0]}({qcls(qs[0])}),q{qs[1]}({qcls(qs[1])}) -> q{qs[2]}({qcls(qs[2])})")
        elif c == 0x20:
            qs = [int(ST[s][o3[5]]) & 0x7FFFFFFF for s in (5, 6)]; o3[5] += 1
            ctrl_q[qcls(qs[0])] += 1; targ_q[qcls(qs[1])] += 1
            parts.append(f"q{qs[0]}({qcls(qs[0])}) -> q{qs[1]}({qcls(qs[1])})")
        elif c in (0x10, 0x50):
            q = int(ST[7][o3[7]]) & 0x7FFFFFFF; o3[7] += 1
            targ_q[qcls(q)] += 1; parts.append(f"q{q}({qcls(q)})")
        if c in (0x40, 0x50):
            bv = int(ST[8][o8]); o8 += 1; wbits[bcls(bv)] += 1; parts.append(f"write b{bv}({bcls(bv)})")
        if opb & 0x80:
            bv = int(ST[9][o9]); o9 += 1; rbits[bcls(bv)] += 1; parts.append(f"if b{bv}({bcls(bv)})")
        lines.append(" ".join(parts))
    print("  qubits read as controls: " + (", ".join(f"{k}x{v}" for k, v in ctrl_q.most_common()) or "none"))
    print("  qubits written as targets: " + (", ".join(f"{k}x{v}" for k, v in targ_q.most_common()) or "none"))
    print("  classical bits read as conditions: " + (", ".join(f"{k}x{v}" for k, v in rbits.most_common()) or "none"))
    print("  classical bits written: " + (", ".join(f"{k}x{v}" for k, v in wbits.most_common()) or "none"))
    print("  instance listing:")
    for L in lines[:40]: print("    " + L)
    if len(lines) > 40: print(f"    ... {len(lines)-40} more ops")
