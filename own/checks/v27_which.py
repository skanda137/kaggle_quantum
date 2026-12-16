"""v27 item 2 follow-up: which S registers own the 12 control qubits of the 11-Toffoli unit."""
import mmap, struct, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from kmb_layout import parse
f = open(sys.argv[2], "rb"); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(m)
off = 104; owner = {}
for name, count in regs:
    flag, ln = struct.unpack_from("<2Q", m, off)
    name_len, cnt = struct.unpack_from("<2I", m, off + 16)
    vals = np.frombuffer(m, dtype=np.uint32, count=cnt, offset=off + 24 + name_len)
    if name.startswith("S"):
        for i, v in enumerate(vals): owner[int(v) & 0x7FFFFFFF] = f"{name}[{i}]"
    off += 16 + ln
ctrl = [100, 410, 453, 279, 164, 354, 247, 199, 625, 171, 228, 245]
print("12 control qubits of the 11-Toffoli unit ->", [owner.get(q, "ancilla") for q in ctrl])
print("CCZ target q688 ->", owner.get(688, "ancilla"))
print("ladder ancillas [30,15,168,85,261,83,48,97,162,81] ->", [owner.get(q, "ancilla") for q in (30,15,168,85,261,83,48,97,162,81)])
