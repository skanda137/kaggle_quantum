"""Item 6 (read-only): phase error of the circuit for every x in [1, max_x], two simulator seeds.

argv: <kickmix_dir> <verify_submission_invsqrt.py> <kmb> <out_prefix>
Uses the official verifier's reference_values, half_turns_to_units, to_bits and its error/margin arithmetic, unchanged.
Writes <out_prefix>_margin.npy (tol - |error|, units of 2^-64 turns, index x-1) and prints a summary.
"""
import io, json, math, sys, time, importlib.util
import numpy as np
kdir, vpath, kmb, outp = sys.argv[1:5]
sys.path.insert(0, kdir)
import kickmix as km
s_ = importlib.util.spec_from_file_location("official_invsqrt_verifier", vpath)
V = importlib.util.module_from_spec(s_); sys.modules[s_.name] = V; s_.loader.exec_module(V)
spec = V.ProblemSpecInvSqrt.for_n_p(10)
c = km.Circuit.from_file(kmb, format="kmb")
xreg, scratch = V.validate_registers(c, spec)
MAXX = spec.max_x
target, tol = V.reference_values(spec, np.arange(1, MAXX + 1, dtype=np.uint64))
B = 8192

def run(seed):
    err = np.empty(MAXX, dtype=np.int64)
    sim = km.Simulator(batch_size=B, debug_print=False, counting_operations=False, seed=seed)
    for s in range(0, MAXX, B):
        n = min(B, MAXX - s)
        xs = np.arange(s + 1, s + 1 + B, dtype=np.uint64); xs[n:] = 1
        sim.clear_for_shot()
        sim.write_across_shots(xreg, V.to_bits(xs, spec.width))
        sim.do(c)
        assert np.array_equal(V.from_bits(sim.read_across_shots(xreg)), xs)
        assert not sim.read_across_shots(scratch).any()
        th = np.array([V.half_turns_to_units(sim.read_shot_phase(i)) for i in range(n)], dtype=np.uint64)
        err[s:s + n] = (th - target[s:s + n]).view(np.int64)
    return err

t0 = time.time(); e1 = run(1); t1 = time.time(); e2 = run(987654321)
print(f"two full passes over {MAXX:,} x in {time.time() - t0:.0f}s ({t1 - t0:.0f}s each)")
print("phase identical under both seeds:", bool(np.array_equal(e1, e2)), "| x differing:", int((e1 != e2).sum()))
err = np.where(np.abs(e1.astype(np.float64)) >= np.abs(e2.astype(np.float64)), e1, e2)   # worse of the two
used = np.abs(err).view(np.uint64)
margin = tol.astype(np.int64) - used.astype(np.int64)
ratio = used / tol
print(f"fails anywhere: {int((margin < 0).sum())}")
i = int(np.argmax(ratio)); print(f"worst |error|/tol = {ratio[i]:.10f} at x = {i + 1} (verifier on survey-01: 0.9988234118645649 at x=484)")
order = np.argsort(margin)
m0 = int(margin[order[0]]); print(f"min margin = {m0:,} units (2^-64 turn) at x = {order[0] + 1}")
for th in (0.5, 0.9, 0.99, 0.999):
    print(f"  x with |error|/tol > {th}: {int((ratio > th).sum()):,}")
n_rot = 33
def rot_teq(m):
    eps = math.pi * m / 2**64 / n_rot
    return n_rot * (0.56 * math.log2(1 / eps) + 5.3) / 4
print("smallest margins (rank: x, margin, |err|/tol, rotation Toffoli-eq if this were the min):")
for r in (0, 1, 2, 4, 9, 19, 49, 99, 999, 9999):
    j = order[r]
    print(f"  #{r + 1}: x={j + 1}, margin {int(margin[j]):,}, ratio {ratio[j]:.6f}, rotations {rot_teq(int(margin[j])):.2f}")
print(f"current rotation charge {rot_teq(m0):.2f} Toffoli-eq; each doubling of the margin saves {n_rot * 0.56 / 4:.2f}")
small = order[:20] + 1
print("20 smallest-margin x:", small.tolist())
np.save(outp + "_margin.npy", margin)
json.dump({"deterministic": bool(np.array_equal(e1, e2)), "min_margin": m0, "argmin_x": int(order[0] + 1),
           "worst_ratio": float(ratio[i]), "worst_x": i + 1, "smallest20_x": small.tolist(),
           "smallest20_margin": [int(margin[j]) for j in order[:20]]}, open(outp + "_summary.json", "w"), indent=1)
