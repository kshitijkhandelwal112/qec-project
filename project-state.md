# Project state: qec-project

Snapshot written on 2026-11-13 by Claude Code, after Phase 11 (first written after
Phase 6 at commit `6dcc28d`). Check it against `git log`; it may be older than the repo.
Purpose: let a fresh session continue without the previous chat.

## 1. Where things stand

- **Project:** AI-built prototype of "QEC: From Basic Codes to Surface-Code Simulation
  and Decoder Comparison", built phase by phase from `PLAN.md` (12 phases, 0 to 11).
- **Done:** Phases 0 to 11, so every phase of `PLAN.md`. The MVP (0-4), the target tier
  (5-9) and the stretch tier (10-11) are complete. No milestone is marked INCOMPLETE. Phase 9 ended **without a
  threshold value**: the crossings still move with the distance (section 3), and the
  rule fixed before the run forbids calling any of them a threshold estimate. Phase 10
  asked one question (correlated matching against plain MWPM on the same shots) and
  answered it: better from distance 5 on, worse at distance 3 and small p (section 3).
- **Next:** nothing is planned: `PLAN.md` ends with Phase 11. Section 7 lists open questions that would
  each need their own plan. Start with `REPORT.md` (the whole project in one document).
- **Schedule:** three days used of about five (plan: Phases 10-11 on day 5).
- **Git:** 53 commits on `main` once the Phase 11 docs commit is in, 48 ahead of
  `origin/main`. **Nothing has been pushed.**
- **Health check:** `pytest` gives 716 passed (about 65 s); `python scripts/mutation_check.py`
  ends with "140 of 140 planted bugs were caught" (about 6 to 9 minutes of computing; run it
  under `caffeinate -i`, or the Mac may sleep). `python scripts/build_report.py --check` says whether
  `REPORT.md` is up to date; `python scripts/reproduce_all.py` is the quick reproduction (about 15 minutes).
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
   Smoke-test a script with `--shots-scale 0.01 --seed 1` and output outside the repo:
   with the default seed the smoke run previews the first shots of the real sample.
   Do not edit `src/` or `scripts/` while an experiment runs (D9.12). Long runs: in the
   background under `caffeinate -i`, with checkpoint files and `--resume`.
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
| 8 | `decoders.py`, `surface.stabilizer_code` | lookup, MWPM (PyMatching) and own union-find at code capacity; MWPM equals the minimum-weight lookup on every syndrome (d = 3, 5) and every sampled shot; exact failure counts; Stim's route to MWPM checked (E8.1, E8.2) |
| 9 | `threshold.py`, fault-set bounds in `decoders.py`, `stats.two_sample_p_value` | circuit-level noise, rounds = d, MWPM, d = 3 to 11: pipeline agrees with exact bounds at d = 3 (E9.1); neighbouring distances cross at p = 0.0062 to 0.0078 per shot and 0.0123 to 0.0103 per round (Z basis), still moving with d; scaling fit rejected (chi-square/dof 86); no threshold estimate claimed (E9.3); bootstrap intervals calibrated on synthetic data (E9.4) |

Exact reference numbers (code-capacity noise, minimum-weight lookup decoder; DERIVED):

| Code | Failing error patterns by weight | Beats a bare qubit below |
|---|---|---|
| 3-qubit, bit-flip noise | formula 3p² - 2p³ | p = 0.5 |
| 3-qubit, depolarizing | 0, 6, 18, 24 | never |
| Shor [[9,1,3]], depolarizing | 0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783 | p = 0.1049 |
| Steane [[7,1,3]], depolarizing | 0, 0, 147, 693, 2226, 3822, 3675, 1725 | p = 0.0811 |

| Surface d = 3, depolarizing, full lookup | 0, 0, 132, 1592, 7692, 23424, 46716, 58104, 43380, 15568 | p = 0.0899 |
| Surface d = 3, depolarizing, X and Z decoded apart (lookup = MWPM) | 0, 0, 144, 1576, 7704, 23424, 46656, 58152, 43416, 15536 | p = 0.0828 |

Logical error rate = sum over w of N_w (p/3)^w (1-p)^(n-w).

