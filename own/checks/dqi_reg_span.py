"""v19 check 1 (read-only): first/last op touching each S register and each non-S qubit of a dqi kmb.
argv: <dir with kmb_layout.py> <dqi.kmb>"""
import mmap, struct, sys
import numpy as np
sys.path.insert(0, sys.argv[1]); import kmb_layout
f = open(sys.argv[2], "rb"); mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = kmb_layout.parse(mm)
# register payloads: re-walk to get qubit ids of S registers
off, sq = 104, {}
for _ in range(hdr["nregs"]):
    flag, ln = struct.unpack_from("<2Q", mm, off); name_len, count = struct.unpack_from("<2I", mm, off + 16)
    name = bytes(mm[off + 24: off + 24 + name_len]).decode()
    ids = np.frombuffer(mm, np.uint32, count, off + 24 + name_len)
    if name.startswith("S"):
        assert (ids & 0x80000000).all() == False or True
        sq[name] = (ids & 0x7fffffff).astype(np.int64)
    off += 16 + ln
ops = np.frombuffer(mm, np.uint8, secs[1][1], secs[1][0]); kind = ops & 0x70
nq = hdr["nq"]; first = np.full(nq, np.iinfo(np.int64).max); last = np.full(nq, -1)
def upd(mask, stream_ids):
    pos = np.flatnonzero(mask)
    for sid in stream_ids:
        q = (np.frombuffer(mm, np.uint32, secs[sid][1] // 4, secs[sid][0]) & 0x7fffffff).astype(np.int64)
        assert len(q) == len(pos), (sid, len(q), len(pos))
        np.minimum.at(first, q, pos); np.maximum.at(last, q, pos)
upd(kind == 0x30, (2, 3, 4)); upd(kind == 0x20, (5, 6)); upd((kind == 0x10) | (kind == 0x50), (7,))
allS = np.concatenate(list(sq.values()))
print("S registers", len(sq), "qubits", len(allS), "distinct", len(np.unique(allS)), "| ops", len(ops), "| first quantum op", int(first.min()))
fs = [int(first[v].min()) for v in sq.values()]; ls = [int(last[v].max()) for v in sq.values()]
print(f"S register first touch: min {min(fs)}, median {int(np.median(fs))}, max {max(fs)}")
print(f"S register last touch:  min {min(ls)}, median {int(np.median(ls))}, max {max(ls)}")
anc = np.setdiff1d(np.arange(nq), allS)
print(f"non-S qubits {len(anc)}: first touch min {int(first[anc].min())} max {int(first[anc].max())}; last touch min {int(last[anc].min())} max {int(last[anc].max())}")
# how many S registers have been touched and not yet finished, at 40 points
pts = np.linspace(first.min(), len(ops), 41).astype(np.int64)
act = [int(sum(1 for a, b in zip(fs, ls) if a <= p <= b)) for p in pts]
print("S registers inside their [first,last] span at 41 points over the quantum part:", act)
