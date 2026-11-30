# 2026-11-08, Topic 0 (setup)
## Learned
- What a virtual environment is.
- Creating a virtual environment (venv).
- What a test is.
- Built the Hadamard matrix with np.array; learnt np.eye and np.sqrt functions of numpy, that represent identity matrix, and square root respectively.
- allclose function of numpy, used to check whether 2 matrices are APPROXIMATELY equal
## Verified
- Hadamard gate applied twice gives identity matrix (via pytest)
- Removing factor of 1/sqrt(2) caused the assert to fail, because it gives another matrix on multiplying, that's not identity, rather a multiple of identity (that has factor of 2).
- np.array_equal(H@H,I) is False though np.allclose(H@H,I) is true. Off-diagonal entries are slightly below 0 (about -2.2e-17).
## Unclear
- But the approximation, and minor floating-point related errors are still unclear.
## Next Step
- Learning GF(2) arithmetic

# 2026-11-11, Phase 0 (Foundations: GF(2) linear algebra + confidence intervals)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). "Learned"
lists what the phase covers and what the code demonstrates. Kshitij has not studied it
yet; the study note is docs/study/phase0.md._

**Milestone status: COMPLETE** (exit criteria: pytest green, interval tests pass).
## Learned
- GF(2) arithmetic: add = XOR, multiply = AND, reduce mod 2 after every step. (ESTABLISHED)
- `src/qec/gf2.py`: `as_gf2`, `add`, `matmul`, `rref`, `rank`, `nullspace`, `solve`.
- A matrix can have different ranks over the reals and over GF(2): [[1,1,0],[0,1,1],[1,0,1]] has rank 3 and rank 2. (DERIVED by hand, confirmed by test)
- `src/qec/stats.py`: binomial pmf / cdf / tail, and Wald, Wilson and Clopper-Pearson intervals.
- Wilson is the project's default interval; Wald collapses to [0, 0] when no failures are seen. (DERIVED)
## Verified
- Tests were written first and failed before the implementation existed
  (`ModuleNotFoundError: No module named 'qec'`, 2 collection errors). All 49 passed on
  the first run of the implementation.
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_gates.py .                                                    [  2%]
  tests/test_gf2.py .....................                                  [ 44%]
  tests/test_stats.py ...........................                          [100%]

  ============================== 49 passed in 1.43s ==============================
  ```
- GF(2): hand-computed rref / rank / nullspace / solve cases; brute force over every binary vector with plain NumPy integers mod 2 on 80 matrices (random, low-rank, zero; seed 20261111); rank-nullity; rank(A) = rank(A^T); the null space of the Hamming(7,4) check matrix has 16 codewords and minimum weight 3.
- Intervals: closed forms at k = 0 and k = n; Wilson endpoints solve the score equation; agreement with SciPy 1.18.1 (`binomtest(...).proportion_ci`) to 1e-12 for Wilson and 1e-9 for Clopper-Pearson.
- Exact coverage at n = 50, p = 0.02 (DERIVED by exact summation, no sampling): Wald 0.635, Wilson 0.922, Clopper-Pearson 0.982. The Wald and Wilson values were estimated by hand as 0.64 and 0.92 before running.
- Environment: stim 1.16.0, pymatching 2.4.0, sinter 1.16.0 installed and imported; one Stim Bell-pair sample ran. Two earlier install attempts failed on the connection to files.pythonhosted.org; the third succeeded with no change on my side.
## Unclear
- No CLAUDE.md exists, so the "usual teach first rule" it is supposed to contain was not read (decision D0.2).
- Wilson coverage is approximate: it was below 95% for some (n, p), e.g. 0.922 at n = 50, p = 0.02 and 0.935 at n = 50, p = 0.5. Results near a decision boundary should also quote Clopper-Pearson.
- `clopper_pearson_interval` cost grows with min(k, n - k). It was tested up to n = 1000 and at (k = 3, n = 10^6). Its speed and accuracy when both k and n - k are in the millions are UNVERIFIED.
- `binomial_pmf` was checked against exact rational arithmetic only up to n = 2000.
- The three statistics references in the study note are recalled from memory and need checking.
## Next Step
- Phase 1: repetition code and Hamming(7,4) with syndrome decoding; Monte Carlo logical error rate against the analytic majority-vote formula.

# 2026-11-11, Phase 1 (Classical error correction: repetition and Hamming codes)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase1.md._

**Milestone status: COMPLETE** (exit criterion: simulated and analytic error rates
agree within the stated uncertainty across a range of p). One caveat is recorded under
"Unclear": the first run had more borderline misses than expected, which was followed
up and attributed to chance.
## Learned
- A linear code is the null space of a parity-check matrix H; the syndrome H r depends only on the error. (ESTABLISHED)
- `src/qec/classical.py`: `LinearCode` (encode, syndrome, lookup-table decoder, exact block error rate), `repetition_code`, `hamming_7_4`, `majority_vote`, `sample_bit_flips`, `count_block_errors`.
- Majority vote over n bits fails with probability P(at least (n+1)/2 flips); for n = 3 this is 3p² - 2p³. Hamming(7,4) fails with probability 1 - (1-p)^7 - 7p(1-p)^6. (DERIVED)
- For small p the failure rate goes like p^(t+1) for a code that corrects t errors. (DERIVED)
- `stats.binomial_two_sided_p_value` (exact test), `src/qec/provenance.py` (run metadata), `src/qec/plotting.py` (figure style).
## Verified
- Tests were written first and failed before the implementation existed (`ImportError: cannot import name 'provenance'`, 2 collection errors). All 80 passed on the first run of the implementation.
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [ 28%]
  tests/test_gates.py .                                                    [ 30%]
  tests/test_gf2.py .....................                                  [ 56%]
  tests/test_provenance.py ....                                            [ 61%]
  tests/test_stats.py ...............................                      [100%]

  ============================== 80 passed in 3.08s ==============================
  ```
- Without sampling (DERIVED, exhaustive over all error patterns): the syndrome decoder equals majority vote on every word for n = 3, 5, 7; repetition decoding fails exactly when (n+1)/2 or more bits flip; Hamming decoding succeeds exactly for 0 or 1 flips; the exact error rate equals the binomial-tail formulas to 1e-12.
- Hand cases: Hamming encodes 1011 as 0110011; flipping position 5 gives syndrome 101.
- With sampling (SIMULATED, logs/experiment_log.md E1.1 to E1.3): 633,302,818 shots over four seeds; every run passed the rule fixed before it ran. Main run: 36 points, smallest p-value 0.019 against a threshold of 0.00028.
- Negative control: the same test rejects two deliberately wrong formulas (`test_monte_carlo_rejects_deliberately_wrong_formulas`).
## Unclear
- E1.1 had 5 of 36 95% intervals missing the formula (1.8 expected, 3.2% chance). The follow-ups were not planned in advance. They came out clean (replication: 2 of 36; the one persistent point: 236,628 failures against 236,800 expected in 2e8 shots), so the misses are attributed to chance, but a follow-up chosen after seeing data is weaker evidence than a planned one.
- The E1.3 plan was written before its run but not committed separately, so its timing is not provable from git.
- Three points (repetition n=5 at p=0.01; n=7 at p=0.01 and 0.02) have fewer than 1000 failures. They agree with the formula but are weak checks.
- The lookup-table decoder needs 2^(n-k) rows and was only exercised up to n = 7.
- `plotting.py` and the experiment script have no unit tests; the script was smoke-tested by hand and the figure was inspected by eye.
## Next Step
- Phase 2: statevector simulator in NumPy (gates, tensor products, measurement, Pauli algebra), building on the existing H·H = I test.


# 2026-11-11, Phase 2 (Quantum basics: statevector simulator and Pauli algebra)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase2.md._

