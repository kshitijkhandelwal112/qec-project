"""Phase 0 tests: binomial probabilities and confidence intervals (library: src/qec/stats.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Hand-computed cases: three fair coins; closed forms of the intervals at k = 0
   and k = n; the 5-out-of-10 Wilson interval worked out on paper.
2. Defining equations: the Wilson endpoints must solve (p_hat - p)^2 = z^2 p(1-p)/n;
   the Clopper-Pearson endpoints must put probability alpha/2 in each tail.
3. Independent implementation: SciPy's binomtest(...).proportion_ci (test-only
   dependency; skipped if SciPy is missing).
4. Exact coverage: coverage(p) = sum over k of P(X = k) * [p inside interval(k)].
   This is a finite sum, so the test has no randomness and cannot be flaky.
"""

import math
from fractions import Fraction

import pytest

from qec import stats

Z95 = 1.959963984540054  # ESTABLISHED: 97.5th percentile of the standard normal


def exact_coverage(interval_fn, n, p, confidence=0.95):
    """Probability that the interval built from X ~ Binomial(n, p) contains p."""
    total = 0.0
    for k in range(n + 1):
        low, high = interval_fn(k, n, confidence)
        if low <= p <= high:
            total += stats.binomial_pmf(k, n, p)
    return total


# ---------------------------------------------------------------------------
# z_score
# ---------------------------------------------------------------------------

def test_z_score_known_values():
    assert stats.z_score(0.95) == pytest.approx(Z95, abs=1e-9)
    # A normal variable lies within z standard deviations with probability erf(z / sqrt(2)).
    for z in (0.5, 1.0, 2.0, 3.0):
        assert stats.z_score(math.erf(z / math.sqrt(2))) == pytest.approx(z, abs=1e-9)


def test_z_score_rejects_bad_confidence():
    for bad in (0.0, 1.0, -0.1, 1.5):
        with pytest.raises(ValueError):
            stats.z_score(bad)


# ---------------------------------------------------------------------------
# binomial pmf / cdf / tail
# ---------------------------------------------------------------------------

def test_binomial_pmf_hand_cases():
    # Three fair coins: 0, 1, 2, 3 heads have probability 1/8, 3/8, 3/8, 1/8.
    for k, expected in enumerate([1 / 8, 3 / 8, 3 / 8, 1 / 8]):
        assert stats.binomial_pmf(k, 3, 0.5) == pytest.approx(expected, rel=1e-12)
    # Two trials with p = 0.1: 0.9^2, 2 * 0.1 * 0.9, 0.1^2.
    for k, expected in enumerate([0.81, 0.18, 0.01]):
        assert stats.binomial_pmf(k, 2, 0.1) == pytest.approx(expected, rel=1e-12)


def test_binomial_pmf_with_certain_outcomes():
    assert [stats.binomial_pmf(k, 3, 0.0) for k in range(4)] == [1.0, 0.0, 0.0, 0.0]
    assert [stats.binomial_pmf(k, 3, 1.0) for k in range(4)] == [0.0, 0.0, 0.0, 1.0]


def test_binomial_pmf_matches_exact_rational_arithmetic():
    cases = [(10, 3, Fraction(1, 4)), (60, 30, Fraction(1, 2)), (2000, 37, Fraction(1, 100)),
             (2000, 0, Fraction(1, 1000)), (500, 499, Fraction(9, 10))]
    for n, k, p in cases:
        exact = math.comb(n, k) * p**k * (1 - p) ** (n - k)  # a Fraction: no rounding at all
        # abs=0: one case is about 1e-22, far below pytest.approx's default absolute tolerance
        assert stats.binomial_pmf(k, n, float(p)) == pytest.approx(float(exact), rel=1e-9, abs=0)


def test_binomial_pmf_sums_to_one():
    for n, p in [(1, 0.3), (10, 0.5), (57, 0.01), (400, 0.9)]:
        assert math.fsum(stats.binomial_pmf(k, n, p) for k in range(n + 1)) == pytest.approx(1.0, abs=1e-10)