One kind of error (bit-flip noise p; rate = sum of N_w p^w (1-p)^(n-w)), minimum-weight
decoding (lookup = MWPM): surface d = 3: N = 0, 0, 18, 56, 57, 69, 28, 18, 9, 1
(break-even p = 0.0753); surface d = 5: N_3 = 292, N_4 = 4333 (0.0826; full list in
`tests/test_decoders.py`). Our union-find: d = 3 N_2 = 21 (X errors) or 18 (Z);
d = 5 N_3 = 473 (X) or 452 (Z).

Surface-code memory experiment, distance d, r rounds (DERIVED, confirmed on Stim):
d² data qubits, d² - 1 measure qubits, r(d² - 1) + d² measurements, r(d² - 1)
detectors ((d² - 1)/2 in time slice 0 and in slice r, d² - 1 in each slice between).

Phase 9, circuit-level noise (all four Stim settings = p), rounds = d, MWPM from Stim's
error list. DERIVED, distance 3, 3 rounds: 219 faults (Z basis; 221 in X), no single
fault fails, 3,483 of 23,871 pairs fail (X: 3,870 of 24,310); failure probability at
p = 0.0002 between 3.1470e-5 and 3.1521e-5 (Z), at 0.001 between 7.63e-4 and 7.92e-4.
SIMULATED (E9.3, Sinter sample, 1,000,000 shots per point, 95% bootstrap intervals,
statistical only): p at which neighbouring distances cross:

| Pair | Z, per shot | Z, per round | X, per shot | X, per round |
|---|---|---|---|---|
| 3, 5 | 0.00624 | 0.01228 | 0.00613 | 0.01152 |
| 5, 7 | 0.00740 | 0.01168 | 0.00677 | 0.01068 |
| 7, 9 | 0.00759 | 0.01089 | 0.00700 | 0.00983 |
| 9, 11 | 0.00777 | 0.01029 | 0.00705 | 0.00932 |

Each interval is about ±0.00005. HYPOTHESIS only: a common limit, if there is one, lies
between the last per-shot and per-round values. Failure rates per shot at p = 0.001
(Z, 1e7 shots): 7.7e-4, 1.3e-4, 1.7e-5, 2.4e-6, 3.0e-7 for d = 3 to 11.

**Phase 10 (one question of our own).** Plan first: `docs/experiment_plan.md` (commit
`ee28ed2`, before any code; amendment 1 before E10.1, amendment 2 is a record written
afterwards). Question: on the same shots, does PyMatching's correlated matching
(`enable_correlations=True`, two passes, used as a black box) fail less often than
plain MWPM? R = failures of plain / failures of correlated. Three noise models:
CIRCUIT (Phase 9's), DEP (depolarizing on data qubits before each round plus flipped
measurements) and TWIN (DEP with independent X and Z errors of 2p/3 each: same rates,
no X-Z link). Paired statistics: McNemar's exact test and an interval for R from the
"only one fails" counts. **Nothing is claimed new to the field.** Results:

- DERIVED (E10.1, every set of up to three faults at d = 3): under CIRCUIT noise 6 of
  219 (Z) and 4 of 221 (X) single faults fool the correlated decoder at p = 0.001, none
  fools plain. R exact: 0.285 (p = 0.0002), 0.51 (0.0005), 0.67 to 0.71 (0.001), Z basis.
  Under DEP correlated fails on 220 pairs of faults, plain on 280; under TWIN both on
  the same 108.
- SIMULATED (E10.3, 9.54e8 shots, seed 20261113, commit `9033d74`), CIRCUIT, R by distance:

| Basis | p | d = 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|---|
| Z | 0.001 | 0.67 | 1.25 | 2.18 | not run | not run |
| Z | 0.002 | 0.88 | 1.39 | 2.18 | 3.19 | not run |
| Z | 0.003 | 0.93 | 1.36 | 1.95 | 2.94 | 4.09 |
| Z | 0.004 | 1.03 | 1.33 | 1.86 | 2.49 | 3.63 |
| X | 0.001 | 0.87 | 1.29 | 1.99 | not run | not run |
| X | 0.002 | 0.98 | 1.44 | 2.17 | 3.57 | not run |
| X | 0.003 | 1.04 | 1.43 | 2.10 | 3.14 | 4.89 |
| X | 0.004 | 1.05 | 1.42 | 2.01 | 2.78 | 3.92 |

