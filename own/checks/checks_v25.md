# v25 safety checks on dqi ecf0e293 (2026-12-16)

Script: own/checks/v25_checks.sh (with own/dqi/failure_patterns.py, failure_survey.sh, identity_test.py, own/checks/v23_collect.py, dqi_opdiff.py). Fixed salts only ('', draw-01..04) and the salts of earlier draws. Files read-only.

## 1. Replay of known failing inputs on ecf0e293

Per-shot records for the new file's own two failing draws, gated against the official verifier totals (draw-01 value 0 phase 1; draw-04 value 1 phase 0 - both matched):

| source file | failing shots | fail on ecf0e293 |
|---|---|---|
| ours 3fb3bafb | 15 | 15 / 15 |
| swapped 568a1a59 | 3 | 3 / 3 |
| v51 b183c793 | 3 | 3 / 3 |
| apex de246c6a | 5 | 5 / 5 |
| **total (v23 set)** | **26** | **26 / 26** |

The new file's own failing inputs, replayed on the other files:

| input | kind | weight | ecf0e293 | de246c6a (apex) | 3fb3bafb (ours) |
|---|---|---|---|---|---|
| draw-01 batch 260 shot 66 | **phase** | 32 | FAIL | **pass** | **pass** |
| draw-04 batch 268 shot 197 | value | 30 | FAIL | FAIL | FAIL |

So on every input tested, ecf0e293's failure set is a strict superset of apex's: it fails all 26 inputs the other files fail, plus one phase input that apex and ours both pass.

## 2. How the verifier detects phase errors

verify_submission_dqi.py, same shots and seeding as value errors (102,400 shots, batches of 256; base seed from the circuit's own sha256 plus the salt, `_initial_seed`, line 300):

- line 259, when inputs are drawn: `phases[shot] = sum(int(x).bit_count() for x in vals & mbuc[shot, pos]) & 1 == 1` - the expected global phase parity for that shot's error pattern.
- line 381, after simulating: `phase_flipped = sim.read_phase_flipped_across_shots()`.
- line 390: `phase_err = (phase_flipped ^ phases) & ~val_err` - a shot already counted as a value error is excluded, so the two counts are disjoint.
- line 406: `total_errors = value_errors + phase_errors`, and both feed the Clopper-Pearson bound and R equally. A phase error costs the same as a value error.

Phase errors in every draw run on any file:

| file | draws | value errors | phase errors |
|---|---|---|---|
| ecf0e293 (new) | 5 ('', draw-01..04) | 1 | **1** |
| de246c6a (apex) | 5 | 5 | 0 |
| 3fb3bafb (ours) | 15 (survey-01..10, '', draw-01..04) | 15 | 0 |
| 568a1a59 (swapped copy) | 3 (swap-01..03) | 3 | 0 |

ecf0e293 is the only file that has produced a phase error: 1 in 5 draws, against 0 in 23 draws on the other three.

## 3. Op-level diff, de246c6a -> ecf0e293

| quantity | value |
|---|---|
| ops | 132,045,809 -> 132,047,304 (+1,495) |
| common prefix / suffix | 115,936,839 / 8,854,261 ops |
| differing window | a [115,936,839, 123,191,548), b [115,936,839, 123,193,043) |
| hunks (64-gram resync) | 33; 1,471 ops removed, 2,502 added |
| removed opcodes | CX 0x21 1,403; 3-qubit 0x31 68 |
| added opcodes | CX 0x21 2,299; 3-qubit 0x31 49; 1-qubit 0x11 16; HMR 0x50 7; conditional 0xa0 25; 0xc2 106 |

The edits are confined to ops 115.9M-123.2M (5.5% of the file, the start of the quantum section), not to one block: 33 hunks spread over 7.3M ops. The file is 1,495 ops longer but costs 4 fewer mean Toffolis per shot (316,090 vs 316,094) and 19 fewer static (318,905 vs 318,924). The diff covers both changes the notebook describes (Atakan Aldemir's shortened phase checks, plus one swapped commuting CX pair).

## 4. Per-salt failure counts, every file, both units (v = value, p = phase)

| file | draws | failed shots total (phase) | draws with >= 1 failure | per salt |
|---|---|---|---|---|
| ecf0e293 (new) | 5 | 2 (1) | 2 | '' 0v+0p, draw-01 0v+1p, draw-02 0v+0p, draw-03 0v+0p, draw-04 1v+0p |
| de246c6a (apex) | 5 | 5 (0) | 3 | '' 2v, draw-01 0v, draw-02 2v, draw-03 1v, draw-04 0v |
| 3fb3bafb (ours) | 15 | 15 (0) | 12 | '' 1v, draw-01 1v, draw-02 2v, draw-03 2v, draw-04 1v, survey-01..05 1v each, survey-06 0v, survey-07 2v, survey-08 1v, survey-09 0v, survey-10 0v |
| 568a1a59 (swapped copy) | 3 | 3 (0) | 3 | swap-01 1v, swap-02 1v, swap-03 1v |

Earlier wording ("2 of 5", "5 of 5", "18 of 18") meant failed shots over draws; the "18 in 18" also counted the 3 swapped-copy draws with the 15 of 3fb3bafb, which is wrong since they are different files. Corrected: 3fb3bafb 15 failed shots in 15 draws (1.00 per draw), 568a1a59 3 in 3 (1.00), de246c6a 5 in 5 (1.00), ecf0e293 2 in 5 (0.40). The per-draw rates are what section 1's replay makes moot: ecf0e293's failing-input set is a superset of apex's, so its lower count is the draw, not the circuit.
