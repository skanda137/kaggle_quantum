"""Per-loader Toffolis and table equality across chemistry sets (read-only). argv: <kickmix_dir> <dir>..."""
import sys, hashlib
import numpy as np
sys.path.insert(0, sys.argv[1])
import kickmix as km
sets = sys.argv[2:]
rows = {}
for d in sets:
    toff, h = [], []
    for k in range(15):
        p = f"{d}/angle_k_{k}.kmb"
        try:
            c = km.Circuit.from_file(p)
        except Exception as e:
            toff.append(None); h.append(None); continue
        toff.append(int(c.operation_statistics().num_toffoli_like))
        h.append(hashlib.sha256(open(p, "rb").read()).hexdigest()[:8])
    npz = np.load(f"{d}/submission.npz", allow_pickle=False)
    rows[d] = (toff, h, npz["W"].shape, hashlib.sha256(open(f"{d}/submission.npz","rb").read()).hexdigest()[:8])
for d, (t, h, shp, nh) in rows.items():
    tot = sum(x for x in t if x is not None)
    print(f"{d}\n   W shape {shp}, npz {nh}, per-pass {tot}")
    print("   toff:", t)
    print("   sha :", h)
