"""v40 gate step 2 and step 3: reachable input patterns of each chemistry loader, and the XAG round trip on them.
The official verifier runs circuit k forward on (a, batch k-1 of row a) and expects batch k, then runs the SAME circuit
again in the reverse traversal on (a, batch k of row a) and expects batch k-1 (circuits.py recover_words_from_circuits).
So loader k must map inputs (a, w) -> w XOR delta_k(a) on the care set
  C_k = {(a, W_{k-1}(a))} U {(a, W_k(a))},  a in 0 .. 1218,  W_{-1} = 0.
For each loader: distinct patterns over the 46 AND-network inputs (11 address bits + 35 word bits), forward and reverse
round trip of the decoded XAG (v39_xag.decode), and the cheapest don't-care test: ANDs whose value vector over C_k lies
in the GF(2) span of the constant, the 46 inputs and the earlier ANDs (such an AND can be replaced by CX gates).
argv: <submission.npz> <kmx dir with new_<k>.kmx> <out.json>"""
import sys, json, os
import numpy as np

sys.argv, ARGS = sys.argv[:2], sys.argv[1:]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "checks"))
import v39_xag as X  # noqa: E402  (reads argv[1] = the npz)

NPZ, KDIR, OUT = ARGS
WORDS, NA, J, BROT = X.WORDS, X.NA, X.J, X.BROT
K = WORDS.shape[1] // J


def batch(k):
    return WORDS[:, J * k:J * k + J] if k >= 0 else np.zeros((NA, J), dtype=np.int64)


def pattern_bits(old):
    """(46, NA) uint8 input bits: address then the 35 word bits."""
    v = np.zeros((11 + J * BROT, NA), dtype=np.uint8); addr = np.arange(NA)
    for i in range(11): v[i] = (addr >> i) & 1
    for j in range(J):
        for b in range(BROT): v[11 + j * BROT + b] = (old[:, j] >> b) & 1
    return v


def run(D, old, new):
    """Evaluate the XAG on inputs (a, old); assert words == new, selection kept, ancillas clean. Returns atom values."""
    nat = 11 + J * BROT + len(D["ands"])
    val = np.zeros((nat, NA), dtype=np.uint8); val[:11 + J * BROT] = pattern_bits(old)
    def ev(f, c):
        r = np.full(NA, c, dtype=np.uint8)
        while f:
            b = f & -f; i = b.bit_length() - 1; f ^= b; r ^= val[i]
        return r
    for n, (fa, ca, fb, cb, _, _) in enumerate(D["ands"]):
        val[11 + J * BROT + n] = ev(fa, ca) & ev(fb, cb)
    for i, q in enumerate(D["sel"]):
        if not np.array_equal(ev(D["form"][q], D["const"][q]), val[i]): raise SystemExit(f"selection bit {i} not restored")
    for j in range(J):
        for b in range(BROT):
            q = D["wq"][j * BROT + b]
            if not np.array_equal(ev(D["form"][q], D["const"][q]), ((new[:, j] >> b) & 1).astype(np.uint8)):
                raise SystemExit(f"word {j} bit {b} wrong")
    for q in range(D["nq"]):
        if q in set(D["sel"]) | set(D["wq"]): continue
        if ev(D["form"][q], D["const"][q]).any(): raise SystemExit(f"ancilla q{q} not clean")
    return val


def redundant_ands(vals, n_in, n_and):
    """Indices of ANDs whose care-set vector is in span(1, inputs, earlier ANDs). vals: (n_in+n_and, P) uint8."""
    P = vals.shape[1]; words = (P + 63) // 64
    def pack(v):
        b = np.zeros(words * 64, dtype=np.uint8); b[:P] = v
        return int.from_bytes(np.packbits(b, bitorder="little").tobytes(), "little")
    basis = {}  # pivot bit -> vector (reduced echelon by highest bit)
    def reduce(x):
        while x:
            h = x.bit_length() - 1
            if h not in basis: return x
            x ^= basis[h]
        return 0
    def add(x):
        x = reduce(x)
        if x: basis[x.bit_length() - 1] = x
        return x != 0
    add(pack(np.ones(P, dtype=np.uint8)))
    for i in range(n_in): add(pack(vals[i]))
    red = []
    for n in range(n_and):
        if not add(pack(vals[n_in + n])): red.append(n)
    return red, len(basis)


def main():
    out = {"npz": NPZ, "num_vectors": int(NA), "loaders": []}
    tot_and = tot_red = 0
    for k in range(K):
        D = X.decode(os.path.join(KDIR, f"new_{k}.kmx"))
        fwd_in, fwd_out = batch(k - 1), batch(k)
        vf = run(D, fwd_in, fwd_out)            # forward traversal
        vr = run(D, fwd_out, fwd_in)            # reverse traversal: same circuit on batch k must give batch k-1
        pf = {(a, tuple(fwd_in[a])) for a in range(NA)}; pr = {(a, tuple(fwd_out[a])) for a in range(NA)}
        same = int(np.sum(np.all(fwd_in == fwd_out, axis=1)))
        n_in = 11 + J * BROT; n_and = len(D["ands"])
        vals = np.concatenate([vf, vr], axis=1)
        # keep each distinct input pattern once (patterns equal in both traversals have identical atom values)
        _, keep = np.unique(vals[:n_in].T, axis=0, return_index=True)
        vals = vals[:, np.sort(keep)]
        red, rank = redundant_ands(vals, n_in, n_and)
        used_w = sum(1 for a in D["ands"] if ((a[0] | a[2]) >> 11) & ((1 << 35) - 1))
        rec = dict(k=k, ands=n_and, patterns_fwd=len(pf), patterns_rev=len(pr), patterns_union=len(pf | pr),
                   care_columns=int(vals.shape[1]), addresses_delta_zero=same, ands_reading_word_bits=used_w,
                   span_rank=rank, redundant_ands=red)
        out["loaders"].append(rec); tot_and += n_and; tot_red += len(red)
        print(f"k{k}: ANDs {n_and}, patterns fwd {len(pf)} rev {len(pr)} union {len(pf | pr)} "
              f"(delta=0 at {same} addresses); ANDs reading word bits {used_w}; span rank {rank}; "
              f"redundant ANDs {len(red)} {red[:10]}", flush=True)
    out["total_ands"] = tot_and; out["total_redundant"] = tot_red
    print(f"total ANDs {tot_and}, linearly redundant on the care set {tot_red}", flush=True)
    json.dump(out, open(OUT + ".tmp", "w"), indent=1); os.replace(OUT + ".tmp", OUT)


main()