- Verdicts by the pre-set rules: H0 (plain same in DEP and TWIN) holds; H1 (decoders
  identical in TWIN) holds, 0 of 90,000,000 shots differ; H2 (better in DEP) 18 of 18,
  R 1.07 to 2.02; H3 (better at every CIRCUIT point) **false**: 29 better, 4 worse, 1
  undecided of 34, all exceptions at d = 3; H4 (R grows with distance) 8 of 8; H5
  (per-shot crossings higher) 1 of 6 supported, 5 without an estimate because the
  crossing left Phase 9's window (rough values 0.0076 to 0.0088, no interval). Per round
  the crossings are higher by 0.0011 to 0.0018 at 5 of 6 pairs. They still move with
  the distance: **no threshold and no "threshold gain" is claimed.**
- Post hoc, exploratory: E10.4 (Sinter's correlated decoder 13,333 failures, ours
  13,335, in 5,000,000 shots each; and a step of R at d = 3 in DEP between p = 0.019 and
  0.023 is reproduced by exact counting: the correlated decoder fails on 220 pairs up
  to 0.019 and on 216 from 0.023) and E10.5 (the 34 plain counts of part B agree with
  E9.3's independent Sinter samples; one sample, X basis, d = 7, p = 0.004, was about
  three standard deviations low and stays in the table).

