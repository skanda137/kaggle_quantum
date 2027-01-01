"""Advisor brief v45 step 1: extract a downloaded zip (read as data) with path checks, then print every member's sha256
and whether it equals the same member of a reference set. argv: <zip> <out dir> <ref unz dir> <ref label>"""
import hashlib, os, sys, zipfile
zp, out, ref, lab = sys.argv[1:5]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while (b := f.read(1 << 24)): h.update(b)
    return h.hexdigest()
z = zipfile.ZipFile(zp)
for i in z.infolist():
    n = i.filename
    assert not n.startswith("/") and ".." not in n.split("/") and "\\" not in n and ":" not in n, n
    if i.is_dir(): continue
    p = os.path.join(out, n); os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        with z.open(i) as f, open(p + ".tmp", "wb") as g:
            while (b := f.read(1 << 24)): g.write(b)
        os.replace(p + ".tmp", p)
for i in sorted(z.infolist(), key=lambda i: i.filename):
    if i.is_dir(): continue
    p = os.path.join(out, i.filename); h = sha(p)
    assert os.path.getsize(p) == i.file_size, i.filename
    r = os.path.join(ref, i.filename)
    o = sha(r) if os.path.exists(r) else "absent"
    print(f"{i.filename:36s} {i.file_size:>11d} {h}  {lab}:{'same' if o == h else o[:8]}")
