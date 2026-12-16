"""Profile the dqi qubits outside S0-S69 (read-only mmap). argv: <dir with kmb_layout.py> <dqi.kmb>

Registers store 12 u32 qubit indices each (high bit 0x80000000 marks a qubit). Qubits not covered by any
S register are the ancillas. For every qubit: first and last op index, ops touching it, Toffoli-like ops
touching it (3-qubit classes 0x30/0x31), and the idle gaps between consecutive touches. Liveness uses
[first touch, last touch] per ancilla.
"""
import collections, mmap, struct, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse

f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
nq = hdr["nq"]
off = 104
owner = {}
for name, count in regs:
    flag, ln = struct.unpack_from("<2Q", m, off)
    name_len, cnt = struct.unpack_from("<2I", m, off + 16)
    vals = np.frombuffer(m, dtype=np.uint32, count=cnt, offset=off + 24 + name_len)
    if name.startswith("S"):
        for v in vals: owner[int(v) & 0x7FFFFFFF] = name
    off += 16 + ln
anc = sorted(set(range(nq)) - set(owner))
print(f"qubits {nq}; named by S registers {len(owner)}; ancillas {len(anc)}")
print("ancilla qubit indices:", anc)

ops = np.frombuffer(m, dtype=np.uint8, count=secs[1][1], offset=secs[1][0])
n = len(ops)
cls = ops & 0x70
def stream(sid): return np.frombuffer(m, dtype=np.uint32, count=secs[sid][1] // 4, offset=secs[sid][0])

first = np.full(nq, -1, dtype=np.int64); last = np.full(nq, -1, dtype=np.int64)
touch = np.zeros(nq, dtype=np.int64); toff = np.zeros(nq, dtype=np.int64)
anc_set = np.zeros(nq, dtype=bool); anc_set[anc] = True
anc_hits = collections.defaultdict(list)
for sids, sel in ((2, 3, 4), 0x30), ((5, 6), 0x20), ((7,), None):
    if sel is None: idx = np.flatnonzero((cls == 0x10) | (cls == 0x50))
    else: idx = np.flatnonzero(cls == sel)
    for sid in sids:
        q = stream(sid)
        if len(q) != len(idx): raise SystemExit(f"stream {sid}: {len(q)} operands vs {len(idx)} ops")
        touch += np.bincount(q, minlength=nq)
        if sel == 0x30: toff += np.bincount(q, minlength=nq)
        o = idx.astype(np.int64)
        np.minimum.at(first, q, np.where(first[q] < 0, o, np.minimum(first[q], o)))
        np.maximum.at(last, q, o)
        keep = anc_set[q]
        for qq, oo in zip(q[keep].tolist(), o[keep].tolist()): anc_hits[qq].append(oo)
print(f"ops {n:,}")

print("\nqubit | first op | last op | ops touching | 3-qubit ops | max idle gap | gaps > 1M")
rows = []
for q in anc:
    h = np.sort(np.array(anc_hits[q], dtype=np.int64))
    gaps = np.diff(h) if len(h) > 1 else np.array([0])
    rows.append((q, int(first[q]), int(last[q]), int(touch[q]), int(toff[q]), int(gaps.max()), int((gaps > 1_000_000).sum())))
    print(f"{q:>5} | {rows[-1][1]:>9,} | {rows[-1][2]:>9,} | {rows[-1][3]:>12,} | {rows[-1][4]:>11,} | {rows[-1][5]:>12,} | {rows[-1][6]:>8}")
print(f"ancilla totals: ops touching {sum(r[3] for r in rows):,}; 3-qubit ops {sum(r[4] for r in rows):,}")
s_toff = int(toff[[q for q in range(nq) if q not in set(anc)]].sum())
print(f"3-qubit ops touching S qubits: {s_toff:,}; total 3-qubit ops {int((cls == 0x30).sum()):,}")

ev = collections.Counter()
for q in anc:
    ev[int(first[q])] += 1; ev[int(last[q]) + 1] -= 1
pos = sorted(ev); live = 0; cur = []
for p in pos:
    live += ev[p]; cur.append((p, live))
peak = max(l for _, l in cur)
print(f"\npeak simultaneous live ancillas: {peak}")
print("live-count steps (op index -> live):")
for p, l in cur: print(f"  {p:>12,} -> {l}")
for thr in (60, 48, 36):
    tot = 0; wins = []
    for (p, l), (p2, _) in zip(cur, cur[1:] + [(n, 0)]):
        if l < thr: tot += p2 - p; wins.append((p, p2, l))
    print(f"ops with live < {thr}: {tot:,} of {n:,} ({100 * tot / n:.2f}%), windows {len(wins)}")
    for a, b, l in wins[:6]: print(f"    [{a:,}, {b:,}) live {l}")

print("\nregisters whose 3-qubit-op count is below the 700-Toffoli-per-qubit break-even (700 x 12 = 8,400):")
for q in anc:
    if toff[q] < 8400: print(f"  qubit {q}: {int(toff[q]):,} 3-qubit ops")
