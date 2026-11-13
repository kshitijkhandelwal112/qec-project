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

- **What exists.** A Python library (`src/qec/`), its tests, {{script_count}} experiment scripts, and notes for
  each of the eleven phases of `PLAN.md`: classical codes, a NumPy qubit simulator, noise models,
  the 3-qubit, Shor and Steane codes, stabilizer simulation with Stim, the rotated surface code,
  decoders (lookup table, minimum-weight perfect matching, a simple union-find), a threshold
  experiment under circuit-level noise, and one question of our own (Phase 10).
- **The foundations agree with exact predictions.** Every experiment of Phases 1 to 8 passed the rule
  written before it ran (section 3). That says the code does what its formulas say; it does not
  say anything about hardware.
- **No threshold value is claimed.** With noise on every operation, the curves of neighbouring code
  distances cross at a p that still moves with the distance (per shot from {{cross_shot_first}} to {{cross_shot_last}},
  per round from {{cross_round_first}} to {{cross_round_last}}, Z basis, distances 3 to 11). A rule written before the run says when
  a number may be called a threshold estimate; its conditions are not met (section 4.3).
- **Phase 10, our own question.** On the same shots, PyMatching's correlated matching fails less often than plain
  matching from distance 5 on, at all {{big_points}} points run, and the gain grows with the distance
  (at p = 0.003, Z basis, plain fails {{r_z003_d5}} times as often as correlated matching at distance 5 and {{r_z003_d11}} times as often at distance 11; X basis at distance 11: {{r_x003_d11}}). At distance 3 it is
  **worse** at small p, because single faults can fool it. A control experiment shows that, for noise on the data qubits,
  the gain comes from the link between X and Z errors (section 4.4).
- **What is not claimed.** No threshold, no "threshold gain" for the correlated decoder, nothing about
  real devices, and nothing as new to the field. Where a number comes from the literature it is marked UNVERIFIED (section 8).

## 2. Method

**Software.** {{versions}}. The project's own code covers GF(2) algebra, a statevector simulator,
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

{{overview_table}}

"Result" is the verdict of the rule written before the run. "Disagree" counts points whose p-value is below 0.01 divided by the
number of points. Pilots, rechecks and the other small follow-ups are in `logs/experiment_log.md`.
The test suite and the planted-bug check are run at the end of each phase; their real output is pasted in `logs/learning_log.md`.

## 4. Results

### 4.1 Codes and noise (Phases 1 to 6)

- Block error rates of repetition codes and Hamming(7,4) match the exact formulas (SIMULATED, E1.1).
- The 3-qubit bit-flip code has logical error rate 3p² − 2p³ under bit-flip noise (DERIVED, then SIMULATED, E4.1), and is
  worse than no code under depolarizing noise (E4.1).
- The Shor code corrects every single-qubit Pauli error (exhaustive test). With a lookup decoder under code-capacity depolarizing noise it
  beats a bare qubit below p = {{shor_break_even}}, and the Steane code below p = {{steane_break_even}} (DERIVED break-even points; the
  sampled rates agree, E4.1 and E5.1). These are break-even points of single small codes, not thresholds.
- Stim and the project's NumPy simulator agree exactly on states and on which measurement records are possible, on {{clifford_circuits}} random Clifford
  circuits ({{clifford_mismatches}} mismatches, E6.2).

![Shor code, bare qubit and 3-qubit code against p](figures/phase4_logical_error.png)

### 4.2 The surface code and decoders (Phases 7 and 8)

