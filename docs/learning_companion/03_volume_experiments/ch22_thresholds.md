# Chapter 22. Thresholds: Theory, Finite-Size Crossings, Per Shot vs Per Round, Fits and the Bootstrap

*Volume III, Chapter 22. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 6–8 hours.
Target levels: L2 (derive the per-shot/per-round conversion and the crossing estimators; recompute them from the raw counts) and L4 (judge what a
finite-size crossing can and cannot say about a threshold).*

*Section numbering.* The syllabus outline numbers this chapter's topics 22.1–22.8; here they are D.1–D.8 in the same order. The chapter teaches the
*methods* of Phase 9. Chapter 23 then reads the Phase 9 result itself critically. It leans on Chapter 2 §D.4 (Vol. I) (break-even is not a threshold),
Chapter 18 §D.5 (the exact crossing of two code-capacity curves), Chapter 20 §D.2 (the noise convention) and Chapter 21 §D.1–D.3 (binomial counts and tests).

---

## A. Learning objectives

After this chapter you should be able to:

1. **State** the threshold theorem informally, and explain why a threshold is a statement about distances going to infinity.
2. **Derive** why the logical-error curves of different distances fan out at small $p$, and read the exponent $(d+1)/2$ off the repository's counts.
3. **Explain** why finite-size curves cross, why the crossings drift with $d$, and why the drift goes in opposite directions for two metrics.
4. **Derive** the conversion $s = \frac12(1-(1-2e)^d)$ between a failure rate per shot and per round, and say what it assumes.
5. **Reproduce** the pair-crossing estimator and the scaling fit from the raw counts, and interpret a $\chi^2$ per degree of freedom.
6. **Explain** the parametric bootstrap used in Phase 9, what its interval covers, and how E9.4 tested its calibration.
7. **Explain** why the fit windows came from a separate pilot, by a rule written before the pilot ran.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Break-even vs threshold | Chapter 2 §D.4 (Vol. I) | D.1 |
| Exact code-capacity curves and one crossing (0.0925) | Chapter 18 §D.5 | D.1, D.5 |
| Leading order: $P_L \propto p^{(d+1)/2}$ from the smallest failing fault sets | Chapter 18 §D.5; Chapter 21 §D.8 | D.2 |
| The memory circuit with $r = d$ rounds; circuit-level noise, one $p$ | Chapter 17 §D.1; Chapter 20 §D.1–D.2 | D.2–D.4 |
| Binomial counts, standard errors, exact tests | Chapter 21 §D.1–D.3 | D.5–D.7 |
| Weighted least squares (as "fit a curve through points with error bars") | Chapter 1 §D.6 (Vol. I) (standard errors); new here | D.5, D.6 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch22.py` from `results/phase9_threshold.csv`, `results/phase9_pilot.csv`
and `results/phase9_bootstrap_calibration.csv`, with the repository's functions and, where possible, an independent implementation.

## C. Motivation and intuition

A larger code has more qubits and more operations, so in every shot more things go wrong. It also needs more things to go wrong before it fails, about
$d/2$ faults. At small noise the second effect wins: the larger code is better. At large noise the first wins: the larger code is worse. The noise level
where this turns over, for codes growing without limit, is the **threshold**.

That sentence sounds like something you could read off a plot: draw the curves for $d = 3, 5, 7, \ldots$ and see where they cross. Phase 9 did exactly that,
with 1.284 billion shots, and still did not report a threshold. This chapter explains why. You can measure where curves of *finite* size cross. Whether
that is the threshold depends on whether the crossings have stopped moving, and on which of two reasonable definitions of "failure rate" you use.

## D. Formal theory

### D.1 The threshold theorem, informally

**Statement** (ESTABLISHED as a family of results; historical references in §K, partly checked). For a family of codes with growing distance, a decoder, and a noise
model with independent faults of strength $p$, there is a $p_{th} > 0$ with:
$$
p < p_{th}\ \Rightarrow\ P_L(d, p) \to 0 \text{ as } d \to \infty, \qquad p > p_{th}\ \Rightarrow\ P_L(d, p) \not\to 0 .
$$
The value of $p_{th}$ depends on **all three**: code family, decoder and noise model (including its conventions, Chapter 20 §D.2). So there is no single "threshold
of the surface code".

**Three things it is not.**
- *Not break-even.* Break-even compares one code with an unprotected qubit (Chapter 2 §D.4 (Vol. I)).
- *Not a crossing of two curves.* The exact code-capacity curves of $d = 3$ and $d = 5$ with the lookup decoder cross at $p = 0.0925$ (Chapter 18 §D.5; recomputed). That is a
  property of those two sizes. The $d = 5$ and $d = 7$ curves need not cross there.
- *Not a hardware number.* It is a property of a mathematical model.

### D.2 Why the curves fan out: $P_L \sim p^{(d+1)/2}$

A distance-$d$ code with a good decoder corrects every pattern of up to $(d-1)/2$ faults. The smallest failing fault sets therefore have $t = (d+1)/2$ faults, and at
small $p$

$$
P_L(d, p) \approx N_t\, p^{t},\qquad t = \tfrac{d+1}{2}, \tag{22.1}
$$

where $N_t$ counts the failing sets of size $t$, weighted by their relative probabilities (Chapter 18 §D.5 for code capacity, Chapter 21 §D.8 for circuit noise at $d = 3$:
3,483 failing pairs). (DERIVED as a leading-order statement. It needs $p$ small enough that sets of size $t$ dominate. $N_t$ grows quickly with $d$.)

**Reading the exponent off the data.** Take two values of $p$ and compute the local slope $\log(k_2/k_1)/\log(p_2/p_1)$. E9.3's Sinter sample, $Z$ basis, $10^7$ shots at $p = 0.001$ and
0.002 (computed):

| $d$ | Failures at 0.001 | at 0.002 | Local slope | $(d+1)/2$ |
|---|---|---|---|---|
| 3 | 7,730 | 30,124 | 1.96 ± 0.02 | 2 |
| 5 | 1,322 | 10,234 | 2.95 ± 0.04 | 3 |
| 7 | 170 | 2,781 | 4.03 ± 0.11 | 4 |
| 9 | 24 | 704 | 4.87 ± 0.30 | 5 |
| 11 | 3 | 187 | 5.96 ± 0.84 | 6 |

(The ± is the standard error of the slope from the two counts.) The exponent rises by one for each step of two in $d$, as (22.1) says. At $p = 0.001$ each step in distance divides the
failures by 5.8, 7.8, 7.1 and 8.0; at $p = 0.004$ only by 1.50, 1.76, 1.86 and 1.95 (both verified). Far below the crossings the code does what it should. Close to them, the gain per
step shrinks, and above them it reverses.

### D.3 Why finite-size curves cross, and why the crossings drift

**Why they cross.** At small $p$, (22.1) says the larger code is lower. At large $p$ both rates approach ½. The larger code has more faults per shot, so it gets there sooner:
higher. Two continuous curves that change order must cross somewhere.

**Why the crossing is not $p_{th}$.** Nothing forces the crossing of $d$ and $d+2$ to sit at the same $p$ as that of $d+2$ and $d+4$. Corrections to (22.1), the boundary of the code
and the first and last rounds all depend on $d$. The crossings drift, and only their limit as $d \to \infty$, if it exists, is the threshold.

**A toy model of the drift (DERIVED; the model is the assumption).** Suppose the rate **per round** were exactly $A\,x^{(d+1)/2}$ with $x = p/p_{th}$. Then all per-round curves meet at
$x = 1$. The rate **per shot** of $d$ rounds is about $d$ times larger (D.4). Two neighbouring per-shot curves cross where

$$
d\,x^{(d+1)/2} = (d+2)\,x^{(d+3)/2}\quad\Longleftrightarrow\quad x = \frac{d}{d+2}. \tag{22.2}
$$

That is 0.600, 0.714, 0.778, 0.818 of $p_{th}$ for the pairs (3,5) to (9,11). Per-shot crossings must lie **below** the per-round ones and approach them only slowly.

**The data (SIMULATED, E9.3; Sinter, $Z$ basis).**
- Per shot the crossings rise: 0.00624, 0.00740, 0.00759, 0.00777.
- Per round they fall: 0.01228, 0.01168, 0.01089, 0.01029.
- Their ratio rises, 0.51, 0.63, 0.70, 0.76: the direction (22.2) predicts, but below its values (computed, not predicted).

The toy model explains why the two metrics drift in opposite directions, at least for the per-shot one. It does not explain the size of the numbers, or why the per-round crossings fall.

### D.4 Per shot and per round

A shot of the memory experiment runs $r = d$ rounds. Suppose each round, independently, flips the stored logical bit with probability $e$. The shot fails if an **odd** number of
rounds flipped it.

**Derivation (DERIVED).** Let $q_k$ be the probability that the bit is wrong after $k$ rounds. Then $q_k = q_{k-1}(1-e) + (1-q_{k-1})e$, so $1 - 2q_k = (1-2e)(1-2q_{k-1})$, and with
$q_0 = 0$:

$$
s = q_d = \tfrac12\big(1 - (1-2e)^d\big), \qquad e = \tfrac12\big(1 - (1-2s)^{1/d}\big). \tag{22.3}
$$

For small $e$: $s \approx de - d(d-1)e^2$. (22.3) equals the enumeration of all $2^d$ outcomes for $d = 1, \ldots, 5$ and `threshold.per_shot_rate` (verified). The
repository uses `threshold.per_round_rate` for the inverse and `threshold.per_round_sigma` for its standard error. The error is propagated by the slope
$\mathrm{d}e/\mathrm{d}s = (1-2s)^{1/d - 1}/d$, e.g. 0.2545 at $d = 5$, $s = 0.13$.

**Example** (`docs/study/phase9.md`, re-derived from the CSV). At $p = 0.0122$, $Z$ basis, $10^6$ shots: $d = 3$ fails 82,563 times, $d = 5$ 129,969 times. Per shot, $d = 5$ looks much
worse (13.0% against 8.3%). Per round both are 2.92% (0.029192 and 0.029214). So 0.0122 is about where the *per-round* curves of 3 and 5 cross (fit: 0.01228), while their *per-shot*
curves crossed near 0.0062.

**Which is right?** Both answer legitimate but different questions:
- *per shot:* "which experiment of $d$ rounds fails less often?";
- *per round:* "which code keeps a bit better for one round?".

(22.3) treats every round alike and independently, but the first and last rounds of a memory experiment are different (Chapter 17 §D.3). So $e$ is a **convention**, not a
measurement, more so at small $d$ (`threshold.per_round_rate` says so in its docstring).

### D.5 The pair-crossing estimator

**Method** (`threshold.pair_crossing`):
1. For each of two neighbouring distances, take the points inside a fixed window.
2. Fit $\log P_L$ as a quadratic in $\log p$ by **weighted** least squares, with weight $1/\sigma_{\log P}^2 = (P/\sigma)^2$.
3. Report the $p$ inside the window where the two fitted curves are equal, or "no estimate" (`nan`) unless there is exactly one such $p$.

**Why a quadratic in log-log?** By (22.1) a pure power law is a straight line in log-log. Near a crossing the curves bend, and a quadratic is the simplest local model. It has no
physics in it: it is a smooth interpolation over a window about ±15% wide.

**Checks** (verified):
- On the exact code-capacity curves, a fit over 11 points in $[0.07, 0.12]$ finds 0.0925 to within $5\times10^{-4}$ (the repository's test).
- From the raw CSV, `pair_crossing` gives the stored 0.0062425 for $Z$, Sinter, per shot, pair (3,5), using 11 points per distance.
- My own implementation (normal equations and a polynomial root) gives the same crossing to $10^{-8}$.
- **All 32 pair crossings of E9.3** (2 samplers × 2 bases × 2 metrics × 4 pairs) recomputed from the CSV equal the JSON values to $10^{-12}$.

### D.6 Scaling fits and $\chi^2$

**The form** (`threshold.scaling_fit`; attributed in the repository to Wang, Harrington and Preskill (2002); the form is **UNVERIFIED**, open question A3):

$$
P_L = a + b x + c x^2,\qquad x = (p - p_{th})\,d^{1/\nu}. \tag{22.4}
$$

At $p = p_{th}$ every distance gives $P_L = a$, so (22.4) assumes that **all curves meet in one point**. The factor $d^{1/\nu}$ stretches the $p$ axis so that the curves collapse onto
one parabola. It is fitted to all distances at once by weighted least squares (five parameters).

**$\chi^2$ per degree of freedom.** $\chi^2 = \sum_i\big((\text{model}_i - P_i)/\sigma_i\big)^2$, and $\text{dof} = \text{points} - 5$. If the model is right and the errors are binomial,
$\chi^2$ approximately follows a chi-square distribution with mean dof, so $\chi^2/\text{dof} \approx 1$. For 95 degrees of freedom, a value above 1.37 happens less than 1% of the time
(verified).

**Recomputed** ($Z$, Sinter, per shot, all five distances, window 0.005–0.0088; 100 points, dof 95): $p_{th} = 0.007167$, $\nu = 1.29$, **$\chi^2/\text{dof} = 86.4$** (verified, equal
to E9.3). Its probability under the model is zero to machine precision. **The five curves do not meet in one point.** That is just what D.3's drift says. So the
fit's $p_{th}$ is the parameter of a model that does not describe the data, and its tiny interval (±0.00001) is an interval of that model. As a control, `scaling_fit`
recovers exact synthetic parameters (E9.4 part B's truth) with $\chi^2 \approx 0$ (verified): the code is right, and the misfit is in the physics.

### D.7 The bootstrap, and whether its intervals are honest

**The parametric bootstrap** (`threshold.bootstrap_estimates`; decision D9.8):
1. Replace every count $k$ (of $n$ shots) by a random draw from $\mathrm{Binomial}(n, k/n)$.
2. Repeat the *whole* estimate, including the fit and the crossing.
3. Do this 2,000 times and take the middle 95% of the results as the interval.

It answers one question: *how much would the estimate move with fresh samples of the same size?* It does **not** cover the choice of window, of the fitted curve or of the distances
(E9.3 caveat 2), and it says nothing about whether the model is right.

**One interval** ($Z$, Sinter, per shot, (3,5)): bootstrap sd $2.51\times10^{-5}$, interval $[0.006191, 0.006290]$, width 3.9 sd, as expected for a nearly normal spread
($2\times1.96 = 3.92$). My own 400-redraw bootstrap of the same crossing gives an sd of $2.60\times10^{-5}$, within 15% (verified).

**Calibration, E9.4** (SIMULATED by the repository; re-derived from its CSV). A unit test had found the true crossing inside 51 of 60 intervals, the lowest count it accepts.
For a correct 95% interval, $\Pr(\le 51 \text{ of } 60) = 0.0028$: an unusual result (computed). So D9.8 turned the question into a recorded experiment with synthetic data where the
truth is known:

| Part | Experiments | With an estimate | Covered | Coverage | p-value vs 95% | Bootstrap sd / actual spread |
|---|---|---|---|---|---|---|
| A, pair crossing | 400 | 399 | 382 | 0.957 | 0.59 | 0.993 |
| B, scaling fit | 200 | 200 | 191 | 0.955 | 0.91 | 1.053 |

**Verdict: CALIBRATED.**
- *What it shows:* the intervals are honest **when the fitted model is right**.
- *What it does not show:* it does not rescue the scaling fit of E9.3, whose model is wrong.
- *Known about part A:* it was not a blind prediction (an earlier look had given 282 of 300; the log says so).

### D.8 Pilots and windows chosen before the data

The window changes the answer of both estimators. If you choose it after seeing the data, you can steer the result. Phase 9 therefore separated the choice from the estimate
(D9.5, E9.2):
1. **A pilot** with its own shots: 100,000 per point, 14 values of $p$, all five distances, both bases. Its counts are used in **no** estimate.
2. **A rule written before the pilot ran.**
   - For each pair, metric and basis, find the rough crossing by straight-line interpolation of $\log(\text{ratio})$ in $\log p$.
   - A pair gets a window only if each basis shows exactly one crossing.
   - The centre is the mean of the two bases' crossings. The window is centre × [0.85, 1.15], rounded outwards to multiples of 0.0002.
3. **The main run** samples every multiple of 0.0002 in any window (44 values from 0.0050 to 0.0136) with $10^6$ shots per point and sampler.

**Re-derived** (verified): with my own interpolation, every pair had exactly one rough crossing per basis, and the rule reproduces all 8 windows stored in the pilot JSON and used
by E9.3. The pilot's counts (100,000 shots) and the main run's ($10^6$) are different samples.

*Limits.* The windows are only as good as the pilot's noise allows, which is why they are ±15% wide. And Phase 10 shows the cost of fixing them in advance: the correlated decoder's crossings
fell outside them (Chapter 25; open item R1).

## E. Worked examples

### Example 22.1 (introductory): per round from per shot

A 7-round shot fails with $s = 0.2$. Then $e = \frac12(1 - 0.6^{1/7}) = 0.0352$. The naive $s/d = 0.0286$ is too small, because several flips can cancel (verified).

### Example 22.2 (introductory): an exponent from two counts

$d = 5$: 1,322 failures at $p = 0.001$ and 10,234 at 0.002. Slope $= \log(7.74)/\log 2 = 2.95$, close to $(5+1)/2 = 3$ (verified).

### Example 22.3 (project-related): one crossing from three grid points

`docs/study/phase9.md`, worked example 3. At 0.0060, $d = 5$ is better in both samples; at 0.0064 it is worse in both; at 0.0062 the samples disagree (25,372 vs 25,652 Sinter;
25,628 vs 25,318 seeded). One standard deviation of a count near 25,500 is about 160, so grid points alone place the crossing only "between 0.0060 and 0.0064". The fit over the
window gives 0.00624 [0.00619, 0.00629] (Sinter) and 0.00618 [0.00612, 0.00623] (seeded).

### Example 22.4 (project-related): what $\chi^2/\text{dof} = 86$ means

With 95 degrees of freedom and a correct model, $\chi^2$ would be about $95 \pm \sqrt{190} = 95 \pm 14$. The fit has $\chi^2 = 86.4 \times 95 \approx 8200$, so the typical point misses the model by
about $\sqrt{86} \approx 9$ standard errors. No choice of $p_{th}$ and $\nu$ makes five drifting curves meet in one point (by hand, from the verified value).

## F. Visual summary

```
  THRESHOLD   p < p_th: P_L(d,p) -> 0 as d -> inf     depends on code family + decoder + noise model (+ convention)
  FAN-OUT     P_L ~ N_t p^t, t = (d+1)/2            (22.1)   data slopes 1.96, 2.95, 4.03, 4.9, 6.0
  CROSSINGS   finite d, d+2 cross; drift with d; per shot < per round
              toy: per-shot crossing at d/(d+2) p_th  (22.2)   E9.3 Z: per shot 0.00624 -> 0.00777 (up)
                                                                    per round 0.01228 -> 0.01029 (down)
  METRICS     s = (1 - (1-2e)^d)/2,  e = (1 - (1-2s)^(1/d))/2   (22.3)   e is a convention
  ESTIMATORS  pair crossing: quadratic in log-log inside a window      (32 values reproduced from CSV)
              scaling fit: a + b x + c x², x = (p - p_th) d^(1/nu)  (22.4)   chi2/dof 86.4 -> model wrong
  BOOTSTRAP   redraw Binomial(n, k/n), repeat everything, 2.5-97.5%  -> sampling noise only
              E9.4: 382/399 and 191/200 covered -> honest IF the model is right
  WINDOWS     separate pilot + written rule -> 8 windows reproduced; pilot counts in no estimate
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Per shot / per round | `threshold.per_shot_rate`, `threshold.per_round_rate`, `threshold.per_round_sigma` | (22.3) |
| Pair crossings | `threshold.fit_log_curve`, `threshold.curve_crossing`, `threshold.pair_crossing`, `threshold.grid_crossings` | D.5, D.8 |
| Scaling fit | `threshold.scaling_curve`, `threshold.scaling_fit` | (22.4), form UNVERIFIED |
| Bootstrap | `threshold.bootstrap_counts`, `threshold.bootstrap`, `threshold.percentile_interval`, `threshold.bootstrap_estimates` | D.7 |
| Sampling | `threshold.sweep_tasks`, `threshold.collect` (Sinter, no seed), `threshold.seeded_sweep` | Chapter 23 |
| Experiments | `scripts/phase9_pilot.py` (E9.2), `scripts/phase9_threshold.py` (E9.3), `scripts/phase9_bootstrap_calibration.py` (E9.4) | plans in the docstrings |
| Results | `results/phase9_pilot.csv`, `results/phase9_threshold.csv`, `results/phase9_threshold.json`, `results/phase9_bootstrap_calibration.csv` | |
| Tests | `tests/test_threshold.py` (`test_per_shot_rate_equals_a_listing_of_every_outcome`, `test_crossing_of_the_exact_code_capacity_curves_of_phase_8`, `test_scaling_fit_recovers_exact_parameters`, `test_bootstrap_interval_of_a_crossing_covers_the_truth_about_as_often_as_it_says`) | |
| Decisions, study note | `logs/decisions.md` D9.5–D9.8; `docs/study/phase9.md` | |

