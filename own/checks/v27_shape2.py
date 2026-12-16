"""v27 items 1 (coarse) and 4 (read-only): opcode-only cluster census + the 74-op classical block.
argv: <dir with kmb_layout.py> <dqi.kmb>"""
import collections, hashlib, mmap, struct, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse
NAME = {0x01: "POP_COND", 0x81: "PUSH_COND", 0x80: "PUSH_COND", 0x10: "X", 0x11: "Z", 0x12: "R", 0x20: "CZ", 0x21: "CX", 0x22: "SWAP",
        0x30: "CCZ", 0x31: "CCX", 0x40: "BIT_INVERT", 0x41: "BIT_STORE1", 0x42: "BIT_STORE0", 0x50: "HMR"}
def nm(op): return (NAME[op] if op in (0x80, 0x81) else NAME.get(op & 0x7F, f"op0x{op:02x}") + ("|c" if op & 0x80 else ""))

f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
NE = sum(1 for n_, _ in regs if n_.startswith("E")); NBE = NE * 12
ops = np.frombuffer(m, dtype=np.uint8, count=secs[1][1], offset=secs[1][0]); N = len(ops)
blob = m[secs[1][0]:secs[1][0] + secs[1][1]]
T = np.flatnonzero((ops & 0x70) == 0x30).astype(np.int64); TOT = len(T)
cut = np.flatnonzero(np.diff(T) > 100); st = np.concatenate([[0], cut + 1]); en = np.concatenate([cut, [TOT - 1]])

sh = collections.defaultdict(lambda: [0, 0, 0]); fi = {}
for i in range(len(st)):
    a, b = int(T[st[i]]), int(T[en[i]]) + 1
    key = bytes(blob[a:b]) if b - a <= 64 else hashlib.blake2b(bytes(blob[a:b]), digest_size=16).digest()
    v = sh[key]; v[0] += 1; v[1] += int(en[i] - st[i] + 1); v[2] += b - a
    if key not in fi: fi[key] = (a, b)
print(f"clusters {len(st):,}; Toffolis {TOT:,}; distinct opcode-only shapes {len(sh):,}")
print("\n=== top 20 shapes by total static Toffoli share (opcode sequence only, operands ignored) ===")
print(f"{'#':>3} {'instances':>10} {'Toff/inst':>10} {'ops/inst':>9} {'Toffolis':>10} {'share':>8}  gate sequence")
order = sorted(sh.items(), key=lambda kv: -kv[1][1]); acc = 0
for i, (k, (cn, nt, no)) in enumerate(order[:20]):
    acc += nt
    a, b = fi[k]; seg = ops[a:b].tolist()
    g = ", ".join(f"{x}x{y}" for x, y in collections.Counter(nm(z) for z in seg).most_common(5))
    print(f"{i:>3} {cn:>10,} {nt//cn:>10} {no//cn:>9} {nt:>10,} {100*nt/TOT:>7.2f}%  {g}")
print(f"top 20 cover {acc:,} of {TOT:,} ({100*acc/TOT:.2f}%)")
a2, n50, n90 = 0, None, None
for i, (k, v) in enumerate(order):
    a2 += v[1]
    if n50 is None and a2 >= 0.5 * TOT: n50 = i + 1
    if n90 is None and a2 >= 0.9 * TOT: n90 = i + 1
print(f"shapes needed for 50% / 90% of Toffolis: {n50:,} / {n90:,}")

print("\n=== Toffolis grouped by cluster Toffoli count ===")
sz = en - st + 1
bysz = collections.Counter()
for s in sz.tolist(): bysz[s] += s
print(f"{'Toff/cluster':>13} {'clusters':>10} {'Toffolis':>10} {'share':>8}")
for s, tf in sorted(bysz.items(), key=lambda kv: -kv[1])[:12]:
    print(f"{s:>13,} {int((sz==s).sum()):>10,} {tf:>10,} {100*tf/TOT:>7.2f}%")

print("\n=== item 4: the repeated 74-op classical block ===")
a0 = 39_613_742; per = blob[a0:a0 + 74]
hits, i = [], 0
while True:
    j = blob.find(per, i)
    if j < 0: break
    hits.append(j); i = j + 74
print(f"  non-overlapping occurrences {len(hits):,} = {74*len(hits):,} ops ({100*74*len(hits)/N:.2f}% of the file)")
# operand streams for one instance
base8 = base9 = 0
for a in range(0, a0, 8_000_000):
    b = min(a + 8_000_000, a0); c = ops[a:b]; cl = c & 0x70
    base8 += int(((cl == 0x40) | (cl == 0x50)).sum()); base9 += int((c & 0x80).astype(bool).sum())
S8 = np.frombuffer(m, dtype=np.uint32, count=secs[8][1] // 4, offset=secs[8][0])
S9 = np.frombuffer(m, dtype=np.uint32, count=secs[9][1] // 4, offset=secs[9][0])
def bc(v): return f"E{v//12}[{v%12}]" if v < NBE else f"scratch[{v}]"
o8, o9, rd, wr = base8, base9, collections.Counter(), collections.Counter()
print("   idx  opcode            operands")
for j, opb in enumerate(per):
    parts = []
    if (opb & 0x70) in (0x40, 0x50):
        v = int(S8[o8]); o8 += 1; wr[("E" if v < NBE else "scratch")] += 1; parts.append(f"write {bc(v)}")
    if opb & 0x80:
        v = int(S9[o9]); o9 += 1; rd[("E" if v < NBE else "scratch")] += 1; parts.append(f"if {bc(v)}")
    print(f"  {j:>4}  {nm(opb):<16}  {' '.join(parts)}")
print("  bits read as conditions: " + ", ".join(f"{k}x{v}" for k, v in rd.most_common()))
print("  bits written: " + ", ".join(f"{k}x{v}" for k, v in wr.most_common()))
print(f"  quantum gates in the block: {sum(1 for x in per if (x & 0x70) in (0x10,0x20,0x30))}")
