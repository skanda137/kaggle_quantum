"""Identity test: run circuit B on the exact inputs (and simulator seeds) that circuit A failed on.

argv: <kickmix_dir> <verify_submission_dqi.py> <dqi.kmb (B)> <seed_sha256 (A canonical)> <num_alt_seeds> <out.json> <salt:batch:shot>...
Inputs are derived from A's sha + salt exactly as the verifier did for A; the circuit simulated is B.

For each failing shot: rebuild its batch inputs with the verifier's own sample_shots() and the
original rng seed (inputs identical), then simulate the batch under the original simulator seed
(control, must fail) and under num_alt_seeds alternative simulator seeds. Records pass/fail of
the target shot per seed, plus failures of other shots in the batch. Official verifier imported unchanged.
"""
import hashlib
import importlib.util
import json
import sys

import numpy as np

kickmix_dir, verifier_path, kmb_path, seed_sha, n_alt, out_path = sys.argv[1:7]
targets = [t.split(":") for t in sys.argv[7:]]
n_alt = int(n_alt)
sys.path.insert(0, kickmix_dir)
import kickmix as km  # noqa: E402

_spec = importlib.util.spec_from_file_location("official_dqi_verifier", verifier_path)
V = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = V
_spec.loader.exec_module(V)

circuit = km.Circuit.from_file(kmb_path, format="kmb")
spec = V.ProblemSpecDQI.benchmark_instance()
circuit_sha = seed_sha  # inputs from circuit A
print("B canonical sha", V._circuit_sha256(circuit), "; seeding from A", seed_sha, flush=True)
syn_q, mbuc_b, anc = V.validate_registers(circuit, spec)
syn_arr, mbuc_arr = km.array(syn_q), km.array(mbuc_b)
weight_probs = V.optimal_dqi_weights(spec.m, spec.max_errors, spec.degree, spec.r) ** 2
tables = V.FieldTables(km.GF2Field(spec.degree))
B, N = V.DEFAULT_BATCH_SIZE, spec.num_shots
n_batches = N // B


def batch_seeds(salt, i):
    base = V._initial_seed(circuit_sha, salt)
    seeds = np.random.SeedSequence(base, pool_size=8).generate_state(
        8 * n_batches, dtype=np.uint64).reshape(-1, 2, 4)
    return int.from_bytes(seeds[i, 0], "little"), int.from_bytes(seeds[i, 1], "little")


def run(syndromes, mbuc, phases, sim_seed):
    sim = km.Simulator(batch_size=B, debug_print=False, counting_operations=True, seed=sim_seed)
    sim.use_same_registers_as(circuit)
    inp = V.to_bits(syndromes, spec.degree)
    sim.write_across_shots(syn_arr, inp)
    sim.write_across_shots(mbuc_arr, V.to_bits(mbuc, spec.degree))
    sim.do(circuit)
    flipped = sim.read_phase_flipped_across_shots()
    diff = sim.read_across_shots(syn_arr) ^ inp
    junk = sim.read_across_shots(anc) if len(anc) else np.zeros((0, B), dtype=bool)
    val = diff.any(axis=0) | junk.any(axis=0)
    ph = (flipped ^ phases) & ~val
    return val, ph


results = []
for salt, b, s in targets:
    b, s = int(b), int(s)
    rng_seed, sim_seed = batch_seeds(salt, b)
    syndromes, mbuc, phases = V.sample_shots(spec, tables, np.random.default_rng(rng_seed), B, weight_probs)
    alt = [int.from_bytes(hashlib.sha256(f"{sim_seed}-alt-{k}".encode()).digest(), "little")
           for k in range(n_alt)]
    rows = []
    for label, seed in [("original", sim_seed)] + [(f"alt{k:02d}", a) for k, a in enumerate(alt)]:
        val, ph = run(syndromes, mbuc, phases, seed)
        fail = bool(val[s] or ph[s])
        others = [int(x) for x in np.flatnonzero(val | ph) if int(x) != s]
        rows.append({"seed": label, "target_fails": fail,
                     "target_kind": "value" if val[s] else ("phase" if ph[s] else "pass"),
                     "other_failing_shots": others})
        print(f"{salt} b{b} s{s} {label}: target={'FAIL' if fail else 'pass'} others={others}", flush=True)
    alt_fails = sum(r["target_fails"] for r in rows[1:])
    results.append({"salt": salt, "batch": b, "shot": s, "control_fails": rows[0]["target_fails"],
                    "alt_seeds": n_alt, "alt_fails": alt_fails, "rows": rows})
    print(f"SUMMARY {salt} b{b} s{s}: control={'FAIL' if rows[0]['target_fails'] else 'pass'} "
          f"alt_fails={alt_fails}/{n_alt}", flush=True)

json.dump({"seed_sha256_A": circuit_sha, "kmb_B": kmb_path, "results": results}, open(out_path, "w"), indent=1)
