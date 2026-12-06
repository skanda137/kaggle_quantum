"""v19 check 2 (read-only): chemistry state-prep cost model vs the inner QROAM block size k.
Uses the official scoreinfra.costs_prepare unchanged; k is set by the model itself, this only tabulates it.
argv: <verifiers/dfthcsos dir> <submission.npz> <loader_toffoli_2pass> <loader_persistent> <loader_temporary>"""
import math, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from scoreinfra.costs_prepare import SpinFreeData_V1, QR
W = np.load(sys.argv[2])["W"]; print("W shape", W.shape)
LT, LP, LTMP = (int(a) for a in sys.argv[3:6])
R, B, C = W.shape[0], W.shape[1], W.shape[2]   # printed below for checking against the verifier's resources
m = SpinFreeData_V1(R=R, B=B, C=C, N=76, chi=10, beta=7)
outer, inner, giv = m.outer_state_prep(), m.inner_state_prep(), m.givens_rotations()
oq, iq = m.outer_state_prep_qubit_cost(), m.inner_state_prep_qubit_cost()
print(f"R={R} B={B} C={C}: outer {outer}, inner {inner}, givens {giv}; outer q {oq['persistent']}+{oq['temporary']}, inner q {iq['persistent']}+{iq['temporary']}")
b2 = math.ceil(math.log2(B)) + 10 + 1; RC = R * C
k_model = m.find_qroam_size_to_minimize_global_temp_ancilla(b2)
print(f"b2={b2}; QR-optimal k={QR(RC * B, b2)[0]}; model's k={k_model}; rotation-ancilla cap beta*(N-1)={7 * 75}")
base_T = LT + outer + inner + giv
pers = LP + oq["persistent"] + iq["persistent"]
print(f"model total T {base_T}, Q {pers + max(LTMP, oq['temporary'], iq['temporary'])}")
print(f"{'k':>2} {'inner T':>8} {'inner temp':>10} {'total T':>8} {'Q':>4} {'T*Q / current':>14}")
cur = None
for k in range(0, int(math.log2(B)) + 1):
    fq = RC * math.ceil((B + 1) / 2**k) + 2**k * b2
    inner_k = inner - (RC * math.ceil((B + 1) / 2**k_model) + 2**k_model * b2) + fq
    tmp_k = (iq["temporary"] - (math.ceil(math.log2(RC * math.ceil((B + 1) / 2**k_model))) + (2**k_model - 1) * b2)
             + math.ceil(math.log2(RC * math.ceil((B + 1) / 2**k))) + (2**k - 1) * b2)
    T = LT + outer + inner_k + giv; Q = pers + max(LTMP, oq["temporary"], tmp_k)
    if k == k_model: cur = T * Q
    print(f"{k:>2} {inner_k:>8} {tmp_k:>10} {T:>8} {Q:>4}   ", end="")
    print("" if cur is None else "", end="")
    print(f"{T * Q}" + ("  <- model's k" if k == k_model else ""))
