"""v46: find unconditioned CCX gates in an invsqrt .kmb that only uncompute an AND (target == a AND b right before the
gate, on every x), which measurement-based uncomputation (HMR t -> b; if b: CZ a b) would make Toffoli-free.
Probe circuit: before each depth-0 CCX a b t, insert CCX a b p; CX t p (fresh probe qubit p), so p = t XOR (a AND b)
at that point; a second probe r gets CX t r (t before the gate). Probes are never touched again. Simulate every
x = 1..max_x once per seed and count, per gate, the shots with p = 1 and with r = 1. A gate with p = 0 on every shot and
r = 1 on some is an uncompute candidate (r = 0 everywhere would make it a no-op, reported separately).
argv: <kickmix> <verify_submission_invsqrt.py> <kmb> <expected sha prefix> <out.tsv> <seed>..."""
import io, sys, time, hashlib, importlib.util
import numpy as np
kdir, vpath, kmb, want, out = sys.argv[1:6]; seeds = [int(s) for s in sys.argv[6:]]
sha = hashlib.sha256(open(kmb, "rb").read()).hexdigest()
if not sha.startswith(want): raise SystemExit(f"sha {sha} does not start with {want}")
sys.path.insert(0, kdir)
import kickmix as km
s_ = importlib.util.spec_from_file_location("official_invsqrt_verifier", vpath)
V = importlib.util.module_from_spec(s_); sys.modules[s_.name] = V; s_.loader.exec_module(V)
spec = V.ProblemSpecInvSqrt.for_n_p(V.N_P, shots_per_x=1)
c = km.Circuit.from_file(kmb, format="kmb"); nq = c.num_qubits
b = io.BytesIO(); c.to_file(b, format="kmx"); lines = b.getvalue().decode().splitlines()
out_l, gates, depth = [], [], 0
for i, l in enumerate(lines):
    t = l.split()
    if t and t[0] == "PUSH_CONDITION": depth += 1
    if t and t[0] == "POP_CONDITION": depth -= 1
    if t and t[0] == "CCX" and depth == 0 and " if " not in l:
        assert len(t) == 4, l
        p, r = nq + 2 * len(gates), nq + 2 * len(gates) + 1
        out_l += [f"CCX {t[1]} {t[2]} q{p}", f"CX {t[3]} q{p}", f"CX {t[3]} q{r}"]
        gates.append((i, t[1], t[2], t[3]))
    out_l.append(l)
assert depth == 0
G = len(gates); print(f"{sha[:8]}: {len(lines)} lines, {G} depth-0 unconditioned CCX", flush=True)
pc = km.Circuit("\n".join(out_l) + "\n")
xreg = km.array(list(pc.register_data["x"]))
P = km.array([km.q(nq + 2 * g) for g in range(G)]); Rq = km.array([km.q(nq + 2 * g + 1) for g in range(G)])
MAXX, WIDTH, B = spec.max_x, spec.width, 4096
xs_all = np.arange(1, MAXX + 1, dtype=np.uint64); pad = (-MAXX) % B
xs_all = np.concatenate([xs_all, np.ones(pad, dtype=np.uint64)])
np1 = np.zeros(G, dtype=np.int64); nr1 = np.zeros(G, dtype=np.int64); shots = 0
t0 = time.time()
for seed in seeds:
    sim = km.Simulator(batch_size=B, debug_print=False, counting_operations=False, seed=seed)
    for s in range(0, len(xs_all), B):
        n = min(B, MAXX - s)
        sim.clear_for_shot(); sim.write_across_shots(xreg, V.to_bits(xs_all[s:s + B], WIDTH)); sim.do(pc)
        np1 += sim.read_across_shots(P)[:, :n].astype(np.int64).sum(axis=1)
        nr1 += sim.read_across_shots(Rq)[:, :n].astype(np.int64).sum(axis=1)
        shots += n
        if s % (B * 256) == 0: print(f"  seed {seed} {s:,}/{MAXX:,} {time.time() - t0:.0f}s", flush=True)
with open(out, "w") as f:
    f.write("line\ta\tb\tt\tshots\tp1\tr1\tclass\n")
    for g, (i, a, bq, tq) in enumerate(gates):
        cl = "UNCOMPUTE" if np1[g] == 0 and nr1[g] > 0 else ("NOOP" if np1[g] == 0 else "")
        f.write(f"{i}\t{a}\t{bq}\t{tq}\t{shots}\t{np1[g]}\t{nr1[g]}\t{cl}\n")
nu = int(((np1 == 0) & (nr1 > 0)).sum()); nn = int(((np1 == 0) & (nr1 == 0)).sum())
print(f"shots {shots:,}; uncompute candidates {nu}; no-op candidates {nn}; {time.time() - t0:.0f}s")
