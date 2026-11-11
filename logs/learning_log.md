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