**Phase 11 (write-up).** Deliverables of the plan: `REPORT.md` (method, results, limitations; **generated**: prose in
`docs/report_template.md`, numbers from `results/` and the learning log by `qec.report`, rebuilt by
`python scripts/build_report.py`; a test fails if it is out of date and cross-checks two of its tables against the
experiment log and the Phase 9 note); the README (shorter: no per-phase result numbers, everything points to the report);
`scripts/reproduce_all.py` (below); `notebooks/demo_surface_code.ipynb` (Phases 5 to 10) next to `demo_mvp.ipynb`;
the limitations list (report section 6: milestone table built from the status lines of the learning log, none INCOMPLETE,
Phase 9 "COMPLETE as to the plan's tasks"); `docs/study/phase11.md`. No new experiment.
Reproduction (quick tier, commit `0d203e0`, all 23 steps OK): 13 seeded CSVs identical to the committed ones,
Phase 1 agrees to rounding (derived columns of a file saved before Phase 3's accurate binomial tails; counts identical),
E9.1 differs as expected (half unseeded Sinter) and passes its own rule. The full tier (about three hours) was not run end to end.

## 4. Architecture

`src/qec/` (about 3,350 lines), in dependency order:

| Module | Role |
|---|---|
| `gf2` | linear algebra over GF(2) on `uint8` arrays |
| `stats` | binomial pmf/cdf/tail, Wald/Wilson/Clopper-Pearson, exact two-sided test, `two_sample_p_value` (Fisher's exact test, standard library only) |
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
| `decoders` | `Problem(name, checks, logical)` = one kind of error on a CSS code; `surface_problems(d)`, `code_problems(code)`; `LookupDecoder`, `MatchingDecoder` (PyMatching, equal weights), `UnionFindDecoder` (own), all with `decode(syndromes) -> corrections`; `failures`, `failing_counts`, `class_weights`, `pauli_failures`, `pauli_failing_counts`, `rate_from_counts`, `break_even`; `stim_matching(circuit)`, `count_stim_failures(circuit, shots, seed)`; exact bounds with noisy checks: `fault_list(circuit)`, `fault_number_distribution`, `fault_set_terms(circuit, max_weight)`, `failure_bounds(circuit, max_weight)` (usable at d = 3 with 3 rounds: 1.7 million triples) |
| `threshold` | `per_shot_rate` / `per_round_rate` / `per_round_sigma`; Sinter: `task`, `sweep_tasks(distances, p_values, bases, max_shots)` (rounds = d), `collect(tasks, num_workers, resume_path)`; seeded: `seeded_sweep(points, num_workers, checkpoint_path)`, `batch_size`; estimators: `fit_log_curve`, `pair_crossing(first, second, window)`, `grid_crossings`, `scaling_curve`, `scaling_fit`; uncertainty: `bootstrap_counts`, `bootstrap`, `percentile_interval`, `bootstrap_estimates(...)` (returns name -> value, low, high, sd, failed) |
| `experiment`, `provenance`, `plotting` | run summary and results files (`evaluate_bounds`, `compare_counts`, `summarise_comparisons` since Phase 9); run metadata; figure style |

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
- **Decoding problems:** the X-error problem has the Z checks as rows and the support
  of logical Z as `logical` (for the surface code: the top row); the Z-error problem
  has the X checks and the left column. Qubits are numbered row by row. A decoder
  returns a correction (0/1 per data qubit); failure = error XOR correction has odd
  overlap with `logical`.
- **Two matchers:** `MatchingDecoder` counts every qubit the same (fewest errors);
  `stim_matching` weights edges by log((1-P)/P) from Stim's error list (most likely
  set of errors). Different decoders; equal in effect at d = 3 code capacity up to p = 0.3.
- **Seeds:** `numpy.random.default_rng([seed, phase, ...])` per point; base seed 20261111
  (Phases 1-5) or 20261112 (Phases 6-8). Stim seeds: seed·1000 + ... (Phase 6),
  seed·100000 + 70000 + point (Phase 7), seed·100000 + 80000 + 100·basis + p index (Phase 8),
  seed·100000 + 92000 + 1000·basis + 100·distance index + p index (E9.3). **Sinter takes no seed.**
- **Per shot / per round:** a shot has d rounds; `threshold.per_round_rate` solves
  s = (1 - (1 - 2e)^d) / 2. Every Phase 9 number says which one it is.
- **Figure colours follow the series:** blue = 3-qubit/bit-flip, orange = 3-qubit/depolarizing,
  aqua = Shor, yellow = Steane (`plotting.SERIES` in order). In Phase 7 figures: blue =
  X-type check, orange = Z-type check (layout); the five noise arms take the first
  five colours (E7.1). In Phase 8: blue = lookup, orange ring = MWPM, aqua = union-find,
  yellow = full lookup. Every result figure has a "simulation minus prediction" panel.
  In Phase 9: the five distances take the first five colours; in the crossing panel
  blue = per shot, orange = per round, circle = Z, square = X, open = seeded sample.
  In Phase 10: colours = p values (panel 1) or distances; filled = Z basis or DEP or
  plain, open = X basis or TWIN or correlated.
- **Two decoders on the same shots (Phase 10):** `decoders.stim_matching(circuit,
  correlated=True)` and `decoders.predict(matching, detectors, correlated=True)`; the
  flag must be given both when building and when decoding. `count_paired_failures`
  returns shots, plain, correlated, both, only_plain, only_correlated.
  `threshold.paired_sweep` takes points (model, basis, distance, rounds, p, shots,
  stim_seed) and shares checkpoints with `seeded_sweep`; for the model "circuit" its
  plain counts equal `seeded_sweep`'s with the same seeds. All new options default to
  the Phase 9 behaviour.
- **Noise models by name:** `surface.noise_model_circuit(model, d, rounds, basis, p)`
  with model "circuit", "dep" or "twin"; `surface.uncorrelated_twin` rewrites
  DEPOLARIZE1(p) as X_ERROR(2p/3) + Z_ERROR(2p/3) and refuses other noise.
- **Paired statistics:** `stats.paired_p_value(only_first, only_second)` (McNemar,
  exact), `stats.paired_ratio_interval(both, only_first, only_second)` (nan if a decoder
  never fails), `experiment.paired_verdict`.
- **Phase 10 seeds:** base 20261113. E10.1: seed·100000 + 10000 + 100·point + chunk;
  E10.3 parts A (1) and B (2): seed·10⁷ + part·10⁶ + 1000·point + piece; part C: E9.3's
  seeds; E10.4: seed·10⁷ + 4·10⁶ + piece.

- **The report (Phase 11):** `docs/report_template.md` has `{{placeholders}}`; `qec.report.build_context(repo)`
  reads `results/*.json|csv` and `logs/learning_log.md` (milestone table, Phases 0 to 10) and returns the text for each;
  `qec.report.render` refuses a missing placeholder and a value that contains one; `scripts/build_report.py [--check]`.
  A hole the template does not use fails a test. To change a number of the report, change the data or the builder, never `REPORT.md`.
- **Reproduction (Phase 11):** `qec.reproduce.STEPS` (name, kind, script, rough minutes, tiers, results stem, figure, seeded,
  accepted options); `select(steps, tier, mutation, only)`; `command(...)` sends output to `scratch/reproduced` (default) and
  only ever reads `results/`; `check_output_dir` refuses the repository's own folders; `compare_csv` (integer and text cells
  exact, floats to relative 1e-6 = "agrees to rounding", timing columns skipped, differing columns named); `judge`.
  A new script must be added to `STEPS` (a test fails otherwise).
