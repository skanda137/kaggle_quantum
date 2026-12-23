"""List Z_POW ops of an invsqrt .kmb with condition depth and class. argv: <kickmix> <kmb>"""
import sys, io
from fractions import Fraction
sys.path.insert(0, sys.argv[1])
import kickmix as km
c = km.Circuit.from_file(sys.argv[2], format="kmb")
b = io.BytesIO(); c.to_file(b, format="kmx"); L = b.getvalue().decode().splitlines()
d = 0
for i, l in enumerate(L):
    if l.startswith("PUSH_CONDITION"): d += 1
    if l.startswith("POP_CONDITION"): d -= 1
    if l.startswith("Z_POW"):
        p = l.split(); a = Fraction(p[2]); den = a.denominator
        print(i, "depth", d, p[1], "if" in l, f"denom 2^{den.bit_length()-1}" if den & (den - 1) == 0 else f"denom {den}", float(a))
