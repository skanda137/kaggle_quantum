"""Classical EEA-degeneracy scan over all verifier shots (pre-registered events E1..E6, see results.md).

argv: <kickmix_dir> <verify_submission_dqi.py> <dqi.kmb> <out.json> <salts,comma,separated> <salt:batch:shot>...

Shots are regenerated with the official verifier's own sample_shots() and seed derivation
(module imported unchanged). The circuit hash is the file sha256 (the survey confirmed the
canonical serialization equals the file on every salt), so the circuit is not loaded.
EEA partial-quotient degrees on (x^70, S(x)) are computed as Berlekamp-Massey length jumps on
the reversed sequence S_69..S_0, vectorized over shots.
"""
import hashlib
import importlib.util
import json
import sys

import numpy as np

kickmix_dir, verifier_path, kmb_path, out_path, salts_arg = sys.argv[1:6]
salts = salts_arg.split(",")
fail_targets = {(s, int(b) * 256 + int(k)) for s, b, k in (t.split(":") for t in sys.argv[6:])}
sys.path.insert(0, kickmix_dir)
import kickmix as km  # noqa: E402

_spec = importlib.util.spec_from_file_location("official_dqi_verifier", verifier_path)
V = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = V
_spec.loader.exec_module(V)

spec = V.ProblemSpecDQI.benchmark_instance()
tables = V.FieldTables(km.GF2Field(spec.degree))
LOG, EXP, ORD = tables.log, tables.antilog, tables.order
weight_probs = V.optimal_dqi_weights(spec.m, spec.max_errors, spec.degree, spec.r) ** 2
file_sha = hashlib.sha256(open(kmb_path, "rb").read()).hexdigest()
B, N = V.DEFAULT_BATCH_SIZE, spec.num_shots
n_batches = N // B


class RecordingRng:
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


def gmul(a, b):
    r = EXP[(LOG[a] + LOG[b]) % ORD]
    return np.where((a == 0) | (b == 0), 0, r)


def ginv(a):
    return EXP[(-LOG[a]) % ORD]


def bm_jumps(seq):
    """Vectorized Berlekamp-Massey. Returns final L, max length jump, count of jumps >= 2."""
    n_shots, n = seq.shape
    T = n // 2 + 2
    C = np.zeros((n_shots, T + 1), dtype=np.int64); C[:, 0] = 1
    Bp = C.copy()
    L = np.zeros(n_shots, dtype=np.int64)
    m = np.ones(n_shots, dtype=np.int64)
    bb = np.ones(n_shots, dtype=np.int64)
    maxjump = np.zeros(n_shots, dtype=np.int64)
    njump2 = np.zeros(n_shots, dtype=np.int64)
    k = np.arange(T + 1)[None, :]
    for r in range(n):
        d = seq[:, r].copy()
        for i in range(1, min(r, T) + 1):
            d ^= gmul(C[:, i], seq[:, r - i])
        nz = d != 0
        coef = gmul(d, ginv(np.where(nz, bb, 1)))
        idx = k - m[:, None]
        shifted = np.where(idx >= 0, np.take_along_axis(Bp, np.clip(idx, 0, T), axis=1), 0)
        newC = C ^ gmul(coef[:, None], shifted)
        change = nz & (2 * L <= r)
        jump = r + 1 - 2 * L
        maxjump = np.where(change, np.maximum(maxjump, jump), maxjump)
        njump2 += change & (jump >= 2)
        Bp = np.where(change[:, None], C, Bp)
        bb = np.where(change, d, bb)
        L = np.where(change, r + 1 - L, L)
        C = np.where(nz[:, None], newC, C)
        m = np.where(change, 1, m + 1)
    return L, maxjump, njump2


EVENTS = ["E1", "E2", "E3", "E4", "E5", "E6"]
totals = {e: 0 for e in EVENTS}
flagged = {e: [] for e in EVENTS}
fail_rows = []
per_salt = []
sanity_bad = 0
for salt in salts:
    base = V._initial_seed(file_sha, salt)
    seeds = np.random.SeedSequence(base, pool_size=8).generate_state(
        8 * n_batches, dtype=np.uint64).reshape(-1, 2, 4)
    syn_all = np.zeros((N, spec.n), dtype=np.int64)
    w_all = np.zeros(N, dtype=np.int64)
    xor_all = np.zeros(N, dtype=np.int64)
    for i in range(n_batches):
        rec = RecordingRng(np.random.default_rng(int.from_bytes(seeds[i, 0], "little")))
        syndromes, _, _ = V.sample_shots(spec, tables, rec, B, weight_probs)
        weights = rec.calls[0]
        syn_all[i * B:(i + 1) * B] = syndromes
        w_all[i * B:(i + 1) * B] = weights
        it = iter(rec.calls[2:])
        for shot in np.flatnonzero(weights):
            next(it)
            xor_all[i * B + shot] = np.bitwise_xor.reduce(next(it))
    L, maxjump, njump2 = bm_jumps(syn_all[:, ::-1].copy())
    sanity_bad += int((L != w_all).sum())
    pos = w_all > 0
    ev = {
        "E1": pos & (maxjump >= 2),
        "E2": pos & (maxjump >= 3),
        "E3": pos & (njump2 >= 2),
        "E4": pos & (syn_all[:, 69] == 0),
        "E5": pos & (syn_all[:, 69] == 0) & (syn_all[:, 68] == 0),
        "E6": pos & (xor_all == 0),
    }
    row = {"salt": salt, "sanity_L_ne_w": int((L != w_all).sum())}
    for e in EVENTS:
        idx = np.flatnonzero(ev[e])
        totals[e] += len(idx); row[e] = len(idx)
        if len(flagged[e]) < 3000:
            flagged[e] += [(salt, int(g)) for g in idx[:3000]]
    for s, g in fail_targets:
        if s == salt:
            fail_rows.append({"salt": s, "global_shot": g, "weight": int(w_all[g]),
                              "maxjump": int(maxjump[g]), "njump2": int(njump2[g]),
                              "S69": int(syn_all[g, 69]), "S68": int(syn_all[g, 68]),
                              "xor_vals": int(xor_all[g]),
                              **{e: bool(ev[e][g]) for e in EVENTS}})
    per_salt.append(row)
    print(json.dumps(row), flush=True)

hits = {e: sum(1 for f in fail_rows if f[e]) for e in EVENTS}
print("SANITY final BM length != weight:", sanity_bad)
print("TOTALS over", len(salts) * N, "shots:", totals)
print("FAILING SHOTS FLAGGED:", hits, "of", len(fail_rows))
for f in fail_rows:
    print("FAIL", json.dumps(f))
json.dump({"file_sha256": file_sha, "salts": salts, "totals": totals, "failing_hits": hits,
           "failing": fail_rows, "per_salt": per_salt, "sanity_bad": sanity_bad,
           "flagged_rare": {e: flagged[e] for e in EVENTS if totals[e] <= 3000}},
          open(out_path, "w"), indent=1)
