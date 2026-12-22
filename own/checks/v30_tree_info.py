"""npz keys, tree shape, internal nodes, and per-angle top-bit / value stats. argv: <submission.npz> <tables.npz>"""
import sys, collections
import numpy as np
z = np.load(sys.argv[1], allow_pickle=False)
for k in z.files: print(k, z[k].shape, z[k].dtype)
E = z["tree_edges"]
print("edges:", E.tolist())
outs = collections.defaultdict(list)
for i, (p, c) in enumerate(E): outs[int(p)].append(i)
internal = [c for p, c in E if outs[int(c)]]
print("non-root internal nodes:", len(internal), "| root out-degree", len(outs[0]), "| leaves", sum(1 for p, c in E if not outs[int(c)]))
words = np.load(sys.argv[2])["words"]
top = (words >> 6) & 1
print("top-bit mean per angle:", np.round(top.mean(0), 2).tolist())
print("distinct values per angle (min/median/max):", min(len(np.unique(words[:, e])) for e in range(75)), int(np.median([len(np.unique(words[:, e])) for e in range(75)])), max(len(np.unique(words[:, e])) for e in range(75)))
