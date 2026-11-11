# Phase 0 study note: GF(2) linear algebra and confidence intervals

Written by Claude Code for Kshitij. Claim labels: ESTABLISHED / DERIVED / SIMULATED /
HYPOTHESIS / UNVERIFIED (see README). Every number below was either worked by hand or
printed by the code in this repo on 2026-11-11.

Code: `src/qec/gf2.py`, `src/qec/stats.py`. Tests: `tests/test_gf2.py`, `tests/test_stats.py`.

## Prerequisites

- Matrix multiplication and row reduction (Gaussian elimination) over ordinary numbers.
- XOR on bits.
- Independent events and "n choose k".
- From your log: `np.array`, `@`, `np.allclose`.

## The idea in plain language

### Part A: GF(2)

GF(2) is arithmetic with only 0 and 1, where 1 + 1 = 0. Addition is XOR,
multiplication is AND. (ESTABLISHED)

All of linear algebra still works: rank, row reduction, null space, solving
equations. You just reduce mod 2 after every step. One simplification: since
1 = -1, adding a row and subtracting a row are the same thing.

Why error correction needs it (ESTABLISHED, standard coding theory):

- A parity check is one row of a matrix H. A bit string c is a valid codeword exactly
  when H c = 0. So the code is `nullspace(H)`.
- If an error e flips some bits, the syndrome is s = H e.
- Decoding means finding an e with H e = s, which is `solve(H, s)`.

Phase 1 uses exactly these three calls. In Phase 5, Pauli operators become bit
vectors and "do these two operators commute?" becomes a GF(2) product.

### Part B: confidence intervals

A simulation runs n shots and sees k failures. The estimate p_hat = k / n is not the
true failure probability p; another run would give a different k. A 95% confidence
interval is a range computed from (k, n) by a recipe that captures the true p in about
95% of repeated experiments. (ESTABLISHED definition)

Three recipes are in `stats.py`:

| Interval | Idea | Use here |
|---|---|---|
| Wald | p_hat ± z · sqrt(p_hat (1 - p_hat) / n) | baseline only |
| Wilson | all p for which p_hat is within z standard deviations of p, with the standard deviation taken at p | default |
| Clopper-Pearson | all p under which the observed k is not in an extreme tail of probability α/2 | conservative cross-check |

z = 1.95996 for 95% (ESTABLISHED).

## Worked example A: one matrix, three answers

    A = [1 1 0]
        [0 1 1]
        [1 0 1]

Row-reduce over GF(2):

1. Pivot in column 0 is row 0. Row 2 has a 1 in column 0, so R2 ← R2 + R0 = [0 1 1].
2. Pivot in column 1 is row 1. R0 ← R0 + R1 = [1 0 1]. R2 ← R2 + R1 = [0 0 0].

    RREF = [1 0 1]
           [0 1 1]
           [0 0 0]      pivots in columns 0 and 1, so rank = 2

(DERIVED by hand; `test_rref_hand_cases` checks it.)

Over the real numbers the same matrix has determinant 2 and rank 3. Over GF(2) the
determinant is 2 mod 2 = 0. `np.linalg.matrix_rank(A)` returns 3, which is the wrong
answer for our purposes. (DERIVED; `test_rank_hand_cases`.)

Null space: column 2 is free. Row 0 says x0 + x2 = 0, row 1 says x1 + x2 = 0. Setting
x2 = 1 gives x = (1, 1, 1). Check: every row of A has exactly two 1s, and 2 = 0.

Solve A x = (1, 1, 0): the same row operations on the extra column give
x0 + x2 = 0, x1 + x2 = 1 and 0 = 0. With the free variable x2 = 0: x = (0, 1, 0).
The only other solution is x + (1, 1, 1) = (1, 0, 1).

Solve A x = (1, 1, 1): the last row becomes 0 = 1. No solution; `solve` returns `None`.

## Worked example B: zero failures in ten shots

p_hat = 0.

- Wald: 0 ± 1.96 · sqrt(0 · 1 / 10) = [0, 0]. It claims certainty from ten shots.
- Wilson: with p_hat = 0 the formula simplifies to [0, z² / (n + z²)]
  = 3.8415 / 13.8415 = **0.2775**. (DERIVED; `test_wilson_hand_computed_numbers`.)
