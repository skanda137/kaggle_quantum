"""Advisor brief v45 step 1: print the scalar fields of every .json member of an extracted set (read as data, never run).
argv: <unz dir>"""
import json, os, sys
root = sys.argv[1]
found = 0
for d, _, fs in sorted(os.walk(root)):
    for n in sorted(fs):
        if not n.endswith(".json"): continue
        found += 1
        p = os.path.join(d, n); j = json.load(open(p))
        print(f"== {os.path.relpath(p, root)}")
        if not isinstance(j, dict): print("  (not an object)", type(j).__name__); continue
        for k, v in j.items():
            if isinstance(v, (dict, list)): v = f"<{type(v).__name__} of {len(v)}>"
            print(f"  {k}: {str(v)[:120]}")
if not found: print("no .json members")