- **The planted-bug runner copies only `src/` and `tests/`:** a test that needs `REPORT.md`, `results/`, `scripts/` or the
  notebooks must skip when they are absent (the report, reproduce and notebook tests do).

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
- **D8.1 / D8.2** Decoders work on one kind of error at a time and return corrections;
  the full Pauli lookup of Phase 4 is a separate decoder (Y counted once).
- **D8.3** "MWPM matches lookup" is tested per syndrome, exhaustively.
- **D8.4** Union-find is a simple version (no weighted growth; one boundary root per
  cluster); its numbers describe this implementation.
- **D8.7** When decoders share samples, the pass rule is applied per series with the
  1% split over the series.
- **D9.x** (Phase 9) Every fit point is sampled twice, by Sinter (unseeded) and by our
  seeded pipeline, and compared with Fisher's exact test. A pilot with its own shots
  chooses p values and fit windows by a written rule; its counts enter no estimate.
  Two estimators (pair crossing: quadratic in log-log; scaling fit), both tested on
  curves with a known answer before any data. Uncertainty by redrawing the counts
  (2000 times). The script reads the git commit before sampling starts (D9.12).
- **D9.16** A headline rule fixed before the run decides whether a number may be called
  a threshold estimate. It said no; no threshold value is claimed anywhere.
- **D10.x** (Phase 10) The plan is committed alone before any code; changes are
  amendments in their own commits. Both decoders see the same shots and are compared
  with paired statistics. A control noise model (TWIN) removes the X-Z link and keeps
  the rates. A wrong expectation in a test is pinned as found, with its history (D10.5).
- **D10.13** The correlated crossings were not re-estimated with new windows after they
  fell outside Phase 9's: that would be an exploratory estimate needing its own pilot.
- **D10.14-D10.16** Checks added after a main run are separate scripts with rules
  committed before they run, labelled post hoc; an odd sample is checked against
  independent data and left in its table.
- **D11.x** (Phase 11) The report is built, not written (D11.1); a reproduction writes only into its own folder (D11.7);
  seeded steps are judged on their CSV and Sinter steps by their own pass rule (D11.8); the float tolerance of the judge was
  chosen *after* the first reproduction and says so (D11.15).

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
| E8.1 | lookup, MWPM, union-find and full lookup on the same 1.8e8 sampled errors, d = 3 and 5, code capacity | PASS; MWPM = lookup on every shot |
| E8.2 | MWPM from Stim's error list, d = 3, one round, 3.4e8 Stim shots | PASS |
| E9.1 | d = 3, 3 rounds, circuit-level noise: Sinter and seeded samples against exact bounds from all sets of up to three faults, 2.16e9 shots | PASS |
| E9.2 | pilot sweep, d = 3 to 11, 1.4e7 shots (Sinter) | sets the p values and windows of E9.3; not used in estimates |
| E9.3 | threshold sweep, d = 3 to 11, rounds = d, both bases, 1.284e9 shots, 93 minutes | Sinter vs seeded PASS (0 of 440 disagree); crossings move with d; scaling fit chi-square/dof 86; NOT a threshold estimate by the pre-set rule |
| E9.4 | bootstrap intervals on synthetic data with a known crossing | CALIBRATED (382 of 399 and 191 of 200 intervals contain the truth) |
| E10.1 | plain and correlated matching at d = 3, every set of up to three faults, three noise models; 1.789e9 shots against the exact bounds | PASS; single faults fool correlated matching under CIRCUIT noise |
| E10.2 | pilot: cost of both decoders, plain baseline in DEP | sets part A's p values and cuts distance 11 from part C; no correlated failure counts |
| E10.3 | main comparison on the same shots: DEP/TWIN control, CIRCUIT at d = 3 to 11, crossings on E9.3's shots; 9.54e8 shots, 80 minutes | all checks PASS; H0, H1 hold; H2 18/18; H3 false (29/4/1 of 34); H4 8/8; H5 1 of 6, 5 without estimate |
| E10.4 | post hoc: Sinter's correlated decoder against ours, 5e6 shots each; exact counting of up to 5 faults at d = 3 in DEP | agree (13,333 vs 13,335); the step in R is the decoder's |
| E10.5 | post hoc, no sampling: part B's plain counts against E9.3's Sinter samples | PASS (0 of 34 disagree; one low sample noted) |
| (Phase 11) | reproduction of the quick tier with `scripts/reproduce_all.py --mutation`, commit `0d203e0` | all 23 steps OK; 13 seeded CSVs identical, Phase 1 agrees to rounding; 140 of 140 planted bugs were caught; not an experiment, nothing saved in `results/` |

