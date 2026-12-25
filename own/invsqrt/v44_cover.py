"""v44 lead C: which wires sit untouched across invsqrt's all-36-live checkpoints (064a11bf)? For each wire, the
idle gap (last touch before, next touch after) around each all-live checkpoint; greedy cover of the checkpoints by
wires idle there. argv: <kmx> <liveness.json>"""
import sys, json, re, collections
L = [l for l in open(sys.argv[1]).read().splitlines() if l.strip()]
d = json.load(open(sys.argv[2])); A = d["all_live_checkpoints"]
touch = collections.defaultdict(list)
for i, l in enumerate(L):
    for t in l.split():
        if re.fullmatch(r"q\d+", t): touch[int(t[1:])].append(i)
import bisect
nq = 36
idle = {q: set() for q in range(nq)}; gaps = {}
for q in range(nq):
    T = touch[q]
    for cp in A:
        j = bisect.bisect_right(T, cp)
        lo = T[j - 1] if j > 0 else -1; hi = T[j] if j < len(T) else len(L)
        if hi - lo > 1: idle[q].add(cp); gaps[(q, cp)] = (lo, hi)
cnt = sorted(((len(idle[q]), q) for q in range(nq)), reverse=True)
print("all-live checkpoints:", len(A))
print("wires by number of all-live checkpoints at which they are untouched:", [(f"q{q}", n) for n, q in cnt[:12]])
left = set(A); chosen = []
while left:
    n, q = max((len(idle[q] & left), q) for q in range(nq))
    if n == 0: break
    chosen.append((q, n)); left -= idle[q]
print("greedy cover:", [(f"q{q}", n) for q, n in chosen], "uncovered", len(left))
# long idle spans of the top wires
for n, q in cnt[:6]:
    spans = sorted({gaps[(q, cp)] for cp in idle[q]})
    print(f"q{q}: spans {[(a, b, b - a) for a, b in spans][:8]}{' ...' if len(spans) > 8 else ''} ({len(spans)} spans)")
