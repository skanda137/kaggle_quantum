"""Failure structure across failure_patterns JSONs: failures vs all shots by error weight, plus per-failure features.
argv: <patterns.json> ...   (one JSON per draw; each has weight_hist over all shots and the failing shots)"""
import collections, json, sys
import numpy as np
tot = collections.Counter(); fail = collections.Counter(); rows = []
for p in sys.argv[1:]:
    d = json.load(open(p))
    for w, c in enumerate(d["weight_hist"]): tot[w] += c
    for f in d["failures"]:
        fail[f["weight"]] += 1
        pos = np.array(f["positions"]); val = np.array(f["values"])
        rows.append((d["file_sha256"][:8], d["salt"], f["weight"], f["kind"], f["num_bad_syndrome_bits"], len(f["bad_syndrome_regs"]),
                     f["num_dirty_ancilla"], int(pos.min()), int(pos.max()), len(set(val.tolist())) < len(val)))
print(f"draws {len(sys.argv) - 1}, shots {sum(tot.values()):,}, failures {sum(fail.values())}")
print("weight | shots | failures | failures per shot")
for w in sorted(set(tot) | set(fail)):
    if tot[w] or fail[w]: print(f"{w:>6} | {tot[w]:>9,} | {fail[w]:>3} | {fail[w] / tot[w] if tot[w] else float('nan'):.2e}")
lo = sum(tot[w] for w in tot if w <= 19); lof = sum(fail[w] for w in fail if w <= 19)
hi = sum(tot[w] for w in tot if w >= 20); hif = sum(fail[w] for w in fail if w >= 20)
print(f"weight <= 19: {lof} / {lo:,} shots; weight >= 20: {hif} / {hi:,} shots")
print("file salt weight kind bad_bits bad_regs dirty_anc min_pos max_pos repeated_value")
for r in sorted(rows, key=lambda r: r[2]): print(*r)
