# Syllabus: Quantum Error Correction — From Fundamental Concepts to Understanding My Research Prototype

*Stage 3 deliverable. Version 1, 2026-11-25. This is the detailed table of contents for all three
volumes, with dependencies, difficulty, effort, target understanding level and repository
connections. Chapter status lives in [PROGRESS.md](PROGRESS.md); the order in which to study
chapters together with your Qiskit Fall Fest notes is in [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md).*

## How the syllabus was designed

1. **Educational dependency order, not phase order.** Example: the repository builds GF(2) algebra in
   Phase 0 before any code exists, but you need a *reason* to care about matrices mod 2. So the book
   starts with probability and the repetition code (Chapters 1–2) and introduces GF(2) (Chapter 3)
   just before it is used for linear codes (Chapter 4).
2. **Quantum basics only as far as QEC needs them.** Your QFF notes cover introductory quantum
   computing. Chapters 5–6 *recap* those notes with the emphasis QEC needs (Pauli operators,
   multi-qubit notation, measurement of observables like $Z_0Z_1$) and add what the notes do not
   cover (Pauli strings, commutation counting, error propagation through CNOT).
3. **Two tracks inside hard chapters.** Every demanding chapter has a *core* track (what you must
   understand to follow the project) and *optional deeper* sections marked ⭑, which you can skip on
   first reading and revisit after your linear algebra course.
4. **Research interpretation gets its own volume.** Volume III explains *why* Phases 9–10 reached their
   conclusions, which requires statistics and experimental design that are not part of QEC theory
   proper.

## Legend

| Column | Meaning |
|---|---|
| **Type** | **E** essential for understanding the project; **S** useful support; **O** optional/advanced |
| **Diff.** | Difficulty for you now, 1 (easy) to 5 (hard) |
| **Effort** | Rough study hours including exercises (uncertain by ±50%) |
| **Target level** | L1 conceptual, L2 mathematical, L3 implementation, L4 research interpretation (definitions in the roadmap) |
| **LA** | ✔ = this chapter gets noticeably easier after your linear algebra course; revisit then |
| **Repo** | Main files; exact function names are given inside each chapter |

---

## VOLUME I — Foundations of Quantum Error Correction (repository Phases 0–4)

**Goal of the volume:** you can explain, derive and simulate the three-qubit bit-flip code, explain
the Shor code, and read experiment E4.1 critically.

| Ch | Title | Type | Diff. | Effort | Target | LA | Repo |
|---|---|---|---|---|---|---|---|
| 1 | Errors as random events: probability, the binary symmetric channel, and estimating a failure rate | E | 2 | 4–6 h | L2, L3 | | `stats.py`, `classical.sample_bit_flips` |
| 2 | The repetition code: redundancy, majority vote and the first logical error rate | E | 2 | 3–5 h | L2, L3 | | `classical.py`, `scripts/phase1_classical_mc.py`, E1.1 |
| 3 | Arithmetic with bits: GF(2), binary vectors and matrices | E | 3 | 5–7 h | L2, L3 | ✔ | `gf2.py` |
| 4 | Classical linear codes: parity checks, generator matrices, syndromes, distance and the Hamming code | E | 3 | 5–7 h | L2, L3 | ✔ | `classical.LinearCode`, `hamming_7_4`, E1.1 |
| 5 | Qubits for error correction: states, measurement and many-qubit notation | E | 3 | 4–6 h | L1, L2 | ✔ | `statevector.py` |
| 6 | Gates and Pauli operators: the algebra of quantum errors | E | 3 | 5–7 h | L2, L3 | ✔ | `pauli.py`, `statevector.py`, `tests/test_gates.py` |
| 7 | Quantum noise: Pauli channels, depolarizing noise and noise models | E | 3 | 4–6 h | L1, L2 | ✔ (⭑ density matrices) | `noise.py`, `docs/noise_models.md`, E3.1 |
| 8 | The three-qubit bit-flip code | E | 3 | 5–7 h | L2, L3 | | `codes.three_qubit_code`, `measure_syndrome_with_ancillas`, E4.1 |
| 9 | Phase flips, the Shor nine-qubit code, and why correcting Pauli errors is enough | E | 4 | 6–8 h | L1, L2 | ✔ (⭑ discretisation proof) | `codes.shor_code`, E4.1, E4.2 |
| 10 | Measuring a logical error rate: from exact counting to Monte Carlo (experiment E4.1, read critically) | E | 3 | 4–6 h | L3, L4 | | `codes.StabilizerCode`, `experiment.py`, `scripts/phase4_logical_error.py` |

