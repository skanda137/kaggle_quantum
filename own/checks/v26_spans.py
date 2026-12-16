"""v26 items 1, 2, 4 (read-only): per-E_k op spans, block-repeat test, Toffoli coverage.
argv: <dir with kmb_layout.py> <dqi.kmb> <out.npz>
E_k owns classical bits 12k..12k+11. An op touches E_k if its bit operand (stream 8, classes 0x40/0x50)
or its condition bit (stream 9, opcode & 0x80) lies in that range.
"""
import collections, mmap, struct, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse

f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
NE = sum(1 for nm, _ in regs if nm.startswith("E"))
NBE = NE * 12
off = 104
for name, count in regs:
    flag, ln = struct.unpack_from("<2Q", m, off)
    name_len, cnt = struct.unpack_from("<2I", m, off + 16)
    vals = np.frombuffer(m, dtype=np.uint32, count=cnt, offset=off + 24 + name_len)
    if name.startswith("E"):
        k = int(name[1:])
        exp = np.arange(12 * k, 12 * k + 12, dtype=np.uint32)
        if not np.array_equal(vals, exp): raise SystemExit(f"{name} bits {vals[:4]} != {exp[:4]}")
    off += 16 + ln
print(f"E registers {NE}; they own bits 0..{NBE-1}, checked as E_k = [12k, 12k+12)")

ops = np.frombuffer(m, dtype=np.uint8, count=secs[1][1], offset=secs[1][0])
N = len(ops)
s8 = np.frombuffer(m, dtype=np.uint32, count=secs[8][1] // 4, offset=secs[8][0])
s9 = np.frombuffer(m, dtype=np.uint32, count=secs[9][1] // 4, offset=secs[9][0])

pr, pp, psrc = [], [], []
CH, p8, p9 = 8_000_000, 0, 0
for a in range(0, N, CH):
    b = min(a + CH, N)
    c = ops[a:b]; cl = c & 0x70
    m8 = (cl == 0x40) | (cl == 0x50)
    m9 = (c & 0x80) != 0
    n8 = int(m8.sum()); n9 = int(m9.sum())
    for tag, mask, s, p, n in ((0, m8, s8, p8, n8), (1, m9, s9, p9, n9)):
        bits = s[p:p + n]
        v = bits < NBE
        if not v.any(): continue
        pos = a + np.flatnonzero(mask).astype(np.int64)
        pr.append((bits[v] // 12).astype(np.int32))
        pp.append(pos[v].astype(np.int64))
        psrc.append(np.full(int(v.sum()), tag, dtype=np.int8))
    p8 += n8; p9 += n9
if (p8, p9) != (len(s8), len(s9)): raise SystemExit(f"stream drift {p8}/{len(s8)} {p9}/{len(s9)}")
R = np.concatenate(pr); P = np.concatenate(pp); S = np.concatenate(psrc)
del pr, pp, psrc
print(f"ops {N:,}; ops referencing an E bit {len(R):,} "
      f"({int((S==0).sum()):,} as bit operand, {int((S==1).sum()):,} as a condition)")

o = np.lexsort((P, R)); R, P, S = R[o], P[o], S[o]
cnt = np.bincount(R, minlength=NE)
if (cnt == 0).any(): raise SystemExit("an E register is never touched")
st = np.concatenate([[0], np.cumsum(cnt)])
first = P[st[:-1]]; last = P[st[1:] - 1]; span = last - first + 1

cls = ops & 0x70
toff_idx = np.flatnonzero(cls == 0x30).astype(np.int64)
TOT = len(toff_idx); MEAN = 316094.0400292969
tin = np.searchsorted(toff_idx, last, "right") - np.searchsorted(toff_idx, first, "left")

def stat(n, x): print(f"  {n:<32} min {x.min():>13,.0f}  median {np.median(x):>13,.0f}  mean {x.mean():>13,.0f}  max {x.max():>13,.0f}")
print(f"\nstatic 3-qubit (Toffoli-class) ops {TOT:,}; verifier mean per shot {MEAN:,.2f}")
print(f"static/4095 = {TOT/NE:.2f} per position; mean-per-shot/4095 = {MEAN/NE:.2f} per position")
print("\n=== item 1: per-E_k spans ===")
stat("first op", first); stat("last op", last); stat("span length (ops)", span)
stat("ops touching E_k", cnt.astype(np.int64)); stat("static Toffolis in span", tin)
print(f"  sum of per-span Toffolis {tin.sum():,} = {tin.sum()/TOT:.1f}x the file total {TOT:,}")

# inner spans: drop the outermost 5% of each register's touches at each end
q05 = P[(st[:-1] + (cnt * 0.05).astype(np.int64))]
q95 = P[(st[1:] - 1 - (cnt * 0.05).astype(np.int64))]
isp = q95 - q05 + 1
tin90 = np.searchsorted(toff_idx, q95, "right") - np.searchsorted(toff_idx, q05, "left")
print("\n  middle-90% span of each register's touches:")
stat("inner span length (ops)", isp); stat("static Toffolis in inner span", tin90)

print("\n=== item 4: coverage ===")
def union(a_, b_):
    o2 = np.argsort(a_, kind="stable"); A, B = a_[o2], b_[o2]
    mg, cs, ce = [], None, None
    for a, b in zip(A.tolist(), B.tolist()):
        if cs is None: cs, ce = a, b
        elif a <= ce + 1: ce = max(ce, b)
        else: mg.append((cs, ce)); cs, ce = a, b
    mg.append((cs, ce)); return mg
for lbl, mg in (("full spans", union(first, last)), ("inner (90%) spans", union(q05, q95))):
    cov = sum(b - a + 1 for a, b in mg)
    tc = sum(int(np.searchsorted(toff_idx, b, "right") - np.searchsorted(toff_idx, a, "left")) for a, b in mg)
    print(f"  {lbl}: {len(mg)} interval(s), {cov:,} ops ({100*cov/N:.2f}% of file); "
          f"Toffolis inside {tc:,} of {TOT:,} ({100*tc/TOT:.2f}%), outside {TOT-tc:,}")
    for a, b in mg[:6]: print(f"     [{a:,}, {b:,}]  {b-a+1:,} ops")

print("\n=== item 2: are the spans repeats of one block? ===")
for lbl, x in (("full span", span), ("inner 90% span", isp)):
    c = collections.Counter(x.tolist())
    print(f"  {lbl}: {len(c)} distinct lengths; top: " + ", ".join(f"{v:,}x{n}" for v, n in c.most_common(5)))
d = np.diff(np.sort(first))
print(f"  consecutive first-touch gaps: median {np.median(d):,.0f}, mean {d.mean():,.0f}, max {d.max():,}")
d2 = np.diff(np.sort(q05))
print(f"  consecutive inner-start gaps:  median {np.median(d2):,.0f}, mean {d2.mean():,.0f}, max {d2.max():,}")
so = np.sort(first); sl = last[np.argsort(first, kind="stable")]
print(f"  spans overlapping the next span (start order): {int((so[1:] <= sl[:-1]).sum())} of {NE-1}")
sq = np.sort(q05); sqe = q95[np.argsort(q05, kind="stable")]
print(f"  inner spans overlapping the next (start order): {int((sq[1:] <= sqe[:-1]).sum())} of {NE-1}")
np.savez(sys.argv[3], first=first, last=last, cnt=cnt, tin=tin, q05=q05, q95=q95, R=R, P=P, S=S)
print(f"saved {sys.argv[3]}")
