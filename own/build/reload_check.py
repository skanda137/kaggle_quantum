"""Reload check: load kmb, re-serialize as kmb, assert byte-identical. argv: <kickmix_dir> <kmb>"""
import hashlib, io, sys
sys.path.insert(0, sys.argv[1]); import kickmix as km
c = km.Circuit.from_file(sys.argv[2], format="kmb")
b = io.BytesIO(); c.to_file(b, format="kmb")
a = hashlib.sha256(open(sys.argv[2], "rb").read()).hexdigest(); r = hashlib.sha256(b.getvalue()).hexdigest()
print("reload_equal", a == r, a); assert a == r
