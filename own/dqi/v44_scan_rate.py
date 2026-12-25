"""v44: mean executions per shot of the Toffoli-class ops of a DQI .kmb, in total and inside an op range (the scan).
argv: <dqi.kmb> <execs.bin> <shots> <range start op> <range length>"""
import sys, mmap, numpy as np
sys.path.insert(0, "/mnt/c/Users/HP/kaggle_quantum/own/dqi")
from kmb_layout import parse
f = open(sys.argv[1], "rb"); buf = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(buf); o, n = secs[1]
ops = np.frombuffer(buf, np.uint8, n, o); t = np.flatnonzero((ops & 0x70) == 0x30)
ex = np.fromfile(sys.argv[2], np.uint64).astype(np.float64); S = float(sys.argv[3])
a, L = int(sys.argv[4]), int(sys.argv[5]); m = (t >= a) & (t < a + L)
print(f"all Toffoli-class: static {len(t)}, mean per shot {ex.sum()/S:.2f}")
print(f"range [{a}, {a+L}): static {m.sum()}, mean per shot {ex[m].sum()/S:.2f}, ops never executed {(ex[m]==0).sum()}, ops executed on every shot {(ex[m]==S).sum()}")
r = ex[m] / S
print("rate histogram in range:", np.histogram(r, bins=[0, 1e-9, 0.25, 0.5, 0.75, 0.999999, 1.0000001])[0].tolist())
