"""Per-shot failure details for the official DQI verifier, on the same seeds it uses.

argv: <kickmix_dir> <verify_submission_dqi.py> <dqi.kmb> <salt> <out.json>

The official verifier module is imported unchanged (by path) and its own functions are used
for sampling, seeding, field tables and register validation. The batch loop below mirrors
verify()'s seed derivation and simulation steps, but keeps the per-shot masks instead of
summing them. A RecordingRng passed to the verifier's sample_shots() records the error
pattern (weight, positions, values) it draws, without changing the draws.
Gate: per-salt totals must equal the official verifier's totals, or the output is discarded.
"""
import hashlib
import importlib.util
import json
import sys
import time

import numpy as np

kickmix_dir, verifier_path, kmb_path, salt, out_path = sys.argv[1:6]
sys.path.insert(0, kickmix_dir)
import kickmix as km  # noqa: E402

_spec = importlib.util.spec_from_file_location("official_dqi_verifier", verifier_path)
V = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = V  # dataclasses resolve annotations via sys.modules
_spec.loader.exec_module(V)


class RecordingRng:
    """Delegates to a numpy Generator and records every choice()/integers() result in order."""

    def __init__(self, rng):
        self.rng, self.calls = rng, []

    def choice(self, *a, **k):
        r = self.rng.choice(*a, **k)
        self.calls.append(r)
        return r

    def integers(self, *a, **k):
        r = self.rng.integers(*a, **k)
        self.calls.append(r)
        return r


t0 = time.time()
circuit = km.Circuit.from_file(kmb_path, format="kmb")
spec = V.ProblemSpecDQI.benchmark_instance()
if "Z_POW" in circuit.operation_statistics():
    sys.exit("Z_POW present")
file_sha = hashlib.sha256(open(kmb_path, "rb").read()).hexdigest()
circuit_sha = V._circuit_sha256(circuit)
syn_q, mbuc_b, anc = V.validate_registers(circuit, spec)
syn_arr, mbuc_arr = km.array(syn_q), km.array(mbuc_b)
syn_set = set(syn_q)
anc_ids = [k for k in range(circuit.num_qubits) if km.q(k) not in syn_set]
weight_probs = V.optimal_dqi_weights(spec.m, spec.max_errors, spec.degree, spec.r) ** 2
tables = V.FieldTables(km.GF2Field(spec.degree))
base_seed = V._initial_seed(circuit_sha, salt)
B, N = V.DEFAULT_BATCH_SIZE, spec.num_shots
starts = range(0, N, B)
seeds = np.random.SeedSequence(base_seed, pool_size=8).generate_state(
    8 * len(starts), dtype=np.uint64).reshape(-1, 2, 4)

weight_hist = np.zeros(spec.max_errors + 1, dtype=np.int64)
value_total = phase_total = 0
fails = []
for i, start in enumerate(starts):
    rng_seed = int.from_bytes(seeds[i, 0], "little")
    sim_seed = int.from_bytes(seeds[i, 1], "little")
    rec = RecordingRng(np.random.default_rng(rng_seed))
    syndromes, mbuc, phases = V.sample_shots(spec, tables, rec, B, weight_probs)
    weights = rec.calls[0]
    weight_hist += np.bincount(weights, minlength=len(weight_hist))
    pattern = {}
    it = iter(rec.calls[2:])  # calls[1] is the MBUC draw; then (positions, values) per nonzero-weight shot
    for shot in np.flatnonzero(weights):
        pattern[int(shot)] = (next(it), next(it))

    sim = km.Simulator(batch_size=B, debug_print=False, counting_operations=True, seed=sim_seed)
    sim.use_same_registers_as(circuit)
    inp = V.to_bits(syndromes, spec.degree)
    sim.write_across_shots(syn_arr, inp)
    sim.write_across_shots(mbuc_arr, V.to_bits(mbuc, spec.degree))
    sim.do(circuit)
    flipped = sim.read_phase_flipped_across_shots()
    diff = sim.read_across_shots(syn_arr) ^ inp
    junk = sim.read_across_shots(anc) if len(anc) else np.zeros((0, B), dtype=bool)
    val_err = diff.any(axis=0) | junk.any(axis=0)
    ph_err = (flipped ^ phases) & ~val_err
    value_total += int(val_err.sum())
    phase_total += int(ph_err.sum())

    for shot in np.flatnonzero(val_err | ph_err):
        shot = int(shot)
        pos, vals = pattern.get(shot, (np.zeros(0, np.int64), np.zeros(0, np.int64)))
        dirty = [anc_ids[int(r)] for r in np.flatnonzero(junk[:, shot])]
        f = {
            "batch": i, "shot": shot, "global_shot": start + shot,
            "kind": "value" if val_err[shot] else "phase",
            "weight": int(weights[shot]),
            "positions": [int(x) for x in pos], "values": [int(x) for x in vals],
            "mbuc_at_positions": [int(x) for x in mbuc[shot, pos]] if len(pos) else [],
            "expected_phase": bool(phases[shot]), "got_phase": bool(flipped[shot]),
            "bad_syndrome_regs": sorted({int(r) // spec.degree for r in np.flatnonzero(diff[:, shot])}),
            "num_bad_syndrome_bits": int(diff[:, shot].sum()),
            "num_dirty_ancilla": len(dirty), "dirty_ancilla_qubits": dirty[:64],
        }
        fails.append(f)
        print(f"FAIL batch={i} shot={shot} kind={f['kind']} weight={f['weight']} "
              f"bad_S={f['bad_syndrome_regs']} dirty_anc={len(dirty)}", flush=True)

summary = {
    "salt": salt, "file_sha256": file_sha, "circuit_sha256": circuit_sha,
    "canonical_equals_file": circuit_sha == file_sha,
    "shots": N, "value_errors": value_total, "phase_errors": phase_total,
    "weight_hist": weight_hist.tolist(),
    "mean_weight": float(np.arange(len(weight_hist)) @ weight_hist / N),
    "failures": fails, "minutes": round((time.time() - t0) / 60, 1),
}
json.dump(summary, open(out_path, "w"), indent=1)
print(f"DONE salt={salt} value={value_total} phase={phase_total} minutes={summary['minutes']}", flush=True)
