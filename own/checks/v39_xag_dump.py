"""v39: list the ANDs of decoded loaders and compare their truth tables across loaders.
argv: <angle_words npz> <k> <kmx> [<k> <kmx> ...]   (uses v39_xag.py from the same directory)"""
import sys, os
sys.argv = [sys.argv[0]] + sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import v39_xag as X


def name(f, c):
    out = []
    while f:
        b = f & -f; i = b.bit_length() - 1; f ^= b
        out.append(f"a{i}" if i < 11 else (f"w{i - 11}" if i < 46 else f"g{i - 46}"))
    return ("~" if c else "") + "(" + "+".join(out) + ")"


tabs = {}
args = sys.argv[2:]
for i in range(0, len(args), 2):
    k, path = int(args[i]), args[i + 1]
    D = X.decode(path); val = X.evaluate(D, k)
    A = D["ands"]; base = 46
    anc = [n for n, a in enumerate(A) if not a[4]]
    print(f"== k{k}: {len(A)} ANDs, {len(anc)} into ancillas")
    for n, a in enumerate(A[:40]):
        print(f"  g{n} d{a[5]} {'W' if a[4] else 'A'} = {name(a[0], a[1])} & {name(a[2], a[3])}")
    # truth tables (over addresses) of the ancilla ANDs, and whether they depend on old words
    T = {n: val[base + n].tobytes() for n in anc}
    usesw = sum(1 for n in anc if ((A[n][0] | A[n][2]) >> 11) & ((1 << 35) - 1))
    print(f"  ancilla ANDs whose controls read old words directly: {usesw}")
    tabs[k] = set(T.values()) | {bytes(1 - np.frombuffer(t, dtype=np.uint8)) for t in T.values()}
ks = list(tabs)
for a in ks:
    print(f"k{a}: ancilla truth tables shared with " + ", ".join(f"k{b} {len(tabs[a] & tabs[b]) // 2}" for b in ks if b != a))
