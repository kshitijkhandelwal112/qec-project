# Solutions to Chapter 1 exercises

*Try each exercise before reading its solution. Numerical answers were computed by
`verification/verify_ch01_ch02_solutions.py` (run 2026-11-25; all checks passed).*

---

**1.1** Independence means: knowing whether one bit flipped does not change the probability that
another bit flipped; formally $P(\text{both}) = P(\text{first})\,P(\text{second})$. It is false when one
physical cause disturbs several bits at once: a burst of radio interference corrupting consecutive bits,
a cosmic-ray impact disturbing a region of a chip, or (for qubits) a faulty two-qubit gate that damages
both qubits it acts on. That last case is built into the repository's circuit-level noise model as
two-qubit depolarizing noise (`docs/noise_models.md`).

**1.2** By the product rule each flipped bit contributes a factor $p$ and each unflipped bit a factor
$1-p$, and the BSC treats every position the same way (same $p$ everywhere, and 0→1 as likely as 1→0).
So only *how many* bits flipped matters, not *which*.

**1.3** "Zero failures in 1000 shots does not mean the failure rate is zero; it means the rate is
probably below about $3/1000$. The 95% Wilson upper limit is $z^2/(n+z^2) = 3.84/1003.84 \approx 0.0038$,
so a code that fails once every 300 runs would quite often show no failure in 1000 runs."

**1.4** Each failure is a rare event, and the count of rare events fluctuates by about its own square
root. Estimating a rate means estimating that count; whether you needed $10^4$ or $10^8$ shots to collect
100 failures, the count 100 is uncertain by about 10, i.e. 10%. The non-failing shots carry almost no
information about a small rate.

**1.5** $P(W=w)$ for $w = 0..5$: 0.59049, 0.32805, 0.0729, 0.0081, 0.00045, 0.00001 (sum 1).
$P(W\ge3) = 0.0081 + 0.00045 + 0.00001 = 0.00856$. (This is the 5-bit repetition code's failure
probability at $p = 0.1$, Chapter 2.)

**1.6** $P(W\ge2) = \binom n2 p^2(1-p)^{n-2} + \binom n3 p^3(1-p)^{n-3} + \dots$. The ratio of the $w=3$
term to the $w=2$ term is $\frac{\binom n3}{\binom n2}\cdot\frac{p}{1-p} = \frac{n-2}{3}\cdot\frac{p}{1-p}$,
small when $np \ll 1$, and later terms are smaller still; also $(1-p)^{n-2} \approx 1$. So
$P(W\ge2)\approx\binom n2 p^2$. For $n = 7$, $p = 0.01$: approximation $21\times10^{-4} = 0.0021$; exact
$1 - 0.99^7 - 0.07\times0.99^6 = 0.00203104$. The approximation is 3.4% too high (it ignores the
$(1-p)^5$ factor and higher terms).

**1.7** Exact: $1 - 0.998^{50} = 0.095253$. Approximation: $50 \times 0.002 = 0.1$. Here $np = 0.1$ is
small enough that the approximation is within 5%.

**1.8** Relative error $1/\sqrt k = 0.05$ gives $k = 400$ failures. At a rate of $10^{-4}$:
$n \approx 400/10^{-4} = 4\times10^6$ shots.

**1.9** $\hat p = 0.02$, $z = 1.96$, $z^2 = 3.8415$, $z^2/n = 0.038415$.
Centre $= (0.02 + 0.019207)/1.038415 = 0.03776$.
Half-width $= (1.96/1.038415)\sqrt{0.02\times0.98/100 + 3.8415/40000} = 1.8875\times\sqrt{0.000196 + 0.0000960}
= 1.8875\times0.017088 = 0.03225$.
Wilson interval: $[0.00550, 0.07001]$ (matches `stats.wilson_interval(2, 100)`).
Wald: $0.02 \pm 1.96\sqrt{0.000196} = 0.02 \pm 0.02744$, clipped to $[0, 0.04744]$.
Wilson is shifted upwards (its centre 0.0378 is above $\hat p$) and does not hit zero, which is right:
with only 2 failures, rates well above 2% are plausible.

**1.10** With $\mu = E[X]$: $E[(X-\mu)^2] = E[X^2 - 2\mu X + \mu^2] = E[X^2] - 2\mu E[X] + \mu^2 =
E[X^2] - 2\mu^2 + \mu^2 = E[X^2] - \mu^2$. (Uses linearity of expectation and that $\mu$ is a constant.)

**1.11** Sinter, Z basis, $p = 0.001$, $10^7$ shots each:

| $d$ | Failures | Relative SE $\approx 1/\sqrt k$ |
|---|---|---|
| 3 | 7730 | 1.1% |
| 5 | 1322 | 2.8% |
| 7 | 170 | 7.7% |
| 9 | 24 | 20.4% |
| 11 | 3 | 58% |

Above 20%: $d = 9$ (just) and $d = 11$. These points are used to show the small-$p$ fan of curves; the
crossing estimates of Phase 9 come from the fit window around $p \approx 0.005$–$0.0136$, where every
point has tens of thousands of failures.

**1.12** Rate $24/10^7 = 2.4\times10^{-6}$; 1000 failures need about $1000/2.4\times10^{-6} = 4.2\times10^8$
shots, more than $10^8$. So "not run" for $d = 9$ at $p = 0.001$ is consistent with the plan's rule (and
$d = 11$ is rarer still).

**1.13** (Reference run by Claude, seed 13, 10,000 repetitions each; your numbers will differ slightly.)

| $n$ | Wilson coverage | Wald coverage | $P(k = 0) = (1-p)^n$ |
|---|---|---|---|
| 2000 | 0.9416 | 0.9345 | 0.0025 |
| 200 | 0.9760 | 0.4438 | 0.548 |

At $n = 200$ and $p = 0.003$ the expected number of failures is 0.6, so $k = 0$ happens 55% of the time,
and then Wald's interval is $[0, 0]$, which never contains $p$. That alone caps Wald's coverage near 45%.
Wilson stays near (here above) 95%. With $n = 2000$ both are close to 95%. Coverage that differs from 95%
by a few tenths of a percent is expected: the binomial is discrete, so no interval recipe has exactly 95%
coverage at every $p$. The repository's experiment E3.2 is a much larger version of this calibration.
