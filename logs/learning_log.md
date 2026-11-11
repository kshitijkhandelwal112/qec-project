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
