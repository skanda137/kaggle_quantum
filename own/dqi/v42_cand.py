"""v42: compare per-gate flags (v40_dqi_sim) between typical and forced-weight inputs. Lists 3-qubit ops whose
control is never 1 on typical shots, with what each weight set saw. argv: <dqi.kmb> <runs dir>"""
import sys, mmap, numpy as np
sys.path.insert(0, "/mnt/c/Users/HP/kaggle_quantum/own/dqi")
from kmb_layout import parse
K, O = sys.argv[1], sys.argv[2]
f = open(K, "rb"); buf = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
hdr, regs, secs = parse(buf)
o, n = secs[1]; ops = np.frombuffer(buf, np.uint8, n, o)
t = np.flatnonzero((ops & 0x70) == 0x30)
st = {s: np.frombuffer(buf, "<u4", secs[s][1] // 4, secs[s][0]) for s in (2, 3, 4)}
names = ["typ", "w16", "w17", "w18", "w19", "w20", "w21"]
F = {s: np.fromfile(f"{O}/flags_{s}.bin", np.uint8) for s in names}
ty = F["typ"]
c1n = (ty & 1).astype(bool) & ((ty & 2) == 0); c2n = (ty & 1).astype(bool) & ((ty & 8) == 0)
idx = np.flatnonzero(c1n | c2n)
print(f"typical never-1 control: {len(idx)}")
for i in idx:
    which = "c1" if c1n[i] else "c2"
    bit = 2 if c1n[i] else 8
    seen = " ".join(f"{s}:{'1' if F[s][i] & bit else '.'}" for s in names[1:])
    print(f"op {t[i]} {'CCX' if ops[t[i]] & 0x7f == 0x31 else 'CCZ'} q{st[2][i]} q{st[3][i]} q{st[4][i]} never-1 {which} | {seen}")
