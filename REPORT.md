# QEC prototype report: from basic codes to surface-code simulation and decoder comparison

> **Disclosure.** This is an **AI-built prototype**. The code, tests, notes and this report
> were written by Claude Code (an AI coding assistant, "I" below) under Kshitij's direction,
> following `PLAN.md`, so that the project can be demoed and then studied by him. It is
> **not claimed as research**.
> Everything here is a **classical simulation** of mathematical models. It is **not a hardware result**, and no sentence in it should be read as one.

Claims carry one of five labels: **ESTABLISHED** (textbook fact), **DERIVED** (worked out here,
by hand or by exact computation), **SIMULATED** (a Monte Carlo result from this repository),
**HYPOTHESIS** (a guess that was not tested), **UNVERIFIED** (recalled, not checked).

**No number in the tables or in the sentences below was typed by hand.** This file is built from
`docs/report_template.md` and the saved results in `results/` by `python scripts/build_report.py`,
and a test fails if it is out of date. The prose around the numbers is mine and can be wrong; the
numbers can be traced to `results/` and `logs/experiment_log.md`.

## 1. Summary

- **What exists.** A Python library (`src/qec/`), its tests, 20 experiment scripts, and notes for
  each of the eleven phases of `PLAN.md`: classical codes, a NumPy qubit simulator, noise models,
  the 3-qubit, Shor and Steane codes, stabilizer simulation with Stim, the rotated surface code,
  decoders (lookup table, minimum-weight perfect matching, a simple union-find), a threshold
  experiment under circuit-level noise, and one question of our own (Phase 10).
- **The foundations agree with exact predictions.** Every experiment of Phases 1 to 8 passed the rule
  written before it ran (section 3). That says the code does what its formulas say; it does not
  say anything about hardware.
- **No threshold value is claimed.** With noise on every operation, the curves of neighbouring code
  distances cross at a p that still moves with the distance (per shot from 0.0062 to 0.0078,
  per round from 0.0123 to 0.0103, Z basis, distances 3 to 11). A rule written before the run says when
  a number may be called a threshold estimate; its conditions are not met (section 4.3).
- **Phase 10, our own question.** On the same shots, PyMatching's correlated matching fails less often than plain
  matching from distance 5 on, at all 26 points run, and the gain grows with the distance
  (at p = 0.003, Z basis, plain fails 1.36 times as often as correlated matching at distance 5 and 4.09 times as often at distance 11; X basis at distance 11: 4.89). At distance 3 it is
  **worse** at small p, because single faults can fool it. A control experiment shows that, for noise on the data qubits,
  the gain comes from the link between X and Z errors (section 4.4).
- **What is not claimed.** No threshold, no "threshold gain" for the correlated decoder, nothing about
  real devices, and nothing as new to the field. Where a number comes from the literature it is marked UNVERIFIED (section 8).

## 2. Method

**Software.** Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1, Matplotlib 3.11.2, Stim 1.16.0, PyMatching 2.4.0, Sinter 1.16.0. The project's own code covers GF(2) algebra, a statevector simulator,
Pauli algebra, noise channels, stabilizer and CSS codes, a small tableau simulator, a lookup
decoder, a union-find decoder, and the statistics (intervals, tests, fits, bootstrap). Stim
simulates and samples circuits, PyMatching does the matching, Sinter runs sweeps.

**Codes.** Repetition code and Hamming(7,4) (classical); the 3-qubit bit-flip code, the Shor
code and the Steane code; the rotated surface code at distances 3 to 11.

**Noise.** Three levels, kept apart because thresholds are only comparable within one level
(`docs/noise_models.md`):

- *code capacity*: independent Pauli errors on the data qubits, perfect checks (Phases 1 to 6 and 8);
- *DEP and TWIN* (Phase 10 only): errors on the data qubits before each round and flipped measurement results; TWIN has the same
  error rates as DEP but no link between X and Z errors;
- *circuit level*: every gate, reset, measurement and idle step of Stim's surface-code circuits fails with the same p (Phases 7, 9, 10).

**Decoders.** Lookup table (smallest set of errors), minimum-weight perfect matching (MWPM,
PyMatching), our simple union-find, a lookup over all Pauli errors, and PyMatching's correlated
matching (a second matching pass that uses the link between X and Z errors; used as a black box).