def test_cdf_and_tail_hand_cases():
    assert stats.binomial_cdf(0, 3, 0.5) == pytest.approx(1 / 8)
    assert stats.binomial_cdf(1, 3, 0.5) == pytest.approx(1 / 2)
    assert stats.binomial_cdf(3, 3, 0.5) == pytest.approx(1.0)
    assert stats.binomial_tail(0, 3, 0.5) == pytest.approx(1.0)
    assert stats.binomial_tail(2, 3, 0.5) == pytest.approx(1 / 2)
    assert stats.binomial_tail(3, 3, 0.5) == pytest.approx(1 / 8)


def test_cdf_and_tail_are_complementary():
    for n, p in [(5, 0.2), (40, 0.5), (300, 0.03)]:
        for k in range(-1, n + 1):
            total = stats.binomial_cdf(k, n, p) + stats.binomial_tail(k + 1, n, p)
            assert total == pytest.approx(1.0, abs=1e-10)


def test_majority_of_three_fails_with_probability_3p2_minus_2p3():
    # DERIVED: two or more of three independent bits flip with probability
    # 3 p^2 (1 - p) + p^3 = 3 p^2 - 2 p^3.  (Reused in Phases 1 and 4.)
    for p in (0.0, 0.001, 0.1, 0.25, 0.5, 0.9, 1.0):
        assert stats.binomial_tail(2, 3, p) == pytest.approx(3 * p**2 - 2 * p**3, abs=1e-12)


def test_tiny_tails_keep_their_relative_precision():
    # Added in Phase 3. The first version computed small tails as 1 - (almost 1),
    # which rounds to 0. Tails are now summed directly, moving away from the mean.
    # abs=0 switches off pytest.approx's default absolute tolerance of 1e-12, which
    # would otherwise accept 0.0 for every number in this test.
    assert stats.binomial_tail(20, 20, 0.05) == pytest.approx(0.05**20, rel=1e-9, abs=0)
    assert stats.binomial_cdf(0, 20, 0.95) == pytest.approx(0.05**20, rel=1e-9, abs=0)
    # Exact rational arithmetic for an upper and a lower tail.
    p = Fraction(1, 10)
    upper = sum(math.comb(30, i) * p**i * (1 - p) ** (30 - i) for i in range(25, 31))
    assert stats.binomial_tail(25, 30, 0.1) == pytest.approx(float(upper), rel=1e-9, abs=0)
    lower = sum(math.comb(1000, i) for i in range(0, 3)) * Fraction(1, 2) ** 1000
    assert stats.binomial_cdf(2, 1000, 0.5) == pytest.approx(float(lower), rel=1e-9, abs=0)
    # A small tail far from the short end of the range: P(X >= 3) for n = 1000, p = 1e-6.
    exact = 1 - sum(math.comb(1000, i) * Fraction(1, 10**6) ** i * (1 - Fraction(1, 10**6)) ** (1000 - i)
                    for i in range(3))
    assert stats.binomial_tail(3, 1000, 1e-6) == pytest.approx(float(exact), rel=1e-9, abs=0)


def test_tails_and_intervals_for_very_large_counts():
    # Added in Phase 3: closes a Phase 0 "Unclear" item (large k and large n - k).
    scipy_stats = pytest.importorskip("scipy.stats")
    for k, n in [(500_000, 1_000_000), (1000, 10_000_000), (9_999_000, 10_000_000)]:
        step = 0.001 * min(k / n, 1 - k / n)
        for p in (k / n, k / n + step, k / n - step):
            assert stats.binomial_cdf(k, n, p) == pytest.approx(scipy_stats.binom.cdf(k, n, p), rel=1e-7, abs=0)
            assert stats.binomial_tail(k, n, p) == pytest.approx(scipy_stats.binom.sf(k - 1, n, p), rel=1e-7, abs=0)
        # ESTABLISHED: the Clopper-Pearson limits are quantiles of beta distributions.
        low, high = stats.clopper_pearson_interval(k, n)
        assert low == pytest.approx(scipy_stats.beta.ppf(0.025, k, n - k + 1), rel=1e-7)
        assert high == pytest.approx(scipy_stats.beta.ppf(0.975, k + 1, n - k), rel=1e-7)


def test_binomial_functions_validate_arguments():
    with pytest.raises(ValueError):
        stats.binomial_pmf(4, 3, 0.5)
    with pytest.raises(ValueError):
        stats.binomial_pmf(-1, 3, 0.5)
    with pytest.raises(ValueError):
        stats.binomial_pmf(1, 3, 1.5)
    with pytest.raises(ValueError):
        stats.binomial_cdf(1, 3, -0.5)