**Volume I total:** about 45–65 hours, i.e. roughly 10–16 weeks at 4 h/week.

### Chapter outlines, Volume I

**Ch 1. Errors as random events.**
1.1 Why probability is the language of noise · 1.2 Independent events and the product rule · 1.3 The
binomial distribution (derived from counting patterns) · 1.4 The binary symmetric channel ·
1.5 "At least one error": $1-(1-p)^n$ and why big systems fail · 1.6 Estimating a probability from
samples: Monte Carlo, $\hat p = k/n$ · 1.7 How wrong can $\hat p$ be? Standard error and the
$1/\sqrt{k}$ rule · 1.8 Confidence intervals: Wald (and its failure at $k=0$), Wilson (⭑ derivation),
Clopper–Pearson · 1.9 Seeds and reproducible randomness · Repository: `stats.wilson_interval`,
`stats.binomial_pmf`, `classical.sample_bit_flips`.
*Postponed to Ch 21:* hypothesis tests, p-values, multiple comparisons.

**Ch 2. The repetition code.**
2.1 Redundancy · 2.2 Encoding and majority vote · 2.3 Deriving $3p^2-2p^3$ · 2.4 When does the code help?
(break-even at $p=1/2$; factorising $p-(3p^2-2p^3)=p(1-p)(1-2p)$) · 2.5 General odd $n$: binomial
tail; the $(n+1)/2$ rule and the slope on a log-log plot · 2.6 Cost: rate $1/n$ · 2.7 Experiment E1.1:
what was simulated and how to read its table · 2.8 Bridge to quantum: why this cannot be copied
directly (preview of Ch 8).

**Ch 3. GF(2).**
3.1 XOR as addition · 3.2 Binary vectors, weight and Hamming distance · 3.3 The dot product mod 2 and
parity · 3.4 Binary matrices and matrix–vector products · 3.5 Systems of equations mod 2 · 3.6 Row
reduction (rref) step by step · 3.7 Rank, independence, null space, counting solutions $2^{n-r}$ ·
3.8 ⭑ Vector spaces over GF(2) (what your LA course will add) · Repository: `gf2.rref`, `rank`,
`nullspace`, `solve`.

**Ch 4. Classical linear codes.**
4.1 Codes as sets of words; rate · 4.2 Parity-check matrix $H$: codewords $= \{c : Hc = 0\}$ ·
4.3 Generator matrix $G$ and encoding · 4.4 Syndromes $s = Hr = He$ · 4.5 Hamming distance and minimum
distance; detecting $d-1$, correcting $\lfloor (d-1)/2\rfloor$ errors · 4.6 Hamming(7,4): syndrome =
position · 4.7 Syndrome decoding with a lookup table (coset leaders) · 4.8 Exact block error rate;
why every weight-2 error defeats Hamming(7,4) · 4.9 Repository walk-through of `LinearCode`.

**Ch 5. Qubits for error correction.**
5.1 States as vectors of amplitudes (recap QFF P1 §2) · 5.2 Measurement and the Born rule; collapse ·
5.3 The X basis $|\pm\rangle$ · 5.4 Global vs relative phase (why $-|1\rangle$ matters inside a
superposition) · 5.5 Two and more qubits: tensor products, $2^n$ amplitudes · 5.6 Entangled states
($\alpha|000\rangle+\beta|111\rangle$ is not three copies) · 5.7 **Qubit ordering conventions:
repository (qubit 0 leftmost) vs Qiskit (qubit 0 rightmost) vs Stim** · 5.8 Measuring one qubit of
many · 5.9 No-cloning (statement and short proof via linearity) · Repository: `statevector.basis_state`,
`apply_gate`, `measure`.

