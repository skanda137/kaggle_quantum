# v44-laptop checks — preflight, 721ada19 members, chemistry J sweep, 2026-12-27

Machine: the laptop (C:\Users\Skanda, WSL distro `Ubuntu`), not the HP machine. Scripts: `v44_unpack.sh`, `v44_refcheck.sh`, `v44_extract.{py,sh}`, `v44_ccrun.py`, `v44_sweep.sh`, `v44_table.py`; `own/sandbox/run_isolated_v44.sh` + `test_sandbox_v44.sh`. Outputs (WSL): `~/qcc/dl/s8_20261227/` (download.zip, unz/, v/), `~/qcc/dl/opensalt_20261227/` (notebook copy, extracted src/), `~/qcc/runs/v44/` (sample_chem.json, ro/, sb/J5..J10.json + .err, sweep logs). Tags: **[measured]** = from a run on disk; **[derived]** = computed from measured numbers.

Source: `Downloads\opensalt-vqcc.ipynb`, sha256 9698ab2930cf078dd08e83aa6fdaa46bd65761880cb7f0c8e077455d369616a5 (OpenSalt VQCC; Apache-2.0; credits Syed Asad Ali and OpenSalt contributors). Read as JSON only; its code ran only inside the v44 sandbox. Nothing from it is shipped.

## 0. Preflight [measured]

| item | value |
|---|---|
| RAM / swap (Windows) | 15.7 GB / pagefile 6.5 GB |
| WSL (`Ubuntu`, WSL2) | 12 GB memory, 4 GB swap (`.wslconfig`), 16 CPUs |
| Python | uv CPython 3.13.18 (Linux); venv `~/qcc/.venv` with numpy 2.5.5, scipy 1.18.1 |
| kickmix | imports, `__version__` 0.1 |
| competition data | `C:\Users\Skanda\qcc\competition`, copied to `~/qcc/data/competition` (sample dqi.kmb left out) |

Pinned verifier files (pins from `results.md` first-seen table and checks_v38/v40):

| file | sha256 | pin |
|---|---|---|
| kickmix/kickmix.so | c66b3216c4029e0cdfd09054306aa0feadf53ab2f50c1164e37f752874e5005e | match |
| verifiers/dqi/verify_submission_dqi.py | f14274bc0943fb9769ddb01131be6063191a15009fe1caf1d4bdd9fd25194e65 | match |
| verifiers/invsqrt/verify_submission_invsqrt.py | ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a | match |
| verifiers/dfthcsos/verify.py | 0775be7a528922367caebe9e4d051d6199811f1aefeaa4b793eaaa4621b8ec9d | match (0775be7a…) |
| dfthcsos/scoreinfra/circuits.py | fc027b52fdcebe14404f403a089122485d097ed65d03e6d989623d620b1ab68c | never pinned |
| dfthcsos/scoreinfra/costs_prepare.py | 7f1e190c42fc5325f3e6689fbbef51f95b0cb12f1c828cda92b6c088e72206da | never pinned |
| dfthcsos/scoreinfra/dfthc_math.py | ae82898d47a7a86b96378fb906e0f8a9f46003065cf19c7c09952a123b5b5af8 | never pinned |
| dfthcsos/scoreinfra/reference.py | a2d5a63191d655729e29f0fde1e85fe4630bf896a91a63bb894d8d7daf71ed39 | never pinned |
| dfthcsos/FeMoCo76o113e.fcidump | e5a48af746fd075026dec9e8f5df2d363802a121e8c53af9a0b984bde695e1bd | never pinned |
| dfthcsos/FeMoCo76o113e.fixed_shifts.npz | 7b7facf63fe35a9d9d3d00787ffdb700c863fa845fe4724d7f7c54778151cd87 | never pinned |

Functional check of the unpinned chemistry files: official chemistry verifier on the competition sample submission gives **3,355,599,588.3155365** (PASS, T 93,237, Q 730) against the reference 3,355,599,588.3155375 used since v37: equal to 3e-16 relative (about 2 ulp; numpy/scipy build difference). Treated as confirmed.

