# Repository audit and research-question map

*Learning companion, Stage 1. Written 2026-11-25 by Claude (Opus 5.5) from the files on branch
`study` at commit `2c2fcda`. Evidence labels: ESTABLISHED, DERIVED, SIMULATED, HYPOTHESIS,
UNVERIFIED (see the master README). "OBSERVED" below means "I read it in the file or saw it in a
command's output today".*

This audit is short on purpose. It answers four questions: **what is in the repository, what
was it built to find out, what does the evidence actually support, and what is stale or
contradictory.** The long, beginner-friendly explanation is the next document,
[02_understanding_my_qec_project.md](02_understanding_my_qec_project.md).

---

## 1. Health check run today (2026-11-25)

| Check | Command | Result | Label |
|---|---|---|---|
| Test suite | `pytest -q` in `.venv` | `716 passed in 69.66s` | OBSERVED |
| Library versions | `python -c "import stim, pymatching, sinter, numpy ..."` | Python 3.14.7; stim 1.16.0; pymatching 2.4.0; sinter 1.16.0; numpy 2.5.4 (same as `REPORT.md`) | OBSERVED |
| Report up to date | `python scripts/build_report.py --check` | `REPORT.md is up to date` | OBSERVED |
| Working tree | `git status` | clean, branch `study` | OBSERVED |
| Numbers used in the companion | `python docs/learning_companion/verification/verify_session1.py` | `All checks passed.` (59 checks; output saved in `verification/README.md`) | OBSERVED |

Not run today: `scripts/mutation_check.py` (6–9 min), `scripts/reproduce_all.py` (about 15 min
quick tier, about 3.5 h full tier). The learning log records that the quick tier and the
planted-bug check were run on 2026-11-13 (all OK, 140 of 140 planted bugs caught). The
**full tier has never been run end to end** (stated in `logs/learning_log.md`, Phase 11).

What "716 tests pass" does and does not mean: the tests compare the code with hand-derived
results, exact enumerations and cross-checks against Stim/PyMatching. They show the code is
consistent with those references. They do not show the experiments were the right experiments,
that the interpretation in the report is right, or that nothing is missing. (This distinction is
the subject of Volume III, Chapter 26 of the syllabus.)

---

## 2. What the repository contains (map)

### 2.1 Library `src/qec/` (about 3,350 lines, 19 modules)

Listed in dependency order, with the phase that introduced each and the textbook chapters that
explain it (chapter numbers from [../SYLLABUS.md](../SYLLABUS.md)).

| Module | What it does (main public names, verified by `grep` today) | Phase | Chapters |
|---|---|---|---|
| `gf2.py` | Linear algebra mod 2: `as_gf2`, `add`, `matmul`, `rref`, `rank`, `nullspace`, `solve` | 0 | 3, 12 |
| `stats.py` | Binomial pmf/cdf/tail, `wald_interval`, `wilson_interval`, `clopper_pearson_interval`, `binomial_two_sided_p_value`, `two_sample_p_value` (Fisher), `paired_p_value` (McNemar), `paired_ratio_interval` | 0, 3, 9, 10 | 1, 21, 24 |
| `classical.py` | `LinearCode` (H, G, `syndrome`, `decode`, `exact_block_error_rate`), `repetition_code`, `hamming_7_4`, `majority_vote`, failure formulas, `count_block_errors` | 1 | 2, 4 |
| `statevector.py` | NumPy statevector simulator: gate constants `I2, X, Y, Z, H, S, T, CNOT`, `kron`, `basis_state`, `apply_gate`, `apply_circuit`, `measure` | 2 | 5, 6 |
| `pauli.py` | Pauli labels like `"XIZ"`: `pauli_multiply`, `paulis_commute`, `weight`, `label_to_xz`, `measure_pauli`, `project_pauli` | 2, 4 | 6, 11 |
| `noise.py` | Pauli channels as dicts: `bit_flip`, `phase_flip`, `depolarizing`, `two_qubit_depolarizing`, `apply_channel` (density matrices), `sample_codes`, `has_x`, `has_z` | 3 | 7 |
| `codes.py` | `StabilizerCode` (lookup decoder over all 4ⁿ Paulis, exact rate, Monte Carlo, statevector encode/measure/recover), `three_qubit_code`, `shor_code`, `steane_code`, `measure_syndrome_with_ancillas`, `pseudo_threshold` | 4, 5 | 8, 9, 10, 13 |
| `stabilizer.py` | Check matrices `[x|z]`: `check_matrix`, `commutation_matrix`, `all_commute`, `is_independent`, `num_logical_qubits`, `logical_operators`, `distance`, `css_check_matrix`, `css_stabilizers` | 5 | 11–13 |
| `clifford.py` | Circuits as `(name, targets)` lists: `random_clifford_circuit`, `final_state`, `record_distribution`, `sample_record` | 6 | 14 |
| `stim_tools.py` | Translation to Stim: `to_stim_circuit`, `memory_circuit`, `sample_logical_failures` | 6 | 14, 15 |
| `tableau.py` | Own small stabilizer (tableau) simulator: class `Tableau` (`apply`, `measure`, `stabilizers`), `run` | 6 | 14 |
| `surface.py` | Rotated surface code: `rotated_layout`, `parity_matrices`, `logical_labels`, `stabilizer_code`, `memory_circuit`, `noise_model_circuit`, `uncorrelated_twin`, `detector_table`, `circuit_counts`, `with_fault`, `detection_probabilities` | 7, 10 | 16, 17, 24 |
| `decoders.py` | `Problem`, `surface_problems`, `LookupDecoder`, `MatchingDecoder` (PyMatching), `UnionFindDecoder` (own), `stim_matching`, `predict`, `count_stim_failures`, `count_paired_failures`, exact fault-set bounds `fault_list`, `fault_set_terms`, `failure_bounds` | 8, 9, 10 | 18, 19, 21, 24 |
| `threshold.py` | Per-shot/per-round conversion, Sinter tasks, `seeded_sweep`, `paired_sweep`, crossing estimators `pair_crossing`, `scaling_fit`, bootstrap | 9, 10 | 22, 23 |
| `experiment.py`, `provenance.py`, `plotting.py` | Pass rules (`summarise`, Bonferroni), results files, run metadata (commit, versions, seed), figure style | 1–10 | 21, 26 |
| `report.py`, `reproduce.py` | Build `REPORT.md` from saved data; reproduce-everything machinery | 11 | 26 |

