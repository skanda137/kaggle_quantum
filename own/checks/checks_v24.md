# v24: the new public 33.63898 set, and the dqi ancilla profile (2026-12-16)

Scripts: own/checks/dqi_anc_profile.py (new). Files read-only from ~/qcc/dl/kink_20261216/unz/.

## 1. The 33.63898 set (Kaggle notebook "VQCC | Beyond the One-Norm Kink", version 24)

Zip sha256 c66b92db3b7675c01110b1dd6dd6a5b8fdad7a30509f710446fc1e71c730ead6, 200,815,637 bytes, 18 members. All 17 kmb files reload byte-identical. Staged as ~/qcc/build/kink_20261216/submission.zip and C:\Users\HP\kaggle_submit\submission.zip.

| member | this set | our 33.63550 set |
|---|---|---|
| invsqrt | eea0b104 (new) | e7528f5d |
| dqi | ecf0e293 (new) | de246c6a |
| 15 loaders | same 15 (5bca5b7a ...) | same |
| weights npz | f5b8a777 (new) | 2cd1e4fe |

Official verifiers, 5 fixed salts ('', draw-01..04):

| task | result | this set | our set |
|---|---|---|---|
| chemistry | PASS, identical on all 5 salts | T 12,862, Q 405, lambda_eff 46.862220906, cost 244,110,463.54, errors 19.99999996 mHa both | cost 244,110,468.36 |
| invsqrt | PASS on all 5 | Q 36, T-eq 1,669.278, cost 60,094.00-60,094.05 | 60,112.00 |
| dqi | PASS on all 5 | Q 900, Toffolis 316,089.7-316,092.7, max 318,905 | 316,094-316,099, max 318,924 |

GM by formula (official reference costs): 0 failures 33.63900 (ours 33.63553), 1 failure 33.58766, 2 failures 33.54421. Notebook's public LB 33.63898; the notebook states its version 24 differs from version 23 (33.63890) only by one swapped pair of commuting CX gates in the dqi, i.e. the last 0.00008 is the draw, not the circuit.

dqi failed shots per fixed salt (value + phase): this set 0, 1, 0, 0, 1 = 2 in 5 draws; our de246c6a 2, 0, 2, 1, 0 = 5 in 5; our 3fb3bafb 1, 1, 2, 2, 1 = 7 in 5 (18 in 18 draws over all surveys). The notebook credits the change to Atakan Aldemir's V23 phase-check shortening (static Toffolis 318,924 -> 318,905).

## 2. dqi ancilla profile (file ecf0e293, 132,047,304 ops, 900 qubits)

Registers: 4,165 (S0-S69 and E0-E4094 only). Each stores 12 u32 indices; S entries carry bit 0x80000000. The 840 S qubits are named; the other 60 are in no register (so they are not five named 12-qubit registers). Indices: 1, 2, 5, 7, 9, 15, 26, 30, 40, 44, 48, 54, 63, 67, 69, 72, 78, 81, 83, 85, 97, 98, 103, 112, 115, 121, 123, 128, 131, 146, 151, 156, 162, 163, 168, 179, 188, 189, 190, 210, 215, 217, 219, 232, 243, 255, 261, 276, 277, 280, 287, 291, 307, 328, 347, 359, 379, 385, 429, 837.

| quantity | value |
|---|---|
| first op touching any ancilla | 82,255,946 (62.3% through the file) |
| all 60 live from | 82,300,410 |
| last ancilla released | 132,044,115 |
| peak simultaneous live ancillas | 60 |
| ops with fewer than 60 live | 122,486 of 132,047,304 (0.09%), 119 windows |
| ops with fewer than 48 live | 90,024 (0.07%) |
| ops with fewer than 36 live | 72,026 (0.05%) |
| ops touching ancillas | 10,173,635 |
| 3-qubit ops touching ancillas | 189,702 of 318,905 total (S qubits 767,013 incidences) |

Per-ancilla first/last op and idle gaps: every ancilla's first touch is in 82,255,946-82,300,410 and every last touch is in 131,969,281-132,044,115. Max idle gap per qubit 1.20M-6.35M ops, 1-9 gaps over 1M ops each; the gaps are not aligned across qubits, so they do not open a window with fewer live.

Item 4 as asked (3-qubit ops touching the qubit, below 700 x 12 = 8,400): 50 of the 60 ancillas are below it, from 509 (qubit 347) to 7,896 (qubit 1). This counts static 3-qubit ops incident on the qubit, which is not the mean per-shot Toffoli cost of removing it, so the comparison does not license a conclusion either way.

## 3. Same profile on the apex dqi de246c6a (the file the brief named)

Identical structure: 900 qubits, 840 named by S0-S69, the same 60 unnamed ancilla indices, peak 60 live, ops with fewer than 60 live 122,486 of 132,045,809 (0.09%), fewer than 48 90,024 (0.07%), fewer than 36 72,026 (0.05%). Total 3-qubit ops 318,924 (S-qubit incidences 767,032). The ancilla layout is the same in both files, so section 2's conclusion holds for the apex dqi as well.
