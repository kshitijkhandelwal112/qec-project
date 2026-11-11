"""Phase 1 tests: classical linear codes (library: src/qec/classical.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Hand-computed: Hamming(7,4) encodes the message 1011 as 0110011, and flipping
   position 5 gives the syndrome 101, which is 5 in binary.
2. Exhaustive: the codes have at most 7 bits, so every one of the 2^n received
   words is tried.
     - The syndrome decoder agrees with majority vote on every word (two decoders
       that share no code).
     - Decoding fails exactly when the error has weight >= (n+1)/2 (repetition)
       or >= 2 (Hamming).
3. Exact error rate (a finite sum over all error patterns) equals the binomial-tail
   formula. No sampling.
4. Monte Carlo with a fixed seed against the formula. Agreement criterion, fixed in
   advance: a point DISAGREES if its exact two-sided binomial p-value is below
   0.01 / (number of points) (Bonferroni correction, so the chance of any false
   alarm in the whole test is at most 1%). The test passes if no point disagrees.
   Negative control: deliberately wrong formulas must be rejected by the same rule.
"""

import itertools

import numpy as np
import pytest

from qec import classical, stats

REPETITION_SIZES = (3, 5, 7)
P_GRID = (0.0, 0.001, 0.01, 0.1, 0.25, 0.5, 0.75, 1.0)


def all_words(n):
    """All 2**n binary words of length n, as the rows of a uint8 array."""
    return np.array(list(itertools.product([0, 1], repeat=n)), dtype=np.uint8)


def hamming_formula(p):
    """DERIVED: Hamming(7,4) decodes correctly only for 0 or 1 flipped bits."""
    return 1 - (1 - p) ** 7 - 7 * p * (1 - p) ** 6


# ---------------------------------------------------------------------------
# Code parameters
# ---------------------------------------------------------------------------

def test_repetition_code_parameters():
    for n in REPETITION_SIZES:
        code = classical.repetition_code(n)
        assert (code.n, code.k) == (n, 1)
        assert code.H.shape == (n - 1, n)
        assert code.distance() == n
        codewords = set(map(tuple, code.codewords().tolist()))
        assert codewords == {(0,) * n, (1,) * n}


def test_hamming_code_parameters():
    code = classical.hamming_7_4()
    assert (code.n, code.k) == (7, 4)
    assert code.distance() == 3  # ESTABLISHED: Hamming(7,4) is a [7,4,3] code
    assert code.codewords().shape == (16, 7)
    assert len(set(map(tuple, code.codewords().tolist()))) == 16
    assert not ((code.H.astype(int) @ code.G.T.astype(int)) % 2).any()


def test_syndrome_is_zero_exactly_for_codewords():
    for code in [classical.repetition_code(5), classical.hamming_7_4()]:
        codewords = set(map(tuple, code.codewords().tolist()))
        for word in all_words(code.n):
            assert code.is_codeword(word) == (tuple(word.tolist()) in codewords)


# ---------------------------------------------------------------------------
# Encoding
# ---------------------------------------------------------------------------

def test_hamming_encode_hand_case():
    # Positions 1..7 hold p1 p2 d1 p4 d2 d3 d4. For data 1011:
    # p1 = d1+d2+d4 = 0, p2 = d1+d3+d4 = 1, p4 = d2+d3+d4 = 0.
    code = classical.hamming_7_4()
    assert np.array_equal(code.encode([1, 0, 1, 1]), [0, 1, 1, 0, 0, 1, 1])


def test_encode_then_extract_returns_the_message():
    for code in [classical.repetition_code(3), classical.repetition_code(7), classical.hamming_7_4()]:
        messages = all_words(code.k)
        codewords = code.encode(messages)  # many messages at once
        assert codewords.shape == (2**code.k, code.n)
        assert np.array_equal(code.extract_message(codewords), messages)
        for message in messages:  # and one at a time
            assert np.array_equal(code.extract_message(code.encode(message)), message)


# ---------------------------------------------------------------------------
# Syndromes and decoding
# ---------------------------------------------------------------------------

def test_hamming_syndrome_reads_out_the_error_position():
    code = classical.hamming_7_4()
    for codeword in code.codewords():
        for position in range(1, 8):  # positions counted from 1, as in textbooks
            received = codeword.copy()
            received[position - 1] ^= 1
            syndrome = code.syndrome(received)
            assert int("".join(map(str, syndrome.tolist())), 2) == position


