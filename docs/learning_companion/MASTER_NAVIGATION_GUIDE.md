# Master Navigation Guide: the QEC Learning Companion

*Version 1, 2026-11-26 (integration session 14); session 16: §A, §D and §G point to the contribution roadmap. Written by Claude (Opus 5.5). It assumes you have studied **none** of
the chapters yet. Its job is to tell you where to start, what each chapter needs and gives, which paths through the
27 chapters reach which goal, and when to stop and test yourself. It does not repeat the chapters.*

**Where the facts in this guide come from.**
- Prerequisites (column "Needs" in §B) are copied from each chapter's own section B table, extracted by script and
  checked against the chapters' headings (`docs/learning_companion/verification/qc_integration.py`). They are what the
  chapter *says* it uses, so they are reliable as a reading list. That they are *sufficient* has not been tested on a
  real reader (HYPOTHESIS until you try).
- Difficulty (1 easy to 5 hard), effort and type (E essential, S support) come from [SYLLABUS.md](SYLLABUS.md). The
  effort figures are estimates with about ±50% uncertainty, not measurements.
- Repository names were resolved against the code by the same script.
- QFF = your Qiskit Fall Fest notes. "P1 §2.7" = Part 1, section 2.7. How the two resources fit together is in
  [05_reference_material/QFF_STUDY_GUIDE.md](05_reference_material/QFF_STUDY_GUIDE.md).

**Status, honestly.** All 27 chapters are complete drafts with solutions and verification scripts, and each volume
has a self-review ([Volume I](01_volume_foundations/VOLUME_I_COMPLETION_REPORT.md),
[II](02_volume_advanced_qec/VOLUME_II_COMPLETION_REPORT.md), [III](03_volume_experiments/VOLUME_III_COMPLETION_REPORT.md)).
The same AI wrote the chapters, the checks and the reviews, and **no human expert has read any of it**. A passing
check confirms a number, not the sentence around it. If something confuses you, that is useful evidence: write it
down (see §G).

---

## Contents

