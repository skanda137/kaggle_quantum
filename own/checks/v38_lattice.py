"""v38: is the real-valued LP exact for phases that only matter mod 1 turn?
Each probed shot x has a 0/1 pattern p(x) = (v_0..v_32, 1). A mod-1 solution has E + L(p) = n(p) + small with n integer.
If the integer row lattice R spanned by the distinct patterns is Z^34, every such n is m.p for an integer vector m, so
the solution is a real-LP solution after shifting angles by whole turns (a whole turn is the same gate).
This script builds the Hermite normal form of R exactly (Python ints) and stops once R = Z^34 (34 unit pivots).
argv: <probe.npz> <expected kmb sha256 prefix>"""
import sys
import numpy as np

P = np.load(sys.argv[1]); sha = str(P["kmb_sha256"])
if not sha.startswith(sys.argv[2]): raise SystemExit(f"probe sha {sha} does not start with {sys.argv[2]}")
K = len(P["rot_angles"]); D = K + 1
pats, cnt = np.unique(P["V"], return_counts=True)
print(f"kmb {sha}; shots {len(P['V']):,}; distinct patterns {len(pats):,}")


def egcd(a, b):
    if b == 0: return (a, 1, 0) if a >= 0 else (-a, -1, 0)
    g, x, y = egcd(b, a % b); return g, y, x - (a // b) * y


B = {}  # pivot column -> row (list of ints), echelon form
order = np.argsort(-cnt)  # common patterns first
for n_seen, i in enumerate(order, 1):
    p = int(pats[i]); v = [(p >> j) & 1 for j in range(K)] + [1]
    for c in range(D):
        if v[c] == 0: continue
        if c not in B:
            B[c] = v if v[c] > 0 else [-t for t in v]; break
        b = B[c]
        if v[c] % b[c] == 0:
            q = v[c] // b[c]; v = [s - q * t for s, t in zip(v, b)]; continue
        g, x, y = egcd(b[c], v[c])
        new = [x * t + y * s for t, s in zip(b, v)]
        v = [(v[c] // g) * t - (b[c] // g) * s for t, s in zip(b, v)]  # zero at c; [[x,y],[v_c/g,-b_c/g]] is unimodular
        B[c] = new
    if len(B) == D and all(B[c][c] == 1 for c in B):
        print(f"R = Z^{D} after {n_seen:,} patterns: rank {D}, all pivots 1 -> the LP is exact mod 1 turn"); break
else:
    piv = {c: B[c][c] for c in sorted(B)}
    print(f"R != Z^{D}: rank {len(B)}, pivots {piv} -> mod-1 solutions outside the LP may exist"); sys.exit(2)
