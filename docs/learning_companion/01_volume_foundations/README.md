# Volume I — Foundations of Quantum Error Correction

Goal: explain, derive and simulate the three-qubit bit-flip code, explain the Shor code, and read experiment
E4.1 critically. Outlines of all chapters: [../SYLLABUS.md](../SYLLABUS.md). Study order with the QFF notes:
[../LEARNING_ROADMAP.md](../LEARNING_ROADMAP.md).

| Ch | Title | File | Solutions | Status |
|---|---|---|---|---|
| 1 | Errors as random events: probability, the BSC, estimating a failure rate | [ch01_probability_and_failure_rates.md](ch01_probability_and_failure_rates.md) | [solutions/ch01_solutions.md](solutions/ch01_solutions.md) | drafted, verified |
| 2 | The repetition code | [ch02_repetition_code.md](ch02_repetition_code.md) | [solutions/ch02_solutions.md](solutions/ch02_solutions.md) | drafted, verified |
| 3 | GF(2): binary vectors and matrices | [ch03_gf2_linear_algebra.md](ch03_gf2_linear_algebra.md) | [solutions/ch03_solutions.md](solutions/ch03_solutions.md) | drafted, verified |
| 4 | Classical linear codes and the Hamming code | [ch04_linear_codes_hamming.md](ch04_linear_codes_hamming.md) | [solutions/ch04_solutions.md](solutions/ch04_solutions.md) | drafted, verified |
| 5 | Qubits for error correction | [ch05_qubits_for_qec.md](ch05_qubits_for_qec.md) | [solutions/ch05_solutions.md](solutions/ch05_solutions.md) | drafted, verified |
| 6 | Gates and Pauli operators: the algebra of quantum errors | [ch06_gates_and_paulis.md](ch06_gates_and_paulis.md) | [solutions/ch06_solutions.md](solutions/ch06_solutions.md) | drafted, verified |
| 7 | Quantum noise: Pauli channels, depolarizing noise and noise models | [ch07_quantum_noise.md](ch07_quantum_noise.md) | [solutions/ch07_solutions.md](solutions/ch07_solutions.md) | drafted, verified |
| 8 | The three-qubit bit-flip code | [ch08_three_qubit_code.md](ch08_three_qubit_code.md) | [solutions/ch08_solutions.md](solutions/ch08_solutions.md) | drafted, verified |
| 9 | Phase flips, the Shor code, and why correcting Pauli errors is enough | [ch09_shor_code.md](ch09_shor_code.md) | [solutions/ch09_solutions.md](solutions/ch09_solutions.md) | drafted, verified |
| 10 | Measuring a logical error rate: exact counting, Monte Carlo, E4.1 and E4.2 read critically | [ch10_measuring_logical_error_rate.md](ch10_measuring_logical_error_rate.md) | [solutions/ch10_solutions.md](solutions/ch10_solutions.md) | drafted, verified |

"Drafted, verified" means: every chapter section A–K is present, every number is recomputed by a script in
`../verification/` (all checks passing on 2026-11-25), and repository references were checked against the
source. It does **not** mean a human expert has reviewed the text. Report mistakes in
`../05_reference_material/open_questions.md`.

**Volume I is complete as a draft (session 3, 2026-11-25).** All ten chapters and their solutions exist and
pass their checks; the quality-control review and its open items are in
[VOLUME_I_COMPLETION_REPORT.md](VOLUME_I_COMPLETION_REPORT.md). Chapters 8–10 number their theory sections
D.1, D.2, … to match the syllabus outline (§8.4 = D.4, and so on).