**Two ways to count.** A *shot* is one experiment of d rounds of checks. The failure rate *per shot*
and *per round* differ, and so do the p at which curves cross (a shot of distance d lasts d rounds).
Both are reported wherever it matters. The relation is s = (1 - (1 - 2e)^d) / 2 (DERIVED, tested).

**How claims were checked.**

1. *Tests first*: the verification plan and tests (a formula, a hand-computed case, or a cross-check against Stim) before the code.
2. *Planted bugs*: `scripts/mutation_check.py` breaks the library one line at a time and checks that a test fails.
3. *Exact against sampled*: where a formula or an exact enumeration exists (for example every set of up to three faults at distance 3), sampled
   results must lie inside it.
4. *Rules before runs*: each experiment's pass rule is written in its script or in the log before it runs. A point
   "disagrees" below p-value 0.01 divided by the number of points (Bonferroni); a follow-up run is
   required if the number of 95% intervals that miss would itself happen with probability below 1%.
5. *Uncertainty*: Wilson 95% intervals for rates, Fisher's exact test for two samples, McNemar's exact test for two
   decoders on the same shots, a large-sample interval for their ratio, and 2000 bootstrap redraws for crossings.
   Intervals are statistical only.
6. *Provenance*: every results file records the seed, the library versions and the git commit; experiments run on a clean tree.

## 3. What was checked

| Experiment | What was compared | Shots | Result |
|---|---|---|---|
| E1.1 | Repetition codes and Hamming(7,4) on a bit-flip channel, against exact formulas | 1.11×10⁸ | PASS: 0 of 36 points disagree (smallest p-value 0.019) |
| E3.1 | Sampled flip rates of the bit-flip, phase-flip and depolarizing channels, against theory | 4.20×10⁷ | PASS: 0 of 42 points disagree (smallest p-value 0.0088) |
| E3.2 | Calibration of the three random samplers (6,000 repeats) | - | CALIBRATED |
| E4.1 | 3-qubit and Shor codes, logical error rate against exact predictions | 2.63×10⁷ | PASS: 0 of 29 points disagree (smallest p-value 0.0016) |
| E5.1 | Steane code, logical error rate against exact predictions | 8.78×10⁶ | PASS: 0 of 11 points disagree (smallest p-value 0.23) |
| E6.1 | The three codes sampled with Stim, against exact predictions | 4.05×10⁸ | PASS: 0 of 36 points disagree (smallest p-value 0.011) |
| E6.2 | Stim against the NumPy simulator on random Clifford circuits | 6.00×10⁶ | PASS: 0 of 300 points disagree (smallest p-value 0.0017); 0 state mismatches on 300 circuits, 0 impossible records |
| E7.1 | Surface code: how often detectors fire, four noise settings, against exact predictions | 5.82×10⁷ | PASS: 0 of 240 points disagree (smallest p-value 0.009) |
| E8.1 | Lookup, MWPM, union-find and full lookup on the same sampled errors (code capacity) | 1.81×10⁸ | PASS: 0 of 81 points disagree (smallest p-value 0.0099); MWPM judged differently from the lookup on 0 of 637,366,875 verdicts |
| E8.2 | MWPM built from Stim's error list, against exact predictions | 3.36×10⁸ | PASS: 0 of 18 points disagree (smallest p-value 0.014) |
| E9.1 | Distance 3 with noisy checks: Sinter and seeded samples against exact bounds from sets of faults | 2.16×10⁹ | PASS: 0 of 12 samples outside the exact bounds (smallest p-value 0.44); 0 of 6 sampler pairs disagree |
| E9.3 | Threshold sweep, distances 3 to 11: Sinter against our seeded pipeline | 1.28×10⁹ | PASS: Sinter against seeded, 0 of 440 points disagree; no number is called a threshold estimate |
| E9.4 | Bootstrap intervals on synthetic data with a known crossing | - | CALIBRATED: 382 of 399 and 191 of 200 intervals contain the truth |
| E10.1 | Plain and correlated matching at distance 3, against exact bounds | 1.79×10⁹ | PASS: E9.1's bounds reproduced: 6 of 6 |
| E10.3 | Plain against correlated matching on the same shots: checks of the pipeline | 9.54×10⁸ | PASS: plain counts equal E9.3's at 352 of 352 points; distance 3 inside the exact bounds; Sinter's correlated decoder agrees at 4 of 4 points |
| E10.4 | Post hoc: Sinter's correlated decoder against ours; exact counting at distance 3 in DEP | 1.00×10⁷ | Sinter's correlated decoder 13,333 failures, ours 13,335 (verdict: agree); sampled counts against the exact bounds: PASS |
| E10.5 | Post hoc: plain counts of E10.3 against Phase 9's independent samples | - | PASS: 0 of 34 points disagree |

