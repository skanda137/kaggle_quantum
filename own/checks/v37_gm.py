"""v37: one row per dqi file, with the new set's chemistry and invsqrt costs (salt '', identical on all 5 salts to 0.1).
R(n) comes from the official verifier's own clopper_pearson_upper_bound and repetition_overhead (n failed shots out of
the verifier's shot count), checked against the R in the verifier outputs. GM at the measured rate is the mean of GM(n)
under Poisson(n; lambda), lambda = failures in the 5 fixed draws / 5.
argv: <kickmix> <verify_submission_dqi.py> <chem.json> <invsqrt.json> <label>=<dir with dqi_{salt}.json> ..."""
import importlib.util, json, math, sys
sys.path.insert(0, sys.argv[1])
s_ = importlib.util.spec_from_file_location("official_dqi_verifier", sys.argv[2])
V = importlib.util.module_from_spec(s_); sys.modules[s_.name] = V; s_.loader.exec_module(V)
REF = dict(chem=3355599588.3155375, dqi=24439463583672.93, invsqrt=2076774.233715282)
S = ["empty", "draw-01", "draw-02", "draw-03", "draw-04"]
c = json.load(open(sys.argv[3])); i = json.load(open(sys.argv[4]))
assert c["status"] == i["status"] == "PASS"
NS = V.ProblemSpecDQI.benchmark_instance().num_shots
R = lambda n: V.repetition_overhead(V.clopper_pearson_upper_bound(n, NS))
gm = lambda d: (REF["chem"] / c["score"] * REF["dqi"] / d * REF["invsqrt"] / i["score"]) ** (1 / 3)
print(f"chem {c['score']:.2f}, invsqrt {i['score']:.3f}; shots per dqi draw {NS}")
print("R(n):", ", ".join(f"{n}: {R(n):.10f}" for n in range(7)))
print("| dqi sha | qubits | mean Toffolis | failures '' / d1 / d2 / d3 / d4 (value+phase) | phase errors | GM 0 fail | GM 1 fail | GM 2 fail | mean fail/draw | GM at that rate |")
print("|---|---|---|---|---|---|---|---|---|---|")
for arg in sys.argv[5:]:
    lab, d = arg.split("=", 1)
    J = [json.load(open(f"{d}/dqi_{s}.json")) for s in S]
    assert all(j["status"] == "PASS" for j in J) and len({j["circuit_sha256"] for j in J}) == 1 and len({j["num_qubits"] for j in J}) == 1
    for j in J:  # the verifier's own R must equal ours at its failure count
        assert abs(j["repetition_factor"] - R(j["value_errors"] + j["phase_errors"])) < 1e-12, (lab, j["repetition_factor"])
    q = J[0]["num_qubits"]; T = sum(j["toffoli_count"] for j in J) / 5
    f = [j["value_errors"] + j["phase_errors"] for j in J]; ph = sum(j["phase_errors"] for j in J); lam = sum(f) / 5
    g = lambda n: gm(R(n) * q * q * T)
    exp = sum(math.exp(-lam) * lam ** n / math.factorial(n) * g(n) for n in range(40))
    print(f"| {J[0]['circuit_sha256'][:8]} ({lab}) | {q} | {T:,.1f} | {' / '.join(f'{j['value_errors']}+{j['phase_errors']}' for j in J)} | {ph} | "
          f"{g(0):.5f} | {g(1):.5f} | {g(2):.5f} | {lam:.1f} | {exp:.5f} |")
