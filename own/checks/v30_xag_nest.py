"""For each AND: target class, how many of its control atoms are address / old-word / intermediate-g / output-g.
Also: HMR positions relative to ANDs.  argv: <kmx>"""
import sys, collections
lines = [l.split() for l in open(sys.argv[1]) if l.strip()]
state = {}
for q in range(11): state[q] = {("a", q)}
for q in range(11, 46): state[q] = {("w", q - 11)}
for q in range(46, 128): state[q] = set()
ands = []; kind = {}; events = []
ops = collections.Counter()
for p in lines:
    op = p[0]; ops[op] += 1
    qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
    if op == "CX": state[qs[1]] = state[qs[1]] ^ state[qs[0]]
    elif op == "CCX":
        a, b, t = qs; i = len(ands); kind[i] = "O" if 11 <= t < 46 else "I"
        ands.append((state[a], state[b], t)); state[t] = state[t] ^ {("g", i)}
        events.append(kind[i])
    elif op.startswith("HMR") or op == "R" or op.startswith("M"):
        events.append("m"); 
print("op counts:", dict(ops))
def cls(s):
    c = collections.Counter()
    for k, v in s:
        c["g" + kind[v] if k == "g" else k] += 1
    return dict(c)
for i, (u, v, t) in enumerate(ands):
    if i < 6 or (kind[i] == "O" and i % 8 == 0) or i in (81, 82, 83, 84, 85):
        print(i, kind[i], "t=q%d" % t, "u", cls(u), "| v", cls(v))
seq = "".join(events)
print("event string (I=intermediate AND, O=output AND, m=measure):")
print(seq)
