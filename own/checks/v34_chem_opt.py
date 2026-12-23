"""v34: lower lambda_eff of a chemistry npz by a feasible-direction method on (w, W) with fixed angle words.
Constraints, each held at the start point's own value (so the result is no more fragile than the input):
  error_1 <= e1_0, error_2 <= e2_0, E_gap >= gap_0, assignment unchanged with every pairwise-swap overlap margin
  >= min(start margin), signs of w, w_B and of the h1_prime eigenvalues unchanged, zero entries of w kept zero.
Step: projected gradient on the active set (e1, e2, gap, and swap ties within 10x of the margin), then Newton
restoration of the active constraints. Writes the best npz (only W and H2_I change).
argv: <verifiers> <kickmix> <in.npz> <out.npz> <iterations>"""
import sys, time, shutil
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from v34_chem_model import Model
M = Model(*sys.argv[1:4]); out_path = sys.argv[4]; iters = int(sys.argv[5]); DIAG = len(sys.argv) > 6
w, W = M.inp.w.copy(), M.inp.W.copy(); mask = (w != 0); N = M.N
o = M.eval(w, W); p0 = o["perm"].copy()
EV = lambda a, b, g=True: M.eval(a, b, grad=g, force_perm=p0)
def flat(g): return np.concatenate([(g[0] * mask).ravel(), g[1].ravel()])
def unflat(v): return v[:w.size].reshape(w.shape) * mask, v[w.size:].reshape(W.shape)
def swap_margins(o):
    P = np.abs(M.V1 @ o["_E"]); d = P[np.arange(N), p0]
    D = d[:, None] + d[None, :] - P[:, p0].T - P[:, p0]          # D[j,k] = margin of swapping rows j,k
    np.fill_diagonal(D, np.inf); return D
e1_0, e2_0, g_0 = o["error_1"], o["error_2"], o["E_gap"]
D0 = swap_margins(o); tie_0 = float(D0.min())
sgn_w, sgn_wB, sgn_l = np.sign(w), np.sign(W + w.sum(1)), np.sign(o["_lam"])
Z = np.argwhere(sgn_wB == 0)                      # w_B entries held at exactly 0 (equality constraints)
def zrows():
    G = []
    for r_, c_ in Z:
        gw = np.zeros_like(w); gw[r_, :, c_] = 1.0; gWz = np.zeros_like(W); gWz[r_, c_] = 1.0
        G.append(flat((gw, gWz)))
    return G
ZG = None
print(f"start lambda_eff {o['lambda_eff']:.12f}; e1 {e1_0:.15f} e2 {e2_0:.15f} gap {g_0:.15f}; min swap margin {tie_0:.3e}")
def constraints(o, ties):
    """values c (<= 0 feasible) and gradients of e1, e2, gap and the given swap ties."""
    c = [o["error_1"] - e1_0, o["error_2"] - e2_0, g_0 - o["E_gap"]]
    G = [flat(o["g_e1"]), flat(o["g_e2"]), -flat(o["g_gap"])]
    wB = o["_W"] + o["_w"].sum(1)
    for (r_, c_), g in zip(Z, ZG): c.append(float(wB[r_, c_])); G.append(g)
    if ties:
        S0, gS0 = M.overlap_sum(o, p0)
        for pa, m0 in zip(ties, alt_m0):
            Sa, gSa = M.overlap_sum(o, pa)
            c.append(m0 - (S0 - Sa)); G.append(flat(gSa) - flat(gS0))
    return np.array(c), np.stack(G)
def feasible(o):
    if not np.array_equal(o["perm"], p0): return False, "assignment"
    wBz = (o["_W"] + o["_w"].sum(1))[tuple(Z.T)]
    if o["error_1"] > e1_0 or o["error_2"] > e2_0 or o["E_gap"] < g_0: return False, "metric"
    if swap_margins(o).min() < tie_0: return False, "tie"
    ww, WW = o["_w"], o["_W"]
    sB = np.sign(WW + ww.sum(1)); sB[tuple(Z.T)] = 0
    if np.abs(wBz).max() > 1e-14: return False, "wB zero"
    if not (np.array_equal(np.sign(ww), sgn_w) and np.array_equal(sB, sgn_wB) and np.array_equal(np.sign(o["_lam"]), sgn_l)): return False, "sign"
    return True, ""
alts, alt_m0 = [], []                             # competing assignments, each held at its margin at the start point
def add_alt(pa):
    if not any(np.array_equal(pa, q) for q in alts):
        m0 = M.overlap_sum(o_start, p0, grad=False) - M.overlap_sum(o_start, pa, grad=False)
        assert m0 > 0, f"start point does not prefer its own matching over {pa}"
        alts.append(pa.copy()); alt_m0.append(min(m0, tie_0)); return True
    return False
