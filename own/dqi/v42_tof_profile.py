"""v42: Toffoli layout of a DQI .kmb (read-only). Splits the Toffoli-class ops into blocks at gaps > G ops and prints
each block: start op, ops, static Toffolis, conditional Toffolis. argv: <dqi.kmb> <sha256> <gap> <out.txt>"""
import sys, hashlib, mmap, numpy as np
sys.path.insert(0, "/mnt/c/Users/HP/kaggle_quantum/own/dqi")
from kmb_layout import parse
path, sha, gap, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
h = hashlib.sha256()
with open(path, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 24), b""): h.update(chunk)
if h.hexdigest() != sha: raise SystemExit(f"sha mismatch {h.hexdigest()}")
f = open(path, "rb"); buf = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(buf)
o, n = secs[1]
ops = np.frombuffer(buf, dtype=np.uint8, count=n, offset=o)
t = np.flatnonzero((ops & 0x70) == 0x30)
cond = (ops[t] & 0x80) != 0
cut = np.flatnonzero(np.diff(t) > gap) + 1
starts = np.r_[0, cut]; ends = np.r_[cut, len(t)]
with open(out, "w") as g:
    g.write(f"# nops {n} toffoli-class {len(t)} conditional {cond.sum()} first {t[0]} last {t[-1]} gap {gap} blocks {len(starts)}\n")
    for i, (a, b) in enumerate(zip(starts, ends)):
        g.write(f"{i} {t[a]} {t[b-1]-t[a]+1} {b-a} {cond[a:b].sum()}\n")
print(open(out).readline().strip())
