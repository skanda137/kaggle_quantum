"""v46: op-name counts, static statistics and the rotation angles of invsqrt .kmb files (read-only).
argv: <kickmix dir> <label>=<kmb> ..."""
import sys, io, hashlib, collections
sys.path.insert(0, sys.argv[1]); import kickmix as km
for arg in sys.argv[2:]:
    lab, p = arg.split("=", 1)
    c = km.Circuit.from_file(p, format="kmb"); st = c.operation_statistics()
    b = io.BytesIO(); c.to_file(b, format="kmx"); L = [l for l in b.getvalue().decode().splitlines() if l.strip() and not l.startswith("#")]
    cnt = collections.Counter(l.split()[0] + (" if" if " if " in l else "") for l in L)
    zp = [l.split()[2] for l in L if l.startswith("Z_POW")]
    print(f"== {lab} {hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8]} qubits {c.num_qubits} lines {len(L)} toffoli_like {st.num_toffoli_like}")
    print("   ops:", " ".join(f"{n}:{v}" for n, v in sorted(cnt.items())))
    print(f"   Z_POW {len(zp)}; distinct exponents {len(set(zp))}:", " ".join(sorted(set(zp), key=lambda a: abs(float(eval(a.replace('/', '/'))) if '/' in a else float(a))))[:900])
