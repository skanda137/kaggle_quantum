"""v32 step 2 (read-only): per-Toffoli execution rate of an invsqrt .kmb under the classical-bit model.
Classical bits are written only by HMR (fair coin, independent of x) and BIT_INVERT, so the mean Toffolis per
shot do not depend on x. Bits are simulated as Python-int bitsets over N independent coin samples.
argv: <kickmix> <kmb> <log2 N> <seed> <out.npz>"""
import sys, io, re, collections
import numpy as np
sys.path.insert(0, sys.argv[1])
import kickmix as km
c = km.Circuit.from_file(sys.argv[2], format="kmb")
buf = io.BytesIO(); c.to_file(buf, format="kmx"); L = buf.getvalue().decode().splitlines()
N = 1 << int(sys.argv[3]); rng = np.random.default_rng(int(sys.argv[4]))
FULL = (1 << N) - 1
def coin(): return int.from_bytes(rng.bytes(N // 8), "little")
bits = collections.defaultdict(int)          # all bits start 0
stack = [FULL]
TOF = {"CCX", "CCZ", "CSWAP"}
lines_t, rate = [], []
IFRE = re.compile(r"^(.*) if b(\d+)$")
n_hmr = 0
for i, l in enumerate(L):
    p = l.split()
    if not p or p[0] in ("APPEND_TO_REGISTER", "REGISTER"): continue
    m = IFRE.match(l)
    cond = stack[-1]
    body = l
    if m:
        body = m.group(1); cond &= bits[int(m.group(2))]
        assert " if " not in body, l
    op = body.split()[0]
    if op == "PUSH_CONDITION":
        assert m and body == "PUSH_CONDITION", l
        stack.append(cond); continue
    if op == "POP_CONDITION":
        assert not m; stack.pop(); assert stack; continue
    if op == "HMR":
        b = int(body.split()[2][1:]); r = coin(); n_hmr += 1
        bits[b] = (bits[b] & ~cond & FULL) | (r & cond)
    elif op == "BIT_INVERT":
        b = int(body.split()[1][1:]); bits[b] ^= cond
    else:
        assert all(t[0] == "q" for t in body.split()[1:] if not t.replace(".", "").replace("-", "").isdigit()), l
    if op in TOF:
        lines_t.append(i); rate.append(cond.bit_count() / N)
assert len(stack) == 1
rate = np.array(rate); lines_t = np.array(lines_t)
print(f"Toffoli-like ops {len(rate)}; HMR {n_hmr}; N {N} coin samples")
print(f"expected Toffolis per shot {rate.sum():.4f} (sum of rates); static {len(rate)}")
print("rate histogram:", dict(sorted(collections.Counter(np.round(rate, 2)).items())))
g = np.diff(lines_t)
print("line gap between consecutive Toffolis: quantiles 50/75/90/99/max", np.percentile(g, [50, 75, 90, 99]).tolist(), int(g.max()))
print("gap histogram (gap<=: count):", {k: int((g <= k).sum()) for k in (1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 100)})
np.savez(sys.argv[5], lines=lines_t, rate=rate)
