# Solutions to Chapter 22 exercises

*Back to [the chapter](../ch22_thresholds.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch22.py` unless marked "by hand". Try each exercise before reading its solution.*

**22.1** (by hand)
- *Break-even:* the noise below which one particular code beats an unprotected qubit.
- *A crossing:* the noise at which two particular finite codes fail equally often.
- *A threshold:* the noise below which growing the code without limit makes the failure rate go to zero. It is the limit of the crossings, if they converge, and depends on code family,
  decoder and noise model.

**22.2** At small $p$ the larger code fails less often, because it needs more faults: (22.1). At large $p$ both approach ½, and the larger code, with more faults per shot, gets there first.
The difference of two continuous curves that changes sign must be zero somewhere (intermediate value theorem). It could cross more than once; the estimator returns "no estimate" then.

**22.3** Per shot: "an experiment stores a bit for $d$ rounds and reads it out. Which code fails such an experiment less often?" Per round: "which code keeps a bit better for a fixed
time, measured in rounds?", e.g. as a building block of a longer computation. The first charges the larger code for its longer run; the second does not.

**22.4** $q_k = q_{k-1}(1-e) + (1-q_{k-1})e$ (the bit is wrong after round $k$ if it was wrong and not flipped, or right and flipped). Then
$1 - 2q_k = 1 - 2q_{k-1} - 2e + 4eq_{k-1} = (1-2e)(1-2q_{k-1})$. With $q_0 = 0$: $1 - 2q_d = (1-2e)^d$, which is (22.3). Inverting:
$e = \frac12(1 - (1-2s)^{1/d})$. For $s = 0.2$, $d = 7$: $0.6^{1/7} = 0.92963$, $e = 0.0352$ (verified). (My first hand answer, 0.0345, was wrong.)

**22.5** $d\,x^{(d+1)/2} = (d+2)\,x^{(d+3)/2}$. Divide by $d\,x^{(d+1)/2}$: $1 = \frac{d+2}{d}x$, so $x = d/(d+2)$. For (11, 13): $11/13 = 0.846$ (verified). The per-shot
crossings approach $p_{th}$ like $1 - 2/d$: slowly.

**22.6** $\sqrt{0.0062 \times 0.9938/10^6} = 7.85\times10^{-5}$ (verified). The Wilson half-width is $1.54\times10^{-4} = 1.96 \times 7.85\times10^{-5}$ (verified): with 6,200 failures the
bootstrap spread of one rate and the normal-approximation interval agree.

**22.7** ⭑ $(1-2e)^d = 1 - 2de + 2d(d-1)e^2 + O(e^3)$, so $s = \frac12\big(2de - 2d(d-1)e^2\big) + O(e^3) = de - d(d-1)e^2 + O(e^3)$. For $d = 3$, $e = 0.0292$: approximation 0.082484, exact
0.082584 (verified); the difference is the next term, $+4\binom d3 e^3$, here $4e^3 = 1.0\times10^{-4}$ (by hand).

**22.8** The fit is of $y = \log P$. Its error is $\sigma_y \approx \sigma/P$, because $\mathrm d\log P = \mathrm dP/P$. Weighted least squares divides each residual by its error, i.e.
multiplies by $1/\sigma_y = P/\sigma$. NumPy's `w` multiplies the residuals (not their squares), so `w = rate / sigma` is right. Using $1/\sigma$ would give rare-failure points (small
$P$, small $\sigma$) far too much weight in log space.

**22.9** $X$ basis, Sinter, $10^7$ shots at 0.001 and 0.002 (computed, not predicted):

| $d$ | Slope | ± | $(d+1)/2$ |
|---|---|---|---|
| 3 | 1.97 | 0.02 | 2 |
| 5 | 2.99 | 0.04 | 3 |
| 7 | 4.28 | 0.11 | 4 |
| 9 | 5.72 | 0.36 | 5 |
| 11 | 5.26 | 0.60 | 6 |

$d = 3$ and 5 follow (22.1) closely. $d = 7$ is 2.5 standard errors above 4. The slope is local, and above the leading order the next terms ($p^{t+1}$, with large counts) push it up.
Sampling noise alone is not a likely explanation. $d = 9$ and 11 rest on 16 and 6 failures at $p = 0.001$ and are within 2 standard errors. "(d+1)/2" is a statement about the limit
$p \to 0$, not about the slope between 0.001 and 0.002 (DERIVED reading; the excess at $d = 7$ is an observation).

**22.10** Per-round rates `per_round_rate(k / n, 5)` and `per_round_rate(k / n, 7)` with errors from `per_round_sigma`, window `[0.0094, 0.013]` from the JSON,
`pair_crossing(...)` → 0.01071, as in E9.3's table (verified, and equal to the JSON for all 32 pairs).

**22.11** Per round, pair (9, 11): the pilot's rough crossings are 0.009983 ($Z$) and 0.009274 ($X$), mean 0.009628. Then $0.85\times0.009628 = 0.008184$, rounded down to a multiple of
0.0002: 0.0080; $1.15\times0.009628 = 0.011072$, rounded up: 0.0112. Window 0.0080–0.0112 (verified).

**22.12** No model solution (decision L12); the acceptance criteria are in the question. Guidance: a straight-line fit of $\log(P_{d+2}/P_d)$ against $\log p$ is a natural alternative. Its
bias on the exact code-capacity curves tells you how much curvature matters. Write the coverage rule (as in E9.4: an exact binomial p-value against 95%) before your synthetic run.
