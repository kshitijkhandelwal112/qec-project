# Chapter 1. Errors as Random Events: Probability, the Binary Symmetric Channel, and Estimating a Failure Rate

*Volume I, Chapter 1. Version 1 (2026-11-25). Status: drafted and checked (see the verification
section at the end). Estimated study time: 4–6 hours. Target levels: L2 (mathematics), L3
(implementation).*

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** why noise in a computer is modelled with probability, and what the *independence*
   assumption means and costs.
2. **Derive** the binomial distribution $P(W = w) = \binom{n}{w} p^w (1-p)^{n-w}$ by counting error
   patterns, and use it to compute the probability of "at least one error" and "at least $t$ errors".
3. **Describe** the binary symmetric channel and say which parts of the repository use it.
4. **Estimate** a failure probability from simulated data ($\hat p = k/n$), compute its standard
   error, and explain the rule "relative error $\approx 1/\sqrt{k}$".
5. **Compute** a 95% Wilson interval by hand and explain why the simpler Wald interval is not used
   for reported results.
6. **Write** a seeded Monte Carlo simulation in NumPy and say what the seed is for.

## B. Prerequisite check

| You need | Where to refresh it |
|---|---|
| Fractions, powers, square roots; summation notation $\sum$ | School mathematics |
| What a probability is (a number between 0 and 1; probabilities of all outcomes add to 1) | School mathematics |
| Basic Python (loops, functions); you will meet NumPy arrays here | Any Python tutorial; Appendix B (planned) |
| *Not* needed: any quantum mechanics | — |

QFF notes: only P2 §5.1 is related (the "$0.97^n$" table), and this chapter derives it. You can read
this chapter before any of the QFF notes.

## C. Motivation and intuition

Every result in this repository is a statement like

> "At distance 5 and noise strength $p = 0.003$, the surface code's logical error rate per shot is
> $1.0\times10^{-3}$, with a 95% interval of …"

To understand such a sentence you need three ideas, which are the subject of this chapter:

1. **Noise is random.** We cannot say *which* qubit will fail in a given run, only how likely
   failures are. So the right language is probability.
2. **Many small independent risks add up.** One gate with a 1% failure chance is fine; a hundred of
   them almost certainly contain a failure. Error correction exists because of this arithmetic.
3. **We usually cannot compute the failure probability exactly; we estimate it by simulation.** We
   run the experiment many times on a computer and count failures. A count is noisy, so every
   estimate needs an error bar.

A classical analogy. A mobile phone sends a message as a long string of bits over a radio link.
Each bit has a small chance of being received wrongly. The engineer wants to know: what is the
chance the whole message arrives correctly, and how much redundancy is needed to make it
reliable? That is exactly the question of this book, with qubits instead of bits.

## D. Formal theory

### D.1 Random events, independence and the product rule

An **event** is something that either happens or does not in one run of an experiment, e.g. "bit 3
is flipped". Write $P(E)$ for its probability.

Two events $E$ and $F$ are **independent** if knowing whether one happened tells you nothing about
the other. Mathematically:

$$
P(E \text{ and } F) = P(E)\,P(F). \tag{1.1}
$$

This **product rule** is the definition of independence, not a theorem. It extends to any number
of independent events: the probability that all of them happen is the product of their
probabilities.

The **complement** of $E$ ("$E$ does not happen") has probability $1 - P(E)$, because exactly one
of $E$ or not-$E$ happens.

