"""CCX targets by class, ancilla reuse, and what each ancilla holds when measured. argv: <kickmix_dir> <dfthcsos_dir> <k...>"""
import sys, collections
sys.path.insert(0, sys.argv[1])
import kickmix as km
def cls(q): return "sel" if q < 11 else ("word" if q < 46 else "anc")
for k in map(int, sys.argv[3:]):
    c = km.Circuit.from_file(f"{sys.argv[2]}/angle_k_{k}.kmb"); c.to_file(f"/tmp/_t{k}.kmx")
    tgt = collections.Counter(); per_anc = collections.Counter(); ops = collections.Counter()
    seq = []
    for l in open(f"/tmp/_t{k}.kmx"):
        p = l.split()
        if not p or p[0] in ("APPEND_TO_REGISTER", "REGISTER"): continue
        ops[p[0]] += 1
        if p[0] == "CCX":
            t = int(p[3][1:]); tgt[cls(t)] += 1
            if t >= 46: per_anc[t] += 1
            seq.append(("CCX", cls(t)))
        elif p[0] == "HMR": seq.append(("HMR", None))
    hist = collections.Counter(per_anc.values())
    first_hmr = next(i for i, s in enumerate(seq) if s[0] == "HMR")
    after = collections.Counter(s[1] for s in seq[first_hmr:] if s[0] == "CCX")
    print(f"loader {k}: CCX targets {dict(tgt)}; CCX per ancilla {dict(sorted(hist.items()))}; "
          f"CCX after first HMR {dict(after)}; ops {dict(ops.most_common(12))}")
