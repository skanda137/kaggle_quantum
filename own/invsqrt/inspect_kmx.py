"""Read-only: op histogram, per-qubit use, condition syntax of an invsqrt circuit. argv: <kickmix_dir> <kmb>"""
import io, sys, collections
sys.path.insert(0, sys.argv[1])
import kickmix as km
c = km.Circuit.from_file(sys.argv[2], format="kmb")
b = io.BytesIO(); c.to_file(b, format="kmx"); txt = b.getvalue().decode()
lines = [l for l in txt.splitlines() if l.strip()]
print("num_qubits", c.num_qubits, "lines", len(lines), "registers", {k: [str(e) for e in v] for k, v in c.register_data.items()})
ops = collections.Counter(l.split()[0] for l in lines)
print("ops", dict(ops.most_common()))
print("first 12 lines:"); [print("  ", l) for l in lines[:12]]
for op in ops:
    ex = next(l for l in lines if l.split()[0] == op)
    print(f"example {op:16s} {ex}")
print("lines with 'if':", sum(1 for l in lines if " if " in f" {l} "), next((l for l in lines if " if " in f" {l} "), None))
use = collections.Counter(); first = {}; last = {}
for i, l in enumerate(lines):
    for tok in l.split()[1:]:
        if tok.startswith("q") and tok[1:].isdigit():
            q = int(tok[1:]); use[q] += 1; first.setdefault(q, i); last[q] = i
print("qubits referenced:", len(use), "of", c.num_qubits, "| never referenced:", [q for q in range(c.num_qubits) if q not in use])
print("per-qubit refs (q: count first..last):")
print("  " + " ".join(f"q{q}:{use[q]}[{first[q]}..{last[q]}]" for q in sorted(use)))
depth = 0; maxd = 0
for l in lines:
    w = l.split()[0]
    if w == "PUSH_CONDITION": depth += 1; maxd = max(maxd, depth)
    elif w == "POP_CONDITION": depth -= 1
print("max condition depth", maxd, "final depth", depth)
