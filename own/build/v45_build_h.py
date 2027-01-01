"""Advisor brief v45 step 4: hybrid H = the V22 download's invsqrt.kmb and dfthcsos/ (15 loaders + npz), with dqi.kmb
replaced by another file. Members are copied (never edited), identified by sha256 prefix, written in the download's
member order; members outside the submission format (e.g. reports/) are left out and listed. The zip is re-read and
every member's sha256 compared with its source.
argv: <download.zip> <its sha prefix> <download unz dir> <dqi.kmb> <dqi sha prefix> <out dir>"""
import hashlib, os, shutil, sys, zipfile
dl, dl_sha, unz, dqi, dqi_sha, out = sys.argv[1:7]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while (b := f.read(1 << 24)): h.update(b)
    return h.hexdigest()
assert sha(dl).startswith(dl_sha), "download sha"
assert sha(dqi).startswith(dqi_sha), "dqi sha"
names = [i.filename for i in zipfile.ZipFile(dl).infolist() if not i.is_dir()]
keep = lambda m: m in ("dqi.kmb", "invsqrt.kmb") or m.startswith("dfthcsos/")
order = [m for m in names if keep(m)]
for m in names:
    if not keep(m): print(f"left out: {m}")
want = {"dqi.kmb", "invsqrt.kmb", "dfthcsos/submission.npz"} | {f"dfthcsos/angle_k_{k}.kmb" for k in range(15)}
assert set(order) == want, sorted(set(order) ^ want)
os.makedirs(out); src = {}
for m in order:
    s = dqi if m == "dqi.kmb" else f"{unz}/{m}"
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
    assert [i.filename for i in z.infolist()] == order
    for m in order:
        h = hashlib.sha256()
        with z.open(m) as f:
            while (b := f.read(1 << 24)): h.update(b)
        assert h.hexdigest() == src[m], f"zip member {m}"
print(f"zip re-read: {len(order)} members match. {zp} {os.path.getsize(zp)} bytes sha256 {sha(zp)}")