**Ch 6. Gates and Pauli operators.**
6.1 Gates as unitary matrices (recap) · 6.2 The Pauli matrices: $X^2=Y^2=Z^2=I$, $XY=iZ$, anticommutation ·
6.3 Eigenvalues $\pm1$ and Pauli observables · 6.4 Pauli strings on many qubits ($Z_0Z_1$ = `"ZZI"`, qubits numbered from 0),
weight, products, phases · 6.5 Commute or anticommute? Counting clashes · 6.6 Measuring a Pauli
observable without measuring the qubits: projectors $(I\pm P)/2$ · 6.7 H and CNOT as "Pauli
translators": $HXH=Z$, CNOT copies X forward and Z backward (error propagation) · 6.8 The binary
$(x|z)$ form of a Pauli (preview of Ch 12) · Repository: `pauli.pauli_multiply`, `paulis_commute`,
`measure_pauli`, `label_to_xz`, `tests/test_gates.py::test_cnot_copies_x_forward_and_z_backward`.

**Ch 7. Quantum noise.**
7.1 What a quantum error is · 7.2 Pauli channels: bit flip, phase flip, depolarizing; the $p/3$
convention and maximal mixing at $p=3/4$ · 7.3 Which errors flip which measurements (X/Y flip a 0/1
readout; Z/Y flip a $\pm$ readout) · 7.4 Sampling errors vs exact averaging · 7.5 ⭑ Density matrices
and $\rho \mapsto \sum_P p_P\,P\rho P^\dagger$ · 7.6 Two-qubit depolarizing noise and correlated errors ·
7.7 Levels of noise model: code capacity, phenomenological, circuit level · 7.8 Experiment E3.1 ·
Repository: `noise.depolarizing`, `sample_codes`, `apply_channel`, `has_x`, `has_z`.

**Ch 8. The three-qubit bit-flip code.**
8.1 Encoding circuit (two CNOTs) and the code space · 8.2 Parity checks $Z_0Z_1$, $Z_1Z_2$ and why
measuring them does not reveal $\alpha,\beta$ · 8.3 Syndrome table and correction · 8.4 Measuring the
syndrome with ancilla qubits · 8.5 Logical operators $\bar X = XXX$, $\bar Z = ZII \sim ZZZ$ · 8.6
Logical error rate $3p^2-2p^3$ (quantum version) · 8.7 Failure under phase flips and under
depolarizing noise (worse than no code: failing counts 0, 6, 18, 24) · 8.8 Repository walk-through and
experiment E4.1 arms A, B, E.

**Ch 9. Phase flips and the Shor code.**
9.1 The phase-flip code in the $|\pm\rangle$ basis · 9.2 Concatenation: Shor's nine-qubit code ·
9.3 Its eight stabilizers and two logical operators (why logical X is a product of Z's in the
repository) · 9.4 Correcting any single-qubit Pauli error (27 of 27) · 9.5 Degeneracy: different errors,
same correction · 9.6 Why correcting X, Y, Z is enough: discretisation of errors (core argument; ⭑ general
proof via linearity) · 9.7 Failing patterns of weight 2: 117 of 324 · 9.8 Break-even $p = 0.1049$ and
why it is *not* a threshold.

**Ch 10. Measuring a logical error rate.**
10.1 Exact rate from failing-pattern counts $\sum_w N_w (p/3)^w(1-p)^{n-w}$ · 10.2 Two ways to
simulate: full statevector vs "fast" algebraic failure rule, and what each checks · 10.3 Choosing the
number of shots (≈1000 failures) · 10.4 Pass rules fixed in advance; exact binomial test; Bonferroni
(gentle preview of Ch 21) · 10.5 Reading E4.1's table and figure line by line · 10.6 The E4.2 recheck:
how a suspicious point was handled · 10.7 What E4.1 does and does not show.

**Volume I readiness milestone:** you can stand at a whiteboard and derive the three-qubit code's
logical error rate, explain why it fails under depolarizing noise, and walk someone through
`figures/phase4_logical_error.png`.

---

## VOLUME II — Stabilizer Codes, Surface Codes and Decoding (repository Phases 5–8)

**Goal:** you can explain how the surface code works, what detectors are, and what lookup, MWPM and
union-find decoders do, and you can read Phase 7–8 results.

