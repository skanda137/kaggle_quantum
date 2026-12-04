"""Swap-feasibility test: swap one adjacent pair of commuting CX gates in a COPY of a dqi .kmb, then reload it.

argv: <kickmix_dir> <dir with kmb_layout.py> <original dqi.kmb> <new scratch dir> [--keep]
The original is opened read-only (mmap) and its sha256 is checked before and after. The scratch dir must not exist;
it is deleted at the end unless --keep. No verifier is run here (that belongs to the real build).
"""
import hashlib, io, mmap, os, resource, shutil, struct, sys, time
import numpy as np
kdir, ldir, orig, scratch = sys.argv[1:5]; keep = "--keep" in sys.argv
sys.path.insert(0, kdir); sys.path.insert(0, ldir)
from kmb_layout import parse
T0 = time.time(); last = [T0]
def rss(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024   # GiB (ru_maxrss in KiB)
def step(msg):
    now = time.time(); print(f"[{now - T0:7.1f}s +{now - last[0]:6.1f}s | peak RSS {rss():.2f} GiB] {msg}", flush=True); last[0] = now
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 24), b""): h.update(blk)
    return h.hexdigest()

assert not os.path.exists(scratch), "scratch dir must be new"
sha_before = sha(orig); step(f"original sha256 {sha_before[:16]}...")
size = os.path.getsize(orig)
with open(orig, "rb") as f:
    mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
h, regs, secs = parse(mm, size)
step(f"parsed: nq={h['nq']} nbits={h['nbits']} nregs={h['nregs']} nops={h['stats'][0]:,} sections={ {k: v[1] for k, v in sorted(secs.items())} }")
nops = h["stats"][0]
p1, l1 = secs[1]; assert l1 == nops
ops = np.frombuffer(mm, dtype=np.uint8, count=nops, offset=p1)
kind = ops & 0x70
n3, n2 = int(np.count_nonzero(kind == 0x30)), int(np.count_nonzero(kind == 0x20))
n1 = int(np.count_nonzero((kind == 0x10) | (kind == 0x50)))
nb = int(np.count_nonzero((kind == 0x40) | (kind == 0x50)))
nc = int(np.count_nonzero(ops & 0x80))
L = {k: v[1] // 4 for k, v in secs.items()}
checks = {"3q streams 2,3,4": (n3, L.get(2), L.get(3), L.get(4)), "2q streams 5,6": (n2, L.get(5), L.get(6)),
          "1q stream 7": (n1, L.get(7)), "bit stream 8": (nb, L.get(8)), "condition stream 9": (nc, L.get(9))}
ok = all(len(set(v)) == 1 for v in checks.values())
step(f"opcode table vs stream lengths: {checks} -> {'consistent' if ok else 'INCONSISTENT'}")
hist = np.bincount(ops, minlength=256); print("  opcodes present:", {f"0x{i:02x}": int(c) for i, c in enumerate(hist) if c})
assert ok, "opcode table does not match this file; abort without writing anything"

push, pop = (ops == 0x81), (ops == 0x01)
depth = np.cumsum(push.astype(np.int8) - pop.astype(np.int8), dtype=np.int32)   # depth after each op
assert depth[-1] == 0 and depth.min() >= 0
cand = np.flatnonzero((ops[:-1] == 0x21) & (ops[1:] == 0x21))
cand = cand[(cand > 0) & (depth[cand - 1] == 0)]          # both unconditional CX, outside any condition block
step(f"adjacent unconditional CX pairs at depth 0: {len(cand):,}")
s5 = np.frombuffer(mm, dtype="<u4", count=L[5], offset=secs[5][0])
s6 = np.frombuffer(mm, dtype="<u4", count=L[6], offset=secs[6][0])
two = (kind == 0x20)
before = np.cumsum(two, dtype=np.int32) - two          # number of 2-qubit ops before each op = its stream-5/6 index
pos_all = before[cand]
A, B, C, D = s5[pos_all], s6[pos_all], s5[pos_all + 1], s6[pos_all + 1]
distinct = (A != B) & (C != D) & (A != C) & (A != D) & (B != C) & (B != D)
good = np.flatnonzero(distinct)
step(f"of those, pairs on four distinct qubits: {len(good):,}")
assert len(good), "no adjacent CX pair on four distinct qubits"
j = int(good[len(good) // 2])                           # middle one, deterministic
i, pos = int(cand[j]), int(pos_all[j])
a, b, c, d = int(A[j]), int(B[j]), int(C[j]), int(D[j])
assert ops[i] == 0x21 and ops[i + 1] == 0x21 and depth[i - 1] == 0 and int(np.count_nonzero(two[:i])) == pos
del two, before, pos_all, A, B, C, D, distinct, good
step(f"pick: ops {i},{i + 1}: CX q{a} q{b} ; CX q{c} q{d} (four distinct qubits, depth 0, nothing between) -> stream index {pos}")
del ops, kind, push, pop, depth, s5, s6, cand; mm.close()

os.makedirs(scratch)
try:
    out = os.path.join(scratch, "dqi_swapped.kmb")
    shutil.copyfile(orig, out); step("copied original into the scratch dir")
    with open(out, "r+b") as f:
        for sid, (x, y) in ((5, (a, c)), (6, (b, d))):
            base = secs[sid][0] + 4 * pos
            f.seek(base); cur = struct.unpack("<2I", f.read(8)); assert cur == (x, y), cur
            f.seek(base); f.write(struct.pack("<2I", y, x))
    step("patched the copy (two u32 pairs swapped in streams 5 and 6)")
    diff = 0
    with open(orig, "rb") as fa, open(out, "rb") as fb:
        while True:
            ba, bb = fa.read(1 << 24), fb.read(1 << 24)
            if not ba: break
            diff += int(np.count_nonzero(np.frombuffer(ba, np.uint8) != np.frombuffer(bb, np.uint8)))
    sha_new = sha(out)
    step(f"bytes differing from the original: {diff}; new sha256 {sha_new[:16]}... (differs: {sha_new != sha_before})")
    import kickmix as km
    c2 = km.Circuit.from_file(out, format="kmb"); step(f"kickmix reload OK: num_qubits={c2.num_qubits}, ops={len(c2):,}")
    re = os.path.join(scratch, "reserialized.kmb")
    with open(re, "wb") as f: c2.to_file(f, format="kmb")
    step("re-serialized the reloaded circuit")
    same = sha(re) == sha_new
    st = c2.operation_statistics()
    step(f"reload-equal (canonical, the verifier's check): {same}; toffoli-like ops {st.num_toffoli_like:,} (header {h['stats'][1]:,})")
    del c2
finally:
    if not keep:
        shutil.rmtree(scratch); print("scratch dir deleted")
sha_after = sha(orig)
step(f"original unchanged: {sha_after == sha_before}")
print(f"RESULT pick_op={i} cx1=(q{a},q{b}) cx2=(q{c},q{d}) bytes_diff={diff} reload_equal={same} sha_differs={sha_new != sha_before} "
      f"new_sha={sha_new} peak_rss_GiB={rss():.2f} wall_s={time.time() - T0:.0f}")
