"""v40c: dump DQI test inputs drawn with the official verifier's sample_shots (probe inputs, own seed; not a scoring draw).
File: u32 N | N x 70 u16 syndromes | N x 4095 u16 MBUC values.  argv: <verifier.py> <kickmix dir> <N> <seed> <out>"""
import sys, importlib.util, struct
import numpy as np
VER, KM, N, SEED, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, KM)
spec_ = importlib.util.spec_from_file_location("vdqi", VER); V = importlib.util.module_from_spec(spec_); sys.modules["vdqi"] = V; spec_.loader.exec_module(V)
import kickmix as km
spec = V.ProblemSpecDQI.benchmark_instance()
tables = V.FieldTables(km.GF2Field(spec.degree))
syn, mbuc, _ = V.sample_shots(spec, tables, np.random.default_rng(SEED), N)
with open(OUT, "wb") as f:
    f.write(struct.pack("<I", N)); f.write(syn.astype("<u2").tobytes()); f.write(mbuc.astype("<u2").tobytes())
print(f"wrote {N} shots: m={spec.m} n={spec.n} degree={spec.degree}; nonzero-syndrome shots {(syn != 0).any(1).sum()}")
