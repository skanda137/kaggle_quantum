"""Angle-pair correlation: entropy of w_e XOR w_f, and of (w_e - w_f) mod 128, over the 1219 rows. argv: <tables.npz>"""
import sys
import numpy as np
w = np.load(sys.argv[1])["words"]; n, m = w.shape
def H(x):
    _, c = np.unique(x, return_counts=True); p = c / c.sum(); return float(-(p * np.log2(p)).sum())
single = np.array([H(w[:, e]) for e in range(m)])
print("single-angle entropy: min %.2f median %.2f max %.2f" % (single.min(), np.median(single), single.max()))
print("lowest single:", sorted(zip(np.round(single, 2), range(m)))[:8])
X = np.zeros((m, m)); D = np.zeros((m, m))
for e in range(m):
    for f in range(e + 1, m):
        X[e, f] = X[f, e] = H(w[:, e] ^ w[:, f]); D[e, f] = D[f, e] = H((w[:, e] - w[:, f]) % 128)
iu = np.triu_indices(m, 1)
print("pair XOR entropy: min %.2f median %.2f" % (X[iu].min(), np.median(X[iu])))
print("pair SUB entropy: min %.2f median %.2f" % (D[iu].min(), np.median(D[iu])))
order = np.argsort(X[iu])[:10]
print("lowest XOR pairs:", [(int(iu[0][i]), int(iu[1][i]), round(float(X[iu][i]), 2)) for i in order])
# current adjacent pairs (e, e-5) used by delta
cur = [X[e, e - 5] for e in range(5, m)]
print("current delta pairs XOR entropy: mean %.3f min %.2f" % (np.mean(cur), min(cur)))
# entropy split: one-body rows (first 76) vs two-body
print("entropy on first 76 rows (median over angles): %.2f ; on rest: %.2f" % (np.median([H(w[:76, e]) for e in range(m)]), np.median([H(w[76:, e]) for e in range(m)])))
