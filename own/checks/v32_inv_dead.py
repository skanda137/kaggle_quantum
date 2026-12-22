"""v32 step 5 (read-only): dead Toffolis in an invsqrt .kmb.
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
argv: <kickmix> <kmb>"""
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
            a, b, t = qs; D, cc, P = prod(a, b, [t]); A = apply([t], D, cc, K)
            tof.append((i, op, A if A is not None else P, "deg" if P is None else "P"))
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
    return dead, deg, tof

def literal(L):
    ops = []
    for l in L:
        p = l.split()
        if not p or p[0] in ("APPEND_TO_REGISTER", "REGISTER"): ops.append(None); continue
        m = IFRE.match(l); body = m.group(1) if m else l
        ops.append((body.split()[0], [int(t[1:]) for t in body.split()[1:] if re.fullmatch(r"q\d+", t)], bool(m)))
    depth = []; d = 0
    for o in ops:
        if o and o[0] == "PUSH_CONDITION": d += 1
        depth.append(d)
        if o and o[0] == "POP_CONDITION": d -= 1
    dead = []; why = collections.Counter(); cond_hmr = []
    for i, o in enumerate(ops):
        if not o or o[0] not in ("CCX", "CSWAP"): continue
        tg = [o[1][2]] if o[0] == "CCX" else o[1][1:]
        res = []
        for q0 in tg:
            q = q0; verdict = "end"
            for j in range(i + 1, len(ops)):
                oj = ops[j]
                if not oj or q not in oj[1]: continue
                name, qs, cnd = oj; pos = qs.index(q)
                if name == "SWAP" and not cnd and depth[j] == 0: q = qs[1 - pos]; continue
                if name == "HMR" and not cnd and depth[j] == 0: verdict = "reset-unread"; break
                if name == "X" or (name == "CX" and pos == 1) or (name == "CCX" and pos == 2): continue
                verdict = "read:" + name; break
            res.append(verdict)
        why["+".join(res)] += 1
        if any(v == "read:HMR" for v in res): cond_hmr.append(i)
        if all(v == "reset-unread" for v in res): dead.append((i, o[0]))
    return dead, why, cond_hmr

hdr = max(i for i, l in enumerate(L0) if l.split() and l.split()[0] in ("APPEND_TO_REGISTER", "REGISTER")) + 1
B = 100000
plant = [f"CCX q0 q1 q30", f"HMR q30 b{B}", f"CZ q0 q1 if b{B}",                       # +1 dead
         "CCX q2 q3 q31", "CX q4 q5", "CCX q2 q3 q31",                                   # +2 dead
         "CCX q6 q7 q32", "Z q32", "CCX q6 q7 q32"]                                     # 0 dead
L1 = L0[:hdr] + plant + L0[hdr:]
print("=== (A) symbolic, original file")
dA, degA, tofA = analyse(L0, True)
print("=== (A) symbolic, planted controls")
dP, _, _ = analyse(L1, True)
pl = [i for i, _ in dP if hdr <= i < hdr + len(plant)]
print(f"  planted-region dead: lines {[i - hdr for i in pl]} (expect [0, 3, 5]); dead outside planted region {len(dP) - len(pl)} (expect {len(dA)})")
assert [i - hdr for i in pl] == [0, 3, 5] and len(dP) - len(pl) == len(dA)
print("=== (B) literal, original file")
dB, why, cH = literal(L0)
print("  target-follow verdict classes (per Toffoli):", dict(why))
dBp, _, _ = literal(L1)
print(f"  planted check: literal dead in planted region {[i - hdr for i, _ in dBp if hdr <= i < hdr + len(plant)]} (expect [0]; the compute/uncompute pair is (A)-only)")
assert [i - hdr for i, _ in dBp if hdr <= i < hdr + len(plant)] == [0]
print(f"\nRESULT {sys.argv[2]}: static Toffoli-like {len(tofA)}; dead (A) {len(dA)}; dead (B) {len(dB)}; constant-control {len(degA)}")
for i, o in dA: print(f"  dead(A) line {i}: {L0[i]}")
for i, o in dB: print(f"  dead(B) line {i}: {L0[i]}")
for i, o in degA: print(f"  constant-control line {i}: {L0[i]}")
for i in cH:
    print(f"  target next touched by a conditional HMR (counted as read), line {i}: {L0[i]}; context:")
    for j in range(i, min(i + 40, len(L0))):
        print(f"      {j} {L0[j]}")
        if L0[j].startswith("HMR") and j > i: break
print(f"  in (B) not (A): {sorted(set(dB) - set(dA))}; in (A) not (B): {len(set(dA) - set(dB))}")
