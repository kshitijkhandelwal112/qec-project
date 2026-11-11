# Phase 1 study note: classical error correction

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-11.

Code: `src/qec/classical.py`. Tests: `tests/test_classical.py`.
Experiment: `scripts/phase1_classical_mc.py`, logged in `logs/experiment_log.md`.

## Prerequisites

- Phase 0: GF(2) arithmetic, `nullspace`, the binomial tail, Wilson intervals.
- Nothing quantum yet.

## The idea in plain language

**The noise.** A binary symmetric channel flips each transmitted bit independently
with probability p. (ESTABLISHED model)

**The fix.** Send more bits than the message needs, arranged so that damage is
detectable. A *parity check* says "these positions must add up to 0 mod 2". Stack the
checks as rows of a matrix H. The valid codewords are the words c with H c = 0, which
is `nullspace(H)` from Phase 0.

**The syndrome.** For a received word r = c + e (codeword plus error),

    H r = H c + H e = H e

because H c = 0. The syndrome depends only on the error, never on the message.
(DERIVED in one line; ESTABLISHED) This is the idea that carries over to quantum
codes, where you must find the error without looking at the data.

**The decoder.** Several errors give the same syndrome. For p < 1/2, fewer flips are
more likely, so pick the error with the fewest 1s for that syndrome and undo it. Our
decoder stores that choice for every syndrome in a table.

**Notation [n, k, d].** n bits sent, k message bits, d = minimum distance (the fewest
bit flips that turn one codeword into another). A code with distance d corrects any
(d - 1) / 2 flips, rounded down. (ESTABLISHED)

| Code | [n, k, d] | Corrects | Rate k/n |
|---|---|---|---|
| Repetition, n copies | [n, 1, n] | (n - 1) / 2 flips | 1/n |
| Hamming(7,4) | [7, 4, 3] | 1 flip | 4/7 |

(Checked by brute force in `test_repetition_code_parameters` and `test_hamming_code_parameters`.)

## Worked example: Hamming(7,4)

Positions 1 to 7 hold `p1 p2 d1 p4 d2 d3 d4`. Each parity bit covers the positions
whose binary number contains it: p1 covers 1, 3, 5, 7; p2 covers 2, 3, 6, 7; p4 covers
4, 5, 6, 7.

**Encode 1011** (d1 d2 d3 d4 = 1 0 1 1):

    p1 = d1 + d2 + d4 = 1 + 0 + 1 = 0
    p2 = d1 + d3 + d4 = 1 + 1 + 1 = 1
    p4 = d2 + d3 + d4 = 0 + 1 + 1 = 0        codeword = 0 1 1 0 0 1 1

**One error.** Flip position 5: received 0 1 1 0 1 1 1. Recompute the three checks:

    positions 4,5,6,7:  0 + 1 + 1 + 1 = 1
    positions 2,3,6,7:  1 + 1 + 1 + 1 = 0
    positions 1,3,5,7:  0 + 1 + 1 + 1 = 1     syndrome = 101 = 5 in binary

The syndrome spells out the position of the flipped bit. Flip bit 5 back. Done.
(DERIVED by hand; `test_hamming_hand_case_flip_position_5`.)

**Two errors.** Flip positions 5 and 6: received 0 1 1 0 1 0 1. The syndrome is
column 5 + column 6 = 101 + 110 = 011 = 3. The decoder flips position 3 and outputs
0 1 0 0 1 0 1. That is a valid codeword, so nothing looks wrong, but it differs from
what was sent in 3 places and decodes to the message 0101 instead of 1011.
(DERIVED; confirmed by running the code.) This is a *logical error*: silent, and only
visible in a simulation because the simulation knows what was sent.

## The formulas (DERIVED)

**Repetition code, n odd.** Majority vote fails exactly when (n + 1) / 2 or more of
the n bits flip:

    P_fail(n, p) = sum over i >= (n+1)/2 of  C(n, i) p^i (1 - p)^(n - i)

For n = 3: 3 p² (1 - p) + p³ = **3p² - 2p³**. Phase 4 meets this formula again for
the 3-qubit code.

**Hamming(7,4).** Every syndrome is used up by "no error" or one single-bit error, so
any error with 2 or more flips is decoded wrongly:

    P_fail(p) = 1 - (1 - p)^7 - 7 p (1 - p)^6

Both were confirmed without any sampling by trying every error pattern
(`test_repetition_decoding_fails_exactly_when_most_bits_flip`,
`test_hamming_decoding_succeeds_exactly_for_errors_of_weight_0_or_1`,
`test_exact_error_rate_matches_the_binomial_tail_formulas`).