"Result" is the verdict of the rule written before the run. "Disagree" counts points whose p-value is below 0.01 divided by the
number of points. Pilots, rechecks and the other small follow-ups are in `logs/experiment_log.md`.
The test suite and the planted-bug check are run at the end of each phase; their real output is pasted in `logs/learning_log.md`.

## 4. Results

### 4.1 Codes and noise (Phases 1 to 6)

- Block error rates of repetition codes and Hamming(7,4) match the exact formulas (SIMULATED, E1.1).
- The 3-qubit bit-flip code has logical error rate 3p² − 2p³ under bit-flip noise (DERIVED, then SIMULATED, E4.1), and is
  worse than no code under depolarizing noise (E4.1).
- The Shor code corrects every single-qubit Pauli error (exhaustive test). With a lookup decoder under code-capacity depolarizing noise it
  beats a bare qubit below p = 0.105, and the Steane code below p = 0.081 (DERIVED break-even points; the
  sampled rates agree, E4.1 and E5.1). These are break-even points of single small codes, not thresholds.
- Stim and the project's NumPy simulator agree exactly on states and on which measurement records are possible, on 300 random Clifford
  circuits (0 mismatches, E6.2).

![Shor code, bare qubit and 3-qubit code against p](figures/phase4_logical_error.png)

### 4.2 The surface code and decoders (Phases 7 and 8)

