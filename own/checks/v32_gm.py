"""GM per salt for the new set, apex, and the hybrid (new chem+invsqrt, apex dqi)."""
import json, os, math
REF = dict(chem=3355599588.3155375, dqi=24439463583672.93, inv=2076774.233715282)
H = os.path.expanduser("~")
def score(d, t, s):
    return json.load(open(f"{d}/{t}_{s}.json"))
new = f"{H}/qcc/dl/s5_20261223/v"; apx = f"{H}/qcc/build/apex_20261214"
print("apex files:", sorted(f for f in os.listdir(apx) if f.endswith(".json")))
gm = lambda c, q, i: (REF["chem"] / c * REF["dqi"] / q * REF["inv"] / i) ** (1 / 3)
for s in ["empty", "draw-01", "draw-02", "draw-03", "draw-04"]:
    c = score(new, "chem", s)["score"]; i = score(new, "invsqrt", s)["score"]; qn = score(new, "dqi", s)
    row = f"{s:8} new: dqi fail {qn['value_errors']}+{qn['phase_errors']} T {qn['toffoli_count']:.1f} GM {gm(c, qn['score'], i):.5f}"
    p = f"{apx}/dqi_{s}.json"
    if os.path.exists(p):
        qa = json.load(open(p)); ca = json.load(open(f"{apx}/chem_{s}.json"))["score"] if os.path.exists(f"{apx}/chem_{s}.json") else None
        ia = json.load(open(f"{apx}/invsqrt_{s}.json"))["score"] if os.path.exists(f"{apx}/invsqrt_{s}.json") else None
        row += f" | apex dqi fail {qa['value_errors']}+{qa['phase_errors']} T {qa['toffoli_count']:.1f}"
        if ca and ia: row += f" apexGM {gm(ca, qa['score'], ia):.5f}"
        row += f" hybridGM {gm(c, qa['score'], i):.5f}"
    print(row)
z = lambda q: gm(244109794.93905452, q, 59181.65)
print("new set at 0 failures (R 1.19126, T 315,697):", round(z(1.1912604648115832 * 900**2 * 315697), 5), "| at 1 failure:", round(z(1.1967314991687559 * 900**2 * 315697), 5))
print("hybrid at 0 failures (apex T 316,094):", round(z(1.1912604648115832 * 900**2 * 316094), 5))
