import io, sys, struct
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import kickmix as km
from kmb_layout import parse
def kmb(text):
    c = km.Circuit(text); b = io.BytesIO(); c.to_file(b, format="kmb"); return b.getvalue()
tests = ["X q0\n", "Z q0\n", "CX q0 q1\n", "CZ q0 q1\n", "SWAP q0 q1\n", "CCX q0 q1 q2\n", "CCZ q0 q1 q2\n",
         "CSWAP q0 q1 q2\n", "HMR q0 b0\n", "R q0 b0\n", "CX q0 q1 if b0\n", "CZ q0 q1 if b3\n", "X q0 if b1\n",
         "Z q0 if b1\n", "CCX q0 q1 q2 if b2\n", "PUSH_CONDITION if b0\nCX q0 q1\nPOP_CONDITION\n", "NEG if b0\n",
         "NEG\n", "BIT_INVERT b0\n", "BIT_INVERT b1 if b0\n", "BIT_STORE0 b0\n", "BIT_STORE1 b0\n", "INFO_TAG 7\n",
         "Z_POW q0 0.125\n",
         'REGISTER r0 "x"\nAPPEND_TO_REGISTER q0 r0\nAPPEND_TO_REGISTER q1 r0\nCX q0 q1\n',
         'REGISTER r0 "x"\nAPPEND_TO_REGISTER q0 r0\nREGISTER r1 "E1"\nAPPEND_TO_REGISTER b0 r1\nCX q0 q1\n']
for t in tests:
    try:
        b = kmb(t)
    except Exception as e:
        print(f"{t.strip().replace(chr(10), ' / ')!r:62s} cannot build: {str(e)[:60]}"); continue
    h, regs, secs = parse(b)
    desc = []
    for sid, (p, ln) in sorted(secs.items()):
        if ln == 0: continue
        pay = b[p:p + ln]
        if sid == 1: desc.append(f"ops={pay.hex()}")
        elif ln % 4 == 0: desc.append(f"s{sid}={list(struct.unpack_from(f'<{ln // 4}I', pay))}")
        else: desc.append(f"s{sid}=0x{pay.hex()}")
    print(f"{t.strip().replace(chr(10), ' / ')!r:62s} regs={regs} | {' '.join(desc)}")
