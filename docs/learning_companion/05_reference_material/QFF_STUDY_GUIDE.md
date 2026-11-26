# Integrated study guide: Qiskit Fall Fest notes + the QEC Learning Companion

*Version 1, 2026-11-26 (integration session 14). Written by Claude (Opus 5.5). This guide answers four questions:
which resource to study first for each topic, which QFF sections you need, what neither resource covers, and in what
order to combine them without reading the same thing twice. The section-by-section table (every QFF section with its
role and book chapter) stays in [qff_textbook_mapping.md](qff_textbook_mapping.md); this guide does not repeat it.
Your four HTML files in `Qiskit_fest_notes/` were read, not changed.*

**What was read for this guide.**
- All four HTML files were parsed by script (headings of every section, and the running text of every section). The
  section numbers used here exist in the notes: all 228 QFF references in the companion were checked against the
  notes' own headings (`docs/learning_companion/verification/qc_integration.py`).
- Read in full in session 1 (as the mapping records): every section marked Required or Supplementary.
- Re-read this session, to check specific statements: P1 §1.3 (Experiment C), P1 §3.4 (the subsections on relative
  phase and on Z between two Hadamards), P2 §1.5 (Qiskit's bit order), P2 §1.6 ("Measuring X and Y"), P2 §5.3 (the
  subsection "Error mitigation versus error correction"), P4 §1.9 (Task 3, the stabilizer simulator) and P4 §8.7
  (Homework 2). The last one changed the mapping (see §6).
- Not done: the interactive widgets were not run and the slide images were not viewed. Sections marked Optional or
  Skip were judged from their headings and a keyword search, not read in full (open item D3).

---

## 1. Which resource first? One rule and its exceptions

**Rule.** For **quantum-computing basics** (states, gates, measurement, entanglement), read the **QFF section first**,
then the book chapter, which recaps briefly in QEC notation and then goes further. For **everything about error
correction** (codes, noise models, stabilizers, Stim, decoders, thresholds, statistics), read **the book only**: the
QFF notes do not cover it.

