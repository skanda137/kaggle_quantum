"""Pack an 18-member submission zip in the parent zip's member order, with pin checks.
argv: <parent.zip> <pins.json> <dir with members> <out.zip> <member to exempt from pin (the swapped one)>
Every member except the exempt one must match its pin (size, crc32, sha256). Deflate, fixed 1980 dates."""
import hashlib, json, sys, zipfile, zlib
parent, pins_path, src, out, exempt = sys.argv[1:6]
pins = json.load(open(pins_path))
order = [i.filename for i in zipfile.ZipFile(parent).infolist()]
assert sorted(order) == sorted(pins), "parent members != pins"
def stat(p):
    h, crc, n = hashlib.sha256(), 0, 0
    with open(p, "rb") as f:
        while (b := f.read(1 << 24)):
            h.update(b); crc = zlib.crc32(b, crc); n += len(b)
    return [n, crc, h.hexdigest()]
for m in order:
    s = stat(f"{src}/{m}")
    if m == exempt:
        print(f"{m}: exempt (swapped) size {s[0]} sha {s[2]}"); assert s[0] == pins[m][0]
    else:
        assert s == pins[m], f"PIN MISMATCH {m}: {s} vs {pins[m]}"
print(f"pins OK: {len(order) - 1}/{len(order) - 1} unchanged members match")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for m in order:
        zi = zipfile.ZipInfo(m, (1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
        with open(f"{src}/{m}", "rb") as f, z.open(zi, "w", force_zip64=True) as w:
            while (b := f.read(1 << 24)): w.write(b)
print("zip written", out)