- Clopper-Pearson: solve (1 - p)^10 = 0.025, so p = 1 - 0.025^0.1 = **0.3085**. (DERIVED)

Ten clean shots are consistent with a true failure rate anywhere up to roughly 30%.

How often does each recipe actually capture the true p? For n = 50 and p = 0.02,
summing the binomial probabilities exactly (DERIVED by exact computation, no sampling):

| Interval | Stated | Actual coverage |
|---|---|---|
| Wald | 95% | 63.5% |
| Wilson | 95% | 92.2% |
| Clopper-Pearson | 95% | 98.2% |

Wald misses whenever k = 0, which happens with probability 0.98^50 = 0.364.
Wilson is close to 95% but not guaranteed: across the nine (n, p) pairs in
`test_wilson_exact_coverage_is_close_to_nominal` it ranged from 93.5% to 97.0%.
Clopper-Pearson never drops below 95% (ESTABLISHED property) and pays for it in width.

## Check your understanding

1. Row-reduce this matrix over GF(2) by hand. What are the rank and a null-space
   basis? Check with `gf2.rref` and `gf2.nullspace`.

       [1 0 1 1]
       [1 1 0 1]
       [0 1 1 0]

2. Matrix A above has determinant 2. Explain in one or two sentences why that makes it
   invertible over the real numbers but not over GF(2).
3. You run 200 shots and see 0 logical failures. A friend says "the logical error rate
   is zero". What is the 95% Wilson upper bound? How many failure-free shots would you
   need for that upper bound to drop below 0.001?

Answers are at the bottom. Try first.

## Common pitfalls

- **Real-number tools on GF(2) data.** `np.linalg.matrix_rank`, `inv`, `solve` and
  `det` work over the reals. `as_gf2` rejects float arrays on purpose, so `np.eye(3)`
  must be written `np.eye(3, dtype=int)`.
- **Forgetting `% 2`** after `@`.
- **A null-space basis is not unique.** Test "is this a valid basis", not "is it equal
  to mine", unless a convention is fixed (ours: one vector per free column).
- **`solve` returns one solution.** The others differ by null-space vectors. In
  decoding, that means several errors share a syndrome and the decoder has to pick.
- **"95% confidence" describes the recipe, not one interval.** It does not mean "p is
  in this particular range with probability 95%". (ESTABLISHED)
- **Never report "error rate = 0".** Report k, n and the interval.
- **An interval covers sampling noise only.** It says nothing about bugs or a wrong
  noise model.
- **Exact versus approximate comparisons.** This answers the "Unclear" item in your
  2026-11-08 log entry. 1/sqrt(2) has no exact binary representation, so `H @ H`
  comes out as 0.9999999999999998 and -2.2e-17 instead of 1 and 0. Float tests
  therefore compare with a tolerance (`np.allclose`, `pytest.approx`). GF(2) values
  are integers, so those tests use `np.array_equal` and must match exactly.

## Sources to verify (recalled from memory, no DOIs given)

- E. B. Wilson (1927), "Probable inference, the law of succession, and statistical
  inference", Journal of the American Statistical Association.
- C. J. Clopper and E. S. Pearson (1934), "The use of confidence or fiducial limits
  illustrated in the case of the binomial", Biometrika.
- L. D. Brown, T. T. Cai, A. DasGupta (2001), "Interval estimation for a binomial
  proportion", Statistical Science. UNVERIFIED recollection: it recommends
  Wilson-type intervals over Wald.

## Answers

1. R1 ← R1 + R0 = [0 1 1 0]; R2 ← R2 + R1 = [0 0 0 0]. RREF rows: [1 0 1 1], [0 1 1 0],
   [0 0 0 0]. Rank 2. Free columns 2 and 3 give the basis (1, 1, 1, 0) and (1, 0, 0, 1).
   (Checked against the code.)
2. A matrix is invertible exactly when its determinant is non-zero in the field you
   are working in. 2 is non-zero as a real number, but 2 mod 2 = 0.
3. Upper bound = z² / (n + z²) = 3.8415 / 203.84 = 0.0188, so the rate could still be
   almost 2%. For a bound below 0.001 you need n > z² · 999 = 3837.6, so 3838 shots.
   (Checked against the code: 3837 gives 0.0010002, 3838 gives 0.0009999.)