| Ch | Title | Type | Diff. | Effort | Target | LA | Repo |
|---|---|---|---|---|---|---|---|
| 11 | The stabilizer formalism: describing a code by its checks | E | 4 | 6–8 h | L1, L2 | ✔ | `codes.StabilizerCode`, `pauli.py` |
| 12 | Paulis as bits: check matrices and the symplectic product | E | 4 | 5–7 h | L2, L3 | ✔ | `stabilizer.py` |
| 13 | CSS codes and the Steane code | E | 3 | 4–6 h | L2 | ✔ | `stabilizer.css_*`, `codes.steane_code`, E5.1 |
| 14 | Clifford circuits and stabilizer simulation (tableaux, Stim) | S | 4 | 5–7 h | L1 (⭑ L3) | ✔ | `clifford.py`, `tableau.py`, `stim_tools.py`, E6.1, E6.2 |
| 15 | Stim's language: circuits, noise, detectors, observables, detector error models | E | 3 | 4–6 h | L1, L3 | | `stim_tools.py`, `surface.py` |
| 16 | The rotated surface code: layout, checks, logical operators, distance | E | 4 | 6–8 h | L2 | | `surface.rotated_layout`, `parity_matrices`, `logical_labels`, E7.1 |
| 17 | Repeated syndrome extraction and detection events | E | 4 | 5–7 h | L1, L2 | | `surface.memory_circuit`, `detector_table`, `circuit_counts`, E7.1 |
| 18 | Decoding I: the decoding problem, lookup tables and decoding graphs | E | 3 | 4–6 h | L2, L3 | | `decoders.Problem`, `LookupDecoder`, `surface_problems` |
| 19 | Decoding II: minimum-weight perfect matching and union-find | E | 4 | 6–8 h | L1, L3 (⭑ algorithms) | | `MatchingDecoder`, `UnionFindDecoder`, `stim_matching`, E8.1, E8.2 |

**Volume II total:** about 45–65 hours.

### Chapter outlines, Volume II

**Ch 11.** 11.1 Why describe a code by checks instead of states · 11.2 The Pauli group on $n$ qubits ·
11.3 Stabilizer groups: commuting, $-I$ excluded, generators · 11.4 Code space as the joint $+1$
eigenspace · 11.5 Counting: $n$ qubits, $n-k$ independent generators, $k$ logical qubits · 11.6 Syndromes as
anticommutation patterns · 11.7 Logical operators (commute with all stabilizers, not in the group) ·
11.8 Distance and $[[n,k,d]]$ notation · 11.9 Revisiting the 3-qubit and Shor codes · ⭑ 11.10 Group-theory
background.

**Ch 12.** 12.1 Pauli ↔ $(x|z)$ bit vectors (dropping phases) · 12.2 Products become XOR · 12.3 The
symplectic product $x_1\cdot z_2 + z_1\cdot x_2$ decides commutation (derived) · 12.4 The check matrix;
commutation test $H\Lambda H^T = 0$ · 12.5 Independence = rank over GF(2) · 12.6 Finding logical operators as a
null space problem · 12.7 Computing distance by search · Repository: `stabilizer.check_matrix`,
`commutation_matrix`, `is_independent`, `num_logical_qubits`, `logical_operators`, `distance`.

**Ch 13.** 13.1 Building quantum codes from two classical codes · 13.2 The condition $H_X H_Z^T = 0$ ·
13.3 Steane $[[7,1,3]]$ from Hamming(7,4) · 13.4 Decoding X and Z errors separately · 13.5 Failing counts
(147 of weight 2) and break-even 0.0811 · 13.6 E5.1.

**Ch 14.** 14.1 Why a general quantum simulator needs $2^n$ numbers · 14.2 Clifford gates map Paulis to
Paulis · 14.3 Tracking stabilizers instead of amplitudes (Gottesman–Knill, ESTABLISHED) · 14.4 The tableau
and updates for H, S, CNOT · 14.5 ⭑ Measurement in the tableau · 14.6 Stim: what it simulates and why it
is fast (frame simulation, at a conceptual level) · 14.7 E6.1, E6.2: what "agreement" was tested ·
Repository: `tableau.Tableau`, `clifford.random_clifford_circuit`, `stim_tools.to_stim_circuit`.

**Ch 15.** 15.1 A Stim circuit, line by line (R, H, CX, M, MR, DEPOLARIZE1/2, X_ERROR) · 15.2 The
measurement record · 15.3 DETECTOR and OBSERVABLE_INCLUDE · 15.4 Sampling detection events · 15.5 The
detector error model: fault mechanisms, probabilities, detectors, observables · 15.6 Graph-like
errors and `decompose_errors` · 15.7 Reading `stim.Circuit.generated("surface_code:rotated_memory_z", ...)`.

