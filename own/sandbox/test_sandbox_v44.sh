#!/bin/bash
# Tests for run_isolated_v44.sh: network, writes outside SB, Windows drives, WSL interop, env.
set -uo pipefail
R=/mnt/c/Users/Skanda/kaggle_quantum/own/sandbox/run_isolated_v44.sh
SB=$(mktemp -d ~/qcc/sbtest.XXXX); RO=$(mktemp -d ~/qcc/rotest.XXXX); echo hi > $RO/f
cp /mnt/c/Windows/System32/whoami.exe $SB/w.exe
PY=$(ls -d ~/.local/share/uv/python/cpython-3.13.18-linux-x86_64-gnu)/bin/python3.13
sha256sum $R
bash $R $SB $RO $PY -I -c "
import os, socket, subprocess
def t(name, f):
    try: f(); print('FAIL (allowed):', name)
    except Exception as e: print('ok blocked:', name, type(e).__name__)
t('tcp 1.1.1.1:443', lambda: socket.create_connection(('1.1.1.1', 443), timeout=3))
t('dns', lambda: socket.getaddrinfo('kaggle.com', 443))
for p in ['/home/skanda/x', '/var/tmp/x', '/dev/shm/x', '/etc/x', '/tmp/ro/x', '/usr/x']:
    t('write ' + p, lambda p=p: open(p, 'w').write('x'))
print('mnt listing:', os.listdir('/mnt'), ' run listing:', os.listdir('/run'))
t('run windows exe', lambda: subprocess.run(['/tmp/sb/w.exe'], check=True, timeout=10, capture_output=True))
open('/tmp/sb/ok', 'w').write('x'); print('ok write /tmp/sb; ro read:', open('/tmp/ro/f').read().strip())
print('env:', sorted(os.environ))
print('ifaces:', socket.if_nameindex())
"
echo "outside: /tmp/x? $(ls /var/tmp/x /dev/shm/x 2>&1 | head -2 | tr '\n' ' ')"; ls $SB
rm -rf $SB $RO
