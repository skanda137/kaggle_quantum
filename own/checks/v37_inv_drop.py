"""v37: drop-one-rotation test on a probe made by v37_inv_probe.py, one result line saved per rotation as it finishes.
Same model as v36_inv_drop.py: E_k(x) = E(x) - a_k v_k(x); refit the other 32 angles plus a free global constant by a
cutting-plane LP (HiGHS) on max_x min (tol(x) - |residual(x)|); feasible iff that best margin is > 0.
Changes from v36: the probe's kmb sha256 is checked; the rotation bits are held as uint8 and the full-x residual is
evaluated in chunks (about 0.5 GB instead of several GB); a solver failure or non-convergence is recorded with its
status instead of stopping the run; the LP's bound and the margin reached on all x are both reported.
Numerical fix (kept from v36): per-problem scale SC = min(2^-20, 1e6 / max|E_k|), so the LP sees values <= 1e6.
k = "base" is the control: drop nothing, refit all 33 plus the constant (must reproduce the file's own margin).
argv: <probe.npz> <expected kmb sha256 prefix> <out.tsv> <k|base> ...     (appends to out.tsv)"""
import sys, time
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog

P = np.load(sys.argv[1]); want, out = sys.argv[2], sys.argv[3]
sha = str(P["kmb_sha256"])
if not sha.startswith(want): raise SystemExit(f"probe sha {sha} does not start with {want}")
E = P["E"].astype(np.float64); tol = P["tol"].astype(np.float64); VB = P["V"]
ang = [Fraction(str(a)) for a in P["rot_angles"]]; K = len(ang); N = len(E)
V8 = np.empty((N, K), dtype=np.uint8)
for k in range(K): V8[:, k] = ((VB >> np.uint64(k)) & np.uint64(1)).astype(np.uint8)
CH = 400_000


def units(a):  # Z_POW exponent a (half turns) -> signed units of 2^-64 turns
    u = int(round(a * 2 ** 63)) % 2 ** 64
    return u - 2 ** 64 if u >= 2 ** 63 else u


def residual(Ek, cols, d, c):  # Ek + V[:, cols] @ d + c on all x, in chunks
    r = np.empty(N)
    for s in range(0, N, CH):
        r[s:s + CH] = Ek[s:s + CH] + V8[s:s + CH][:, cols].astype(np.float64) @ d + c
    return r


def best_margin(Ek, cols):
    SC = min(2.0 ** -20, 1e6 / float(np.abs(Ek).max()))
    S = np.unique(np.concatenate([np.argsort(tol - np.abs(Ek))[:4000], np.random.default_rng(0).choice(N, 4000, replace=False)]))
    nv = len(cols) + 1  # angles + constant
    for it in range(1, 81):
        A = np.hstack([V8[S][:, cols].astype(np.float64), np.ones((len(S), 1))]); t = tol[S] * SC; e = Ek[S] * SC
        r = linprog(np.r_[np.zeros(nv), -1], A_ub=np.vstack([np.hstack([A, np.ones((len(S), 1))]), np.hstack([-A, np.ones((len(S), 1))])]),
                    b_ub=np.r_[t - e, t + e], bounds=[(None, None)] * (nv + 1), method="highs")
        if r.status != 0: return dict(status=f"highs-{r.status}", iters=it, bound=None, margin=None, worst=None)
        d = r.x[:nv] / SC; lp_m = r.x[-1] / SC
        res = residual(Ek, cols, d[:-1], d[-1]); mg = tol - np.abs(res)
        if mg.min() >= lp_m - max(1e-6 * abs(lp_m), 64):
            return dict(status="optimal", iters=it, bound=lp_m, margin=float(mg.min()), worst=float((np.abs(res) / tol).max()))
        S = np.unique(np.concatenate([S, np.argsort(mg)[:3000]]))
    return dict(status="noconv-80", iters=80, bound=lp_m, margin=float(mg.min()), worst=float((np.abs(res) / tol).max()))


f = open(out, "a")
if f.tell() == 0:
    f.write(f"# probe {sys.argv[1]} kmb_sha256 {sha}; as-is margin {float((tol - np.abs(E)).min()):.0f} units, "
            f"as-is worst err/tol {float((np.abs(E) / tol).max()):.6f}\n")
    f.write("k\tangle\tstatus\titers\tlp_bound\tmargin_all_x\tworst_err_over_tol\tfeasible\tseconds\n"); f.flush()
for a in sys.argv[4:]:
    t0 = time.time()
    if a == "base": Ek, cols, angle = E, list(range(K)), "-"
    else:
        k = int(a); Ek = E - units(ang[k]) * V8[:, k].astype(np.float64); cols = [j for j in range(K) if j != k]; angle = f"{float(ang[k]):+.6f}"
    m = best_margin(Ek, cols)
    fmt = lambda v, p: "-" if v is None else format(v, p)
    line = (f"{a}\t{angle}\t{m['status']}\t{m['iters']}\t{fmt(m['bound'], '.0f')}\t{fmt(m['margin'], '.0f')}\t"
            f"{fmt(m['worst'], '.6g')}\t{'yes' if m['margin'] is not None and m['margin'] > 0 else 'no'}\t{time.time() - t0:.0f}")
    f.write(line + "\n"); f.flush(); print(line, flush=True)