### 2.2 Other components

| Component | Contents | Notes |
|---|---|---|
| `tests/` | 24 test files, 716 tests | Written before the code they test (per the logs); some exceptions are recorded in `logs/learning_log.md` |
| `scripts/` | 20 experiment scripts + `reproduce_all.py`, `build_report.py`, `mutation_check.py` | Each experiment script has its plan and pass rule in its docstring |
| `results/` | CSV + JSON metadata for every run, raw counts (JSONL/CSV) for the long sweeps | Never to be overwritten (master prompt, section 17) |
| `figures/` | 16 PNG figures, one or more per experiment | |
| `docs/study/` | 12 short study notes, one per phase | Good summaries, but terse for a beginner; the companion expands them |
| `docs/noise_models.md`, `docs/experiment_plan.md` | Noise-model definitions; the Phase 10 plan committed before any Phase 10 code | |
| `logs/` | `experiment_log.md` (every run, plan first), `learning_log.md`, `decisions.md` | The most detailed record of what was done |
| `notebooks/` | `demo_mvp.ipynb` (Phases 0–4), `demo_surface_code.ipynb` (Phases 5–10) | Re-run by `tests/test_notebook.py` |
| `Qiskit_fest_notes/` | Four HTML notes (QFF 2026, Parts 1–4) | Git-ignored (local only); mapped in `05_reference_material/qff_textbook_mapping.md` |
| `scratch/` | Git-ignored: chat PDFs, reproduction output | Not part of the project record |

---

## 3. Research-question map

The repository answers many small questions. Most of them **check the software against known
theory**. Only Phases 9 and 10 ask questions whose answers were not known to the project in
advance. The table separates the two.

