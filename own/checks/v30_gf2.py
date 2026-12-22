"""GF(2) linear algebra on packed bit-columns over the care set (numpy uint64)."""
import numpy as np

def pack(cols_bool):
    """cols_bool: (n_points, n_cols) bool -> (n_cols, W) uint64 packed rows (each row = one column vector)."""
    n, m = cols_bool.shape
    W = (n + 63) // 64
    pad = np.zeros((W * 64, m), dtype=bool); pad[:n] = cols_bool
    by = np.packbits(pad.T.reshape(m, W, 64)[:, :, ::-1], axis=2, bitorder="big")
    return by.view(">u8").reshape(m, W).astype(np.uint64)

class Basis:
    """Incremental row-echelon basis of packed vectors; tracks pivots for reduction."""
    def __init__(self, W):
        self.W = W; self.rows = []; self.piv = []   # pivot = (word, bitmask)
    def reduce(self, v):
        v = v.copy()
        for r, (w, m) in zip(self.rows, self.piv):
            if v[w] & m: v ^= r
        return v
    def add(self, v):
        v = self.reduce(v)
        nz = np.flatnonzero(v)
        if not len(nz): return False
        w = int(nz[0]); x = int(v[w]); m = np.uint64(1 << (x.bit_length() - 1))
        # keep fully reduced: eliminate this pivot from existing rows
        for i, (r, (pw, pm)) in enumerate(zip(self.rows, self.piv)):
            if r[w] & m: self.rows[i] = r ^ v
        self.rows.append(v); self.piv.append((w, m)); return True
    @property
    def dim(self): return len(self.rows)

def rank(vectors, W):
    b = Basis(W)
    for v in vectors: b.add(v)
    return b.dim
