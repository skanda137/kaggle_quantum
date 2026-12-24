"""v37 (v36_inv_probe.py plus a sha256 check of the input, stored in the output; inline-conditioned non-rotation Z_POW allowed) (read-only on the input): phase error e(x) and the 33 rotation bits v_k(x) of an invsqrt .kmb, for every x.
Before each non-Clifford, non-T Z_POW (a rotation), insert CX <rot qubit> -> fresh probe qubit. Probes copy values
and change no phase of the original qubits. One shot per x with the given simulator seed.
Saves e(x) = theta(x) - target(x) (int64, units of 2^-64 turns), allowed(x) (uint64), V (uint64 bitmask of v_k),
the rotation angles (as strings) and their line numbers.
argv: <kickmix> <verify_submission_invsqrt.py> <kmb> <seed> <out.npz> <expected sha256 prefix>"""
import hashlib, io, sys, time, importlib.util
from fractions import Fraction
import numpy as np
kdir, vpath, kmb, seed, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
KSHA = hashlib.sha256(open(kmb, "rb").read()).hexdigest()
if not KSHA.startswith(sys.argv[6]): raise SystemExit(f"sha mismatch: {KSHA} does not start with {sys.argv[6]}")
print("kmb sha256", KSHA, flush=True)
sys.path.insert(0, kdir)
import kickmix as km
s_ = importlib.util.spec_from_file_location("official_invsqrt_verifier", vpath)
V = importlib.util.module_from_spec(s_); sys.modules[s_.name] = V; s_.loader.exec_module(V)
spec = V.ProblemSpecInvSqrt.for_n_p(V.N_P, shots_per_x=1)
c = km.Circuit.from_file(kmb, format="kmb"); nq = c.num_qubits
b = io.BytesIO(); c.to_file(b, format="kmx"); lines = b.getvalue().decode().splitlines()
out_l, rot_lines, rot_angles = [], [], []
for i, l in enumerate(lines):
    if l.startswith("Z_POW"):
        t = l.split(); q, a = t[1], t[2]
        if V.z_pow_class(Fraction(a)) == "rotation":
            assert " if " not in l, l
            out_l.append(f"CX {q} q{nq + len(rot_lines)}"); rot_lines.append(i); rot_angles.append(a)
    out_l.append(l)
K = len(rot_lines); assert K <= 64
pc = km.Circuit("\n".join(out_l) + "\n")
xreg = km.array(list(pc.register_data["x"]))
probes = km.array([km.q(nq + k) for k in range(K)])
MAXX = spec.max_x; WIDTH = spec.width
target, tol = V.reference_values(spec, np.arange(1, MAXX + 1, dtype=np.uint64))
B = 4096
xs_all = np.arange(1, MAXX + 1, dtype=np.uint64); pad = (-MAXX) % B
xs_all = np.concatenate([xs_all, np.ones(pad, dtype=np.uint64)])
E = np.zeros(MAXX, dtype=np.int64); VB = np.zeros(MAXX, dtype=np.uint64)
sim = km.Simulator(batch_size=B, debug_print=False, counting_operations=False, seed=seed)
w = (np.uint64(1) << np.arange(K, dtype=np.uint64))
t0 = time.time()
for s in range(0, len(xs_all), B):
    xs = xs_all[s:s + B]
    sim.clear_for_shot()
    sim.write_across_shots(xreg, V.to_bits(xs, WIDTH))
    sim.do(pc)
    assert np.array_equal(V.from_bits(sim.read_across_shots(xreg)), xs), "x not restored"
    theta = np.array([V.half_turns_to_units(sim.read_shot_phase(i)) for i in range(B)], dtype=np.uint64)
    pv = sim.read_across_shots(probes).astype(np.uint64)          # (K, B)
    n = min(B, MAXX - s)
    E[s:s + n] = (theta[:n] - target[s:s + n]).view(np.int64)
    VB[s:s + n] = (pv[:, :n] * w[:, None]).sum(axis=0)
    if s % (B * 128) == 0: print(f"  {s:,} / {MAXX:,}  {time.time() - t0:.0f}s", flush=True)
ratio = np.abs(E).astype(np.float64) / tol.astype(np.float64)
marg = tol.astype(np.int64) - np.abs(E)
j = int(np.argmin(marg))
print(f"rotations {K}; worst err/tol {ratio.max():.6f} at x={int(np.argmax(ratio)) + 1}; min margin {marg.min()} units at x={j + 1}")
print(f"min margin in turns {marg.min() / 2**64:.4e}; eps = pi*margin/2^64/K = {np.pi * marg.min() / 2**64 / K:.4e}")
np.savez(out, E=E, tol=tol, V=VB, rot_lines=np.array(rot_lines), rot_angles=np.array(rot_angles), seed=seed, kmb_sha256=KSHA)