| Phase | Question as the repository actually poses it | Kind of question | Evidence | Answer recorded |
|---|---|---|---|---|
| 0 | Do the GF(2) routines and binomial intervals compute what they should? | Software correctness | Tests vs hand cases | Yes |
| 1 | Does the simulated block error rate of repetition and Hamming(7,4) codes match the exact formulas? (E1.1–E1.3) | Reproduce known theory | DERIVED formula + SIMULATED, 1.11×10⁸ shots | Agrees, 0 of 36 points disagree |
| 2 | Does the statevector simulator obey known identities (H² = I, Bell state, Pauli anticommutation)? | Software correctness | Tests | Yes |
| 3 | Do sampled Pauli channels produce the theoretical flip rates? Are the samplers calibrated? (E3.1, E3.2) | Software correctness | SIMULATED | Yes |
| 4 | Does the 3-qubit code follow 3p² − 2p³? Does the Shor code correct every single-qubit error? (E4.1, E4.2) | Reproduce known theory | DERIVED + exhaustive + SIMULATED | Yes; Shor beats a bare qubit below p = 0.1049 (code capacity, this decoder) |
| 5 | Do the Steane code's stabilizers commute and does it correct all single-qubit errors? (E5.1) | Reproduce known theory | DERIVED + SIMULATED | Yes; break-even p = 0.0811 |
| 6 | Do Stim and the project's own simulators agree? (E6.1, E6.2) | Cross-validation of tools | SIMULATED, 300 random circuits | 0 mismatches |
| 7 | Does the own surface-code layout match Stim's circuits; do detector counts and firing rates match derived formulas? (E7.1) | Reproduce known structure | DERIVED + SIMULATED | Yes (2d² − 1 qubits, r(d² − 1) detectors) |
| 8 | Do lookup, MWPM and union-find decoders behave as expected at code capacity, and how do they compare? (E8.1, E8.2) | Implement and compare known algorithms | DERIVED exact counts + SIMULATED | MWPM = minimum-weight lookup on every tested syndrome (d = 3, 5); own union-find is worse |
| **9** | **Under circuit-level noise, where do the logical-error curves of distances 3–11 cross, and does that crossing qualify as a threshold estimate under a rule fixed before the run?** (E9.1–E9.4) | **Project-specific measurement of a known phenomenon** | SIMULATED, 1.28×10⁹ shots + exact bounds at d = 3 | Crossings found but still moving with d; **no threshold claimed** |
| **10** | **On the same shots, does PyMatching's correlated matching fail less often than plain MWPM; does the gain grow with d; is it caused by the X–Z link (control model TWIN)?** (E10.1–E10.5) | **Project-specific comparative experiment** (direction expected from PyMatching's documentation) | SIMULATED, 9.54×10⁸ shots + exact counts at d = 3 | Better from d = 5 on, gain grows with d; worse at d = 3, small p; X–Z link shown for data-qubit noise |
| 11 | Can every number in the report be traced to saved data, and can the experiments be rerun? | Reproducibility engineering | Tests, reproduction run | Quick tier reproduced; full tier never run |

