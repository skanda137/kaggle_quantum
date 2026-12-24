"""v39: per loader, compare the AND nodes of two loader families by truth table over the 1,219 addresses
(complements counted as equal). argv: <angle_words npz> <dir with old_k.kmx/new_k.kmx>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import v39_xag as X
d = sys.argv[2]
print(" k | ANDs old | ANDs new | old ancilla/word | new ancilla/word | AND tables in both | only old | only new")
for k in range(15):
    S = {}
    for lab in ("old", "new"):
        D = X.decode(f"{d}/{lab}_{k}.kmx"); val = X.evaluate(D, k); base = 46
        t = set()
        for n in range(len(D["ands"])):
            v = val[base + n]; t.add(min(v.tobytes(), (1 - v).tobytes()))
        S[lab] = (D, t)
    (Do, to), (Dn, tn) = S["old"], S["new"]
    aw = lambda D: f"{sum(not a[4] for a in D['ands'])}/{sum(a[4] for a in D['ands'])}"
    print(f"{k:2d} | {len(Do['ands'])} | {len(Dn['ands'])} | {aw(Do)} | {aw(Dn)} | {len(to & tn)} | {len(to - tn)} | {len(tn - to)}", flush=True)
