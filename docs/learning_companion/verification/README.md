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
| `verify_ch08.py` | Chapter 8: encoder step by step, code-space projector, the four syndrome "rooms", stabilizer group, measuring checks vs measuring a qubit, lookup table and its tie-break, residuals, rule (8.5) on all 64 strings, zero-syndrome structure, ancilla circuit (all 64 errors, reshape index, X-type check with $\lvert+\rangle$ ancilla, ancilla faults), logical operators and equivalents, distances, (8.7)–(8.10), weight-2/3 categories, Y-table (Ex 8.13), E4.1 arms A, B, E from `results/` | 2026-11-25 (session 3) | 76 PASS, 0 FAIL | `verify_ch08.output.txt` |
| `verify_ch09.py` | Chapter 9: phase-flip code (both tables), Shor encoding step by step, eight generators (commutation, rank, code space), logical operators and equivalents, distance 3 (all 351 low-weight Paulis), 27/27 corrected, 21 syndromes, degeneracy, discretisation (27 random unitaries, probabilities $\lvert c_P\rvert^2$, non-unitary error), $N_w$, the 117 category table and its groups of six, $13p^2$, separate X/Z decoder (two implementations: 144, 1464, break-even 0.0846), break-even 0.1049, worked examples, exercise answers | 2026-11-25 (session 3) | 87 PASS, 0 FAIL | `verify_ch09.output.txt` |
| `verify_ch10.py` | Chapter 10: exact class sum (10.2) vs brute force (64 and 262,144 strings), biased channel, random-state argument, routes agree shot by shot, shots rule for every point, Bonferroni and follow-up numbers, all 29 E4.1 intervals/p-values/$z$, E4.2 numbers, extreme-of-29 distribution (seeded simulation), examples and exercise answers | 2026-11-25 (session 3) | 57 PASS, 0 FAIL | `verify_ch10.output.txt` |
| `verify_ch11.py` | Chapter 11: Pauli group sizes and properties (matrix closure), stabilizer groups with signs (Bell, GHZ, five codes), why $-I$ and anticommuting checks empty the code space, projector = group average and its trace $2^{n-m}$, traces of Pauli strings, syndromes and rooms (five-qubit code), additivity, normalizer sizes and $4^k$ classes, action of $N(\mathcal S)$ on the code space, distances (own brute force and library), correction condition and degeneracy at $t = 1$, quantum Hamming bound, five-qubit code, $[[4,2,2]]$, `StabilizerCode` with $k = 2$ (Ex 11.13), exercise answers | 2026-11-25 (session 4) | 80 PASS, 0 FAIL | `verify_ch11.output.txt` |
| `verify_ch12.py` | Chapter 12: binary form, XOR products (all 256 two-qubit pairs), symplectic product derived from $ZX = -XZ$ and checked against letters and matrices, $\Lambda$ form, bilinear/symmetric/alternating, check matrices and (12.4) for five codes, syndrome formula against `syndrome_of` (all 16,384 Steane errors), ranks and $k$, membership, sign blindness, normalizer as a null space, pairing-algorithm traces, validity of library logical pairs, brute-force distance costs, exercise answers | 2026-11-25 (session 4) | 65 PASS, 0 FAIL | `verify_ch12.output.txt` |
| `verify_ch13.py` | Chapter 13: CSS construction and condition, $k$ and $d = \min(d_X,d_Z)$, Hamming code and its dual, Steane logicals and states (13.8) against `encode`, transversal $H$, encoder structure, separate decoding (own Hamming decoder and `decoders`) vs joint table at every weight, the 147 and the 42 triples, exact rates and break-even, every E5.1 number read from `results/phase5_steane.csv` and `.json`, examples and exercise answers ($[[15,7,3]]$; extended Hamming gives $k = 0$) | 2026-11-25 (session 4) | 64 PASS, 0 FAIL | `verify_ch13.output.txt` |
| `verify_ch14.py` | Chapter 14: memory figures, conjugation tables of $H$, $S$ and all 16 CNOT images with signs, $T$ not Clifford, tableau vs statevector on random circuits, every repository update rule vs matrices, Theorem 14.1 (50/50 or certain) and uniform records, Pauli frames (matrices and Stim), tableau vs Stim states, every E6.1 and E6.2 number from `results/` including the 13-vs-7 single-record finding, examples and exercises (memory circuit with inserted errors) | 2026-11-25 (session 4b) | 50 PASS, 0 FAIL | `verify_ch14.output.txt` |
| `verify_ch15.py` | Chapter 15: a hand-written repetition-code circuit (sizes, record, detectors, 8 single faults, 10-line DEM, merging, depolarizing $2r/3$, `fault_list`), exact detector probabilities vs `surface.detection_probabilities` and $10^6$ sampled shots, generated surface-code circuit (counts for five $(d,r)$, time slices, instructions, `REPEAT`/`SHIFT_COORDS`), graph-like errors and `decompose_errors`, $Y$/$Z$ error symptoms and timing, examples and exercises | 2026-11-25 (session 4b) | 49 PASS, 0 FAIL | `verify_ch15.output.txt` |
| `verify_ch16.py` | Chapter 16: $d = 3$ supports by hand, Stim's qubit numbering, overlaps 0/2 and (16.1), excluded side checks, (16.2)–(16.3) with own GF(2) rank ($d \le 11$), degrees, the unrotated planar code ($[[13,1,3]]$), logical operators and equivalences, distance by brute force ($d = 3$ all Paulis, $d = 5$ one letter), the 8 weight-3 $Z$ logicals, CNOT layers, collision and consistency rules, identity (16.4), rebuild = Stim, an inconsistent order (random detectors), backward images of $Z_a$, hook shapes, first-round state, `checks_from_circuit`, `shortest_graphlike_error`, exercises | 2026-11-25 (session 5) | 65 PASS, 0 FAIL | `verify_ch16.output.txt` |
| `verify_ch17.py` | Chapter 17: detector XORs vs `compile_m2d_converter` (both bases), history ⇄ events, counts and slices (10 circuits), 19 single/double faults, twin/dep decoding-graph counts, E7.1 formulas vs enumeration, every E7.1 number re-derived from the CSV/JSON (predictions also vs Stim's error model; p-values with SciPy, Wilson own), the phase7 note's tables, the $X$/$Z$ firing gap by source (first order, $d = 3, 5, 7$), examples and exercises | 2026-11-25 (session 5) | 68 PASS, 0 FAIL | `verify_ch17.output.txt` |
| `investigate_d8_steane_decoders.py` | Open question D8: joint vs separate decoding of the Steane code over all 16,384 errors; disagreement counts; coset weight enumerators per syndrome; most-likely-class check at five $p$; a biased channel where the tie breaks | 2026-11-25 (session 4b) | 19 PASS, 0 FAIL | `investigate_d8_steane_decoders.output.txt` |
| `qc_volume2.py` | Volume II mechanical QC (same checks as `qc_volume1.py`; cross-references and equation tags resolved across Volumes I–II) | 2026-11-25 (session 4) | no hard problems | `qc_volume2.output.txt` |
| `investigate_a10_cnot_order.py` | Open question A10: fault distance of Stim's rotated memory circuits ($d$ = 3, 5, 7, both bases) with Stim's order and two re-ordered variants, using `shortest_graphlike_error` and `search_for_undetectable_logical_errors`; validity checks on the re-ordered circuits; small PyMatching illustration | 2026-11-25 (session 3) | 82 PASS, 0 FAIL | `investigate_a10_cnot_order.output.txt` |
| `qc_volume1.py` | Volume I mechanical QC: A–K structure, exercise ↔ solution pairing, every repository path, `module.name` and test name exists, cross-references resolve, equation tags, script references | 2026-11-25 (session 3) | no hard problems | `qc_volume1.output.txt` |

Environment of the recorded runs: Python 3.14.7, numpy 2.5.4, stim 1.16.0, pymatching 2.4.0 (project `.venv`),
repository commit `2c2fcda` (branch `study`, working tree clean apart from this companion) for session 1; commit
`ec6d5db` for session 2, when all five scripts were re-run (outputs of the first four byte-identical to session 1). Session 3:
commit `6349e27` plus this session's uncommitted companion files; all nine `verify_*` scripts and the A10 script re-run
at the end of the session, every output byte-identical to the saved one (451 + 82 checks, all PASS). Session 4:
the three Volume II scripts were added (209 checks); all scripts re-run at the end of the session (see PROGRESS.md). Session 5: `verify_ch16.py` and `verify_ch17.py` added (133 checks); all scripts re-run at the end of the session (see PROGRESS.md).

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
