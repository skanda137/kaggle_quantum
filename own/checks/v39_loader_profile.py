"""v39: per-loader profile of chemistry ANGLE_k circuits in one or more set directories (read-only).
Per loader: sha256 prefix, qubits, static Toffoli-like count, HMR count, op-name counts.
argv: <kickmix dir> <label>=<dfthcsos dir> ..."""
import sys, io, hashlib, collections, os
sys.path.insert(0, sys.argv[1]); import kickmix as km
for arg in sys.argv[2:]:
    lab, d = arg.split("=", 1)
    print(f"== {lab} {d}")
    tot = 0
    for k in range(15):
        p = os.path.join(d, f"angle_k_{k}.kmb"); raw = open(p, "rb").read()
        c = km.Circuit.from_file(p, format="kmb"); st = c.operation_statistics(); tot += st.num_toffoli_like
        b = io.BytesIO(); c.to_file(b, format="kmx"); L = b.getvalue().decode().splitlines()
        cnt = collections.Counter(l.split()[0] for l in L if l.strip() and not l.startswith("#"))
        print(f"k{k:2d} {hashlib.sha256(raw).hexdigest()[:8]} q{c.num_qubits} tof {st.num_toffoli_like} "
              + " ".join(f"{n}:{v}" for n, v in sorted(cnt.items())))
    print(f"   static Toffoli total {tot}")
