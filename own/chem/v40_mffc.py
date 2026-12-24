"""v40: ceiling of AND-1 resubstitution on the loader XAGs. For each AND g, its AND-MFFC = g plus the ANDs used only
(transitively) inside g's cone. Replacing g by one new AND of existing signals saves at most |MFFC|-1 ANDs, and
MFFCs of different roots can overlap, so sum over roots of (|MFFC|-1), counted on maximal MFFCs only, bounds the total.
argv: <xag dir> (k<k>.xag from v40_xag_io.py export)"""
import sys, os, collections
D = sys.argv[1]; tot = 0; tot_and = 0
for k in range(15):
    A = []; O = []
    for line in open(os.path.join(D, f"k{k}.xag")):
        p = list(map(int, line.split()[1:])) if line[0] in "AO" else None
        if line[0] == "A":
            na = p[1]; ia = p[2:2 + na]; nb = p[3 + na]; ib = p[4 + na:4 + na + nb]
            A.append({i - 46 for i in ia + ib if i >= 46})
        else:
            O.append({i - 46 for i in p[2:] if i >= 46})
    n = len(A); users = collections.defaultdict(set)
    for g, s in enumerate(A):
        for d in s: users[d].add(("a", g))
    for o, s in enumerate(O):
        for d in s: users[d].add(("o", o))
    def mffc(g):
        m = {g}; changed = True
        while changed:
            changed = False
            for d in range(g):
                if d not in m and users[d] and all(t == "a" and u in m for t, u in users[d]) and any(d in A[u] for u in m):
                    m.add(d); changed = True
        return m
    M = {g: mffc(g) for g in range(n)}
    roots = [g for g in range(n) if not any(g in M[h] and h != g for h in range(n))]
    ceil = sum(len(M[g]) - 1 for g in roots)
    sizes = collections.Counter(len(M[g]) for g in roots)
    print(f"k{k}: ANDs {n}; maximal AND-MFFC sizes {dict(sorted(sizes.items()))}; AND-1 resub ceiling {ceil}")
    tot += ceil; tot_and += n
print(f"total ANDs {tot_and}; AND-1 resub ceiling {tot}")
