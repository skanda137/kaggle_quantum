"""Diff two chemistry .npz files key by key. argv: <a.npz> <b.npz>"""
import sys
import numpy as np
A = np.load(sys.argv[1], allow_pickle=False); B = np.load(sys.argv[2], allow_pickle=False)
for k in sorted(set(A.files) | set(B.files)):
    if k not in A.files or k not in B.files: print(f"{k}: only in {'A' if k in A.files else 'B'}"); continue
    a, b = A[k], B[k]
    if a.shape != b.shape: print(f"{k}: shape {a.shape} vs {b.shape}"); continue
    if np.array_equal(a, b): print(f"{k}: equal {a.dtype} {a.shape}"); continue
    d = np.abs(a.astype(np.float64) - b.astype(np.float64))
    print(f"{k}: DIFF {a.dtype} {a.shape} max|d| {d.max():.3e} n_diff {(d > 0).sum()} max|a| {np.abs(a).max():.3e}")
