"""v17 Phase 0 (read-only): per-window gate profile of an invsqrt circuit, with all-live checkpoints placed.
argv: <kickmix_dir> <kmb> <liveness.json> <window_lines>"""
import io, sys, json, collections
sys.path.insert(0, sys.argv[1])
import kickmix as km
c = km.Circuit.from_file(sys.argv[2], format="kmb")
b = io.BytesIO(); c.to_file(b, format="kmx")
lines = [l for l in b.getvalue().decode().splitlines() if l.strip()]
L = json.load(open(sys.argv[3])); W = int(sys.argv[4])
cps, tot = L["checkpoints"], L["live_total"]
allive = set(L["all_live_checkpoints"])
print("windows of", W, "lines; tof=CCX+CCZ+CSWAP, rot=Z_POW, live=min..max live qubits at checkpoints in window, full=#all-36-live checkpoints")
print(f"{'lines':>13} {'tof':>4} {'hmr':>4} {'rot':>3} {'live':>7} {'full':>4}  x-targets  work-qubits-touched")
for s in range(0, len(lines), W):
    seg = lines[s:s+W]
    cnt = collections.Counter(l.split()[0] for l in seg)
    tof = cnt["CCX"] + cnt["CCZ"] + cnt["CSWAP"]
    lv = [tot[k] for k, p in enumerate(cps) if s <= p < s+W]
    full = sum(1 for p in cps if s <= p < s+W and p in allive)
    xt = set(); wk = set()
    for l in seg:
        t = l.split()
        qs = [int(a[1:]) for a in t[1:] if a[0] == "q" and a[1:].isdigit()]
        if not qs: continue
        if t[0] in ("CX", "CCX", "X") and qs[-1] < 22: xt.add(qs[-1])
        wk |= {q for q in qs if q >= 22}
    print(f"{s:>6}-{min(s+W,len(lines)):<6} {tof:>4} {cnt['HMR']:>4} {cnt['Z_POW']:>3} {(f'{min(lv)}..{max(lv)}' if lv else '-'):>7} {full:>4}  {len(xt):>2}         {len(wk):>2}")
zp = [i for i, l in enumerate(lines) if l.startswith("Z_POW")]
print("Z_POW line range", zp[0], zp[-1], "| all-live checkpoint line range", min(allive), max(allive))