def near_pairs(o):
    D = swap_margins(o); jj, kk = np.nonzero(np.triu(D < 10 * tie_0, 1))
    for j, k in zip(jj.tolist(), kk.tolist()):
        pa = p0.copy(); pa[j], pa[k] = p0[k], p0[j]; add_alt(pa)
ZG = zrows(); o = EV(w, W); o_start = o
best = (o["lambda_eff"], w.copy(), W.copy()); alpha = 1e-3; t0 = time.time()
it = 0
while it < iters:
    near_pairs(o); ties = alts
    c, A = constraints(o, ties)
    f = flat(o["g_leff"])
    act0 = np.ones(len(c), bool); act0[3 + len(Z):] = c[3 + len(Z):] > -1e-9              # near-active ties only
    mu = np.linalg.lstsq(A[act0].T, -f, rcond=1e-9)[0]
    d = -(f + A[act0].T @ mu)                             # tangent descent direction
    accepted = False
    while alpha > 1e-12:
        z = np.concatenate([(w * mask).ravel(), W.ravel()]) + alpha * d
        for _ in range(4):                                # Newton restoration onto the active constraints
            ww, WW = unflat(z); oo = EV(ww, WW)
            cc, AA = constraints(oo, ties)
            tgt = cc.copy(); tgt[:3] += 2e-13; tgt[3 + len(Z):] += 1e-10   # aim slightly inside; w_B zeros exactly
            if np.all(cc[:3] <= 0) and np.all(cc[3 + len(Z):] <= 0) and np.abs(cc[3:3 + len(Z)]).max() <= 1e-15: break
            act = np.ones(len(cc), bool); act[3 + len(Z):] = cc[3 + len(Z):] > -1e-10    # slack ties are left alone
            act[:3] = cc[:3] > -1e-12
            z = z - np.linalg.lstsq(AA[act], tgt[act], rcond=1e-9)[0]   # min-norm, rank-revealing (tie rows are near-dependent)
        ww, WW = unflat(z); oo = EV(ww, WW)
        ok, why = feasible(oo)
        if DIAG:
            print(f"   alpha {alpha:.1e}: ok {ok} why '{why}' dlam {oo['lambda_eff'] - o['lambda_eff']:+.3e} c {np.array2string(cc[:3], precision=3)} "
                  f"dperm rows {np.flatnonzero(oo['perm'] != p0).tolist()} min tie {swap_margins(oo).min():.3e} "
                  f"sign flips w {int((np.sign(oo['_w']) != sgn_w).sum())} wB {int((np.sign(oo['_W'] + oo['_w'].sum(1)) != sgn_wB).sum())} lam {int((np.sign(oo['_lam']) != sgn_l).sum())}", flush=True)
        if why == "assignment" and add_alt(oo["perm"]):
            print(f"   it {it}: new competing matching on rows {np.flatnonzero(oo['perm'] != p0).tolist()} at alpha {alpha:.1e}; {len(alts)} held", flush=True)
            break
        if ok and oo["lambda_eff"] < o["lambda_eff"]:
            w, W, o = ww, WW, oo; accepted = True; alpha *= 2.0; break
        alpha *= 0.25
    else:
        print(f"it {it}: no feasible descent step (alpha {alpha:.1e})"); break
    if not accepted: continue
    it += 1
    if o["lambda_eff"] < best[0]: best = (o["lambda_eff"], w.copy(), W.copy())
    print(f"it {it}: lambda_eff {o['lambda_eff']:.12f} (d {o['lambda_eff'] - best[0] if False else o['lambda_eff'] - 46.86209255305696:+.3e}) "
          f"alpha {alpha:.1e} |d| {np.linalg.norm(d):.3e} ties {len(ties)}  [{time.time() - t0:.0f}s]", flush=True)
lam_best, wb, Wb = best
r = M.reference(wb, Wb)
print(f"BEST lambda_eff {lam_best:.12f}; verifier evaluate: lambda_eff {r['lambda_eff']:.12f} e1 {r['error_1']:.15f} e2 {r['error_2']:.15f} "
      f"gap {r['E_gap']:.15f} in_domain {r['gap_in_domain']}")
z = dict(np.load(sys.argv[3], allow_pickle=False))
z["W"] = wb.astype(z["W"].dtype); z["H2_I"] = (Wb + wb.sum(axis=1)).astype(z["H2_I"].dtype)
np.savez(out_path, **z)
chk = M.VF.load_inputs(out_path)
assert np.array_equal(chk.w, wb), "w did not round-trip"
r2 = M.reference(chk.w, chk.W)
print(f"saved {out_path}: re-read lambda_eff {r2['lambda_eff']:.12f} e1 {r2['error_1']:.15f} e2 {r2['error_2']:.15f} gap {r2['E_gap']:.15f}")
