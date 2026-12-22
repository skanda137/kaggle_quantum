"""Symbolically decode a loader into its XAG over atoms (address bits, old word bits, AND nodes). argv: <kmx> """
import sys, collections
lines = [l.split() for l in open(sys.argv[1]) if l.strip()]
NQ = 128
# state[q] = (frozenset of atom ids, const)
def atom_name(a):
    return a
state = {}
for q in range(11): state[q] = (frozenset([f"a{q}"]), 0)
for q in range(11, 46): state[q] = (frozenset([f"w{q-11}"]), 0)
for q in range(46, NQ): state[q] = (frozenset(), 0)
ands = []   # (id, ctrl1 form, ctrl2 form, target qubit, target class)
def fmt(s):
    atoms, c = s
    names = sorted(atoms, key=lambda x: (x[0], int(x[1:]) if x[1:].isdigit() else 0))
    return ("1+" if c else "") + "+".join(names) if names else str(c)
for p in lines:
    op = p[0]
    if op in ("APPEND_TO_REGISTER", "REGISTER"): continue
    qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
    if op == "CX":
        c, t = qs; s1, s2 = state[c], state[t]; state[t] = (s1[0] ^ s2[0], s1[1] ^ s2[1])
    elif op == "X":
        (t,) = qs; s = state[t]; state[t] = (s[0], s[1] ^ 1)
    elif op == "CCX":
        a, b, t = qs
        nid = f"g{len(ands)}"
        ands.append((nid, state[a], state[b], t))
        s = state[t]; state[t] = (s[0] ^ frozenset([nid]), s[1])
    elif op in ("HMR", "CZ", "Z", "SWAP"):
        pass
    else:
        print("unhandled", op); break
def kinds(s):
    return collections.Counter(x[0] for x in s[0])
print(f"{len(ands)} AND nodes")
anc_ands = [x for x in ands if x[3] >= 46]; out_ands = [x for x in ands if 11 <= x[3] < 46]
print(f"into ancillas {len(anc_ands)}, into words {len(out_ands)}")
def summarize(group, label, show=12):
    sz = collections.Counter(); comp = collections.Counter()
    for nid, s1, s2, t in group:
        for s in (s1, s2):
            sz[len(s[0])] += 1
            comp[tuple(sorted(kinds(s).items()))] += 1
    print(f"\n{label}: control linear-form sizes {dict(sorted(sz.items()))}")
    print("  control compositions (atom kinds -> count), top:", comp.most_common(10))
    for nid, s1, s2, t in group[:show]:
        print(f"   {nid} = ({fmt(s1)}) * ({fmt(s2)}) -> q{t}")
summarize(anc_ands, "ANDs into ancillas")
summarize(out_ands, "ANDs into words")
# final word contents
print("\nfinal word linear forms (atom kinds):")
for q in range(11, 20):
    print(f"  w{q-11}: {dict(kinds(state[q]))}  size {len(state[q][0])}")
# ancilla nesting: which ands use ancilla atoms
uses = collections.Counter()
for nid, s1, s2, t in ands:
    k = kinds(s1) + kinds(s2)
    uses["uses g"] += 1 if k.get("g") else 0
    uses["uses w"] += 1 if k.get("w") else 0
print("\nANDs whose controls use earlier AND nodes:", uses["uses g"], "; use word atoms:", uses["uses w"])
