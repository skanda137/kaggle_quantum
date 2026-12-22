"""Opcode histogram and first lines of an invsqrt .kmb (as kmx text). argv: <kickmix> <kmb>"""
import sys, io, collections
sys.path.insert(0, sys.argv[1])
import kickmix as km
c = km.Circuit.from_file(sys.argv[2], format="kmb")
buf = io.BytesIO(); c.to_file(buf, format="kmx"); lines = buf.getvalue().decode().splitlines()
print("num_qubits", c.num_qubits, "lines", len(lines))
h = collections.Counter(l.split()[0] for l in lines if l.split())
for k, v in h.most_common(): print(f"{k:24s} {v}")
for l in lines[:40]: print("|", l)
