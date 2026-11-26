# Integrated learning roadmap (textbook + Qiskit Fall Fest notes + repository)

*Version 1, 2026-11-25. Read this after the master [README.md](README.md). Chapter contents are in
[SYLLABUS.md](SYLLABUS.md); the section-by-section QFF mapping is in
[05_reference_material/qff_textbook_mapping.md](05_reference_material/qff_textbook_mapping.md).*

*Version 1.1 (2026-11-26, integration session 14). Now that all three volumes exist, the chapter-by-chapter
navigation, the verified prerequisite chains and the learning paths through Volumes II–III are in
[MASTER_NAVIGATION_GUIDE.md](MASTER_NAVIGATION_GUIDE.md); this file keeps the week-by-week Volume I plan. Corrected in
v1.1: the minimum path now includes four sections that Chapter 8's prerequisite table names (it skipped them);
Checkpoint B numbers qubits from 0, like the book; Unit 14 points to the existing contribution shortlist; the
statistics unit no longer places McNemar's test in Chapter 21 (it is in Chapter 24).*

*Version 1.2 (2026-11-26, session 16): Unit 14 and minimum-path item 5 now point to the contribution roadmap (P1 at Checkpoint B,
C7 from Checkpoint B plus Chapter 10 §D.1–D.4, Checkpoint C recommended). Same session, at the student's request: no weekly pace is assumed. Read a "unit" as about 4 hours of study,
however many weeks it takes; the week counts below are illustrations. For a first review with less time than the minimum path
needs, the contribution roadmap's §1.3 gives a smaller core ([04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md](04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md)).*

## Where to start (today)

1. Read [00_project_explained/02_understanding_my_qec_project.md](00_project_explained/02_understanding_my_qec_project.md),
   **sections 1, 2 and 7.1–7.3 only** (about 1.5 hours). Do not worry about the rest yet.
2. In a terminal: `source .venv/bin/activate && pytest -q` (about 70 s). You should see
   `716 passed`. This is your first "I ran it myself".
3. Start **Unit 1** below: textbook Chapter 1.

You do not need to finish the QFF notes first. They are interleaved below, at the point where the
book needs them.

## Understanding levels used throughout

| Level | Name | You can… | Example (three-qubit code) |
|---|---|---|---|
| **L1** | Conceptual | explain the idea correctly in words | "Two parity checks locate one flipped qubit without reading the data." |
| **L2** | Mathematical | solve basic problems and derive key results | Derive $3p^2 - 2p^3$; compute the syndrome of $X_2$. |
| **L3** | Implementation | explain or implement the algorithm | Write a Monte Carlo simulation of the code and check it against the formula. |
| **L4** | Research | critically interpret experimental findings | Explain what E4.1 does and does not show, and why the E4.2 recheck was needed. |

You are **not** expected to reach L4 everywhere. The targets per chapter are in the syllabus. The
priority is deep mastery of a few things (the three-qubit code, the surface-code picture, and the
logic of Phases 9–10) over shallow familiarity with everything.

## Pace

Designed for **3–5 hours per week**. A "unit" is about one week at 4 h. If a week is busy (exams,
contests), skip the week; do not skim. Each unit ends with a small self-check; checkpoints are
bigger.

**Two tracks in Volume I.** *Track A* is the book. *Track B* is the QFF reading, timed so that it is
finished before the book chapter that needs it. During Units 1–4 (classical, no quantum mechanics
needed), use Track B as light reading on days when you do not want to do maths.

---

## Volume I schedule (about 14 units)

