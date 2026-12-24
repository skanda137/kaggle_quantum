"""v42: DQI probe inputs of one forced error weight, drawn with the official sample_shots (own seed; not a scoring draw).
Same file format as v40_dqi_inputs.py. argv: <verifier.py> <kickmix dir> <N> <seed> <weight> <out>"""
import sys, importlib.util, struct
import numpy as np
VER, KM, N, SEED, WT, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
sys.path.insert(0, KM)
spec_ = importlib.util.spec_from_file_location("vdqi", VER); V = importlib.util.module_from_spec(spec_); sys.modules["vdqi"] = V; spec_.loader.exec_module(V)
import kickmix as km
spec = V.ProblemSpecDQI.benchmark_instance()
tables = V.FieldTables(km.GF2Field(spec.degree))
p = np.zeros(spec.max_errors + 1); p[WT] = 1.0
syn, mbuc, _ = V.sample_shots(spec, tables, np.random.default_rng(SEED), N, weight_probs=p)
with open(OUT, "wb") as f:
    f.write(struct.pack("<I", N)); f.write(syn.astype("<u2").tobytes()); f.write(mbuc.astype("<u2").tobytes())
print(f"wrote {N} shots of weight {WT}")
