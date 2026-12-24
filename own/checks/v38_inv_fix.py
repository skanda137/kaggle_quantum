"""v38: fix one rotation of invsqrt at m*pi/4 radians (Z_POW exponent m/4 half turns: m odd = 1 T, m even = Clifford)
and refit the other 32 angles plus a free global constant, on a probe made by v37_inv_probe.py.
Model and solver are v37_inv_drop.py's (cutting-plane HiGHS LP on max_x min (tol(x) - |residual(x)|), checked on all x):
  residual(x) = E(x) + delta * v_k(x) + sum_{j != k} d_j v_j(x) + c,
  delta = (units(m/4) - units(a_k)) reduced to the signed range [-2^63, 2^63) (the smallest shift mod 1 turn).
m = 0 is v37's drop test. One result line is appended per case as it finishes.
argv: <probe.npz> <expected kmb sha256 prefix> <out.tsv> <k:m | base> ..."""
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


def signed(u):
    u %= 2 ** 64
    return u - 2 ** 64 if u >= 2 ** 63 else u


def units(a):  # Z_POW exponent a (half turns) -> units of 2^-64 turns, signed
    return signed(int(round(a * 2 ** 63)))


def residual(Ek, cols, d, c):
    r = np.empty(N)
    for s in range(0, N, CH):
        r[s:s + CH] = Ek[s:s + CH] + V8[s:s + CH][:, cols].astype(np.float64) @ d + c
    return r


def best_margin(Ek, cols):
    SC = min(2.0 ** -20, 1e6 / float(np.abs(Ek).max()))
    S = np.unique(np.concatenate([np.argsort(tol - np.abs(Ek))[:4000], np.random.default_rng(0).choice(N, 4000, replace=False)]))
    nv = len(cols) + 1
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
    f.write("k\tm\tangle_now_halfturns\tfixed_halfturns\tdelta_turns\tstatus\titers\tlp_bound\tmargin_all_x\tworst_err_over_tol\tfeasible\tseconds\n"); f.flush()
for a in sys.argv[4:]:
    t0 = time.time()
    if a == "base":
        k, m, Ek, cols, now, fx, dl = "base", "-", E, list(range(K)), "-", "-", "-"
    else:
        k, m = map(int, a.split(":")); assert 0 <= k < K and 0 <= m <= 7
        delta = signed(units(Fraction(m, 4)) - units(ang[k]))
        Ek = E + delta * V8[:, k].astype(np.float64); cols = [j for j in range(K) if j != k]
        now, fx, dl = f"{float(ang[k]):+.6f}", f"{m / 4:.2f}", f"{delta / 2 ** 64:+.6f}"
    r = best_margin(Ek, cols)
    fmt = lambda v, p: "-" if v is None else format(v, p)
    line = (f"{k}\t{m}\t{now}\t{fx}\t{dl}\t{r['status']}\t{r['iters']}\t{fmt(r['bound'], '.0f')}\t{fmt(r['margin'], '.0f')}\t"
            f"{fmt(r['worst'], '.6g')}\t{'yes' if r['margin'] is not None and r['margin'] > 0 else 'no'}\t{time.time() - t0:.0f}")
    f.write(line + "\n"); f.flush(); print(line, flush=True)