| Unit | Track A: book | Track B: QFF reading (Required only) | Repository activity | Self-check |
|---|---|---|---|---|
| 0 | Project explanation §1, §2, §7.1–7.3 | P2 §5.1 (noise), P2 §5.3 "Error mitigation versus error correction" | Run `pytest -q` | Can you say the one-sentence description honestly? |
| 1 | **Ch 1** Probability (all core sections) | P1 §2.1–2.2 (complex numbers, kets) | Run the Ch 1 code snippets | Ch 1 readiness checklist |
| 2 | **Ch 2** Repetition code | P1 §2.3–2.4, §2.7 (bras, inner products, Born rule) | Read `src/qec/classical.py` lines 143–190; look at `results/phase1_classical_mc.csv` | Derive $3p^2-2p^3$ on paper without looking |
| 3 | **Ch 3** GF(2) (core); ⭑ optional | P1 §3.1–3.4 (gates, unitary, interference, phase) | `gf2.rref` on your own matrices | Row-reduce a 3×5 matrix mod 2 by hand, check with code |
| 4 | **Ch 4** Linear codes, Hamming(7,4) | P1 §5.1–5.4 (tensor product, Bell state); P2 §1.5 (bit order) | `classical.hamming_7_4()` in a Python shell | **Checkpoint A** (below) |
| 5 | **Ch 5** Qubits for QEC (mostly recap; §5.7 conventions is new) | P3 §1.5 (no-cloning) | `statevector.basis_state`, `apply_gate` | Write $\lvert 01\rangle$ in the repo's and Qiskit's conventions |
| 6 | **Ch 6** §6.1–6.5 (Pauli algebra) | P1 §3.5–3.7 (eigenvectors, Hermitian = measurement); P2 §2.1–2.2, §2.4 | `pauli.pauli_multiply`, `paulis_commute` | Do $XZIY$ and $ZXYI$ commute? (count clashes) |
| 7 | **Ch 6** §6.6–6.8 (measuring Paulis; CNOT propagation) | P2 §3.1–3.3, §3.5 (CNOT, Bell, GHZ) | Read `tests/test_gates.py::test_cnot_copies_x_forward_and_z_backward` | Ch 6 checklist |
| 8 | **Ch 7** Noise | — | `noise.depolarizing(0.3)`, `sample_codes`; look at `figures/phase3_channel_statistics.png` | Why does depolarizing($p$) flip a 0/1 readout with probability $2p/3$? |
| 9 | **Ch 8** §8.1–8.5 (three-qubit code) | P3 §5.1–5.3 (phase kickback) | `codes.three_qubit_code()`; `syndrome_of("IXI")` | Build the syndrome table from memory |
| 10 | **Ch 8** §8.6–8.8 + exercises | — | Read `scripts/phase4_logical_error.py` docstring; `figures/phase4_logical_error.png` | **Checkpoint B** (below) |
| 11 | **Ch 9** §9.1–9.5 (phase flips, Shor code) | (Supplementary: P1 §4.4, P2 §2.3 rotations) | `codes.shor_code()`; `count_failing_patterns_by_weight()` | Why is the Shor code's logical X a product of Z's? |
| 12 | **Ch 9** §9.6–9.8 (discretisation, break-even) | (Supplementary: P2 §6.1, §6.8) | `codes.pseudo_threshold` | Explain "break-even is not a threshold" |
| 13 | **Ch 10** Measuring a logical error rate | — | E4.1 table in `logs/experiment_log.md`; E4.2 | Explain E4.1's caveat 1 and how E4.2 resolved it |
| 14 | Review, Volume I exercises you skipped | — | **First contribution**: C7 (+ C6), as recommended by [04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md](04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md) §8.1 | **Checkpoint C** (below) |

### Checkpoint A (after Unit 4): classical error correction

Without notes: (1) derive the failure probability of the 3-bit repetition code; (2) write the
parity-check matrix of Hamming(7,4) and decode `0110111`; (3) explain what a Wilson interval is for
and why the Wald interval fails at zero failures; (4) state what the rank of $H$ tells you about the
code. If you cannot do two of these, repeat the weakest chapter's exercises before going on.

### Checkpoint B (after Unit 10): the three-qubit code = minimum for a project review

At a whiteboard, in 10 minutes: encoding circuit; why measuring $Z_0Z_1$ and $Z_1Z_2$ does not
collapse $\alpha\lvert000\rangle+\beta\lvert111\rangle$; syndrome table; derivation of $3p^2-2p^3$;
why the code is useless against phase flips; one sentence on what experiment E4.1 checked. Record
yourself or explain it to a friend.

### Checkpoint C (after Unit 14): Volume I complete

All of Checkpoint B, plus: the Shor code's structure, why correcting X, Y and Z is enough, the meaning
of the break-even point 0.1049 and its conditions, and a critique of E4.1 (what the "fast" arms do
*not* test). Then start your first independent contribution.

---

## Volumes II and III (outline schedule)

*Written before Volumes II–III existed. The unit numbers below remain a reasonable pace; the verified prerequisite
chains, the learning paths and the checkpoints for these chapters are in
[MASTER_NAVIGATION_GUIDE.md](MASTER_NAVIGATION_GUIDE.md) §B, §E and §G.*

