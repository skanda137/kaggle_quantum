"""v40 step 3/4: export the 15 chemistry loaders as combinational XAGs for mockturtle, and check mockturtle's output
networks on the care set.
XAG: 46 PIs (ids 0..10 address bits, 11..45 word bits as found in the word registers), one AND per CCX of the loader
(id 46+t), operands are XOR forms over earlier ids; 35 POs = the final form of each word qubit (word j bit b at j*7+b).
Care set of loader k: the 2438 inputs the official verifier applies (forward: words = batch k-1; reverse traversal:
words = batch k); the PO values must be batch k resp. batch k-1 there.
Files per loader: k<k>.xag ("A ca na ids.. cb nb ids.." per AND, "O c n ids.." per PO), k<k>.pat (46 hex lines, bit p =
pattern p; patterns 0..1218 forward, 1219..2437 reverse, 2 zero padding bits).
Network dumps written by v40_mt (lines "N id AND|XOR f0 c0 f1 c1", "P f c"; ids 1..46 = PIs, 0 = constant) are
checked with mode check.
argv: export <submission.npz> <kmx dir> <out dir>
      check  <submission.npz> <k> <dump>..."""
import sys, os
import numpy as np

MODE = sys.argv[1]; sys.argv = [sys.argv[0]] + sys.argv[2:]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "checks"))
import v39_xag as X  # noqa: E402

WORDS, NA, J, BROT = X.WORDS, X.NA, X.J, X.BROT
NIN = 11 + J * BROT


def batch(k):
    return WORDS[:, J * k:J * k + J] if k >= 0 else np.zeros((NA, J), dtype=np.int64)


def bits_of(old):
    v = np.zeros((NIN, NA), dtype=np.uint8); addr = np.arange(NA)
    for i in range(11): v[i] = (addr >> i) & 1
    for j in range(J):
        for b in range(BROT): v[11 + j * BROT + b] = (old[:, j] >> b) & 1
    return v


def care(k):
    """(46, 2438) inputs and (35, 2438) required outputs."""
    a, b = batch(k - 1), batch(k)
    return np.concatenate([bits_of(a), bits_of(b)], 1), np.concatenate([bits_of(b)[11:], bits_of(a)[11:]], 1)


def ids(f):
    out = []
    while f:
        b = f & -f; out.append(b.bit_length() - 1); f ^= b
    return out


def export(npz, kdir, odir):
    os.makedirs(odir, exist_ok=True)
    for k in range(WORDS.shape[1] // J):
        D = X.decode(os.path.join(kdir, f"new_{k}.kmx"))
        lines = []
        for fa, ca, fb, cb, _, _ in D["ands"]:
            ia, ib = ids(fa), ids(fb)
            lines.append(" ".join(map(str, ["A", ca, len(ia), *ia, cb, len(ib), *ib])))
        for q in D["wq"]:
            io = ids(D["form"][q]); lines.append(" ".join(map(str, ["O", D["const"][q], len(io), *io])))
        open(os.path.join(odir, f"k{k}.xag"), "w").write("\n".join(lines) + "\n")
        inp, _ = care(k); P = inp.shape[1]; nb = ((P + 3) // 4) * 4
        with open(os.path.join(odir, f"k{k}.pat"), "w") as fh:
            for i in range(NIN):
                v = np.zeros(nb, dtype=np.uint8); v[:P] = inp[i]
                fh.write(format(int.from_bytes(np.packbits(v, bitorder="little").tobytes(), "little"), f"0{nb // 4}x") + "\n")
        print(f"k{k}: {len(D['ands'])} ANDs, {len(D['wq'])} POs, {P} care patterns", flush=True)


def check(k, dump):
    inp, want = care(k); P = inp.shape[1]
    val = {0: np.zeros(P, dtype=np.uint8)}
    for i in range(NIN): val[1 + i] = inp[i]
    pos = []; n_and = n_xor = 0
    for line in open(dump):
        p = line.split()
        if p[0] == "N":
            f0, c0, f1, c1 = int(p[3]), int(p[4]), int(p[5]), int(p[6])
            x, y = val[f0] ^ c0, val[f1] ^ c1
            if p[2] == "AND": val[int(p[1])] = x & y; n_and += 1
            else: val[int(p[1])] = x ^ y; n_xor += 1
        elif p[0] == "P": pos.append(val[int(p[1])] ^ int(p[2]))
    assert len(pos) == want.shape[0], (len(pos), want.shape)
    bad = sum(int(not np.array_equal(pos[i], want[i])) for i in range(len(pos)))
    print(f"k{k} {os.path.basename(dump)}: ANDs {n_and}, XORs {n_xor}; care-set outputs wrong {bad} of {len(pos)}", flush=True)
    return bad


if MODE == "export":
    export(*sys.argv[1:4])
elif MODE == "check":
    k = int(sys.argv[2]); bad = sum(check(k, d) for d in sys.argv[3:])
    if bad: raise SystemExit(1)
else:
    raise SystemExit(f"unknown mode {MODE}")
