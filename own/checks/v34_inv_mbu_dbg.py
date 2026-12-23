"""v34 (read-only): Toffolis that are pure uncomputes (target holds exactly a*b [+const]) -> MBU candidates. Built on v32_inv_dead.py (A).

A Toffoli is dead if its product never influences a phase or the final state: its result is discarded (HMR) or
uncomputed without being read. Two independent checks:
 (A) symbolic: each qubit value = XOR-set of atoms + constant. Atoms: inputs x_i, products (fresh per Toffoli; a
     recompute of the same product into a qubit that holds it cancels), conditional deltas (deps on what they copy). Roots = atoms
     read by a phase (Z, CZ, CCZ, Z_POW, conditional or not) or left in the final state beyond x_i. Live = closure
     of roots over deps. HMR discards the value (its outcome-dependent phase is fixed by gates on other qubits).
     Conditional HMR is treated as a conditional delta (conservative: keeps deps live). Atoms the algebra cannot
     prove cancelled at the end are roots too, so (A) is conservative: it can miss dead Toffolis, never invent one.
 (B) literal: for each CCX target / CSWAP pair, follow the qubit forward (through SWAP); the result is dead if the
     qubit is reset by an unconditional HMR before any gate reads it (control, CX source, Z/CZ/CCZ/Z_POW, CSWAP).
Positive/negative controls are planted at the start of the op stream (in memory; the file is not changed):
 +1 dead (CCX -> HMR with CZ fixup), +2 dead (compute, unrelated CX, identical uncompute), 0 dead (CCX, Z, uncompute).
argv: <kickmix> <kmb> <rate.npz>"""
import sys, io, re, collections
sys.path.insert(0, sys.argv[1])
import kickmix as km
c = km.Circuit.from_file(sys.argv[2], format="kmb")
buf = io.BytesIO(); c.to_file(buf, format="kmx"); L0 = buf.getvalue().decode().splitlines()
NQ = c.num_qubits; NX = 22
IFRE = re.compile(r"^(.*) if b(\d+)$")
TOF = {"CCX", "CCZ", "CSWAP"}

