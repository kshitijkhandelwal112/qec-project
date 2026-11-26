# Volume II — Stabilizer Codes, Surface Codes and Decoding

Goal: explain how the surface code works, what detectors are, and what lookup, MWPM and union-find decoders do, and
read the Phase 7–8 results. Outlines of all chapters: [../SYLLABUS.md](../SYLLABUS.md). Status:
[../PROGRESS.md](../PROGRESS.md).

| Ch | Title | File | Solutions | Status |
|---|---|---|---|---|
| 11 | The stabilizer formalism: describing a code by its checks | [ch11_stabilizer_formalism.md](ch11_stabilizer_formalism.md) | [solutions/ch11_solutions.md](solutions/ch11_solutions.md) | drafted, verified |
| 12 | Paulis as bits: check matrices and the symplectic product | [ch12_check_matrices.md](ch12_check_matrices.md) | [solutions/ch12_solutions.md](solutions/ch12_solutions.md) | drafted, verified |
| 13 | CSS codes and the Steane code (experiment E5.1) | [ch13_css_and_steane.md](ch13_css_and_steane.md) | [solutions/ch13_solutions.md](solutions/ch13_solutions.md) | drafted, verified |
| 14 | Clifford circuits and stabilizer simulation (tableaux, Stim; E6.1, E6.2) | [ch14_stabilizer_simulation.md](ch14_stabilizer_simulation.md) | [solutions/ch14_solutions.md](solutions/ch14_solutions.md) | drafted, verified |
| 15 | Stim's language: circuits, noise, detectors, observables, detector error models | [ch15_stim_language.md](ch15_stim_language.md) | [solutions/ch15_solutions.md](solutions/ch15_solutions.md) | drafted, verified |
| 16 | The rotated surface code: layout, checks, logical operators, distance, syndrome circuit | [ch16_rotated_surface_code.md](ch16_rotated_surface_code.md) | [solutions/ch16_solutions.md](solutions/ch16_solutions.md) | drafted, verified |
| 17 | Repeated syndrome extraction and detection events (experiment E7.1) | [ch17_detection_events.md](ch17_detection_events.md) | [solutions/ch17_solutions.md](solutions/ch17_solutions.md) | drafted, verified |
| 18 | Decoding I: the decoding problem, lookup tables and decoding graphs | [ch18_decoding_problem.md](ch18_decoding_problem.md) | [solutions/ch18_solutions.md](solutions/ch18_solutions.md) | drafted, verified |
| 19 | Decoding II: minimum-weight perfect matching and union-find (E8.1, E8.2) | [ch19_matching_and_union_find.md](ch19_matching_and_union_find.md) | [solutions/ch19_solutions.md](solutions/ch19_solutions.md) | drafted, verified |

"Drafted, verified" has the same meaning as in Volume I: sections A–K present, every number recomputed by a script in
`../verification/` (all checks passing on 2026-11-25), repository references checked against the source. No human expert
has reviewed the text.

Conventions carried over from Volume I: qubits are numbered from 0 as in the repository (`ZZI` = $Z_0Z_1$); a syndrome
bit is 1 when a check gives $-1$; depolarizing noise puts $p/3$ on each of $X$, $Y$, $Z$. Every chapter numbers its theory
sections D.1, D.2, … to match the syllabus outline (§11.6 = D.6). Binary rows are written $(x\vert z)$, $x$ part first, as
in `src/qec/stabilizer.py`.

**Chapter groups 1 (Chapters 11–13, repository Phase 5) and 2 (Chapters 14–15, Phase 6 and the Stim language of Phases 7–10)
are complete as drafts (session 4 and 4b); group 3 (Chapters 16–17, repository Phase 7) in session 5; group 4 (Chapters 18–19, Phase 8) in session 6. Volume II is complete as a draft; quality-control review: [VOLUME_II_COMPLETION_REPORT.md](VOLUME_II_COMPLETION_REPORT.md).** Suggested study order: 11 → 12 → 13 → 14 → 15 → 16 → 17 → 18 → 19; Chapter 14's ⭑ D.5 is optional. Chapter 12 leans on Chapter 3 §D.6–D.7 (rref, null space); redo Exercises 3.5–3.8 first if needed.
