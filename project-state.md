# Project state: qec-project

Snapshot written on 2026-11-12 by Claude Code, after Phase 7 (first written after
Phase 6 at commit `6dcc28d`). Check it against `git log`; it may be older than the repo.
Purpose: let a fresh session continue without the previous chat.

## 1. Where things stand

- **Project:** AI-built prototype of "QEC: From Basic Codes to Surface-Code Simulation
  and Decoder Comparison", built phase by phase from `PLAN.md` (12 phases, 0 to 11).
- **Done:** Phases 0 to 7. The MVP (0-4) is complete. No milestone is marked INCOMPLETE.
- **Next:** Phase 8 (decoders). Then 9 (target tier), 10, 11 (stretch tier).
- **Schedule:** two days used of about five (plan: Phases 0-7 by end of day 3).
- **Git:** 24 commits on `main` once the Phase 7 docs commit is in, 19 ahead of
  `origin/main`. **Nothing has been pushed.**
- **Health check:** `pytest` gives 399 passed (about 37 s); `python scripts/mutation_check.py`
  ends with "53 of 53 planted bugs were caught".
- **Environment:** Python 3.14.7 in `.venv`; numpy 2.5.4, scipy 1.18.1, matplotlib 3.11.2,
  pytest 9.2.0, stim 1.16.0, pymatching 2.4.0, sinter 1.16.0, nbclient 0.11.0
  (`requirements.txt`); qiskit 2.6.2 optional (`requirements-optional.txt`).

## 2. How to resume

Read, in this order: `PLAN.md` (rules and phase list), this file, the newest section of
`logs/decisions.md`, the last entry of `logs/learning_log.md`. Run `git status` first.

Per-phase routine that has been followed since Phase 1:

1. **Tests first.** Put the verification plan in the test file's docstring, write the
   tests, see them fail, then implement. Derive predictions by hand before running.
