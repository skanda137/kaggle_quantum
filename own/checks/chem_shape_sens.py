"""v20 item 1 (read-only): chemistry formula cost vs factorization shape (R,B,C), loaders and lambda held fixed.
Mirrors verify.heuristic_costs with the official scoreinfra.costs_prepare, unchanged.
argv: <verifiers/dfthcsos dir> <loader_toffoli_2pass> <loader_persistent> <loader_temporary> <GM>"""
import sys
sys.path.insert(0, sys.argv[1])
from scoreinfra.costs_prepare import SpinFreeData_V1
LT, LP, LTMP = (int(a) for a in sys.argv[2:5]); GM = float(sys.argv[5])
def tq(R, B, C):
    m = SpinFreeData_V1(R=R, B=B, C=C, N=76, chi=10, beta=7)
    o, i = m.outer_state_prep_qubit_cost(), m.inner_state_prep_qubit_cost()
    T = LT + m.outer_state_prep() + m.inner_state_prep() + m.givens_rotations()
    Q = LP + o["persistent"] + i["persistent"] + max(LTMP, o["temporary"], i["temporary"])
    return T, Q
T0, Q0 = tq(9, 127, 45); print("current (9,127,45): T", T0, "Q", Q0)
def row(s):
    T, Q = tq(*s); f = T * Q / (T0 * Q0)
    print(f"{str(s):>14} T {T:>6} ({T - T0:+5}) Q {Q:>4} ({Q - Q0:+4})  TxQ {f:6.4f}  GM {GM * (f ** (-1 / 3) - 1):+7.3f}")
print("single-axis neighbours:")
for s in [(8, 127, 45)] + [(9, 127 - d, 45) for d in range(1, 9)] + [(9, 127, 45 - d) for d in range(1, 4)]:
    row(s)
print("target: TxQ <= 0.841 (lambda fixed). Closest shape per axis reaching it:")
for name, gen in [("R", ((r, 127, 45) for r in range(8, 0, -1))), ("B", ((9, b, 45) for b in range(126, 1, -1))), ("C", ((9, 127, c) for c in range(44, 0, -1)))]:
    hit = next((s for s in gen if (lambda t: t[0] * t[1])(tq(*s)) <= 0.841 * T0 * Q0), None)
    print(" ", name, end=": "); row(hit) if hit else print("none")