def analyse(L, verbose):
    sk = []; deps = []                       # per atom: semantic key, dependency atoms
    def new_atom(key, d): sk.append(key); deps.append(d); return len(sk) - 1
    def SK(S): return frozenset(sk[a] for a in S)
    val = {q: ((frozenset([new_atom(("x", q), frozenset())]) if q < NX else frozenset()), 0) for q in range(NQ)}
    xatom = {q: next(iter(val[q][0])) for q in range(NX)}
    bitver = collections.defaultdict(int)
    stack = []; roots = set(); n_cancel = 0
    tof = []   # (line, op, atom id deciding liveness or None, kind)
    pure = []
    def place(targets, key, d):
        """Atom with semantic key `key` XORed into all `targets`: reuse (cancel) a matching atom already there."""
        nonlocal n_cancel
        for t in targets:
            for a in val[t][0]:
                if sk[a] == key: n_cancel += 1; return a
        return new_atom(key, d)
    def prod(a, b, targets):
        (Sa, ca), (Sb, cb) = val[a] if isinstance(a, int) else a, val[b] if isinstance(b, int) else b
        if not Sa or not Sb or Sa == Sb:
            if not Sa and not Sb: return frozenset(), ca & cb, None
            if not Sa: return (Sb if ca else frozenset()), ca & cb, None
            if not Sb: return (Sa if cb else frozenset()), ca & cb, None
            return (Sa if (1 ^ ca ^ cb) else frozenset()), ca & cb, None
        key = ("P", frozenset([SK(Sa), SK(Sb)]))
        P = place(targets, key, Sa | Sb)
        D = frozenset([P])
        if cb: D = D ^ Sa
        if ca: D = D ^ Sb
        return D, ca & cb, P
    def apply(targets, D, cc, K):
        """XOR (D, cc) into targets, or m*(D, cc) under condition context K. Returns the conditional atom or None."""
        if K is None:
            for t in targets: val[t] = (val[t][0] ^ D, val[t][1] ^ cc)
            return None
        if not D and not cc: return None
        A = place(targets, ("C", K, SK(D), cc), D)
        for t in targets: val[t] = (val[t][0] ^ frozenset([A]), val[t][1])
        return A
    for i, l in enumerate(L):
        p = l.split()
        if not p or p[0] in ("APPEND_TO_REGISTER", "REGISTER"): continue
        m = IFRE.match(l); body = m.group(1) if m else l
        bp = body.split(); op = bp[0]
        if op == "PUSH_CONDITION":
            stack.append((int(m.group(2)), bitver[int(m.group(2))])); continue
        if op == "POP_CONDITION": stack.pop(); continue
        ctx = list(stack) + ([(int(m.group(2)), bitver[int(m.group(2))])] if m else [])
        K = tuple(ctx) if ctx else None
        qs = [int(t[1:]) for t in bp[1:] if re.fullmatch(r"q\d+", t)]
        if op == "X": apply([qs[0]], frozenset(), 1, K)
        elif op == "CX": apply([qs[1]], *val[qs[0]], K)
        elif op == "SWAP":
            a, b = qs
            if K is None: val[a], val[b] = val[b], val[a]
            else:
                D = val[a][0] ^ val[b][0]; cc = val[a][1] ^ val[b][1]
                apply([a], D, cc, K); apply([b], D, cc, K)
        elif op == "CCX":
            a, b, t = qs; nc0 = n_cancel; D, cc, P = prod(a, b, [t]); A = apply([t], D, cc, K)
            tof.append((i, op, A if A is not None else P, "deg" if P is None else "P"))
            if P is not None and n_cancel > nc0:
                pure.append((i, a, b, t, (len(val[t][0]), val[t][1]), K is not None))
        elif op == "CSWAP":
            cq, a, b = qs
            diff = (val[a][0] ^ val[b][0], val[a][1] ^ val[b][1])
            D, cc, P = prod(cq, diff, [a, b]); A = apply([a, b], D, cc, K)
            tof.append((i, op, A if A is not None else P, "deg" if P is None else "P"))
        elif op in ("Z", "CZ", "CCZ", "Z_POW"):
            for q in qs: roots.update(val[q][0])
            if op == "CCZ": tof.append((i, op, None, "phase"))
        elif op == "HMR":
            b = int(bp[2][1:])
            if K is None: val[qs[0]] = (frozenset(), 0)
            else: apply([qs[0]], *val[qs[0]], K)
            bitver[b] += 1
        elif op == "BIT_INVERT": bitver[int(bp[1][1:])] += 1
        elif op == "NEG": pass
        else: raise ValueError(f"unhandled op at line {i}: {l}")
    assert not stack
    bad_x = [q for q in range(NX) if val[q] != (frozenset([xatom[q]]), 0)]
    bad_s = [q for q in range(NX, NQ) if val[q] != (frozenset(), 0)]
    for q in bad_x + bad_s: roots.update(val[q][0])
    live = set(); st = list(roots)
    while st:
        a = st.pop()
        if a in live: continue
        live.add(a); st.extend(deps[a])
    dead = [(i, op) for (i, op, P, k) in tof if k == "P" and P not in live]
    deg = [(i, op) for (i, op, P, k) in tof if k == "deg"]
    if verbose:
        ids = collections.Counter(P for (_, _, P, k) in tof if k == "P")
        print(f"  Toffoli-like ops seen {len(tof)} ({dict(collections.Counter(o for _, o, _, _ in tof))}); "
              f"with product {sum(k == 'P' for *_, k in tof)}, CCZ phase {sum(k == 'phase' for *_, k in tof)}, constant-control {len(deg)}")
        print(f"  atoms {len(sk)}; cancellations (recompute of a product already in the target) {n_cancel}; "
              f"atoms shared by >1 Toffoli (compute/uncompute) {sum(v > 1 for v in ids.values())}")
        print(f"  roots {len(roots)}; live atoms {len(live)}; final-state check: x qubits not symbolically restored {bad_x}, scratch not symbolically zero {bad_s}")
    return pure


import numpy as np
R = np.load(sys.argv[3]); rate = dict(zip(R["lines"].tolist(), R["rate"].tolist()))
pure = analyse(L0, False)
tot = 0.0
for (i, a, b, t, cst, cond) in pure:
    tot += rate[i]
    print(f"  line {i}: {L0[i]:32s} target const after {cst} conditional {cond} rate {rate[i]:.4f}")
print(f"(debug: residual = (#atoms left in target, const)) uncompute CCX: {len(pure)}; expected Toffolis they cost {tot:.3f}")
