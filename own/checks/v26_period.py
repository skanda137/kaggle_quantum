"""v26 item 2 (read-only): is the dqi op stream a repeat of one block?
Probe windows of the opcode byte stream are searched for verbatim recurrences; the gap spectrum
between recurrences gives the loop period. argv: <dir with kmb_layout.py> <dqi.kmb>"""
import collections, mmap, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse

f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
o, L = secs[1]
blob = m[o:o + L]            # one copy of the opcode stream as bytes
N = len(blob)
ops = np.frombuffer(blob, dtype=np.uint8)
print(f"opcode stream {N:,} bytes")

for W in (64, 256, 1024):
    print(f"\n--- probe width {W} ops ---")
    for frac in (0.10, 0.30, 0.50, 0.70, 0.90):
        a = int(N * frac)
        pat = blob[a:a + W]
        hits, i = [], 0
        while True:
            j = blob.find(pat, i)
            if j < 0: break
            hits.append(j); i = j + 1
            if len(hits) > 20000: break
        g = np.diff(np.array(hits, dtype=np.int64)) if len(hits) > 1 else np.array([], dtype=np.int64)
        gc = collections.Counter(g.tolist())
        top = ", ".join(f"{v:,}x{n}" for v, n in gc.most_common(4)) if len(g) else "-"
        print(f"  at op {a:>12,}: {len(hits):>6,} occurrence(s)"
              + (f"; gaps median {np.median(g):,.0f} mean {g.mean():,.0f}; top gaps {top}" if len(g) else ""))

print("\n--- rare opcodes as loop anchors (count, count/4095) ---")
h = collections.Counter(ops.tolist())
for op in sorted(h):
    if h[op] <= 400000:
        idx = np.flatnonzero(ops == op)
        g = np.diff(idx.astype(np.int64))
        print(f"  0x{op:02x}: {h[op]:>9,}  /4095 = {h[op]/4095:>8.3f}  gap median {np.median(g):>12,.0f} "
              f"distinct gaps {len(set(g.tolist())):>7,}" if len(g) else f"  0x{op:02x}: {h[op]}")

print("\n--- self-similarity at candidate periods (fraction of ops equal to ops shifted by p) ---")
S = 4_000_000
seg = ops[20_000_000:20_000_000 + S]
for p in (4095, 4096, 12, 70, 2016, 32246, 32247):
    if p >= S: continue
    eq = float((seg[:-p] == seg[p:]).mean())
    print(f"  period {p:>8,}: {100*eq:6.2f}% equal")
