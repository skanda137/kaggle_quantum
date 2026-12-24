#!/bin/bash
# v41 step 1: stage the 33.94667 download by sha256, extract with path checks, member shas vs be07f825.
set -euo pipefail
SRC="/mnt/c/Users/HP/Downloads/submission.zip"
WANT=aeb4a9650b2167e71a88c00c2dc7313d9d256e86bc66aecdda04f254de70f25f
D=~/qcc/build/pub_33946
got=$(sha256sum "$SRC" | cut -d' ' -f1); [ "$got" = "$WANT" ] || { echo "SHA MISMATCH $got"; exit 1; }
mkdir -p $D
[ -f $D/download.zip ] || cp "$SRC" $D/download.zip
got=$(sha256sum $D/download.zip | cut -d' ' -f1); [ "$got" = "$WANT" ] || { echo "SHA MISMATCH copy $got"; exit 1; }
echo "zip $got"
cd / && ~/qcc/.venv/bin/python -I -c "
import zipfile, sys, os, hashlib
z = zipfile.ZipFile(sys.argv[1]); out = sys.argv[2]
for i in z.infolist():
    n = i.filename
    assert not n.startswith('/') and '..' not in n.split('/') and '\\\\' not in n, n
    if n.endswith('/'): continue
    p = os.path.join(out, n); os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        with z.open(i) as f, open(p, 'wb') as g:
            while (b := f.read(1 << 20)): g.write(b)
old = sys.argv[3]
for i in sorted(z.infolist(), key=lambda i: i.filename):
    if i.filename.endswith('/'): continue
    h = hashlib.sha256(open(os.path.join(out, i.filename), 'rb').read()).hexdigest()
    op = os.path.join(old, i.filename)
    o = hashlib.sha256(open(op, 'rb').read()).hexdigest() if os.path.exists(op) else 'absent'
    print(f'{i.filename:32s} {i.file_size:>11d} {h}  be07f825:{\"same\" if o == h else o[:8]}')
" $D/download.zip $D/unz ~/qcc/dl/s7_20261224/unz
