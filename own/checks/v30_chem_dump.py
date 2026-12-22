"""Dump the angle-word table and per-loader Toffoli costs of a dfthcsos submission (read-only).
argv: <verifiers_dir> <kickmix_dir> <submission_dir> <out.npz>"""
import sys, collections
import numpy as np
sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[1])
import kickmix as km
from dfthcsos.scoreinfra import circuits as C
sub = sys.argv[3]
fam = C.read_circuit_family(sub, format="kmb")
U = np.load(f"{sub}/submission.npz", allow_pickle=False)["U"]
R, B, N = U.shape
nv = 76 + R * B
print(f"R,B,N = {R},{B},{N}; vectors {nv}; circuits {len(fam)}")
costs = C.circuit_costs(fam)
words, layout, toff = C.recover_words_from_circuits(fam, num_vectors=nv, num_angles=75, shots_per_address=4, seed=0)
print(f"brot {layout.brot} J {layout.batch_size}; selection {len(layout.selection)} qubits")
print(f"mean Toffolis per address over fwd+rev: {toff:.3f}  (per pass {toff/2:.3f})")
print("k | qubits | static CCX/CCZ | instr | reaction depth")
tot = 0
for c in costs:
    tot += c["max_magic"]
    print(f"{c['k']:>2} | {c['num_qubits']:>6} | {c['max_magic']:>14} | {c['num_instructions']:>6} | {c['reaction_depth']}")
print(f"static sum per pass {tot}")
# per-circuit mean cost: simulate each circuit alone forward on every address
def mean_cost(circ):
    sim = km.Simulator(batch_size=nv, debug_print=False, seed=1, counting_operations=True)
    sim.use_same_registers_as(fam[0])
    a = np.arange(nv)
    sim.write_across_shots(layout.selection, ((a[None, :] >> np.arange(len(layout.selection))[:, None]) & 1).astype(bool))
    sim.do(circ)
    st = sim.operation_statistics()
    return st.num_toffoli_like / nv, dict(st)
ops = collections.Counter()
means = []
for k, circ in enumerate(fam):
    m, st = mean_cost(circ)
    means.append(m); ops.update({kk: v for kk, v in st.items() if isinstance(v, (int, float))})
print("per-circuit forward mean Toffolis (fresh zero words):", [round(x, 2) for x in means], "sum", round(sum(means), 2))
J, b = layout.batch_size, layout.brot
pad = np.zeros((nv, len(fam) * J), dtype=np.int64); pad[:, :75] = words
batches = pad.reshape(nv, len(fam), J)
delta = batches.copy(); delta[:, 1:] ^= batches[:, :-1]
np.savez(sys.argv[4], words=words, delta=delta, brot=b, J=J, nv=nv)
print(f"words: distinct values {len(np.unique(words))}; zero fraction {np.mean(words == 0):.3f}")
for k in range(len(fam)):
    d = delta[:, k, :]
    rows = {tuple(r) for r in d.tolist()}
    bits = np.stack([(d[:, j] >> i) & 1 for j in range(J) for i in range(b)], axis=1)
    print(f"  loader {k:>2}: distinct output rows {len(rows):>5}; nonzero rows {int((d != 0).any(1).sum()):>5}; "
          f"ones per bit mean {bits.mean():.3f}; constant bits {int((bits.min(0) == bits.max(0)).sum())}")