| Units | Chapters | QFF supplementary | Milestone |
|---|---|---|---|
| 15–17 | Ch 11 (stabilizers), Ch 12 (check matrices) | P1 §5.5, P3 §1.2–1.4 (Bell states as stabilizer states) | Compute a code's $k$ from its check matrix |
| 18 | Ch 13 (CSS, Steane) | — | — |
| 19–20 | Ch 14 (L1 only on first pass), Ch 15 (Stim) | P4 §1.9 Task 3 (stabilizer simulator in Qiskit) | Read a Stim circuit line by line |
| 21–23 | Ch 16 (surface code), Ch 17 (detection events) | P2 §4.2 (Hadamards reverse a CNOT) | Draw $d=3$ code with checks and logicals |
| 24–26 | Ch 18–19 (decoders) | — | Explain MWPM on a small example; **Checkpoint D** |
| 27 | Ch 20 (noise models) | — | — |
| 28–29 | Ch 21 (statistics) | — | Wilson, exact binomial and Fisher by hand (McNemar follows in Ch 24) |
| 30–32 | Ch 22–23 (thresholds, Phase 9) | P4 §8.7 Homework 2 (classical "when does correction stop working") | Present Phase 9 at Level 3 |
| 33–35 | Ch 24–25 (correlated matching, Phase 10) | — | Present Phase 10 at Level 3 |
| 36–37 | Ch 26–27 (reproducibility, follow-ups) | — | Second, larger contribution |

Total: roughly 37 units, i.e. about 9 months at 4 h/week, or about 6 months at 5–6 h/week. These
are estimates with large uncertainty; adjust freely. Your linear algebra course (next 4–6 months)
overlaps Volumes I–II, which is helpful: revisit the ⭑ sections of Chapters 3, 6, 7, 9, 11 and 12
near the end of the course.

---

## Minimum path for the next Builder Club review

If the review is about three months away and you can give about 4 h/week, do this and nothing else. Items 1–3 alone take
about 41–47 h and P1 (item 5) about 6–10 h more. Version 1 said "8–12 weeks … (32–48 h)", which undercounted its own items
(corrected in session 16). (This is the *extended* version of the contribution roadmap's three-month checkpoint, §1.3; if you have less time, aim
for that section's *core* instead.)

1. Project explanation: sections 1, 2, 4 (Levels 1 and 2 only), 5 and 7 (about 3 h).
2. Book Chapters 1, 2, 3 (§D.1–D.4), 4 (§D.1–D.3, §D.7), 5 (§5.5–5.9), 6 (§6.2–6.7), 7 (§7.1–7.4, 7.7), 8 (all)
   (about 30–36 h). Chapter 8's prerequisite table uses Chapter 4 §D.3 and §D.7 (syndromes, lookup decoding, which
   need Chapter 3's matrix–vector products), Chapter 6 §D.7 (CNOT propagation, for the ancilla circuit) and Chapter 7
   §D.4 (error weights); v1 of this list skipped them.
3. QFF Required list items 1–9 from the mapping (about 8 h), interleaved as in the table above.
4. Reach **Checkpoint B**.
5. One small personal contribution you can defend line by line: an independent Monte Carlo of the
   three-qubit code (or the repetition code) written by you, compared against $3p^2-2p^3$ with Wilson
   intervals, and compared with the repository's E4.1 arm B. (Specification: entry P1 of
   [04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md](04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md), §5.)
6. Prepare the 2-minute explanation (project explanation §7.3) in your own words, keeping every
   qualification.

What you can honestly say at that review: "The prototype was AI-built. Since then I have studied
the foundations through the three-qubit code at the level of derivations, and I independently
re-implemented and verified one of its experiments. Phases 9 and 10, I can explain at a conceptual
level; I am working towards understanding them in detail."

---

## When to use which resource for overlapping topics (to avoid repetition)

| Topic | Primary | Secondary | Skip in the secondary |
|---|---|---|---|
| Kets, Born rule, inner products | QFF P1 §2 | Book Ch 5 §5.1–5.2 (a 2-page recap) | Book's recap if QFF is fresh |
| Gates as matrices, unitarity | QFF P1 §3.1–3.3 | Book Ch 6 §6.1 | Same |
| Tensor products, Bell state | QFF P1 §5.2–5.4 | Book Ch 5 §5.5 | Same |
| Eigenvalues, Hermitian = measurement | QFF P1 §3.5–3.6 | Book Ch 6 §6.3 (extends to multi-qubit Paulis) | Nothing: the book's extension is new |
| Pauli algebra, commutation, Pauli strings | **Book Ch 6** | QFF P1 §3.1, P2 §2.2 | — |
| Bit order | Book Ch 5 §5.7 (covers all three conventions) | QFF P2 §1.5 | — |
| No-cloning | QFF P3 §1.5 | Book Ch 5 §5.9 (short proof) | — |
| Phase kickback / ancilla measurement | QFF P3 §5 | Book Ch 8 §8.4 | — |
| Noise and channels | **Book Ch 7** | QFF P2 §5.1 (motivation only) | — |
| Parity checks (classical) | **Book Ch 2–4** | QFF P4 §8.3 | — |
| Everything about QEC codes, decoders, thresholds | **Book** | — | — |
| Algorithms (DJ, Grover, QFT, QPE, Shor's algorithm), QKD | QFF (for general interest) | — | Not needed for this project |
