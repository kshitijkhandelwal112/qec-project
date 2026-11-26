# Mapping: Qiskit Fall Fest 2026 notes ↔ this textbook

*Version 1, 2026-11-25. Built from the heading structure of the four HTML files in
`Qiskit_fest_notes/` (extracted by script) and from the full text of every section marked
**Required** or **Supplementary** below, which I read. Sections marked Optional or Skip were judged
from their headings, keyword searches and their place in the notes; I did not read every one of them
in full. The interactive widgets and slide images were not run or viewed.*

*Section numbers are the notes' own numbers (e.g. "P1 §2.7" = Part 1, section 2.7). Chapter numbers
refer to [../SYLLABUS.md](../SYLLABUS.md).*

*Version 1.1 (2026-11-26, integration session 14). Corrections made after checking every reference in this file
with `docs/learning_companion/verification/qc_integration.py` and by reading the chapters: one section reference
(Chapter 1's "at least one error" formula is in §D.3, not "§1.5"), two false statements that a chapter cites a QFF
topic (Stern–Gerlach in Chapter 5; teleportation in Chapter 8: neither chapter mentions it), and the description of
P4 §8.7 Homework 2 (read in full this session). A section reference "Ch N §N.k" here equals the chapter's own §D.k for
Chapters 5–27; Chapters 1–4 number their sections differently. The study sequence that combines both resources is in
[QFF_STUDY_GUIDE.md](QFF_STUDY_GUIDE.md).*

## How to use this mapping

- You do **not** need to finish the QFF notes before starting the textbook. Most of the notes
  (algorithms, QKD, hardware lectures, Bell's theorem) are not needed for this project at all.
- For each topic, the column **First** says which resource to read first.
  - **QFF → Book**: read the QFF section first (it is already written for you and has interactive
    widgets), then the book chapter, which recaps briefly and goes further.
  - **Book → QFF**: read the book first; the QFF section is extra practice or another angle.
  - **Book only** / **QFF only**: the other resource does not cover it.
- **Role** of the QFF section *for understanding QEC and this repository*:
  - **Required**: the book's chapter relies on it and only recaps it briefly.
  - **Supplementary**: helpful, gives intuition or practice, not needed.
  - **Optional**: interesting, not related to this project. Read only for general interest.
  - **Skip/Postpone**: unrelated to QEC; postpone until after the project or skip.

## Summary: the QFF sections you actually need

If you read nothing else from the notes, read these (about 8–12 hours in total), in this order,
**interleaved with the book as shown in [../LEARNING_ROADMAP.md](../LEARNING_ROADMAP.md)**:

| # | Section | Why | Before book chapter |
|---|---|---|---|
| 1 | P1 §2.1–2.4, §2.7 (complex numbers, kets, bras, inner products, Born rule) | The language of states | Ch 5 |
| 2 | P1 §3.1–3.4 (gates as matrices, unitary, measurement cannot be undone, relative vs global phase) | Gates and phase | Ch 5 |
| 3 | P1 §5.1–5.4 (two qubits, tensor product, Bell state, measuring one qubit) | Multi-qubit states | Ch 5 |
| 4 | P2 §1.5 (Qiskit's bit order; circuit order vs matrix order) | Conventions (the repo uses the *opposite* bit order) | Ch 5 §5.7 |
| 5 | P1 §3.5–3.7 (eigenvectors; Hermitian = measurement; measuring Z gives ±1) | Stabilizers are measurements with results ±1 | Ch 6 |
| 6 | P2 §2.1–2.2 (H, X, Y, Z in code) and P2 §2.4 ($HZH = X$, $HXH = Z$) | Pauli gates and basis change | Ch 6 |
| 7 | P2 §3.1–3.3, §3.5 (CNOT, Bell state, GHZ) | The encoding circuit of the 3-qubit code *is* a GHZ-type circuit | Ch 6, Ch 8 |
| 8 | P3 §1.5 (no-cloning) | Why QEC cannot copy | Ch 5 §5.9 |
| 9 | P3 §5.1–5.3 (phase kickback) | How an ancilla measures an X-type check | Ch 8 §8.4 |
| 10 | P2 §5.1 and §5.3 "Error mitigation versus error correction" | Motivation | Project explanation §1 |

Everything else in the notes is Supplementary, Optional or Skip for this project.

---

## Part 1: Foundations of Quantum Computing

| QFF section | Content (from headings/text) | QEC relevance | Role | First | Book chapter | Follow-up |
|---|---|---|---|---|---|---|
| §0 Overview, 0.1 "three steps", 0.2–0.4 guest lectures (why QC; history; quantum simulation) | Motivation, history | None directly | Optional | — | — | — |
| §1.1–1.5 Stern–Gerlach | Physical origin of the qubit; sequential measurements | Intuition: measurement disturbs; Z then X then Z gives random results again | Optional (1.3 Experiment C is a nice illustration of "measurement destroys information") | QFF only | Background for Ch 5 §5.2 (the book does not cite it) | — |
| §1.6 Four lessons; §1.7 What is a qubit; §1.8 Three quantum ideas | Summary of what a qubit is | Background | Supplementary (15 min) | QFF → Book | Ch 5 | — |
| §2.1 Complex numbers; phase | $e^{i\theta}$, modulus 1 | Phases in states; Pauli phases $\pm i$ | **Required** | QFF → Book | Ch 5, Ch 6 §6.4 | Book Ch 5 ex. 1 |
| §2.2 Vectors, bases, kets; X basis | $\lvert\pm\rangle$, orthonormal bases | X-basis experiments, phase-flip code | **Required** | QFF → Book | Ch 5 §5.3 | — |
| §2.3 Bras; §2.4 Inner products | Overlaps, orthogonality | Distinguishing code states; fidelity check in `count_failures_by_simulation` | **Required** | QFF → Book | Ch 5 | — |
| §2.5 Outer products; §2.6 Properties | $\lvert\psi\rangle\langle\phi\rvert$; $AB \ne BA$ | Projectors $(I \pm P)/2$, density matrices; non-commutation | Supplementary | QFF → Book | Ch 6 §6.6, Ch 7 ⭑ | — |
| §2.7 Born rule + worked examples | Probabilities $\lvert\alpha\rvert^2$ | Measurement outcomes | **Required** | QFF → Book | Ch 5 §5.2 | QFF §6.3 problems |
| §3.1 Matrices act on kets; order of gates | $BA\lvert\psi\rangle$ | Circuits as matrix products | **Required** | QFF → Book | Ch 6 §6.1 | — |
| §3.2 Unitary = evolution; §3.3 can't undo a measurement | Reversibility | Why correction is possible (a known Pauli can be undone; a measurement cannot) | **Required** | QFF → Book | Ch 5, Ch 8 | — |
| §3.4 Interference; relative vs global phase; "Z between two Hadamards" | Amplitudes add | Relative phase = what a phase-flip error changes; global phase = why $Y$ and $iXZ$ are "the same error" | **Required** (the two subsections on phase); rest Supplementary | QFF → Book | Ch 5 §5.4, Ch 6 | — |
| §3.5 Eigenvectors; §3.6 Hermitian = measurements; §3.7 Hermitian vs unitary | Eigenvalues as measurement results | Stabilizers are Hermitian *and* unitary, eigenvalues ±1: the crucial bridge to QEC | **Required** | QFF → Book | Ch 6 §6.3 | Book Ch 6 ex. |
| §4 Bloch sphere (4.1–4.6) | Single-qubit geometry | X/Z errors as half-turns; small rotations as continuous errors | Supplementary: §4.4 "six landmark states"; others Optional | QFF → Book | Ch 9 §9.6 (continuous errors) | Bloch widget |
| §5.1 Two coins; §5.2 Tensor product; §5.3 Product test, Bell state; §5.4 Measuring one qubit | Multi-qubit states | Codes live on many qubits; entanglement is the redundancy | **Required** | QFF → Book | Ch 5 §5.5–5.6 | — |
| §5.5 Bell pair vs glued coins; §5.6 Misconceptions | Correlations in two bases | Supplementary: shows a Bell pair is correlated in *both* Z and X, i.e. stabilized by $ZZ$ and $XX$ (Ch 11 example) | Supplementary | Book → QFF | Ch 11 §11.3 | — |
| §5.7 EPR; §5.8 Bell's game; §5.9 Bell's theorem; §5.10 problems; §5.11 entanglement in time | Foundations of QM | None for this project | Skip/Postpone | — | — | — |
| §6 Recap, formula sheet, glossary | Reference | Handy reference | Supplementary (keep open) | — | — | — |

## Part 2: Gates and Circuits, with Qiskit

| QFF section | Content | QEC relevance | Role | First | Book chapter | Follow-up |
|---|---|---|---|---|---|---|
| §0, §1.1–1.3 Qiskit pattern, SDK, ecosystem | Tooling overview | Repo does not use Qiskit (except an optional cross-check test) | Optional | — | — | — |
| §1.4 Setup cell, helpers | Running Qiskit | Only if you run `tests/test_qiskit_crosscheck.py` | Optional | — | — | — |
| **§1.5 Reading a circuit; Qiskit little-endian; circuit vs matrix order** | Conventions | **Critical**: Qiskit writes qubit 0 rightmost; the repository writes qubit 0 **leftmost** (`src/qec/statevector.py`); Stim differs again | **Required** | QFF → Book | **Ch 5 §5.7** | Book Ch 5 ex. on ordering |
| §1.6 Sampler, Estimator, real devices; "Measuring X and Y: change the basis" | Expectation values from counts; basis change before measuring | Supplementary: measuring in the X basis = H then Z-measurement, exactly what X-type checks do | Supplementary ("Measuring X and Y" and "Expectation values from counts"); rest Optional | Book → QFF | Ch 6 §6.6 | — |
| §2.1 Hadamard; §2.2 Pauli gates X, Z, Y | Single-qubit gates in code | The error operators | **Required** | QFF → Book | Ch 6 | — |
| §2.3 S, T, P, rotations, global phase | Phase gates | S is Clifford (Ch 14); T is not; rotation gates model continuous errors | Supplementary | Book → QFF | Ch 9 §9.6, Ch 14 | — |
| §2.4 Equivalent circuits: $HZH = X$, $HXH = Z$ | Identities | Phase-flip code = bit-flip code in the Hadamard basis | **Required** (short) | QFF → Book | Ch 6 §6.7, Ch 9 §9.1 | — |
| §2.5 Playground | Interactive | Practice | Optional | — | — | — |
| §3.1–3.3 CNOT; Bell state in code | Two-qubit gate | Encoding and syndrome-extraction circuits are made of CNOTs | **Required** | QFF → Book | Ch 6, Ch 8 | — |
| §3.4 Four Bell states | Bell basis | Bell states are the simplest stabilizer states | Supplementary | Book → QFF | Ch 11 | — |
| §3.5 GHZ | $(\lvert000\rangle + \lvert111\rangle)/\sqrt2$ | **The 3-qubit code's encoding circuit is the GHZ circuit applied to $\alpha\lvert0\rangle+\beta\lvert1\rangle$** | **Required** | QFF → Book | Ch 8 §8.1 | — |
| §3.6 Two-qubit playground | Interactive | Practice | Optional | — | — | — |
| §4.1 CZ, SWAP, Toffoli | More gates | CZ appears in some syndrome circuits; Toffoli is non-Clifford | Supplementary | Book → QFF | Ch 14 | — |
| §4.2 Equivalent two-qubit circuits: Hadamards reverse a CNOT | $(H\otimes H)\,\mathrm{CNOT}\,(H\otimes H)$ = reversed CNOT | Explains why an X-type check uses H on the ancilla and CNOTs *from* it | Supplementary (read with Ch 16) | Book → QFF | Ch 6 §6.7, Ch 16 §16.6 | — |
| §4.3 Universality | Clifford + T | Clifford circuits alone are not universal, yet are what QEC simulation uses | Supplementary (short) | Book → QFF | Ch 14 | — |
| §4.4 Transpilation, toy chip | Mapping to hardware | Not used | Skip/Postpone | — | — | — |
| §5.1 Noise: why answers are wrong; $0.97^n$ | Errors compound | Motivation; the same "at least one error" formula as Ch 1 §D.3, equation (1.5) | **Required** (short) | QFF → Book | Ch 1 §D.3 | — |
| §5.2 Inside a quantum computer | Hardware | Context | Optional | — | — | — |
| §5.3 Utility vs advantage; **error mitigation vs error correction** | Regimes | Motivation for QEC | **Required** (the mitigation/correction subsection); rest Optional | QFF → Book | Project explanation §1 | — |
| §5.4–5.7 Machine comparison, roadmap, access, 120-qubit simulation | Hardware/industry | Not used | Skip/Postpone | — | — | — |
| §6.1 Why gates are unitary and linear | Linearity | Linearity is the key to no-cloning and to "correcting Paulis is enough" | Supplementary | Book → QFF | Ch 5 §5.9, Ch 9 §9.6 | — |
| §6.2–6.7 Schrödinger equation, Rz/Rx physics, Hamiltonians | Physics of gates | Not needed | Optional | — | — | — |
| §6.8 Measurement is not unitary | Collapse | Why syndrome measurement can "discretise" errors | Supplementary | Book → QFF | Ch 9 §9.6 | — |
| §7 Recap, gate sheet, practice problems, glossary | Reference | Gate sheet handy | Supplementary | — | — | 7.3 problems on H, X, Z, CNOT |

## Part 3: Circuits in Action

| QFF section | Content | QEC relevance | Role | First | Book chapter | Follow-up |
|---|---|---|---|---|---|---|
| §0 Overview, lab helpers | — | — | Optional | — | — | — |
| §1.1 Product vs entangled; the $ad = bc$ test | Entanglement test | Recap of P1 §5.3 | Supplementary | QFF → Book | Ch 5 | — |
| §1.2–1.4 Bell basis; Bell measurement = Bell circuit backwards | Measuring two qubits jointly | **A Bell measurement measures $XX$ and $ZZ$ together**: the first example of measuring stabilizers | Supplementary (good bridge) | Book → QFF | Ch 11 §11.3 | — |
| **§1.5 No-cloning** | Cloning $\lvert0\rangle,\lvert1\rangle$ is easy, general states impossible | Why QEC cannot copy | **Required** | QFF → Book | Ch 5 §5.9, Ch 8 | — |
| §1.6 Entanglement swapping | Protocol | Not needed | Skip/Postpone | — | — | — |
| §2 Teleportation (2.1–2.8) | Protocol; Bob applies Pauli corrections from Alice's measurement results | Conceptual cousin of "measure syndrome, apply Pauli correction"; not needed | Optional (2.4 is a nice analogy) | — | Analogy for Ch 8 §8.3 (the book does not mention teleportation) | — |
| §3 Superdense coding | Protocol | Not needed | Skip/Postpone | — | — | — |
| §4.1–4.3 Oracles; making $f$ reversible ($\lvert x\rangle\lvert y\rangle \mapsto \lvert x\rangle\lvert y\oplus f(x)\rangle$) | Computing a function into an extra qubit | **Same pattern as computing a parity into an ancilla** (syndrome extraction with CNOTs) | Supplementary | Book → QFF | Ch 8 §8.4 | — |
| §4.4 Quantum parallelism | Algorithms | Not needed | Optional | — | — | — |
| **§5.1–5.3 Phase kickback** | Target in $\lvert-\rangle$ turns $f(x)$ into a sign; eigenvector explanation | **How an ancilla in $\lvert+\rangle$ measures an X-type stabilizer** (Hadamard test idea) | **Required** (before Ch 8 §8.4 and Ch 16 §16.6) | QFF → Book | Ch 8, Ch 16 | — |
| §5.4 Two-qubit building blocks (CNOT–Rz–CNOT parity phase) | Parity-dependent phase | Supplementary: shows CNOTs collecting a parity onto one qubit | Supplementary | Book → QFF | Ch 8 §8.4 | — |
| §6 Deutsch and Deutsch–Jozsa (6.1–6.9) | Algorithm | Not needed (6.6 uses parity functions, which is mildly related) | Skip/Postpone | — | — | — |
| §7 Recap, problems, formula sheet, glossary | Reference | — | Supplementary | — | — | — |

## Part 4: Quantum Algorithms and Quantum Key Distribution

| QFF section | Content | QEC relevance | Role | First | Book chapter | Follow-up |
|---|---|---|---|---|---|---|
| §0, §0.1 What you already know | Map back to Parts 1–3 | Useful index | Supplementary (5 min) | — | — | — |
| §1 Deutsch–Jozsa, Bernstein–Vazirani | Algorithms | Not needed. **Exception:** §1.9 Task 3 runs a 49-qubit circuit with `AerSimulator(method="stabilizer")` because the circuit is Clifford: a concrete example of the Gottesman–Knill idea behind Stim | §1.9 Task 3 Supplementary; rest Skip/Postpone | Book → QFF | Ch 14 §14.3 | — |
| §2 Grover | Algorithm | Not needed | Skip/Postpone | — | — | — |
| §3 QFT | Algorithm | Not needed | Skip/Postpone | — | — | — |
| §4 Phase estimation | Algorithm. §4.2 "One counting qubit: phase kickback" measures an eigenvalue with one ancilla | §4.2 is the same circuit idea as measuring a stabilizer's eigenvalue ±1 with one ancilla | §4.2 Supplementary; rest Skip/Postpone | Book → QFF | Ch 8 §8.4 ⭑ | — |
| §5 Shor's algorithm | Algorithm (**not** the Shor *code*: different topic, same person) | Not needed; §6.2 notes that real factoring needs error-corrected logical qubits | Skip/Postpone | — | — | — |
| §6.1–6.3 Wrap-up; §6.4 guest lecture (Trotter steps) | Algorithms in context | Not needed | Optional | — | — | — |
| §7 Classical crypto and BB84 | QKD | Not needed | Skip/Postpone | — | — | — |
| **§8.3 F2: error correction by comparing parities** | Classical parity checks and binary search to locate an error; two errors in a block cancel | **Directly related to Ch 2–4**: parity checks locate errors; even numbers of errors are invisible to a parity | Supplementary (read after Ch 4) | Book → QFF | Ch 4 | Compare with Hamming(7,4): one 3-bit syndrome vs 4 announced parities |
| §8.4 Privacy amplification | QKD | Not needed | Skip/Postpone | — | — | — |
| §8.7 Homework 2: "When does error correction stop working?" | Raising the flip probability from 2% to 40%: the parity routine keeps removing differences up to about 30%; what fails first (about 11%) is the key's *secrecy*, because too many parity bits are announced | A *contrast* with a QEC threshold, not an analogue: the limit there is an information-leakage budget, not error suppression that stops improving with code size. Useful practice in reading "when does it stop working?" carefully | Supplementary (read with Ch 22) | Book → QFF | Ch 22 §22.1 | — |
| §9 Recap, problems, formula sheet, glossary, sources | Reference | — | Optional | — | — | — |

---

## Conflicts and differences between the notes and this repository

| Topic | QFF notes | Repository / this book | What to do |
|---|---|---|---|
| Bit order | Part 1 writes $\lvert q_0 q_1\rangle$; Part 2 (Qiskit) writes $\lvert q_1 q_0\rangle$ (P2 §1.5) | Qubit 0 is the **leftmost** bit (like Part 1); index of $\lvert q_0q_1q_2\rangle$ is $4q_0+2q_1+q_2$ (`statevector.py`) | Always ask "which convention?" (Ch 5 §5.7) |
| Depolarizing noise | Not defined in the notes | $p$ = probability of *some* error, X/Y/Z each $p/3$; maximal mixing at $p = 3/4$ (`noise.py`, Stim's convention) | Other books use a different parameter ($\lambda = 4p/3$); check conventions (Ch 7) |
| "Shor" | Shor's *algorithm* (P4 §5) | Shor's nine-qubit *code* (Phase 4) | Different topics by the same author |
| Measurement results | Eigenvalues ±1 (P1 §3.6) or bits 0/1 (Qiskit counts) | Syndrome bit 1 means the stabilizer gave −1 (`codes.py`) | Ch 6 explains the mapping $b = (1 - m)/2$ |
| Rotation gate convention | Qiskit's $R_z(\theta) = e^{-i\theta Z/2}$ (P3 §5.4) | Not used by the repository | Only matters for Ch 9 ⭑ |
