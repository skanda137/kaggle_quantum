"""v40b: global 2 -> 1 and 3 -> 2 AND merge search on the chemistry loaders, exact on the care set.
Signals on the care set C_k (2438 patterns, v40_xag_io.care): constant, 46 inputs, features F (ANDs used by other ANDs),
output ANDs P (used by no AND). All signals are linearly independent on C_k (v40 gate 2), so every PO has a unique
expression and U(p) = set of POs that contain p.
Merge of p_i, p_j into one new AND q = u*v (u, v in span(const, inputs, F)) keeps every PO in span iff
U(p_i) == U(p_j) and q = p_i + p_j  (mod S),  S = span(const, inputs, F, P minus {p_i, p_j}).
For fixed u the condition is linear in v: t = p_i + p_j must lie in span(S, u*l for l in the basis of const+inputs+F).
3 -> 2: three output ANDs with U1 ^ U2 = U3 (usage as 35-bit vectors) can be replaced by two new ANDs iff two of
the three pair sums are each a single AND mod S (S without all three).
Candidates u: the operand forms of p_i and p_j and their pairwise XORs (with complements), then every operand form of
the loader, then every single basis signal.
argv: <submission.npz> <xag dir> <out.json> <k>...   (checkpoint: one json line per finished loader in <out.json>)"""
import sys, os, json, time, itertools
import numpy as np

NPZ, XDIR, OUT = sys.argv[1:4]; KS = [int(k) for k in sys.argv[4:]]
# v40_xag_io runs its CLI at import; execute only its helper part (everything before the CLI block)
IO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v40_xag_io.py")
sys.argv = [sys.argv[0], "check", NPZ]
G = {"__file__": IO}; exec(compile(open(IO).read().split("\nif MODE == ")[0], IO, "exec"), G)
care = G["care"]


def pack(v):
    return int.from_bytes(np.packbits(v.astype(np.uint8), bitorder="little").tobytes(), "little")


class Echelon:
    def __init__(self, vecs=()):
        self.b = {}
        for v in vecs: self.add(v)
    def reduce(self, x):
        b = self.b
        while x:
            h = x.bit_length() - 1
            y = b.get(h)
            if y is None: return x
            x ^= y
        return 0
    def add(self, x):
        x = self.reduce(x)
        if x: self.b[x.bit_length() - 1] = x
        return x
    def copy(self):
        e = Echelon(); e.b = dict(self.b); return e


def load(k):
    A = []; O = []
    for line in open(os.path.join(XDIR, f"k{k}.xag")):
        p = list(map(int, line.split()[1:]))
        if line[0] == "A":
            na = p[1]; ia = p[2:2 + na]; nb = p[3 + na]; ib = p[4 + na:4 + na + nb]
            A.append(((p[0], tuple(ia)), (p[2 + na], tuple(ib))))
        else:
            O.append((p[0], set(p[2:])))
    return A, O


def run(k):
    t0 = time.time()
    A, O = load(k); inp, want = care(k); P = inp.shape[1]; ONE = (1 << P) - 1
    atom = [pack(inp[i]) for i in range(inp.shape[0])]
    def form(c, ids):
        r = ONE if c else 0
        for i in ids: r ^= atom[i]
        return r
    ops = []
    for (ca, ia), (cb, ib) in A:
        a, b = form(ca, ia), form(cb, ib); ops.append((a, b)); atom.append(a & b)
    n_in = inp.shape[0]; n = len(A)
    used_by_and = set(i - n_in for (_, ia), (_, ib) in A for i in ia + ib if i >= n_in)
    feats = [g for g in range(n) if g in used_by_and]; outs = [g for g in range(n) if g not in used_by_and]
    U = {g: frozenset(b for b, (_, ids) in enumerate(O) if n_in + g in ids) for g in outs}
    col = {g: sum(1 << b for b in U[g]) for g in outs}; inv = {}
    for g in outs: inv.setdefault(col[g], []).append(g)
    moves = [((i, j), [(i, j)], 1) for c, gs in inv.items() for i, j in itertools.combinations(gs, 2)]
    for i, j in itertools.combinations(outs, 2):
        for h in inv.get(col[i] ^ col[j], []):
            if h > j: moves.append(((i, j, h), [(i, j), (i, h), (j, h)], 2))
    B1 = [ONE] + atom[:n_in] + [atom[n_in + g] for g in feats]
    base = Echelon(B1)
    pool_all = sorted({x for a, b in ops for x in (a, b, a ^ ONE, b ^ ONE)} | set(B1) - {0, ONE})
    found = []; tested = 0

    def single_product(S, t, i, j):
        """Is t (already reduced mod S, nonzero) = u*v mod S for some u, v in span(B1)?"""
        nonlocal tested
        (a, b), (c, d) = ops[i], ops[j]
        local = [a, b, c, d, a ^ c, a ^ d, b ^ c, b ^ d]
        local = local + [x ^ ONE for x in local]
        for u in itertools.chain(local, pool_all):
            if u == 0 or u == ONE: continue
            tested += 1
            E = Echelon()
            for l in B1:
                r = S.reduce(u & l)
                if r: E.add(r)
            if E.reduce(t) == 0: return True
        return False

    for R, sums, need in moves:
        S = base.copy()
        for g in outs:
            if g not in R: S.add(atom[n_in + g])
        ok = 0; fail = 0
        for i, j in sums:
            t = S.reduce(atom[n_in + i] ^ atom[n_in + j])
            if t == 0 or single_product(S, t, i, j): ok += 1
            else: fail += 1
            if ok >= need or fail > len(sums) - need: break
        if ok >= need:
            found.append(dict(R=list(R), saves=1)); print(f"  k{k} MERGE {R}", flush=True)
    groups = inv; pairs = moves
    rec = dict(k=k, ands=n, features=len(feats), outputs=len(outs), groups=len(groups),
               pairs=len(pairs), candidates_tested=tested, merges=found, seconds=round(time.time() - t0, 1))
    print(f"k{k}: ANDs {n} features {len(feats)} outputs {len(outs)}; distinct usage cols {len(groups)}; moves "
          f"{len(pairs)}; candidates {tested}; merges {len(found)}; {rec['seconds']} s", flush=True)
    return rec


done = set()
if os.path.exists(OUT):
    for line in open(OUT): done.add(json.loads(line)["k"])
for k in KS:
    if k in done: print(f"k{k}: done earlier"); continue
    rec = run(k)
    with open(OUT, "a") as fh: fh.write(json.dumps(rec) + "\n")