**Annotated excerpt** (`threshold.fit_log_curve`):

```python
inside = _inside(p, window)                                   # only the points of the window (chosen by the pilot's rule)
return Polynomial.fit(np.log(p[inside]), np.log(rate[inside]), degree,
                      w=rate[inside] / sigma[inside],          # weight = 1 / (error of log rate), since d(log r) = dr / r
                      domain=[math.log(window[0]), math.log(window[1])])
```

Algorithmic purpose: a smooth local model of one curve. Scientific purpose: makes the crossing of two noisy curves a well-defined number with a bootstrap interval. NumPy's `w` multiplies the
residuals, so it is $1/\sigma$, not $1/\sigma^2$.

## H. Common misconceptions

1. **"The threshold is where the curves cross."** Curves of finite size cross at drifting points; the threshold is the limit as $d\to\infty$ (D.1, D.3).
2. **"Per shot and per round are the same thing up to a factor $d$."** Their crossings differ by a factor 1.3 to 2 here, because the conversion (22.3) is not linear and the curves differ (D.4).
3. **"A narrow interval means a precise threshold."** The scaling fit's ±0.00001 is the interval of a model with $\chi^2/\text{dof} = 86$ (D.6).
4. **"The bootstrap covers all uncertainty."** It covers sampling noise only, not the window, the fitted curve or the distances (D.7).
5. **"Choosing the window after a look is harmless."** The window changes the answer; Phase 9 used a separate pilot and a written rule (D.8).
6. **"A larger code is always better below 1%."** At $p = 0.004$ a step in distance gains less than a factor 2, and the curves cross near 0.006–0.008 per shot (D.2).

