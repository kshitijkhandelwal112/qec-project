# Chapter 21. Monte Carlo Statistics for Rare Failures: Intervals, Tests, Multiple Comparisons, Exact Bounds

*Volume III, Chapter 21. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 6–8 hours.
Target levels: L2 (derive and apply the repository's statistical rules) and L4 (judge whether a reported agreement is strong evidence).*

*Section numbering.* The syllabus outline numbers this chapter's topics 21.1–21.9; here they are D.1–D.9 in the same order. Chapter 1 §D.5–D.8
(Vol. I) introduced Monte Carlo, standard errors and the Wilson interval; Chapter 10 §D.3–D.4 (Vol. I) introduced the shot rule, exact p-values,
Bonferroni and the follow-up rule. This chapter recaps those briefly and goes further. It covers:
- exact coverage, and Clopper–Pearson;
- Fisher's two-sample test;
- the false-alarm rate and power of a calibration;
- the exact fault-set bounds of E9.1;
- planning shots by power.

---

## A. Learning objectives

After this chapter you should be able to:

1. **State** the binomial model behind every Monte Carlo number in the repository, its assumptions, and the relative precision $1/\sqrt{\text{failures}}$.
2. **Compare** the Wilson and Clopper–Pearson intervals by their exact coverage, and say where the repository uses each.
3. **Derive** the exact binomial test, including its "range" version used against bounds, and say what a p-value does *not* mean.
4. **Derive** Fisher's exact test for two samples, and apply it to E9.1's Sinter-vs-seeded comparison.
5. **Explain** multiple comparisons, Bonferroni's correction and the follow-up trigger, and compute their error rates.
6. **Reconstruct** the calibration experiment E3.2 from its raw counts, including its false-alarm rate and power.
7. **Derive** the exact lower and upper bounds of E9.1 from a list of independent faults, and recompute one pair of them.
8. **Plan** how many shots a test needs to detect a given relative deviation.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Binomial distribution, independence | Chapter 1 §D.1–D.3 (Vol. I) | D.1 |
| Standard error, confidence intervals, the Wilson interval and its derivation | Chapter 1 §D.6–D.8 (Vol. I) | D.2 |
| Shot rule, exact two-sided p-values, Bonferroni, the follow-up rule | Chapter 10 §D.3–D.4 (Vol. I) | D.3–D.6, D.9 |
| E3.1 and why E3.2 was added | Chapter 7 §D.8 (Vol. I) | D.7 |
| Detector error models; independent fault mechanisms | Chapter 15 §D.5; Chapter 20 §D.4 | D.8 |
| Decoding with PyMatching from Stim's error model | Chapter 19 §D.2, §D.4 | D.8 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch21.py` (repository functions, SciPy 1.18.1 as an independent route).
E3.2 and E9.1 were re-derived from `results/phase3_calibration.csv` and `results/phase9_low_p_check.csv`/`.json`.

## C. Motivation and intuition

From Phase 9 on, the interesting logical error rates are small: $3\times10^{-5}$ at $d = 3$ and $p = 0.0002$, and smaller still at larger distances. To see 10,000
failures at such a rate you need hundreds of millions of shots. Three questions then matter more than any formula:

- **How precise is a count?** 12,617 failures in $4\times10^8$ shots: how far from the truth might $3.154\times10^{-5}$ be?
- **When does a disagreement count?** The project compares hundreds of counts with predictions. Some will look odd by chance; which ones mean a bug?
- **What if there is no exact prediction?** Under circuit noise no formula gives the logical error rate. E9.1 still produced *exact* bounds, and then tested
  2.16 billion shots against them.

This chapter turns these questions into rules you can derive and check, and shows them at work in the repository's experiments.

## D. Formal theory

### D.1 Shots, failures and the binomial model

Run $n$ independent shots, each failing with the same unknown probability $P$. The number of failures $K$ is $\mathrm{Binomial}(n, P)$, the estimate is $\hat P = K/n$,
and (Chapter 1 §D.6 (Vol. I))

$$
\operatorname{SE}(\hat P) = \sqrt{\frac{P(1-P)}{n}},\qquad \frac{\operatorname{SE}(\hat P)}{P} = \sqrt{\frac{1-P}{nP}} \approx \frac{1}{\sqrt{\mathbb E[K]}} . \tag{21.1}
$$

**The relative precision depends only on the number of failures, not on the number of shots.** 1,000 expected failures (the repository's shot rule,
`ceil(1000 / prediction)`) gives 3.16%. E9.1's seeded sample at $Z$, $p = 0.001$ had 30,727 failures: 0.57% (verified).

*Assumptions,* each of which the repository makes explicit:
1. **Independent shots.** Seeded generators, or Stim's sampler, draw each shot afresh.
2. **Identical shots.** The same circuit and the same $p$ in every shot.
3. **The prediction is about the same quantity.** For example per shot, not per round.

E3.2 (D.7) tested assumption 1 for the NumPy samplers. Chapter 22 deals with per shot vs per round.

### D.2 Intervals revisited: Wilson and Clopper–Pearson

- **Wilson** (Chapter 1 §D.8 (Vol. I)): all $P$ for which $|\hat P - P| \le z\sqrt{P(1-P)/n}$. It is quick, and good for small counts. It is the repository's default
  (`stats.wilson_interval`, used in `experiment.evaluate_point` and `experiment.evaluate_bounds`).
- **Clopper–Pearson** ("exact"): the lower limit is the $P$ at which $\Pr(K \ge k) = \alpha/2$; the upper limit is the $P$ at which $\Pr(K \le k) = \alpha/2$
  (`stats.clopper_pearson_interval`, found by bisection). It is the set of $P$ that the exact two-sided test of D.3 does not reject at level $\alpha$. Equivalently,
  its limits are beta-distribution quantiles; the repository's function agrees with SciPy's beta formula to $10^{-9}$ (verified).

**Exact coverage.** "95% interval" is a property of the *recipe*: over many repetitions, how often does it contain the true $P$? For a binomial count this can
be computed exactly: coverage $= \sum_k \Pr(K = k)\,[P \in \text{interval}(k)]$. At $n = 1000$ (computed):

| True $P$ | 0.001 | 0.005 | 0.01 | 0.05 |
|---|---|---|---|---|
| Wilson | 0.920 | 0.962 | 0.964 | 0.950 |
| Clopper–Pearson | 0.981 | 0.980 | 0.976 | 0.958 |

Clopper–Pearson is never below 95%, at the price of being wider. Wilson wanders around 95% and can dip below it, here to 0.92 at $P = 0.001$, where only one
failure is expected. This oscillation is a known property of binomial intervals (Brown, Cai and DasGupta, §K; content recalled). **At the repository's
operating point, about 1,000 expected failures, Wilson's coverage is 0.948** (verified at $n = 10^6, P = 10^{-3}$ and $n = 2\times10^7, P = 5\times10^{-5}$). So
the follow-up rule's assumption of "about 5% misses" holds to within about 0.2 percentage points.

*Where each is used.* Wilson: every reported interval and every "interval miss" in the experiment scripts. Clopper–Pearson: provided in `qec.stats` and tested, but
used by no experiment script or judge (verified by searching the scripts).

### D.3 The exact binomial test, and what a p-value does not say

**Point prediction** (`stats.binomial_two_sided_p_value`, used by `experiment.evaluate_point`):

$$
\text{p-value} = \min\Big(1,\; 2\min\big(\Pr_P(K \le k),\ \Pr_P(K \ge k)\big)\Big), \tag{21.2}
$$

with $K \sim \mathrm{Binomial}(n, P)$ for the predicted $P$.

**Range prediction** (`experiment.evaluate_bounds`, Phase 9). When theory only says $L \le P \le U$, a count is "too low" only if it is unlikely even at the *lowest*
allowed rate, and "too high" only if it is unlikely even at the *highest*:

$$
\text{p-value} = \min\Big(1,\; 2\min\big(\Pr_L(K \le k),\ \Pr_U(K \ge k)\big)\Big). \tag{21.3}
$$

(DERIVED: for every $P \in [L, U]$, $\Pr_P(K \le k) \le \Pr_L(K \le k)$ and $\Pr_P(K \ge k) \le \Pr_U(K \ge k)$, so (21.3) is the largest point-test p-value over the
range.) Recomputed with SciPy for all 12 samples of E9.1, it agrees with the stored values and with `experiment.evaluate_bounds`. The smallest is 0.44, and every
Wilson interval touches the allowed range (verified).

**What a p-value is not.**
- It is not the probability that the prediction is true.
- A large p-value does not show the prediction is right; it shows the data cannot tell it from the truth at this precision (D.9).
- A tiny p-value does not say *how big* the discrepancy is; with enough shots, a harmless 0.1% bias gives a tiny p-value.

This is why the repository reports intervals next to p-values.

### D.4 Two-sample tests: Fisher's exact test

Sometimes there is no prediction, only two samples that *should* have the same rate. E9.1 compared Sinter's sampler with the repository's seeded one, and Phase 10
compared Sinter's correlated decoder with its own. The claim is "both rates are equal". Given the total number of failures $T = k_1 + k_2$, the failures are then
spread at random over the $n_1 + n_2$ shots, so

$$
\Pr(K_1 = k \mid T) = \frac{\binom{n_1}{k}\binom{n_2}{T-k}}{\binom{n_1+n_2}{T}} \qquad\text{(hypergeometric).} \tag{21.4}
$$

The p-value is the total probability of all outcomes no more likely than the observed one (Fisher's exact test; `stats.two_sample_p_value`, wrapped by
`experiment.compare_counts`). For E9.1's six Sinter/seeded pairs it agrees with SciPy's `fisher_exact` to $10^{-6}$; the smallest p-value is 0.29 (verified).

*Normal approximation (by hand).* With equal $n$ and small rates, $k_1 - k_2$ has standard deviation about $\sqrt{k_1+k_2}$. Example 21.2 shows it is close to the exact
value.

### D.5 Multiple comparisons and Bonferroni

If you run $m$ tests, each at level $\alpha$, and all predictions are right, the chance that *at least one* rejects can approach $m\alpha$. With 12 tests at 0.01 each it
is $1 - 0.99^{12} = 0.114$ (if independent). **Bonferroni's rule** compares each p-value with $\alpha/m$. By the union bound
$\Pr(\bigcup A_i) \le \sum\Pr(A_i)$, the family-wise error is then at most $\alpha$, whether or not the tests are independent. For 12 independent tests it is exactly
$1 - (1-0.01/12)^{12} = 0.00995$ (verified). E9.1 used $0.01/12 = 8.3\times10^{-4}$ for its 12 samples and $0.01/6 = 1.7\times10^{-3}$ for its 6 pairs. The
inequality behind the rule goes back to Bonferroni (1936; record checked, §K). Its use as a multiple-testing correction is usually credited to later authors (recalled,
UNVERIFIED).

The price: each single test is less sensitive. The repository accepts that, because a false "bug found" alarm in a large run is costly. The follow-up rule (D.6)
restores some sensitivity to many small deviations at once.

### D.6 Pre-registered pass rules and the follow-up trigger

Every repository experiment writes its plan into the script's docstring and commits it **before** the run (`logs/experiment_log.md`). The plan fixes:
- the predictions;
- the shots;
- the pass rule (Bonferroni);
- a **follow-up rule**.

The follow-up rule is `experiment.summarise` (and `summarise_comparisons` for paired samples). About 5% of 95% intervals should miss by chance. If the number of misses
is so large that its binomial tail probability is below 1%, the run must be replicated with a new seed. Example: 7 misses among 50 random points has
$\Pr(\mathrm{Bin}(50, 0.05) \ge 7) = 0.0118$, so no follow-up; 8 misses has 0.0032, so a follow-up (verified). E9.1: 0 of 12 intervals missed and 0 of 6 pairs fell
below 0.05, so no follow-up.

*Why pre-register?* Choosing the test, the threshold or the points after seeing the data inflates false discoveries (Chapter 10 §D.4 (Vol. I);
its references point to Gelman and Loken's "garden of forking paths"). The repository is honest when it deviates:
- E3.2 itself was "unplanned", added after E3.1, and says so;
- E10.4–E10.5 are labelled post hoc;
- the reproduction judge's tolerance was chosen after the first reproduction (D11.15).

*A defect to know about.* `summarise` decides which points are "random" by `0.0 < expected < 1.0` with no tolerance. That miscounted E6.2's summary, 293 instead of
287 points (Chapter 14 §D.7; proposal C7, your recommended first contribution).

### D.7 Sampler calibration: experiment E3.2

**Why it exists.** Across E1.1–E1.3 and E3.1, 12 of 106 Wilson intervals had missed their predictions where about 5.3 were expected, a less-than-1% event. Either bad luck,
or the counts scatter more than a binomial distribution allows (for example through correlated random numbers). E3.2 (`scripts/phase3_calibration.py`, planned before
running) asks that question directly.

**Design.**
- Three samplers at one setting each: bit flips $p = 0.1$, $10^5$ bits; Pauli codes on depolarizing(0.3), $10^5$ draws, counting X parts (0.2); and decoding of the
  3-bit repetition code at $p = 0.1$, $2\times10^4$ shots (0.028).
- 2,000 independent repeats each.
- For each count, $z = (k - nq)/\sqrt{nq(1-q)}$ and whether the Wilson interval contains $q$.
- **Pass rule** for each sampler: $|\overline z| < 0.08$, $0.9 < \overline{z^2} < 1.1$, and a miss fraction in $[3.5\%, 6.5\%]$.

**Result, re-derived from the 6,000 stored counts** (SIMULATED by the repository; recomputed here):

| Sampler | $\overline z$ | $\overline{z^2}$ | Wilson misses |
|---|---|---|---|
| A: bit flips | +0.009 | 1.011 | 98 (4.90%) |
| B: Pauli codes | −0.014 | 1.004 | 95 (4.75%) |
| C: repetition decoding | +0.003 | 1.025 | 107 (5.35%) |

All nine checks hold; pooled, 300 of 6,000 intervals miss (5.0%). **CALIBRATED.** The earlier excess was attributed to chance, now on independent evidence.

**How good is the rule? (DERIVED and computed for this chapter.)**
- *Spread of each statistic for a correct sampler.* $\overline z$ has standard deviation $1/\sqrt{2000} = 0.0224$, so the limit 0.08 is $3.6\sigma$.
  $2000\,\overline{z^2}$ is close to $\chi^2_{2000}$, so the limits 0.9 and 1.1 are about $3.2\sigma$. The miss count is close to $\mathrm{Bin}(2000, 0.05)$, so the limits
  70 and 130 are about $3.1\sigma$.
- *False-alarm rate.* The two-sided tail probabilities are $3.5\times10^{-4}$, $1.6\times10^{-3}$ and $1.8\times10^{-3}$ per sampler. The union bound over all nine checks
  gives **1.1%**. A simulation of 6,000 complete calibrations with exact binomial counts gives 67 false alarms: **1.12%** (95% interval 0.88%–1.42%). The script's
  docstring and the log say "about 2%". That overstates the false-alarm rate, which is the conservative direction, so the verdict is unaffected (proposal C13).
- *Power.* The docstring says that if the earlier scatter were real ($\overline{z^2} = 1.27$), "mean z² would be about 8 standard deviations above the limit". With
  $\sigma = 0.0316$, 1.27 is 8.5$\sigma$ above **1.0**, but 5.4$\sigma$ above the **limit 1.1**. Allowing for the larger spread an over-dispersed sampler would have
  ($\sigma \approx 0.040$), it is 4.2$\sigma$. Detection would still be essentially certain (proposal C14: a wording correction).

**Limits** (from the log): three samplers, one setting each, moderate rates and $2\times10^4$–$10^5$ shots. E3.2 does not directly test the very small rates and
$2\times10^7$-shot counts of E1.1, and it was added after seeing the data.

### D.8 Exact bounds from fault sets: experiment E9.1

**The problem.** Under circuit noise no formula gives the logical error rate. But Stim's detector error model is a list of $N$ **independent** faults with probabilities
$p_1,\dots,p_N$ (Chapter 20 §D.4), and a shot is "each fault happens or not, independently; the detection events and the observable flip are the XOR of the faults that
happened". The decoder sees only the detection events.

**The decomposition (DERIVED).** Let $S$ be the random set of faults that happened, and $F(S) = 1$ if the decoder predicts the observable wrongly. Then

$$
P_L = \sum_{S} \Pr(S)\,F(S) = \underbrace{\sum_{|S|\le 3}\Pr(S)\,F(S)}_{\text{lower bound } L} + \underbrace{\sum_{|S|>3}\Pr(S)\,F(S)}_{\in\,[0,\ \Pr(|S|>3)]} , \tag{21.5}
$$

with $\Pr(S) = \prod_{i\in S}p_i\prod_{i\notin S}(1-p_i)$. So $L \le P_L \le U = L + \Pr(|S| > 3)$. The first sum is computed by giving **every** set of at most three faults to
the decoder (`decoders.fault_set_terms`). The tail $\Pr(|S|>3)$ comes from the exact distribution of the number of faults, by the recursion "add one fault at a time":
$\Pr_{i}(w) = \Pr_{i-1}(w)(1-p_i) + \Pr_{i-1}(w-1)\,p_i$ (`decoders.fault_number_distribution`). Both are exact, with no sampling (`decoders.failure_bounds`).

**The numbers** ($d = 3$, $r = 3$, $Z$ basis, $p = 0.001$; verified):
- 219 faults; $\binom{219}{2} = 23{,}871$ pairs; $\binom{219}{3} = 1{,}726{,}669$ triples.
- **0 single faults** and **3,483 pairs** fool the decoder (as stored in the JSON). 499,413 triples do at $p = 0.001$, as in E10.1's table. E9.1's table gives 499,285, the count for
  $p = 0.0002$; it changes slightly with $p$ because the decoder's weights do (the log says so).
- The pair term is $6.677\times10^{-4}$, the triple term $9.544\times10^{-5}$: pairs dominate.
- $\lambda = \sum p_i = 0.171$; $\Pr(|S| > 3) = 2.860\times10^{-5}$ exactly. A Poisson tail with the same mean would give $3.110\times10^{-5}$, 8.7% too large, because a
  sum of independent unequal Bernoullis varies less than a Poisson count.
- Recomputed bounds: $[7.6314\times10^{-4},\ 7.9174\times10^{-4}]$, identical to the stored ones to $10^{-9}$.

*Why do pairs fail if the fault distance is 3?* Distance 3 means no *pair* of faults is undetectable (Chapter 16 §D.6). But a detectable pair can produce events whose
most likely explanation is a single *different* fault, and together the three complete a logical operator. This is the circuit-level version of Chapter 18 §D.5's
18 failing pairs. So $P_L$ grows like $p^2$ at $d = 3$.

**The experiment.**
- *Samples.* 12 samples (Sinter and the seeded sampler, two bases, $p = 0.0002, 0.0005, 0.001$), 2.16 billion shots, tested against their bounds by (21.3) and against each
  other by Fisher's test (D.4). **PASS:** smallest p-values 0.44 and 0.29 (verified).
- *Width of the bounds:* 0.16% of the rate at $p = 0.0002$ ($Z$), 3.75% ($Z$) and 3.34% ($X$) at $p = 0.001$.
- *Sampling error:* 0.57%–0.89% (21.1).
- So at small $p$ the test effectively compares with an exact value; at $p = 0.001$ it can see mistakes of a few percent, not subtle ones (the log's caveat 2).

**What E9.1 does not show** (from the log):
- The bounds use Stim's own fault list, so a mistake shared by Stim's circuit generator and its error analysis would pass unnoticed.
- It covers $d = 3$ and small $p$ only. Near the crossings ($p \approx 0.007$) more than three faults per shot are common and the bounds say nothing.
- Larger distances have no comparable check (open question B5).

### D.9 How many shots: cost against precision

**Detecting a deviation (DERIVED, normal approximation).** To detect a true rate $P(1+\delta)$ when the prediction is $P$, with two-sided level $\alpha$ and power $1-\beta$,
you need $\delta P \ge (z_{1-\alpha/2} + z_{1-\beta})\sqrt{P/n}$, i.e.

$$
n \approx \frac{(z_{1-\alpha/2} + z_{1-\beta})^2}{\delta^2\,P}. \tag{21.6}
$$

For E9.1-like numbers ($\delta = 3\%$, $P = 7.7\times10^{-4}$, $\alpha = 0.01/12$, power 80%) that is $2.5\times10^7$ shots (verified). E9.1 used $4\times10^7$ at that
$p$. Halving $\delta$ quadruples $n$; a ten times smaller $P$ needs ten times more shots.

**What the repository does.**
- *Shot rule.* `ceil(1000 / prediction)` aims at about 1,000 expected failures (3.2% relative standard error, D.1), with floors and caps per experiment.
- *E9.1* chose larger counts: 12,600 and 30,800 expected failures at the two ends (0.89% and 0.57%).
- *Cost.* `project-state.md` §7 records about 1, 6, 23, 59 and 134 core-seconds per million shots for $d = 3, 5, 7, 9, 11$ near the Phase 9 crossings with plain decoding.
  This is what makes large-distance, small-$p$ points expensive (Chapter 27 plans with it).

## E. Worked examples

### Example 21.1 (introductory): zero failures

$k = 0$ in $n = 1000$ shots. Clopper–Pearson upper limit: $1 - 0.025^{1/1000} = 3.68\times10^{-3}$, the "rule of 3.7/$n$". Wilson upper limit:
$z^2/(n+z^2) = 3.83\times10^{-3}$ (both verified). Neither says the rate is zero. Both say it is probably below about 0.4%.

### Example 21.2 (introductory): Fisher by hand

E9.1, $Z$, $p = 0.0005$: Sinter 19,531 and seeded 19,699 failures in $10^8$ shots each. The difference is $-168$, with standard deviation $\sqrt{19531 + 19699} = 198$, so
$z = -0.85$ and the two-sided normal p-value is 0.396. The exact Fisher value is 0.399 (verified). They agree.

### Example 21.3 (project-related): one E9.1 sample against its bounds

Seeded, $Z$, $p = 0.001$: 30,727 failures in $4\times10^7$ shots, rate $7.682\times10^{-4}$, inside $[7.631, 7.917]\times10^{-4}$. Both tails in (21.3) are above ½, so the
p-value is 1.0, as stored (verified).

### Example 21.4 (project-related): planning a check at $d = 5$

Suppose exact bounds at $d = 5$ were available at $P \approx 10^{-4}$, and you want to detect a 5% deviation at $\alpha = 0.01$ with 80% power. By (21.6):
$(2.576 + 0.842)^2/(0.05^2\times10^{-4}) \approx 4.7\times10^7$ shots, about $47\times6 \approx 280$ core-seconds with plain decoding near the crossing (rough cost guide; by
hand).

## F. Visual summary

```
  BINOMIAL      K ~ Bin(n, P);  relative SE ≈ 1/√(expected failures)          (21.1)   1000 failures -> 3.2%
  INTERVALS     Wilson (repo default; coverage 0.92-0.96 at n=1000, 0.948 at ~1000 failures)
                Clopper-Pearson (never below 95%; in qec.stats, used by no script)
  TESTS         point: 2 min(P(K≤k), P(K≥k))   (21.2)      range [L,U]: 2 min(P_L(K≤k), P_U(K≥k))   (21.3)
                two samples: Fisher, hypergeometric (21.4)
  MANY TESTS    Bonferroni α/m (family-wise ≤ α);  follow-up if P(≥ observed misses) < 1%
  E3.2          3 samplers × 2000 repeats: CALIBRATED;  false-alarm rate 1.1% (docstring: "about 2%")
  E9.1          219 faults: 0 singles, 3,483 pairs, ~5e5 triples fool MWPM
                L = Σ_{|S|≤3} P(S)F(S),  U = L + P(|S|>3)   (21.5)   exact; 12 samples + 6 pairs PASS
  SHOTS         n ≈ (z_{1−α/2} + z_{1−β})² / (δ² P)        (21.6)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Binomial tails, p-values | `stats.binomial_cdf`, `stats.binomial_tail`, `stats.binomial_two_sided_p_value` in `src/qec/stats.py` | tails summed away from the mean (accurate for tiny tails) |
| Intervals | `stats.wilson_interval`, `stats.clopper_pearson_interval`, `stats.wald_interval` | Wilson is the default; Wald only as a baseline |
| Two-sample test | `stats.two_sample_p_value`, `experiment.compare_counts` | Fisher; Phase 9 onwards |
| Judges | `experiment.evaluate_point`, `experiment.evaluate_bounds`, `experiment.summarise`, `experiment.summarise_comparisons` | pass and follow-up rules |
| Calibration | `scripts/phase3_calibration.py`, `results/phase3_calibration.csv` | D.7 |
| Exact bounds | `decoders.fault_list`, `decoders.fault_number_distribution`, `decoders.fault_set_terms`, `decoders.failure_bounds` | D.8 |
| E9.1 | `scripts/phase9_low_p_check.py`, `results/phase9_low_p_check.csv`, `results/phase9_low_p_check.json` | D.3, D.4, D.8 |
| Tests | `tests/test_stats.py`, `tests/test_experiment.py`, `tests/test_decoders.py` (`test_fault_number_distribution`, `test_failure_bounds_bracket_the_exact_rate_and_close_in`, `test_all_fault_sets_together_give_the_exact_code_capacity_rate`) | |
| Study notes, log | `docs/study/phase3.md`, `docs/study/phase9.md`, `logs/experiment_log.md` (E3.2, E9.1) | |

**Annotated excerpt** (`decoders.failure_bounds`):

```python
lower = math.fsum(term["probability"] for term in fault_set_terms(circuit, max_weight, correlated=correlated))
#        ^ exact probability of all failing fault sets of size <= max_weight     (first sum in (21.5))
probabilities, _, _ = fault_list(circuit)
more = 1 - math.fsum(fault_number_distribution(probabilities, max_weight))
#        ^ probability that more than max_weight faults happen                   (bounds the second sum)
return lower, lower + max(0.0, more)
```

Algorithmic purpose: two exact numbers without sampling. Scientific purpose: the only independent check of the full circuit-level decoding pipeline in the
repository (Chapter 23 builds on it).

## H. Common misconceptions

1. **"More shots always means more precision."** Precision is set by the number of *failures*; at tiny rates, many shots can still mean few failures (D.1).
2. **"A 95% interval contains the truth with probability 0.95."** It is the recipe that covers 95% of the time on average; Wilson's actual coverage varies with $P$ and $n$ (D.2).
3. **"p = 0.44 means the prediction is 44% likely to be true."** It means the data are not surprising under the prediction (D.3).
4. **"Bonferroni makes the tests stricter, so it is always better."** It controls false alarms at the cost of sensitivity; the follow-up rule restores some (D.5–D.6).
5. **"E3.2 proves the samplers correct."** It shows binomial scatter for three samplers at one setting each (D.7).
6. **"Exact bounds mean the decoder is verified."** They verify the sampling-and-decoding pipeline against Stim's own fault list, at $d = 3$ and small $p$ (D.8).
7. **"Fault distance 3 means pairs of faults are always corrected."** Pairs are detected, not always corrected (D.8).

## I. Exercises

Solutions: [solutions/ch21_solutions.md](solutions/ch21_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**21.1** Why does the repository aim for about 1,000 expected failures per point rather than a fixed number of shots?

**21.2** Explain the difference between "the p-value is 0.44" and "the prediction is right".

**21.3** Why does E9.1 compare its counts with a *range* rather than a number, and how does (21.3) differ from (21.2)?

### Mathematical and computational

**21.4** Prove the inequality behind (21.3): for $P \in [L, U]$, $\Pr_P(K \le k) \le \Pr_L(K \le k)$.

**21.5** Show that the Clopper–Pearson upper limit for $k = 0$ is $1 - (\alpha/2)^{1/n}$, and evaluate it for $n = 1000$.

**21.6** How many shots give 1,000 expected failures at $P = 10^{-5}$? At $10^{-6}$?

**21.7** Show that Wilson's upper limit for $k = 0$ is $z^2/(n + z^2)$ and evaluate it for $n = 1000$.

**21.8** Derive the recursion for the number of faults in D.8, and use it by hand for three faults with probabilities 0.1, 0.2, 0.3.

**21.9** Show that $1 - (1 - \alpha/m)^m \le \alpha$ for $0 < \alpha < 1$, $m \ge 1$.

### Project-related

**21.10** From `results/phase3_calibration.csv`, recompute sampler C's $\overline z$, $\overline{z^2}$ and number of Wilson misses.

**21.11** Use `decoders.fault_set_terms(surface.memory_circuit(3, 3, "x", p=0.001), 2)` to reproduce the $X$-basis counts of E9.1 (221 faults, 0 singles, 3,870 pairs).

### Substantial independent exercise

**21.12** *Your own false-alarm and power calculation for a rule of your design.* Design a calibration rule for one repository sampler at a rate of your choice, *before*
running it. *Acceptance criteria*:
- (a) the false-alarm rate of your rule for a correct sampler, computed two ways (an approximation and a simulation), agreeing within their uncertainty;
- (b) the power against a stated alternative (e.g. variance inflated by 20%);
- (c) the real run, judged by the rule as written;
- (d) a short comparison with E3.2's rule and its stated "about 2%".

### Hints

- 21.1: (21.1).
- 21.2: D.3, "what a p-value is not".
- 21.3: E9.1 has no exact prediction; which rate in the range makes a low count least surprising?
- 21.4: more shots fail when $P$ is larger; "monotone likelihood".
- 21.5: $\Pr_P(K \le 0) = (1-P)^n$.
- 21.6: $n = 1000/P$.
- 21.7: put $\hat P = 0$ into the Wilson formula.
- 21.8: the last fault either happens or not.
- 21.9: Bernoulli's inequality $(1-x)^m \ge 1 - mx$.
- 21.10: $z = (k - nq)/\sqrt{nq(1-q)}$ with $n = 20{,}000$, $q = 0.028$.
- 21.11: entries 1 and 2 of the returned list.
- 21.12: start from the simulation in `verify_ch21.py`, but write your own.

## J. Chapter summary

**Main concepts.**
- Every Monte Carlo number is a binomial count; its relative precision is about $1/\sqrt{\text{failures}}$.
- Wilson (the repository's default) and Clopper–Pearson differ in coverage; at about 1,000 failures Wilson covers 94.8%.
- The exact binomial test has a range version for bounds; Fisher's test compares two samples; p-values measure surprise, not truth.
- Bonferroni controls the family-wise error; the follow-up rule watches for too many small deviations; all of it is fixed before the run.
- E3.2 showed binomial scatter, with a false-alarm rate of about 1.1% (not 2%).
- E9.1's exact bounds come from all sets of at most three of 219 independent faults and passed 2.16 billion shots.

**Important formulas.** (21.1) relative precision · (21.2)–(21.3) p-values · (21.4) hypergeometric · (21.5) fault-set bounds · (21.6) shots for a given power.

**Key conclusions.** The repository's agreements are strong evidence about sampling and bookkeeping, of the precision stated. They are not proofs of correctness, and
for circuit noise beyond $d = 3$ they rest on two samplers sharing one decoder.

**Connections.** Chapter 22: thresholds, crossings and the bootstrap. Chapter 23: Phase 9 read critically. Chapter 24: paired tests (McNemar) and the ratio interval.

**Readiness checklist.**
- [ ] I can compute and interpret a Wilson interval and an exact p-value for any repository point.
- [ ] I can explain exact coverage and when Clopper–Pearson is preferable.
- [ ] I can apply Fisher's test and Bonferroni's rule.
- [ ] I can reconstruct E3.2's table and its false-alarm rate.
- [ ] I can derive E9.1's bounds and explain what they do and do not check.
- [ ] I can estimate the shots a test needs.

**Next:** Chapter 22, thresholds.

## K. References

- E. B. Wilson (1927), *J. Amer. Statist. Assoc.* **22**(158), 209–212; C. J. Clopper, E. S. Pearson (1934), *Biometrika* **26**(4), 404–413; L. D. Brown, T. T. Cai, A. DasGupta
  (2001), *Statist. Sci.* **16**(2), 101–133 (all verified in session 3). Intervals and their coverage; that Brown–Cai–DasGupta discuss the oscillating coverage is recalled,
  UNVERIFIED in detail.
- R. A. Fisher, "On the interpretation of χ² from contingency tables, and the calculation of P", *J. R. Statist. Soc.* **85**(1), 87–94 (1922), doi:10.2307/2340521 (citation
  verified in session 10). Contingency tables; that the exact conditional test is due to this paper rather than Fisher's later books is recalled, UNVERIFIED.
- C. E. Bonferroni, "Teoria statistica delle classi e calcolo delle probabilità", *Pubbl. R. Ist. Sup. Sci. Econ. Comm. Firenze* **8**, 1–62 (1936) (record checked in session 10
  via encyclopedia entries; partly closes A12). The inequality; its use as a multiple-testing correction by later authors is recalled.
- Repository: `src/qec/stats.py`, `src/qec/experiment.py`, `src/qec/decoders.py`, `scripts/phase3_calibration.py`, `scripts/phase9_low_p_check.py`, `logs/experiment_log.md`.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch21.py` (32 checks, all PASS on 2026-11-26; deterministic, a few seconds; output saved next to the script). The
script was written before the text. Hand predictions that held:
- (21.1) examples; Clopper–Pearson vs SciPy; the coverage pattern and Wilson's dip;
- that no script uses Clopper–Pearson;
- E9.1's 12 bound p-values and Wilson contacts, and its 6 Fisher p-values; the Fisher normal approximation;
- the Bonferroni numbers (after one correction);
- E3.2's table from the raw counts; the union bound of about 1.1% and the simulated false-alarm rate below 2%; the power arithmetic;
- E9.1's fault counts, the recursion, the recomputed bounds, the widths, the dominance of pairs;
- (21.6); the exercise values.

Wrong at first and corrected after computing:
1. the exact family-wise error (0.00996; it is 0.00995);
2. the follow-up example (I wrote 0.038 and 0.0084; the tails are 0.0118 for 7 and 0.0032 for 8 misses);
3. the Poisson approximation to the fault tail (I expected agreement within 2%; it is 8.7% too large).

A bug in my own check: a tolerance tighter than the agreement of two exact tail sums at $n = 4\times10^8$. The coverage values at $n = 1000$ were computed, not predicted.

| Item | How checked | Result |
|---|---|---|
| D.1 relative precision | arithmetic, CSV | PASS |
| D.2 Clopper–Pearson vs SciPy; exact coverage (six cases); usage in the scripts | SciPy, enumeration, file search | PASS |
| D.3 E9.1 range p-values (12), Wilson contacts | SciPy, `evaluate_bounds`, CSV | PASS |
| D.4 Fisher (6 pairs) vs SciPy; normal approximation | SciPy | PASS |
| D.5–D.6 Bonferroni, family-wise error, follow-up examples, E9.1 trigger | arithmetic, `stats` | PASS |
| D.7 E3.2 table; false-alarm union bound; simulation of 6,000 calibrations; power | CSV, SciPy, NumPy | PASS |
| D.8 fault counts; recursion vs repository; Poisson comparison; bounds recomputed; widths; term sizes | `decoders` functions, own code | PASS |
| D.9 (21.6) and E9.1's expected failures; exercises (incl. 21.11's $X$-basis fault sets) | arithmetic, `decoders` | PASS |
| (21.1)–(21.6), the inequality behind (21.3) | by hand | DERIVED |
