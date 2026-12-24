"""v39: decode a chemistry ANGLE_k loader (.kmx) into its XOR-AND graph and check it against the angle-word table.
Atoms: address bits a0..a10, old word bits w0..w34 (batch k-1, already in the word registers), AND nodes g0...
Each qubit holds a GF(2) form (bitmask over atoms) plus a constant. CX/X/SWAP update forms; CCX makes a new AND atom
of its two control forms and XORs it into the target; HMR resets the qubit (its value is uncomputed by measurement);
Z/CZ/NEG and conditioned phase ops are phase-only and ignored. Conditioned non-phase ops raise.
Evaluation over all care addresses must reproduce batch k in the word registers, restore the selection, clear the ancillas.
Prints per loader: ANDs, ANDs into words vs ancillas, HMR count, AND depth, the control-form weights.
argv: <angle_words npz> <k> <kmx> [more <k> <kmx> pairs]"""
import sys, collections
import numpy as np

Z = np.load(sys.argv[1], allow_pickle=False); WORDS = Z["angle_words"]; NA = WORDS.shape[0]; BROT = 7; J = 5


def decode(path):
    regs = collections.defaultdict(list); names = {}; ops = []
    for line in open(path):
        p = line.split()
        if not p or p[0].startswith("#"): continue
        if p[0] == "APPEND_TO_REGISTER": regs[p[2]].append(int(p[1][1:])); continue
        if p[0] == "REGISTER": names[p[2].strip('"')] = regs[p[1]]; continue
        ops.append(p)
    sel = names["selection"]; wq = [q for j in range(J) for q in names[f"word_{j}"]]
    assert len(sel) == 11 and len(wq) == J * BROT, (len(sel), len(wq))
    nq = 1 + max(max(int(t[1:]) for t in p[1:] if t.startswith("q")) for p in ops if any(t.startswith("q") for t in p[1:]))
    form = [0] * nq; const = [0] * nq
    for i, q in enumerate(sel): form[q] = 1 << i
    for i, q in enumerate(wq): form[q] = 1 << (11 + i)
    ands = []  # (form_a, const_a, form_b, const_b, target_is_word, depth)
    depth_of = collections.defaultdict(int); atom_depth = {}
    hmr = 0; wset = set(wq); sset = set(sel)
    for p in ops:
        op = p[0]; qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
        if "if" in p:
            assert op in ("CZ", "Z", "NEG", "CCZ"), p
            continue
        if op in ("CZ", "Z", "NEG", "CCZ"): continue
        if op == "CX": c, t = qs; form[t] ^= form[c]; const[t] ^= const[c]
        elif op == "X": (t,) = qs; const[t] ^= 1
        elif op == "SWAP": a, b = qs; form[a], form[b] = form[b], form[a]; const[a], const[b] = const[b], const[a]
        elif op == "CCX":
            a, b, t = qs
            d = 1 + max(form_depth(form[a], atom_depth), form_depth(form[b], atom_depth))
            gid = 11 + J * BROT + len(ands); atom_depth[gid] = d
            ands.append((form[a], const[a], form[b], const[b], t in wset, d))
            form[t] ^= 1 << gid
        elif op == "HMR": (t,) = qs; form[t] = 0; const[t] = 0; hmr += 1
        else: raise SystemExit(f"unhandled op {p}")
    return dict(sel=sel, wq=wq, form=form, const=const, ands=ands, hmr=hmr, nq=nq)


def form_depth(f, atom_depth):
    d = 0
    while f:
        b = f & -f; i = b.bit_length() - 1; f ^= b
        d = max(d, atom_depth.get(i, 0))
    return d


def evaluate(D, k):
    old = WORDS[:, 5 * (k - 1):5 * k] if k > 0 else np.zeros((NA, J), dtype=np.int64)
    new = WORDS[:, 5 * k:5 * k + 5]
    nat = 11 + J * BROT + len(D["ands"])
    val = np.zeros((nat, NA), dtype=np.uint8)
    addr = np.arange(NA)
    for i in range(11): val[i] = (addr >> i) & 1
    for j in range(J):
        for b in range(BROT): val[11 + j * BROT + b] = (old[:, j] >> b) & 1
    def ev(f, c):
        r = np.full(NA, c, dtype=np.uint8)
        while f:
            b = f & -f; i = b.bit_length() - 1; f ^= b; r ^= val[i]
        return r
    for n, (fa, ca, fb, cb, _, _) in enumerate(D["ands"]):
        val[11 + J * BROT + n] = ev(fa, ca) & ev(fb, cb)
    for i, q in enumerate(D["sel"]): assert np.array_equal(ev(D["form"][q], D["const"][q]), val[i]), f"selection bit {i} not restored"
    for j in range(J):
        for b in range(BROT):
            q = D["wq"][j * BROT + b]
            assert np.array_equal(ev(D["form"][q], D["const"][q]), ((new[:, j] >> b) & 1).astype(np.uint8)), f"word {j} bit {b} wrong"
    other = [q for q in range(D["nq"]) if q not in set(D["sel"]) | set(D["wq"])]
    for q in other: assert not ev(D["form"][q], D["const"][q]).any(), f"ancilla q{q} not clean"
    return val


def summary(D):
    A = D["ands"]; nw = sum(a[4] for a in A)
    dep = collections.Counter(a[5] for a in A)
    def kinds(f):
        s = ""
        if f & ((1 << 11) - 1): s += "a"
        if (f >> 11) & ((1 << 35) - 1): s += "w"
        if f >> 46: s += "g"
        return s or "0"
    ck = collections.Counter("".join(sorted([kinds(a[0]), kinds(a[2])], key=len)) for a in A)
    return f"ANDs {len(A)} (into words {nw}, into ancillas {len(A) - nw}); HMR {D['hmr']}; depth {dict(sorted(dep.items()))}; control kinds {dict(ck)}"


if __name__ == "__main__":
    args = sys.argv[2:]
    for i in range(0, len(args), 2):
        k, path = int(args[i]), args[i + 1]
        D = decode(path); evaluate(D, k)
        print(f"k{k} {path.split('/')[-1]}: OK on {NA} addresses; {summary(D)}", flush=True)
