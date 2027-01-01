"""v46: print sample kmx lines of an invsqrt .kmb around conditions and CCX, and the verifier's x range (read-only).
argv: <kickmix dir> <verify_submission_invsqrt.py> <kmb>"""
import sys, io, importlib.util
sys.path.insert(0, sys.argv[1]); import kickmix as km
s_ = importlib.util.spec_from_file_location("official_invsqrt_verifier", sys.argv[2])
V = importlib.util.module_from_spec(s_); sys.modules[s_.name] = V; s_.loader.exec_module(V)
spec = V.ProblemSpecInvSqrt.for_n_p(V.N_P, shots_per_x=1)
print("max_x", spec.max_x, "width", spec.width, "N_P", V.N_P)
c = km.Circuit.from_file(sys.argv[3], format="kmb")
b = io.BytesIO(); c.to_file(b, format="kmx"); L = b.getvalue().decode().splitlines()
first = [i for i, l in enumerate(L) if l.startswith("PUSH_CONDITION")][:2]
for i in first: print("\n".join(f"{j}: {L[j]}" for j in range(i - 3, i + 8)), "\n--")
cc = [i for i, l in enumerate(L) if l.startswith("CCX")][:3]
for i in cc: print(f"{i}: {L[i]}")
hm = [i for i, l in enumerate(L) if l.startswith("HMR")][:2]
for i in hm: print("\n".join(f"{j}: {L[j]}" for j in range(i - 1, i + 6)), "\n--")
