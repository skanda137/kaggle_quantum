"""Unified diff of two .kmb circuits as kmx text (Z_POW angles shortened). argv: <kickmix> <a.kmb> <b.kmb>"""
import sys, io, difflib, re
sys.path.insert(0, sys.argv[1])
import kickmix as km
def txt(p):
    c = km.Circuit.from_file(p, format="kmb"); b = io.BytesIO(); c.to_file(b, format="kmx")
    return [re.sub(r"(Z_POW q\d+ )(\S{14})\S*", r"\1\2…", l) for l in b.getvalue().decode().splitlines()]
a, b = txt(sys.argv[2]), txt(sys.argv[3])
for l in difflib.unified_diff(a, b, lineterm="", n=2): print(l)
