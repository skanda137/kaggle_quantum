"""v18 (read-only): static Toffoli-like (3-qubit op) profile of a dqi kmb along the op sequence.
argv: <dir with kmb_layout.py> <dqi.kmb> <n_windows>
Per window: 3-qubit ops, 2-qubit ops, HMR, and the qubit range touched by 3-qubit ops (from streams 2-4)."""
import mmap, sys
import numpy as np
sys.path.insert(0, sys.argv[1]); import kmb_layout
f = open(sys.argv[2], "rb"); mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = kmb_layout.parse(mm)
ops = np.frombuffer(mm, np.uint8, secs[1][1], secs[1][0])
kind = ops & 0x70
three = kind == 0x30
print("registers", regs[:10], "... total", len(regs)); print("ops", len(ops), "3q", int(three.sum()), "header 3q", hdr["stats"][1])
s = [np.frombuffer(mm, np.uint32, secs[i][1] // 4, secs[i][0]) & 0x7fffffff for i in (2, 3, 4)]
assert len(s[0]) == three.sum()
idx3 = np.cumsum(three) - three          # index into 3q streams
N = int(sys.argv[3]); edges = np.linspace(0, len(ops), N + 1).astype(np.int64)
print(f"{'window':>6} {'op range':>23} {'3q':>7} {'share%':>6} {'2q':>9} {'hmr':>8}  3q-qubit min..max  distinct")
tot3 = int(three.sum())
for w in range(N):
    a, b = edges[w], edges[w + 1]
    t = three[a:b]; n3 = int(t.sum())
    k = kind[a:b]
    rng = "-"
    if n3:
        i0 = int(idx3[a:b][t][0]); i1 = i0 + n3
        q = np.concatenate([x[i0:i1] for x in s])
        rng = f"{q.min():>4}..{q.max():<4} {len(np.unique(q)):>5}"
    print(f"{w:>6} {a:>11}-{b:<11} {n3:>7} {100*n3/tot3:>6.2f} {int((k==0x20).sum()):>9} {int((k==0x50).sum()):>8}  {rng}")
