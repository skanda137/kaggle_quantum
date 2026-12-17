"""v28 follow-up (read-only): writes to the 10 shared intermediate ancillas between consecutive
ladder instances in global order. argv: <dir with kmb_layout.py> <dqi.kmb> <v28_ladder.npz>"""
import collections, mmap, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse
NAME = {0x10: "X", 0x12: "R", 0x21: "CX", 0x22: "SWAP", 0x31: "CCX", 0x50: "HMR"}
f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
NQ = hdr["nq"]
ops = np.frombuffer(m, dtype=np.uint8, count=secs[1][1], offset=secs[1][0]); N = len(ops)
ST = {i: np.frombuffer(m, dtype=np.uint32, count=secs[i][1] // 4, offset=secs[i][0]) for i in (4,5,6,7)}
d = np.load(sys.argv[3]); span = d["span"]; inter = d["inter"]
anc = sorted(set(inter.ravel().tolist()))
print(f"shared intermediate ancillas ({len(anc)}): {anc}")
qsel = np.zeros(NQ, dtype=bool); qsel[anc] = True
cls = ops & 0x70
rec = collections.defaultdict(list)
p2 = p5 = p7 = 0
for a in range(0, N, 8_000_000):
    b = min(a + 8_000_000, N); c = ops[a:b]; cl = c & 0x70
    g30 = cl == 0x30; g20 = cl == 0x20; g17 = (cl == 0x10) | (cl == 0x50)
    n2, n5, n7 = int(g30.sum()), int(g20.sum()), int(g17.sum())
    for oc, sid, grp, pbase, nn in ((0x31, 4, g30, p2, n2), (0x21, 6, g20, p5, n5), (0x22, 5, g20, p5, n5),
                                    (0x22, 6, g20, p5, n5), (0x10, 7, g17, p7, n7),
                                    (0x12, 7, g17, p7, n7), (0x50, 7, g17, p7, n7)):
        sub = (c & 0x7F)[grp] == oc
        if not sub.any(): continue
        q = ST[sid][pbase:pbase + nn][sub] & 0x7FFFFFFF
        k = qsel[q]
        if not k.any(): continue
        pos = a + np.flatnonzero(grp)[sub][k].astype(np.int64)
        for pp in pos.tolist(): rec[oc].append(pp)
    p2 += n2; p5 += n5; p7 += n7
allw = np.sort(np.concatenate([np.array(v, dtype=np.int64) for v in rec.values()]))
print("write-ops in the whole file landing on those 10 ancillas, by opcode: "
      + ", ".join(f"{NAME[k]}x{len(v):,}" for k, v in sorted(rec.items())))
print(f"  total {len(allw):,}")
order = np.argsort(span[:, 0]); sp = span[order]
gaps = [(int(sp[i, 1]), int(sp[i + 1, 0])) for i in range(len(sp) - 1)]
cnt = np.array([int(np.searchsorted(allw, a2) - np.searchsorted(allw, b1)) for b1, a2 in gaps])
print(f"\nbetween consecutive ladder instances in global order ({len(gaps):,} gaps):")
print(f"  writes to the 10 ancillas per gap: min {cnt.min():,} median {int(np.median(cnt)):,} "
      f"mean {cnt.mean():,.1f} max {cnt.max():,}")
print(f"  gaps with zero such writes: {int((cnt == 0).sum()):,} of {len(gaps):,}")
ins = np.array([int(np.searchsorted(allw, int(b)) - np.searchsorted(allw, int(a))) for a, b in sp])
print(f"  writes to the 10 ancillas INSIDE an instance: min {ins.min()} max {ins.max()} "
      f"(the 10 CCX rungs themselves)")