Sandbox: the November `C:\Users\Skanda\qcc\own\sandbox\run_isolated.sh` (sha256 3b7149c8c34e5ed83fd9bf16399c6f8e3d8399ba226c1d3a0743b189479c94b8; `unshare -rnm`) blocks network, hides /mnt/c and makes /home read-only, but leaves /var/tmp, /dev/shm, /run (the WSL interop socket, which can start Windows programs) and the rest of / writable where the user can write. The repo's `own/sandbox/run_isolated.sh` is the older `unshare -rn` only version. Replaced for v44 by **`own/sandbox/run_isolated_v44.sh`** (bwrap; sha256 8bf45ea39d348b1fff4210a189cef69d641463f58a9e311320902e1ce5439181): all namespaces unshared, / read-only, /mnt and /run hidden, fresh /dev and /proc, tmpfs /tmp, /var/tmp, /dev/shm, empty env; only SB (as /tmp/sb) writable, one read-only input dir as /tmp/ro. Tests (`test_sandbox_v44.sh`) [measured]: TCP and DNS blocked (only `lo`), writes to /home, /etc, /usr, /tmp/ro refused, /var/tmp and /dev/shm writes stay in the sandbox's tmpfs (nothing appears outside), /mnt and /run empty, a copied `whoami.exe` fails inside (works outside), SB writable.

## 1. Members of 721ada19 (DQI adoption skipped: the known-failing list and 8cc4841a are on the HP machine) [measured]

`Downloads\submission.zip`, 93,562,326 B, sha256 721ada19c7625233ec828db64624c1fc51f0a82f33daa43d344fb87c876eca79.

| member | bytes | sha256 | vs current best aeb4a965 (v41) |
|---|---|---|---|
| invsqrt.kmb | 296,736 | 064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb | same |
| dqi.kmb | 1,004,817,395 | f05f4d5712275940c3d210d0dff3dfe93e18373d0a529f101f973cc1debdf1bd | new (was f49a1192) |
| dfthcsos/submission.npz | 1,101,929 | c51abff3caf0990fb15321a042ac9dd2abde6b84297b7da042033d7dbe216272 | differs (was 0fd9ad9c; c51abff3 is the 33.83-set npz) |
| angle_k_0 | 435,633 | 8270fee2e5fa5a59851a0a5dc0248e5bc67c4c50c97ae4a19ea063cb226d9691 | |
| angle_k_1 | 440,799 | 7a58751fb1a9ff727a771377716a4062b98d84add174676e6b8e6cbd5c39e48c | |
| angle_k_2 | 338,560 | 2273bfebe81d52c20016b2a86d12456c8bdd941c540e0b24b769fdbc090eaef6 | |
| angle_k_3 | 330,913 | 6621eac21cddfff6b4e86e788a9e8feef1c59b2760df5e3a7b14a4f5aa3f10c1 | |
| angle_k_4 | 334,041 | 15a2330bf1c0cc04a708c3f01c909ff63eb5841fed7e73b83d59163052b155a2 | |
| angle_k_5 | 460,897 | f896c00de0edacae474de61a318a09ef4a9b4e009f1012088609ecb1d391c329 | |
| angle_k_6 | 341,278 | 29bf1b51036385e7d99ed81113912c29630f2aff7c8afeefec4fdf1a93f5ed9a | |
| angle_k_7 | 431,809 | 947eb7e75d72cfc3b5e36f981e00e4b1515eeed90351faf8e67d86c0bd2ce314 | |
| angle_k_8 | 338,912 | 7d534d5933291ba6d32cc2972b9f50f45d8b6b590f6ee0498781b9879812a03b | |
| angle_k_9 | 330,782 | 9d40a82c915fffaefa8ea27ec80958451f560897d5f9a389d5da268add4ce176 | |
| angle_k_10 | 327,237 | 4ad6d88632e14af9146c3e895b52f54646a4b89c02567b4a5e1e26dd4ca0e4a2 | |
| angle_k_11 | 460,957 | afe2d900f55bf0e259653df9a1656d41f1ff866ec8ba5941c946de044da224af | |
| angle_k_12 | 341,666 | 21c479b4f8dbd4cd1fac4c8bc67b1b600207e06eefe6947eef06b76bd1b7445e | |
| angle_k_13 | 326,757 | 88502ccdbb2195003a6440a5f906e8293270a0875954212d7469362086060e15 | |
| angle_k_14 | 326,605 | 0c795ad2435783b5279f2bbc912b6a6b58358a8067d9738f11fed8b6ad8866c4 | |

The loader shas were not compared member by member with aeb4a965 (its per-member shas are on the HP machine; checks_v41 lists only 8-hex prefixes, none of which match these). Nine of these 15 loaders equal the 33.62344 set's (`pins_33_62344.json`): k3, k4, k6, k8, k9, k10, k12, k13, k14.

## 2. Chemistry

**Baseline**, official verifier on the unchanged saved files, salt '' [measured]: PASS, cost **243,995,920.0541506**, T 12,856, Q 405, 3,217 loader Toffolis per pass, λ_eff 46.86209255305696, error_1 0.01999999998899, error_2 0.01999999998995. This is 0.24 below the brief's 243,995,920.30 (aeb4a965 / npz 0fd9ad9c): a different npz with the same loader count. The GM base below is 33.95328 at this cost.

