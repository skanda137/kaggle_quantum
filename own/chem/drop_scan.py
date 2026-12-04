"""C=44 go/no-go: drop one ensemble term c (no refit) and evaluate with the official verifier's functions.

argv: <verifiers_dir> <submission.npz> <out.json> [drop_c_to_save out_npz]
Metrics use the npz's own angle_words (the circuits load the same words; control row checks it).
Dropping term c removes column c from W (R,B,C) and H2_I (R,C). Nothing else changes.
"""
import json, sys, time
import numpy as np
vdir, npz, out = sys.argv[1:4]
sys.path.insert(0, vdir); sys.path.insert(0, vdir.rstrip("/").rsplit("/", 1)[0] + "/kickmix")
from dfthcsos import verify as V  # official, unchanged

z = np.load(npz, allow_pickle=False)
base = {k: np.array(z[k]) for k in z.files}
edges = base["tree_edges"].astype(np.int64)
words = base["angle_words"]
BROT = 7

def ev(params):
    inp = V.load_inputs(params)
    m = V.evaluate_words(inp, words, edges, BROT)
    return {k: (float(v) if not isinstance(v, (bool, np.bool_)) else bool(v)) for k, v in m.items()}

def dropped(c):
    p = dict(base)
    p["W"] = np.delete(base["W"], c, axis=2)
    p["H2_I"] = np.delete(base["H2_I"], c, axis=1)
    return p

if len(sys.argv) > 4:
    c, out_npz = int(sys.argv[4]), sys.argv[5]
    np.savez(out_npz, **dropped(c)); print("saved drop", c, "to", out_npz); sys.exit()

t0 = time.time(); ctl = ev(base)
print(f"control (C={base['W'].shape[2]}): e1={ctl['error_1']*1e3:.6f} e2={ctl['error_2']*1e3:.6f} mHa lambda_eff={ctl['lambda_eff']:.6f} ({time.time()-t0:.1f}s)", flush=True)
rows = []
for c in range(base["W"].shape[2]):
    m = ev(dropped(c))
    rows.append({"c": c, **m})
    print(f"drop c={c:2d}: e1={m['error_1']*1e3:9.3f} e2={m['error_2']*1e3:9.3f} mHa lambda_eff={m['lambda_eff']:.4f} gap_ok={m['gap_in_domain']}", flush=True)
best = min(rows, key=lambda r: max(r["error_1"], r["error_2"]))
print("BEST", json.dumps(best))
json.dump({"control": ctl, "rows": rows, "best": best}, open(out, "w"), indent=1)