## I. Exercises

Solutions: [solutions/ch22_solutions.md](solutions/ch22_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**22.1** Explain in two sentences the difference between break-even, a crossing of two curves, and a threshold.

**22.2** Why do the curves of two distances have to cross at least once?

**22.3** Give one question for which the per-shot rate is the right metric, and one for which the per-round rate is.

### Mathematical and computational

**22.4** Derive (22.3) by the recursion of D.4. Then compute $e$ for $s = 0.2$, $d = 7$.

**22.5** Derive (22.2) from the toy model, and evaluate it for the pair (11, 13).

**22.6** A count of 6,200 failures in $10^6$ shots is bootstrapped. What is the standard deviation of the redrawn rates? Compare with the Wilson interval's half-width.

**22.7** ⭑ Show that for small $e$, $s = de - d(d-1)e^2 + O(e^3)$. For $d = 3$, $e = 0.0292$, compare with the exact $s$.

**22.8** Why does the weight in `fit_log_curve` use $P/\sigma$ rather than $1/\sigma$? (Think about the error of $\log P$.)

### Project-related

**22.9** From `results/phase9_threshold.csv`, compute the local slopes of D.2 for the $X$ basis. Do they also follow $(d+1)/2$?

**22.10** Recompute the pair crossing (5, 7), $X$ basis, seeded sample, per round, with `threshold.pair_crossing` and the window in `results/phase9_threshold.json`.

**22.11** Re-apply the pilot rule (D.8) to `results/phase9_pilot.csv` for the per-round metric of the pair (9, 11), by hand or with your own code. Do you get the window 0.0080–0.0112?

### Substantial independent exercise

**22.12** *A crossing estimator of your own, calibrated.* Design a different estimator of the crossing of two curves (for example, a straight-line fit of the log ratio, or a cubic). *Acceptance
criteria:*
- (a) it is tested on the exact code-capacity curves (D.5) before any sampled data;
- (b) its bootstrap coverage is checked on synthetic data as in E9.4 part A, with the rule written before the run;
- (c) applied to E9.3's raw counts, it is compared with the repository's estimates, with an explanation of any difference;
- (d) no window is changed after looking at the data.

### Hints

- 22.1: Chapter 2 §D.4 (Vol. I) and D.1.
- 22.2: compare the order at small and at large $p$.
- 22.3: is the experiment's length part of the question?
- 22.4: write $1 - 2q_k$.
- 22.5: divide both sides by $d\,x^{(d+1)/2}$.
- 22.6: $\sqrt{P(1-P)/n}$.
- 22.7: binomial expansion of $(1-2e)^d$.
- 22.8: $\mathrm{d}\log P = \mathrm{d}P/P$.
- 22.9: filter `sampler == "sinter"`, `basis == "x"`, $p \in \{0.001, 0.002\}$.
- 22.10: rates per round with `per_round_rate`, errors with `per_round_sigma`.
- 22.11: two rough crossings (one per basis), their mean, ×0.85 and ×1.15, round outwards.
- 22.12: `tests/test_threshold.py` shows how the repository tested its own estimator.

## J. Chapter summary

**Main concepts.**
- A threshold is a limit $d \to \infty$ for a given code family, decoder and noise model; a crossing of two finite curves is not a threshold.
- At small $p$ the curves fan out as $p^{(d+1)/2}$; the repository's counts show slopes 1.96, 2.95, 4.03, …
- Finite-size crossings drift. Per shot they rise, per round they fall. The toy model (22.2) explains the per-shot direction.
- (22.3) converts between per shot and per round, and the per-round rate is a convention.
- The pair-crossing estimator (32 values reproduced from the CSV) and the scaling fit ($\chi^2/\text{dof} = 86.4$: the curves do not meet in one point).
- The parametric bootstrap covers sampling noise only, and is calibrated when the model is right (E9.4).
- Windows came from a separate pilot and a written rule (all 8 reproduced).

**Important formulas.** (22.1) fan-out · (22.2) toy drift · (22.3) per shot/per round · (22.4) scaling form.

**Key conclusion.** Phase 9's methods are sound and reproducible. What they show is the drift, not a converged crossing. Chapter 23 reads the result with this in mind.

**Readiness checklist.**
- [ ] I can state the threshold theorem informally and say what it depends on.
- [ ] I can estimate the exponent $(d+1)/2$ from two counts.
- [ ] I can derive (22.3) and convert a rate both ways.
- [ ] I can recompute a pair crossing and a scaling fit from the CSV.
- [ ] I can say what a bootstrap interval covers and what E9.4 showed.
- [ ] I can explain why the windows came from a pilot.

**Next:** Chapter 23, the Phase 9 investigation read critically.

## K. References

- D. Aharonov, M. Ben-Or, "Fault-tolerant quantum computation with constant error", arXiv:quant-ph/9611025 (1996); STOC 1997; extended version arXiv:quant-ph/9906129 (arXiv records checked in
  session 11; journal version not confirmed). One of the original threshold theorems; that it shows a constant threshold is from the abstract. That Knill–Laflamme–Zurek and Kitaev gave
  independent proofs is recalled, UNVERIFIED.
- E. Dennis, A. Kitaev, A. Landahl, J. Preskill, *J. Math. Phys.* **43**, 4452 (2002) (verified in session 5): thresholds of the toric code under phenomenological noise (content recalled).
- C. Wang, J. Harrington, J. Preskill, arXiv:quant-ph/0207088 (2002) (arXiv record checked in session 11: title and authors; journal version *Annals of Physics* **303**, 31 (2003)
  recalled, not confirmed). The repository attributes the scaling form (22.4) to it; **the form is UNVERIFIED** (A3).
- B. Efron, "Bootstrap methods: another look at the jackknife", *Ann. Statist.* **7**(1), 1–26 (1979), doi:10.1214/aos/1176344552 (verified in session 11). The bootstrap; the
  parametric variant used here is a standard variation (recalled).
- Repository: `src/qec/threshold.py`, `docs/study/phase9.md`, `logs/experiment_log.md` (E9.2–E9.4), `logs/decisions.md` (D9.5–D9.8).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch22.py` (33 checks, all PASS on 2026-11-26; deterministic, a few seconds; output saved next to the script).
The script was written before the text. Hand predictions that held:
- the code-capacity crossing; the local slopes and suppression factors;
- the toy-model values; the direction of the drift;
- (22.3) against enumeration; the study note's per-round example;
- `pair_crossing` against the JSON for all 32 pairs, and my independent implementation;
- the scaling fit's $p_{th}$, $\nu$, $\chi^2/\text{dof}$; recovery of synthetic parameters;
- the bootstrap width and my own bootstrap; E9.4's table from its CSV;
- the pilot rule reproducing all 8 windows.

Wrong at first and corrected after recomputing:
1. the slope of `per_round_sigma` (I wrote 0.2591; it is 0.2545);
2. the $\chi^2$ limit (1.36; it is 1.37);
3. the unit test's tail (I wrote $\Pr(\le 51) = 0.032$ and "51 is the lowest count above 1%"; it is 0.0028, so 51 was itself unusual);
4. Exercise 22.4 (0.0345; it is 0.0352).

Computed, not predicted: the ratios of per-shot to per-round crossings (0.51–0.76), and the $X$-basis slopes of Exercise 22.9.

| Item | How checked | Result |
|---|---|---|
| D.1 code-capacity crossing | bisection on exact curves | PASS |
| D.2 slopes; factors at 0.001 and 0.004 | CSV | PASS |
| D.3 toy model; drift directions; ratios | arithmetic, JSON | PASS |
| D.4 (22.3) vs enumeration; example; approximation; error slope | `threshold`, enumeration | PASS |
| D.5 pair crossing: one from CSV, own implementation, all 32, exact curves | `threshold`, NumPy | PASS |
| D.6 scaling fit recomputed; $\chi^2$ limit; synthetic recovery | `threshold`, SciPy | PASS |
| D.7 interval width; own bootstrap; E9.4 table; unit-test tail | NumPy, CSV, `stats` | PASS |
| D.8 windows from the pilot rule; separate samples; 44-point grid | own interpolation, CSV, JSON | PASS |
| Example 22.3; Exercises 22.4, 22.6, 22.7, 22.9, 22.10 | CSV, JSON, arithmetic | PASS |
| (22.1)–(22.3), the recursion, the toy model | by hand | DERIVED |
