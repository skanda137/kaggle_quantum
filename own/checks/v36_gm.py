"""v36: per-salt GM of the new set (be07f825) and the hybrid, plus the hybrid's predicted GM at 0, 1 and 2 DQI failures.
R(n) = dqi score / (Q^2 * mean Toffolis), read from verifier outputs with n value errors. argv: <new v dir> <hybrid v dir>"""
import json, sys
REF = dict(chem=3355599588.3155375, dqi=24439463583672.93, invsqrt=2076774.233715282)
S = ["empty", "draw-01", "draw-02", "draw-03", "draw-04"]
J = lambda d, t, s: json.load(open(f"{d}/{t}_{s}.json"))
gm = lambda c, q, i: (REF["chem"] / c * REF["dqi"] / q * REF["invsqrt"] / i) ** (1 / 3)
R = {}
for d in sys.argv[1:3]:
    for s in S:
        q = J(d, "dqi", s); r = q["score"] / (q["num_qubits"] ** 2 * q["toffoli_count"])
        n = q["value_errors"] + q["phase_errors"]
        assert n not in R or abs(R[n] - r) < 1e-12, (n, R[n], r); R[n] = r
print("R(n):", {k: round(v, 10) for k, v in sorted(R.items())})
for lab, d in zip(["new set", "hybrid"], sys.argv[1:3]):
    print(f"\n{lab}: {d}")
    print(f"{'salt':8} {'chem cost':>14} {'Q':>4} {'invsqrt cost':>12} {'Q':>3} {'worst':>8} {'dqi T':>12} {'Q':>4} {'fail':>4} {'dqi sha':>9} {'GM':>9}")
    for s in S:
        c, i, q = J(d, "chem", s), J(d, "invsqrt", s), J(d, "dqi", s)
        assert c["status"] == i["status"] == q["status"] == "PASS"
        print(f"{s:8} {c['score']:>14.1f} {c['num_qubits']:>4} {i['score']:>12.3f} {i['num_qubits']:>3} {i['worst_error_over_tolerance']:>8.5f} "
              f"{q['toffoli_count']:>12.3f} {q['num_qubits']:>4} {q['value_errors']}+{q['phase_errors']} {q['circuit_sha256'][:8]:>9} {gm(c['score'], q['score'], i['score']):>9.5f}")
d = sys.argv[2]; c = J(d, "chem", "empty")["score"]; i = J(d, "invsqrt", "empty")["score"]
T = sum(J(d, "dqi", s)["toffoli_count"] for s in S) / 5
print(f"\nhybrid predicted (mean dqi T {T:.1f}, Q 900):", {n: round(gm(c, R[n] * 900 ** 2 * T, i), 5) for n in sorted(R) if n <= 2})
