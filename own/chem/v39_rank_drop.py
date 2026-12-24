"""v39 lead 3 go/no-go for R = 8: drop one rank rho (no refit) and evaluate with the official verifier's functions.
Dropping rho removes U[rho], W[rho], H2_I[rho] and the B angle-word rows 76 + rho*B .. 76 + (rho+1)*B - 1.
Also prints the heuristic (state-prep + Givens) Toffolis and qubits at R = 8 vs 9 from the official cost model.
argv: <verifiers_dir> <submission.npz> <out.json>"""
import json, sys, time
import numpy as np
vdir, npz, out = sys.argv[1:4]
sys.path.insert(0, vdir); sys.path.insert(0, vdir.rstrip("/").rsplit("/", 1)[0] + "/kickmix")
from dfthcsos import verify as V
from dfthcsos.scoreinfra.costs_prepare import SpinFreeData_V1
z = np.load(npz, allow_pickle=False); base = {k: np.array(z[k]) for k in z.files}
edges = base["tree_edges"].astype(np.int64); words = base["angle_words"]; BROT = 7
R, B, C = base["W"].shape
for r in (R, R - 1):
    s = SpinFreeData_V1(R=r, B=B, C=C, N=76, chi=10, beta=BROT)
    q1, q2 = s.outer_state_prep_qubit_cost(), s.inner_state_prep_qubit_cost()
    print(f"R={r}: rows {76 + r * B}; heuristic Toffolis outer {s.outer_state_prep()} inner {s.inner_state_prep()} givens {s.givens_rotations()}; "
          f"persistent {q1['persistent'] + q2['persistent']} temp max(outer {q1['temporary']}, inner {q2['temporary']})", flush=True)
def ev(p, w):
    m = V.evaluate_words(V.load_inputs(p), w, edges, BROT)
    return {k: (float(v) if not isinstance(v, (bool, np.bool_)) else bool(v)) for k, v in m.items()}
t0 = time.time(); ctl = ev(base, words)
print(f"control R={R}: e1={ctl['error_1']*1e3:.6f} e2={ctl['error_2']*1e3:.6f} mHa lambda_eff={ctl['lambda_eff']:.6f} ({time.time()-t0:.0f}s)", flush=True)
rows = []
for rho in range(R):
    p = dict(base); p["U"] = np.delete(base["U"], rho, 0); p["W"] = np.delete(base["W"], rho, 0); p["H2_I"] = np.delete(base["H2_I"], rho, 0)
    w = np.delete(words, np.arange(76 + rho * B, 76 + (rho + 1) * B), 0)
    m = ev(p, w); rows.append({"rho": rho, **m})
    print(f"drop rho={rho}: e1={m['error_1']*1e3:10.3f} e2={m['error_2']*1e3:10.3f} mHa lambda_eff={m['lambda_eff']:.4f} gap_ok={m['gap_in_domain']}", flush=True)
best = min(rows, key=lambda r: max(r["error_1"], r["error_2"]))
print("BEST", json.dumps(best)); json.dump({"control": ctl, "rows": rows, "best": best}, open(out, "w"), indent=1)