**Ch 16.** 16.1 Why a family of codes on a grid · 16.2 Rotated layout for $d=3$ (coordinates as in the
repository) · 16.3 X- and Z-type checks; why they commute (shared qubits are even) · 16.4 Counting:
$d^2$ data, $d^2-1$ checks, 1 logical qubit · 16.5 Logical operators along a row/column; distance $d$ ·
16.6 The syndrome-extraction circuit and CNOT order (hook errors; fault distance $d$ vs $(d+1)/2$, checked with Stim in companion session 3, open question A10) ·
16.7 Phase 7 checks.

**Ch 17.** 17.1 Noisy measurements force repetition · 17.2 From measurements to detectors (comparing
rounds) · 17.3 Detector counts $r(d^2-1)$ and the time-slice table · 17.4 Space-time picture: data error =
two neighbouring events in space; measurement error = two events in time · 17.5 The observable ·
17.6 E7.1: detector firing rates under Stim's four noise settings.

**Ch 18.** 18.1 Decoder input/output; success = correction × error is a stabilizer · 18.2 Minimum weight vs
most likely vs optimal (degeneracy) · 18.3 Lookup tables and their exponential cost · 18.4 The decoding
graph: nodes = checks (+ boundary), edges = single errors · 18.5 Decoding X and Z separately; the
cost of ignoring Y (E8.1 full-lookup comparison).

**Ch 19.** 19.1 Matching: pairing detection events · 19.2 Weights $\log\frac{1-P}{P}$ and "most likely set
of errors" · 19.3 Boundaries · 19.4 MWPM in practice: PyMatching (⭑ blossom algorithm idea) · 19.5 Union-find:
cluster growth, merging, peeling (essential idea vs repository implementation details) · 19.6 E8.1 and
E8.2: what the comparison shows; why the repository's union-find is worse (no weighted growth) ·
19.7 Speed–accuracy trade-offs.

**Volume II readiness milestone:** you can draw the $d=3$ rotated surface code, mark its checks and
logical operators, explain a detection event in space-time, and explain why MWPM pairs events.

---

## VOLUME III — Noise, Thresholds, Computational Experiments and Research Interpretation (Phases 9–11)

**Goal:** you can explain, defend and critique the conclusions of Phases 9 and 10, and design a valid
follow-up experiment.

| Ch | Title | Type | Diff. | Effort | Target | LA | Repo |
|---|---|---|---|---|---|---|---|
| 20 | Noise models revisited: code capacity, phenomenological, circuit level; DEP and TWIN | E | 3 | 3–5 h | L1, L2 | | `docs/noise_models.md`, `surface.noise_model_circuit`, `uncorrelated_twin` |
| 21 | Monte Carlo statistics for rare failures: intervals, tests, multiple comparisons, exact bounds | E | 4 | 6–8 h | L2, L4 | | `stats.py`, `experiment.py`, `decoders.failure_bounds`, E3.2, E9.1 |
| 22 | Thresholds: theory, finite-size crossings, per shot vs per round, fits and the bootstrap | E | 4 | 6–8 h | L2, L4 | | `threshold.py`, E9.2, E9.4 |
| 23 | The Phase 9 investigation, read critically | E | 4 | 4–6 h | L4 | | `scripts/phase9_threshold.py`, E9.3, `figures/phase9_threshold.png` |
| 24 | Correlated errors, correlated matching and paired comparisons | E | 4 | 5–7 h | L1, L2, L4 | | `decoders.count_paired_failures`, `stats.paired_p_value`, `paired_ratio_interval` |
| 25 | The Phase 10 investigation, read critically | E | 4 | 4–6 h | L4 | | `docs/experiment_plan.md`, E10.1–E10.5 |
| 26 | Reproducibility, testing and what evidence means | S | 2 | 3–4 h | L4 | | `reproduce.py`, `report.py`, `scripts/mutation_check.py` |
| 27 | Designing follow-up investigations | E (for contributions) | 4 | 4–6 h | L4 | | `project-state.md` §7 |

**Volume III total:** about 35–50 hours.

### Chapter outlines, Volume III