2. **Planted bugs.** Add a few to `scripts/mutation_check.py` for each new module and
   run it (`python scripts/mutation_check.py surface.py` runs one file's bugs only).
   A MISSED line means a test gap: add tests, say so in the log.
3. **Experiments.** One script per experiment in `scripts/`, with plan, prediction and
   pass rule in its docstring. Commit the code, run on the clean tree, then commit
   results. Use `qec.experiment.summarise` (Bonferroni pass rule; follow-up only if the
   chance of the observed number of 95% misses is below 1%). Keep every run in the log.
4. **Docs.** `docs/study/phaseN.md` (prerequisites, plain-language idea, worked example,
   3 questions with answers, pitfalls); entry in `logs/learning_log.md` with the real
   pytest output; decisions in `logs/decisions.md` (what, why, alternative); README
   status table and result figure; update this file.
5. **Finish.** Commit on `main`, do not push, stop, and tell Kshitij what to run next.
   Keep chat output short (finite usage limit).

Honesty rules from `PLAN.md` apply to everything: label claims ESTABLISHED / DERIVED /
SIMULATED / HYPOTHESIS / UNVERIFIED; never claim a run that did not happen; every
logical-error result carries distance, rounds, noise model, decoder, shots, failures,
Wilson interval, per-shot or per-round, seed, versions, commit.

## 3. Completed phases

| Phase | Delivered | Key result |
|---|---|---|
| 0 | `gf2.py`, `stats.py` | GF(2) rank/rref/nullspace/solve; Wilson and Clopper-Pearson intervals, exact binomial test |
| 1 | `classical.py`, `provenance.py`, `plotting.py` | repetition and Hamming(7,4) codes; simulated block error rate matches exact formulas (E1.1-E1.3) |
| 2 | `statevector.py`, `pauli.py` | statevector simulator (H, X, Y, Z, S, T, CNOT, measurement); Pauli labels with products and commutation |
| 3 | `noise.py`, `experiment.py`, `docs/noise_models.md` | bit-flip, phase-flip, depolarizing channels; samplers found calibrated (E3.1, E3.2) |
| 4 | `codes.py`, `notebooks/demo_mvp.ipynb` | 3-qubit code follows 3p² - 2p³; Shor code corrects all single-qubit errors (E4.1, E4.2) |
| 5 | `stabilizer.py`, `codes.steane_code` | check matrices, logical operators, distance via GF(2); Steane [[7,1,3]]; first Stim cross-checks (E5.1) |
| 6 | `clifford.py`, `stim_tools.py`, `tableau.py` | Stim agrees with our simulators on 300 random circuits; Stim-sampled codes match exact formulas to p = 0.001 (E6.1, E6.2); own tableau simulator |
| 7 | `surface.py` | rotated surface code: own layout matches Stim's circuits; 2d² - 1 qubits and r(d² - 1) detectors confirmed for d = 3, 5, 7; no events without noise; detector firing rates match predictions (E7.1) |

Exact reference numbers (code-capacity noise, minimum-weight lookup decoder; DERIVED):

| Code | Failing error patterns by weight | Beats a bare qubit below |
|---|---|---|
| 3-qubit, bit-flip noise | formula 3p² - 2p³ | p = 0.5 |
| 3-qubit, depolarizing | 0, 6, 18, 24 | never |
| Shor [[9,1,3]], depolarizing | 0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783 | p = 0.1049 |
| Steane [[7,1,3]], depolarizing | 0, 0, 147, 693, 2226, 3822, 3675, 1725 | p = 0.0811 |

Logical error rate = sum over w of N_w (p/3)^w (1-p)^(n-w).

Surface-code memory experiment, distance d, r rounds (DERIVED, confirmed on Stim):
d² data qubits, d² - 1 measure qubits, r(d² - 1) + d² measurements, r(d² - 1)
detectors ((d² - 1)/2 in time slice 0 and in slice r, d² - 1 in each slice between).

## 4. Architecture

`src/qec/` (about 2,400 lines), in dependency order:

| Module | Role |
|---|---|
| `gf2` | linear algebra over GF(2) on `uint8` arrays |
| `stats` | binomial pmf/cdf/tail, Wald/Wilson/Clopper-Pearson, exact two-sided test |
| `classical` | `LinearCode` from a parity-check matrix, lookup decoder, bit-flip Monte Carlo |
| `statevector` | gates as read-only matrices, `apply_gate` by tensor contraction, measurement |
| `pauli` | labels like `"XIZ"`: product, commutation, expectation, `label_to_xz`, `measure_pauli` |
| `noise` | Pauli channels as dicts, exact action on density matrices, `sample_codes` |
| `stabilizer` | check matrix `[x|z]`, commutation, independence, logical operators, distance, CSS |
| `codes` | `StabilizerCode` (encode, measure syndrome, lookup decoder, exact rate, Monte Carlo); 3-qubit, Shor, Steane |
| `clifford` | circuits as `(name, targets)` lists with `"M"`; exact measurement-record distribution |
| `stim_tools` | translation to Stim; memory circuit with a reference qubit; Stim sampling + our decoder |
| `tableau` | our own stabilizer simulator (signed stabilizers); for understanding only |
| `surface` | `rotated_layout(d)` (data, x_checks, z_checks by coordinate), `parity_matrices`, `logical_labels`, `memory_circuit(d, rounds, basis, p, **noise)` wrapping Stim's generator, `circuit_counts`, `checks_from_circuit`, `detector_table`, `sample_detectors`, `count_detection_events`, `noise_locations`, `with_fault`, `run_once`, `detection_probabilities` |
| `experiment`, `provenance`, `plotting` | run summary and results files; run metadata; figure style |

Conventions that everything relies on:

- **Qubit order:** qubit 0 is the leftmost bit; `|10>` is index 2. Qiskit and Stim's
  default are the other way round; use `state_vector(endian="big")` with Stim.
- **Pauli errors as codes:** 0 = I, 1 = X, 2 = Y, 3 = Z; `noise.has_x` / `has_z` give the parts.
- **depolarizing(p):** X, Y, Z with probability p/3 each (Stim's `DEPOLARIZE1` convention).
- **Syndrome bit:** 1 means the stabilizer gave -1. Table index: first stabilizer = most significant bit.
- **Circuits:** list of `(name, targets)`; names H, S, X, Y, Z, CNOT (control first), M.
- **Check matrices drop signs.** `tableau` and Stim keep them.
- **Surface code (Stim's conventions):** data qubits at odd (x, y), measure qubits at
  even (x, y), y grows downwards. X-type side checks on top and bottom, Z-type on the
  left and right. Logical Z = Z on the top row (the observable of the Z-basis
  experiment), logical X = X on the left column. Our data-qubit order is row by row;
  Stim's qubit number is x + (2d + 1)(y // 2), with gaps (`num_qubits` = 26 for d = 3).
  A detector has coordinates (x, y, t): its measure qubit and a time slice 0 .. r.
- **Seeds:** `numpy.random.default_rng([seed, phase, ...])` per point; base seed 20261111
  (Phases 1-5) or 20261112 (Phases 6-7). Stim seeds: seed·1000 + ... (Phase 6),
  seed·100000 + 70000 + point (Phase 7).
- **Figure colours follow the series:** blue = 3-qubit/bit-flip, orange = 3-qubit/depolarizing,
  aqua = Shor, yellow = Steane (`plotting.SERIES` in order). In Phase 7 figures: blue =
  X-type check, orange = Z-type check (layout); the five noise arms take the first
  five colours (E7.1). Every result figure has a "simulation minus prediction" panel.

## 5. Key decisions (full list in `logs/decisions.md`)

- **D1.1** Code is committed before an experiment runs, so each result records a real,
  clean commit. Phases with results therefore have 2-3 commits, not one.
- **D1.5 / D3.6** Pass rule = exact binomial test with Bonferroni correction, fixed in
  advance; follow-up trigger fixed in code.
- **D3.4 / D4.5** Two simulation methods, always labelled: "simulation" (every shot on
  the statevector simulator) and "fast" (sampled error + algebraic failure rule).
- **D4.3** The decoder minimises Pauli weight over X, Y, Z together (full lookup table
  over 4^n patterns; usable up to about n = 9).
- **D4.6** Predictions are written into experiment scripts as numbers, not read from
  the library at run time. (Exception D7.7: no formula exists for gate noise.)
- **D6.3** With Stim, logical errors are detected through an entangled reference qubit.
- **D2.8 / D6.8** Planted-bug check after every phase; it has found one real test gap.
- **D3.11** Compare tiny numbers with `pytest.approx(..., abs=0)`.
- **D7.1** The surface-code layout is our own code, compared with Stim's circuit.
- **D7.3** A single error is put into a Stim circuit as `X_ERROR(1)` (or Y, Z) at one of
  Stim's noise positions; a plain Pauli gate fires no detector.
- **D7.6** In sampled detector tests, one detector per sample, so points are independent.

## 6. Experiments on record (`logs/experiment_log.md`, `results/`, `figures/`)

| ID | What | Outcome |
|---|---|---|
| E1.1-E1.3 | classical codes vs exact formulas, plus replication and rechecks | PASS; early excess of borderline misses attributed to chance |
| E3.1 | sampled channel flip rates | PASS |
| E3.2 | calibration of three samplers, 6,000 repeats | CALIBRATED |
| E4.1, E4.2 | 3-qubit and Shor logical error rates; recheck of one point | PASS |
| E5.1 | Steane logical error rate | PASS |
| E6.1 | three codes sampled by Stim, 4.05e8 shots | PASS |
| E6.2 | Stim vs NumPy simulator on 300 random Clifford circuits | PASS, zero exact mismatches |
| E7.1 | surface-code detector firing rates, 5 noise settings, d = 3 and 5, 5.8e7 shots | PASS (detection events only, no decoder) |

## 7. Pending work

**Phase 8: decoders.** Lookup table (d = 3, code capacity) against PyMatching MWPM, same
samples and shots; optional union-find checked on all errors of weight up to (d-1)/2.
- Watch out: MWPM decodes X and Z separately; our lookup table does not. They agree
  only "where both apply" (for example pure bit-flip noise). A lookup decoder that
  treats X and Z separately does not exist yet and would make the comparison fair.
- The d = 3 code as a `StabilizerCode`: stabilizers from
  `stabilizer.css_stabilizers(*surface.parity_matrices(surface.rotated_layout(3)))`,
  logicals from `surface.logical_labels`. The constructor also wants an encoding
  circuit; none exists for the surface code yet (an empty list is enough for the
  algebraic methods: table, `failures`, `exact_logical_error_rate`; not for `encode`).
- Code-capacity noise through Stim's circuit: `surface.memory_circuit(3, 1,
  before_round_data_depolarization=p)` (DERIVED: one data error, perfect checks).
  The Z-basis circuit with one round has detectors for the Z-type checks only, so it
  sees X and Y errors; the X-basis circuit sees Z and Y.
- Recalled API, not yet exercised: `circuit.detector_error_model(decompose_errors=True)`
  and `pymatching.Matching.from_detector_error_model(...)`, `matching.decode_batch(...)`.
  The undecomposed model was used once, in a Phase 7 test.

**Phase 9: thresholds.** Sinter sweep over d and p, rounds = d, circuit-level
depolarizing noise (`surface.memory_circuit(d, d, p=p)`), MWPM. Honesty rule 6: at
least d = 3, 5, 7, about 1000 failures per point near the crossing, crossing from a
documented fit with bootstrap uncertainty, per-shot vs per-round stated. Long runs go
in the background with checkpoints. Compare with Kshitij's recollection of about 1%
(UNVERIFIED).

**Phase 10: one original question.** Write `docs/experiment_plan.md` before running
anything (hypothesis, baseline, variables, noise model, decoder, metric, uncertainty
plan). Candidate: decoder comparison under a changed noise model. No novelty claims.

**Phase 11: write-up.** `REPORT.md`, final README, reproduce-everything script, demo
notebook covering all phases, limitations list.

## 8. Open items and known weaknesses

- **References recalled from memory, to be verified by Kshitij:** Wilson 1927;
  Clopper and Pearson 1934; Brown, Cai, DasGupta 2001; Dennis et al.
  arXiv:quant-ph/0110143; Fowler et al. arXiv:1208.0928; Gidney (Stim)
  arXiv:2103.02202; Aaronson and Gottesman arXiv:quant-ph/0406196.
- **UNVERIFIED numbers:** the threshold figures in `docs/noise_models.md` (about 10%,
  3%, 0.5-1%).
- **Hand-derived only:** a decoder treating X and Z separately would fail on 144
  weight-2 errors of the Shor code (ours: 117) and on 147 of the Steane code (same as ours).
- **Phases 0-6 are code-capacity noise** with perfect syndrome measurement. Phase 7
  introduced circuit-level noise but measured detection events only: there is no
  decoder for the surface code and no surface-code logical error rate yet.
- **Surface-code distance:** searched by our code for d = 3 (all Pauli strings) and
  d = 5 (X-only and Z-only strings). For d = 7 only Stim's `shortest_graphlike_error`
  (single errors firing at most two detectors).
- **Why the CNOT order protects the distance** is recalled, not derived or tested.
- **`surface.detection_probabilities`** uses Stim to follow each single error; its
  check against Stim's error analysis compares two parts of Stim.
- **Single-error tests and E7.1 use the Z-basis circuit**; the X basis has counts,
  zero-event and error-analysis tests only.
- **X-type squares fire more often than Z-type ones** under gate noise; only partly
  explained (HYPOTHESIS: the two extra H gates).
- **Stim runs in Phase 6 use our lookup table**, so E6.1 is not an independent test of the decoder.
- **Untested code:** the plotting parts of the experiment scripts and
  `scripts/phase7_layout_figure.py` (figures were checked by eye).
- **Demo notebook** covers Phases 0-4 only. It was generated once by a throwaway
  script that is not in the repo; edit it by hand. `tests/test_notebook.py` re-runs it.
- **No `CLAUDE.md` exists.** Kshitij's usual "teach first / hints only" rule is
  overridden by `PLAN.md` for this build.
- **`PLAN.md` contains Kshitij's first name** and "first-year CS student"; remove
  before pushing if that is unwanted.
- **`scratch/` (gitignored)** holds `qec_chat_2026-11-11.pdf`, a PDF of the chat up to
  Phase 5. The script that made it lived in a temporary folder.

## 9. Practical gotchas met so far

- Downloads from files.pythonhosted.org failed twice before succeeding; retry `pip install`.
- In inline Python run from the shell, write newlines as `"\n"` (or `chr(10)`), never
  `"\\n"`: that slip once put literal backslash-n into the README and a log.
- NumPy `uint8` subtraction wraps around, and `1050 * uint8_array` raises
  OverflowError; cast to a signed type first.
- `binomial_tail` / `binomial_cdf` are accurate for tiny tails only since Phase 3.
- Random tests can miss rarely used code paths; the planted-bug check is the safeguard.
- Seeing a few-percent "unusual" statistic in a run is normal when many statistics are
  looked at. The samplers are calibrated (E3.2); follow the pre-set rules.
- Stim's detector sampler reports events relative to the circuit as written. A Pauli
  gate added to the circuit is not an error; use `X_ERROR(1)`.
- `circuit.num_qubits` counts index slots, not qubits in use.
- Sampling 2e6 shots of a distance-5 circuit as one boolean array needs over 100 MB;
  `surface.count_detection_events` samples in batches.
- Matplotlib: the constrained-layout `rect` is (left, bottom, width, height), and an
  "outside" figure legend ignores it; place such a legend with `bbox_to_anchor`.