- [A. The three volumes and the other parts of the companion](#a-the-three-volumes-and-the-other-parts-of-the-companion)
- [B. Chapter-by-chapter navigation table](#b-chapter-by-chapter-navigation-table)
- [C. Recommended learning order](#c-recommended-learning-order)
- [D. Minimum path: the three-qubit code and a first contribution](#d-minimum-path-the-three-qubit-code-and-a-first-contribution)
- [E. Complete path: surface-code experiments and decoder comparisons](#e-complete-path-surface-code-experiments-and-decoder-comparisons)
- [F. What can be postponed](#f-what-can-be-postponed)
- [G. Checkpoints](#g-checkpoints)
- [H. Reading conventions you will meet everywhere](#h-reading-conventions-you-will-meet-everywhere)

---

## A. The three volumes and the other parts of the companion

| Part | Chapters | Purpose | Repository phases | Effort (estimate) | Ends with |
|---|---|---|---|---|---|
| [Volume I: Foundations](01_volume_foundations/README.md) | 1–10 | From probability and classical codes to qubits, Pauli errors, noise, the three-qubit and Shor codes, and how a logical error rate is measured | 0–4 | 45–65 h | You can derive and simulate the three-qubit code and read experiment E4.1 critically |
| [Volume II: Stabilizer codes, surface codes, decoding](02_volume_advanced_qec/README.md) | 11–19 | The stabilizer language, CSS codes, how Stim simulates, the rotated surface code, detection events, and three decoders | 5–8 | 45–65 h | You can draw the $d = 3$ surface code, explain a detection event, and say what matching does |
| [Volume III: Noise, thresholds, experiments, interpretation](03_volume_experiments/README.md) | 20–27 | Noise models, the statistics of rare failures, thresholds, the two research-style investigations (Phases 9 and 10) read critically, reproducibility, and how to design a follow-up | 9–11 | 35–50 h | You can explain, defend and criticise the conclusions of Phases 9 and 10, and plan a valid follow-up |

Chapters are numbered through all three volumes (Chapter 20 is the first chapter of Volume III). Every chapter has
the same sections: A objectives, B prerequisites, C motivation, D theory (D.1, D.2, …), E worked examples, F visuals,
G repository connections, H misconceptions, I exercises, J summary and readiness checklist, K references, and a
verification record. Solutions are in each volume's `solutions/` folder; try first.

**The other parts.**

| Document | Use it for |
|---|---|
| [00_project_explained/02_understanding_my_qec_project.md](00_project_explained/02_understanding_my_qec_project.md) | What the repository investigated and found, at three levels, with presentation-ready summaries. Read §1, §2, §7.1–7.3 first |
| [00_project_explained/01_repository_audit.md](00_project_explained/01_repository_audit.md) | A map of the repository as it was when the companion started |
| [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md) | The week-by-week plan for Volume I (units of about 4 h), Checkpoints A–C |
| [05_reference_material/QFF_STUDY_GUIDE.md](05_reference_material/QFF_STUDY_GUIDE.md) and [qff_textbook_mapping.md](05_reference_material/qff_textbook_mapping.md) | Which QFF sections to read, when, and which to skip |
| [05_reference_material/glossary.md](05_reference_material/glossary.md) | Every term, with the chapter that defines it |
| [05_reference_material/bibliography.md](05_reference_material/bibliography.md) | Sources, each with its verification status (a verified *record* does not mean the paper was read) |
| [05_reference_material/UNRESOLVED_ISSUES_INDEX.md](05_reference_material/UNRESOLVED_ISSUES_INDEX.md) | Every open question, proposal and unverified claim, by category |
| [04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md](04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md) | Which contributions to do, after which checkpoint, how to verify them, and what you may then claim (session 16) |
| [04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md](04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md) | The evidence catalogue behind the roadmap: every proposal and open question with its evidence and difficulty |
| [CROSS_VOLUME_INTEGRATION_REPORT.md](CROSS_VOLUME_INTEGRATION_REPORT.md) | What was checked across the volumes, what was fixed, what waits for your decision |
| [build/README.md](build/README.md) | The three PDFs and how to rebuild them |
| [verification/README.md](verification/README.md) | The scripts that recompute every number |

**Markdown or PDF?** The Markdown files are the source of truth and render in Obsidian and GitHub. The PDFs
(`docs/learning_companion/build/`, git-ignored, rebuilt on demand) are easier to read on paper. All three were rebuilt on 2026-11-26 (session 15) from the current sources, so
they match the Markdown as of that date; after any later edit, the Markdown is the newer version.

---

## B. Chapter-by-chapter navigation table

"Needs" lists the earlier sections the chapter's own prerequisite table names; a chapter number without a section means
the chapter as a whole. "QFF" gives the Fall Fest sections the chapter relies on (R = Required, S = Supplementary; see
the QFF study guide). Diff. = difficulty for you now (1–5); effort in study hours including exercises.

### Volume I: Foundations (Chapters 1–10)

| Ch | Title | Main concepts | Needs | Repository | QFF | Diff. / effort / type |
|---|---|---|---|---|---|---|
| [1](01_volume_foundations/ch01_probability_and_failure_rates.md) | Errors as random events | independence, binomial distribution, binary symmetric channel, $1-(1-p)^n$, Monte Carlo $\hat p = k/n$, standard error, Wald/Wilson/Clopper–Pearson intervals, seeds | school probability only | `src/qec/stats.py`, `classical.sample_bit_flips` | P2 §5.1 (S) | 2 / 4–6 h / E |
| [2](01_volume_foundations/ch02_repetition_code.md) | The repetition code | majority vote, $P_L = 3p^2 - 2p^3$, break-even, the $(n+1)/2$ rule, parity checks, experiment E1.1 | Ch 1 §D.2–D.3, §D.5–D.7 | `src/qec/classical.py`, `scripts/phase1_classical_mc.py` | — | 2 / 3–5 h / E |
| [3](01_volume_foundations/ch03_gf2_linear_algebra.md) | GF(2) | XOR as addition, weight, Hamming distance, dot product = parity, matrix–vector products, rref, rank, null space, $2^{n-r}$ solutions | Ch 2 §D.7 | `src/qec/gf2.py` | P1 §3.1 (S) | 3 / 5–7 h / E |
| [4](01_volume_foundations/ch04_linear_codes_hamming.md) | Linear codes, Hamming(7,4) | parity-check matrix $H$, generator $G$, syndrome $s = He$, minimum distance, Hamming(7,4), lookup (coset-leader) decoding | Ch 1; Ch 2 §D.7; Ch 3 | `classical.LinearCode`, `classical.hamming_7_4` | P4 §8.3 (S, after) | 3 / 5–7 h / E |
| [5](01_volume_foundations/ch05_qubits_for_qec.md) | Qubits for error correction | amplitudes, Born rule, X basis, global vs relative phase, tensor products, entanglement, **three qubit-ordering conventions**, no-cloning | Ch 1; QFF (R) | `src/qec/statevector.py` | P1 §2, §3.1–3.4, §5.1–5.4; P2 §1.5; P3 §1.5 (R) | 3 / 4–6 h / E |
| [6](01_volume_foundations/ch06_gates_and_paulis.md) | Gates and Pauli operators | Pauli algebra, eigenvalues $\pm1$, Pauli strings (`"ZZI"` = $Z_0Z_1$), counting clashes, measuring a Pauli without measuring qubits, H and CNOT move errors, the $(x\vert z)$ form | Ch 3; Ch 4 §D.3; Ch 5 | `src/qec/pauli.py`, `tests/test_gates.py` | P1 §3.1–3.7; P2 §2.1–2.4, §3.1–3.5 (R); P2 §4.2 (S) | 3 / 5–7 h / E |
| [7](01_volume_foundations/ch07_quantum_noise.md) | Quantum noise | Pauli channels, depolarizing with $p/3$ each, which errors flip which readouts, sampling vs averaging, ⭑ density matrices, two-qubit depolarizing, three levels of noise model, E3.1 | Ch 1; Ch 5 §D.3–D.4; Ch 6 §D.2, §D.8, ⭑ §D.9 | `src/qec/noise.py`, `docs/noise_models.md` | P1 §2.5, P2 §5.1 (S) | 3 / 4–6 h / E |
| [8](01_volume_foundations/ch08_three_qubit_code.md) | The three-qubit bit-flip code | encoder, checks $Z_0Z_1$, $Z_1Z_2$, the code-space projector and its trace, syndrome table, ancilla measurement, logical operators, $3p^2-2p^3$, why it fails under phase flips and depolarizing noise, E4.1 arms A, B, E | Ch 1 §D.7; Ch 2 §D.2–D.3, §D.7; Ch 4 §D.3, §D.7; Ch 5 §D.5–D.7, §D.9; Ch 6 §D.4–D.7, §E; Ch 7 §D.2, §D.4, §D.7 | `codes.three_qubit_code`, `src/qec/codes.py` | P2 §3.5, P3 §1.5, P3 §5.1–5.3 (R) | 3 / 5–7 h / E |
| [9](01_volume_foundations/ch09_shor_code.md) | Phase flips and the Shor code | phase-flip code, concatenation, 8 stabilizers, degeneracy, why correcting $X$, $Y$, $Z$ is enough, 117 of 324 weight-2 failures, break-even 0.1049 (not a threshold) | Ch 3 §D.6–D.7; Ch 5 §D.3–D.4; Ch 6 §D.6–D.7, ⭑ §D.9; Ch 7 §D.2, §D.4; Ch 8 | `codes.shor_code`, `codes.pseudo_threshold` | P2 §2.4 (R); P1 §4, P2 §2.3, §6.1, §6.8 (S) | 4 / 6–8 h / E |
| [10](01_volume_foundations/ch10_measuring_logical_error_rate.md) | Measuring a logical error rate | exact rate from failing counts, two simulation routes, choosing shots, pass rules fixed in advance, exact binomial test, Bonferroni, E4.1 and the E4.2 recheck | Ch 1 §D.1–D.2, §D.5–D.7; Ch 7; Ch 8; Ch 9 | `codes.StabilizerCode`, `src/qec/experiment.py`, `scripts/phase4_logical_error.py` | — | 3 / 4–6 h / E |

### Volume II: Stabilizer codes, surface codes and decoding (Chapters 11–19)

| Ch | Title | Main concepts | Needs | Repository | QFF | Diff. / effort / type |
|---|---|---|---|---|---|---|
| [11](02_volume_advanced_qec/ch11_stabilizer_formalism.md) | The stabilizer formalism | Pauli group, stabilizer groups, code space as joint $+1$ eigenspace, $k = n - m$, syndromes as anticommutation patterns, logical operators, $[[n,k,d]]$ | Ch 3 §D.7; Ch 4 §D.4; Ch 6 §D.2–D.6, §D.8; Ch 8 §D.1–D.5; Ch 9 §D.3–D.6 | `codes.StabilizerCode`, `src/qec/pauli.py` | P1 §5.5, P3 §1.2–1.4 (S) | 4 / 6–8 h / E |
| [12](02_volume_advanced_qec/ch12_check_matrices.md) | Check matrices and the symplectic product | Paulis as $(x\vert z)$ bits, products as XOR, the symplectic product decides commutation, check matrix, independence = rank, logical operators as a null-space problem, distance by search | Ch 3 §D.1–D.8; Ch 4 §D.3; Ch 6 §D.8; Ch 11 §D.3–D.8 | `src/qec/stabilizer.py` | — | 4 / 5–7 h / E |
| [13](02_volume_advanced_qec/ch13_css_and_steane.md) | CSS codes and the Steane code | two classical codes → one quantum code, $H_XH_Z^T = 0$, Steane $[[7,1,3]]$ from Hamming(7,4), separate X/Z decoding, 147 weight-2 failures, break-even 0.0811, E5.1 | Ch 3 §D.6–D.7; Ch 4 §D.1–D.2, §D.5–D.6; Ch 6 §D.7; Ch 9 §D.8; Ch 10 §D.1–D.4; Ch 11 §D.7–D.8; Ch 12 §D.4–D.5 | `codes.steane_code`, `src/qec/stabilizer.py` | — | 3 / 4–6 h / E |
| [14](02_volume_advanced_qec/ch14_stabilizer_simulation.md) | Clifford circuits and stabilizer simulation | why general simulation costs $2^n$, Clifford gates map Paulis to Paulis, Gottesman–Knill, tableau update rules, ⭑ measurement (**Theorem 14.1: certain or 50/50**), how Stim is fast, E6.1, E6.2 | Ch 5 §D.5, §D.7; Ch 6 §D.1, §D.3, §D.6–D.7; Ch 10 §D.4; Ch 11 §D.3, §D.5; Ch 12 §D.1–D.3 | `src/qec/tableau.py`, `src/qec/clifford.py`, `src/qec/stim_tools.py` | P4 §1.9 Task 3 (S) | 4 / 5–7 h / S (L1 enough, but see §F) |
| [15](02_volume_advanced_qec/ch15_stim_language.md) | Stim's language | a Stim circuit line by line, the measurement record, `DETECTOR` and `OBSERVABLE_INCLUDE`, sampling detection events, the detector error model, `decompose_errors`, the generated surface-code circuit | Ch 2; Ch 7 §D.2–D.3, §D.6–D.7; Ch 8 §D.4; Ch 11–13; Ch 14 §D.5–D.7 | `src/qec/stim_tools.py`, `src/qec/surface.py` | — | 3 / 4–6 h / E |
| [16](02_volume_advanced_qec/ch16_rotated_surface_code.md) | The rotated surface code | layout in the repository's coordinates, why X and Z checks commute, $d^2$ data and $d^2-1$ checks, logical operators, a proof that the distance is $d$, the syndrome circuit, CNOT order and hook errors | Ch 3; Ch 6 §D.5–D.7; Ch 8 §D.4; Ch 11 §D.3–D.8; Ch 12 §D.3–D.5; Ch 13 §D.1–D.2, §D.4; Ch 14 §D.2, §D.5–D.6; Ch 15 §D.7 | `surface.rotated_layout`, `surface.parity_matrices`, `surface.logical_labels` | P2 §4.2 (S) | 4 / 6–8 h / E |
| [17](02_volume_advanced_qec/ch17_detection_events.md) | Repeated syndrome extraction and detection events | why rounds repeat, detectors as XORs of measurements, $r(d^2-1)$ detectors, the space-time picture, the observable, E7.1 | Ch 1 §D.7; Ch 7 §D.7; Ch 10 §D.3–D.4; Ch 14 §D.5–D.6; Ch 15 §D.2–D.7; Ch 16 | `surface.memory_circuit`, `surface.detector_table`, `surface.circuit_counts` | — | 4 / 5–7 h / E |
| [18](02_volume_advanced_qec/ch18_decoding_problem.md) | Decoding I | what a decoder gets and returns, degeneracy, minimum weight vs most likely class, every decoder fails on half the patterns, lookup tables and their cost, decoding graphs, separate X/Z decoding | Ch 1 §D.2; Ch 3; Ch 4 §D.3, §D.7; Ch 9 §D.5; Ch 10 §D.1; Ch 11 §D.6–D.7; Ch 12 §D.5–D.6; Ch 13 §D.4–D.5; Ch 16 §D.2–D.5; Ch 17 §D.4 | `decoders.Problem`, `decoders.LookupDecoder`, `decoders.surface_problems` | — | 3 / 4–6 h / E |
| [19](02_volume_advanced_qec/ch19_matching_and_union_find.md) | Decoding II | matching as pairing detection events, weights $\log\frac{1-P}{P}$, boundaries, PyMatching (⭑ blossom), union-find (grow, merge, peel), E8.1, E8.2, speed vs accuracy | Ch 1 §D.7; Ch 10 §D.3–D.4; Ch 15 §D.5–D.6; Ch 17 §D.4; Ch 18 §D.1–D.2, §D.4–D.5 | `decoders.MatchingDecoder`, `decoders.UnionFindDecoder`, `decoders.stim_matching` | — | 4 / 6–8 h / E |

### Volume III: Noise, thresholds, experiments and interpretation (Chapters 20–27)

| Ch | Title | Main concepts | Needs | Repository | QFF | Diff. / effort / type |
|---|---|---|---|---|---|---|
| [20](03_volume_experiments/ch20_noise_models.md) | Noise models revisited | three levels as circuits, Stim's four noise arguments, how one fault spreads, channels → independent mechanisms, DEP and TWIN (Theorem 20.1), what no model includes | Ch 6 §D.7; Ch 7 §D.2–D.3, §D.6–D.7; Ch 15 §D.5–D.6; Ch 16 §D.6; Ch 17 §D.4, §D.6; Ch 19 §D.2, §D.4 (and Ch 21 §D.4 once) | `docs/noise_models.md`, `surface.noise_model_circuit`, `surface.uncorrelated_twin` | — | 3 / 3–5 h / E |
| [21](03_volume_experiments/ch21_monte_carlo_statistics.md) | Monte Carlo statistics for rare failures | the binomial model, Wilson and Clopper–Pearson, the exact binomial test and what a p-value is not, Fisher's test, Bonferroni, pre-registered rules, E3.2, exact bounds from fault sets (E9.1), shot budgets | Ch 1 §D.1–D.3, §D.6–D.8; Ch 7 §D.8; Ch 10 §D.3–D.4; **for §D.8 only:** Ch 15 §D.5, Ch 19 §D.2, §D.4, Ch 20 §D.4 | `src/qec/stats.py`, `src/qec/experiment.py`, `decoders.failure_bounds` | — | 4 / 6–8 h / E |
| [22](03_volume_experiments/ch22_thresholds.md) | Thresholds | the threshold theorem (informal), fan-out as $p^{(d+1)/2}$, why finite curves cross and drift, per shot vs per round, the pair-crossing estimator, scaling fits and $\chi^2$, the bootstrap, pilots and windows | Ch 1 §D.6; Ch 2 §D.4; Ch 17 §D.1; Ch 18 §D.5; Ch 20 §D.1–D.2; Ch 21 §D.1–D.3, §D.8 | `src/qec/threshold.py` | P4 §8.7 (S, as a contrast) | 4 / 6–8 h / E |
| [23](03_volume_experiments/ch23_phase9_critical.md) | Phase 9 read critically | the plan and headline rule D9.16, the figure walked through, the numbers, why no threshold is claimed, what would change the conclusion, the unexplained X-vs-Z gap | Ch 17 §D.6; Ch 20 §D.2; Ch 21 §D.4–D.6, §D.8; Ch 22 | `scripts/phase9_threshold.py`, `results/phase9_threshold.csv`, `figures/phase9_threshold.png` | — | 4 / 4–6 h / E |
| [24](03_volume_experiments/ch24_correlated_matching_paired.md) | Correlated matching and paired comparisons | $Y$ errors link the X and Z problems, correlated matching as a two-pass idea (black box), paired designs, McNemar's test, the ratio $R$ and its interval, designing the TWIN control | Ch 1 §D.6; Ch 7 §D.6; Ch 18 §D.5; Ch 19 §D.4; Ch 20 §D.4–D.5; Ch 21 §D.3, §D.8 | `decoders.count_paired_failures`, `stats.paired_p_value`, `stats.paired_ratio_interval` | — | 4 / 5–7 h / E |
| [25](03_volume_experiments/ch25_phase10_critical.md) | Phase 10 read critically | the plan and its amendments, H0–H5 and their verdicts, the distance-3 exception exactly, growth of $R$ with $d$ (observed; mechanism HYPOTHESIS), crossings outside the window, post hoc checks, limits of generality | Ch 20 §D.5; Ch 21 §D.5–D.6, §D.8; Ch 22 §D.5–D.8; Ch 23 §D.3–D.4; Ch 24 | `docs/experiment_plan.md`, `results/phase10_compare.csv`, `figures/phase10_compare.png` | — | 4 / 4–6 h / E |
| [26](03_volume_experiments/ch26_reproducibility_evidence.md) | Reproducibility, testing and evidence | reproduce vs replicate vs confirm, seeds and provenance, tests first and planted bugs, generated reports, what 716 passing tests do and do not show | Ch 1 §D.9; Ch 14 §D.7; Ch 18; Ch 21 §D.1–D.3, §D.5–D.6; **Ch 23; Ch 25** | `src/qec/reproduce.py`, `src/qec/report.py`, `scripts/mutation_check.py` | — | 2 / 3–4 h / S |
| [27](03_volume_experiments/ch27_designing_followups.md) | Designing follow-up investigations | from open question to plan, variables, baselines and controls, shot budgets, writing a pass rule, worked design A (rounds $\ne d$), worked design B ($R$ beyond $d = 11$) | Ch 21 §D.5–D.6, §D.9; Ch 22 §D.3–D.5, §D.8; Ch 23 §D.3–D.5; Ch 24 §D.3–D.6; Ch 25 §D.1, §D.7; Ch 26 §D.1–D.2 | `project-state.md`, `docs/experiment_plan.md` | — | 4 / 4–6 h / E (for contributions) |

**Two dependencies that the syllabus's graph understated** (found while building this table; recorded in
[SYLLABUS.md](SYLLABUS.md) and the integration report):
1. Chapter 26 needs Chapters 23 and 25, so it is **not** an early "statistics track" chapter. Only Chapter 21 §D.1–D.7
   can be read early (right after Chapter 10).
2. Chapters 15, 16 and 17 all use the *result* of Chapter 14's optional ⭑ §D.5 (Theorem 14.1: a measurement in a
   Clifford circuit is certain or 50/50). Read that theorem's statement even if you skip its proof.

---

## C. Recommended learning order

For a beginner, **the numerical order is the recommended order**; the volumes were written in dependency order. What
the order below adds is *when* to read the QFF notes, *how deep* to go on a first pass, and three small deviations.

**Step 0 — orientation (about 2 h).** Project explanation §1, §2 and §7.1–7.3. Then, in the repository's
virtual environment, `pytest -q` (about 70 s; it should report 716 passed). Write down, in two sentences, what you
think the project is. You will compare this with what you can say after Volume I.

**Step 1 — Volume I in order, with the QFF Required sections interleaved.** Follow the 14 units of
[LEARNING_ROADMAP.md](LEARNING_ROADMAP.md). The QFF reading for each unit is in
[05_reference_material/QFF_STUDY_GUIDE.md](05_reference_material/QFF_STUDY_GUIDE.md) §3. First pass: skip every ⭑
section (§F lists them).

**Step 2 — optional early statistics.** Chapter 21 §D.1–D.7 needs only Chapters 1, 7 and 10. If you like statistics, read it
right after Chapter 10; otherwise read it in order.

**Step 3 — Volume II in order: 11 → 12 → 13 → 14 → 15 → 16 → 17 → 18 → 19.** Chapter 14 can be read at L1 (the idea,
not the algebra) on a first pass, except Theorem 14.1's statement (see §B). Chapters 11 and 12 get noticeably easier
once your linear algebra course reaches rank and null spaces; read them anyway, and revisit their harder parts later.

**Step 4 — Volume III in order: 20 → 21 → 22 → 23 → 24 → 25 → 26 → 27.** Each methods chapter comes before the chapter
that uses it to judge a result (22 before 23; 24 before 25). Do not read 23 or 25 first, even though they are about
"the results": they are built to be read with the methods already in hand.

**Deviations that are safe.**
- Chapter 13's E5.1 discussion (§D.6) and Chapter 19's §D.7 (speed vs accuracy) can wait until after Chapter 19.
- The ⭑ general statement in Chapter 9 §D.6 and Chapter 7's ⭑ density matrices can wait until after your linear algebra course.
- Chapters 26–27 can wait until you start a second, larger contribution.

---

## D. Minimum path: the three-qubit code and a first contribution

**Goal.** Explain and derive the three-qubit code at a whiteboard (Checkpoint B of the roadmap), read one of its
repository experiments, and complete one small contribution you can defend line by line.

**Reading list** (sections named by the chapters' own headings; every item below is named in Chapter 8's or Chapter
10's prerequisite table, or is needed to read those sections):

| # | Read | Why it is on the minimum path |
|---|---|---|
| 1 | Project explanation §1, §2, §7.1–7.3 | Orientation |
| 2 | Chapter 1 §D.1–D.7, §D.9 (skip ⭑ §D.8) | Binomial counting, Monte Carlo, Wilson intervals: used by Chapter 8 §D.6–D.8 and Chapter 10 |
| 3 | Chapter 2 (all core sections) | $3p^2 - 2p^3$ and the syndrome table of three bits (Chapter 8 §D.3, §D.6) |
| 4 | Chapter 3 §D.1–D.4 | Matrix–vector products mod 2, needed for syndromes in Chapter 4 |
| 5 | Chapter 4 §D.1–D.3, §D.7 | $s = He$ and lookup decoding (Chapter 8 §D.3) |
| 6 | QFF Required items 1–9 of the study guide's minimum list | States, gates, tensor products, bit order, no-cloning, phase kickback |
| 7 | Chapter 5 §D.1–D.9 (mostly recap; §D.7 on qubit order is new) | The encoded state, qubit 0 leftmost, no-cloning |
| 8 | Chapter 6 §D.1–D.7, with Examples 6.2 and 6.4 | Pauli strings, the clash rule, measuring $Z_0Z_1$ with an ancilla, CNOT moving errors (Chapter 8 uses both examples) |
| 9 | Chapter 7 §D.1–D.4, §D.7 | Pauli channels, the $p/3$ convention, error weights, the three levels of noise model |
| 10 | Chapter 8 (all) | The three-qubit code itself |
| 11 | Chapter 10 §D.2–D.4, plus §D.1 and §D.5 for the three-qubit rows only | How E4.1 measured and judged a logical error rate. The Shor-code rows of §D.1 and §D.5 need Chapter 9, which is not on this path |

**Effort (estimate):** about 30–45 h for the book items, plus 8–12 h of QFF reading, i.e. roughly 10–14 weeks at 4 h
per week. This is the syllabus's per-chapter estimate scaled to the sections listed; it is a planning figure, not a
measurement. The weeks are an illustration only: no weekly pace is assumed, and progress is counted in checkpoints, not
weeks ([the contribution roadmap](04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md) §1.5).

**What you should then be able to do** (Checkpoint B, [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md)): encoder; why
measuring $Z_0Z_1$ and $Z_1Z_2$ does not collapse $\alpha\lvert000\rangle + \beta\lvert111\rangle$; syndrome table; the
derivation of $3p^2 - 2p^3$; why the code is useless against phase flips; one sentence on what E4.1 checked.

**A first contribution on this path.** *Decided in session 16* (the contribution roadmap, §1 and §5): **P1**, your own three-qubit
simulation compared with E4.1, at Checkpoint B; then **C7** (+ C6), the minimum viable independent contribution (roadmap §1.2), once
you also have Chapter 10 §D.1–D.4 (Checkpoint C recommended). What a first Builder Club review can show is in the roadmap's §1.3. The two candidates as first described here:
- **an independent re-implementation**: your own three-qubit code (Exercise 8.14) or repetition-code experiment
  (Exercise 2.11), written without copying the repository, compared with its saved results (E4.1's three-qubit arms in
  `results/phase4_logical_error.csv`, or E1.1 in `results/phase1_classical_mc.csv`). The roadmap's minimum path item 5
  and the consolidated document's "reserved slot" describe this option;
- **C7**, the missing tolerance in `experiment.summarise`, the consolidated document's recommended first *repository*
  contribution. It needs two extra sections: Chapter 10 §D.4 (already on the path) and Chapter 14 §D.7, read only for
  the context of experiment E6.2.

Nothing on this path requires Volumes II–III.

---

## E. Complete path: surface-code experiments and decoder comparisons

**Goal.** Understand, reproduce in part, and critically interpret the repository's surface-code memory experiments
(Phase 7), decoder comparisons (Phase 8), threshold investigation (Phase 9) and correlated-matching comparison (Phase
10).

The complete path is the minimum path plus the following, in this order. "Core" means the sections the later chapters
cite (§B); the rest of each chapter is recommended but not load-bearing.

| Stage | Read | Core for the experiments | Can be lighter |
|---|---|---|---|
| E1. Finish Volume I | Ch 3 §D.5–D.7; Ch 4 §D.4–D.6; Ch 7 §D.6, §D.8; Ch 9; Ch 10 (all) | Ch 3 §D.6–D.7 (rank, null space), Ch 7 §D.6 (the $X$/$Z$ link inside $Y$, the root of Phase 10), Ch 9 §D.3–D.6, §D.8 (Chapter 13 compares break-even points) | Ch 3 ⭑ §D.8; Ch 9's ⭑ general statement in §D.6 |
| E2. Stabilizer language | Ch 11, 12, 13 | Ch 11 §D.3–D.8; Ch 12 §D.1–D.6; Ch 13 §D.1–D.5 | Ch 11 ⭑ §D.10; Ch 12 §D.7; Ch 13 §D.6 |
| E3. Simulation | Ch 14 (L1), Ch 15 | Ch 14 §D.2, §D.6, §D.7, Theorem 14.1's statement (§D.5); Ch 15 all | Ch 14 §D.4 algebra, ⭑ §D.5 proof |
| E4. The surface code | Ch 16, 17 | Ch 16 §D.2–D.6; Ch 17 §D.1–D.6 | — |
| E5. Decoders | Ch 18, 19 | Ch 18 §D.1–D.5; Ch 19 §D.1–D.6 | Ch 19 ⭑ blossom paragraph, §D.7 |
| E6. Noise and statistics | Ch 20, 21 | Ch 20 §D.1–D.5; Ch 21 §D.1–D.8 | Ch 20 §D.6 until Chapter 25 §D.7; Ch 21 §D.9 until Chapter 27 |
| E7. Phase 9 | Ch 22, then 23 | Ch 22 §D.2–D.8; Ch 23 all | Ch 22 §D.1's history |
| E8. Phase 10 | Ch 24, then 25 | Ch 24 all; Ch 25 all | — |
| E9. Evidence and next steps | Ch 26, 27 | Ch 26 §D.1–D.3, §D.5; Ch 27 for any contribution that runs an experiment | Ch 26 §D.4 |

**Effort (estimate):** the rest of Volume I about 15–20 h, Volume II 45–65 h, Volume III 35–50 h. At 4 h per week (an
illustration, not an assumed pace) this is the better part of a year; with your linear algebra course running alongside, Volume II will go faster in its second
half than in its first.

**Repository activities on this path** (all cheap; none runs a long experiment):
- read the generated circuit `surface.memory_circuit(3, 3, "z")` line by line (Chapter 15 §D.7, Exercise 15.9);
- re-derive one E7.1 row from `results/phase7_detection_rates.csv` (Exercise 17.10);
- re-derive one decoder ratio from `results/phase8_decoders.csv` (Exercise 19.10);
- recompute a crossing from `results/phase9_threshold.csv` with `threshold.pair_crossing` (Exercise 22.10);
- recompute $R$ and its interval for one row of `results/phase10_compare.csv` (Exercise 24.10);
- apply H3's rule to the eight $d = 3$ rows yourself before reading Chapter 25 §D.2 (Exercise 25.4).

**What you will be able to say honestly at the end.** The repository observed drifting crossings and claims no
threshold (SIMULATED; Chapters 22–23); correlated matching beat plain matching from $d = 5$ to $d = 11$ under the
repository's noise models, with an exactly explained exception at $d = 3$ (SIMULATED and DERIVED; Chapters 24–25). The
mechanism of the gain's growth is a HYPOTHESIS, whether the effect sizes are published is unchecked (A5), and nothing
is a hardware result.

---

## F. What can be postponed

**Optional (⭑) sections: skip on a first reading of any path.**

| Section | Revisit when |
|---|---|
| Chapter 1 §D.8, derivation of the Wilson interval | You want to know *why* the interval has its form (any time) |
| Chapter 3 §D.8, vector spaces over GF(2) | Your linear algebra course covers vector spaces |
| Chapter 5 §D.10, a second no-cloning proof | Your course covers inner products |
| Chapter 6 §D.9, why exactly four Pauli matrices | Before Chapter 9 §D.6, if you want the full argument |
| Chapter 7 §D.5, density matrices | After your course covers outer products and traces |
| The ⭑ "general statement" paragraph of Chapter 9 §D.6 (discretisation for any number of qubits) | After your course covers linearity |
| Chapter 11 §D.10, group-theory background | When "group", "generated by" and "normalizer" feel vague |
| Chapter 14 §D.5, measurement in the tableau | The *proof* can wait; Theorem 14.1's *statement* cannot (§B) |
| Chapter 19 §D.4's blossom paragraph | Only if you want to understand PyMatching's inside |
| The "⭑ Harder" exercises of Chapters 2 and 6, and starred exercises elsewhere | After the core exercises |

**Whole chapters, relative to the minimum path (§D):** everything except the items listed there. In particular,
Chapters 9 and 11–27 are not needed for the three-qubit code or for the first contribution candidates.

**Relative to the complete path (§E):** Chapter 12 §D.7, Chapter 13 §D.6, Chapter 19 §D.7 and Chapter 26 §D.4 are not cited
by any later chapter (checked by search), and Chapter 20 §D.6 only by Chapter 25 §D.7 (limits of generality); they can be
read last. Chapter 27 only when you plan an experiment of your own.

**Linear algebra revisits.** These chapters get easier after your course reaches the topic in brackets: 3 and 12
(rank, null space); 5–7 (vectors, matrices, eigenvalues); 9 ⭑ (linearity); 11 (subspaces); 14 ⭑ (as above).

---

## G. Checkpoints

Each checkpoint has four parts: **solve** (exercises, without the solutions file), **inspect** (code or data),
**reproduce** (a stored result, from the raw file), **explain** (out loud or in writing, in your own words, keeping the
qualifications). Record what you got right or wrong in `logs/learning_log.md`; if something in the book was unclear
or seemed wrong, add it to [05_reference_material/open_questions.md](05_reference_material/open_questions.md). Your
reports are the only human check the companion has.

| Checkpoint | After | Solve | Inspect | Reproduce | Explain |
|---|---|---|---|---|---|
| **A** (roadmap) | Ch 4 | Checkpoint A of [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md) | `src/qec/gf2.py`, `classical.hamming_7_4` | Exercise 2.9 or 4.9 (E1.1 rows of `results/phase1_classical_mc.csv`) | Why the Wald interval fails at zero failures |
| **B** (roadmap) | Ch 8 | Exercises 8.6 (by hand, before reading §D.7), 8.12 | `codes.three_qubit_code`, `tests/test_gates.py` | Exercise 8.12 (E4.1 arm A from `results/phase4_logical_error.csv`) | Checkpoint B of the roadmap, at a whiteboard, in 10 minutes |
| **C** (roadmap) | Ch 10 | Exercise 10.11; one of 8.14, 9.13, 10.14 | `src/qec/experiment.py` (how points are judged) | Exercise 10.11 (E4.1 arms C, D) | What the "fast" arms of E4.1 do *not* test; break-even is not a threshold |
| **D** | Ch 13 | One of 11.14, 12.14, 13.13 | `src/qec/stabilizer.py`, `codes.steane_code` | Exercise 13.10 (E5.1 from `results/phase5_steane.csv`) | Why a stabilizer code is described by its checks, not its states; the CSS condition |
| **E** | Ch 17 | Exercise 16.13 or 17.12 | `surface.memory_circuit(3, 3, "z")` printed without noise (Exercise 15.9) | Exercise 17.10 (one E7.1 row) | A detection event in space-time; why there are $r(d^2-1)$ detectors |
| **F** | Ch 19 | Exercise 18.12 or 19.12 | `decoders.MatchingDecoder`, `decoders.UnionFindDecoder` | Exercise 19.10 (E8.1/E8.2 ratio) | Why MWPM pairs detection events; what union-find simplifies |
| **G** | Ch 23 | Exercise 21.12 or 22.12; Exercise 23.11 (a referee report) | `src/qec/threshold.py` | Exercise 22.10 (one crossing) | Why Phase 9 claims no threshold, with the per-shot and per-round crossings in hand |
| **H** | Ch 25 | Exercise 25.4 *before* §D.2; then 24.11 or 25.11 | `decoders.count_paired_failures`, `stats.paired_ratio_interval` | Exercise 24.10 ($R$ for one row) | Phase 10 at Level 3: what was compared, the $d = 3$ exception, what the TWIN control shows, what is HYPOTHESIS |
| **I** | Ch 27 | Exercise 26.10 or 27.10 | `scripts/mutation_check.py` (read, do not run casually: about 9 minutes) | Exercise 26.7 (dry run of the reproduction script) | Reproduce vs replicate vs confirm; what 716 passing tests do not show |

**Contribution gates.** The contribution roadmap ties each contribution to one of these checkpoints: P1 after B, C7 after B plus Chapter 10 §D.1–D.4 (C recommended), B8 (and
C12) after F, B1 after I (its §10 milestone table). Do not start a contribution before its checkpoint.

**Honest-claim check at every checkpoint.** Before you present anything, say which parts are ESTABLISHED (textbook
theory), which are the AI-built repository's SIMULATED results, which you have DERIVED or reproduced yourself, and which
are HYPOTHESIS. "The AI produced it" must never become "I discovered it".

---

## H. Reading conventions you will meet everywhere

| Convention | Meaning | First defined |
|---|---|---|
| Evidence labels | ESTABLISHED, DERIVED, SIMULATED, HYPOTHESIS, UNVERIFIED | [README.md](README.md) |
| Qubit numbering | From Chapter 6 on, qubits are numbered from 0, qubit 0 leftmost: `"ZZI"` = $Z_0Z_1$ (Chapter 2 numbers classical bits 1–3) | Chapter 5 §D.7, Chapter 6 §D.4 |
| Syndrome bit | 1 means the check gave $-1$ | Chapter 6 §D.3 |
| Depolarizing $p$ | some error with probability $p$; $X$, $Y$, $Z$ each $p/3$; two-qubit: each of 15 non-identity Paulis $p/15$ | Chapter 7 §D.2, §D.6 |
| $P_L$ | logical error rate per shot (Chapter 1 writes $p_L$; same quantity) | Chapter 1 §D.5, Chapter 2 |
| Per shot / per round | $s$ for a whole $d$-round experiment, $e$ per round, $s = \frac12(1-(1-2e)^d)$ | Chapter 22 §D.4 |
| Rounds | 0-indexed in formulas ($s_t$), 1-indexed in words | Chapter 17 |
| $R$ | failures of plain matching divided by failures of correlated matching on the same shots ($R > 1$: correlated is better) | Chapter 24 §D.5 |
| Section numbers | "Chapter 9 §D.6" is a heading; for Chapters 5–27 "§9.6" means the same thing; Chapters 1–4 number differently | this guide |
| "(Vol. I)", "(Vol. II)" | in the PDFs: the reference points into another volume's PDF | [build/README.md](build/README.md) |
