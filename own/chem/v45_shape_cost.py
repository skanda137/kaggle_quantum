"""v45 (advisor brief "v43"): chemistry cost of shape neighbours of (R,B,C,brot) = (9,127,45,7) by the verifier's own
heuristic_costs, with the loaders scaled from the current 3,217 a pass by the address count A = 76 + R*B (and by
brot/7 for brot != 7), lambda_eff held at the current 46.8620926. Optimistic on loaders (public-engine quality on a new
table) and on lambda. argv: <verifiers dir> <kickmix dir>"""
import sys, math
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
from dfthcsos.verify import heuristic_costs
N, R = 76, 9
LEFF, GM0, PASS0, A0 = 46.8620926, 33.94663, 3217.0, 76 + 9 * 127
J, TEMP_ANG = 5, 82
def cost(B, C, brot):
    h = heuristic_costs(N, R, B, C, brot)
    A = N + R * B
    ang = 2 * PASS0 * (A / A0) * (brot / 7)
    T = ang + h["toffoli"]
    Q = h["persistent_qubits"] + J * brot + max(h["temporary_qubits"], TEMP_ANG)
    return T, Q, h
T0, Q0, _ = cost(127, 45, 7)
c0 = LEFF * T0 * Q0
print(f"base (9,127,45,7): T {T0:.0f} Q {Q0} cost {c0:,.0f}  (verifier: 12,856 x 405 = {12856*405*LEFF:,.0f})")
print("B   C  brot      T     Q   T*Q vs base   dGM (lambda equal)")
rows = []
for brot in (6, 7, 8):
    for C in (44, 45, 46):
        for B in range(119, 136):
            T, Q, h = cost(B, C, brot)
            r = T * Q / (T0 * Q0)
            dgm = GM0 * (r ** (-1 / 3) - 1)
            rows.append((B, C, brot, T, Q, r, dgm))
            print(f"{B:3d} {C:3d} {brot:4d} {T:8.0f} {Q:5d}   {r:8.5f}   {dgm:+.4f}")