- The rotated surface code of distance d has 2d² − 1 qubits and r(d² − 1) detectors in r rounds (DERIVED, checked against Stim's circuits for d = 3, 5, 7).
  Without noise no detector fires. With noise, detectors fire as often as predicted for each of Stim's four noise settings
  ({{detection_points}} points, {{detection_shots}} shots, E7.1). These are detection events only.
- At code capacity, MWPM and our minimum-weight lookup table are the same decoder in effect: they were judged identically on
  all {{decoder_verdicts}} verdicts, {{decoder_differences}} of them differently, on {{decoder_errors}} sampled errors (E8.1).
- Our simple union-find decoder fails more often than MWPM. Exact ratios of failure probabilities (DERIVED; the sampled rates agree with them,
  E8.1), and the cost of decoding X and Z errors apart instead of together:

{{decoder_table}}

![The decoders of Phase 8](figures/phase8_decoders.png)

### 4.3 Thresholds with noise on every operation (Phase 9)

Distances 3 to 11, rounds = distance, MWPM, Z and X basis analysed separately. The p at which neighbouring distances cross,
Sinter sample (E9.3 sampled {{e93_shots}} shots in all in {{e93_minutes}} minutes: Sinter and our seeded pipeline each sampled every fit point), 95% bootstrap intervals (statistical only):

{{crossings_table}}

- **The crossings have not stopped moving.** Per shot they rise with the distance, per round they fall (SIMULATED, E9.3).
- **One formula for all five curves does not fit.** Chi-square per degree of freedom is {{e93_chi2}} (Z basis, per shot), where about 1 would be a fit. Its
  answer, {{e93_fit}}, is the crossing of a model that does not describe the curves.
- **By the rule written before the run, no number of this phase is a threshold estimate.** The result is the table.
- HYPOTHESIS: if the per-shot and the per-round crossings keep moving towards a common limit, it lies between about
  {{cross_shot_last}} and {{cross_round_last}} (Z basis). The run does not show that they do.
- My recollection that circuit-level surface-code thresholds are "around 1%" is UNVERIFIED; the crossings above ({{cross_range_pct}}) are in the same region.
  That is all that can be said.
- The checks behind it: at distance 3 the whole pipeline agrees with exact bounds from every set of up to three faults ({{e91_samples}} samples,
  {{e91_shots}} shots, smallest p-value {{e91_p}}, E9.1); Sinter, which has no seed, and our seeded pipeline disagree at
  {{e93_disagree}} of {{e93_points}} points (E9.3); bootstrap intervals contain the truth {{e94_a}} and {{e94_b}} times on synthetic data (E9.4).

![Phase 9 result](figures/phase9_threshold.png)

### 4.4 Correlated matching against plain matching (Phase 10)

**Question** (`docs/experiment_plan.md`, committed before any code of the phase): on the same shots, does PyMatching's correlated
matching fail less often than plain MWPM? Does the gain grow with the distance? Is it caused by the link that Y errors make between
X and Z? Do the crossings of Phase 9 move? R = failures of plain / failures of correlated; above 1 means correlated is better.
Both decoders decode the same shots, so the comparison is paired (McNemar's exact test). Main run: {{p10_shots}} shots, {{p10_minutes}} minutes.

**R under circuit-level noise** (SIMULATED, E10.3; Z and X basis; "not run" where 1000 failures would need too many shots):

{{p10_ratio_table}}

- **From distance 5 on, correlated matching wins at every point** ({{big_points}} points, R from {{big_low}} to {{big_high}}), and R **grows with the distance**
  at {{h4_supported}} of {{h4_combinations}} combinations of basis and p. I have no derivation for how fast, and nothing says what happens beyond distance 11.
- **At distance 3 it loses at small p.** The hypothesis "better at every point" (H3) is **false**: better at {{h3_supported}}, worse at {{h3_contradicted}},
  undecided at {{h3_undecided}} of {{h3_points}} points, all exceptions at distance 3 (R = {{r_z001_d3}} at p = 0.001 and {{r_z004_d3}} at p = 0.004, Z basis).
  The cause is exact (DERIVED, E10.1): with noise on every operation, {{singles_z}} of {{faults_z}} single faults (Z basis) and {{singles_x}} of {{faults_x}} (X basis) at p = 0.001
  make the correlated decoder fail, and {{singles_plain}} fool plain MWPM. Such faults make the failure rate proportional to p instead of p², so at small p
  the correlated decoder must lose: the exact R is about {{exact_r_small}} at p = 0.0002 and between {{exact_r_001_low}} and {{exact_r_001_high}} at p = 0.001
  (Z basis, {{exact_shots}} shots checked against these bounds). Sinter's own correlated decoder fails on the same faults, so this is not a mistake in our wiring. My account of
  *why* PyMatching's second pass is fooled is a reading of its output: HYPOTHESIS.
- **The control: the gain comes from the X-Z link, for noise on the data qubits.** In DEP noise correlated matching is better at {{h2_supported}} of {{h2_points}} points
  (R from {{dep_low}} to {{dep_high}}). In TWIN noise (same error rates, no link) plain matching fails as often as in DEP ({{h0_disagree}} of {{h0_points}} points disagree)
  and the two decoders gave different predictions on {{h1_differ}} of {{h1_shots}} shots. For circuit-level noise no twin exists, so there this is only suggested.
- **The crossings move to higher p, but most could not be measured by the rule written beforehand.** I reused Phase 9's windows, which were fixed around the
  crossings of *plain* matching. Per shot, the crossings of the correlated decoder lie above the window at {{rough_pairs}} of {{h5_pairs}} pairs
  (rough values {{rough_low}} to {{rough_high}}, no intervals), so only {{h5_supported}} of {{h5_pairs}} per-shot crossings has an estimate. Per round, {{perround_supported}} of {{h5_pairs}} pairs have one,
  higher by {{shift_low}} to {{shift_high}}. The crossings still move with the distance: **no threshold and no "threshold gain" is claimed.**

{{p10_crossings_table}}

- **Checks.** The plain counts equal Phase 9's at {{e93_plain_equal}} points (same seeds); Sinter's correlated decoder and ours disagree at {{sinter_disagree}} of {{sinter_points}} points compared (E10.3).
  Two checks were added after the main run and are labelled post hoc: Sinter against ours with {{e104_shots}} shots each gave {{e104_sinter}} and {{e104_ours}} failures (E10.4); and one sample of the main run (X basis, distance 7, p = 0.004) was low,
  so all {{e105_points}} plain counts of its part were compared with Phase 9's independent samples, {{e105_disagree}} disagree (E10.5). The low sample stays in the table, with a note in the log.
- A step in R at distance 3 under DEP noise (between p = 0.019 and 0.023) is the decoder's: the correlated decoder fails on {{step_early}} pairs of faults up to p = 0.019
  and on {{step_late}} from p = 0.023 on, plain on {{step_plain}} throughout (exact, E10.4).

![Phase 10 result](figures/phase10_compare.png)

![Phase 10 exact comparison at distance 3](figures/phase10_exact.png)

## 5. Reproduced and new

**Reproduced** (known results obtained again by this code): the exact failure formulas of the small codes; the code-capacity break-even points; MWPM equal to
a lookup table where both apply; a crossing region for circuit-level noise near the "around 1%" I recalled (UNVERIFIED); and PyMatching's documentation
saying that correlated matching is more accurate, which holds here from distance 5 on.

**New to this repository, not claimed new to the field:** the sizes of the gain on paired shots, the control with TWIN noise, the exception at distance 3 with its single faults, and the movement of the crossings.
I did not search the literature for any of these numbers; whether they are published is UNVERIFIED.

## 6. Limitations

{{milestone_summary}}

{{milestone_table}}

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
python scripts/reproduce_all.py                     # quick tier, about {{quick_time}}: writes to scratch/reproduced/, never to results/
python scripts/reproduce_all.py --tier full --mutation   # about {{full_time}}: also samples E9.3 and E10.3 again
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