**My reading (HYPOTHESIS about the project's intent, based on `PLAN.md`):** Phases 0–8 are a
verified *learning and tooling* path; Phase 9 is a careful *reproduction attempt* of a known
phenomenon (the surface-code threshold) that ends honestly without a number; Phase 10 is the one
*designed comparative experiment*. Nothing is claimed new to the field, and the report says the
literature was not searched for Phase 10's numbers.

---

## 4. What the evidence supports (credibility summary)

Detailed discussion is in the project explanation, section 6. In brief:

| Claim | Strength of support | Main caveat |
|---|---|---|
| Small-code formulas (3p² − 2p³, Hamming, Shor/Steane counts) | Strong: DERIVED by hand, confirmed by exhaustive enumeration, SIMULATED; re-derived today by `verify_session1.py` | Code-capacity noise only |
| Simulators agree with Stim | Strong for what was compared (states and measurement-record support on 300 random Clifford circuits) | Random circuits are small |
| Surface-code layout and detector counts | Strong (derived formulas, tested on d = 3, 5, 7) | Detection events only in Phase 7 |
| MWPM = minimum-weight lookup at code capacity | Strong for d = 3 and 5 (per-syndrome exhaustive) | Not a statement about circuit-level noise |
| Phase 9 crossing table | Moderate: two samplers agree (0 of 440 disagree), exact check at d = 3 | One seed; intervals statistical only; scaling model rejected (χ²/dof = 86); X vs Z difference unexplained |
| Phase 9 "no threshold claimed" | Strong as a *methodological* conclusion: the pre-set rule's conditions were not met | The rule itself was chosen by the AI builder |
| Phase 10 "correlated better from d = 5 on" | Moderate-strong within the model: 26 of 26 points, paired test, two implementations agree (E10.4) | One seed; d ≤ 11; one noise family; PyMatching internals a black box |
| Phase 10 "worse at d = 3, small p" | Strong: exact enumeration of single faults (DERIVED) + sampled counts inside exact bounds | *Why* PyMatching is fooled is HYPOTHESIS |
| Phase 10 "gain comes from the X–Z link" | Strong for DEP/TWIN data-qubit noise (0 of 9×10⁷ shots differ in TWIN) | No control exists for circuit-level noise |
| Literature comparisons ("around 1%", scaling formula, thresholds 10%/3%) | **UNVERIFIED** (recalled from memory) | You must check these before citing |

---

## 5. Stale statements, contradictions and conflicts found

None of these affects a scientific result. They matter for a fresh session reading the state files.

| # | Where | What it says | What is true today (OBSERVED) | Suggested fix (not applied) |
|---|---|---|---|---|
| 1 | `project-state.md` §8 | "No `CLAUDE.md` exists." | `CLAUDE.md` exists (commit `612364d`, study mode). | Update the line. |
| 2 | `project-state.md` §1 | "48 ahead of `origin/main`. **Nothing has been pushed.**" | `origin/main` = `b7c7b25` (same as local `main`); `origin/study` exists. Work has been pushed. | Update the Git line. |
| 3 | `project-state.md` §8 | "`PLAN.md` contains Kshitij's first name…" | Commit `e528132` removed it; `grep` finds no name in `PLAN.md`. | Delete the item. |
| 4 | `project-state.md` §8 | "PyMatching's `enable_correlations` … seen in the signature only; a candidate for Phase 10." | Phase 10 used it extensively. | Delete or mark as resolved. |
| 5 | `project-state.md` §1 / learning log | "716 passed (about 65 s)" vs "716 passed in 35.08s" | Today: 69.66 s. Timing only. | None needed. |
| 6 | `CLAUDE.md` vs `prompts/learning_companion_master.md` | Study mode: "teach first, then 2–3 questions, **wait for my answers**", "hints before solutions", "ask before assuming". Master prompt: author a full textbook and "do not require my approval after every individual chapter". | Both are your instructions. | **Resolution used here:** the master prompt governs *authoring* (it says so in its section 17); `CLAUDE.md` governs *interactive study sessions*. I kept the spirit of `CLAUDE.md` inside the book: every chapter teaches first and ends with questions; hints come before solutions; full solutions are in separate files, so you can attempt first. I did not modify `src/`, did not commit, and labelled every claim. Tell me if you want a different split. |
| 7 | `README.md`, "What the project found" | "MWPM and an exact lookup table are the same decoder in effect at code capacity." | True for d = 3 and 5 as tested (`REPORT.md` §4.2), not proven in general. | Add "(tested at d = 3 and 5)". |
| 8 | `REPORT.md` §8 / `docs/noise_models.md` | Threshold figures "about 10%, 3%, 0.5–1%" | Recalled, still UNVERIFIED. | Your verification task (Contribution roadmap, item C-class). |

One important *convention* conflict that is not a mistake but will trip you up: **qubit order.**
The repository writes qubit 0 as the **leftmost** bit (`|q0 q1 q2⟩`, see
`src/qec/statevector.py`), like Part 1 of your QFF notes and most textbooks. **Qiskit** (Part 2 of
the QFF notes, section 1.5) writes qubit 0 as the **rightmost** bit. Stim's default is also
different from the repository's (`project-state.md` §4). Volume I, Chapter 5 treats this explicitly.

---

## 6. Missing or unavailable items

- **Nothing named in the master prompt is missing.** All files and folders in its section 4 exist,
  including the four HTML notes (read today by extracting their headings and the text of the
  sections cited in the mapping; their interactive widgets and images were not run or viewed).
- The **"five parts"** mentioned at the start of QFF Part 1 are the five sections of Part 1, not
  five files; there is no missing Part 5.
- The papers in `REPORT.md` §8 were not read by the AI builder (it checked identifiers only), and I
  have not read them either. Every statement attributed to them stays UNVERIFIED in this companion.
- No LaTeX engine is installed (`pandoc` is, at `/opt/homebrew/bin/pandoc`; no `xelatex`,
  `pdflatex`, `lualatex`, `tectonic` or `typst`). PDF generation with rendered mathematics is
  therefore postponed (see `PROGRESS.md`).

---

## 7. Open scientific questions recorded by the repository

From `project-state.md` §7 and `REPORT.md` §6, each of which "would need its own plan":

1. The crossings of the correlated decoder, with fit windows from a new pilot (decision D10.13).
2. Why the X-basis experiment fails more often and crosses at lower p than the Z-basis one.
3. How the crossings depend on the number of rounds (rounds = d was a choice).
4. Whether the gain R of correlated matching keeps growing beyond d = 11, and a derivation of its growth.
5. A second seed (replication) of E10.3; the full reproduction tier.

These feed the Independent Contribution Roadmap (`04_contribution_roadmap/`, Stage 7).
