# Verification of the learning companion

Every number the companion states that is not copied verbatim from `REPORT.md` or a file in `results/` is
recomputed here, usually in two independent ways (a formula and a brute-force enumeration) and, where the
repository has a function for it, against that function too. The scripts are read-only: they import `qec`,
read `results/`, and write nothing outside this folder.

Run all of them from the repository root:

```bash
source .venv/bin/activate
for f in docs/learning_companion/verification/verify_*.py; do python "$f" || echo "FAILED: $f"; done
```

| Script | Covers | Last run | Result | Saved output |
|---|---|---|---|---|
| `verify_session1.py` | Project explanation numbers (per-shot/per-round, Shor break-even, Phase 10 ratio and interval, Phase 9 small-$p$ slopes); Chapter 1–4 worked examples | 2026-11-25 | 59 PASS, 0 FAIL | `verify_session1.output.txt` |
| `verify_ch01_ch02_solutions.py` | All numerical answers of the Chapter 1 and 2 exercises; identity of Exercise 2.10 | 2026-11-25 | 9 PASS, 0 FAIL (plus printed answers) | `verify_ch01_ch02_solutions.output.txt` |
| `verify_ch03_ch04.py` | Chapter 3–4 worked examples and exercise answers | 2026-11-25 | 13 PASS, 0 FAIL (plus printed answers) | `verify_ch03_ch04.output.txt` |
| `verify_ch05.py` | Chapter 5: qubit-ordering conventions (repository and Stim, run live), phases, encoded state vs copies, measurement, no-cloning by linearity | 2026-11-25 | 19 PASS, 0 FAIL | `verify_ch05.output.txt` |
| `verify_ch06.py` | Chapter 6: Pauli products and Table 6.1, eigenvalues, mixed-product rule, clash rule (random strings vs matrices), projectors and Theorem 6.3, Pauli measurement of the encoded state, CNOT/H conjugation (all 16, Table 6.2), encoding-circuit propagation, ancilla extraction of $Z_0Z_1$, binary form and syndromes, Pauli decomposition, exercise answers | 2026-11-25 (session 2) | 78 PASS, 0 FAIL | `verify_ch06.output.txt` |
| `verify_ch07.py` | Chapter 7: channel tables, flip rule and $2p/3$ (statevector and exact density matrices), pattern and weight probabilities, three-qubit-code failing counts, sampler independence, density-matrix identities, depolarizing as mixing, Bloch factors, Kraus completeness, sampled vs exact channel, two-qubit marginals and correlations, DEP vs TWIN, every E3.1 number read from `results/` (counts, misses, p-values, z-scores, tail probabilities), exercise answers | 2026-11-25 (session 2) | 53 PASS, 0 FAIL | `verify_ch07.output.txt` |

Environment of the recorded runs: Python 3.14.7, numpy 2.5.4, stim 1.16.0, pymatching 2.4.0 (project `.venv`),
repository commit `2c2fcda` (branch `study`, working tree clean apart from this companion) for session 1; commit
`ec6d5db` for session 2, when all five scripts were re-run (outputs of the first four byte-identical to session 1).

## What these checks do and do not establish

- They show that the companion's arithmetic and the repository's functions agree, and that worked examples
  are internally consistent. A PASS is a SIMULATED/DERIVED check of a *number*, not a proof of a theorem.
- They do not check the prose. A sentence can still be wrong while every number in it is right; report such
  errors in `../05_reference_material/open_questions.md`.
- Where a check compares with the repository's own function (e.g. `stats.wilson_interval`), a shared
  misunderstanding of the formula would not be caught. For that reason most checks also compare with an
  independent computation written in the script itself.

## Figures

`../figures/make_figures.py` draws the companion's own figures from exact formulas (no simulation). Figure 2.1
was inspected visually after generation (2026-11-25). Its colours were checked with the dataviz palette
validator (categorical, light mode: all checks pass; two colours are below 3:1 contrast against the background,
so every line also has a direct label and a distinct marker).
