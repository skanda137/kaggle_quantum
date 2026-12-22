"""Print instances of given line ranges of an invsqrt .kmb with x/scratch qubit labels and opcode counts.
argv: <kickmix> <kmb> <maxlines> <a..b> [<a..b> ...]"""
import sys, io, re, collections
sys.path.insert(0, sys.argv[1])
import kickmix as km
c = km.Circuit.from_file(sys.argv[2], format="kmb")
buf = io.BytesIO(); c.to_file(buf, format="kmx"); L = buf.getvalue().decode().splitlines()
M = int(sys.argv[3])
def lab(t):
    if re.fullmatch(r"q\d+", t):
        q = int(t[1:]); return f"x{q}" if q < 22 else f"s{q}"
    return t
for r in sys.argv[4:]:
    a, b = map(int, r.split("..")); seg = L[a:b + 1]
    qs = sorted({int(t[1:]) for l in seg for t in l.split() if re.fullmatch(r"q\d+", t)})
    print(f"=== lines {a}..{b}: {dict(collections.Counter(l.split()[0] for l in seg).most_common())}")
    print("   x bits:", [q for q in qs if q < 22], " scratch:", [q for q in qs if q >= 22])
    for i, l in enumerate(seg[:M]): print(f"   {a+i:>6} " + " ".join(lab(t) for t in l.split()))
    if len(seg) > M: print(f"   ... {len(seg)-M} more")