**Milestone status: COMPLETE** (exit criterion: all tests green).
## Learned
- A state of n qubits is a vector of 2^n complex amplitudes; gates are unitary matrices; measurement follows the Born rule and collapses the state. (ESTABLISHED)
- `src/qec/statevector.py`: gates H, X, Y, Z, S, T, CNOT; `kron`, `basis_state`, `apply_gate`, `apply_circuit`, `operator_on`, `probabilities`, `project`, `measure`, `sample_bitstrings`, `equal_up_to_global_phase`.
- `src/qec/pauli.py`: `pauli_matrix`, `pauli_multiply`, `paulis_commute`, `apply_pauli`, `pauli_expectation`, `weight`.
- Two Pauli strings commute exactly when they differ (both non-identity) on an even number of qubits. (ESTABLISHED; checked against matrices)
- CNOT copies an X error from control to target and a Z error from target to control. (ESTABLISHED; checked against matrices)
- Project convention: qubit 0 is the leftmost bit.
## Verified
- Tests were written first and failed before the implementation existed (`ImportError: cannot import name 'statevector'`, 3 collection errors). All 128 passed on the first run of the implementation.
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [ 17%]
  tests/test_gates.py ...........                                          [ 26%]
  tests/test_gf2.py .....................                                  [ 42%]
  tests/test_pauli.py ...............                                      [ 54%]
  tests/test_provenance.py ....                                            [ 57%]
  tests/test_statevector.py .......................                        [ 75%]
  tests/test_stats.py ...............................                      [100%]

  ============================= 128 passed in 3.56s ==============================
  ```
- The plan's four named tests: H² = I (your original test, unchanged, plus the library's H), Bell state, Pauli anticommutation, norm preservation (random 300-gate circuits, error below 1e-12).
- `apply_gate` agrees with a full matrix rebuilt independently from the definition, on 13 combinations of qubit count and target order with random unitaries.
- Sampled measurement frequencies agree with the Born rule by the exact binomial test (200,000 shots on a 3-qubit state, fixed seed).
- Pauli label rules agree with matrices for all 16 single-qubit products and all 256 two-qubit pairs.
- Mutation check (real output of `python scripts/mutation_check.py`, run on the final code):
  ```
  CAUGHT | apply_gate: forget to move the axes back | 7 failed, 42 passed in 0.66s
  CAUGHT | sample_bitstrings: reversed qubit order | 2 failed, 47 passed in 0.52s
  CAUGHT | project: forget to renormalise | 2 failed, 47 passed in 0.62s
  CAUGHT | T gate: wrong angle | 2 failed, 47 passed in 0.62s
  CAUGHT | Pauli product: wrong sign for XY | 3 failed, 46 passed in 0.67s
  CAUGHT | paulis_commute: parity inverted | 4 failed, 45 passed in 0.62s
  6 of 6 planted bugs were caught
  ```
## Unclear
- The mutation check covers six hand-picked bugs in Phase 2 code only. It is a spot check; Phases 0 and 1 have no such check beyond Phase 1's wrong-formula control.
- The simulator was tested up to 5 qubits. Its speed and memory at the 17 qubits Phase 4 may need are UNVERIFIED.
- "Qiskit numbers bits from the right" is a recollection, not checked (Qiskit is reserved for Phase 4).
- No density matrices yet; mixed states are left to Phase 3.
## Next Step
- Phase 3: bit-flip and depolarizing channels in NumPy, plus written definitions of code-capacity, phenomenological and circuit-level noise.


# 2026-11-11, Phase 3 (Noise models)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase3.md._

**Milestone status: COMPLETE** (exit criterion: sampled channel statistics match
theory). The written definitions of the three noise levels are in docs/noise_models.md.
## Learned
- A Pauli channel is a table of probabilities for I, X, Y, Z. X and Y flip a 0/1 measurement; Z and Y flip a +/- measurement. (DERIVED, tested against the simulator)
- depolarizing(p) applies X, Y, Z with probability p/3 each, so it flips a measurement with probability 2p/3 and scrambles the state completely at p = 3/4. (DERIVED)
- Two-qubit depolarizing gives each qubit depolarizing(4p/5), but the two errors are correlated. (DERIVED)
- Applying one random Pauli per shot gives, on average, exactly the channel's action on a density matrix. (DERIVED, tested)
- Code-capacity, phenomenological and circuit-level noise: what each allows to fail and which phase uses which. (ESTABLISHED terminology)
- `src/qec/noise.py` (channels, exact action, sampling) and `src/qec/experiment.py` (comparison with theory, run summary, results files).
## Verified
- Tests were written first and failed before the implementation existed (`ImportError: cannot import name 'noise'`, 2 collection errors).
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [ 14%]
  tests/test_experiment.py ........                                        [ 19%]
  tests/test_gates.py ...........                                          [ 25%]
  tests/test_gf2.py .....................                                  [ 38%]
  tests/test_noise.py .........................                            [ 53%]
  tests/test_pauli.py ...............                                      [ 63%]
  tests/test_provenance.py ....                                            [ 65%]
  tests/test_statevector.py .......................                        [ 79%]
  tests/test_stats.py .................................                    [100%]

  ============================= 163 passed in 2.93s ==============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, run on the final code):
  ```
  CAUGHT | rref: also clears the pivot row itself | 1 failed in 0.29s
  CAUGHT | wilson_interval: wrong constant in the half-width | 1 failed, 24 passed in 0.78s
  CAUGHT | binomial tails: stop summing far too early | 1 failed, 13 passed in 0.31s
  CAUGHT | Hamming code: one wrong entry in the check matrix | 1 failed, 1 passed in 0.29s
  CAUGHT | count_block_errors: compares with the received word | 1 failed, 19 passed in 0.34s
  CAUGHT | apply_gate: forget to move the axes back | 1 failed, 73 passed in 0.90s
  CAUGHT | sample_bitstrings: reversed qubit order | 1 failed, 127 passed, 1 skipped in 1.35s
  CAUGHT | project: forget to renormalise | 1 failed, 123 passed, 1 skipped in 1.18s
  CAUGHT | T gate: wrong angle | 1 failed, 33 passed in 0.82s
  CAUGHT | Pauli product: wrong sign for XY | 1 failed, 92 passed in 1.04s
  CAUGHT | paulis_commute: parity inverted | 1 failed, 95 passed in 1.05s
  CAUGHT | depolarizing: p/4 per Pauli instead of p/3 | 1 failed, 63 passed in 0.90s
  CAUGHT | two_qubit_depolarizing: p/16 instead of p/15 | 1 failed, 64 passed in 0.89s
  CAUGHT | has_z: treats X as a phase flip | 1 failed, 80 passed in 0.92s
  CAUGHT | sample_codes: ignores the probabilities | 1 failed, 82 passed in 0.91s
  CAUGHT | summarise: no Bonferroni correction | 1 failed, 25 passed in 0.78s
  CAUGHT | summarise: counts certain outcomes as possible chance misses | 1 failed, 28 passed in 0.81s
  17 of 17 planted bugs were caught
  ```
- Without sampling: Kraus completeness; bit flip, phase flip and depolarizing on |0> and |+> by hand; Bloch-vector shrink factors; depolarizing as mixing with I/2 at 4p/3; two-qubit depolarizing marginal 4p/5 and full scrambling at 15/16.
- With sampling (SIMULATED, logs/experiment_log.md): E3.1, 42 counts of 1,000,000 shots, PASS by the rule fixed in advance (smallest p-value 0.0088, threshold 0.00024); the 14 counts with theory 0 were exactly 0. E3.2, 6,000 calibration repeats: CALIBRATED (mean z² 1.011, 1.004, 1.025; 300 of 6,000 intervals miss).
- Negative control: "depolarizing(p) flips with probability p" is rejected by the tests.
## Corrections to earlier phases
- Phase 0 code: `binomial_tail` and `binomial_cdf` returned 0 for tails below about 1e-16 and were slow for large counts. Rewritten and tested (decision D3.7). No earlier logged number changes.
- Phase 0 test: one `binomial_pmf` comparison (n = 500, k = 499) could not fail because of a default tolerance. Fixed; the code passes the stricter test.
- Phase 1 tests: seven exact-formula comparisons tightened (decision D3.11). All pass.
- Phase 0 "Unclear" item resolved: Clopper-Pearson and the tails now agree with SciPy up to n = 10,000,000.
## Unclear
- Across E1.1 to E3.1, 12 of 106 95% intervals missed the theory (5.3 expected, a 0.7% event). E3.2 found the samplers calibrated, so this is attributed to chance. E3.2 was added after seeing the data and covers three samplers at one setting each.
- The threshold figures in docs/noise_models.md (about 10%, 3%, 0.5 to 1%) and its two references are recollections, marked UNVERIFIED.
- The mapping of the phenomenological model to Stim's parameters is UNVERIFIED until Phase 7. Stim's help text was read; Stim was not run.
- Only Pauli noise is modelled. That is a limitation of the whole project, not something to fix.
- The two experiment scripts' plotting code has no unit tests; the figures were inspected by eye.
## Next Step
- Phase 4: the 3-qubit bit-flip code and the Shor 9-qubit code in NumPy under code-capacity noise; verify 3p² - 2p³ (DERIVED, then SIMULATED); demo notebook. This completes the MVP.


# 2026-11-11, Phase 4 (First quantum codes: 3-qubit bit-flip code and Shor code)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase4.md._

**Milestone status: COMPLETE** (exit criterion: MVP complete; the demo notebook runs
end to end). The MVP, Phases 0 to 4, is done.
## Learned
- A quantum code measures parities (stabilizers), not the data, so the stored qubit is not disturbed. An error shows up as the stabilizers it anticommutes with. (ESTABLISHED; tested)
- A logical error is the decoder completing a logical operator. It leaves no trace in the checks. (ESTABLISHED; tested)
- The 3-qubit code under bit-flip noise fails with probability 3p² - 2p³, like the classical repetition code. It cannot see phase flips, so under depolarizing noise it is worse than a bare qubit (about 2p). (DERIVED, then SIMULATED)
- The Shor code corrects every single-qubit Pauli error, and any single-qubit error at all once the syndrome is measured. It fails on 117 of the 324 two-qubit errors, so its rate starts as 13p². (DERIVED; tested exhaustively)
- For code-capacity depolarizing noise and this lookup decoder, the Shor code beats a bare qubit below p = 0.1049. (DERIVED from the exact formula)
- `src/qec/codes.py` (`StabilizerCode`, `three_qubit_code`, `shor_code`, `measure_syndrome_with_ancillas`, `count_failures_by_simulation`, `pseudo_threshold`) and, in `pauli.py`, `label_to_xz`, `project_pauli`, `measure_pauli`.
## Verified
- Tests were written first and failed before the implementation existed (`ImportError: cannot import name 'codes'`). All passed on the first run of the implementation, including the count 117, which was derived by hand beforehand.
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [ 11%]
  tests/test_codes.py ............................                         [ 25%]
  tests/test_experiment.py ........                                        [ 29%]
  tests/test_gates.py ...........                                          [ 34%]
  tests/test_gf2.py .....................                                  [ 44%]
  tests/test_noise.py .........................                            [ 57%]
  tests/test_notebook.py .                                                 [ 57%]
  tests/test_pauli.py .....................                                [ 67%]
  tests/test_provenance.py ....                                            [ 69%]
  tests/test_qiskit_crosscheck.py .....                                    [ 72%]
  tests/test_statevector.py .......................                        [ 83%]
  tests/test_stats.py .................................                    [100%]

  ============================= 203 passed in 8.91s ==============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, last 8 of its 25 lines; the first 17 planted bugs are those of Phases 0 to 3 and were also all caught):
  ```
  CAUGHT | label_to_xz: Y loses its phase-flip part | 1 failed, 131 passed, 1 skipped in 3.83s
  CAUGHT | measure_pauli: probabilities of +1 and -1 swapped | 1 failed, 30 passed, 1 warning in 1.49s
  CAUGHT | syndrome: X and Z parts of the stabilizers swapped | 1 failed, 29 passed in 1.49s
  CAUGHT | decoder table: not the lightest error | 1 failed, 29 passed in 1.48s
  CAUGHT | failure rule: only checks one logical operator | 1 failed, 38 passed in 1.55s
  CAUGHT | Shor encoding: one Hadamard missing | 1 failed, 26 passed in 1.50s
  CAUGHT | ancilla circuit: a CNOT from the wrong qubit | 1 failed, 31 passed in 1.58s
  24 of 24 planted bugs were caught
  ```
- Exhaustive, through the simulator: all 27 single-qubit Pauli errors on the Shor code are corrected; all 64 Pauli patterns on the 3-qubit code behave as the algebraic rule says; so do all 351 errors of weight 1 or 2 and 150 random ones on the Shor code.
- 36 random single-qubit rotations on the Shor code are corrected exactly, with random syndromes.
- The helper-qubit circuit for the 3-qubit code gives the same syndromes as direct measurement, and Qiskit 2.6.2 gives the same state vector for that circuit (optional test, 5 cases).
- SIMULATED (logs/experiment_log.md): E4.1, 29 points, 26,347,701 shots, PASS by the rule fixed in advance, two arms with every shot on the simulator. E4.2, 60,000,000 shots on one point, consistent with the prediction (p-value 0.72).
- `notebooks/demo_mvp.ipynb` runs end to end in a fresh kernel (`tests/test_notebook.py`).
## Corrections to earlier phases
- Phase 2 left "Qiskit numbers bits from the right" UNVERIFIED. It is now checked: X on qubit 0 of two qubits is index 1 in Qiskit and index 2 here.
- Phase 2 left the simulator's speed beyond 5 qubits UNVERIFIED. Measured here: about 0.7 ms per complete Shor-code shot on 9 qubits. Nothing in the MVP needed 17 qubits, because stabilizers are measured directly (decision D4.2).
## Unclear
- In E4.1 the Shor point at p = 0.005 was 3.2 standard errors high (p-value 0.0016, above the pass threshold). E4.2 found nothing there. E4.2 was chosen after seeing the data.
- The independent, fully simulated arm for the Shor code has three points, the lowest at p = 0.05. Below that, the p² behaviour rests on the enumeration and the tests.
- The "144 failures for a decoder that treats X and Z separately" remark is derived by hand only. No such decoder exists in the code yet.
- Everything is code-capacity noise with perfect checks. How these codes behave with noisy measurements is not addressed.
- The lookup decoder needs all 4^n patterns in memory and stops being usable just above n = 9.
- The figure code in the experiment script has no unit tests; the figure was inspected by eye.
## Next Step
- Phase 5: stabilizer formalism and CSS codes: check-matrix representation, commutation through GF(2), the Steane [[7,1,3]] code, and a first cross-check against Stim.


# 2026-11-11, Phase 5 (Stabilizer formalism, CSS codes, the Steane code, first use of Stim)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase5.md._

**Milestone status: COMPLETE** (exit criteria: stabilizers commute, logicals commute
with stabilizers, Steane corrects all single-qubit errors).
## Learned
- A Pauli string is 2n bits [ x | z ]; a list of strings is a check matrix. Two strings anticommute when x1·z2 + z1·x2 is odd. (ESTABLISHED; checked against the letter rule)
- Rank, null space and solving over GF(2) then answer: do the checks commute, are they independent, how many qubits are stored (k = n - rank), is a string a product of checks, what are the logical operators, what is the distance.
- A CSS code is two classical check matrices with Hx·Hzᵀ = 0. The Steane [[7,1,3]] code uses the Hamming(7,4) matrix for both, so its decoding is Hamming decoding twice. (ESTABLISHED; tested)
- The Steane code corrects all 21 single-qubit Pauli errors and fails on 147 of the 189 two-qubit ones, so its logical error rate starts as 16.3 p². It beats a bare qubit below p = 0.0811 for code-capacity depolarizing noise and this decoder. (DERIVED)
- `src/qec/stabilizer.py`: `check_matrix`, `commutation_matrix`, `all_commute`, `is_independent`, `num_logical_qubits`, `in_group`, `normalizer`, `logical_operators`, `distance`, `css_check_matrix`, `css_stabilizers`. `codes.steane_code`.
- Stim basics: `PauliString`, `TableauSimulator`, `MPP` measurements, `X_ERROR`; identity is written `_`; a result of 1 means -1; `state_vector(endian="big")` matches this project's qubit order.
## Verified
- Tests were written first and failed before the implementation existed (`ImportError: cannot import name 'stabilizer'`, 3 collection errors). All passed on the first run of the implementation, including the count 147, derived by hand beforehand. One test case (the five-qubit code) was added after the implementation existed.
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [  9%]
  tests/test_codes.py ........................................             [ 26%]
  tests/test_experiment.py ........                                        [ 29%]
  tests/test_gates.py ...........                                          [ 34%]
  tests/test_gf2.py .....................                                  [ 42%]
  tests/test_noise.py .........................                            [ 53%]
  tests/test_notebook.py .                                                 [ 53%]
  tests/test_pauli.py .....................                                [ 62%]
  tests/test_provenance.py ....                                            [ 64%]
  tests/test_qiskit_crosscheck.py .....                                    [ 66%]
  tests/test_stabilizer.py .................                               [ 73%]
  tests/test_statevector.py .......................                        [ 82%]
  tests/test_stats.py .................................                    [ 96%]
  tests/test_stim_crosscheck.py ........                                   [100%]

  ============================= 240 passed in 10.41s =============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, last 8 of its 32 lines; the 24 planted bugs of Phases 0 to 4 were also all caught):
  ```
  CAUGHT | commutation_matrix: x and z halves not swapped | 1 failed, 51 passed in 3.63s
  CAUGHT | in_group: always says yes | 1 failed, 165 passed, 2 skipped in 4.85s
  CAUGHT | css_check_matrix: accepts checks that anticommute | 1 failed, 173 passed, 2 skipped in 4.92s
  CAUGHT | distance: counts stabilizers as logical operators | 1 failed, 170 passed, 2 skipped in 4.92s
  CAUGHT | logical_operators: remaining strings are not adjusted | 1 failed, 168 passed, 2 skipped in 4.89s
  CAUGHT | Steane encoding: a CNOT to the wrong qubit | 1 failed, 52 passed in 3.61s
  CAUGHT | encode: stored qubit placed on the wrong wire | 1 failed, 25 passed in 1.57s
  31 of 31 planted bugs were caught
  ```
- The plan's three exit checks, through GF(2): the stabilizers of the 3-qubit, Shor, Steane, [[4,2,2]] and five-qubit codes commute; the textbook logical operators commute with the stabilizers and anticommute with each other; the Steane code corrects all 21 single-qubit Pauli errors (exhaustive, through the simulator) and 21 random single-qubit rotations.
- Known parameters reproduced: k = 1, 2, 1, 1, 1 and distance 1, 2, 3, 3, 3 for the 3-qubit, [[4,2,2]], five-qubit, Steane and Shor codes.
- Group membership agrees with a brute-force list of all products of the generators.
- The Steane encoding circuit agrees with the hand-written basis states, with a projector construction, and with Stim.
- Against Stim 1.16.0: products, commutation and binary form of 200 random pairs of Pauli strings; state vectors of Bell, GHZ and 12 encoded states; expectation values; the syndromes of all 57 single-qubit errors on the three codes; the stabilizer group of each |0_L>; and one sampled result (bit-flip noise on the 3-qubit code against 3p² - 2p³, with a negative control).
- SIMULATED (logs/experiment_log.md, E5.1): 11 points, 8,781,354 shots, PASS by the rule fixed in advance; four points with every shot on the simulator.
## Unclear
- `logical_operators` returns a valid pair per stored qubit, but not the lightest one, and which of the two it calls "X" is a convention. Nothing later should rely on that naming.
- Check matrices drop signs. Any later question about which state a set of checks fixes needs signs from elsewhere.
- The distance routine is brute force and was run only up to n = 9.
- The remark that a decoder treating X and Z separately also fails on 147 weight-2 errors of the Steane code is derived by hand only.
- The Stim reference (Gidney 2021, arXiv:2103.02202) is recalled from memory and marked for checking.
- Steane against Shor is compared under one noise model and one decoder. It is not a ranking.
## Next Step
- Phase 6: stabilizer simulation: Stim sampling for the earlier codes, and Stim against the NumPy simulator on small random Clifford circuits.


# 2026-11-12, Phase 6 (Stabilizer simulation: Stim sampling, random Clifford circuits, tableau simulator)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase6.md._

**Milestone status: COMPLETE** (exit criterion: agreement checks pass). The optional
tableau simulator was also built.
## Learned
- A state reached with Clifford gates and measurements is fixed by n signed Pauli strings; gates rewrite the list, so it can be simulated without 2^n amplitudes. (ESTABLISHED)
- Every measurement in such a circuit is certain or exactly 50/50, so all possible records are equally likely, each with probability 2^-(number of coin flips). (ESTABLISHED; tested)
- With an entangled reference qubit, one Stim shot shows any logical error (X, Y or Z).
- `src/qec/clifford.py` (random circuits with measurements, exact record distribution), `src/qec/stim_tools.py` (translation to Stim, memory circuit, Stim sampling decoded by our table), `src/qec/tableau.py` (our own stabilizer simulator).
## Verified
- Tests for `clifford` and `stim_tools` were written first and failed before the implementation existed (`ImportError: cannot import name 'stim_tools'`); all passed on the first run of the implementation. The same holds for the first 20 tableau tests. Three more tableau tests were written afterwards (see "Problems found").
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [  8%]
  tests/test_clifford.py ........                                          [ 11%]
  tests/test_codes.py ........................................             [ 25%]
  tests/test_experiment.py ........                                        [ 28%]
  tests/test_gates.py ...........                                          [ 32%]
  tests/test_gf2.py .....................                                  [ 39%]
  tests/test_noise.py .........................                            [ 48%]
  tests/test_notebook.py .                                                 [ 49%]
  tests/test_pauli.py .....................                                [ 56%]
  tests/test_provenance.py ....                                            [ 58%]
  tests/test_qiskit_crosscheck.py .....                                    [ 59%]
  tests/test_stabilizer.py .................                               [ 65%]
  tests/test_statevector.py .......................                        [ 74%]
  tests/test_stats.py .................................                    [ 86%]
  tests/test_stim_crosscheck.py ........                                   [ 88%]
  tests/test_stim_tools.py ........                                        [ 91%]
  tests/test_tableau.py .......................                            [100%]

  ============================= 279 passed in 22.06s =============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, last 10 of its 41 lines; the 31 planted bugs of Phases 0 to 5 were also all caught):
  ```
  CAUGHT | record_distribution: probabilities not multiplied along a branch | 1 failed, 1 passed in 0.11s
  CAUGHT | failed_shots: needs both logical checks to be wrong | 1 failed, 2 passed in 0.84s
  CAUGHT | memory_circuit: logical X paired with Z on the reference | 1 failed, 1 passed in 0.46s
  CAUGHT | table_logical_flips: the two answers swapped | 1 failed, 248 passed, 2 skipped in 10.54s
  CAUGHT | tableau CNOT: sign rule wrong | 1 failed, 1 passed in 0.10s
  CAUGHT | tableau Y gate: sign rule wrong | 1 failed, 15 passed in 0.10s
  CAUGHT | tableau phase rule: Y times something has the wrong sign | 1 failed in 0.09s
  CAUGHT | tableau measurement: certain outcomes always reported as 0 | 1 failed, 1 passed in 0.09s
  CAUGHT | tableau measurement: other rows not updated after a random outcome | 1 failed, 1 passed in 0.09s
  40 of 40 planted bugs were caught
  ```
- Exact, against Stim: state vectors of 40 random measurement-free circuits; Stim's syndromes and the failure verdict for every error of weight 1 and 2 on the 3-qubit, Shor and Steane codes (each inserted by hand, no randomness).
- Tableau simulator, exact: hand-derived gate rules with signs; stabilizers after 60 random circuits have expectation +1 on our state vector and in Stim; on 150 random circuits with measurements every tested possible record can be followed with the right probability, and impossible records are refused.
- SIMULATED (logs/experiment_log.md): E6.1, 36 points, 405,127,717 Stim shots, PASS; Shor and Steane agree with their exact formulas down to p = 0.001. E6.2, 300 random circuits, zero exact mismatches, sampled check PASS (14 of 293 intervals miss, 14.7 expected).
## Problems found
- The planted-bug check caught a gap in my own tests: a wrong sign rule in the tableau simulator (products starting with Y) passed all 276 tests. A survey showed only about 1 random circuit in 300 exercises that rule. Three tests were added after the implementation (decision D6.8). The implementation was correct and unchanged.
- One of those new tests first produced an integer-overflow warning (unsigned bits passed where the rule subtracts); the test now passes signed integers.
- While writing these logs, a formatting slip put literal backslash-n sequences into the README and this log. Both files were restored from the previous commit and rewritten before committing.
## Unclear
- E6.1 is not an independent test of the decoder table: the table is ours on both sides. Only the sampling and measurements are Stim's.
- Our side of E6.2 stops at 6 qubits and 54 operations. Agreement there says nothing about large circuits.
- The gate set is H, S, X, Y, Z, CNOT with 0/1 measurements. Resets, other measurement bases and noise inside random circuits were not compared.
- The tableau simulator is slow (pure Python loops) and was tested up to 6 qubits. It is for understanding, not for experiments.
- The planted-bug check covers 40 hand-picked bugs. It found one gap; there may be others it does not probe.
- The Aaronson-Gottesman reference (arXiv:quant-ph/0406196) is recalled from memory and marked for checking.
## Next Step
- Phase 7: the surface code: Stim-generated rotated memory circuits; derive the qubit and detector counts first, then verify them for d = 3, 5, 7, and check that a noiseless run gives no detection events.

# 2026-11-12, Phase 7 (Surface code: layout, Stim's memory circuits, detectors)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase7.md._

**Milestone status: COMPLETE** (exit criteria: a noiseless run gives zero detection
events; detector and qubit counts match the derived formulas for d = 3, 5, 7).
## Learned
- The rotated surface code of distance d: d² data qubits on a grid, d² - 1 checks (squares alternating X/Z, two-qubit checks on the sides), one stored qubit. (ESTABLISHED; our layout is tested)
- A memory experiment runs r rounds of checks and then reads every data qubit. A detector is a set of measurements whose parity is certain without errors; there are r(d² - 1) of them. (DERIVED first, then confirmed on Stim's circuits)
- A data error fires a pair of detectors side by side, a wrong measurement a pair one after the other in time, an error at the edge a single one. (tested)
- What each of Stim's four noise settings adds to the circuit, and how often a detector fires because of it. (DERIVED, tested, SIMULATED)
- `src/qec/surface.py`: our own layout (`rotated_layout`), Stim's circuit (`memory_circuit`), counts read from a circuit, one error put in by hand (`with_fault`), exact firing probabilities (`detection_probabilities`).
## Verified
- Tests first: 108 tests were written before `surface.py` existed and before any surface-code circuit had been generated in this project. First run: `ImportError: cannot import name 'surface'`. All 108 passed on the first run of the implementation. That includes the conventions I had only recalled (coordinates, which check type sits on which side, the observable being the top row, Stim's qubit numbering, `num_qubits` = 26, 64, 118).
- 12 tests were added afterwards: 7 before the experiment ran (batched counting; Stim's search for the smallest undetected logical error) and 5 after it, while writing the study note (every row is the same logical Z; the order of the CNOTs). The CNOT-order test records what was read from the circuit; it is not a prediction.
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [  5%]
  tests/test_clifford.py ........                                          [  7%]
  tests/test_codes.py ........................................             [ 17%]
  tests/test_experiment.py ........                                        [ 19%]
  tests/test_gates.py ...........                                          [ 22%]
  tests/test_gf2.py .....................                                  [ 27%]
  tests/test_noise.py .........................                            [ 34%]
  tests/test_notebook.py .                                                 [ 34%]
  tests/test_pauli.py .....................                                [ 39%]
  tests/test_provenance.py ....                                            [ 40%]
  tests/test_qiskit_crosscheck.py .....                                    [ 41%]
  tests/test_stabilizer.py .................                               [ 46%]
  tests/test_statevector.py .......................                        [ 51%]
  tests/test_stats.py .................................                    [ 60%]
  tests/test_stim_crosscheck.py ........                                   [ 62%]
  tests/test_stim_tools.py ........                                        [ 64%]
  tests/test_surface.py .................................................. [ 76%]
  ......................................................................   [ 94%]
  tests/test_tableau.py .......................                            [100%]
  
  ============================= 399 passed in 36.60s =============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, last 14 of its 54 lines; the 40 planted bugs of Phases 0 to 6 were also all caught):
  ```
  CAUGHT | rotated_layout: X and Z squares swapped | 1 failed, 38 passed in 0.18s
  CAUGHT | rotated_layout: two-qubit X checks on the wrong sides | 1 failed, 38 passed in 0.18s
  CAUGHT | logical_labels: logical Z on a column instead of a row | 1 failed, 38 passed in 0.18s
  CAUGHT | expected_counts: too many detectors | 1 failed in 0.13s
  CAUGHT | circuit_counts: takes Stim's num_qubits as the number of qubits | 1 failed, 3 passed in 0.14s
  CAUGHT | checks_from_circuit: control and target mixed up | 1 failed, 51 passed in 0.31s
  CAUGHT | memory_circuit: p does not reach the reset noise | 1 failed, 89 passed in 0.45s
  CAUGHT | noise_locations: a two-qubit error split into two single ones | 1 failed, 98 passed in 0.94s
  CAUGHT | fault_paulis: two-qubit depolarizing with p/16 | 1 failed, 97 passed in 0.93s
  CAUGHT | with_fault: the error is placed at the end of the circuit | 1 failed, 82 passed in 0.40s
  CAUGHT | run_once: accepts random detectors | 1 failed, 96 passed in 0.91s
  CAUGHT | count_detection_events: only the last batch is counted | 1 failed, 82 passed in 0.43s
  CAUGHT | detection_probabilities: probabilities added, no odd-number rule | 1 failed, 99 passed in 0.96s
  53 of 53 planted bugs were caught
  ```
- Exact, our layout: checks commute, are independent and store one qubit (d = 3, 5, 7); lightest logical operator has weight d (d = 3 over all Pauli strings; d = 3 and 5 over X-only and Z-only strings).
- Exact, Stim's circuit against our layout: the checks read from the CNOTs are ours (d = 3, 5, 7, both bases); after one noiseless round every measured bit equals the value of our check operator on Stim's simulated state (d = 3, 5).
- Exact, counts: 17 / 49 / 97 qubits, r(d² - 1) detectors split as (d² - 1)/2, d² - 1, ..., (d² - 1)/2, and r(d² - 1) + d² measurements, for d = 3, 5, 7, rounds 1, 2, 3 and d, both bases.
- Exact, no noise: no detection event and no observable flip in 2000 shots, d = 3, 5, 7, rounds 1, 2 and d, both bases; a noisy run does produce events (negative control).
- Exact, single errors (d = 3 and 5, 3 rounds, Z basis): every X, Y, Z data error at the start of every round, every wrong measurement, every wrong reset fires exactly the detectors predicted from our layout, and flips the observable exactly when predicted.
- Exact, firing probabilities: hand formulas for three noise settings equal the enumeration of single errors to 14 digits (d = 3, 5; p = 0.01, 0.2); the enumeration equals Stim's own error analysis to 13 digits for gate noise and for all four settings together.
- SIMULATED (logs/experiment_log.md): E7.1, 240 detectors, 58,161,218 Stim shots, PASS (no point disagrees; 7 of 232 intervals miss, 11.6 expected).
## Problems found
- None in the library. Two mistakes in tests I added later: `1050 * (uint8 array)` overflowed (the known gotcha), and a call to a function name that does not exist (`pauli_product` for `pauli_multiply`). Both were fixed in the tests.
- A first version of `with_fault` in my plan used plain Pauli gates. That cannot work: Stim reports detection events relative to the circuit as written, so an added X gate fires nothing. Errors are put in as `X_ERROR(1)` instead (decision D7.3). This was noticed while writing the implementation, before it was first run.
- Everything passing on the first run is also what empty tests would do. The evidence that the tests have teeth is the planted-bug check: 13 bugs in `surface.py`, all caught.
## Unclear
- Distance 7 was not searched by our own code. Stim's search says 7, but it only considers single errors that fire at most two detectors.
- Why the order of the CNOTs protects the distance is recalled from the literature, not derived or tested here.
- The enumeration uses Stim to follow each single error through the circuit. Its agreement with Stim's error analysis compares two parts of Stim. The parts that do not depend on Stim's error handling are the hand formulas (three settings) and the layout tests.
- E7.1 covers d = 3 and 5, 3 rounds, Z basis, one detector of each kind (240 of the 960 detectors in its 20 circuits).
- X-type squares fire more often than Z-type ones under gate noise. The two extra H gates explain about 0.0027 of a 0.0037 gap by a first-order count (HYPOTHESIS); the rest is not explained.
- The single-error tests use the Z-basis circuit only. For the X basis, counts, zero events and the comparison with Stim's error analysis are tested.
- No decoder and no logical error rate yet. Nothing here says how well the code protects.
- References still to be verified by Kshitij: Dennis et al. arXiv:quant-ph/0110143, Fowler et al. arXiv:1208.0928.
## Next Step
- Phase 8: decoders. Lookup table for the distance-3 surface code under code-capacity noise against PyMatching (MWPM) on the same samples; say clearly where the two can be compared.

# 2026-11-12, Phase 8 (Decoders: lookup table, MWPM, union-find)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase8.md._

**Milestone status: COMPLETE** (exit criterion: MWPM matches lookup where both apply).
The optional union-find decoder was also built and validated on all errors of weight
up to (d-1)/2 for d = 3, 5, 7.
## Learned
- A decoder maps a syndrome to a correction and cannot avoid failing: for one kind of error it fails on exactly half of all error patterns, whatever it does. Its job is to fail on the unlikely ones. (DERIVED, tested)
- In a CSS code X errors and Z errors can be decoded apart. Each data qubit is then an edge between the one or two checks that see it, and decoding means pairing up the fired checks: minimum-weight perfect matching. (ESTABLISHED)
- For the rotated surface code, two lightest corrections for the same syndrome never differ by a logical operator (logical operators have odd weight, checks even). So every minimum-weight decoder has the same effect. (DERIVED, tested on every syndrome for d = 3 and 5)
- Union-find decoding: grow clusters around fired checks, then peel. Simpler, not always lightest. (ESTABLISHED idea; our numbers are for our simple version)
- Decoding X and Z apart counts a Y error twice; the full Pauli lookup counts it once and is a different decoder.
- Stim turns a circuit into a list of error mechanisms, and PyMatching turns that list into a weighted graph.
- `src/qec/decoders.py`: `Problem`, `LookupDecoder`, `MatchingDecoder`, `UnionFindDecoder`, exact failure counts (`failing_counts`, `pauli_failing_counts`), `stim_matching`, `count_stim_failures`. `surface.stabilizer_code(3)`.
## Verified
- Tests first: 79 tests were written before `decoders.py` existed; first run `ImportError: cannot import name 'decoders'`. Two of them held placeholders for numbers that only a listing of all patterns can give. On the first run that got past two slips of mine (see "Problems found"), all 77 others passed, including every hand-derived prediction: 256 of 512 patterns fail for any decoder; N_2 = 18 with exactly the 18 predicted pairs, for both letters; the eight weight-3 logical operators; 144 for separate decoding of Pauli errors; MWPM equal to the lookup on every syndrome for d = 3 and 5; Stim's error list (7 entries, two doubled); the weighted matcher equal to the lookup up to p = 0.3 and different at p = 0.36.
- 20 tests were added afterwards: 18 before the experiments ran (pinned counts, distance-5 counts with an independent count of N_3 = 292, `class_weights`, union-find details) and 2 after (one pinned union-find example, pinned break-even points).
- Earlier hand results now confirmed by code: decoding X and Z apart fails on 144 weight-2 errors of the Shor code and 147 of the Steane code (listed as "hand-derived only" since Phase 5).
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [  4%]
  tests/test_clifford.py ........                                          [  6%]
  tests/test_codes.py ........................................             [ 14%]
  tests/test_decoders.py ................................................. [ 24%]
  ..................................................                       [ 34%]
  tests/test_experiment.py ........                                        [ 35%]
  tests/test_gates.py ...........                                          [ 37%]
  tests/test_gf2.py .....................                                  [ 42%]
  tests/test_noise.py .........................                            [ 47%]
  tests/test_notebook.py .                                                 [ 47%]
  tests/test_pauli.py .....................                                [ 51%]
  tests/test_provenance.py ....                                            [ 52%]
  tests/test_qiskit_crosscheck.py .....                                    [ 53%]
  tests/test_stabilizer.py .................                               [ 56%]
  tests/test_statevector.py .......................                        [ 61%]
  tests/test_stats.py .................................                    [ 68%]
  tests/test_stim_crosscheck.py ........                                   [ 69%]
  tests/test_stim_tools.py ........                                        [ 71%]
  tests/test_surface.py .................................................. [ 81%]
  ......................................................................   [ 95%]
  tests/test_tableau.py .......................                            [100%]
  
  ============================= 498 passed in 43.49s =============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, last 16 of its 69 lines; the 53 planted bugs of Phases 0 to 7 were also all caught):
  ```
  CAUGHT | stabilizer_code: logical X and Z swapped | 1 failed, 142 passed in 11.73s
  CAUGHT | syndrome_index: last check most significant | 1 failed, 1 passed in 0.38s
  CAUGHT | surface_problems: X errors paired with the X checks | 1 failed in 0.38s
  CAUGHT | code_problems: X errors paired with the logical operator made of X | 1 failed, 2 passed in 0.71s
  CAUGHT | LookupDecoder: ties between logical classes never reported | 1 failed, 16 passed in 1.24s
  CAUGHT | MatchingDecoder: checks given to PyMatching in the wrong order | 1 failed, 19 passed in 1.23s
  CAUGHT | UnionFindDecoder: clusters grow a whole edge per step | 1 failed, 30 passed in 1.24s
  CAUGHT | UnionFindDecoder: peeling does not pass the defect to the parent | 1 failed, 20 passed in 1.23s
  CAUGHT | failures: looks at the error only, ignoring the correction | 1 failed, 24 passed in 1.24s
  CAUGHT | failing_counts: counts the successes | 1 failed, 24 passed in 1.25s
  CAUGHT | class_weights: weight of the upper block of qubits forgotten | 1 failed, 30 passed in 1.51s
  CAUGHT | pauli_failures: needs both letters to fail | 1 failed, 65 passed in 4.56s
  CAUGHT | rate_from_counts: wrong power for the unaffected qubits | 1 failed, 36 passed in 3.27s
  CAUGHT | break_even: bisection goes the wrong way | 1 failed, 36 passed in 3.28s
  CAUGHT | count_stim_failures: counts the correct predictions | 1 failed, 94 passed in 6.59s
  68 of 68 planted bugs were caught
  ```
- Exact, lookup against MWPM: for all 16 (d = 3) and 4096 (d = 5) syndromes of both letters, PyMatching's correction explains the syndrome, has the lowest weight and has the lookup's logical effect. No syndrome has lightest corrections in both logical classes.
- Exact, union-find: a valid correction for every syndrome (d = 3, 5) and for sampled syndromes at d = 7; every error of weight up to (d-1)/2 corrected for d = 3, 5 (both letters) and d = 7 (X errors, 19,650 patterns). MWPM passes the same test.
- Exact failure counts by listing all 2^9, 4^9 and 2^25 patterns; for d = 5, N_3 = 292 also follows from an independent count (three qubits out of one of the 52 weight-5 logical operators).
- SIMULATED (logs/experiment_log.md): E8.1, 81 points in 10 series, 181,021,936 sampled errors, PASS, and MWPM gave the lookup's verdict on every shot. E8.2, 18 points, 336,170,970 Stim shots, PASS.
## Problems found
- Two slips in my code, both caught by the first test run: the weight-0 row of the lookup table could not be reshaped, and adding a signed and an unsigned integer array silently produced floats (a new form of the known uint8 gotcha).
- One wrong expectation in a test: `break_even` with its default range cannot find a crossing that sits exactly at the upper end (0.5). The test now passes a wider range; the function follows `codes.pseudo_threshold`.
- The first union-find peeling rule was not the published one (decision D8.4). It was replaced before any result was recorded, and the two versions give different numbers.
- A smoke run of E8.1 at 1% of the shots showed one sample 3.2 standard errors low. Two fresh seeds with 2,000,000 shots each agreed with the prediction; the real run was started with unchanged rules and that point came out normal (experiment log, E8.1, caveat 6).
## Unclear
- Everything is code capacity. How the decoders compare with noisy checks is not known from this phase.
- Union-find: ours has no weighted growth and an arbitrary tree; a full implementation may do better. Its X and Z counts differ only through the order in which qubits are visited. Its speed was not measured.
- The full Pauli lookup breaks ties between equally heavy Pauli errors by listing order: it wins 50 weight-2 errors and loses 38 against separate decoding. Another order would give another table.
- None of the decoders is the best possible one (which would add up the probabilities of all errors in a class).
- E8.1's predictions come from the decoders being run; the independent content is the hand-derived counts and the exhaustive tests.
- The d = 3 and d = 5 curves for minimum-weight decoding of bit flips cross at p = 0.0925 (exact). That is two distances and no fit: not a threshold estimate.
- PyMatching also offers "correlated matching" (`enable_correlations`), which is meant to use the link between X and Z errors. Seen in the function signature only; not used.
- References to be verified by Kshitij: Higgott arXiv:2105.13082; Higgott and Gidney arXiv:2303.15933; Delfosse and Nickerson arXiv:1709.06218.
## Next Step
- Phase 9: thresholds. Sinter sweep over d = 3, 5, 7 and p with rounds = d, circuit-level noise, MWPM from Stim's error list; crossing from a documented fit with bootstrap uncertainty.

# 2026-11-12, Phase 9 (Thresholds: circuit-level noise, Sinter sweep, crossings)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase9.md._

**Milestone status: COMPLETE as to the plan's tasks; the threshold value is open.**
The plan gives Phase 9 no exit line. Its tasks were all carried out: Sinter sweep with
rounds = d, circuit-level noise and MWPM; raw data with metadata; plot with error bars;
crossings from documented fits with bootstrap uncertainty for five distances (rule 6
asks for three) and at least 4,469 failures in every fitted point (rule 6 asks for
1000); per shot and per round both stated; comparison with the "around 1%"
recollection. **No threshold value is claimed:** by the rule fixed before the run the
crossings have not settled. That is a finding of the phase and is not hidden.
## Learned
- A threshold is a statement about distances going to infinity. What a simulation gives is where the curves of finite distances cross, and whether that crossing has stopped moving. (ESTABLISHED idea; here it had not stopped)
- A shot of distance d has d rounds. The failure rate per shot s and per round e are linked by s = (1 - (1 - 2e)^d) / 2. Their curves cross at different p. (DERIVED, tested against a listing of all outcomes)
- With noisy checks there is no formula for the failure rate, but faults are independent, so summing over all sets of up to three faults gives exact lower and upper bounds at small p. (DERIVED; 219 faults at distance 3 with 3 rounds, no single fault fails, 3,483 of 23,871 pairs fail)
- Sinter runs sweeps on all cores and saves counts as it goes. It takes no seed.
- Two ways to estimate a crossing: a local quadratic fit in log-log for two distances, and one scaling formula for all distances whose chi-square says whether the curves meet in one point.
- The bootstrap: redraw every count, repeat the whole estimate, take the middle 95%. It measures sampling noise only.
- `src/qec/threshold.py` (rates, Sinter tasks, seeded sweep, both estimators, bootstrap); `decoders.fault_list`, `fault_set_terms`, `failure_bounds`; `stats.two_sample_p_value`; `experiment.evaluate_bounds`, `compare_counts`, `summarise_comparisons`.
## Verified
- Tests first: 80 new tests (60 in `tests/test_threshold.py`, 12 in `test_decoders.py`, 5 in `test_stats.py`, 3 in `test_experiment.py`). Hand-derived predictions that held on the first run include the per-round formula against all outcomes, the pair crossing on the exact Phase 8 curves (0.0925160, off by about 1e-6), and Fisher's test against SciPy on 200 tables.
- Not tests-first: `threshold.batch_size` and the checkpoint file of `seeded_sweep` were written together with their tests (decision D9.13).
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [  3%]
  tests/test_clifford.py ........                                          [  5%]
  tests/test_codes.py ........................................             [ 12%]
  tests/test_decoders.py ................................................. [ 20%]
  ..............................................................           [ 31%]
  tests/test_experiment.py ...........                                     [ 33%]
  tests/test_gates.py ...........                                          [ 35%]
  tests/test_gf2.py .....................                                  [ 38%]
  tests/test_noise.py .........................                            [ 43%]
  tests/test_notebook.py .                                                 [ 43%]
  tests/test_pauli.py .....................                                [ 47%]
  tests/test_provenance.py ....                                            [ 47%]
  tests/test_qiskit_crosscheck.py .....                                    [ 48%]
  tests/test_stabilizer.py .................                               [ 51%]
  tests/test_statevector.py .......................                        [ 55%]
  tests/test_stats.py ......................................               [ 62%]
  tests/test_stim_crosscheck.py ........                                   [ 63%]
  tests/test_stim_tools.py ........                                        [ 64%]
  tests/test_surface.py .................................................. [ 73%]
  ......................................................................   [ 85%]
  tests/test_tableau.py .......................                            [ 89%]
  tests/test_threshold.py ................................................ [ 97%]
  ............                                                             [100%]
  
  ============================= 578 passed in 52.74s =============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, last 24 of its 92 lines: the 23 planted bugs of Phase 9 and the total; the 68 of Phases 0 to 8 were also all caught):
  ```
  CAUGHT | two_sample_p_value: only the lower tail is added | 1 failed, 33 passed in 1.72s
  CAUGHT | evaluate_bounds: the upper bound is tested against the lower one | 1 failed, 8 passed in 0.08s
  CAUGHT | summarise_comparisons: no Bonferroni correction | 1 failed, 10 passed in 0.08s
  CAUGHT | fault_list: flips of the observable dropped | 1 failed, 99 passed in 7.50s
  CAUGHT | fault_number_distribution: the chance of no fault is not reduced | 1 failed, 100 passed in 7.51s
  CAUGHT | fault_set_terms: forgets that the other faults must not happen | 1 failed, 101 passed in 7.40s
  CAUGHT | failure_bounds: upper bound equal to the lower bound | 1 failed, 107 passed in 7.63s
  CAUGHT | per_shot_rate: factor 2 forgotten | 1 failed in 0.57s
  CAUGHT | per_round_rate: simply divides by the number of rounds | 1 failed, 26 passed in 0.58s
  CAUGHT | per_round_sigma: slope without the division by rounds | 1 failed, 30 passed in 0.58s
  CAUGHT | task: the error list is not decomposed | 1 failed, 52 passed in 5.48s
  CAUGHT | sweep_tasks: always three rounds | 1 failed, 52 passed in 5.45s
  CAUGHT | collect: counts the shots that were decoded correctly | 1 failed, 54 passed in 5.88s
  CAUGHT | seeded_sweep: every point uses seed 0 | 1 failed, 51 passed in 5.35s
  CAUGHT | fit_log_curve: points outside the window are used too | 1 failed, 33 passed in 0.58s
  CAUGHT | fit_log_curve: error bars ignored | 1 failed, 33 passed in 0.59s
  CAUGHT | curve_crossing: several crossings accepted | 1 failed, 36 passed in 0.59s
  CAUGHT | scaling_curve: distance to the power nu instead of 1/nu | 1 failed, 44 passed in 3.89s
  CAUGHT | scaling_fit: chi-square adds misfits without squaring | 1 failed, 46 passed in 3.85s
  CAUGHT | bootstrap_counts: nothing is redrawn | 1 failed, 40 passed in 0.60s
  CAUGHT | percentile_interval: wrong percentiles | 1 failed, 42 passed in 0.59s
  CAUGHT | bootstrap_estimates: the per-round conversion is skipped | 1 failed, 48 passed in 4.75s
  CAUGHT | bootstrap_estimates: points outside the window are kept | 1 failed, 49 passed in 5.07s
  91 of 91 planted bugs were caught
  ```
- Exact against sampled (E9.1, PASS): distance 3, 3 rounds, both bases, p = 0.0002, 0.0005, 0.001; 12 samples with 2.16e9 shots, from Sinter and from our seeded pipeline, all inside the exact bounds (smallest p-value 0.44).
- Two samplers against each other (E9.3, PASS): 0 of 440 fit points disagree; 21 p-values below 0.05 where 22 are expected.
- Bootstrap intervals on synthetic data with a known crossing (E9.4, CALIBRATED): 382 of 399 (pair crossing) and 191 of 200 (scaling fit) contain the truth; bootstrap standard deviation over actual spread 0.99 and 1.05.
- SIMULATED (E9.3, 1.284e9 shots, distances 3 to 11, rounds = d, seed 20261112, commit `87a6b14`): neighbouring distances cross at p = 0.00624, 0.00740, 0.00759, 0.00777 per shot and 0.01228, 0.01168, 0.01089, 0.01029 per round (Z basis, Sinter sample; intervals about ±0.00005, statistical only). Scaling fit of all five distances: 0.007167 with chi-square/dof 86.4. By the pre-set rule this is not a threshold estimate.
## Problems found
- **I wrote a number into the decisions log that I had not computed** ("58 of 60" for the bootstrap coverage; the test's real figure was 51 of 60). Found on re-reading, corrected, and the question was turned into a recorded experiment (E9.4). This breaks the spirit of honesty rule 1 and is listed here for that reason.
- The planted-bug check found a test gap: "bootstrap_estimates: points outside the window are kept" was MISSED on the first run. A test was added; then all were caught.
- One wrong expectation in a test of mine (`grid_crossings`: ratios 1.1 and 0.9 are not symmetric in log; changed to 1.25 and 0.8). One test of the per-round conversion was redesigned before it ran, after working out on paper that per-shot and per-round curves do not cross at the same p.
- The pilot would have recorded "uncommitted changes" because I edited library files while it ran. The edits were set aside until it finished; the main script now reads the commit before sampling (D9.12).
- The figure of E9.3 had a legend over one data point. Redrawn from the saved results; no number changed (D9.18).
- In the study note I first wrote that no neighbouring intervals overlap. One pair does (X basis, per shot, pairs 7, 9 and 9, 11); corrected before the commit.
- The time guess in the docstring of the E9.4 script (3 minutes) was wrong: it took 21 s.
## Unclear
- **The threshold itself.** Per shot the crossings rise with d, per round they fall, and the two still differ by 0.0025 for the largest pair. Whether and where they meet is not shown. The range 0.0078 to 0.0103 (Z basis) is a HYPOTHESIS.
- Why the scaling formula fails so clearly (chi-square/dof 41 to 156; 6 to 56 without distance 3): too small distances, too wide a window, or a formula that needs correction terms. Not investigated.
- Why the X-basis experiment fails more often (about 13% at distance 3) and crosses at lower p. HYPOTHESIS: the X-type checks need two extra H gates. Not tested.
- The per-round rate treats all rounds alike. The first and last rounds differ; how much this matters at d = 3 is not measured.
- Whether more rounds than d, or larger distances, would settle the crossing. Distance 13 would cost roughly twice distance 11 per shot (a guess from the trend 59, 134 core-seconds per million shots).
- The intervals leave out the choice of window, fitted curve and distances.
- E9.1 checks the pipeline at distance 3 only.
- References to be verified by Kshitij: Wang, Harrington and Preskill 2003 (scaling formula; arXiv:quant-ph/0207088 recalled); the "around 1%" figure for circuit-level noise.
## Next Step
- Phase 10: one original question. First write `docs/experiment_plan.md` (hypothesis, baseline, variables, noise model, decoder, metric, uncertainty plan), then run. Candidates are listed in `project-state.md`, section 7.

# 2026-11-13, Phase 10 (One question of our own: correlated matching against plain MWPM)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase10.md._

**Milestone status: COMPLETE.** The plan asks for one question written down before
anything runs, with hypothesis, baseline, variables, noise model, decoder, metric and
uncertainty plan in `docs/experiment_plan.md`; no promise of novelty; "reproduced"
kept apart from "new". All of that was done (the plan is commit `ee28ed2`, alone, before
any Phase 10 code). The question differs from the plan's candidate (MWPM, union-find
and lookup under a changed noise model): decision D10.1 says why. **Nothing is claimed
new to the field.** One of my six hypotheses was false and one could mostly not be
decided; both are reported as such.
## Learned
- Plain MWPM decodes X errors and Z errors as two separate problems. A Y error is both at once, so the two problems are linked. Correlated matching (PyMatching's two-pass method) matches once, makes the partner edges of the errors it used cheaper, and matches again. (ESTABLISHED idea; used here as a black box)
- To compare two decoders, decode the same shots with both and count four cases: both right, both wrong, only one wrong, only the other wrong. Only the last two counts say which is better. (McNemar's exact test; DERIVED interval for the ratio, tested on synthetic data)
- Pairing matters: with the same ten thousand failures the interval for the ratio is two and a half times narrower than with two separate samples. (DERIVED, worked example 2)
- A control experiment changes one thing. TWIN noise has the same X and Z error rates as DEP but no link between them; plain MWPM cannot tell the two apart (DERIVED, tested exactly), so any difference between the decoders in DEP that vanishes in TWIN comes from the link.
- "Fewer faults than the distance should need": whether one fault (at distance 3) or two (at distance 5) can fool a decoder can be checked exactly by trying them all. When one fault is enough, the failure rate has a part proportional to p and the decoder loses at small p.
- A matching decoder's answer on a fixed set of faults can change with p, because the edge prices depend on p. Curves at small distance can have real steps.
- `decoders.stim_matching(..., correlated=True)`, `decoders.predict`, `decoders.count_paired_failures`; `surface.noise_model_circuit`, `surface.uncorrelated_twin`; `stats.paired_p_value`, `stats.paired_ratio_interval`; `experiment.paired_verdict`; `threshold.paired_sweep`; `threshold.task(..., decoder="pymatching-correlated")`.
## Verified
- Tests first: 42 new tests in `tests/test_correlated.py`, written before the code. On the first run 35 of 37 passed; the 2 failures were a wrong expectation of mine, not a bug (see Problems found). Exact tests include: DEP and TWIN give the fired Z-type detectors and the logical outcome the same probabilities; the plain matching graph is the same in both; in TWIN correlated matching equals plain MWPM on all 65,536 syndromes at distance 3 with 2 rounds.
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [  3%]
  tests/test_clifford.py ........                                          [  5%]
  tests/test_codes.py ........................................             [ 11%]
  tests/test_correlated.py ..........................................      [ 18%]
  tests/test_decoders.py ................................................. [ 26%]
  ..............................................................           [ 36%]
  tests/test_experiment.py ...........                                     [ 37%]
  tests/test_gates.py ...........                                          [ 39%]
  tests/test_gf2.py .....................                                  [ 43%]
  tests/test_noise.py .........................                            [ 47%]
  tests/test_notebook.py .                                                 [ 47%]
  tests/test_pauli.py .....................                                [ 50%]
  tests/test_provenance.py ....                                            [ 51%]
  tests/test_qiskit_crosscheck.py .....                                    [ 52%]
  tests/test_stabilizer.py .................                               [ 54%]
  tests/test_statevector.py .......................                        [ 58%]
  tests/test_stats.py ......................................               [ 64%]
  tests/test_stim_crosscheck.py ........                                   [ 65%]
  tests/test_stim_tools.py ........                                        [ 67%]
  tests/test_surface.py .................................................. [ 75%]
  ......................................................................   [ 86%]
  tests/test_tableau.py .......................                            [ 90%]
  tests/test_threshold.py ................................................ [ 98%]
  ............                                                             [100%]
  
  ============================= 620 passed in 56.51s =============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, last 19 of its 110 lines: the 18 planted bugs of Phase 10 and the total; the 91 of Phases 0 to 9 were also all caught):
  ```
  CAUGHT | uncorrelated_twin: X part with probability p/3 | 1 failed, 73 passed in 6.34s
  CAUGHT | uncorrelated_twin: repeat blocks are copied unchanged | 1 failed, 73 passed in 6.55s
  CAUGHT | uncorrelated_twin: two-qubit noise is let through | 1 failed, 74 passed in 6.67s
  CAUGHT | noise_model_circuit: the twin is the dep circuit | 1 failed, 73 passed in 6.63s
  CAUGHT | stim_matching: the graph is never prepared for correlations | 1 failed, 83 passed in 6.86s
  CAUGHT | predict: the correlated option is not passed on | 1 failed, 83 passed in 6.83s
  CAUGHT | count_paired_failures: 'only plain' counts every plain failure | 1 failed, 97 passed in 7.70s
  CAUGHT | count_paired_failures: 'only correlated' counts the shared failures | 1 failed, 97 passed in 7.99s
  CAUGHT | fault_set_terms: always the plain decoder | 1 failed, 90 passed in 7.53s
  CAUGHT | failure_bounds: the choice of decoder is not passed on | 1 failed, 90 passed in 8.25s
  CAUGHT | paired_p_value: one-sided | 1 failed, 101 passed in 7.81s
  CAUGHT | paired_ratio_interval: shared failures counted as noise | 1 failed, 104 passed in 7.81s
  CAUGHT | paired_ratio_interval: ratio upside down | 1 failed, 104 passed in 7.86s
  CAUGHT | paired_verdict: the direction is ignored | 1 failed, 112 passed in 9.58s
  CAUGHT | paired_verdict: the limit is ignored | 1 failed, 112 passed in 9.58s
  CAUGHT | task: the choice of Sinter decoder is ignored | 1 failed, 111 passed in 9.05s
  CAUGHT | paired_sweep: every point uses seed 0 | 1 failed, 108 passed in 8.27s
  CAUGHT | paired_sweep: always the circuit model | 1 failed, 108 passed in 8.30s
  109 of 109 planted bugs were caught
  ```
- Exact against sampled (E10.1, PASS): distance 3, 3 rounds, three noise models, both decoders; 24 counts from 1.789e9 shots, all inside the exact bounds from every set of up to three faults (smallest p-value 0.16). E9.1's six bounds were reproduced.
- Same shots as Phase 9 (E10.3): the plain counts equal E9.3's seeded counts at 352 of 352 points.
- Our correlated decoder against Sinter's own (`pymatching-correlated`): 4 points with 1,000,000 shots each in E10.3 (PASS, smallest p-value 0.0089), then 5,000,000 shots each at that point in E10.4: 13,333 and 13,335 failures.
- Part B's plain counts against Phase 9's independent Sinter samples (E10.5, post hoc, no new sampling): PASS, 0 of 34 disagree.
- SIMULATED (E10.3, 9.54e8 shots, rounds = d, seed 20261113, commit `9033d74`), R = failures of plain / failures of correlated on the same shots, circuit-level noise: distances 5 to 11 better at 26 of 26 points, R from 1.25 to 4.89; at p = 0.003, Z basis, R = 0.93, 1.36, 1.95, 2.94, 4.09 for d = 3 to 11. Distance 3: worse at 4 of 8 points, undecided at 1, slightly better at 3. DEP: better at 18 of 18 points; TWIN: 0 of 90,000,000 shots decoded differently.
- DERIVED (E10.1): at distance 3 with circuit-level noise 6 of 219 single faults (Z basis, p = 0.001) fool the correlated decoder and none fools plain MWPM; exact R about 0.285 at p = 0.0002.
## Problems found
- **A test of mine expected that no single fault fools correlated matching at distance 3.** It was an expectation, not a derivation, and it was wrong (6 in the Z basis, 4 in the X basis at p = 0.001). The test now pins what was found, with its history (D10.5), and the plan got amendment 1 before E10.1 ran. Sinter's own correlated decoder fails on the same faults.
- **A second wrong expectation:** that no pair of faults fools plain MWPM at distance 5. None does at p = 0.001, but 24 (Z) and 300 (X) pairs do at p = 0.004 (E10.1).
- **Hypothesis H3 ("correlated is better at every point") is false**, as amendment 1 had come to expect: 29 better, 4 worse, 1 undecided of 34.
- **Hypothesis H5 could not be decided at 5 of 6 pairs.** I reused Phase 9's windows, which were fixed around the plain decoder's crossings; a decoder that is better moves the crossing up and out of them. That was foreseeable and is a weakness of my plan. The windows were not changed afterwards (D10.13).
- **The plan had no independent check of the plain counts of part B.** Found only because a follow-up (E10.4) showed that one sample of E10.3 (X basis, distance 7, p = 0.004, 1,000,000 shots) was about 3.2 standard deviations low. E10.5 then compared all 34 counts with Phase 9's samples: no disagreement, so the low sample is taken as chance. It stays in the table (D10.15).
- R at distance 3 under DEP noise has a step between p = 0.019 and 0.023. Exact counting (E10.4) shows it is the decoder's: it fails on 220 pairs of faults up to 0.019 and on 216 from 0.023.
- E10.4 and E10.5 are post hoc. Their rules were written and committed before they ran, but after E10.3's results were seen; the smoke run of E10.4 also showed its exact counts for up to three faults before the real run. They are labelled exploratory everywhere.
- The figure of E10.3 had a curve above the last labelled tick. Redrawn from the saved results; no number changed (D10.17).
- In the log draft I wrote that the gain in TWIN is "exactly zero". The sample shows that no shot was decoded differently, which is not the same; corrected before the commit.
- A shell slip: in zsh an unquoted `--include=*.py` stopped a command ("no matches found"). No harm done; patterns are quoted now.
- The final planted-bug check took 2 hours 8 minutes by the clock for 8.5 minutes of computing: I started it without `caffeinate` and the Mac went to sleep (the power log shows it). The result is not affected.
## Unclear
- **Why R grows with the distance, and how fast.** No derivation; nothing beyond distance 11.
- **Where the crossings of the correlated decoder are.** Per shot only one of six pairs has an estimate; the rough values (0.0076 to 0.0088) have no intervals. Whether its per-shot and per-round crossings meet is as open as for plain MWPM in Phase 9.
- **What PyMatching does inside.** My account of why one fault fools it (worked example 3) is a reading of the edges it returns: HYPOTHESIS. Whether the weakness at distance 3 belongs to the method or to this version (2.4.0) together with Stim's way of splitting errors into edges is UNVERIFIED.
- Why the decoder's choices switch between p = 0.019 and 0.023 in DEP (HYPOTHESIS: two answers of almost equal cost).
- Whether the cause of the gain under circuit-level noise is the same link: no twin model exists for gate noise.
- Why the X basis gains slightly more than the Z basis at distances 9 and 11 (larger R at 5 of 5 points, the 95% intervals apart at 2).
- The main run was not replicated with a second seed, and the bootstrap check of E9.4 was not repeated for the correlated decoder.
- Whether these numbers are in the literature. I did not search. The reference in PyMatching's documentation is recalled as arXiv:1310.0863 (UNVERIFIED; for Kshitij to check).
## Next Step
- Phase 11: write-up. `REPORT.md` (method, results, limitations), final README, a reproduce-everything script, a demo notebook covering all phases, and the limitations list. The two long runs (E9.3: 93 minutes, E10.3: 80 minutes) need a decision there: re-run or redraw from the saved counts.

# 2026-11-13, Phase 11 (Write-up: report, reproduce-everything script, second demo notebook, limitations)
_Entry written by Claude Code as part of the AI-built prototype (PLAN.md). Kshitij has
not studied it yet; the study note is docs/study/phase11.md._

**Milestone status: COMPLETE** (exit criteria: the plan's Phase 11 list). Delivered: `REPORT.md` (method, results,
limitations), the README with quickstart and the AI-built disclosure, `scripts/reproduce_all.py`, a second demo notebook
(`notebooks/demo_surface_code.ipynb`, Phases 5 to 10, next to the first), and a limitations list that includes every INCOMPLETE
milestone (section 6 of the report; none is marked INCOMPLETE, one phase is COMPLETE "as to the plan's tasks"). Not done: the
full tier of the reproduction (about three hours) was not run end to end; see Unclear.
## Learned
- A report can be a function of the data: prose with `{{placeholders}}`, a builder that reads `results/`, and a test that rebuilds it and compares. A typed number cannot then disagree with the data. (Practice, not physics; the prose can still be wrong.)
- Reproduce (same code, same seed: same numbers), replicate (another seed: numbers within noise), confirm (other code, other people) are three different claims. Sinter has no seed, so its steps can only be replicated, and are judged by their own pass rule.
- Two numbers can both be "the ratio": for the union-find decoder at distance 3, p = 0.001, the exact ratio of failure probabilities is 1.166 (DERIVED) and the ratio of sampled counts was 1.146 (SIMULATED). Found while building the decoder table of the report.
- A saved results file can predate an improvement of the code that wrote it: Phase 1's derived columns (exact prediction, p-value) differ from a new run in the 11th digit because Phase 3 made the binomial tails more accurate; its counts are identical.
- Checking an arXiv identifier against the listing (title, authors, year) is not reading the paper. Nine identifiers checked on 2026-11-13, all as recalled; PyMatching 2.4.0's own docstring cites arXiv:1310.0863 for correlated matching.
- `src/qec/report.py` (tables, milestone table from the learning log, template renderer, path check), `src/qec/reproduce.py` (table of steps, tiers, commands, comparison with saved CSVs, judge), `scripts/build_report.py`, `scripts/reproduce_all.py`.
## Verified
- Tests first: 96 new tests (716 in all): `tests/test_report.py` and `tests/test_reproduce.py` and four notebook tests, written before the modules they test. On the first run of the new tests four failed, for real reasons: generated values that the template did not use, a disclosure phrase broken by a line break, two files that the report pointed to and that did not exist yet, and a script (`build_report.py`) that was not yet a step of the reproduction. Later the sync test also failed once, as designed, when a change to the table of steps changed a time that the report quotes. All were my mistakes, found by the tests before the first commit.
- Not strictly tests-first: the test that every option a step passes exists in its script was written after the table of steps, to check it; the tests for the float tolerance of the judge were written in the same step as the change, not run against the old code first (the planted bugs for it are caught, below).
- Final full run (real output, Python 3.14.7, pytest 9.2.0):
  ```
  tests/test_classical.py .......................                          [  3%]
  tests/test_clifford.py ........                                          [  4%]
  tests/test_codes.py ........................................             [  9%]
  tests/test_correlated.py ..........................................      [ 15%]
  tests/test_decoders.py ................................................. [ 22%]
  ..............................................................           [ 31%]
  tests/test_experiment.py ...........                                     [ 32%]
  tests/test_gates.py ...........                                          [ 34%]
  tests/test_gf2.py .....................                                  [ 37%]
  tests/test_noise.py .........................                            [ 40%]
  tests/test_notebook.py .....                                             [ 41%]
  tests/test_pauli.py .....................                                [ 44%]
  tests/test_provenance.py ....                                            [ 44%]
  tests/test_qiskit_crosscheck.py .....                                    [ 45%]
  tests/test_report.py ...........................................         [ 51%]
  tests/test_reproduce.py ................................................ [ 58%]
  .                                                                        [ 58%]
  tests/test_stabilizer.py .................                               [ 60%]
  tests/test_statevector.py .......................                        [ 64%]
  tests/test_stats.py ......................................               [ 69%]
  tests/test_stim_crosscheck.py ........                                   [ 70%]
  tests/test_stim_tools.py ........                                        [ 71%]
  tests/test_surface.py .................................................. [ 78%]
  ......................................................................   [ 88%]
  tests/test_tableau.py .......................                            [ 91%]
  tests/test_threshold.py ................................................ [ 98%]
  ............                                                             [100%]
  
  ============================= 716 passed in 35.08s =============================
  ```
- Mutation check (real output of `python scripts/mutation_check.py`, here as the last step of `reproduce_all.py --mutation`, 344 s; last 32 of its lines: the 31 planted bugs of Phase 11 and the total; the 109 of Phases 0 to 10 were also all caught):
  ```
  CAUGHT | select: every step is taken whatever its tier | 1 failed, 2 passed, 2 skipped in 0.04s
  CAUGHT | select: the planted-bug check is always added | 1 failed, 4 passed, 2 skipped in 0.04s
  CAUGHT | select: unknown step names are not noticed | 1 failed, 6 passed, 2 skipped in 0.04s
  CAUGHT | command: a run writes into the committed results | 1 failed, 8 passed, 2 skipped in 0.04s
  CAUGHT | command: a redraw overwrites the committed figure | 1 failed, 10 passed, 2 skipped in 0.04s
  CAUGHT | check_output_dir: only the folder itself is protected, not what is inside it | 1 failed, 17 passed, 2 skipped in 0.04s
  CAUGHT | compare_csv: a changed count is called identical | 1 failed, 19 passed, 2 skipped in 0.04s
  CAUGHT | compare_csv: integer counts are compared with the tolerance of floats | 1 failed, 22 passed, 2 skipped in 0.04s
  CAUGHT | compare_csv: the tolerance for floats is far too wide | 1 failed, 21 passed, 2 skipped in 0.04s
  CAUGHT | judge: a real difference is accepted as well | 1 failed, 31 passed, 2 skipped in 0.05s
  CAUGHT | stale_files: the raw-count files are left in the output folder | 1 failed, 12 passed, 2 skipped in 0.04s
  CAUGHT | compare_csv: every column is named as changed | 1 failed, 18 passed, 2 skipped in 0.04s
  CAUGHT | compare_csv: timing columns are compared too | 1 failed, 24 passed, 2 skipped in 0.05s
  CAUGHT | judge: an unseeded step must reproduce its counts too | 1 failed, 31 passed, 2 skipped in 0.05s
  CAUGHT | judge: the verdict of the new run is ignored | 1 failed, 33 passed, 2 skipped in 0.05s
  CAUGHT | total_minutes: counts steps instead of minutes | 1 failed, 2 passed, 2 skipped in 0.04s
  CAUGHT | format_shots: scientific notation from a thousand on | 1 failed, 4 passed in 0.03s
  CAUGHT | format_interval: the two ends are swapped | 1 failed, 10 passed in 0.03s
  CAUGHT | markdown_table: a row of the wrong length is accepted | 1 failed, 13 passed in 0.03s
  CAUGHT | milestones: the last phase asked for is dropped | 1 failed, 17 passed in 0.03s
  CAUGHT | milestones: an INCOMPLETE status is not recognised | 1 failed, 16 passed in 0.03s
  CAUGHT | milestone_summary: says nothing is incomplete whatever the log says | 1 failed, 18 passed in 0.03s
  CAUGHT | crossings_table: per shot and per round swapped | 1 failed, 21 passed in 0.03s
  CAUGHT | ratio_table: R rounded to one digit | 1 failed, 22 passed in 0.03s
  CAUGHT | render: a value with a placeholder inside is accepted | 1 failed, 30 passed in 0.03s
  CAUGHT | placeholders: names are repeated and unsorted | 1 failed, 31 passed in 0.04s
  CAUGHT | missing_paths: reports the files that exist | 1 failed, 32 passed in 0.04s
  CAUGHT | missing_paths: patterns with a star are checked as files | 1 failed, 32 passed in 0.03s
  CAUGHT | decoder_table: the ratio is upside down | 1 failed, 24 passed in 0.03s
  CAUGHT | overview: counts all points as disagreeing | 1 failed, 26 passed in 0.03s
  CAUGHT | p10_crossings_table: a missing estimate is shown as the plain one | 1 failed, 25 passed in 0.04s
  140 of 140 planted bugs were caught
  ```
- The reproduction of the quick tier (`python scripts/reproduce_all.py --mutation`, commit `0d203e0`, clean tree, Python 3.14.7, all steps OK; 15 minutes for the steps before the planted-bug check). Real output (the report it wrote):
  ```
  | Step | Status | Seconds | Against the saved CSV | Verdict of the new run |
  |---|---|---|---|---|
  | tests | OK | 66.1 | - | - |
  | phase1_classical_mc | OK | 16.8 | agrees to rounding (102 cells: formula, expected_failures, p_value) | PASS |
  | phase3_channel_statistics | OK | 1.3 | identical | PASS |
  | phase3_calibration | OK | 8.2 | identical | CALIBRATED |
  | phase4_logical_error | OK | 128.1 | identical | PASS |
  | phase5_steane | OK | 125.0 | identical | PASS |
  | phase6_stim_codes | OK | 15.7 | identical | PASS |
  | phase6_random_clifford | OK | 14.1 | identical | PASS |
  | phase7_detection_rates | OK | 27.1 | identical | PASS |
  | phase7_layout_figure | OK | 0.7 | - | - |
  | phase8_decoders | OK | 141.2 | identical | PASS |
  | phase8_stim_matching | OK | 14.0 | identical | PASS |
  | phase9_low_p_check | OK | 72.6 | differs (27 cells: count, rate, wilson_low, wilson_high, p_value) | PASS |
  | phase9_bootstrap_calibration | OK | 17.1 | identical | CALIBRATED |
  | phase9_pilot_report | OK | 0.6 | - | - |
  | phase9_threshold_redraw | OK | 1.9 | - | - |
  | phase10_exact | OK | 77.5 | identical | PASS |
  | phase10_pilot_report | OK | 0.6 | - | - |
  | phase10_compare_redraw | OK | 1.3 | - | - |
  | phase10_followup | OK | 174.9 | identical | - |
  | phase10_crosscheck | OK | 0.2 | identical | - |
  | report_is_up_to_date | OK | 0.1 | - | - |
  | mutation | OK | 344.4 | - | - |
  ```
  The CSV of 13 steps with a seed is identical to the committed one (phase3_channel_statistics, phase3_calibration, phase4_logical_error, phase5_steane, phase6_stim_codes, phase6_random_clifford, phase7_detection_rates, phase8_decoders, phase8_stim_matching, phase9_bootstrap_calibration, phase10_exact, phase10_followup, phase10_crosscheck). One step agrees to rounding (phase1_classical_mc: counts identical, the derived columns differ from the 11th digit, see Problems found). One differs, as expected, because half of it is unseeded Sinter (phase9_low_p_check); its own pass rule says PASS. The long sweeps E9.3 and E10.3 were only redrawn from their saved counts, the pilots only printed.
- The first reproduction (commit `5309f68`, strict comparison) said: "1 of 22 steps are not OK.", and for Phase 1: `| phase1_classical_mc | UNEXPECTED DIFFERENCE | 16.5 | differs (102 cells: formula, expected_failures, p_value) | PASS |`. The judge was then changed (D11.15); everything else in that run was the same as in the final one.
- Two steps of the full tier that are cheap were run separately (`--only phase9_pilot phase10_pilot`, commit `0d203e0`, clean tree): both OK.
  ```
  | phase9_pilot | OK | 53.3 | differs (556 cells: count, rate, wilson_low, wilson_high) | - |
  | phase10_pilot | OK | 19.0 | differs (116 cells: count, rate, wilson_low, wilson_high) | - |
  ```
- `notebooks/demo_surface_code.ipynb` executed in 7.2 s when it was built; both notebooks are re-run by the tests. The tables it shows from saved results are the ones of the report; the crossing table equals the Phase 9 study note's, and the table of R equals the experiment log's (two tests).
- No new experiment and no new simulated result in this phase: everything in the report is from the runs of Phases 1 to 10.
## Problems found
- **The first reproduction reported a difference for Phase 1** (UNEXPECTED DIFFERENCE, 102 cells in `formula`, `expected_failures`, `p_value`). Cause found in the history: Phase 3 (`4abdf21`) made the binomial tails more accurate after Phase 1's results were saved (`7883653`); counts, rates and intervals are identical. I changed the judge afterwards (float cells may differ by a relative 1e-6, integers and text must be identical; D11.15). **That tolerance was chosen after seeing the result** and is a weaker kind of rule than one fixed beforehand. The saved Phase 1 files were not regenerated.
- My first template had numbers typed by hand: "21 experiment scripts" (there are 20), "0.6% to 1.2%", "all four points", a notebook timing. Replaced by generated values before the first commit. The "21" was wrong; it is the kind of slip the report builder exists to prevent, and I made it while writing the builder's template.
- A latent bug of the full tier, found by reading the code during the first reproduction: a second run into the same folder would have stopped at `phase9_threshold` and `phase10_compare`, which refuse to overwrite their raw counts (D11.16). Fixed and tested; not seen as a failure, since the full tier was not run.
- My first patch of `reproduce.py` assumed the wrong line break in a docstring and did not apply; so did a first edit of the study note (wrong line break). Both were refused with an assertion and redone; no wrong text was written.
- Shell slips: `cat -A` is not a macOS option, an unquoted `======` in zsh is an expression, and a no-op `sed -i` on `/dev/null`. No harm done.
- Starting the planted-bug check without `caffeinate` in Phase 10 let the Mac sleep for two hours; this time every long step ran under `caffeinate -i`.
## Unclear
- **The full tier was not run end to end** (E9.3 93 minutes, E10.3 80, pilots, about three hours in all). Its commands are the same as the ones that produced the saved results plus output-folder options; a test checks that every option exists in its script, and the two pilots ran. Whether the whole thing works is not shown.
- Reproduction on another machine, another operating system or other library versions was not tried. "Identical" means: this machine, these versions.
- E10.3 to E10.5 read earlier results from `results/`, not from the output folder (D11.9), so a from-scratch full reproduction does not chain them.
- The report's prose is mine. Its numbers are tested against the data; its sentences are not tested against anything.
- Literature: the "around 1%" figure, the scaling formula of Phase 9, and the journal references for the binomial intervals (Wilson 1927, Clopper and Pearson 1934, Brown, Cai and DasGupta 2001) are still UNVERIFIED. The arXiv papers were not read. PLAN.md says Kshitij will check the 1%.
- Whether both notebooks run outside the project's `.venv`.
## Next Step
- `PLAN.md` ends here. For Kshitij: read `REPORT.md` and one study note; check the UNVERIFIED items above; run `python scripts/reproduce_all.py --list` and the quick tier yourself. Open questions that would each need their own plan: the crossings of the correlated decoder with windows from a new pilot; a second seed for E10.3; why the X basis crosses at lower p; R beyond distance 11 (`project-state.md`, section 7).

# 2026-11-25, Study session 1 (learning companion: audit, project explanation, syllabus, roadmap, Volume I Ch 1-5)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Created `docs/learning_companion/` (start at its `README.md`): repository audit, the project explanation
  ("Understanding My QEC Research Project"), the three-volume syllabus, a section-by-section mapping of the four
  Qiskit Fall Fest notes, an integrated learning roadmap, and Volume I Chapters 1-5 with separate solutions.
- No change to `src/`, `tests/`, `scripts/`, `results/` or `figures/`; nothing committed.
## Verified (real output)
- `pytest -q` with the finished companion in place: `716 passed in 65.19s`; `python scripts/build_report.py --check`:
  `REPORT.md is up to date`. (A first run after adding the companion failed one test,
  `test_no_document_of_the_repository_points_to_a_missing_file`, because a chapter named the companion's figure script by a path
  relative to the companion folder; the mention was changed to the full path and the suite passed.)
- Companion verification scripts (`docs/learning_companion/verification/`): 100 checks, all PASS.
## What the student got right or wrong
- Nothing to record yet: this session produced study material; no questions were answered by the student.
## Open questions
- The "around 1%" threshold and the other recalled literature values remain UNVERIFIED
  (`docs/learning_companion/05_reference_material/open_questions.md`, section A).
- Stale lines in `project-state.md` (CLAUDE.md "does not exist", "nothing has been pushed") are listed, not fixed.
## Next action
- Student: read the project explanation sections 1, 2 and 7.1-7.3, run `pytest -q`, then study Chapter 1
  (`docs/learning_companion/LEARNING_ROADMAP.md`, Unit 0-1).

# 2026-11-25, Study session 2 (learning companion: external-review fixes, Volume I Ch 6-7)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Checked the repository state first: `src/`, `tests/`, `scripts/`, `results/`, `figures/`, `notebooks/`, `REPORT.md`,
  `README.md` and `project-state.md` are unchanged since the Phase 11 commit; working tree clean at the start.
- Two corrections from an external review: Chapter 2 §D.5 now says the repetition-code exponent is not a proof of
  surface-code scaling (it depends on the noise model, the decoder and the fault mechanisms); Chapter 5 §D.6 now
  says three copies have eight non-zero amplitudes only when both alpha and beta are non-zero. A matching one-line
  caveat was added to the project explanation §4.1.
- Wrote Chapter 6 (gates and Pauli operators) and Chapter 7 (quantum noise, including experiment E3.1), each with
  a separate solutions file and a verification script written before the chapter text.
- Nothing committed; no scientific file changed.
## Verified (real output)
- Companion scripts: 231 checks, all PASS (session-1 scripts re-run with byte-identical output; `verify_ch06.py`
  78, `verify_ch07.py` 53). The Chapter 6 script caught three sign errors in the draft before they reached the text.
- `pytest -q tests/test_report.py` after each edit: 43 passed. Full suite and report check: see the end of this entry.
## What the student got right or wrong
- Nothing to record: this session produced study material; no questions were answered by the student.
## Open questions
- New items A9, A10, D4-D6 in `docs/learning_companion/05_reference_material/open_questions.md` (unverified
  citations; the claim about Stim's CNOT order preserving the fault distance; 0- vs 1-based qubit numbering;
  syllabus vs chapter section numbers).
## Next action
- Student: study Chapter 6 (`docs/learning_companion/01_volume_foundations/ch06_gates_and_paulis.md`) after
  Chapter 5, and try Exercise 6.7(a), the roadmap's checkpoint question, before reading its hint.
- End of session: `pytest -q` -> `716 passed in 35.19s`; `python scripts/build_report.py --check` -> `REPORT.md is up to date`; `git status` shows changes only in `docs/learning_companion/` and 28 appended lines in this file (this entry).

# 2026-11-25, Study session 3 (learning companion: Volume I Ch 8-10 and Volume I review)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Wrote Chapter 8 (three-qubit code, E4.1 arms A/B/E), Chapter 9 (Shor code, degeneracy, discretisation, 117 failing
  weight-2 errors, break-even 0.1049) and Chapter 10 (exact rates vs Monte Carlo, pass rules, E4.1 and E4.2 read
  critically), each with solutions and a verification script written before the text.
- Closed open question A10 with Stim's own fault-distance searches: the repository's Stim circuits keep distance d
  (d = 3, 5, 7); a hook-aligned CNOT order drops it to (d+1)/2.
- Checked 12 citations against publisher/arXiv/library records; recorded one contradiction (Knill-Laflamme, A11).
- Volume I quality-control review: `docs/learning_companion/01_volume_foundations/VOLUME_I_COMPLETION_REPORT.md`.
- No scientific file changed; nothing committed.
## Verified (real output)
- 451 chapter checks + 82 A10 checks, all PASS, outputs byte-identical on re-run; `qc_volume1.py`: no hard problems.
- `pytest -q` -> 716 passed (65.61 s); `python scripts/build_report.py --check` -> REPORT.md is up to date.
## What the student got right or wrong
- Nothing to record: this session produced study material; no questions were answered by the student.
## Open questions
- B7 (new): `StabilizerCode`'s lookup table breaks ties by listing order, not by the noise model (a phase-flip code
  built with it fails on every phase flip). A11 (Knill-Laflamme citation), A12 (content behind verified citations).
## Next action
- Student: study Chapter 8 and attempt Exercise 8.6 (the 18 and 24 failing patterns) by hand before reading §D.7.

# 2026-11-25, Study session 3 addendum (learning companion: Volume I PDF)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- Installed Tectonic 0.17.0 (`brew install tectonic`, with the student's permission) and built a reproducible
  Markdown -> pandoc -> LaTeX -> PDF pipeline in `docs/learning_companion/build/` (Markdown stays the source of truth).
- Wrote a checker that compares the PDF with every source item using macOS PDFKit (no further installs).
- Fixed conversion problems in the build only: a space before a closing `$`, `\|` in table maths, long code paths,
  an over-wide boxed equation, a mis-linked "Chapter 7" of another book, a long URL, a duplicate title page.
## Verified (real output)
- 188-page PDF; checker: no HARD problems (2,990 items, 77 equation tags, 130 exercises, no raw LaTeX, no missing
  glyphs, no clipping); four cosmetic margin intrusions listed in `docs/learning_companion/build/README.md`.
- `pytest -q tests/test_report.py`: 43 passed. No scientific file changed; nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student.
## Next action
- Student: open the PDF (`docs/learning_companion/build/`), skim the contents and Chapter 8, and report anything that
  reads badly before Volume II is started.

# 2026-11-25, Study session 4 (learning companion: Volume II, Chapters 11–13)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Wrote Chapter 11 (stabilizer formalism: Pauli group, stabilizer groups, projector and dimension 2^(n-m), syndromes,
  normalizer and 4^k logical classes, distance, correction condition, five-qubit code), Chapter 12 (check matrices,
  symplectic product derived from ZX = -XZ, rank, null space, the repository's pairing algorithm and brute-force distance)
  and Chapter 13 (CSS codes, Steane code, the 147 failing weight-2 errors as 42 triples, break-even 0.0811, E5.1 read
  critically), each with solutions and a verification script written before the text.
- Verified six more citations; added a Volume II QC script; render smoke test of the new chapters (pipeline untouched).
- No scientific file changed; nothing committed.
## Verified (real output)
- 209 new checks (80 + 65 + 64), all PASS; all 742 companion checks PASS on re-run, Volume I outputs byte-identical.
- `pytest -q` -> 716 passed (65.04 s); `python scripts/build_report.py --check` -> REPORT.md is up to date.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- D8 (new): why do joint and separate decoding of the Steane code fail on the same number of errors at every weight?
- D7: Volume II PDF not built yet. Proposals C4–C5 for `docs/study/phase5.md` (not applied).
## Next action
- Student: study Chapter 11 and, before reading §D.5, try to derive dim = 2^(n-m) from the projector formula (11.5).

# 2026-11-25, Study session 4b (learning companion: Volume II, Chapters 14–15)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Wrote Chapter 14 (Clifford gates, Gottesman–Knill, the repository's tableau update rules, measurement theorem, Pauli frames,
  E6.1/E6.2 read critically) and Chapter 15 (Stim instructions, measurement record, detectors and observables, detector error
  models, decompose_errors, the generated surface-code circuit), each with solutions and a verification script written first.
- Closed companion open question D8: the joint and separate Steane decoders tie syndrome by syndrome (equal coset weight
  enumerators), so their failing counts agree at every weight. Elementary; not a new result.
- Found that E6.2's log says 7 single-record circuits where the CSV has 13 (6 hidden by floating-point rounding); verdict unchanged.
  Recorded as proposals C6–C7. Proposals C4–C5 for `docs/study/phase5.md` recorded, not applied.
- No scientific file, result or study note changed; nothing committed.
## Verified (real output)
- 99 new chapter checks (50 + 49) and 19 for D8; all 860 companion checks PASS on re-run, outputs byte-identical.
- `pytest -q` -> 716 passed (64.47 s); `python scripts/build_report.py --check` -> REPORT.md is up to date.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- The "11,638 errors" figure in the request matches no quantity in the data; which number was meant?
- Permission needed for C4–C5 (`docs/study/phase5.md`), C6 (E6.2 log note), C7 (tolerance in `experiment.summarise`).
## Next action
- Student: study Chapter 15 §D.3 and write the six detectors of the running example yourself before reading them.

# 2026-11-25, Study session 5 (learning companion: Volume II, Chapters 16–17)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Wrote Chapter 16 (rotated surface code: layout in the repository's coordinates, why checks commute, counts and k = 1, logical
  operators, a proof of distance d for every odd d, the syndrome circuit, two rules for the CNOT order, hook errors, the first round
  as encoder) and Chapter 17 (repeated rounds, detectors as XORs, syndrome history vs detection events, single faults in space-time,
  phenomenological decoding graphs, E7.1 derived and re-derived from the raw CSV), each with solutions and a verification script
  written first.
- Finding (elementary, proposal only): the "unexplained" part of the X/Z detector-firing gap in docs/study/phase7.md is a position
  effect; for checks in equivalent positions the whole gap is the H-gate term 8p/3 (first-order enumeration). Proposals C8–C9 for
  docs/study/phase7.md recorded, not applied.
- Six surface-code citations verified (records only). No scientific file, result or study note changed; nothing committed.
## Verified (real output)
- 133 new checks (65 + 68); all 993 companion checks PASS on re-run, every saved output byte-identical.
- `pytest -q` -> 716 passed (64.77 s); `python scripts/build_report.py --check` -> REPORT.md is up to date.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- C8–C9 (docs/study/phase7.md) await permission, as do C4–C7. A13: content claims of the new citations are unread.
## Next action
- Student: do Exercise 16.1 (draw the d = 3 layout from its three rules) before reading Chapter 16 §D.3.

# 2026-11-26, Study session 6 (learning companion: Volume II, Chapters 18–19 and Volume II review)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Resumed after a usage-limit interruption from the unrun `verify_ch18.py`; nothing repeated.
- Wrote Chapter 18 (the decoding problem: every decoder fails on half the patterns; minimum weight vs most likely class;
  lookup tables and their cost; decoding graphs; separate X/Z decoding, 18 / 144 / 132) and Chapter 19 (matching equals the
  lightest correction, checked with an own matcher; weights log((1-P)/P); boundaries; PyMatching; union-find traced by hand;
  E8.1 and E8.2 re-derived from results/; trade-offs), each with solutions and a verification script written first.
- Volume II quality-control review and completion report (self-review; no expert has read the volume).
- Findings recorded as proposals only: maximum likelihood vs minimum weight quantified (C11); journal citations for the Phase 8
  note (C10); a trap in `decoders.break_even`'s default bound (C12). No scientific file, result or study note changed.
## Verified (real output)
- 105 new checks (53 + 52); all 1,098 companion checks PASS on re-run, every saved output byte-identical.
- `pytest -q` -> 716 passed (65.66 s); `python scripts/build_report.py --check` -> REPORT.md is up to date.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- B8 (which union-find simplification costs accuracy), B9 (ML = MW at d = 3 for every p?); A13–A14 (content of citations);
  proposals C4–C12 await permission; D7/D9 (Volume II PDF).
## Next action
- Student: before reading Chapter 18 §D.5, find the 18 failing pairs from the 8 weight-3 logicals yourself.

# 2026-11-26, Study session 7 (learning companion: Volume II PDF)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Built the Volume II PDF (Chapters 11–19, solutions, glossary, bibliography; chapters numbered 11–19; clickable contents and
  bookmarks) with a new copy-and-adapt build in `docs/learning_companion/build/volume2/`; Volume I's build left unchanged.
- References into Volume I are marked "(Vol. I)" (92 of them); references inside Volume II are links (85).
- Investigated the "482 overfull lines": an artefact of the earlier smoke test; the real build had 38, now 1 (4.6 pt) after
  build-level fixes (table widths from contents, ragged breaks in inline code). Looking at pages also found 59 lists merged into
  paragraphs and a front-matter page numbered 1; both fixed in the build. No chapter text changed.
- New checker `check_volume2_pdf.py` (completeness, order, exercise = solution counts, glyphs, references, links, Volume I markers,
  contents pages). Found that the Volume I PDF has the merged-list and page-1 defects too (D10, proposal, not fixed).
## Verified (real output)
- `check_volume2_pdf.py`: no HARD problems; 9 SOFT notes, each looked at on its page; 18 pages inspected visually (12 on the final build).
- `pytest -q` -> 716 passed (65.83 s); `python scripts/build_report.py --check` -> REPORT.md is up to date.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- D10 (fix the Volume I PDF's two presentation defects with the Volume II rules?); C4–C12 proposals; A13–A14; B8–B9.
## Next action
- Student: open QEC_Volume_II_Stabilizer_Surface_Decoding.pdf and read Chapter 16 §D.6 in print; mark anything that reads badly.

# 2026-11-26, Study session 8 (learning companion: consolidated opportunities)
_Entry written by Claude (Opus 5.5) in authoring mode (`prompts/learning_companion_master.md`); not a build phase._

## What was done
- Wrote `docs/learning_companion/04_contribution_roadmap/CONSOLIDATED_OPPORTUNITIES.md`: all proposals and open questions found
  so far (C1–C12, D10, A1–A14, B1–B9, the audit's stale statements, and 13 open items the repository records about itself, now
  R1–R13), each classified, with evidence, status, difficulty, independence and a verification method. Ranked shortlist and a
  recommended first contribution: C7 (the missing tolerance in `experiment.summarise`).
- Re-checked the cheap claims today (stale lines in `project-state.md`, the `summarise` condition, `break_even` call sites).
- Planning only: nothing applied to code, tests, study notes or data; nothing committed.
## Verified (real output)
- All 71 identifiers present; every detailed entry has all nine fields; `pytest -q tests/test_report.py` -> 43 passed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- Which shortlist item to attempt first; permission questions C1–C12, AUD items, D10 remain open.
## Next action
- Student: read section 3 of the consolidated document and decide whether C7 will be your first contribution; if so, write the
  failing test first.

# 2026-11-26, Study session 9 (learning companion: Claude Project context document)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- Wrote `docs/learning_companion/05_reference_material/CLAUDE_PROJECT_CONTEXT.md`, a standing context file for the student's Claude
  Project: background, the original project and what it does and does not claim, why the companion exists, its structure and
  workflow, verified progress (Volumes I–II drafted, reviewed and in PDF; Volume III not started), integrity rules, contribution
  plan, navigation, long-term plan, instructions for future chats, and what to keep updated.
- Facts checked against the repository (commit dates, test and check counts, PDF page counts, REPORT numbers). Nothing else changed.
## Verified (real output)
- `pytest -q tests/test_report.py` -> 43 passed.
## What the student got right or wrong
- Nothing to record.
## Next action
- Student: upload the context file to the Claude Project's knowledge, together with PROGRESS.md.

# 2026-11-26, Study session 10 (learning companion: Volume III, Chapters 20–21)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- Wrote Chapter 20 (noise models revisited: noise locations at three levels, Stim's four settings, single faults inside a round,
  independent-mechanism decomposition, DEP vs TWIN with Theorem 20.1, what is not modelled) and Chapter 21 (Monte Carlo
  statistics: binomial model, Wilson vs Clopper–Pearson coverage, exact and range p-values, Fisher, Bonferroni, follow-up rule,
  E3.2 re-derived with its false-alarm rate and power, E9.1's exact fault-set bounds, shot planning), with solutions.
- Verification scripts written first; E3.2, E9.1 and E10.3 re-derived from `results/`. New proposals only: C13, C14, C15, R14, A15.
## Verified (real output)
- `verify_ch20.py` 28 PASS, `verify_ch21.py` 32 PASS; all 22 companion scripts 1,158 PASS, outputs byte-identical; `qc_volume3.py` no
  hard problems; `pytest -q` 716 passed; `build_report.py --check` up to date; protected paths unchanged; nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- C13–C14: how to correct a pre-registered docstring (a dated note?); A15 content claims; whether to start Chapters 22–23.
## Next action
- Student: before reading Chapter 20 §D.5, try to prove that plain matching fails equally often in DEP and TWIN.

# 2026-11-26, Study session 11 (learning companion: C13–C14 notes; Volume III, Chapters 22–24)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- At the student's request, added dated correction notes for C13 (false-alarm rate about 1.1%, not 2%) and C14 (5.4, not 8,
  standard deviations above the limit) below E3.2's plan, in the docstring of `scripts/phase3_calibration.py` and in
  `logs/experiment_log.md`. Original wording kept; code unchanged; no result or verdict changed.
- Wrote Chapter 22 (thresholds: theorem, fan-out, drift, per shot vs per round, pair crossings, scaling fit, bootstrap, pilot
  windows), Chapter 23 (E9.3 read critically) and Chapter 24 (correlated matching, paired designs, McNemar, the ratio R, TWIN as a
  control), with solutions. Verification scripts written first; all Phase 9 crossings, 440 Fisher tests and 422 E10.3 ratios
  re-derived from `results/`.
- New proposal C16 (5 of the 6 single faults that fool correlated matching are false alarms); A16 (recalled claims).
## Verified (real output)
- `verify_ch22.py` 33, `verify_ch23.py` 33, `verify_ch24.py` 29 PASS; all 25 companion scripts 1,253 PASS, outputs byte-identical;
  `qc_volume3.py` no hard problems; `pytest -q` 716 passed; `build_report.py --check` up to date; nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- C16 wording; A3/A16 (scaling form and recalled claims); whether to start Chapter 25.
## Next action
- Student: before reading Chapter 23 §D.4, write down your own three reasons why E9.3 claims no threshold.

# 2026-11-26, Study session 12 (learning companion: Volume III, Chapters 25–27, and the Volume III review)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- Wrote Chapter 25 (Phase 10 read critically: the plan and its amendments checked against git, H0–H5 re-applied, the
  distance-3 exception, growth of R as observation with the mechanism as hypothesis, why the crossings were not re-estimated,
  E10.4–E10.5, limits; no novelty claimed), Chapter 26 (reproduce/replicate/confirm, provenance, planted bugs, the generated
  report, what 716 passing tests do not show) and Chapter 27 (designing follow-ups: plan anatomy, controls, budgets, pass rules,
  a worked design for B4 and an estimate for R at d = 13; plans only), with solutions.
- Ran two repository commands for real, writing only outside the repository: the planted-bug check (140 of 140 caught) and a
  four-step reproduction (all OK, three CSVs identical).
- Wrote the Volume III completion review (03_volume_experiments/VOLUME_III_COMPLETION_REPORT.md). Stopped before the Volume III
  PDF and the final cross-volume integration, as asked.
## Verified (real output)
- `verify_ch25.py` 44, `verify_ch26.py` 25, `verify_ch27.py` 19 PASS; all 28 companion scripts 1,341 PASS, outputs byte-identical;
  `qc_volume3.py` no hard problems; `pytest -q` 716 passed (after one path-test fix in my own note); `build_report.py --check`
  up to date; nothing outside the companion folder changed; nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- A17 (recalled claims of Ch 26–27); the literature check A5 before any claim about Phase 10; when to build the Volume III PDF.
## Next action
- Student: do Exercise 25.4 (apply H3's rule to the eight d = 3 rows) before reading Chapter 25 §D.2.

# 2026-11-26, Study session 13 (learning companion: the Volume III PDF)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- Built and checked the Volume III PDF (Chapters 20–27, solutions, glossary, bibliography) with new copy-and-adapt scripts
  `docs/learning_companion/build/volume3/build_volume3.py` and `check_volume3_pdf.py`; the Volume I and II builds are unchanged.
- Found and fixed in the build only (no source changed): a title-page line break read as maths; a missing superscript glyph;
  20 doubled "(Vol. I)" markers caused by markers the Volume III sources already contain (the checker now fails on any doubling).
- Inspected 14 rendered pages (cover, contents, equations, the widest tables, ASCII summaries, appendices).
## Verified (real output)
- `check_volume3_pdf.py`: no HARD problems; 143 pages; 2,367 source items found; 89/89 exercises and solutions; 0 missing glyphs;
  1 overfull box (4.9 pt); 0 dangling links; markers 28/28 (Vol. I) and 32/32 (Vol. II). Nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- Whether to fix the small-font visual summaries (6 of 17 code blocks at 5.5–6 pt) in all three PDFs; D10 for Volume I.
## Next action
- Student: open the Volume III PDF and do Exercise 25.4 before reading Chapter 25 §D.2.

# 2026-11-26, Study session 14 (learning companion: cross-volume integration and navigation)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- Audited the three volumes together with a new read-only checker (`docs/learning_companion/verification/qc_integration.py`) over all
  79 companion Markdown files, plus extraction of every chapter's prerequisite table and targeted reading.
- New: `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md`, `docs/learning_companion/CROSS_VOLUME_INTEGRATION_REPORT.md`,
  `docs/learning_companion/05_reference_material/QFF_STUDY_GUIDE.md`, `docs/learning_companion/05_reference_material/UNRESOLVED_ISSUES_INDEX.md`.
- Fixed navigation/documentation errors only (report §3): QFF mapping (wrong reference, two false "cites" statements, Homework 2),
  roadmap minimum path and Checkpoint B, project explanation (0-based checks, one missing UNVERIFIED label, one range overstatement),
  syllabus dependency note, glossary duplicate, stale status lines.
## Verified (real output)
- `qc_integration.py`: 0 HARD, 0 SOFT. `qc_volume1/2/3.py`: byte-identical to saved outputs. `pytest -q`: 716 passed (65.09 s).
  `build_report.py --check`: up to date. `git diff` over protected paths: empty before this entry. Nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- Decisions in the integration report §9: D10 + D11 (PDF rebuild), D13 (Appendices A/B), D16 (Chapter 14 pointer), N14 (pitch wording), D4.
## Next action
- Student: open `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` and do §C Step 0 (project explanation §1, §2, §7.1–7.3; run `pytest -q`).

# 2026-11-26, Study session 15 (learning companion: finishing Stage 8 with the student's decisions)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- Applied the student's approved decisions: Volume I build fix (41 lists; roman front matter); all three PDFs rebuilt; Chapter 14
  prerequisite note for Theorem 14.1; project-explanation wording separating the exact d = 3 count from the PyMatching HYPOTHESIS;
  notation kept and explained where it occurs (Chapters 1, 2; solution 5.2). Repository proposals carried forward to Stage 3.
- Inspected the planned Appendices A and B: covered elsewhere except the trace (new D17). Proposals in the integration report §11.
## Verified (real output)
- PDF checkers: no HARD problems (204, 192, 143 pages); five pages looked at. Affected verify/QC scripts: outputs byte-identical.
  `qc_integration.py` 0 HARD; `pytest -q` 716 passed; `build_report.py --check` up to date; protected-path diff empty. Nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- D13 (no Appendices A/B; pointer table) and D17 (define the trace in Chapter 8 §D.1; correct Chapter 11 §B) wait for approval.
## Next action
- Student: decide D13 and D17; then start studying with `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` §C, Step 0.

# 2026-11-26, Study session 15, part 2 (learning companion: Stage 8 completed)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- D13 (approved): no Appendices A/B; a mapping table in `docs/learning_companion/SYLLABUS.md` points every planned topic, the trace
  included, to the chapter or QFF section that teaches it.
- D17 (approved): the trace defined in Chapter 8 §D.1 with a worked mini-example (five checks written first in `verify_ch08.py`,
  now 81); Chapter 11's prerequisite source corrected; glossary entry "Trace".
- All three PDFs rebuilt and checked; PROGRESS, integration report (§12: completion and carry-forward), index updated.
## Verified (real output)
- `verify_ch08.py` 81 PASS; `verify_ch11.py`, `qc_volume1/2/3.py` identical to saved outputs; `qc_integration.py` 0 HARD, 0 SOFT;
  PDF checkers no HARD problems (206, 192, 143 pages); `pytest -q` 716 passed (65.36 s); `build_report.py --check` up to date;
  `git diff` over code, tests, scripts, results, figures, notebooks, study notes, plans and reports: empty. Nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- Carried forward to Stage 3: repository proposals C1–C12, C15, C16, AUD-1–4, AUD-7; scientific questions B1–B4, B8, B9; literature
  checks A1–A5 (A5 first), A7, A9, A11–A17.
## Next action
- Student: begin studying with `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` §C, Step 0. Ask for Stage 3 when ready.

# 2026-11-26, Study session 16 (learning companion: Stage 3, the independent contribution roadmap)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- New `docs/learning_companion/04_contribution_roadmap/INDEPENDENT_CONTRIBUTION_ROADMAP.md`: every open item (C, AUD, B, R, A, T)
  given one disposition; 11 full entries in three tiers; C7 and C12 evaluated side by side; recommended line P1 (own three-qubit
  simulation, Checkpoint B) → C7 + C6 (Checkpoint C) → B8 (Checkpoint F) → B1 (Checkpoint I), with A5 as a gate; hints and
  acceptance criteria for the three; an evidence ladder for "reproduced / research-worthy / novel / resume"; milestone table tied to
  the navigation guide's checkpoints (about 230–360 h on the recommended line: more than a year at 4 h/week; a one-year core given).
- Pointers updated in eight companion documents; the consolidated document's §3 ranking marked superseded (its entries unchanged).
## Verified (real output)
- Read-only re-checks: C7 on E6.2 (293 → 287 random points, tail 0.607 → 0.576); C12 on the d = 3 surface code (rate(0.5) = 0.5,
  default raises, high=0.4 gives the pinned 0.07528). My own wrong prediction: I expected high=0.4 to work for the repetition code;
  it raises, because that code's break-even is ½ itself (now recorded in the roadmap).
- `qc_integration.py` 0 HARD, 0 SOFT (80 files); `pytest -q tests/test_report.py` 43 passed; `pytest -q` 716 passed (64.75 s);
  `build_report.py --check` up to date; `git diff` over code, tests, scripts, results, figures, notebooks, study notes, plans,
  reports and prompts: empty. Nothing committed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- Approve or change the recommended line; whether to commit the session-16 documents.
## Next action
- Student: read the roadmap's §1, §2 and §9 (about 30 minutes), then approve or change the recommended line.

# 2026-11-26, Study session 16, part 2 (learning companion: Stage 3 revised and closed)
_Entry written by Claude (Opus 5.5) in authoring mode; not a build phase._

## What was done
- The student approved the roadmap's priorities (C7 first; C12 later) and asked for a revision. Roadmap v1.1, §1: Level 1 = C7 (+ C6),
  the minimum viable independent contribution (gate: Checkpoint B plus Chapter 10 §D.1–D.4; Checkpoint C recommended); Level 2 = a
  three-month Builder Club checkpoint with a core (about 20–30 h: Step 0, Checkpoint A, Exercise 2.9 or 4.9 from raw data) and an
  extended version (about 45–70 h: Checkpoint B, Exercises 8.6 and 8.12, P1); Level 3 = the optional long-term trajectory. No weekly
  pace is assumed; §10 lost its cumulative weeks and review-by-review targets; every hour figure is approximate.
- Pacing sentences in the navigation guide and learning roadmap marked as illustrations. Found and fixed: the learning roadmap's
  minimum path said 32–48 h, but its items 1–3 alone total 41–47 h.
## Verified (real output)
- `qc_integration.py` 0 HARD, 0 SOFT (output deterministic); `pytest -q tests/test_report.py` 43 passed; full checks before the
  commit: see the commit's session record in PROGRESS.md. Stage 3 documentation committed with the student's permission; not pushed.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student in this session.
## Open questions
- None for Stage 3. Repository proposals and scientific questions stay open as listed in the roadmap's §3.
## Next action
- Student, after the exams: `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` §C, Step 0 (milestone M0).

# 2026-11-30, Repository session (consolidation and publication preparation)
_Entry written by Claude (Opus 5.5); repository housekeeping, not a study session and not a build phase._

## What was done
- `main` fast-forwarded to `study` (no merge commit, no history rewritten; `prototype-v1` still at `b7c7b25`) and pushed.
- The three Learning Companion PDFs rebuilt from `2da40fa` without source changes (only the cover and build line differ in
  text) and tracked in git through exact-path exceptions in `.gitignore`; `build/README.md` and the build-script docstrings
  now say so. A local, untracked notes file is excluded through `.git/info/exclude`.
- Publication audit: no credentials or private documents in any commit; the Qiskit Fall Fest notes were never committed and
  no passage from them was copied; every relative link checked. The root `README.md` gained a Learning Companion section and a
  who-did-what table. Open for the student: a licence, the personal details in the repository, and the companion README's
  stale "git-ignored" row.
## Verified (real output)
- All three PDF checkers: "No HARD problems". Full `pytest -q`: 716 passed. README: 22 links, all to committed files.
## What the student got right or wrong
- Nothing to record: no questions were answered by the student. The student has not yet studied the Learning Companion.
## Open questions
- None scientific. The repository decisions above stay with the student.
## Next action
- Student, after the exams: `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` §C, Step 0 (milestone M0).