| Topic | First | Then | What to skip in the second |
|---|---|---|---|
| Complex numbers, kets, inner products, Born rule | QFF P1 §2.1–2.4, §2.7 | Book Ch 5 §D.1–D.2 | The book's two-page recap, if the QFF is fresh |
| Gates as matrices, unitarity, "a measurement cannot be undone" | QFF P1 §3.1–3.3 | Book Ch 6 §D.1 | Same |
| Global vs relative phase | QFF P1 §3.4 (subsection "Relative phase is physical") | Book Ch 5 §D.4 | Nothing: the book adds why $Y$ and $iXZ$ are the same error |
| Eigenvalues, Hermitian = measurement | QFF P1 §3.5–3.7 | Book Ch 6 §D.3 | Nothing: the book extends it to many-qubit Paulis |
| Tensor products, Bell state, measuring one qubit | QFF P1 §5.1–5.4 | Book Ch 5 §D.5–D.8 | The book's recap of the tensor product |
| Bit order | **Book Ch 5 §D.7** (all three conventions) | QFF P2 §1.5 | — |
| Pauli gates in code; $HZH = X$ | QFF P2 §2.1–2.2, §2.4 | Book Ch 6 §D.2, §D.7 | — |
| CNOT, Bell, GHZ circuits | QFF P2 §3.1–3.3, §3.5 | Book Ch 6 §D.7, Ch 8 §D.1 | — |
| No-cloning | QFF P3 §1.5 | Book Ch 5 §D.9 (short proof) | — |
| Phase kickback, an ancilla measuring a check | QFF P3 §5.1–5.3 | Book Ch 8 §D.4 | — |
| Pauli algebra, commutation, Pauli strings | **Book Ch 6** | QFF P1 §3.1, P2 §2.2 as practice | — |
| Noise and channels | **Book Ch 7** | QFF P2 §5.1 (motivation only) | — |
| Classical parity checks | **Book Ch 2–4** | QFF P4 §8.3 | — |
| Everything from Chapter 9 on (codes, decoders, thresholds) | **Book** | — | — |
| Algorithms (Deutsch–Jozsa, Grover, QFT, QPE, Shor's *algorithm*), QKD, hardware lectures | QFF, for general interest only | — | Not needed for this project |

**Exception to the rule.** Bit order goes book-first: the repository writes qubit 0 **leftmost**, Qiskit (P2 §1.5)
writes it **rightmost**, and Stim has its own record order. Reading Qiskit's convention first and then unlearning it is
harder than reading all three side by side in Chapter 5 §D.7.

---

## 2. What you need from the QFF notes, by role

Roles are those of the mapping: **Required** = the book relies on it and only recaps it; **Supplementary** = helpful,
gives intuition or practice; **Optional** = interesting but unrelated to this project; **Postpone/Skip** = unrelated to
QEC.

**Required (the whole list).** Measured length: about 9,900 words of running text (counted by script; widgets, images
and formulas not counted). The mapping's estimate of 8–12 hours of study includes working through the maths and the
practice problems; that is an estimate, not a measurement.

| # | Section | Needed before |
|---|---|---|
| 1 | P1 §2.1–2.4, §2.7 (complex numbers, kets, bras, inner products, Born rule) | Ch 5 |
| 2 | P1 §3.1–3.4 (gates as matrices, unitary, measurement cannot be undone, relative vs global phase) | Ch 5 |
| 3 | P1 §5.1–5.4 (two qubits, tensor product, Bell state, measuring one qubit) | Ch 5 |
| 4 | P2 §1.5 (Qiskit's bit order; circuit order vs matrix order) | Ch 5 §D.7 |
| 5 | P1 §3.5–3.7 (eigenvectors; Hermitian = measurement; measuring Z gives ±1) | Ch 6 |
| 6 | P2 §2.1–2.2 and §2.4 (H, X, Y, Z in code; $HZH = X$, $HXH = Z$) | Ch 6 |
| 7 | P2 §3.1–3.3, §3.5 (CNOT, Bell state, GHZ) | Ch 6, Ch 8 |
| 8 | P3 §1.5 (no-cloning) | Ch 5 §D.9 |
| 9 | P3 §5.1–5.3 (phase kickback) | Ch 8 §D.4 |
| 10 | P2 §5.1 and the subsection "Error mitigation versus error correction" of P2 §5.3 | Project explanation §1 |

**Supplementary, grouped by the chapter they support** (about 11,300 words, counted the same way; read when you reach the
chapter, or skip). Also Supplementary, as **reference to keep open** rather than to read through: the recap, formula sheet
and glossary sections P1 §6, P2 §7 (with the gate sheet §7.2 and the practice problems §7.3), P3 §7, and P4 §0.1 ("What
you already know").

| Book chapter | QFF sections |
|---|---|
| Ch 1 | P2 §5.1's $0.97^n$ table is the same formula as Chapter 1's equation (1.5) (already Required) |
| Ch 4 | P4 §8.3 (parity comparisons in QKD; after the chapter) |
| Ch 5 | P1 §1.6–1.8 (what a qubit is); P3 §1.1 (the $ad = bc$ entanglement test) |
| Ch 6 | P1 §2.5–2.6 (outer products, $AB \ne BA$); P2 §1.6 "Measuring X and Y"; P2 §4.2 (Hadamards reverse a CNOT) |
| Ch 7 | P1 §2.5 (outer products, for ⭑ density matrices) |
| Ch 8 | P3 §4.1–4.3 (computing a function into an extra qubit); P3 §5.4 (CNOTs collect a parity); P4 §4.2 (one counting qubit) |
| Ch 9 | P1 §4.4 (six landmark states), P2 §2.3 (rotations as continuous errors), P2 §6.1 (linearity), P2 §6.8 (measurement is not unitary) |
| Ch 11 | P1 §5.5 (a Bell pair is correlated in two bases: stabilized by $ZZ$ and $XX$); P2 §3.4, P3 §1.2–1.4 (Bell basis; a Bell measurement measures $XX$ and $ZZ$) |
| Ch 14 | P2 §2.3 (S is Clifford, T is not), P2 §4.1 and §4.3 (Toffoli, universality), P4 §1.9 Task 3 (a 49-qubit Clifford circuit run with Qiskit's stabilizer simulator: Gottesman–Knill in practice) |
| Ch 16 | P2 §4.2 again (why an X-type check uses H and CNOTs from the ancilla) |
| Ch 22 | P4 §8.7 Homework 2, read as a **contrast** (§6 below) |

**Optional (general interest).** P1 §0, §1.1–1.5 (Stern–Gerlach), §4 apart from §4.4; P2 §0–1.4, §2.5, §3.6, §5.2,
§6.2–6.7; P3 §0, §2 (teleportation; §2.4 is a nice analogy for "measure, then correct"), §4.4; P4 §6, §9.

**Postpone or skip.** P1 §5.7–5.11 (EPR, Bell's theorem); P2 §4.4 (transpilation), §5.4–5.7 (hardware and industry);
P3 §1.6, §3, §6 (entanglement swapping, superdense coding, Deutsch–Jozsa); P4 §1–5 except the two Supplementary items
above, §7, §8.4 (algorithms and QKD). **Shor's *algorithm* (P4 §5) is not the Shor *code* (Chapter 9).**

---

## 3. A combined study sequence without repetition

**Volume I** (follow the units of [../LEARNING_ROADMAP.md](../LEARNING_ROADMAP.md); this is the same sequence, shown by
resource):

| When | QFF (Required, read first) | Book | Skip in the book if the QFF is fresh |
|---|---|---|---|
| Unit 0 | P2 §5.1, P2 §5.3 (mitigation vs correction) | Project explanation §1, §2, §7.1–7.3 | — |
| Units 1–4 (classical; no quantum needed) | P1 §2.1–2.4, §2.7; P1 §3.1–3.4; P1 §5.1–5.4; P2 §1.5, as light reading on non-maths days | Chapters 1–4 | — |
| Unit 5 | P3 §1.5 | Chapter 5 | §D.1–D.2 recaps; keep §D.4, §D.6, **§D.7**, §D.9 |
| Units 6–7 | P1 §3.5–3.7; P2 §2.1–2.2, §2.4; P2 §3.1–3.3, §3.5 | Chapter 6 | §D.1 recap; keep everything from §D.2 on |
| Unit 8 | — | Chapter 7 | — (new material) |
| Units 9–10 | P3 §5.1–5.3 | Chapter 8 | — |
| Units 11–12 | (Supplementary: P1 §4.4, P2 §2.3, §6.1, §6.8) | Chapter 9 | — |
| Unit 13 | — | Chapter 10 | — |

**Volumes II–III.** Only four QFF touchpoints remain, all Supplementary: P1 §5.5 and P3 §1.2–1.4 with Chapter 11, P4
§1.9 Task 3 with Chapter 14, P2 §4.2 with Chapter 16, and P4 §8.7 Homework 2 with Chapter 22. From Chapter 12 on, the
book is the only resource.

**If you have already studied the QFF notes:** start the book at Chapter 1, read Chapter 5 §D.4, §D.6–D.9 and Chapter 6
from §D.2 carefully, and treat the recap sections as a check that you remember.

---

## 4. Gaps in each resource

**Not in the QFF notes, and where the book fills it.**

| Missing from QFF | Needed for | Filled by |
|---|---|---|
| Probability and statistics: binomial model, confidence intervals, tests, multiple comparisons, bootstrap | every experiment | Ch 1, 10, 21, 22, 24 |
| Binary linear algebra (GF(2)), rank, null space | linear and stabilizer codes | Ch 3, 12 |
| Classical codes (repetition, Hamming), syndromes, distance | everything after Ch 4 | Ch 2, 4 |
| Pauli *strings*, counting clashes, commutation of many-qubit Paulis | all of QEC | Ch 6 |
| Errors moving through CNOT and H | circuit noise, hook errors | Ch 6 §D.7, Ch 16, 20 |
| Noise as quantitative Pauli channels; depolarizing conventions; three levels of noise model | noise models | Ch 7, 20 |
| Density matrices | ⭑ exact channel action | Ch 7 ⭑ §D.5 |
| Group-theory vocabulary | stabilizer formalism | Ch 11 (just enough; ⭑ §D.10) |
| Error-correcting codes of any kind (quantum) | the whole project | Ch 8 onward |
| Stim, detectors, detector error models; PyMatching; decoding algorithms | Phases 6–10 | Ch 14–19 |
| Thresholds, finite-size crossings | Phase 9 | Ch 22–23 |

**In the QFF notes, not in the book** (the book assumes them or omits them on purpose).
- The Bloch sphere (P1 §4): the book mentions it only in passing (Ch 7, Ch 9).
- The physics behind gates: Hamiltonians, the Schrödinger equation, Rabi oscillations (P2 §6.2–6.7).
- Real hardware: what is inside a quantum computer, how machines are compared, getting time on IBM devices (P2 §5.2–5.7).
- Interactive widgets for building intuition (all four parts).
- Quantum algorithms and QKD (P3 §2–6, P4).
- The book's planned Appendix A (a mathematics refresher) was not written (open item D13). Until it is, the QFF
  sections P1 §2–3 and the formula sheet P1 §6.4 are the refresher.

**Covered by neither.** Physical noise beyond Pauli models (leakage, coherent over-rotations, crosstalk, drift):
Chapter 20 §D.6 lists them, from memory (open item A15); no experiment in the repository includes them. Error correction
on real hardware: not covered, and the repository makes no hardware claim.

---

## 5. Conventions that differ between the notes and the book

The full table is the "Conflicts" section of [qff_textbook_mapping.md](qff_textbook_mapping.md). The three that matter
most:
1. **Bit order.** QFF Part 1 writes $\lvert q_0q_1\rangle$; Qiskit (Part 2 onward) writes $\lvert q_1q_0\rangle$; the
   repository writes qubit 0 leftmost, like Part 1. Chapter 5 §D.7.
2. **Measurement results.** The notes use eigenvalues $\pm1$ or Qiskit's bits; the repository's syndrome bit is 1 when
   the check gave $-1$, i.e. $b = (1-m)/2$. Chapter 6 §D.3.
3. **"Shor".** Shor's algorithm (P4 §5) and Shor's nine-qubit code (Chapter 9) are different topics.

---

## 6. One correction to the earlier mapping

Version 1 of the mapping called P4 §8.7 Homework 2 ("When does error correction stop working?") "a classical analogue
of a threshold". Reading the section in full shows it is better used as a **contrast**. In the notes' own runs, the
parity routine keeps removing every difference up to a flip rate of about 30%. What fails first, at about 11%, is the
*secrecy* of the key: correcting the errors announces so many parity bits that nothing secret is left. A QEC threshold
is a different kind of limit: the error rate below which making the code *bigger* keeps making the logical error rate
*smaller* (Chapter 22 §D.1). The mapping (v1.1) now says this. The two notions share only the question "at what error
rate does it stop being worth it?", and Chapter 22 is about answering that question carefully.