# ---------------------------------------------------------------------------
# Wald (normal approximation) interval: the textbook formula, kept as a baseline
# ---------------------------------------------------------------------------

def test_wald_hand_case():
    # p_hat = 0.5, n = 100: half-width = z * sqrt(0.25 / 100) = z * 0.05.
    low, high = stats.wald_interval(50, 100)
    assert low == pytest.approx(0.5 - Z95 * 0.05, abs=1e-9)
    assert high == pytest.approx(0.5 + Z95 * 0.05, abs=1e-9)


def test_wald_collapses_when_no_failures_are_seen():
    # The pitfall that makes Wald unusable for rare logical errors.
    assert stats.wald_interval(0, 1000) == (0.0, 0.0)
    low, high = stats.wilson_interval(0, 1000)
    assert low == 0.0 and high > 0.0


# ---------------------------------------------------------------------------
# Wilson score interval: the default interval for this project
# ---------------------------------------------------------------------------

def test_wilson_closed_forms_at_the_edges():
    # DERIVED from the Wilson formula with p_hat = 0 and p_hat = 1.
    for n in (1, 10, 1000):
        low, high = stats.wilson_interval(0, n)
        assert low == 0.0
        assert high == pytest.approx(Z95**2 / (n + Z95**2), rel=1e-9)
        low, high = stats.wilson_interval(n, n)
        assert low == pytest.approx(n / (n + Z95**2), rel=1e-9)
        assert high == 1.0


def test_wilson_hand_computed_numbers():
    # Worked by hand in docs/study/phase0.md (4 significant figures).
    low, high = stats.wilson_interval(0, 10)
    assert high == pytest.approx(0.2775, abs=5e-5)
    low, high = stats.wilson_interval(5, 10)
    assert low == pytest.approx(0.2366, abs=5e-5)
    assert high == pytest.approx(0.7634, abs=5e-5)


