"""Item 5 (read-only): which qubits hold data at once? Copy-probes (CX q -> fresh probe) at depth-0 checkpoints.

argv: <kickmix_dir> <verify_submission_invsqrt.py> <kmb> <out.json> <every_kth_depth0_boundary> <sample: spread|all> [seed]
A qubit is "live" at a checkpoint if it is 1 on at least one simulated shot. If some checkpoint has all qubits live,
no relabelling can lower the width. Probes copy values into fresh qubits and change no value or phase of q0..q{n-1}.
The verifier is imported unchanged (to_bits); its gate-level checks are repeated on q0..q{n-1} as a control.
"""
import io, json, sys, time, importlib.util
import numpy as np
kdir, vpath, kmb, out_path, every, mode = sys.argv[1:7]
every = int(every); seed = int(sys.argv[7]) if len(sys.argv) > 7 else 1
sys.path.insert(0, kdir)
import kickmix as km
s_ = importlib.util.spec_from_file_location("official_invsqrt_verifier", vpath)
V = importlib.util.module_from_spec(s_); sys.modules[s_.name] = V; s_.loader.exec_module(V)

MAXX, WIDTH = 3_133_452, 22
c = km.Circuit.from_file(kmb, format="kmb"); nq = c.num_qubits
b = io.BytesIO(); c.to_file(b, format="kmx")
lines = [l for l in b.getvalue().decode().splitlines() if l.strip()]
out, cps, P, depth, k0 = [], [], nq, 0, 0
header = True
for i, l in enumerate(lines):
    w = l.split()[0]
    if header and w not in ("APPEND_TO_REGISTER", "REGISTER"):
        header = False
        cps.append(i - 1); out += [f"CX q{q} q{P + q}" for q in range(nq)]; P += nq   # checkpoint 0: inputs loaded
    out.append(l)
    if header: continue
    if w == "PUSH_CONDITION": depth += 1
    elif w == "POP_CONDITION": depth -= 1
    if depth == 0:
        k0 += 1
        if k0 % every == 0:
            cps.append(i); out += [f"CX q{q} q{P + q}" for q in range(nq)]; P += nq
pc = km.Circuit("\n".join(out) + "\n")
xreg = km.array(list(pc.register_data["x"]))
print(f"lines {len(lines)}, depth-0 boundaries {k0}, checkpoints {len(cps)}, probe qubits {P - nq}", flush=True)

if mode == "all":
    xs_all = np.arange(1, MAXX + 1, dtype=np.uint64)
else:  # spread: all small x, an even spread, and the top end
    xs_all = np.unique(np.concatenate([np.arange(1, 32769), np.linspace(1, MAXX, 32768).round(), np.arange(MAXX - 1023, MAXX + 1)]).astype(np.uint64))
B = 4096
pad = (-len(xs_all)) % B
xs_all = np.concatenate([xs_all, np.ones(pad, dtype=np.uint64)])
live = np.zeros(P - nq, dtype=bool)
sim = km.Simulator(batch_size=B, debug_print=False, counting_operations=False, seed=seed)
main_q = km.array([km.q(q) for q in range(nq)])
t0 = time.time()
for s in range(0, len(xs_all), B):
    xs = xs_all[s:s + B]
    sim.clear_for_shot()
    sim.write_across_shots(xreg, V.to_bits(xs, WIDTH))
    sim.do(pc)
    fin = sim.read_across_shots(main_q)          # control: x restored, scratch clean
    assert np.array_equal(V.from_bits(fin[:WIDTH]), xs), "x not restored"
    assert not fin[WIDTH:].any(), "scratch not clean"
    for a in range(nq, P, 8192):
        z = min(a + 8192, P)
        live[a - nq:z - nq] |= sim.read_across_shots(km.array([km.q(p) for p in range(a, z)])).any(axis=1)
print(f"simulated {len(xs_all)} shots in {time.time() - t0:.0f}s", flush=True)
L = live.reshape(len(cps), nq)
tot = L.sum(1); work = L[:, WIDTH:].sum(1); xlive = L[:, :WIDTH].sum(1)
full = np.flatnonzero(tot == nq)
print(f"max live qubits at a checkpoint: {tot.max()} of {nq}; checkpoints with all {nq} live: {len(full)} of {len(cps)}")
print(f"max live scratch qubits: {work.max()} of {nq - WIDTH}; min live x qubits: {xlive.min()} of {WIDTH}")
hist = {int(v): int((tot == v).sum()) for v in np.unique(tot)}
print("histogram (live count: checkpoints):", hist)
if len(full):
    j = int(full[0]); print(f"first all-live checkpoint: after line {cps[j]}: {lines[cps[j]]}")
json.dump({"checkpoints": [int(x) for x in cps], "live_total": tot.tolist(), "live_scratch": work.tolist(),
           "all_live_checkpoints": [int(cps[j]) for j in full], "shots": int(len(xs_all)), "mode": mode,
           "every": every, "seed": seed}, open(out_path, "w"))
