"""v34: chemistry metrics with analytic gradients in (w, W), for a fixed angle-word table.
Mirrors dfthcsos.scoreinfra.dfthc_math.evaluate_dfthc_vectors (unmodified verifier, imported for inputs and
for the reference evaluation). Variables: w (R,B,C) lowercase weights and W (R,C) native offsets
(H2_I = W + sum_b w). U, the one-body rows, S and beta_1 are fixed.
"""
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment


class Model:
    def __init__(self, verifiers_dir, kickmix_dir, npz_path):
        sys.path.insert(0, verifiers_dir); sys.path.insert(0, kickmix_dir)
        import dfthcsos.verify as VF
        from dfthcsos.scoreinfra import dfthc_math as DM
        self.VF, self.DM = VF, DM
        self.inp = VF.load_inputs(npz_path)
        z = np.load(npz_path, allow_pickle=False)
        self.words = np.array(z["angle_words"]); self.edges = np.array(z["tree_edges"]).astype(np.int64)
        self.brot = 7
        self.Upar = np.array(z["U"])
        u_all = DM.reconstruct_u_vectors(self.words / (1 << (self.brot - 1)), self.edges)
        u_all = u_all / np.linalg.norm(u_all, axis=1, keepdims=True)
        self.V1, ub = DM.split_u_vectors(u_all, self.inp.w)
        self.u = ub / np.linalg.norm(ub, ord=2, axis=2)[:, :, None]          # (R,B,N)
        ref = self.inp.ref; N = int(ref["orbitals"]); self.N = N
        oei = np.asarray(ref["oei"], dtype=np.float64); tei = np.asarray(ref["tei"], dtype=np.float64)
        self.h1_thc = oei - 0.5 * np.einsum("prrq->pq", tei)
        S = self.inp.S; self.eta = ref["electrons"]
        self.A = self.h1_thc - 0.5 * self.eta * S + self.inp.beta_1 * np.eye(N)
        T = tei.reshape(N * N, N * N).copy()
        d = np.arange(N)
        T4 = T.reshape(N, N, N, N)
        T4[:, :, d, d] += 0.5 * S[:, :, None]
        T4[d, d, :, :] += 0.5 * S[None, :, :]
        self.T = T
        self.const_gap = (self.inp.energy_upper - (ref["ecore"] - self.eta * self.inp.beta_1))
        self.R, self.B, self.C = self.inp.w.shape

    def X(self, w):
        return np.einsum("rbp,rbq,rbc->rcpq", self.u, self.u, w, optimize=True)

    def reference(self, w, W):
        """The unmodified verifier's evaluate_dfthc_angle_words on (w, W)."""
        return self.DM.evaluate_dfthc_angle_words(self.words, w, W, self.inp.S, self.inp.beta_1, self.inp.ref,
                                                  brot=self.brot, tree_edges=self.edges, energy_upper=self.inp.energy_upper)

    def eval(self, w, W, grad=True, force_perm=None):
        R, B, C, N = self.R, self.B, self.C, self.N
        X = self.X(w)                                          # (R,C,N,N)
        Xa = X.reshape(R * C, N * N)
        h1p = self.A - np.einsum("rc,rcpq->pq", W, X, optimize=True)
        lam, E = np.linalg.eigh(h1p)
        ov = np.abs(self.V1 @ E)
        qi, ii = linear_sum_assignment(-ov)
        perm = np.empty(N, dtype=np.int64); perm[qi] = ii          # row j <-> eigen index perm[j]
        lsa_perm = perm
        if force_perm is not None: perm = force_perm
        h1q = np.einsum("j,jp,jq->pq", lam[perm], self.V1, self.V1)
        R1 = h1q - h1p
        e1 = float(np.linalg.norm(R1))
        R2 = Xa.T @ Xa - self.T
        e2 = float(np.linalg.norm(R2))
        wB = W + w.sum(axis=1)
        l1 = np.abs(w).sum(axis=1) + np.abs(wB)                    # (R,C)
        Lam = float(np.sum(np.abs(lam)) + self.DM.lambda_h2(w, W))
        ref = self.inp.ref; lh1 = float(np.sum(np.abs(lam)))
        E_SOS = float(ref["ecore"] - ref["electrons"] * self.inp.beta_1 - (lh1 - np.sum(lam)) - 0.5 * np.sum(W ** 2))
        gap = float(self.inp.energy_upper - E_SOS)
        leff = float(np.sqrt(gap * (2 * Lam - gap)))
        out = dict(error_1=e1, error_2=e2, Lambda=Lam, E_gap=gap, lambda_eff=leff, perm=lsa_perm,
                   _E=E, _lam=lam, _X=X, _W=W, _w=w)
        if not grad: return out
        # gradients wrt h1p (matrices), then wrt (w, W)
        c = np.einsum("jp,pq,jq->j", self.V1, R1, self.V1)
        Ep = E[:, perm]
        G_e1_h = (Ep * c) @ Ep.T - R1                               # d e1^2/2 / d h1p
        G_e1_h = G_e1_h / e1                                        # d e1 / d h1p
        sg = np.sign(lam)
        G_abs_h = (E * sg) @ E.T                                    # d sum|lam| / d h1p
        G_tr_h = np.eye(N)
        G_e2_X = (2.0 / e2) * (R2 @ Xa.T).T.reshape(R, C, N, N)     # d e2 / d X (sym)

        def via_h(Gh):          # d/d(w,W) of a function whose gradient wrt h1p is Gh
            gW = -np.einsum("pq,rcpq->rc", Gh, X, optimize=True)
            gX = -W[:, :, None, None] * Gh[None, None]
            return gX, gW
        def to_w(gX):           # chain X -> w
            return np.einsum("rcpq,rbp,rbq->rbc", gX, self.u, self.u, optimize=True)
        gX, gW = via_h(G_e1_h); g_e1 = (to_w(gX), gW)
        g_e2 = (to_w(G_e2_X), np.zeros_like(W))
        gXa, gWa = via_h(G_abs_h); gXt, gWt = via_h(G_tr_h)
        # Lambda = sum|lam| + 1/4 sum l1^2 ; d l1/dw_rbc = sign(w_rbc) + sign(wB_rc); d l1/dW_rc = sign(wB_rc)
        dl1_w = np.sign(w) + np.sign(wB)[:, None, :]
        gL = (to_w(gXa) + 0.5 * l1[:, None, :] * dl1_w, gWa + 0.5 * l1 * np.sign(wB))
        # gap = const + sum|lam| - tr(h1p) + 1/2 sum W^2
        gG = (to_w(gXa - gXt), gWa - gWt + W)
        # leff = sqrt(gap (2 Lam - gap)): d = (gap dLam + (Lam - gap) dgap) / leff
        gF = tuple((gap * a + (Lam - gap) * b) / leff for a, b in zip(gL, gG))
        out.update(g_e1=g_e1, g_e2=g_e2, g_Lambda=gL, g_gap=gG, g_leff=gF)
        return out

    def via_h(self, Gh, X, W):
        return -W[:, :, None, None] * Gh[None, None], -np.einsum("pq,rcpq->rc", Gh, X, optimize=True)

    def to_w(self, gX):
        return np.einsum("rcpq,rbp,rbq->rbc", gX, self.u, self.u, optimize=True)

    def overlap_sum(self, o, perm, grad=True):
        """sum_j |v_j . e_perm(j)| at the point of eval result o, and its gradient in (w, W)."""
        E, lam = o["_E"], o["_lam"]; N = self.N
        P = self.V1 @ E
        S = float(np.sum(np.abs(P[np.arange(N), perm])))
        if not grad: return S
        M = np.zeros((N, N))
        for j in range(N):
            k = perm[j]; s = np.sign(P[j, k]); d = lam[k] - lam
            d[k] = np.inf
            coef = s * P[j] / d
            M[:, k] += 0.5 * coef; M[k, :] += 0.5 * coef
        Gh = E @ M @ E.T
        gX, gW = self.via_h(Gh, o["_X"], o["_W"])
        return S, (self.to_w(gX), gW)
