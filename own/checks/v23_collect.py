"""Collect failing shots from failure_patterns JSONs, gate each against the official verifier's totals.
argv: <out_targets.json> <patterns.json>:<official.json> ...   Prints one line per failing shot."""
import json, sys
out, pairs = sys.argv[1], sys.argv[2:]
targets = {}
for pr in pairs:
    pp, op = pr.split(":")
    p, o = json.load(open(pp)), json.load(open(op))
    if (p["value_errors"], p["phase_errors"]) != (o["value_errors"], o["phase_errors"]):
        raise SystemExit(f"GATE FAIL {pp}: patterns {p['value_errors']}+{p['phase_errors']} vs official {o['value_errors']}+{o['phase_errors']}")
    for f in p["failures"]:
        targets.setdefault(p["file_sha256"], []).append(
            {"salt": p["salt"], "batch": f["batch"], "shot": f["shot"], "kind": f["kind"], "weight": f["weight"]})
        print(p["file_sha256"][:8], repr(p["salt"]), f["batch"], f["shot"], f["kind"], f["weight"])
json.dump(targets, open(out, "w"), indent=1)
print("files:", {k[:8]: len(v) for k, v in targets.items()})
