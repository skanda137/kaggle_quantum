"""Per loader: which signal classes feed the CCX controls, peak live ancillas, AND depth. argv: <kickmix_dir> <dfthcsos_dir>"""
import sys, collections
sys.path.insert(0, sys.argv[1])
import kickmix as km
SEL, WORD = range(0, 11), range(11, 46)
def cls(q): return "sel" if q in SEL else ("word" if q in WORD else "anc")
print(" k | CCX | ctrl sel | ctrl word | ctrl anc | HMR | CZ | peak anc | AND depth | distinct anc")
for k in range(15):
    c = km.Circuit.from_file(f"{sys.argv[2]}/angle_k_{k}.kmb")
    c.to_file(f"/tmp/_l{k}.kmx")
    lines = open(f"/tmp/_l{k}.kmx").read().split("\n")
    ctrl = collections.Counter(); n = collections.Counter(); live = set(); peak = 0
    depth = collections.defaultdict(int); maxd = 0; anc_seen = set()
    for l in lines:
        p = l.split()
        if not p or p[0] in ("APPEND_TO_REGISTER", "REGISTER"): continue
        n[p[0]] += 1
        qs = [int(t[1:]) for t in p[1:] if t.startswith("q")]
        if p[0] == "CCX":
            a, b, t = qs
            ctrl[cls(a)] += 1; ctrl[cls(b)] += 1
            if t >= 46: live.add(t); anc_seen.add(t); peak = max(peak, len(live))
            d = 1 + max(depth[a], depth[b]); depth[t] = max(depth[t], d); maxd = max(maxd, d)
        elif p[0] == "CX":
            a, t = qs; depth[t] = max(depth[t], depth[a])
        elif p[0] in ("HMR",):
            for q in qs: live.discard(q)
    print(f"{k:>2} | {n['CCX']:>3} | {ctrl['sel']:>8} | {ctrl['word']:>9} | {ctrl['anc']:>8} | {n['HMR']:>3} | {n['CZ']:>3} | {peak:>8} | {maxd:>9} | {len(anc_seen):>4}")