def test_wilson_endpoints_solve_the_score_equation():
    for n in (5, 30, 1000, 10**6):
        for k in sorted({1, n // 3, n // 2, n - 1}):
            for confidence in (0.68, 0.95, 0.99):
                z = stats.z_score(confidence)
                p_hat = k / n
                for endpoint in stats.wilson_interval(k, n, confidence):
                    lhs = (p_hat - endpoint) ** 2
                    rhs = z**2 * endpoint * (1 - endpoint) / n
                    assert lhs == pytest.approx(rhs, rel=1e-6, abs=1e-18)


def test_wilson_symmetry_between_failures_and_successes():
    for k, n in [(0, 7), (2, 7), (13, 100), (999, 1000)]:
        low, high = stats.wilson_interval(k, n)
        mirrored_low, mirrored_high = stats.wilson_interval(n - k, n)
        assert low == pytest.approx(1 - mirrored_high, abs=1e-12)
        assert high == pytest.approx(1 - mirrored_low, abs=1e-12)


def test_wilson_contains_the_point_estimate_and_narrows_with_more_data():
    widths = []
    for n in (10, 100, 1000, 10000):
        k = n // 10
        low, high = stats.wilson_interval(k, n)
        assert 0.0 <= low <= k / n <= high <= 1.0
        widths.append(high - low)
    assert widths == sorted(widths, reverse=True)


def test_wilson_matches_scipy():
    scipy_stats = pytest.importorskip("scipy.stats")
    # n stops at 10**4 because SciPy also computes an exact p-value, which is slow for huge n.
    for n in (1, 7, 10, 50, 1000, 10**4):
        for k in sorted({0, 1, n // 3, n // 2, n - 1, n}):
            for confidence in (0.68, 0.95, 0.99):
                reference = scipy_stats.binomtest(k, n).proportion_ci(
                    confidence_level=confidence, method="wilson")
                low, high = stats.wilson_interval(k, n, confidence)
                assert low == pytest.approx(reference.low, abs=1e-12)
                assert high == pytest.approx(reference.high, abs=1e-12)


def test_wilson_exact_coverage_is_close_to_nominal():
    for n in (50, 200, 1000):
        for p in (0.1, 0.3, 0.5):
            coverage = exact_coverage(stats.wilson_interval, n, p)
            assert 0.92 <= coverage <= 0.98, (n, p, coverage)


def test_wilson_beats_wald_for_a_small_error_rate():
    # Hand estimate before running (n = 50, p = 0.02): Wald misses whenever k = 0,
    # which happens with probability 0.98^50 = 0.364, so its coverage is about 0.64.
    # Wilson only misses for k >= 3, giving coverage of about 0.92.
    wald = exact_coverage(stats.wald_interval, 50, 0.02)
    wilson = exact_coverage(stats.wilson_interval, 50, 0.02)
    assert wald == pytest.approx(0.64, abs=0.01)
    assert wilson == pytest.approx(0.92, abs=0.01)


# ---------------------------------------------------------------------------
# Clopper-Pearson ("exact") interval: conservative cross-check
# ---------------------------------------------------------------------------

def test_clopper_pearson_closed_forms_at_the_edges():
    # DERIVED: with k = 0 the upper limit solves (1 - p)^n = alpha / 2.
    for n in (1, 10, 200):
        low, high = stats.clopper_pearson_interval(0, n)
        assert low == 0.0
        assert high == pytest.approx(1 - 0.025 ** (1 / n), abs=1e-10)
        low, high = stats.clopper_pearson_interval(n, n)
        assert low == pytest.approx(0.025 ** (1 / n), abs=1e-10)
        assert high == 1.0


def test_clopper_pearson_endpoints_put_alpha_over_two_in_each_tail():
    for k, n in [(1, 10), (5, 10), (9, 10), (3, 200), (100, 200)]:
        for confidence in (0.68, 0.95, 0.99):
            alpha = 1 - confidence
            low, high = stats.clopper_pearson_interval(k, n, confidence)
            assert stats.binomial_tail(k, n, low) == pytest.approx(alpha / 2, rel=1e-6)
            assert stats.binomial_cdf(k, n, high) == pytest.approx(alpha / 2, rel=1e-6)


def test_clopper_pearson_matches_scipy():
    scipy_stats = pytest.importorskip("scipy.stats")
    cases = [(k, n) for n in (1, 7, 10, 50, 1000) for k in sorted({0, 1, n // 3, n // 2, n - 1, n})]
    cases.append((3, 10**6))  # few failures in many shots: the typical QEC situation
    for k, n in cases:
        for confidence in (0.68, 0.95, 0.99):
            reference = scipy_stats.binomtest(k, n).proportion_ci(
                confidence_level=confidence, method="exact")
            low, high = stats.clopper_pearson_interval(k, n, confidence)
            assert low == pytest.approx(reference.low, abs=1e-9)
            assert high == pytest.approx(reference.high, abs=1e-9)


def test_clopper_pearson_coverage_is_never_below_nominal():
    # ESTABLISHED property of the Clopper-Pearson construction.
    for n in (10, 30, 50):
        for p in (0.02, 0.1, 0.3, 0.5):
            assert exact_coverage(stats.clopper_pearson_interval, n, p) >= 0.95 - 1e-9


# ---------------------------------------------------------------------------
# Exact two-sided binomial test (added in Phase 1 to compare simulation with theory)
# ---------------------------------------------------------------------------

def test_two_sided_p_value_hand_cases():
    # Three fair coins. Seeing 0 heads: the smaller tail is P(X <= 0) = 1/8, doubled = 1/4.
    assert stats.binomial_two_sided_p_value(0, 3, 0.5) == pytest.approx(0.25)
    assert stats.binomial_two_sided_p_value(3, 3, 0.5) == pytest.approx(0.25)
    # Seeing 1 head: the smaller tail is P(X <= 1) = 1/2, doubled = 1 (never above 1).
    assert stats.binomial_two_sided_p_value(1, 3, 0.5) == pytest.approx(1.0)


def test_two_sided_p_value_when_the_expected_probability_is_zero():
    assert stats.binomial_two_sided_p_value(0, 100, 0.0) == 1.0
    assert stats.binomial_two_sided_p_value(1, 100, 0.0) == 0.0


def test_two_sided_p_value_agrees_with_the_clopper_pearson_interval():
    # ESTABLISHED: the Clopper-Pearson interval is exactly the set of p that this
    # test does not reject, so "p_value >= alpha" and "p inside the interval" must agree.
    alpha = 0.05
    for n in (10, 40):
        for k in range(n + 1):
            low, high = stats.clopper_pearson_interval(k, n, 1 - alpha)
            for p in [i / 50 for i in range(51)]:
                if min(abs(p - low), abs(p - high)) < 1e-9:
                    continue  # exactly on an endpoint: rounding decides, skip
                not_rejected = stats.binomial_two_sided_p_value(k, n, p) >= alpha
                assert not_rejected == (low <= p <= high), (k, n, p)


def test_two_sided_p_value_validates_arguments():
    with pytest.raises(ValueError):
        stats.binomial_two_sided_p_value(11, 10, 0.5)
    with pytest.raises(ValueError):
        stats.binomial_two_sided_p_value(1, 10, 1.5)


# ---------------------------------------------------------------------------
# Argument validation shared by all intervals
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("interval", ["wald_interval", "wilson_interval", "clopper_pearson_interval"])
def test_intervals_validate_arguments(interval):
    fn = getattr(stats, interval)
    for k, n in [(-1, 10), (11, 10), (0, 0)]:
        with pytest.raises(ValueError):
            fn(k, n)
    for bad_confidence in (0.0, 1.0):
        with pytest.raises(ValueError):
            fn(1, 10, bad_confidence)


# ---------------------------------------------------------------------------
# Two samples: Fisher's exact test (added in Phase 9)
# ---------------------------------------------------------------------------
# Plan, written before the code existed. Two samplers give k1 failures in n1
# shots and k2 in n2. If both have the same failure probability, then given the
# total K = k1 + k2, every way of placing the K failures among the n1 + n2 shots
# is equally likely, so k1 follows the hypergeometric distribution
#     P(k1 = k) = C(n1, k) C(n2, K - k) / C(n1 + n2, K).
# The two-sided p-value adds up all outcomes that are no more likely than the
# observed one. Hand case: n1 = n2 = 4, K = 4: P = 1, 16, 36, 16, 1 over 70.

def test_two_sample_p_value_hand_cases():
    assert stats.two_sample_p_value(3, 4, 1, 4) == pytest.approx(34 / 70)
    assert stats.two_sample_p_value(4, 4, 0, 4) == pytest.approx(2 / 70)
    assert stats.two_sample_p_value(2, 4, 2, 4) == pytest.approx(1.0)
    assert stats.two_sample_p_value(0, 5, 0, 9) == 1.0
    assert stats.two_sample_p_value(5, 5, 9, 9) == 1.0


def test_two_sample_p_value_does_not_depend_on_the_order_or_on_what_is_called_a_failure():
    reference = stats.two_sample_p_value(7, 40, 19, 55)
    assert stats.two_sample_p_value(19, 55, 7, 40) == pytest.approx(reference, rel=1e-12)
    assert stats.two_sample_p_value(33, 40, 36, 55) == pytest.approx(reference, rel=1e-12)


def test_two_sample_p_value_agrees_with_scipy():
    scipy_stats = pytest.importorskip("scipy.stats")
    import random
    generator = random.Random(20261112)
    for _ in range(200):
        n1, n2 = generator.randint(1, 60), generator.randint(1, 60)
        k1, k2 = generator.randint(0, n1), generator.randint(0, n2)
        theirs = scipy_stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1]
        assert stats.two_sample_p_value(k1, n1, k2, n2) == pytest.approx(theirs, rel=1e-7), (k1, n1, k2, n2)


def test_two_sample_p_value_with_a_million_shots():
    # Large counts: close to the normal approximation with the pooled rate.
    pooled = 200_900 / 2_000_000
    z = 900 / math.sqrt(2 * 1_000_000 * pooled * (1 - pooled))
    normal = math.erfc(z / math.sqrt(2))
    assert stats.two_sample_p_value(100_000, 1_000_000, 100_900, 1_000_000) == pytest.approx(normal, rel=0.02)
    assert stats.two_sample_p_value(100_000, 1_000_000, 104_000, 1_000_000) < 1e-15


def test_two_sample_p_value_validates_arguments():
    for bad in [(5, 4, 1, 4), (-1, 4, 1, 4), (1, 4, 1, 0)]:
        with pytest.raises(ValueError):
            stats.two_sample_p_value(*bad)
