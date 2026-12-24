"""v39 (read-only): can CX gates alone free a qubit of invsqrt? At each checkpoint, the GF(2) affine rank of the
36 qubit values over all simulated shots. If (rank - 1) = 36 at a checkpoint, no CX (linear) change of basis can
hold that state in 35 qubits; freeing one there needs a Toffoli recomputation.
Probes: as liveness.py (CX q -> fresh probe at every k-th depth-0 boundary), so values and phases of q0..q35 are unchanged.
argv: <kickmix_dir> <verify_submission_invsqrt.py> <kmb> <sha256 prefix> <out.json> <every_kth_depth0_boundary> <spread|all> [seed]"""
import hashlib, io, json, sys, time, importlib.util
import numpy as np
kdir, vpath, kmb, want, out_path, every, mode = sys.argv[1:8]
every = int(every); seed = int(sys.argv[8]) if len(sys.argv) > 8 else 1
sha = hashlib.sha256(open(kmb, "rb").read()).hexdigest()
if not sha.startswith(want): raise SystemExit(f"sha mismatch {sha}")
sys.path.insert(0, kdir)
import kickmix as km
s_ = importlib.util.spec_from_file_location("official_invsqrt_verifier", vpath)
V = importlib.util.module_from_spec(s_); sys.modules[s_.name] = V; s_.loader.exec_module(V)
MAXX, WIDTH = 3_133_452, 22
c = km.Circuit.from_file(kmb, format="kmb"); nq = c.num_qubits
b = io.BytesIO(); c.to_file(b, format="kmx")
lines = [l for l in b.getvalue().decode().splitlines() if l.strip()]
out, cps, P, depth, k0, header = [], [], nq, 0, 0, True
for i, l in enumerate(lines):
    w = l.split()[0]
    if header and w not in ("APPEND_TO_REGISTER", "REGISTER"):
        header = False; cps.append(i - 1); out += [f"CX q{q} q{P + q}" for q in range(nq)]; P += nq
    out.append(l)
    if header: continue
    if w == "PUSH_CONDITION": depth += 1
    elif w == "POP_CONDITION": depth -= 1
    if depth == 0:
        k0 += 1
        if k0 % every == 0: cps.append(i); out += [f"CX q{q} q{P + q}" for q in range(nq)]; P += nq
pc = km.Circuit("\n".join(out) + "\n"); xreg = km.array(list(pc.register_data["x"]))
NC = len(cps); print(f"kmb {sha}; checkpoints {NC}", flush=True)
if mode == "all": xs_all = np.arange(1, MAXX + 1, dtype=np.uint64)
else: xs_all = np.unique(np.concatenate([np.arange(1, 32769), np.linspace(1, MAXX, 32768).round(), np.arange(MAXX - 1023, MAXX + 1)]).astype(np.uint64))
B = 1024; pad = (-len(xs_all)) % B; xs_all = np.concatenate([xs_all, np.ones(pad, dtype=np.uint64)])
basis = [dict() for _ in range(NC)]; full = np.zeros(NC, dtype=bool); RMAX = nq + 1
wts = (np.uint64(1) << np.arange(nq, dtype=np.uint64)); CONST = 1 << nq
sim = km.Simulator(batch_size=B, debug_print=False, counting_operations=False, seed=seed)
probe = km.array([km.q(p) for p in range(nq, P)]); t0 = time.time()
for s in range(0, len(xs_all), B):
    sim.clear_for_shot(); sim.write_across_shots(xreg, V.to_bits(xs_all[s:s + B], WIDTH)); sim.do(pc)
    fin = sim.read_across_shots(km.array([km.q(q) for q in range(nq)]))
    assert np.array_equal(V.from_bits(fin[:WIDTH]), xs_all[s:s + B]) and not fin[WIDTH:].any(), "control failed"
    pv = sim.read_across_shots(probe).astype(np.uint64).reshape(NC, nq, B)
    pats = (pv * wts[None, :, None]).sum(axis=1)  # (NC, B)
    for j in np.flatnonzero(~full):
        bs = basis[j]
        for v in np.unique(pats[j]).tolist():
            v |= CONST
            while v:
                h = v.bit_length() - 1
                if h not in bs: bs[h] = v; break
                v ^= bs[h]
            if len(bs) == RMAX: full[j] = True; break
    if s % (B * 64) == 0: print(f"  {s:,}/{len(xs_all):,} shots, full-rank checkpoints {int(full.sum())}/{NC}, {time.time() - t0:.0f}s", flush=True)
rank = np.array([len(bs) for bs in basis]); free_dims = rank - 1
print(f"shots {len(xs_all):,}; checkpoints at affine rank {RMAX} (36 independent bits): {int((rank == RMAX).sum())} of {NC}")
print("histogram (independent bits: checkpoints):", {int(v): int((free_dims == v).sum()) for v in np.unique(free_dims)})
json.dump({"kmb_sha256": sha, "checkpoints": [int(x) for x in cps], "independent_bits": free_dims.tolist(), "shots": int(len(xs_all)),
           "mode": mode, "every": every, "seed": seed}, open(out_path, "w"))