**The independence assumption in this project.** Almost every noise model in the repository assumes
that different error mechanisms are independent: bit 1 flipping does not make bit 2 more or less
likely to flip. Real hardware can violate this (for example, a cosmic ray can disturb many qubits at
once). `docs/noise_models.md`, "Limits of this noise description", lists this as a limitation
(ESTABLISHED as a modelling choice; real-device correlations are outside the project's scope).

### D.2 Counting error patterns: the binomial distribution

Consider $n$ bits, each flipped independently with probability $p$. An **error pattern** is a list
saying which bits flipped, e.g. for $n = 3$: `010` means only bit 2 flipped. There are $2^n$
patterns. The **weight** $w$ of a pattern is the number of 1s in it (the number of flipped bits).

**Probability of one specific pattern.** For the pattern `010` with $n = 3$: bit 1 not flipped
(probability $1-p$), bit 2 flipped ($p$), bit 3 not flipped ($1-p$). By the product rule (1.1):

$$
P(\texttt{010}) = (1-p)\cdot p \cdot (1-p) = p^1 (1-p)^2 .
$$

In general, a specific pattern of weight $w$ on $n$ bits has probability

$$
p^w (1-p)^{n-w}, \tag{1.2}
$$

because $w$ bits flipped (factor $p$ each) and $n - w$ did not (factor $1-p$ each). Note that this
depends only on the weight, not on *which* bits flipped.

**How many patterns have weight $w$?** Choosing which $w$ of the $n$ positions are flipped is a
choice of a subset of size $w$, so the number is the binomial coefficient

$$
\binom{n}{w} = \frac{n!}{w!\,(n-w)!}. \tag{1.3}
$$

For example $\binom{3}{1} = 3$ (patterns `100`, `010`, `001`) and $\binom{7}{2} = 21$.

**The binomial distribution.** Let $W$ be the number of flipped bits in one run. Adding up the
probabilities of all patterns with weight $w$ (they are different, non-overlapping outcomes, so
their probabilities add):

$$
\boxed{P(W = w) = \binom{n}{w} p^w (1-p)^{n-w}, \qquad w = 0, 1, \dots, n.} \tag{1.4}
$$

This is the **binomial distribution** with parameters $n$ and $p$, written $W \sim
\mathrm{Binomial}(n, p)$. (DERIVED above; ESTABLISHED in every probability textbook.)

**Sanity check: the probabilities add to 1.** By the binomial theorem,
$\sum_{w=0}^{n}\binom{n}{w}p^w(1-p)^{n-w} = \left(p + (1-p)\right)^n = 1^n = 1$.

### D.3 Two consequences you will use constantly

**"At least one error."** The complement of "at least one flip" is "no flips", which has
probability $(1-p)^n$ (the $w = 0$ term of 1.4). So

$$
P(W \ge 1) = 1 - (1-p)^n. \tag{1.5}
$$

For small $p$ and moderate $n$ this is close to $np$ (expand $(1-p)^n \approx 1 - np$), but for large
$n$ it saturates near 1. This is the arithmetic behind the QFF Part 2 §5.1 table: with 100 operations
that each fail with probability 0.03, the chance that none fails is $0.97^{100} \approx 0.048$.

**"At least $t$ errors."** Many decoders fail exactly when too many bits flip. The probability of $t$
or more flips is the **upper tail** of the binomial distribution:

$$
P(W \ge t) = \sum_{w=t}^{n} \binom{n}{w} p^w (1-p)^{n-w}. \tag{1.6}
$$

The repository computes this with `stats.binomial_tail(t, n, p)` (Chapter 2 uses it for the
repetition code).

**Small-$p$ behaviour.** When $p$ is small, the first term of (1.6) dominates, because each further
term has an extra factor of about $p$:

$$
P(W \ge t) \approx \binom{n}{t} p^t \quad (p \ll 1). \tag{1.7}
$$

So "fails when $t$ errors occur" means "failure probability goes like $p^t$". On a log-log plot
(log of failure probability against log of $p$) that is a straight line of slope $t$. You will see
exactly this in the surface-code data of Phase 9 (project explanation §4.1, Level 3).

### D.4 The binary symmetric channel

A **channel** is a model of what happens to information in transit or in storage. The **binary
symmetric channel** with flip probability $p$, written BSC($p$), takes a bit and outputs it unchanged
with probability $1 - p$ and flipped with probability $p$, independently for every bit:

```
 input            output
   0 ───(1−p)───▶ 0
     ╲          ╱
      ╲ p    p ╱
       ╲      ╱
        ╳────╳          (crossing arrows: a flip)
       ╱      ╲
   1 ───(1−p)───▶ 1
```

"Symmetric" means a 0 is as likely to flip as a 1. Sending $n$ bits through a BSC($p$) gives a
binomially distributed number of flips (Section D.2).

In the repository, Phase 1 (classical codes) uses exactly this model:
`classical.sample_bit_flips(shots, n, p, rng)` draws the error patterns. In the quantum chapters,
the analogue of the BSC is the bit-flip channel on qubits (Chapter 7), and "code capacity" noise is a
BSC-like channel on every data qubit (Chapters 7–8).

### D.5 Estimating a probability by simulation (Monte Carlo)

For small codes we can compute failure probabilities exactly (Chapters 2, 4, 8). For the surface code
under realistic noise there is no formula, so the repository *estimates* failure probabilities by
**Monte Carlo simulation**: run the experiment $n$ times with random errors and count the number $k$ of
failures. (Notation warning: from here on, $n$ is the **number of shots**, not the number of bits. The
repository uses `shots` for it.)

The natural estimate of the unknown failure probability $p_L$ ("L" for logical; from Chapter 2 on the book writes
the same quantity as $P_L$) is the observed
fraction:

$$
\hat p = \frac{k}{n}. \tag{1.8}
$$

Each shot is an independent trial that fails with probability $p_L$, so the number of failures $K$ is
itself binomially distributed: $K \sim \mathrm{Binomial}(n, p_L)$. The estimate is random: run the
simulation again with different random numbers and you will get a slightly different $k$.

### D.6 How wrong can the estimate be? Standard error

We need two facts about averages, both ESTABLISHED:

- The **mean** (expected value) of a random quantity $X$, written $E[X]$, is its probability-weighted
  average. The **variance** $\mathrm{Var}(X) = E[(X - E[X])^2]$ measures its spread, and the
  **standard deviation** is $\sqrt{\mathrm{Var}(X)}$.
- For *independent* random quantities, variances add: $\mathrm{Var}(X_1 + \dots + X_n) = \mathrm{Var}(X_1)
  + \dots + \mathrm{Var}(X_n)$. Also $\mathrm{Var}(cX) = c^2\,\mathrm{Var}(X)$ for a constant $c$.

**One shot.** Let $X$ be 1 if a shot fails and 0 otherwise. Then $E[X] = 1\cdot p_L + 0\cdot(1-p_L) =
p_L$. Since $X^2 = X$ (because $0^2 = 0$ and $1^2 = 1$), $E[X^2] = p_L$, and

$$
\mathrm{Var}(X) = E[X^2] - (E[X])^2 = p_L - p_L^2 = p_L(1-p_L).
$$

(The identity $\mathrm{Var}(X) = E[X^2] - (E[X])^2$ follows by expanding the square in the definition.)

**$n$ shots.** $K = X_1 + \dots + X_n$ with independent $X_i$, so $\mathrm{Var}(K) = n\,p_L(1-p_L)$, and
$\hat p = K/n$ has

$$
\mathrm{Var}(\hat p) = \frac{p_L(1-p_L)}{n}, \qquad
\mathrm{SE}(\hat p) = \sqrt{\frac{p_L(1-p_L)}{n}}. \tag{1.9}
$$

$\mathrm{SE}$ is the **standard error**: the typical size of the difference between $\hat p$ and $p_L$.
In practice we plug in $\hat p$ for the unknown $p_L$.

**The $1/\sqrt{k}$ rule.** Divide the standard error by the rate itself. With $p_L$ small,
$1 - p_L \approx 1$ and $n p_L \approx k$:

$$
\frac{\mathrm{SE}(\hat p)}{p_L} = \sqrt{\frac{1 - p_L}{n p_L}} \approx \frac{1}{\sqrt{k}}. \tag{1.10}
$$

So the **relative** precision depends on the number of *failures*, not on the number of shots.
100 failures give about 10% relative error, 1000 failures about 3%, 10,000 failures about 1%. This is
why the repository's plans say "enough shots for about 1000 failures" (e.g. `PLAN.md`, rule 6; E4.1's
plan; E10.3's shot table). It also explains why rare failures are expensive to measure: at a failure
rate of $10^{-6}$ you need about $10^9$ shots to see 1000 failures.

### D.7 Confidence intervals

A **95% confidence interval** is a range computed from the data by a recipe with this property: if you
repeated the whole simulation many times and computed the interval each time, about 95% of those
intervals would contain the true $p_L$. (This is the "frequentist" meaning. It is *not* "there is a 95%
probability that $p_L$ lies in this particular interval", a common misreading; see Section H.)

**The Wald interval (simple, and flawed).** Using the normal approximation (the binomial distribution
looks like a bell curve when $k$ and $n-k$ are both large; ESTABLISHED, central limit theorem) and
the fact that 95% of a normal distribution lies within 1.96 standard deviations of its mean:

$$
\hat p \pm 1.96\sqrt{\frac{\hat p(1-\hat p)}{n}}. \tag{1.11}
$$

It fails badly when failures are rare. If $k = 0$, then $\hat p = 0$, the standard error is 0, and the
interval is $[0, 0]$: it claims certainty that the failure rate is exactly zero after, say, ten shots.
That is absurd. The repository keeps `stats.wald_interval` only as a baseline, with the docstring "Do
not use it for reported results".

**The Wilson interval (used for every reported rate).** Instead of using the standard deviation at
$\hat p$, ask: *for which true values $p$ would the observed $\hat p$ be within 1.96 standard deviations,
using the standard deviation at $p$ itself?* That is, find all $p$ with

$$
(\hat p - p)^2 \le z^2\,\frac{p(1-p)}{n}, \qquad z = 1.96. \tag{1.12}
$$

The boundary values solve a quadratic equation in $p$ (derived in Section D.8 ⭑). The result is

$$
\boxed{\;\frac{\hat p + \dfrac{z^2}{2n} \;\pm\; z\sqrt{\dfrac{\hat p(1-\hat p)}{n} + \dfrac{z^2}{4n^2}}}{1 + \dfrac{z^2}{n}}\;} \tag{1.13}
$$

which is exactly what `stats.wilson_interval` computes. Two things to notice:

- With $k = 0$ it gives $[0,\ z^2/(n + z^2)]$, a sensible upper limit. For $n = 10$ that is
  $3.8415/13.8415 = 0.2775$: ten clean shots are consistent with a failure rate as high as 28%.
- For large $k$ it agrees with the Wald interval.

**Clopper–Pearson ("exact") interval.** Built directly from binomial tail probabilities (1.6) rather
than a normal approximation; slightly wider. The repository has it as
`stats.clopper_pearson_interval`. A handy special case: with $k = 0$ in $n$ shots, the 95% upper limit
is $1 - 0.025^{1/n} \approx 3.7/n$ (for $n = 1000$: 0.00368). The often-quoted "rule of three" ($3/n$)
is the one-sided version of the same idea.

**What intervals do not include.** All these intervals describe only *sampling* randomness. They say
nothing about whether the simulation code is correct or the noise model realistic. The repository's
report says this repeatedly ("Intervals are statistical only").

### D.8 ⭑ Derivation of the Wilson interval

Expand (1.12) as an equality and collect powers of $p$. Write $c = z^2/n$.

$$
\hat p^2 - 2\hat p\,p + p^2 = c\,p - c\,p^2
\;\;\Longrightarrow\;\;
(1 + c)\,p^2 - (2\hat p + c)\,p + \hat p^2 = 0 .
$$

By the quadratic formula,

$$
p = \frac{(2\hat p + c) \pm \sqrt{(2\hat p + c)^2 - 4(1+c)\hat p^2}}{2(1+c)} .
$$

Simplify the discriminant:

$$
(2\hat p + c)^2 - 4(1+c)\hat p^2 = 4\hat p^2 + 4\hat p c + c^2 - 4\hat p^2 - 4c\hat p^2
= 4c\,\hat p(1-\hat p) + c^2 = 4c\left[\hat p(1-\hat p) + \tfrac{c}{4}\right].
$$

Its square root is $2\sqrt{c}\sqrt{\hat p(1-\hat p) + c/4}$. Divide numerator and denominator by 2 and
substitute $c = z^2/n$, $\sqrt{c} = z/\sqrt n$:

$$
p = \frac{\hat p + \frac{z^2}{2n} \pm \frac{z}{\sqrt n}\sqrt{\hat p(1-\hat p) + \frac{z^2}{4n}}}{1 + \frac{z^2}{n}}
= \frac{\hat p + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}},
$$

which is (1.13). (DERIVED. The two roots are the interval's ends because the inequality (1.12) holds
between the roots of the quadratic, whose leading coefficient $1 + c$ is positive.)

### D.9 Pseudo-random numbers and seeds

A computer generates "random" numbers with a deterministic algorithm started from a **seed**. The
same seed gives the same sequence. That is a feature: a seeded simulation can be **reproduced**
exactly, which is how the repository's reproduction script checks that rerunning an experiment gives
identical counts (Phase 11). NumPy's modern interface is

```python
rng = np.random.default_rng(seed)       # a generator object
rng.random(size)                        # uniform numbers in [0, 1)
```

The repository derives one generator per data point from a list, e.g.
`numpy.random.default_rng([20261111, 4, a, j])` for arm `a`, point `j` of experiment E4.1
(`logs/experiment_log.md`), so that points are independent and individually reproducible.
Sinter (Phase 9) takes no seed, which is why the repository also sampled every Phase 9 fit point
with its own seeded pipeline (project explanation §3.2).

## E. Worked examples

### Example 1.1 (introductory): the binomial distribution for three bits

Three bits through a BSC with $p = 0.1$. Using (1.4):

| $w$ | $\binom{3}{w}$ | $p^w(1-p)^{3-w}$ | $P(W=w)$ |
|---|---|---|---|
| 0 | 1 | $0.9^3 = 0.729$ | 0.729 |
| 1 | 3 | $0.1 \times 0.81 = 0.081$ | 0.243 |
| 2 | 3 | $0.01 \times 0.9 = 0.009$ | 0.027 |
| 3 | 1 | $0.001$ | 0.001 |
| | | **sum** | **1.000** |

So $P(W \ge 2) = 0.027 + 0.001 = 0.028$. Remember this number: in Chapter 2 it is the failure probability
of the three-bit repetition code at $p = 0.1$. (DERIVED; checked against brute-force enumeration of all 8
patterns and against `stats.binomial_pmf` in `verification/verify_session1.py`.)

"At least one error" among 7 bits at $p = 0.01$: $1 - 0.99^7 = 0.0679$. Among 100 bits:
$1 - 0.99^{100} = 0.634$. The approximation $np$ gives 0.07 (good) and 1.00 (useless): the
approximation $1-(1-p)^n \approx np$ only holds while $np \ll 1$.

### Example 1.2 (project-related): reading a row of `results/phase1_classical_mc.csv`

One row of the saved Phase 1 results (experiment E1.1):

| code | p | shots | failures | wilson_low | wilson_high | formula |
|---|---|---|---|---|---|---|
| repetition n=3 | 0.01 | 3,355,705 | 964 | 0.0002697 | 0.0003060 | 0.000298 |

Step by step:

1. **Estimate.** $\hat p = 964 / 3{,}355{,}705 = 2.873\times10^{-4}$.
2. **Prediction.** The exact failure probability (Chapter 2) is $3p^2 - 2p^3 = 3\times10^{-4} -
   2\times10^{-6} = 2.98\times10^{-4}$. Expected failures: $3{,}355{,}705 \times 2.98\times10^{-4} = 1000.0$.
   (The shot number was chosen to expect exactly 1000 failures.)
3. **Standard error.** By (1.9), $\sqrt{2.98\times10^{-4}/3{,}355{,}705} = 9.42\times10^{-6}$, i.e. about
   3.2% of the rate, consistent with $1/\sqrt{1000} = 0.032$ from (1.10).
4. **How far off?** $\hat p$ is $(2.98 - 2.873)\times10^{-4} / 9.42\times10^{-6} \approx 1.1$ standard
   errors below the prediction. That is an ordinary fluctuation.
5. **Interval.** The Wilson interval $[2.697, 3.060]\times10^{-4}$ contains the prediction $2.98\times10^{-4}$.

Conclusion: this point agrees with theory. (The repository's actual pass rule is a stricter exact test
with a correction for testing many points at once; Chapter 10 and Chapter 21 explain it.)

### Example 1.3 (project-related): zero failures is not a zero rate

Phase 9 sampled $10^7$ shots of the distance-11 surface code at $p = 0.001$ and saw 3 failures
(`results/phase9_threshold.csv`, Sinter, Z basis). What can we say?

- $\hat p = 3\times10^{-7}$.
- With $k = 3$, the relative error from (1.10) is about $1/\sqrt 3 \approx 58\%$, so this rate is known
  only roughly.
- The Wilson interval (try it: `stats.wilson_interval(3, 10_000_000)`) is wide on a relative scale, which
  is why that point has a long error bar in `figures/phase9_threshold.png`.

Had there been 0 failures, the 95% Clopper–Pearson upper limit would have been
$1 - 0.025^{1/10^7} \approx 3.7\times10^{-7}$: still not zero.

### Example 1.4 (computational): a seeded Monte Carlo simulation

Estimate $P(W \ge 2)$ for $n = 3$ bits at $p = 0.1$ by simulation and compare with the exact 0.028.

```python
import numpy as np
from qec import stats

rng = np.random.default_rng(2026)          # seed: same numbers every run
shots, p = 100_000, 0.1
flips = (rng.random((shots, 3)) < p).astype(np.uint8)   # 1 = flipped, one row per shot
failures = int((flips.sum(axis=1) >= 2).sum())          # shots with 2 or more flips
low, high = stats.wilson_interval(failures, shots)
print(failures, failures / shots, (low, high), 3 * p**2 - 2 * p**3)
```

Output (run on 2026-11-25 in the project's `.venv`, SIMULATED):

```
2834 0.02834 (0.02733..., 0.02939...) 0.028
```

The estimate 0.02834 is 0.34/(standard error $\sqrt{0.028 \times 0.972/10^5} = 0.00052$) ≈ 0.65
standard errors above 0.028, and the interval contains the exact value. The line
`(rng.random((shots, 3)) < p)` is the same trick as `classical.sample_bit_flips`: a uniform random number
in $[0,1)$ is below $p$ with probability exactly $p$.

## F. Visual explanation: how intervals shrink

How the 95% Wilson interval of a rate near $10^{-3}$ narrows as the number of failures grows (values
from `stats.wilson_interval`, computed in `verification/verify_session1.py` for the last row):

| Failures $k$ | Shots $n$ | $\hat p$ | Wilson 95% interval | Relative half-width |
|---|---|---|---|---|
| 12 | 1,000 | 0.012 | [0.00688, 0.02086] | about ±58% |
| 1000 | 1,000,000 | 0.001 | [0.000940, 0.001064] | about ±6% |

The relative width depends on $k$: going from 12 to 1000 failures (×83) shrinks it by about
$\sqrt{83} \approx 9$, as (1.10) predicts.

## G. Connection to the repository

| Concept | File and name | What to look at |
|---|---|---|
| Binomial pmf, cdf, tail | `src/qec/stats.py`: `binomial_pmf`, `binomial_cdf`, `binomial_tail` | Their docstrings; Phase 3 made the tails accurate for tiny probabilities (`project-state.md` §9) |
| Wald, Wilson, Clopper–Pearson | `src/qec/stats.py`: `wald_interval`, `wilson_interval`, `clopper_pearson_interval` | Compare the code of `wilson_interval` with formula (1.13) line by line |
| Sampling bit flips | `src/qec/classical.py`: `sample_bit_flips` | One line: `(rng.random((shots, n)) < p).astype(np.uint8)` |
| Counting failures in batches | `src/qec/classical.py`: `count_block_errors` | Why batches: memory (a `(shots, n)` array of $10^8$ rows would not fit) |
| Tests of the intervals | `tests/test_stats.py` | e.g. tests at $k = 0$ and against hand-computed cases |
| Phase 0 study note | `docs/study/phase0.md`, "Worked example B: zero failures in ten shots" | A second explanation of Example 1.3's idea |

A short annotated excerpt of `stats.wilson_interval` (from `src/qec/stats.py`):

```python
z = z_score(confidence)                 # 1.95996... for 95%
p_hat = k / n
denominator = 1 + z**2 / n              # the (1 + z^2/n) of (1.13)
centre = (p_hat + z**2 / (2 * n)) / denominator
half_width = (z / denominator) * math.sqrt(p_hat * (1 - p_hat) / n + z**2 / (4 * n**2))
# At k = 0 and k = n the formula gives exactly 0 and 1; avoid rounding noise there.
low = 0.0 if k == 0 else max(0.0, centre - half_width)
high = 1.0 if k == n else min(1.0, centre + half_width)
```

**Algorithmic purpose:** turn a count into an interval in constant time. **Scientific purpose:** every
logical error rate the project reports carries this interval (`PLAN.md`, rule 5).

## H. Common misconceptions

1. **"The simulated rate is the true rate."** It is an estimate with an error. Two runs with different
   seeds give different numbers (see Phase 9's two samplers, which differ point by point but agree
   statistically).
2. **"A 95% interval contains the true value with 95% probability."** Strictly, the 95% refers to the
   recipe over many repetitions, not to one computed interval. For practical reading, "values outside
   the interval are hard to reconcile with the data" is a safe paraphrase.
3. **"Zero failures means the error rate is zero."** Example 1.3: it means the rate is probably below
   about $3/n$.
4. **"Ten times more shots gives ten times better precision."** Precision improves like $\sqrt{n}$:
   ten times more shots gives about 3.2 times smaller error bars.
5. **"Errors on different bits are independent, so the model is realistic."** Independence is an
   assumption made for tractability; real devices can have correlated errors. The repository's
   conclusions hold within its model.
6. **"Intervals cover all uncertainty."** They cover sampling noise only, not bugs, not modelling
   choices, not fit-window choices.
7. **"$1 - (1-p)^n \approx np$ always."** Only when $np \ll 1$ (Example 1.1).

## I. Exercises

Solutions: [solutions/ch01_solutions.md](solutions/ch01_solutions.md). Try each exercise before
looking. Hints are at the end of this section.

### Beginner (conceptual)

**1.1** In your own words, what does "the errors on different bits are independent" mean? Give one
physical situation where it would be false.

**1.2** Why does the probability of a specific error pattern depend only on its weight, under the
BSC?

**1.3** A friend says: "I simulated 1000 shots and saw no failures, so my code never fails." Write two
sentences correcting them, with a number.

**1.4** Explain, without formulas, why the number of *failures* (rather than shots) controls the
relative precision of a rate estimate.

### Mathematical and computational

**1.5** For $n = 5$ bits and $p = 0.1$, compute $P(W = w)$ for $w = 0, \dots, 5$ and $P(W \ge 3)$.
Check that the probabilities add to 1.

**1.6** Show that for small $p$, $P(W \ge 2) \approx \binom{n}{2}p^2$ for $n$ bits. For $n = 7$ and
$p = 0.01$, compare the approximation with the exact value $1 - (1-p)^7 - 7p(1-p)^6$.

**1.7** A circuit has 50 independent operations, each failing with probability 0.002. Compute the
probability that at least one fails, exactly and with the approximation $np$.

**1.8** You want to measure a failure rate near $10^{-4}$ with a relative standard error of 5%. About how
many failures and how many shots do you need?

**1.9** Compute the 95% Wilson interval by hand for $k = 2$, $n = 100$, then check it with
`stats.wilson_interval(2, 100)`. Compare with the Wald interval.

**1.10** Prove that $\mathrm{Var}(X) = E[X^2] - (E[X])^2$ starting from $\mathrm{Var}(X) = E[(X-\mu)^2]$
with $\mu = E[X]$. (You may use $E[aX + b] = aE[X] + b$ and $E[X + Y] = E[X] + E[Y]$.)

### Project-related

**1.11** Open `results/phase9_threshold.csv`. For the Sinter rows with `basis` = `z` and `p` = 0.001,
list the failure counts for each distance. Which of these rates have relative standard error above 20%?

**1.12** The E10.3 plan (`docs/experiment_plan.md`, Part B) marks some points "not run" because "1000
failures would need more than $10^8$ shots". Using the Phase 9 rate for $d = 9$ at $p = 0.001$ (24 failures
in $10^7$ shots), estimate how many shots 1000 failures would need and check the plan's reasoning.

### Substantial independent exercise

**1.13** *Your own interval checker.* Without looking at `src/qec/stats.py`:

1. Write a function `wilson(k, n, z=1.96)` from formula (1.13).
2. Write a simulation that, for a fixed true $p = 0.003$ and $n = 2000$ shots, repeats the following
   10,000 times: draw $k \sim \mathrm{Binomial}(n, p)$ with `rng.binomial(n, p)`, compute the Wilson
   interval and the Wald interval, and record whether each contains $p$.
3. Report the fraction of intervals containing $p$ for both recipes (the *coverage*). Which is closer
   to 95%? Repeat for $n = 200$.
4. Compare your `wilson` with `stats.wilson_interval` on 20 random $(k, n)$ pairs.

Acceptance criteria: your function agrees with the repository to 9 significant digits; your coverage
numbers are reported with the seed you used; you can explain why Wald does badly at $n = 200$. This is a
miniature of the repository's own calibration experiment E3.2 (Chapter 21).

### Hints

- 1.5: use the table method of Example 1.1; $P(W\ge3)$ needs three terms.
- 1.6: write out the $w = 2$ term of (1.6) and argue that the $w = 3$ term is smaller by a factor of about
  $p$.
- 1.8: use (1.10) to find $k$ first; then $n \approx k / p$.
- 1.9: with $\hat p = 0.02$, $z^2 = 3.8415$, compute the centre and half-width separately.
- 1.10: expand $(X - \mu)^2 = X^2 - 2\mu X + \mu^2$ and take expectations term by term.
- 1.13: for the Wald interval at small $n$, think about what happens when $k = 0$ or $k = 1$.

## J. Chapter summary

**Main ideas.**
- Noise is modelled as random, usually independent, events; independence means probabilities multiply.
- The number of errors among $n$ independent bits is binomial; a decoder that fails at $t$ errors fails
  with probability $\approx \binom{n}{t}p^t$ for small $p$ (slope $t$ on a log-log plot).
- Simulation estimates a failure probability as $k/n$; its relative precision is about $1/\sqrt{k}$.
- Report rates with Wilson intervals; Wald fails when failures are rare; intervals cover sampling noise
  only.
- Seeds make simulations reproducible.

**Formulas.**

| Formula | Meaning |
|---|---|
| $P(W=w) = \binom{n}{w}p^w(1-p)^{n-w}$ | Binomial distribution (1.4) |
| $P(W\ge1) = 1-(1-p)^n$ | At least one error (1.5) |
| $P(W\ge t)\approx\binom{n}{t}p^t$ | Small-$p$ tail (1.7) |
| $\mathrm{SE}(\hat p) = \sqrt{p(1-p)/n}$ | Standard error (1.9) |
| relative error $\approx 1/\sqrt{k}$ | (1.10) |
| Wilson interval | (1.13) |

**Connections.** Chapter 2 applies (1.6) to the repetition code. Chapter 10 uses Sections D.5–D.7 to read
experiment E4.1. Chapter 21 adds hypothesis tests, multiple comparisons and exact bounds.

**Readiness checklist.** Can you…
- [ ] derive (1.4) by counting patterns?
- [ ] compute $1 - (1-p)^n$ and say when $np$ is a good approximation?
- [ ] explain why 1000 failures give about 3% relative precision?
- [ ] compute a Wilson interval by hand for small numbers?
- [ ] write a seeded Monte Carlo loop in NumPy?

## K. References

- **Binomial distribution, variance of sums, central limit theorem, confidence intervals:** any
  introductory probability and statistics textbook (ESTABLISHED). A standard choice is S. Ross, *A First
  Course in Probability* (Pearson; many editions). Edition details UNVERIFIED.
- **Wilson interval:** E. B. Wilson (1927), *Journal of the American Statistical Association*.
  **Clopper–Pearson:** C. J. Clopper and E. S. Pearson (1934), *Biometrika*. **Comparison of binomial
  intervals:** L. D. Brown, T. T. Cai and A. DasGupta (2001), *Statistical Science*. All three references
  are recalled from memory and are **UNVERIFIED** (the repository marks them the same way, `REPORT.md`
  §8); volume and page numbers deliberately omitted.
- **NumPy random generators:** NumPy documentation for `numpy.random.default_rng` (official
  documentation; check the version you use).
- **Repository:** `docs/study/phase0.md` (Part B), `src/qec/stats.py`, `tests/test_stats.py`.

---

### Verification record for this chapter

| Item | How checked | Result |
|---|---|---|
| Table in Example 1.1 | Brute-force enumeration of 8 patterns and `stats.binomial_pmf` | PASS (`verify_session1.py`) |
| $1-0.99^7$, $1-0.99^{100}$, $0.97^{100}$ | Computed | 0.067935, 0.633968, 0.0476 |
| Example 1.2 numbers | CSV row read by script; formula recomputed | PASS |
| Example 1.3 counts | Read from `results/phase9_threshold.csv` | 3 failures in $10^7$ (d = 11) |
| Example 1.4 output | Run on 2026-11-25 | 2834 failures; interval contains 0.028 |
| Wilson formula (1.13) | Own implementation vs `stats.wilson_interval` at 3 points | PASS |
| Clopper–Pearson $k=0$, $n=1000$ | `stats.clopper_pearson_interval` vs $1-0.025^{1/n}$ | 0.00368208, PASS |
| Wilson derivation D.8 | Algebra checked by hand, and the final form matches the repository's code | DERIVED |
| Exercise solutions | Computed in `verification/verify_ch01_ch02_solutions.py` | see that file's output |