def test_hamming_hand_case_flip_position_5():
    code = classical.hamming_7_4()
    received = np.array([0, 1, 1, 0, 1, 1, 1])  # 0110011 with position 5 flipped
    assert np.array_equal(code.syndrome(received), [1, 0, 1])
    assert np.array_equal(code.decode(received), [0, 1, 1, 0, 0, 1, 1])


def test_hamming_decoding_succeeds_exactly_for_errors_of_weight_0_or_1():
    code = classical.hamming_7_4()
    errors = all_words(7)
    weights = errors.sum(axis=1)
    for codeword in code.codewords():
        decoded = code.decode(codeword ^ errors)  # all 128 error patterns at once
        success = (decoded == codeword).all(axis=1)
        assert np.array_equal(success, weights <= 1)


def test_majority_vote_hand_cases():
    assert classical.majority_vote([0, 0, 1]) == 0
    assert classical.majority_vote([1, 0, 1]) == 1
    assert np.array_equal(classical.majority_vote([[1, 1, 0, 0, 0], [1, 1, 0, 1, 0]]), [0, 1])
    with pytest.raises(ValueError):
        classical.majority_vote([0, 1, 1, 0])  # a tie is possible when n is even


def test_repetition_syndrome_decoder_agrees_with_majority_vote():
    for n in REPETITION_SIZES:
        code = classical.repetition_code(n)
        words = all_words(n)
        decoded_bits = code.extract_message(code.decode(words))[:, 0]
        assert np.array_equal(decoded_bits, classical.majority_vote(words))


