"""Probability helpers: the binomial distribution and confidence intervals.

Setting used throughout the project: run `n` independent shots, each failing with
the same unknown probability p, and observe `k` failures. Then k ~ Binomial(n, p),
the point estimate is p_hat = k / n, and a confidence interval says how far the
true p could plausibly be from p_hat.

Three intervals are provided (each returns a tuple (low, high)):
  wilson_interval          - the project default. Behaves well for small k.
  clopper_pearson_interval - "exact": coverage is never below the stated level,
                             at the price of being wider. Slower than Wilson
                             (it searches for each limit by bisection).
  wald_interval            - the textbook p_hat +/- z * standard error. Kept only
                             as a baseline: it collapses to (0, 0) when k = 0.

Only the Python standard library is used.
"""

import math
from statistics import NormalDist


def _check_counts(k, n):
    if n <= 0:
        raise ValueError(f"need at least one trial, got n = {n}")
    if not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n, got k = {k}, n = {n}")


def _check_probability(p):
    if not 0.0 <= p <= 1.0:
        raise ValueError(f"a probability must be between 0 and 1, got {p}")


def z_score(confidence=0.95):
    """z such that a standard normal lies in [-z, z] with probability `confidence`."""
    if not 0.0 < confidence < 1.0:
        raise ValueError(f"confidence must be strictly between 0 and 1, got {confidence}")
    return NormalDist().inv_cdf(0.5 + confidence / 2)


# ---------------------------------------------------------------------------
# Binomial distribution
# ---------------------------------------------------------------------------

def binomial_pmf(k, n, p):
    """P(X = k) for X ~ Binomial(n, p):  C(n, k) * p^k * (1 - p)^(n - k)."""
    _check_counts(k, n)
    _check_probability(p)
    if p == 0.0:
        return 1.0 if k == 0 else 0.0
    if p == 1.0:
        return 1.0 if k == n else 0.0
    # Work with logarithms so that huge C(n, k) and tiny p^k never overflow:
    # log C(n, k) = lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1).
    log_pmf = (
        math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
        + k * math.log(p)
        + (n - k) * math.log1p(-p)
    )
    return math.exp(log_pmf)


def _sum_away_from_mean(start, step, n, p):
    """Sum P(X = start) + P(X = start + step) + ... until the terms no longer matter.

    Only call this with `start` on the far side of the mean in the direction of
    `step`. There the terms shrink at every step, so the sum can stop as soon as
    a term is negligible next to the total. This keeps tiny tails accurate (no
    "1 minus almost 1") and fast (a few standard deviations' worth of terms).
    """
    terms = []
    total = 0.0
    i = start
    while 0 <= i <= n:
        term = binomial_pmf(i, n, p)
        terms.append(term)
        total += term
        if term <= 1e-18 * total:
            break
        i += step
    return math.fsum(terms)


def binomial_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p). Any integer k is allowed."""
    _check_counts(0, n)
    _check_probability(p)
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    if k < n * p:  # below the mean: the lower tail is the small one, sum it directly
        return min(1.0, _sum_away_from_mean(k, -1, n, p))
    return max(0.0, 1.0 - _sum_away_from_mean(k + 1, +1, n, p))


def binomial_tail(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p). Any integer k is allowed."""
    _check_counts(0, n)
    _check_probability(p)
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    if k > n * p:  # above the mean: the upper tail is the small one, sum it directly
        return min(1.0, _sum_away_from_mean(k, +1, n, p))
    return max(0.0, 1.0 - _sum_away_from_mean(k - 1, -1, n, p))


def binomial_two_sided_p_value(k, n, p):
    """Exact test of the claim "the true failure probability is p" after seeing k failures in n shots.

    Returns 2 * min(P(X <= k), P(X >= k)) for X ~ Binomial(n, p), capped at 1.
    A small value means k is surprisingly far from n * p, in either direction.
    This is the test whose non-rejected values of p form the Clopper-Pearson interval.
    """
    _check_counts(k, n)
    _check_probability(p)
    return min(1.0, 2 * min(binomial_cdf(k, n, p), binomial_tail(k, n, p)))


# ---------------------------------------------------------------------------
# Confidence intervals for a binomial proportion
# ---------------------------------------------------------------------------

def wald_interval(k, n, confidence=0.95):
    """Normal-approximation interval p_hat +/- z * sqrt(p_hat (1 - p_hat) / n), clipped to [0, 1].

    Baseline only. Do not use it for reported results: with k = 0 it returns (0, 0).
    """
    _check_counts(k, n)
    z = z_score(confidence)
    p_hat = k / n
    half_width = z * math.sqrt(p_hat * (1 - p_hat) / n)
    return max(0.0, p_hat - half_width), min(1.0, p_hat + half_width)


def wilson_interval(k, n, confidence=0.95):
    """Wilson score interval for k failures in n shots.

    It is the set of p for which the observed p_hat is within z standard
    deviations of p, using the standard deviation sqrt(p (1 - p) / n) at p itself:
        (p_hat - p)^2 <= z^2 * p * (1 - p) / n.
    Solving that quadratic in p gives centre +/- half_width below.
    """
    _check_counts(k, n)
    z = z_score(confidence)
    p_hat = k / n
    denominator = 1 + z**2 / n
    centre = (p_hat + z**2 / (2 * n)) / denominator
    half_width = (z / denominator) * math.sqrt(p_hat * (1 - p_hat) / n + z**2 / (4 * n**2))
    # At k = 0 and k = n the formula gives exactly 0 and 1; avoid rounding noise there.
    low = 0.0 if k == 0 else max(0.0, centre - half_width)
    high = 1.0 if k == n else min(1.0, centre + half_width)
    return low, high


def _bisect(is_too_small, steps=64):
    """Find the p in [0, 1] where is_too_small(p) switches from True to False."""
    low, high = 0.0, 1.0
    for _ in range(steps):
        middle = (low + high) / 2
        if is_too_small(middle):
            low = middle
        else:
            high = middle
    return (low + high) / 2


def clopper_pearson_interval(k, n, confidence=0.95):
    """Clopper-Pearson ("exact") interval for k failures in n shots.

    With alpha = 1 - confidence:
      low  is the p at which seeing k or more failures has probability alpha / 2,
      high is the p at which seeing k or fewer failures has probability alpha / 2.
    Both are found by bisection, using the exact binomial tail sums above.
    """
    _check_counts(k, n)
    z_score(confidence)  # only to validate `confidence`
    alpha = 1 - confidence
    if k == 0:
        low = 0.0
    else:
        # P(X >= k) grows with p, so p is too small while the tail is below alpha / 2.
        low = _bisect(lambda p: binomial_tail(k, n, p) < alpha / 2)
    if k == n:
        high = 1.0
    else:
        # P(X <= k) shrinks with p, so p is too small while the cdf is above alpha / 2.
        high = _bisect(lambda p: binomial_cdf(k, n, p) > alpha / 2)
    return low, high