- The rotated surface code of distance d has 2d² − 1 qubits and r(d² − 1) detectors in r rounds (DERIVED, checked against Stim's circuits for d = 3, 5, 7).
  Without noise no detector fires. With noise, detectors fire as often as predicted for each of Stim's four noise settings
  (240 points, 5.82×10⁷ shots, E7.1). These are detection events only.
- At code capacity, MWPM and our minimum-weight lookup table are the same decoder in effect: they were judged identically on
  all 637,366,875 verdicts, 0 of them differently, on 1.81×10⁸ sampled errors (E8.1).
- Our simple union-find decoder fails more often than MWPM. Exact ratios of failure probabilities (DERIVED; the sampled rates agree with them,
  E8.1), and the cost of decoding X and Z errors apart instead of together:

| p | union-find / MWPM, bit flip, d = 3 | union-find / MWPM, bit flip, d = 5 | union-find / MWPM, depolarizing, d = 3 | X and Z decoded apart / full lookup, depolarizing, d = 3 |
|---|---|---|---|---|
| 0.001 | 1.166 | - | 1.062 | 1.091 |
| 0.002 | 1.165 | - | 1.062 | 1.090 |
| 0.005 | 1.162 | - | 1.061 | 1.089 |
| 0.01 | 1.158 | 1.558 | 1.060 | 1.087 |
| 0.02 | 1.149 | 1.502 | 1.058 | 1.083 |
| 0.05 | 1.125 | 1.364 | 1.052 | 1.072 |
| 0.1 | 1.091 | 1.210 | 1.043 | 1.056 |
| 0.2 | 1.042 | 1.058 | 1.027 | 1.032 |
| 0.3 | 1.014 | 1.009 | 1.016 | 1.016 |

![The decoders of Phase 8](figures/phase8_decoders.png)

### 4.3 Thresholds with noise on every operation (Phase 9)

Distances 3 to 11, rounds = distance, MWPM, Z and X basis analysed separately. The p at which neighbouring distances cross,
Sinter sample (E9.3 sampled 1.28×10⁹ shots in all in 93 minutes: Sinter and our seeded pipeline each sampled every fit point), 95% bootstrap intervals (statistical only):

| Pair | Z, per shot | Z, per round | X, per shot | X, per round |
|---|---|---|---|---|
| 3, 5 | 0.00624 [0.00619, 0.00629] | 0.01228 [0.01222, 0.01233] | 0.00613 [0.00608, 0.00618] | 0.01152 [0.01147, 0.01158] |
| 5, 7 | 0.00740 [0.00735, 0.00745] | 0.01168 [0.01163, 0.01173] | 0.00677 [0.00672, 0.00682] | 0.01068 [0.01064, 0.01073] |
| 7, 9 | 0.00759 [0.00754, 0.00765] | 0.01089 [0.01083, 0.01094] | 0.00700 [0.00696, 0.00705] | 0.00983 [0.00979, 0.00987] |
| 9, 11 | 0.00777 [0.00773, 0.00782] | 0.01029 [0.01024, 0.01033] | 0.00705 [0.00701, 0.00709] | 0.00932 [0.00927, 0.00936] |

- **The crossings have not stopped moving.** Per shot they rise with the distance, per round they fall (SIMULATED, E9.3).
- **One formula for all five curves does not fit.** Chi-square per degree of freedom is 86 (Z basis, per shot), where about 1 would be a fit. Its
  answer, 0.007167, is the crossing of a model that does not describe the curves.
- **By the rule written before the run, no number of this phase is a threshold estimate.** The result is the table.
- HYPOTHESIS: if the per-shot and the per-round crossings keep moving towards a common limit, it lies between about
  0.0078 and 0.0103 (Z basis). The run does not show that they do.
- My recollection that circuit-level surface-code thresholds are "around 1%" is UNVERIFIED; the crossings above (0.6% to 1.2%) are in the same region.
  That is all that can be said.
- The checks behind it: at distance 3 the whole pipeline agrees with exact bounds from every set of up to three faults (12 samples,
  2.16×10⁹ shots, smallest p-value 0.44, E9.1); Sinter, which has no seed, and our seeded pipeline disagree at
  0 of 440 points (E9.3); bootstrap intervals contain the truth 382 of 399 and 191 of 200 times on synthetic data (E9.4).

![Phase 9 result](figures/phase9_threshold.png)

### 4.4 Correlated matching against plain matching (Phase 10)

**Question** (`docs/experiment_plan.md`, committed before any code of the phase): on the same shots, does PyMatching's correlated
matching fail less often than plain MWPM? Does the gain grow with the distance? Is it caused by the link that Y errors make between
X and Z? Do the crossings of Phase 9 move? R = failures of plain / failures of correlated; above 1 means correlated is better.
Both decoders decode the same shots, so the comparison is paired (McNemar's exact test). Main run: 9.54×10⁸ shots, 80 minutes.

**R under circuit-level noise** (SIMULATED, E10.3; Z and X basis; "not run" where 1000 failures would need too many shots):

| Basis | p | R at d = 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|---|
| Z | 0.001 | 0.67 | 1.25 | 2.18 | not run | not run |
| Z | 0.002 | 0.88 | 1.39 | 2.18 | 3.19 | not run |
| Z | 0.003 | 0.93 | 1.36 | 1.95 | 2.94 | 4.09 |
| Z | 0.004 | 1.03 | 1.33 | 1.86 | 2.49 | 3.63 |
| X | 0.001 | 0.87 | 1.29 | 1.99 | not run | not run |
| X | 0.002 | 0.98 | 1.44 | 2.17 | 3.57 | not run |
| X | 0.003 | 1.04 | 1.43 | 2.10 | 3.14 | 4.89 |
| X | 0.004 | 1.05 | 1.42 | 2.01 | 2.78 | 3.92 |

- **From distance 5 on, correlated matching wins at every point** (26 points, R from 1.25 to 4.89), and R **grows with the distance**
  at 8 of 8 combinations of basis and p. I have no derivation for how fast, and nothing says what happens beyond distance 11.
- **At distance 3 it loses at small p.** The hypothesis "better at every point" (H3) is **false**: better at 29, worse at 4,
  undecided at 1 of 34 points, all exceptions at distance 3 (R = 0.67 at p = 0.001 and 1.03 at p = 0.004, Z basis).
  The cause is exact (DERIVED, E10.1): with noise on every operation, 6 of 219 single faults (Z basis) and 4 of 221 (X basis) at p = 0.001
  make the correlated decoder fail, and 0 fool plain MWPM. Such faults make the failure rate proportional to p instead of p², so at small p
  the correlated decoder must lose: the exact R is about 0.285 at p = 0.0002 and between 0.67 and 0.71 at p = 0.001
  (Z basis, 1.79×10⁹ shots checked against these bounds). Sinter's own correlated decoder fails on the same faults, so this is not a mistake in our wiring. My account of
  *why* PyMatching's second pass is fooled is a reading of its output: HYPOTHESIS.
- **The control: the gain comes from the X-Z link, for noise on the data qubits.** In DEP noise correlated matching is better at 18 of 18 points
  (R from 1.07 to 2.02). In TWIN noise (same error rates, no link) plain matching fails as often as in DEP (0 of 18 points disagree)
  and the two decoders gave different predictions on 0 of 90,000,000 shots. For circuit-level noise no twin exists, so there this is only suggested.
- **The crossings move to higher p, but most could not be measured by the rule written beforehand.** I reused Phase 9's windows, which were fixed around the
  crossings of *plain* matching. Per shot, the crossings of the correlated decoder lie above the window at 5 of 6 pairs
  (rough values 0.0076 to 0.0088, no intervals), so only 1 of 6 per-shot crossings has an estimate. Per round, 5 of 6 pairs have one,
  higher by 0.0011 to 0.0018. The crossings still move with the distance: **no threshold and no "threshold gain" is claimed.**

| Basis | Rate | Pair | Plain MWPM | Correlated matching |
|---|---|---|---|---|
| Z | per shot | 3, 5 | 0.00618 [0.00612, 0.00623] | no estimate in the window (rough value 0.0076) |
| Z | per shot | 5, 7 | 0.00739 [0.00735, 0.00744] | no estimate in the window (rough value 0.0086) |
| Z | per shot | 7, 9 | 0.00762 [0.00756, 0.00767] | no estimate in the window (rough value 0.0088) |
| Z | per round | 3, 5 | 0.01226 [0.01220, 0.01232] | no estimate in the window (rough value none up to 0.0136) |
| Z | per round | 5, 7 | 0.01172 [0.01167, 0.01177] | 0.01283 [0.01276, 0.01291] |
| Z | per round | 7, 9 | 0.01085 [0.01080, 0.01090] | 0.01194 [0.01188, 0.01200] |
| X | per shot | 3, 5 | 0.00617 [0.00611, 0.00622] | no estimate in the window (rough value 0.0077) |
| X | per shot | 5, 7 | 0.00670 [0.00665, 0.00675] | no estimate in the window (rough value 0.0083) |
| X | per shot | 7, 9 | 0.00705 [0.00701, 0.00709] | 0.00840 [0.00835, 0.00845] |
| X | per round | 3, 5 | 0.01153 [0.01147, 0.01158] | 0.01336 [0.01330, 0.01344] |
| X | per round | 5, 7 | 0.01071 [0.01066, 0.01076] | 0.01220 [0.01216, 0.01224] |
| X | per round | 7, 9 | 0.00987 [0.00983, 0.00992] | 0.01121 [0.01117, 0.01125] |

- **Checks.** The plain counts equal Phase 9's at 352 of 352 points (same seeds); Sinter's correlated decoder and ours disagree at 0 of 4 points compared (E10.3).
  Two checks were added after the main run and are labelled post hoc: Sinter against ours with 5,000,000 shots each gave 13,333 and 13,335 failures (E10.4); and one sample of the main run (X basis, distance 7, p = 0.004) was low,
  so all 34 plain counts of its part were compared with Phase 9's independent samples, 0 disagree (E10.5). The low sample stays in the table, with a note in the log.
- A step in R at distance 3 under DEP noise (between p = 0.019 and 0.023) is the decoder's: the correlated decoder fails on 220 pairs of faults up to p = 0.019
  and on 216 from p = 0.023 on, plain on 280 throughout (exact, E10.4).

![Phase 10 result](figures/phase10_compare.png)

![Phase 10 exact comparison at distance 3](figures/phase10_exact.png)

## 5. Reproduced and new

**Reproduced** (known results obtained again by this code): the exact failure formulas of the small codes; the code-capacity break-even points; MWPM equal to
a lookup table where both apply; a crossing region for circuit-level noise near the "around 1%" I recalled (UNVERIFIED); and PyMatching's documentation
saying that correlated matching is more accurate, which holds here from distance 5 on.

**New to this repository, not claimed new to the field:** the sizes of the gain on paired shots, the control with TWIN noise, the exception at distance 3 with its single faults, and the movement of the crossings.
I did not search the literature for any of these numbers; whether they are published is UNVERIFIED.

## 6. Limitations

Of the 11 phases in the learning log: 10 COMPLETE; 1 COMPLETE with a stated qualification (Phase 9). No milestone is marked INCOMPLETE.

| Phase | Title | Status |
|---|---|---|
| 0 | Foundations: GF(2) linear algebra + confidence intervals | COMPLETE |
| 1 | Classical error correction: repetition and Hamming codes | COMPLETE |
| 2 | Quantum basics: statevector simulator and Pauli algebra | COMPLETE |
| 3 | Noise models | COMPLETE |
| 4 | First quantum codes: 3-qubit bit-flip code and Shor code | COMPLETE |
| 5 | Stabilizer formalism, CSS codes, the Steane code, first use of Stim | COMPLETE |
| 6 | Stabilizer simulation: Stim sampling, random Clifford circuits, tableau simulator | COMPLETE |
| 7 | Surface code: layout, Stim's memory circuits, detectors | COMPLETE |
| 8 | Decoders: lookup table, MWPM, union-find | COMPLETE |
| 9 | Thresholds: circuit-level noise, Sinter sweep, crossings | COMPLETE as to the plan's tasks; the threshold value is open. |
| 10 | One question of our own: correlated matching against plain MWPM | COMPLETE |

Phase 9 is "COMPLETE as to the plan's tasks" only: every task was carried out, but the threshold value, which the
phase is about, is open (section 4.3).

**What the simulations cover.**

- Classical simulation of Pauli noise only: no leakage, no coherent errors, no correlated noise across qubits or time, no hardware.
- One-parameter circuit noise (Stim's four settings all equal to p), memory experiments only (no logical gates), rounds = distance, distances up to 11, one family of noise models in Phase 10.
- Decoders: MWPM and correlated matching from PyMatching, our simple union-find (no weighted growth; numbers depend on its peeling rule), lookup tables. No decoder here is the best possible one.

**What the statistics cover.**

- Intervals are statistical only: the choice of window, fitted curve and set of distances is not included, and the scaling-fit intervals belong to a model that does not fit.
- The main runs have one seed each and were not replicated. The Sinter part of the Phase 9 sweep cannot be regenerated shot for shot.
- Phase 10's windows for the crossings were fixed around the crossings of plain matching, not of the correlated decoder; five of six per-shot crossings of the correlated decoder have no estimate (section 4.4).
- The cause of the gain is shown for data-qubit noise only; under circuit-level noise there is no control.
- Checks added after a main run (E10.4, E10.5) are post hoc and say so. One sample of E10.3 was low and was left in.
- The bootstrap calibration (E9.4) was done for plain matching's estimator, not repeated for the correlated one.

**What the verification covers.**

- Tests and the planted-bug check are spot checks with hand-picked bugs, not proof of correctness.
- The decoder pipeline is checked against exact bounds at distance 3 only; for larger distances the checks are Sinter against our seeded pipeline (two samplers, same decoder) and, in Phase 10, against Sinter's own correlated decoder.
- The experiment scripts are tested by running them: by hand when they were written, and since Phase 11 by `scripts/reproduce_all.py` (the outcome of the reproductions I ran is in `logs/learning_log.md`, Phase 11). The planted-bug check reaches them only through the library they call, and their plotting code is untested (figures were checked by eye). The full tier of the reproduction (hours) has not been run end to end.
- What PyMatching does inside, and why the X-basis experiment fails more often and crosses at lower p than the Z-basis one, are not explained (HYPOTHESES in the logs).
- Everything recalled from the literature is UNVERIFIED unless section 8 says it was checked, and checking an ID is not reading the paper.

**What this is.** An AI-built prototype that Kshitij has not yet studied. It has had no human review and no peer review. Errors are possible in the code,
the prose and the choice of experiments; the logs record the ones I found (`logs/learning_log.md`, "Problems found").

## 7. How to reproduce

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
pytest                                              # the test suite
python scripts/reproduce_all.py --list              # what a reproduction runs, with rough times
python scripts/reproduce_all.py                     # quick tier, about 19 min: writes to scratch/reproduced/, never to results/
python scripts/reproduce_all.py --tier full --mutation   # about 3 h 25 min: also samples E9.3 and E10.3 again
python scripts/build_report.py                      # rebuilds this file from results/ (--check only compares)
```

The quick tier runs the tests and every experiment that takes a few minutes again, into a separate folder, and compares each new results file
with the committed one. Steps with seeds should give identical counts on the same machine and library versions; the steps that use Sinter
cannot be repeated shot for shot and are judged by their own pass rules. The two long sweeps are only redrawn from their saved counts in the quick tier. The scripts of
E10.3 to E10.5 read earlier results from `results/`, not from the output folder.

In the comparison, integer and text cells must be identical. A floating-point cell may differ in its last digits (relative 1e-6): that is reported as "agrees to rounding", with the columns named. It happens for the saved Phase 1 file, which was written before the binomial tails were made more accurate, so its derived columns (the exact prediction and the p-value) differ at the ninth digit while every count is the same. The outcome of the reproductions that I ran is in `logs/learning_log.md`.

Two notebooks, both re-run end to end by the tests: `notebooks/demo_mvp.ipynb` (Phases 0 to 4) and `notebooks/demo_surface_code.ipynb` (Phases 5 to 10).
Each phase has a study note for a beginner in `docs/study/`.

## 8. References

All of these were recalled from memory first. For the arXiv papers I checked the identifier against the arXiv listing on 2026-11-13: the title, authors and year
matched. I did **not** read the papers, so whether they say what I use them for is UNVERIFIED.

- Dennis, Kitaev, Landahl, Preskill, "Topological quantum memory", arXiv:quant-ph/0110143 (2001).
- Fowler, Mariantoni, Martinis, Cleland, "Surface codes: Towards practical large-scale quantum computation", arXiv:1208.0928 (2012).
- Gidney, "Stim: a fast stabilizer circuit simulator", arXiv:2103.02202 (2021).
- Aaronson, Gottesman, "Improved simulation of stabilizer circuits", arXiv:quant-ph/0406196 (2004).
- Wang, Harrington, Preskill, "Confinement-Higgs transition in a disordered gauge theory and the accuracy threshold for quantum memory", arXiv:quant-ph/0207088 (2002). I recalled the scaling formula used in Phase 9 from it; the formula itself is UNVERIFIED.
- Higgott, "PyMatching: A Python package for decoding quantum codes with minimum-weight perfect matching", arXiv:2105.13082 (2021).
- Higgott, Gidney, "Sparse Blossom: correcting a million errors per core second with minimum-weight matching", arXiv:2303.15933 (2023).
- Delfosse, Nickerson, "Almost-linear time decoding algorithm for topological codes", arXiv:1709.06218 (2017).
- Fowler, "Optimal complexity correction of correlated errors in the surface code", arXiv:1310.0863 (2013): the paper that PyMatching's own documentation (version used here, in `matching.py`) cites for its correlated matching. Whether PyMatching implements exactly the method of that paper is not checked.

Recalled and **not checked** at all: Wilson (1927) and Clopper and Pearson (1934) for the binomial intervals, and Brown, Cai and DasGupta (2001) on their comparison (journal references from memory); the
threshold figures in `docs/noise_models.md` (about 10% for code capacity, 3% phenomenological, 0.5% to 1% circuit level).

## 9. Where things are

| What | Where |
|---|---|
| Library | `src/qec/` |
| Tests | `tests/` |
| One script per experiment | `scripts/` (listed with times in `scripts/reproduce_all.py --list`) |
| Raw data and metadata of every run | `results/` (CSV, JSON; the raw counts of the long sweeps as JSONL or CSV) |
| Figures | `figures/` |
| Plan of Phase 10, written before its code | `docs/experiment_plan.md` |
| Noise models and which phase uses which | `docs/noise_models.md` |
| Study notes for a beginner | `docs/study/` |
| Every run: plan, settings, seed, commit, results, caveats | `logs/experiment_log.md` |
| Non-obvious decisions | `logs/decisions.md` |
| What each phase learned, verified, left unclear | `logs/learning_log.md` |
| State of the project for a fresh session | `project-state.md` |