## 7. Pending work

**Nothing is planned.** `PLAN.md` ends with Phase 11.

**Left open by Phases 9 and 10** (not planned; each would need its own plan first):
- The crossings of the correlated decoder with windows from a new pilot (D10.13).
- Why the X-basis experiment crosses at lower p than the Z-basis one.
- How the crossings depend on the number of rounds (rounds = d was a choice).
- Whether R keeps growing beyond distance 11, and a derivation of its growth.
Cost guide: core-seconds per million shots near the crossing, plain decoding, are about
1 (d = 3), 6 (5), 23 (7), 59 (9), 134 (11); sampling plus both decoders at p = 0.008:
3, 21, 71, 153, 298 (E10.2). Correlated decoding takes 2.2 to 3.3 times as long as plain.

## 8. Open items and known weaknesses

- **References recalled from memory:** see the entry on references below (the arXiv ones were checked in Phase 11).
- **UNVERIFIED numbers:** the threshold figures in `docs/noise_models.md` (about 10%,
  3%, 0.5-1%). Our own crossings stand next to them there, clearly separated.
- **Phases 0-6 and 8 are code-capacity noise** with perfect syndrome measurement.
  Phase 7 measured detection events only. Phase 9 is the only phase with logical error
  rates under circuit-level noise.
- **No threshold value.** Distances up to 11 do not settle the crossing; per shot and
  per round still differ by 0.0025 for the largest pair. No extrapolation in 1/d was
  made (it would be an estimator chosen after seeing the data).
- **Phase 10:** one run with one seed, no replication of the main run; distances up to
  11; DEP and TWIN only in the Z basis and up to distance 7; the cause of the gain is
  shown for data-qubit noise only (no twin model exists for gate noise); the correlated
  crossings are mostly unmeasured (D10.13); what PyMatching does inside is my reading
  of its output (HYPOTHESIS); the bootstrap calibration (E9.4) was not repeated for the
  correlated decoder; whether the numbers are in the literature was not checked.
- **Phase 11:** the full tier of the reproduction (about three hours) was not run end to end; a reproduction was only done
  on this machine with these versions; E10.3 to E10.5 read earlier results from `results/`, not from the output folder; the
  float tolerance of the judge (relative 1e-6) was chosen after the first reproduction (D11.15); the report's prose is not tested
  against anything, only its numbers are.
- **References, checked on 2026-11-13 against the arXiv listings (title, authors, year; the papers were not read):**
  arXiv:quant-ph/0110143, 1208.0928, 2103.02202, quant-ph/0406196, quant-ph/0207088, 2105.13082, 2303.15933, 1709.06218, 1310.0863
  (the last is cited by PyMatching 2.4.0's own docstring for correlated matching). **Still UNVERIFIED:** Wilson 1927, Clopper and
  Pearson 1934, Brown, Cai and DasGupta 2001 (journal references recalled), the "around 1%" circuit-level threshold, and the scaling formula of Phase 9.
- **Phase 9 intervals are statistical only** (window, fitted curve and set of distances
  are not included), and the scaling-fit intervals belong to a model that does not fit.
- **The X basis fails more often and crosses at lower p than the Z basis** (13% more
  failures at d = 3, E9.1). Not explained; HYPOTHESIS: the same asymmetry as the X-type
  squares firing more often (two extra H gates), see below.
- **The scaling-fit formula** (rate = a + b x + c x², x = (p - p_th) d^(1/nu)) is recalled
  from Wang, Harrington and Preskill 2003 (arXiv:quant-ph/0207088, ID recalled, UNVERIFIED).
- **Half of E9.3 (the Sinter sample) cannot be regenerated shot for shot.**
- **Not tests-first in Phase 9:** `threshold.batch_size` and the checkpoint file of
  `seeded_sweep` (written together with their tests, D9.13).
- **E9.1 checks the decoder pipeline at distance 3 only.** For larger distances the
  only checks are Sinter against seeded (two samplers, same decoder).
- **Union-find is our own simple version.** No weighted growth, arbitrary peeling
  tree, X and Z counts differ through qubit order, speed not measured. A first
  version with another peeling rule gave different numbers (D8.4).
- **E8.1's predictions come from the decoders that were run.** The independent checks
  of the decoders are the hand-derived counts (18, 144) and the per-syndrome tests.
- **The full Pauli lookup breaks ties by listing order** (wins 50 and loses 38
  weight-2 errors against separate decoding). No decoder here is the best possible one.
- **PyMatching's `enable_correlations`** (matching that uses the link between X and Z
  errors) was seen in the signature only; a candidate for Phase 10.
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
  `scripts/phase7_layout_figure.py` (figures were checked by eye). The experiment
  scripts themselves are only smoke-tested by hand.