**Ch 20.** 20.1 Three levels and what each assumes · 20.2 Stim's four noise parameters · 20.3 How a single
fault spreads (hook errors revisited) · 20.4 Fault mechanisms and the detector error model · 20.5 DEP and TWIN:
same marginal rates, different correlations (derivation) · 20.6 What none of the models include (leakage,
coherent errors, crosstalk).

**Ch 21.** 21.1 Shots, failures, the binomial model · 21.2 Intervals revisited (Wilson, Clopper–Pearson; when
each is used in the repo) · 21.3 Hypothesis tests: exact binomial, p-values, what they do *not* mean · 21.4
Two-sample tests (Fisher) · 21.5 Multiple comparisons and Bonferroni · 21.6 Pre-registered pass rules and the
follow-up trigger · 21.7 Sampler calibration (E3.2) · 21.8 Exact bounds from fault sets (E9.1): lower bound from
≤3 faults, upper bound from the tail · 21.9 How many shots: cost vs precision.

**Ch 22.** 22.1 The threshold theorem (informal statement; ESTABLISHED, historical references UNVERIFIED) ·
22.2 Why curves fan out: $p^{(d+1)/2}$ · 22.3 Why they cross; finite-size drift · 22.4 Per shot vs per
round (derivation of $s=\frac12(1-(1-2e)^d)$) · 22.5 Pair-crossing estimator · 22.6 Scaling fits and
$\chi^2$ (form UNVERIFIED) · 22.7 Bootstrap intervals and their calibration (E9.4) · 22.8 Pilots and
windows chosen before data.

**Ch 23.** 23.1 The plan and the headline rule (D9.16) · 23.2 Figure walk-through · 23.3 The numbers ·
23.4 Why no threshold is claimed · 23.5 What would change the conclusion (larger $d$, different rounds) ·
23.6 Unexplained: X vs Z basis · 23.7 Exercises on the raw data.

**Ch 24.** 24.1 Y errors link the X and Z problems · 24.2 Correlated matching as a two-pass idea (black box;
reference UNVERIFIED) · 24.3 Paired designs and why they are powerful · 24.4 McNemar's test (derived) ·
24.5 The ratio $R$ and its delta-method interval (derived) · 24.6 Control experiments: designing TWIN.

**Ch 25.** 25.1 The plan and its amendments · 25.2 Hypotheses H0–H5 and their verdicts · 25.3 The distance-3
exception, exactly · 25.4 Growth of $R$ with $d$ (observed; mechanism HYPOTHESIS) · 25.5 Crossings outside the
window: why they were not re-estimated · 25.6 Post hoc checks E10.4, E10.5 · 25.7 Limits of generality.

**Ch 26.** 26.1 Reproduce vs replicate vs confirm · 26.2 Seeds, provenance, clean commits · 26.3 Tests first;
planted bugs (mutation testing) · 26.4 Generated reports · 26.5 What 716 passing tests do and do not show.

**Ch 27.** 27.1 From open question to plan · 27.2 Choosing variables, baselines, controls · 27.3 Shot budgets
from the cost guide · 27.4 Writing a pass rule · 27.5 Worked design: rounds ≠ $d$ (Phase 9 follow-up) ·
27.6 Worked design: $R$ beyond $d=11$, or a literature check.

---

## Appendices and reference material

