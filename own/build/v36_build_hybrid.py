"""v36 step 1: hybrid = every member of the be07f825 download except dqi.kmb, which is a245d193 (the 33.82 set's DQI).
Members are copied (never edited), identified by sha256 prefix, written in the download's member order, and the zip is
re-read and every member's sha256 compared with its source. argv: <download.zip> <new unz dir> <a245d193 dqi.kmb> <out dir>"""
import hashlib, os, shutil, sys, zipfile
dl, new, dqi, out = sys.argv[1:5]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while (b := f.read(1 << 24)): h.update(b)
    return h.hexdigest()
assert sha(dl).startswith("be07f825"), "download sha"
assert sha(dqi).startswith("a245d193"), "dqi sha"
order = [i.filename for i in zipfile.ZipFile(dl).infolist() if not i.is_dir()]
os.makedirs(out); src = {}
for m in order:
    s = dqi if m == "dqi.kmb" else f"{new}/{m}"
    d = f"{out}/files/{m}"; os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(s, d)
    src[m] = sha(s); assert sha(d) == src[m], m
    print(f"{src[m]} {os.path.getsize(d):>11} {m}")
zp = f"{out}/submission.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for m in order:
        zi = zipfile.ZipInfo(m, (1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
        with open(f"{out}/files/{m}", "rb") as f, z.open(zi, "w", force_zip64=True) as w:
            while (b := f.read(1 << 24)): w.write(b)
with zipfile.ZipFile(zp) as z:
    for m in order:
        h = hashlib.sha256()
        with z.open(m) as f:
            while (b := f.read(1 << 24)): h.update(b)
        assert h.hexdigest() == src[m], f"zip member {m}"
print(f"zip re-read: {len(order)} members match. {zp} {os.path.getsize(zp)} bytes sha256 {sha(zp)}")
