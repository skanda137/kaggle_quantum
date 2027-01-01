"""v44: extract %%writefile cells of the OpenSalt notebook as plain files (data only, nothing executed).
argv: <notebook.ipynb> <out dir> <first cell> <last cell>"""
import hashlib, json, os, sys
nb, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
raw = open(nb, 'rb').read(); print('notebook sha256', hashlib.sha256(raw).hexdigest())
cells = json.loads(raw)['cells']
for i in range(a, b + 1):
    src = ''.join(cells[i]['source']); first, _, body = src.partition('\n')
    assert first.startswith('%%writefile {PIPE}/'), (i, first)
    rel = os.path.normpath(first.split('{PIPE}/', 1)[1].strip()); assert not rel.startswith(('..', '/')), rel
    p = os.path.join(out, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(body)
    print(i, hashlib.sha256(body.encode()).hexdigest()[:12], len(body.splitlines()), rel)
