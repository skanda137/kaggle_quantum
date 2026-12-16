"""v26 item 3 (read-only): the recurring Toffoli unit. argv: <dir with kmb_layout.py> <dqi.kmb>"""
import collections, mmap, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse
NAME = {0x01: "POP_COND", 0x10: "X", 0x11: "Z", 0x12: "R", 0x20: "CZ", 0x21: "CX", 0x22: "SWAP",
        0x30: "CCZ", 0x31: "CCX", 0x40: "BIT_INVERT", 0x41: "BIT_STORE1", 0x42: "BIT_STORE0", 0x50: "HMR"}
def nm(op): return NAME.get(op & 0x7F, f"0x{op:02x}") + ("|c" if (op & 0x80 and (op & 0x7f) != 0x01) else "")
f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
ops = np.frombuffer(m, dtype=np.uint8, count=secs[1][1], offset=secs[1][0]); N = len(ops)
T = np.flatnonzero((ops & 0x70) == 0x30).astype(np.int64)
g = np.diff(T)
cut = np.flatnonzero(g > 100)
st = np.concatenate([[0], cut + 1]); en = np.concatenate([cut, [len(T) - 1]]); sz = en - st + 1
c = collections.Counter(sz.tolist())
print("cluster size -> #clusters -> Toffolis -> % of all Toffolis (split at gap > 100)")
tot = 0
for s, n in sorted(c.items(), key=lambda kv: -kv[0] * kv[1])[:14]:
    tot += s * n; print(f"  size {s:>5,} x {n:>6,} clusters = {s*n:>8,} Toffolis ({100*s*n/len(T):5.2f}%)")
print(f"  (listed covers {tot:,} of {len(T):,})")
print(f"\nfirst Toffoli at op {T[0]:,} ({100*T[0]/N:.2f}% into the file); last at {T[-1]:,}")
print(f"ops before the first Toffoli: {T[0]:,} ({100*T[0]/N:.2f}% of the file) with 0 Toffolis")

# one size-11 unit in full
i = int(np.flatnonzero(sz == 11)[len(np.flatnonzero(sz == 11)) // 2])
a, b = int(T[st[i]]), int(T[en[i]])
w = ops[a:b + 1]
print(f"\n=== a median size-11 unit: ops [{a:,}, {b:,}], {b-a+1} ops, 11 Toffolis ===")
print("  " + " ".join(nm(x) for x in w.tolist()))
print("  histogram: " + ", ".join(f"{k}x{v}" for k, v in collections.Counter(nm(x) for x in w.tolist()).most_common()))
# are the size-11 units identical as opcode strings?
blob = m[secs[1][0]:secs[1][0] + secs[1][1]]
idx11 = np.flatnonzero(sz == 11)
hs = collections.Counter()
for j in idx11[:4000]:
    hs[bytes(blob[int(T[st[j]]):int(T[en[j]]) + 1])] += 1
print(f"\n  size-11 units sampled {min(4000,len(idx11)):,}: {len(hs)} distinct opcode strings; "
      f"top shape occurs {hs.most_common(1)[0][1]:,}x, length {len(hs.most_common(1)[0][0])}")
# any window anywhere holding exactly 63 / 351 Toffolis tightly?
for k in (51, 63, 315, 351):
    if k >= len(T): continue
    w2 = T[k - 1:] - T[:len(T) - k + 1]
    print(f"  tightest window containing {k:>3} Toffolis: {int(w2.min()):,} ops "
          f"(count of such windows under 5,000 ops: {int((w2 < 5000).sum()):,})")