**Small p.** Only the first term matters, so P_fail ≈ C · p^(t+1), where t is the
number of errors the code corrects:

| Code | t | Leading term | Exact value at p = 0.01 |
|---|---|---|---|
| no code, 1 bit | 0 | p | 1.00e-02 |
| repetition n=3 | 1 | 3 p² | 2.98e-04 |
| repetition n=5 | 2 | 10 p³ | 9.85e-06 |
| repetition n=7 | 3 | 35 p⁴ | 3.42e-07 |
| Hamming(7,4), 4-bit block | 1 | 21 p² | 2.03e-03 |
| no code, 4-bit block | 0 | 4 p | 3.94e-02 |

On a log-log plot the exponent t + 1 is the slope, which is why the curves in
`figures/phase1_classical_mc.png` get steeper with distance. At p = 1/2 every
repetition code fails exactly half the time (DERIVED by symmetry), and above 1/2 more
repetition makes things worse.

Preview, UNVERIFIED until Phase 9: surface-code logical error rates are expected to
show the same pattern, a power of p that grows with distance.

## What the simulation showed (SIMULATED)

Full details, tables and caveats are in `logs/experiment_log.md` (E1.1 to E1.3).

- Main run: 36 points, 1.1e8 shots, seed 20261111. It passed the agreement rule that
  was fixed before running: no point's exact p-value was below 0.01 / 36.
- 5 of the 36 95% intervals missed the formula, where 1.8 are expected. The chance of
  5 or more is 3.2%.
- Because that was unusual, three follow-up runs were added, each with its rule
  written down first: a fresh-seed replication (2 of 36 missed), a recheck of the five
  points with 10 times the shots (all passed), and 2e8 shots on the one point that
  stayed low (236,628 failures against 236,800 expected, p-value 0.72).
- Conclusion: chance. All four runs are kept in the log.
- Weak spot: three points have fewer than 1000 expected failures even at 2e7 shots.

## Check your understanding

1. Encode the message 0110 with Hamming(7,4) by hand. Then flip position 2 and compute
   the syndrome.
2. Write the failure probability of the 5-bit repetition code as a sum of three
   terms. What is its leading term for small p? Evaluate the exact formula at p = 0.1.
3. You simulate 36 independent points and draw a 95% interval on each. Every interval
   contains the true value. A friend repeats it and gets 2 misses. Which run should
   worry you?

Answers are at the bottom.

## Common pitfalls

- **Decode the error, not the message.** The syndrome carries no information about
  which codeword was sent.
- **A wrong decode still looks valid.** `decode` always returns a codeword. Failures
  are invisible unless you know what was sent.
- **Even n has ties.** With n = 4, two flips could be either half. Our table picks
  one, so half of the weight-2 errors fail (`test_even_repetition_code_loses_half_of_the_ties`).
- **Block error rate is not bit error rate**, and codes with different rates or block
  sizes are not directly comparable. The four curves in the figure are not a ranking.
- **Small error rates need many shots.** Expected failures = shots × rate. The n = 7
  code at p = 0.01 would need about 3e9 shots for 1000 failures.
- **95% intervals miss 5% of the time.** With 36 points, "all inside" happens only
  0.95^36 = 16% of the time. Decide the pass rule before running, correct it for the
  number of points (we used 0.01 / 36), and never re-run until the picture looks nice.
- **Same seed, same answer.** Reproducing a number with the same seed proves nothing
  about correctness. A replication needs a new seed.
- **The lookup table does not scale.** It has 2^(n - k) rows. Larger codes need
  cleverer decoders (Phase 8).

## Answers

1. p1 = d1 + d2 + d4 = 0 + 1 + 0 = 1, p2 = d1 + d3 + d4 = 0 + 1 + 0 = 1,
   p4 = d2 + d3 + d4 = 1 + 1 + 0 = 0. Codeword 1 1 0 0 1 1 0. Flipping position 2 gives
   syndrome 010 = 2. (Checked against the code.)
2. 10 p³ (1 - p)² + 5 p⁴ (1 - p) + p⁵. Leading term 10 p³. At p = 0.1:
   0.00810 + 0.00045 + 0.00001 = 0.00856. (Checked against the code.)
3. Neither. The expected number of misses is 36 × 0.05 = 1.8, and zero misses has
   probability 0.95^36 = 0.158. Both outcomes are ordinary.