| Item | Contents | Status |
|---|---|---|
| ~~A. Mathematics refresher~~, ~~B. Python for this repository~~ | Replaced by the mapping below (session 15, the student's decision): every planned topic is already taught | not written, by decision (D13) |
| C. Solutions | One file per chapter, in each volume's `solutions/` folder | written with each chapter (27 files) |
| Glossary | `05_reference_material/glossary.md` | v2.1, all 27 chapters |
| Bibliography | `05_reference_material/bibliography.md` | updated through Volume III; verification status per entry |
| QFF mapping | `05_reference_material/qff_textbook_mapping.md` | v1.1; study sequence in `05_reference_material/QFF_STUDY_GUIDE.md` |
| Open questions | `05_reference_material/open_questions.md` | living; index in `05_reference_material/UNRESOLVED_ISSUES_INDEX.md` |

### Refresher material: where the planned appendix topics are taught

*Replaces the planned Appendices A and B (decision of 2026-11-26, open item D13). Inspected in session 15; details in
[CROSS_VOLUME_INTEGRATION_REPORT.md](CROSS_VOLUME_INTEGRATION_REPORT.md) §11. In the PDFs, "Appendix A/B/C" means
solutions, glossary and bibliography.*

| Topic | Where to learn or revise it |
|---|---|
| Complex numbers, phase | QFF P1 §2.1; Chapter 5 §D.1, §D.4 |
| Vectors, kets, inner products, Born rule | QFF P1 §2.2–2.4, §2.7; Chapter 5 §D.1–D.2 |
| Matrices acting on vectors; matrix products | QFF P1 §3.1; Chapter 6 §D.1; over GF(2): Chapter 3 §D.4 |
| Eigenvalues and eigenvectors | QFF P1 §3.5–3.6; Chapter 6 §D.3 |
| Tensor products | QFF P1 §5.2; Chapter 5 §D.5 |
| Unitary vs Hermitian; projectors $(I \pm P)/2$ | QFF P1 §3.7; Chapter 6 §D.1, §D.3, §D.6 |
| **Trace** (sum of the diagonal; trace of a projector = dimension of its space) | Chapter 8 §D.1 (definition and worked mini-example); Chapter 11 §D.5 (traces of Pauli strings) |
| Rank, null space, linear independence (mod 2) | Chapter 3 §D.6–D.8; Chapter 12 §D.5–D.6 |
| Formula sheet for quick revision | QFF P1 §6.4 |
| NumPy arrays and dtypes | assumed background (basic Python and NumPy); every chapter's code examples |
| `uint8` arithmetic pitfalls | Chapter 3 §G ("A NumPy pitfall the repository met") |
| Random generators and seeds | Chapter 1 §D.9 and Example 1.4; Chapter 26 §D.2 |
| Reading the repository's tests | every chapter's §G; Chapter 26 §D.3 |
| Running the code (`.venv`, `pytest -q`) | [LEARNING_ROADMAP.md](LEARNING_ROADMAP.md) Unit 0; [MASTER_NAVIGATION_GUIDE.md](MASTER_NAVIGATION_GUIDE.md) §C, Step 0 |

---

## Dependency graph

```mermaid
flowchart TD
    C1[1 Probability] --> C2[2 Repetition code]
    C2 --> C3[3 GF2]
    C3 --> C4[4 Linear codes]
    C1 --> C5[5 Qubits]
    C5 --> C6[6 Paulis]
    C6 --> C7[7 Noise]
    C2 --> C8[8 Three-qubit code]
    C6 --> C8
    C7 --> C8
    C8 --> C9[9 Shor code]
    C9 --> C10[10 Measuring logical error]
    C1 --> C10
    C9 --> C11[11 Stabilizer formalism]
    C3 --> C12[12 Check matrices]
    C11 --> C12
    C4 --> C13[13 CSS and Steane]
    C12 --> C13
    C11 --> C14[14 Clifford simulation]
    C14 --> C15[15 Stim language]
    C13 --> C16[16 Surface code]
    C15 --> C17[17 Detection events]
    C16 --> C17
    C16 --> C18[18 Decoding I]
    C17 --> C18
    C18 --> C19[19 Decoding II]
    C7 --> C20[20 Noise models]
    C17 --> C20
    C10 --> C21[21 Statistics]
    C19 --> C22[22 Thresholds]
    C20 --> C22
    C21 --> C22
    C22 --> C23[23 Phase 9]
    C19 --> C24[24 Correlated matching]
    C21 --> C24
    C24 --> C25[25 Phase 10]
    C23 --> C25
    C21 --> C26[26 Reproducibility]
    C25 --> C27[27 Follow-ups]
    C26 --> C27
```

Two shortcuts are allowed: **Chapter 14 (stabilizer simulation) can be read at L1 only** (its ⭑
sections are optional), and **Chapters 1, 21 and 26 form a statistics track** that can be read in
parallel with the QEC chapters.

> **Integration correction (2026-11-26, session 14).** This graph was planned before the chapters were written. The
> chapters' own prerequisite tables (section B) were compared with it, and two statements above are too strong:
> - the "statistics track" holds only for **Chapter 21 §D.1–D.7** (they need Chapters 1, 7 and 10). Chapter 21 §D.8
>   needs Chapters 15, 19 and 20, and **Chapter 26 needs Chapters 21, 23 and 25**, so it cannot be read early;
> - Chapter 14 at L1 is enough for Chapters 15–17, but they cite §D.2, §D.5, §D.6 and §D.7 (Chapter 15: §D.5–D.7;
>   Chapter 16: §D.2, §D.5, §D.6; Chapter 17: §D.5–D.6; Chapter 26: §D.7). §D.5 is marked ⭑ (optional), yet Chapters
>   15–17 all use its **result**: a measurement in a Clifford circuit is either certain or 50/50. Read that theorem
>   statement even on an L1 pass; its proof can wait.
>
> The graph also leaves out edges that the chapters use (e.g. 10 → 13, 14, 17, 18, 19; 14, 15 → 16; 20 → 21, 24;
> 23, 25 → 26). The verified prerequisite chains are in [MASTER_NAVIGATION_GUIDE.md](MASTER_NAVIGATION_GUIDE.md) §B.

---

## Prerequisite gap analysis

What the project assumes, what your QFF notes cover, what this book must add.

| Prerequisite | Needed for | Covered by QFF notes? | Gap filled in |
|---|---|---|---|
| Probability: independence, binomial distribution | Everything quantitative | No | Ch 1 |
| Statistics: intervals, tests, multiple comparisons, bootstrap | Reading any experiment; Phases 9–10 | No (QFF P4 §8 has a parity-based error check for QKD, not statistics) | Ch 1, 10, 21, 22, 24 |
| Binary arithmetic, XOR, parity | Codes, syndromes | Partly (P3 §5.4, P4 §8.3 use parity) | Ch 3 |
| Matrices mod 2, rank, null space | Linear codes, check matrices | No | Ch 3, 12 |
| Complex numbers, kets, inner products, Born rule | Quantum states | Yes, well (P1 §2) | Ch 5 recap only |
| Tensor products, multi-qubit states | Codes on many qubits | Yes (P1 §5.2, P3 §1.1) | Ch 5 recap + conventions |
| Qubit-order conventions | Reading the code | Qiskit's only (P2 §1.5); the repo uses the opposite | **Ch 5 §5.7** |
| Unitary gates, H, X, Y, Z, CNOT | Encoding and syndrome circuits | Yes (P1 §3, P2 §2–3) | Ch 6 recap |
| Eigenvectors, Hermitian = observable, measuring Z gives ±1 | Stabilizers as measurements | Yes, at the right level (P1 §3.5–3.6) | Ch 6 extends to $Z_0Z_1$ |
| Pauli algebra: products, anticommutation, Pauli strings | All of QEC | Partly (matrices only, P1 §3.1, P2 §2.2) | **Ch 6** |
| Measuring multi-qubit observables with an ancilla | Syndrome extraction | Indirectly (P3 §5 phase kickback; P3 §5.4 parity phase) | Ch 6, 8 |
| Error propagation through CNOT | Circuit-level noise, hook errors | No | Ch 6 §6.7, Ch 16, 20 |
| No-cloning | Why QEC is hard | Yes (P3 §1.5) | Ch 5 recap |
| Noise as random Pauli errors; channels | Noise models | Only qualitatively (P2 §5.1) | **Ch 7** |
| Density matrices | ⭑ exact channel action | No | Ch 7 ⭑ (optional) |
| Group theory (subgroups, generators) | Stabilizer formalism | No | Ch 11 (just enough) |
| Graph algorithms: matching, union-find | Decoders | No (you may know union-find from competitive programming) | Ch 19 |
| Python, NumPy | Reading the repository | Partly (Qiskit code in P2–P4) | In-chapter code notes; App. B |
| Stim/PyMatching/Sinter APIs | Phases 6–10 | No | Ch 15, 19, 22 |
| Algorithms (Deutsch–Jozsa, Grover, QFT, QPE, Shor's algorithm), QKD | Not needed for this project | Yes | Not used; see mapping for what to skip |

**Linear algebra course alignment (4–6 months).** The book never assumes the course, but these
chapters become easier with it: 3 and 12 (rank, null space, but over GF(2): your course will work over
the real numbers, and the row-reduction steps are the same except that $1+1=0$); 5–7 (vectors, matrices,
eigenvalues); 9 ⭑ (linearity argument); 11 (subspaces); 14 ⭑. Revisit their ⭑ sections around the end of
your course.