- **Demo notebooks:** `demo_mvp.ipynb` (Phases 0-4) and `demo_surface_code.ipynb` (Phases 5-10) were each
  generated once by a throwaway script that is not in the repo; edit them by hand. `tests/test_notebook.py` re-runs both.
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
- NumPy: int64 + uint64 gives float64 (then `bincount` refuses it); give sums an
  explicit `dtype=np.int64`. `np.array([()]).reshape(-1, 0)` fails; reshape to the
  known number of rows.
- `np.unique(rows, axis=0)` is slow on many rows; turn each row into one integer first.
- When planting bugs, avoid ones that make a loop run forever (for example a
  union-find cluster that never stops growing): the check would hang.
- A smoke run with the default seed sees the first shots of the real sample. One such
  run showed a 3.2-sigma point that turned out to be chance; use another seed.
- `sinter.collect` has no seed argument; two runs give different counts. `max_shots`
  gives exactly that many shots. Pass the detector error model to `sinter.Task`
  explicitly (`threshold.task` does).
- A script that records "git dirty" at the end reports edits made while it ran. Read
  the commit at the start, and do not edit code during a run.
- Sampling distance 11 with 11 rounds: keep batches small (`threshold.batch_size`).
- Two neighbouring grid points cannot place a crossing: with 1,000,000 shots the
  order of two curves at one p can differ between two samples (study note, example 3).
- Curves that seem to meet in one point on a log plot may not: look at chi-square.
- A legend placed by "center right" can hide data; check every panel after a real run.
- I once wrote a number I had not computed into a log ("58 of 60", really 51 of 60).
  Paste numbers from output or generate tables from the result files by script.
- zsh stops the whole command line when an unquoted pattern matches nothing ("no
  matches found"); quote patterns, for example `grep --include='*.py'`.
- `enable_correlations=True` must be passed twice: to
  `pymatching.Matching.from_detector_error_model` and to `decode_batch`. Sinter's name
  for the same decoder is `pymatching-correlated`.
- A matching decoder's answer on a fixed set of faults can change with p (the edge
  prices depend on p). Counts of "failing sets" are per p, and curves at small distance
  can have real steps (E10.1, E10.4).
- A run records whether the tree is clean: commit unfinished documents before starting
  a follow-up run (D10.18).
- A long check started without `caffeinate -i` can take hours by the clock: the Mac
  slept during the final planted-bug check (2 h 8 min for 8.5 minutes of computing).
- Windows fixed for one decoder may not contain the crossings of another. Plan a pilot
  per decoder if the crossing is the goal.
- One p-value of 0.009 among four tests is not a finding, but it is cheap to recheck
  with more shots; here it led to a low sample in our own data, not to a real difference.
- macOS `cat` has no `-A` (use `od -c`); in zsh an unquoted `======` is an expression and an unmatched glob stops the line.
- `scripts/reproduce_all.py` runs the steps with the Python that runs it: activate `.venv` first. Its default output
  folder `scratch/reproduced` is gitignored; a long run needs `caffeinate -i`.
- A float column of a results CSV can differ in its last digits after the code that computes it improved (Phase 1 after
  Phase 3); compare counts first.
- `REPORT.md` is generated: after changing `results/`, the template or `qec.report`, run `python scripts/build_report.py`.