**Control, J = 5** (compiler `compile`, budget 20 s/loader, 6 workers, inside the sandbox) [measured]. Per loader: the input file, the compiler's exact-span improvement of it, and the compiler's two own constructions ("tensor" and "ours").

| k | input | improved | tensor | ours | chosen |
|---|---|---|---|---|---|
| 0 | 243 | none found | 320 | 724 | input |
| 1 | 238 | none | 315 | 666 | input |
| 2 | 205 | none | 275 | 666 | input |
| 3 | 200 | none | 275 | 665 | input |
| 4 | 205 | none | 275 | 666 | input |
| 5 | 239 | none | 315 | 666 | input |
| 6 | 205 | none | 275 | 666 | input |
| 7 | 238 | none | 315 | 666 | input |
| 8 | 205 | none | 275 | 666 | input |
| 9 | 199 | none | 275 | 666 | input |
| 10 | 199 | none | 275 | 666 | input |
| 11 | 238 | none | 315 | 666 | input |
| 12 | 205 | none | 275 | 666 | input |
| 13 | 199 | none | 275 | 666 | input |
| 14 | 199 | none | 275 | 666 | input |
| **sum (per pass)** | **3,217** | — | **4,330** | **10,047** | 3,217 |

The compiler's best construction (tensor) is +70 to +77 Toffolis per loader over the public loaders (+35%) [derived]. In-sandbox verifier on the J=5 output: 243,995,920.0541506 on '' and 'x1' (input loaders, unchanged).

**Sweep, J = 6..10** [measured; costs from the official verifier as called by the compiler inside the sandbox, on the files it wrote]. Only the compiler's own loaders exist at J ≠ 5. The tensor construction raised "qubit cap exceeded" on every loader for J ≥ 6: the official verifier caps every ANGLE_k circuit at 128 qubits (`verify.py:73`, `QUBIT_CAP = 128` at `:134`), leaving 128 − 11 − 7J ancillas (75 at J6, 47 at J10). At J10 "ours" also failed ("no LOW/HIGH split fits the ancilla budget").

| J | loaders | Q | per-pass Toffolis | target 34.00 | break-even | chem cost | GM | ΔGM vs 33.95328 |
|---|---|---|---|---|---|---|---|---|
| 5 | 15 | 405 | 3,217 (input) | — | — | 243,995,920 | 33.95328 | 0 |
| 6 | 13 | 412 | 16,503 (ours, 1,268–1,270 each) | 3,082 | 3,108 | 761,243,577 | 23.23636 | −10.717 |
| 7 | 11 | 419 | 13,970 (ours, 1,270 each) | 2,977 | 3,002 | 674,705,319 | 24.19011 | −9.763 |
| 8 | 10 | 426 | 12,700 (ours, 1,270 each) | 2,875 | 2,900 | 635,270,587 | 24.68064 | −9.273 |
| 9 | 9 | 433 | 11,430 (ours, 1,270 each) | 2,777 | 2,801 | 594,169,439 | 25.23708 | −8.716 |
| 10 | 8 | 440 | none (all 8 failed to compile) | 2,681 | 2,706 | — | — | — |

All J6–J9 outputs PASS the in-sandbox verifier with λ_eff 46.86209255305696 unchanged (same words) and Q = 83 + 7J + 287 as predicted [measured].

**Mixed grouping:** the CLI regroups uniformly (loader k loads angles Jk..Jk+J−1) and zero-pads the last loader; with 75 angles that already makes the last loader smaller (J8: 3 real + 5 padding). No other grouping is offered.

**Why no J can win with this compiler** [derived]: even the tensor construction, where it fits (J = 5), costs 55–64 Toffolis per angle; at J8 that is ≈440–510 per loader against the 287 target, before the ancilla loss. At J ≥ 6 it does not fit the 128-qubit cap at all, and the fallback costs ≈1,270 per loader (≈4.4× the J8 target).

**Step 2d not triggered** (no J at or below break-even). Nothing built or staged in `C:\Users\Skanda\kaggle_finals\`. GM +0.000 from our side. Step 3 (`chem_codesign`, needs torch) not run: the brief says to stop after step 2.

## Git note

The commit before v44, `b2b79d4` ("new files", made on 2026-12-27 by the user, not pushed), adds `qcc.zip` (2,854,952,396 B, sha256 88205547…) and the `qcc/` competition data and sample submissions to git, against rules B.4.b and CONSTRAINTS.md. Left untouched; it must not be pushed.
