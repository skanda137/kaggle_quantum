"""v32 steps 3-4 (read-only): operand-normalized Toffoli-cluster census of invsqrt .kmb files.
Clusters = runs of Toffoli-like ops (CCX, CCZ, CSWAP) split where consecutive Toffolis are more than G lines
apart, each extended to [first, last] Toffoli line. Normalization renames qubits and classical bits by first
appearance inside the cluster; two instances share a shape iff same gate sequence on the same operand pattern.
Expected Toffolis use the per-Toffoli rates from v32_inv_rate.py (coin model, checked against the verifier).
argv: <kickmix> <G> <label:kmb:rate.npz> [<label:kmb:rate.npz> ...]"""
import sys, io, re, hashlib, collections
import numpy as np
sys.path.insert(0, sys.argv[1])
import kickmix as km
G = int(sys.argv[2])
TOF = {"CCX", "CCZ", "CSWAP"}
def load(kmb):
    c = km.Circuit.from_file(kmb, format="kmb")
    buf = io.BytesIO(); c.to_file(buf, format="kmx")
    return buf.getvalue().decode().splitlines()
def norm(seg):
    qm, bm, out = {}, {}, []
    for l in seg:
        toks = []
        for t in l.split():
            if re.fullmatch(r"q\d+", t): toks.append("q%d" % qm.setdefault(t, len(qm)))
            elif re.fullmatch(r"b\d+", t): toks.append("b%d" % bm.setdefault(t, len(bm)))
            else: toks.append(t)
        out.append(" ".join(toks))
    return hashlib.blake2b("\n".join(out).encode(), digest_size=8).hexdigest()
def stage_of(i, zp):
    return "pre" if i < zp[0] else ("rot" if i <= zp[-1] else "post")
res = {}
for arg in sys.argv[3:]:
    lab, kmb, rz = arg.split(":")
    L = load(kmb); R = np.load(rz); tl = R["lines"]; rate = R["rate"]
    tl2 = np.array([i for i, l in enumerate(L) if l.split() and l.split()[0] in TOF])
    assert np.array_equal(tl, tl2), "rate file does not match circuit"
    zp = [i for i, l in enumerate(L) if l.startswith("Z_POW")]
    cut = np.flatnonzero(np.diff(tl) > G)
    st = np.concatenate([[0], cut + 1]); en = np.concatenate([cut, [len(tl) - 1]])
    shapes = collections.defaultdict(lambda: {"n": 0, "tof": 0, "ops": 0, "exp": 0.0, "first": None, "xq": 0, "sq": 0, "stages": collections.Counter()})
    for a, b in zip(st, en):
        la, lb = int(tl[a]), int(tl[b]) + 1
        seg = L[la:lb]; h = norm(seg); s = shapes[h]
        qs = {int(t[1:]) for l in seg for t in l.split() if re.fullmatch(r"q\d+", t)}
        s["n"] += 1; s["tof"] += int(b - a + 1); s["ops"] += lb - la; s["exp"] += float(rate[a:b + 1].sum())
        s["xq"] += sum(q < 22 for q in qs); s["sq"] += sum(q >= 22 for q in qs); s["stages"][stage_of(la, zp)] += 1
        if s["first"] is None: s["first"] = (la, lb)
    tot, texp = len(tl), float(rate.sum())
    print(f"\n##### {lab}: {kmb}\nG={G}: clusters {len(st)}, distinct shapes {len(shapes)}, static Toffolis {tot}, expected {texp:.2f}; rotation zone lines {zp[0]}..{zp[-1]}")
    by = collections.Counter(); bye = collections.Counter()
    for i, tline in enumerate(tl): by[stage_of(int(tline), zp)] += 1; bye[stage_of(int(tline), zp)] += rate[i]
    print("by stage (static / expected):", {k: (by[k], round(bye[k], 2)) for k in ("pre", "rot", "post")})
    order = sorted(shapes.items(), key=lambda kv: -kv[1]["exp"])
    print(f"{'#':>3} {'shape':>16} {'inst':>5} {'Tof/inst':>8} {'ops/inst':>8} {'static':>6} {'expected':>9} {'share':>7} {'x-q/inst':>8} {'s-q/inst':>8}  stages  first-lines")
    acc = 0.0
    for k, (h, s) in enumerate(order[:15]):
        acc += s["exp"]
        print(f"{k:>3} {h:>16} {s['n']:>5} {s['tof']/s['n']:>8.1f} {s['ops']/s['n']:>8.1f} {s['tof']:>6} {s['exp']:>9.2f} {100*s['exp']/texp:>6.2f}% {s['xq']/s['n']:>8.1f} {s['sq']/s['n']:>8.1f}  {dict(s['stages'])}  {s['first'][0]}..{s['first'][1]-1}")
    print(f"top 15 cover {acc:.2f} of {texp:.2f} expected Toffolis ({100*acc/texp:.2f}%)")
    res[lab] = (shapes, L, tot, texp)
labs = list(res)
if len(labs) == 2:
    A, B = labs
    sa, sb = res[A][0], res[B][0]
    keys = set(sa) | set(sb)
    rows = []
    for h in keys:
        ea = sa[h]["exp"] if h in sa else 0.0; eb = sb[h]["exp"] if h in sb else 0.0
        ta = sa[h]["tof"] if h in sa else 0; tb = sb[h]["tof"] if h in sb else 0
        rows.append((eb - ea, h, ea, eb, ta, tb, sa[h]["n"] if h in sa else 0, sb[h]["n"] if h in sb else 0))
    rows.sort()
    common = [h for h in keys if h in sa and h in sb]
    print(f"\n##### shape diff {A} -> {B}: shapes {len(sa)} / {len(sb)}, common {len(common)}")
    print(f"expected Toffolis in common shapes: {A} {sum(sa[h]['exp'] for h in common):.2f}, {B} {sum(sb[h]['exp'] for h in common):.2f}")
    print(f"expected Toffolis in shapes only in {A}: {sum(sa[h]['exp'] for h in sa if h not in sb):.2f}; only in {B}: {sum(sb[h]['exp'] for h in sb if h not in sa):.2f}")
    print(f"total change {res[B][3] - res[A][3]:+.2f} expected, {res[B][2] - res[A][2]:+d} static")
    print(f"{'d_exp':>8} {'shape':>16} {'exp_'+A:>10} {'exp_'+B:>10} {'stat_'+A:>8} {'stat_'+B:>8} {'n_'+A:>5} {'n_'+B:>5}")
    for r in rows[:15] + [None] + rows[-10:]:
        if r is None: print("   ..."); continue
        print(f"{r[0]:>+8.2f} {r[1]:>16} {r[2]:>10.2f} {r[3]:>10.2f} {r[4]:>8} {r[5]:>8} {r[6]:>5} {r[7]:>5}")
