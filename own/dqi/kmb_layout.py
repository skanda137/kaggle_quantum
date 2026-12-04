"""Read-only parser for kickmix .kmb, learned from tiny circuits; parse() asserts it consumes every byte.
Layout: magic(16) | u32 version | u32 nq | u32 nbits | u32 nregs | 8 x u64 stats (offsets 32..96) | u64 0
        | nregs x ([u64 0][u64 len][payload]) | sections [u64 id][u64 len][payload] ... to end of file.
Section 1: one opcode byte per op; 0x80 bit = conditional (condition bit in stream 9).
Operand streams (u32, op order): 2,3,4 = 3-qubit ops (opcode & 0x70 == 0x30); 5,6 = 2-qubit ops (0x20: CZ 20, CX 21,
SWAP 22); 7 = 1-qubit ops (0x10) and HMR (0x50); 8 = bit operand (0x40 bit ops, 0x50 HMR); 9 = conditions;
10 = Z_POW angles; 11 = trailer. PUSH_CONDITION = 0x81, POP_CONDITION = 0x01."""
import struct
MAGIC = bytes.fromhex("d750c7d5c329d326e3cc9f6834f2b8bf")

def parse(buf, size=None):
    size = len(buf) if size is None else size
    assert bytes(buf[:16]) == MAGIC, "bad magic"
    ver, nq, nbits, nregs = struct.unpack_from("<4I", buf, 16)
    stats = struct.unpack_from("<8Q", buf, 32)
    (z,) = struct.unpack_from("<Q", buf, 96); assert z == 0, f"expected 0 at 96, got {z}"
    off, regs = 104, []
    for _ in range(nregs):
        flag, ln = struct.unpack_from("<2Q", buf, off); assert flag == 0, f"register flag {flag} at {off}"
        name_len, count = struct.unpack_from("<2I", buf, off + 16)
        regs.append((bytes(buf[off + 24: off + 24 + name_len]).decode(), count))
        off += 16 + ln
    secs = {}
    while off < size:
        sid, ln = struct.unpack_from("<2Q", buf, off)
        assert sid not in secs, f"duplicate section {sid}"
        secs[sid] = (off + 16, ln); off += 16 + ln
    assert off == size, f"overran: {off} vs {size}"
    return dict(version=ver, nq=nq, nbits=nbits, nregs=nregs, stats=stats), regs, secs