def test_repetition_decoding_fails_exactly_when_most_bits_flip():
    for n in REPETITION_SIZES:
        code = classical.repetition_code(n)
        errors = all_words(n)
        weights = errors.sum(axis=1)
        for codeword in code.codewords():
            decoded = code.decode(codeword ^ errors)
            failed = (decoded != codeword).any(axis=1)
            assert np.array_equal(failed, weights >= (n + 1) // 2)


def test_decode_always_returns_a_codeword():
    for code in [classical.repetition_code(5), classical.hamming_7_4()]:
        decoded = code.decode(all_words(code.n))
        assert not code.syndrome(decoded).any()


# ---------------------------------------------------------------------------
# Exact error rates (no sampling)
# ---------------------------------------------------------------------------

def test_three_bit_repetition_formula():
    code = classical.repetition_code(3)
    for p in P_GRID:
        assert code.exact_block_error_rate(p) == pytest.approx(3 * p**2 - 2 * p**3, rel=1e-9, abs=1e-18)


def test_exact_error_rate_matches_the_binomial_tail_formulas():
    for p in P_GRID:
        for n in REPETITION_SIZES:
            exact = classical.repetition_code(n).exact_block_error_rate(p)
            assert exact == pytest.approx(stats.binomial_tail((n + 1) // 2, n, p), rel=1e-9, abs=1e-18)
            assert exact == pytest.approx(classical.repetition_failure_probability(n, p), rel=1e-9, abs=1e-18)
        exact = classical.hamming_7_4().exact_block_error_rate(p)
        assert exact == pytest.approx(hamming_formula(p), rel=1e-9, abs=1e-18)
        assert exact == pytest.approx(classical.hamming_7_4_failure_probability(p), rel=1e-9, abs=1e-18)


def test_even_repetition_code_loses_half_of_the_ties():
    # DERIVED: for n = 4, an error of weight 2 and its complement share a syndrome and
    # only one of the two can be the table entry, so half of the weight-2 errors fail.
    code = classical.repetition_code(4)
    for p in P_GRID:
        expected = stats.binomial_tail(3, 4, p) + 0.5 * stats.binomial_pmf(2, 4, p)
        assert code.exact_block_error_rate(p) == pytest.approx(expected, rel=1e-9, abs=1e-18)


def test_repetition_failure_probability_properties():
    # DERIVED by symmetry: at p = 1/2 the received word carries no information.
    for n in (1, 3, 5, 7, 21):
        assert classical.repetition_failure_probability(n, 0.5) == pytest.approx(0.5, rel=1e-9, abs=1e-18)
    # More repetitions help below p = 1/2 and hurt above it.
    for p in (0.01, 0.1, 0.3, 0.49):
        rates = [classical.repetition_failure_probability(n, p) for n in (1, 3, 5, 7, 9)]
        assert rates == sorted(rates, reverse=True) and rates[0] == pytest.approx(p)
    rates = [classical.repetition_failure_probability(n, 0.7) for n in (1, 3, 5, 7, 9)]
    assert rates == sorted(rates)
    with pytest.raises(ValueError):
        classical.repetition_failure_probability(4, 0.1)


# ---------------------------------------------------------------------------
# Channel sampling
# ---------------------------------------------------------------------------

def test_sample_bit_flips_shape_and_edge_probabilities():
    rng = np.random.default_rng(1)
    flips = classical.sample_bit_flips(1000, 7, 0.3, rng)
    assert flips.shape == (1000, 7) and flips.dtype == np.uint8
    assert set(np.unique(flips).tolist()) <= {0, 1}
    assert not classical.sample_bit_flips(1000, 7, 0.0, rng).any()
    assert classical.sample_bit_flips(1000, 7, 1.0, rng).all()
    with pytest.raises(ValueError):
        classical.sample_bit_flips(10, 7, 1.5, rng)


def test_sample_bit_flips_is_reproducible():
    first = classical.sample_bit_flips(500, 5, 0.2, np.random.default_rng(42))
    second = classical.sample_bit_flips(500, 5, 0.2, np.random.default_rng(42))
    assert np.array_equal(first, second)


def test_sample_bit_flips_frequency_matches_p():
    probabilities = (0.01, 0.2, 0.5)
    for i, p in enumerate(probabilities):
        flips = classical.sample_bit_flips(100_000, 5, p, np.random.default_rng([20261111, i]))
        p_value = stats.binomial_two_sided_p_value(int(flips.sum()), flips.size, p)
        assert p_value >= 0.01 / len(probabilities), (p, p_value)


# ---------------------------------------------------------------------------
# Monte Carlo
# ---------------------------------------------------------------------------

def test_count_block_errors_with_certain_outcomes():
    rng = np.random.default_rng(3)
    for code in [classical.repetition_code(3), classical.repetition_code(7), classical.hamming_7_4()]:
        assert classical.count_block_errors(code, 0.0, 2000, rng) == 0
        # p = 1 flips every bit. For odd n that turns one repetition codeword into the
        # other; for Hamming, 1111111 is itself a codeword, so the result is a wrong codeword.
        assert classical.count_block_errors(code, 1.0, 2000, rng) == 2000


def test_count_block_errors_is_reproducible_and_independent_of_batch_size():
    code = classical.hamming_7_4()
    first = classical.count_block_errors(code, 0.1, 30_000, np.random.default_rng(5))
    second = classical.count_block_errors(code, 0.1, 30_000, np.random.default_rng(5))
    assert first == second
    # Splitting the work into batches must still simulate exactly `shots` shots.
    assert classical.count_block_errors(code, 1.0, 2500, np.random.default_rng(5), batch_size=1000) == 2500


def test_monte_carlo_agrees_with_the_formulas():
    shots = 200_000
    points = []
    for p in (0.05, 0.1, 0.2, 0.3, 0.5):
        points.append((classical.repetition_code(3), 3 * p**2 - 2 * p**3, p))
        points.append((classical.repetition_code(5), stats.binomial_tail(3, 5, p), p))
        points.append((classical.hamming_7_4(), hamming_formula(p), p))
    threshold = 0.01 / len(points)  # Bonferroni: fixed before looking at any result
    for i, (code, expected, p) in enumerate(points):
        rng = np.random.default_rng([20261111, i])
        failures = classical.count_block_errors(code, p, shots, rng)
        p_value = stats.binomial_two_sided_p_value(failures, shots, expected)
        assert p_value >= threshold, (code.name, p, failures, expected * shots, p_value)


def test_monte_carlo_rejects_deliberately_wrong_formulas():
    # Negative control: the agreement criterion must be able to fail.
    shots = 200_000
    threshold = 0.01 / 15  # the same threshold as the real test above
    # Wrong formula 1: forgetting the -2p^3 term (0.120 instead of 0.104 at p = 0.2).
    failures = classical.count_block_errors(
        classical.repetition_code(3), 0.2, shots, np.random.default_rng([20261111, 100]))
    assert stats.binomial_two_sided_p_value(failures, shots, 3 * 0.2**2) < threshold
    # Wrong formula 2: believing Hamming(7,4) corrects two errors.
    failures = classical.count_block_errors(
        classical.hamming_7_4(), 0.1, shots, np.random.default_rng([20261111, 101]))
    assert stats.binomial_two_sided_p_value(failures, shots, stats.binomial_tail(3, 7, 0.1)) < threshold
