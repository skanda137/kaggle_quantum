# Credits

## 33.62344 set (zip sha256 9654da5b…, 151,341,059 bytes)

- Archive and circuits: ozertuu, "Google Quantum AI VQCC 33.62344 SOTA Apex", V106 (scriptVersionId 377907652), and the upstream authors it credits. Apache-2.0.
- Repacked unchanged (hash-checked) by the Kaggle notebook "quantum-circuits-21-37712-fused-dqi-reproduction".
- The credit chain lives in the parent notebook; the full author list, archive composition and Apache 2.0 notices are on its page.

Upstream authors as listed in kozykappa's credited fork "VQCC 33.62344 | Where the Frontier Is Tight" (pasted by the user 2026-12-04, quoted as given):

- Syed Asad Ali: original builder
- Aaron Flouro: bundle, invsqrt 19ac00a3 and chemistry loaders
- Elias T.-H. Shieh: deferred phase repair
- maoxin123: 36-qubit invsqrt
- goodpjw2008: chemistry loaders and edits; the commuting-CX draw of the DQI file
- The Loose Goose / konradbhopenottaken: DQI 3fb3bafb (six-anchor selector)
- Tony Li and Team ThemBones: DQI lineage
- kozykappa: tightness audit and re-draw file (fork additions only; not part of this archive)

Per-file attribution from the same fork:

| task | file | credited to |
|---|---|---|
| invsqrt | 19ac00a3, 36 qubits | Aaron Flouro, on Elias T.-H. Shieh's deferred phase repair |
| dqi | 3fb3bafb, 900 qubits | The Loose Goose's six-anchor selector, with goodpjw2008's commuting-CX draw |
| chemistry | 15 loaders (f5edd890… etc.) + weights 27ee56ef | as above; the 33.62341 to 33.62344 step was a weight refit |

Source note: this list is the fork's summary of the parent's credits, not a copy taken from the parent V106 page itself. Check it against the parent page before any public write-up.

## 33.63550 "SOTA Apex" set (zip sha256 b0aceb95…, 151,416,681 bytes)

Kaggle notebook "Google Quantum AI VQCC 33.63550 SOTA Apex", built from the public dataset ozertuu/quantum-sim-linalg-cache. Credits as listed in the notebook (quoted as given, not checked upstream):

- Chemistry (npz 2cd1e4fe + 15 loaders): goodpjw2008, maoxin123, kalidenaiarys, dennis6886, atakanaldemir, mizeroluckygall, avazaku. The loaders equal those pinned in goodpjw2008's "Past the One-Norm Kink" notebook (maoxin123 3,220-Toffoli loaders).
- invsqrt (e7528f5d): maoxin123, evgendvorkin, lightningv08.
- dqi (de246c6a): tonylica, LogicLab, konradbhopenottaken, goodpjw2008, lightningv08.
