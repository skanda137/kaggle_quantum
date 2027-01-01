"""Advisor brief v45: tally identity_test.py replay outputs. One row per JSON: inputs, failing under the original
simulator seed, of which phase, and the failing (salt, batch, shot). argv: <replay.json>..."""
import json, sys
tot = [0, 0, 0]
for p in sys.argv[1:]:
    r = json.load(open(p))["results"]
    f = [x for x in r if x["control_fails"]]
    ph = [x for x in f if x["rows"][0]["target_kind"] == "phase"]
    tot = [tot[0] + len(r), tot[1] + len(f), tot[2] + len(ph)]
    print(f"{p.rsplit('/', 1)[-1]:44s} n={len(r):3d} fail={len(f):3d} phase={len(ph)}  "
          + " ".join(f"{x['salt'] or chr(39) * 2}:b{x['batch']}:s{x['shot']}" for x in f))
print(f"TOTAL n={tot[0]} fail={tot[1]} phase={tot[2]}")
