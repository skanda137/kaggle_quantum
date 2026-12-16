"""v26 items 2/3/4 (read-only): the 74-op loop, and the clustering of the 318,924 Toffoli-class ops.
argv: <dir with kmb_layout.py> <dqi.kmb>"""
import collections, hashlib, mmap, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse

NAME = {0x00: "POP_COND", 0x01: "POP_COND", 0x10: "X", 0x11: "Z", 0x12: "R", 0x20: "CZ", 0x21: "CX",
        0x22: "SWAP", 0x30: "CCZ", 0x31: "CCX", 0x40: "BIT_INVERT", 0x41: "BIT_STORE1",
        0x42: "BIT_STORE0", 0x50: "HMR", 0x80: "PUSH_COND", 0x81: "PUSH_COND"}
def nm(op): return NAME.get(op, NAME.get(op & 0x7F, f"0x{op:02x}")) + ("|cond" if op & 0x80 and (op & 0x7f) not in (0x01,) else "")

f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
o, L = secs[1]; blob = m[o:o + L]
ops = np.frombuffer(blob, dtype=np.uint8); N = len(ops)
cls = ops & 0x70

print("=== the 74-op loop ===")
a0 = 39_613_742
per = blob[a0:a0 + 74]
lo = a0
while lo - 74 >= 0 and blob[lo - 74:lo] == per: lo -= 74
hi = a0
while hi + 148 <= N and blob[hi + 74:hi + 148] == per: hi += 74
hi += 74
print(f"  one maximal run containing op {a0:,}: [{lo:,}, {hi:,}) = {hi-lo:,} ops = {(hi-lo)//74:,} periods")
print("  one period's opcodes: " + " ".join(f"{b:02x}" for b in per))
print("  one period by gate: " + ", ".join(f"{k}x{v}" for k, v in collections.Counter(nm(b) for b in per).items()))
pc = collections.Counter(per)
print(f"  Toffoli-class ops in one period: {sum(v for k, v in pc.items() if (k & 0x70) == 0x30)}")
# how much of the file is covered by maximal runs of this period, found by scanning for the pattern
hits, i = [], 0
while True:
    j = blob.find(per, i)
    if j < 0: break
    hits.append(j); i = j + 74
H = np.array(hits, dtype=np.int64)
print(f"  non-overlapping occurrences of this exact 74-op period in the file: {len(H):,} "
      f"= {74*len(H):,} ops ({100*74*len(H)/N:.2f}% of the file)")

print("\n=== Toffoli-class op clustering ===")
T = np.flatnonzero(cls == 0x30).astype(np.int64)
print(f"  {len(T):,} Toffoli-class ops; opcodes " + ", ".join(f"{nm(k)}x{v:,}" for k, v in collections.Counter(ops[T].tolist()).items()))
g = np.diff(T)
print(f"  gaps between consecutive Toffolis: min {g.min():,} median {np.median(g):,.0f} mean {g.mean():,.0f} max {g.max():,}")
for thr in (100, 1000, 10_000, 100_000):
    cut = np.flatnonzero(g > thr)
    sizes = np.diff(np.concatenate([[-1], cut, [len(T) - 1]]))
    c = collections.Counter(sizes.tolist())
    print(f"  split at gap > {thr:>7,}: {len(sizes):>6,} clusters; sizes min {sizes.min()} median {np.median(sizes):.0f} "
          f"mean {sizes.mean():.1f} max {sizes.max():,}; top sizes " + ", ".join(f"{v}x{n}" for v, n in c.most_common(6)))
    for target in (51, 63, 315, 351):
        print(f"      clusters of exactly {target}: {c.get(target, 0)}")

print("\n=== where the Toffolis live, in 40 equal slices of the file ===")
b = np.bincount((T * 40 // N).astype(np.int64), minlength=40)
for i in range(40):
    print(f"  slice {i:>2} [{i*N//40:>12,}..): {b[i]:>8,} Toffolis  {'#'*int(60*b[i]/b.max())}")

print("\n=== item 3: one dense Toffoli block ===")
cut = np.flatnonzero(g > 10_000)
st = np.concatenate([[0], cut + 1]); en = np.concatenate([cut, [len(T) - 1]])
sz = en - st + 1
pick = int(np.argsort(sz)[len(sz) // 2])
a, bb = int(T[st[pick]]), int(T[en[pick]])
print(f"  median-sized cluster #{pick}: ops [{a:,}, {bb:,}], {bb-a+1:,} ops, {sz[pick]} Toffolis")
w = ops[a:bb + 1]
print("  gate histogram: " + ", ".join(f"{nm(k)}x{v:,}" for k, v in collections.Counter(w.tolist()).most_common()))
print(f"  classically conditioned ops in the block: {int((w & 0x80).astype(bool).sum()):,} of {len(w):,}")
# sub-clusters inside it
gi = np.diff(T[st[pick]:en[pick] + 1])
for t2 in (50, 200, 1000):
    c2 = np.flatnonzero(gi > t2); s2 = np.diff(np.concatenate([[-1], c2, [sz[pick] - 1]]))
    print(f"    sub-split at gap > {t2}: {len(s2)} sub-blocks, sizes " + ", ".join(map(str, s2.tolist()[:24])))
