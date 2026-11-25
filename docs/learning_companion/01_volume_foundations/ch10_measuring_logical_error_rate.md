# Chapter 10. Measuring a Logical Error Rate: From Exact Counting to Monte Carlo (Experiment E4.1, Read Critically)

*Volume I, Chapter 10. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 4–6 hours.
Target levels: L3 (explain how the repository computes and samples logical error rates) and L4 (judge what E4.1 and
E4.2 do and do not establish). This chapter closes Volume I.*

*Section numbering.* The syllabus outline numbers this chapter's topics 10.1–10.7; here they are D.1–D.7 in the same
order, so "Chapter 10 §10.4" in earlier chapters means section D.4 below.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Derive** the exact logical error rate of a small code under any independent single-qubit Pauli channel from its
   failing patterns, and explain how `StabilizerCode.exact_logical_error_rate` organises that sum.
2. **Explain** the two simulation routes of E4.1 ("simulation" and "fast"), what each one tests, and why some
   agreements are *independent* checks and others are not.
3. **Choose** a number of shots for a target precision, and explain E4.1's "about 1000 failures" rule.
4. **Explain** an exact binomial p-value, why E4.1 compares p-values with $0.01/29$ (Bonferroni), and what its follow-up
   rule about interval misses does.
5. **Read** every row of E4.1's table and both panels of its figure, and explain the two interval misses.
6. **Explain** how the unplanned recheck E4.2 was designed and why its result is convincing.
7. **State** precisely what E4.1 shows and does not show, using the evidence labels of the project.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Binomial distribution; $\hat p = k/n$; standard error; relative error $\approx 1/\sqrt k$ | Chapter 1 §D.2, §D.5–D.6 | D.3 |
| Wilson interval; "interval miss" vs "disagreement" | Chapter 1 §D.7; Chapter 7 Example 7.5 | D.4, D.5 |
| Probability of a pattern under independent Pauli noise | Chapter 7 (7.3) | D.1 |
| Failure rule (8.5), failing counts $(0, 6, 18, 24)$, (8.7), (8.9) | Chapter 8 | D.1, D.5 |
| Shor code failing counts $N_w$, (9.6), break-even 0.1049 | Chapter 9 | D.1, D.5 |
| Union of events, $\Pr(A \cup B) \le \Pr(A) + \Pr(B)$ | Chapter 1 §D.1 (product rule; the union bound is derived in D.4 here) | D.4 |

No QFF material is needed for this chapter.

## C. Motivation and intuition

Chapters 8 and 9 produced formulas: $3p^2 - 2p^3$, $2p - 2p^2 + \frac89p^3$, and a polynomial with ten coefficients for
the Shor code. How do we know they are right? And how do we know the *code* that computes them is right?

The project's answer, in Phase 4, has a pattern you will meet again in every later phase:

1. **Predict before running.** Derive (or enumerate) the logical error rate exactly, and write the prediction into
   the experiment script *before* the first run (`scripts/phase4_logical_error.py`: "Everything in this block was
   fixed BEFORE the first real run").
2. **Measure in more than one way.** Estimate the same quantity by Monte Carlo, once with a route that shares nothing
   with the prediction (every shot on the statevector simulator) and once with a fast route that can reach small $p$.
3. **Judge with a rule fixed in advance.** Decide *before* seeing the data what would count as disagreement, so that
   the conclusion cannot be bent to fit the result.
4. **Follow up honestly.** If something looks odd, even when the rule does not require it, recheck it with a design
   written down before the recheck runs, and report the outcome whichever way it goes.

This chapter explains each step for experiment E4.1 and its recheck E4.2. One question deserves an answer up front:
*why simulate at all, if we have an exact formula?* Two reasons. First, the simulation checks the *software* that
produced the formula, by an independent route. Second, exact enumeration lists $4^n$ Pauli strings. That is 64 for the
three-qubit code and 262,144 for the Shor code, but $4^{17} \approx 1.7\times10^{10}$ for the smallest surface code of
Phase 7 and astronomically more beyond. For the codes the project cares about most, Monte Carlo is the *only* route,
and Phase 4 is where the project learned to trust it.

## D. Formal theory

### D.1 The exact rate from failing patterns

**Setting (code capacity).** A code on $n$ qubits; every qubit independently receives one Pauli from the same channel
$(p_I, p_X, p_Y, p_Z)$; perfect syndrome measurement and lookup decoding. Each Pauli string $E$ either fails or not
(Chapter 8 §D.3), so

$$
P_L = \sum_{E \text{ fails}} \Pr(E), \qquad
\Pr(E) = p_X^{\,n_X(E)}\, p_Y^{\,n_Y(E)}\, p_Z^{\,n_Z(E)}\, p_I^{\,n - n_X - n_Y - n_Z},
\tag{10.1}
$$

where now $n_X(E)$, $n_Y(E)$, $n_Z(E)$ count the letters $X$, $Y$, $Z$ in $E$ (letters, not "parts"). The product form is
the independence of the qubits (Chapter 1, product rule; Chapter 7 (7.3)).

**Grouping into classes.** $\Pr(E)$ depends only on the triple $(n_X, n_Y, n_Z)$. So instead of summing over failing
strings one by one, group them: let $m(n_X, n_Y, n_Z)$ be the number of failing strings with those letter counts. Then

$$
P_L = \sum_{(n_X, n_Y, n_Z)} m(n_X, n_Y, n_Z)\; p_X^{\,n_X} p_Y^{\,n_Y} p_Z^{\,n_Z} p_I^{\,n - n_X - n_Y - n_Z} .
\tag{10.2}
$$

This is exactly what the repository does. The constructor of `StabilizerCode` computes the classes once
(`_group_failing_patterns`), and `exact_logical_error_rate(channel)` evaluates (10.2) with `math.fsum` (an accurate
floating-point sum):

```python
def exact_logical_error_rate(self, channel):
    p_i, p_x, p_y, p_z = (channel[letter] for letter in noise.LETTERS)
    return math.fsum(
        m * p_x**nx * p_y**ny * p_z**nz * p_i ** (self.n - nx - ny - nz)
        for (nx, ny, nz), m in self._fail_classes)
```

For the three-qubit code, 15 of the 20 possible triples with $n_X + n_Y + n_Z \le 3$ contain failing strings (48 strings
in total), and the 5 that do not are $(0,0,0)$, $(1,0,0)$, $(0,0,2)$, $(0,1,1)$, $(1,0,2)$, the only letter combinations
that rule (8.5) lets through (verified).

**Depolarizing noise collapses the classes to weights.** When $p_X = p_Y = p_Z = p/3$, the probability depends only on
the weight $w = n_X + n_Y + n_Z$, and (10.2) becomes the formula used in E4.1's plan:

$$
P_L(p) = \sum_{w=0}^{n} N_w \left(\frac p3\right)^w (1-p)^{n-w}, \qquad N_w = \text{number of failing strings of weight } w .
\tag{10.3}
$$

$N = (0, 6, 18, 24)$ gives (8.9) and the ten Shor counts give (9.6) (both checked against the library).

**Why the class form is needed.** For a channel that is *not* symmetric, (10.3) is wrong but (10.2) still works. Example
(verified by brute force over all 64 strings): the three-qubit code under $(p_X, p_Y, p_Z) = (0.01, 0.01, 0.08)$, a
channel biased towards phase flips, has $P_L = 0.2249$. Almost all of it, $0.2243$, is the probability of an odd number
of Z parts, $(1 - (1 - 2\cdot0.09)^3)/2$ by (8.8), because the code cannot see any of them. The same code under bit flips
of the same total strength would do excellently. A code's quality depends on the noise, and the class form is what lets
the repository compute that dependence exactly.

**Exactness and its limits.** (10.2) is exact for the model, so the project labels these numbers DERIVED (for $N_w$
derived by hand) or computed by exhaustive enumeration. Its cost is $4^n$ strings at construction time: fine for $n = 9$,
impossible for the surface code. That is the boundary between Volume I and Volume III.

### D.2 Two ways to simulate, and what each one checks

E4.1 estimates each rate by Monte Carlo (Chapter 1 §D.5): run $n$ independent *shots*, count failures $k$, estimate
$\hat p = k/n$. A shot can be run in two ways (both in `src/qec/codes.py`):

**The "simulation" route** (`codes.count_failures_by_simulation`). For each shot:

1. draw a *random* single-qubit state $|\psi\rangle$ (`codes.random_qubit_state`) and encode it with the code's circuit;
2. sample one Pauli per qubit from the channel and apply it to the state vector;
3. measure every stabilizer on the state vector (`StabilizerCode.measure_syndrome`, which uses `pauli.measure_pauli`);
4. look up and apply the correction;
5. count a failure if the fidelity $|\langle\psi_L|\phi\rangle|^2$ between the encoded original and the result is below
   $1 - 10^{-9}$.

**The "fast" route** (`StabilizerCode.sample_failures`). Sample the Pauli pattern only, as letter codes, and decide
failure with the algebraic rule of Chapter 8 §D.3 (`failures`: residual anticommutes with a logical operator). No
state vector is ever built. Patterns are processed in batches of up to 500,000 rows.

**Why a random stored state?** A logical error does not always change a *particular* state. $\bar X = $ `XXX` leaves
$|{+}_L\rangle = (|000\rangle + |111\rangle)/\sqrt2$ unchanged, and $\bar Z = $ `ZII` leaves $|0_L\rangle$ unchanged (both
verified). A simulation that always stored $|0\rangle$ would miss every logical Z and report a rate that is too low.
With a random state, every non-trivial logical operator changes the state, so the fidelity drops below 1 with
probability 1. (In 2000 random states the largest fidelity after a logical error was 0.99981, comfortably below the
$1 - 10^{-9}$ cut; verified.) The project lists this as a pitfall (`docs/study/phase4.md`, "A logical X is invisible on
|+>").

**What each route checks.** This is the most important idea of the chapter:

| Arm | Code, noise | Route | Prediction comes from | Agreement checks |
|---|---|---|---|---|
| A | 3-qubit, bit flip | simulation | $3p^2 - 2p^3$, derived by hand | encoder, measurement, table, formula: **independent** |
| B | 3-qubit, bit flip | fast | $3p^2 - 2p^3$, derived by hand | failure rule and sampler against a hand formula: **independent of the rule** |
| C | Shor, depolarizing | fast | $N_w$ from the library's own failure rule (only $N_1, N_2$ by hand) | sampler and bookkeeping only: **not** a check of the decoder |
| D | Shor, depolarizing | simulation | same $N_w$ | decoder and failure rule against the state vector: **independent** |
| E | 3-qubit, depolarizing | fast | $N_w$ (in the plan only $N_1 = 6$ by hand; now all four in Chapter 8) | sampler and bookkeeping: **not** a check of the decoder |

The script's own docstring says this ("for arms C and E agreement checks the sampling, not the decoder"). Agreement
between two numbers produced by the *same* rule cannot reveal an error in that rule. Arms A and D can, and the tests
add exhaustive comparisons of the two routes: all 64 patterns of the three-qubit code
(`test_failure_rule_matches_simulation_for_every_three_qubit_error`) and all errors of weight 1 and 2 plus 150 random
ones for the Shor code (`test_failure_rule_matches_simulation_for_the_shor_code`). This chapter's script adds one more
small comparison: on 300 identical sampled depolarizing errors at $p = 0.2$, the two routes agree shot by shot.

**Why have the fast route at all?** Cost. A statevector shot of the Shor code manipulates $2^9 = 512$ amplitudes and
measures eight stabilizers. The fast route decides a shot with a few bit operations. At $p = 0.005$, the Shor code fails
about once in 3,100 shots, so 1000 failures need about 3 million shots: feasible on the fast route, slow on the
simulation route.

### D.3 Choosing the number of shots

From Chapter 1 (1.9)–(1.10): with $k$ failures, the relative standard error of $\hat p$ is about $1/\sqrt k$. E4.1's rule for
the fast arms (fixed in advance):

$$
\text{shots} = \min\!\Big(2\times10^7,\ \max\!\big(10^6,\ \big\lceil 1000 / P_L^{\text{pred}} \big\rceil\big)\Big) .
\tag{10.4}
$$

So each point aims at about 1000 expected failures, a relative standard error of about $1/\sqrt{1000} \approx 3.2\%$, with
at least $10^6$ shots and at most $2\times10^7$. Reading the CSV (verified for every fast point):

- Only two points needed more than $10^6$: arm B at $p = 0.01$ ($P_L = 2.98\times10^{-4}$, so 3,355,705 shots) and arm C at
  $p = 0.005$ ($3.2031\times10^{-4}$, 3,121,996 shots). No point reached the cap.
- Every other fast point has $10^6$ shots, so most points have *far more* than 1000 failures (arm B at $p = 0.5$: 499,606
  failures, relative standard error 0.14%).
- The simulation arms use fixed counts: 150,000 shots (arm A) and 40,000 (arm D), chosen for running time.
- Every point in E4.1 has at least 1000 failures (the smallest is 1002); total 26,347,701 shots, of which 870,000 went
  through the statevector simulator.

**Why a target number of failures, not of shots?** Because precision is governed by $k$, not by $n$. A fixed
$10^6$ shots would give 320 failures at $p = 0.005$ for the Shor code (relative error 5.6%) and 471,000 at $p = 0.3$ (0.15%).
Aiming at a fixed $k$ gives every point about the same *relative* precision, which is what a log-scale plot shows.

### D.4 Pass rules fixed in advance: exact p-values, Bonferroni, and the follow-up rule

**The question for each point.** "Is the observed count $k$ consistent with the predicted probability $P_L$?" Under the
prediction, $k$ is Binomial($n$, $P_L$) (Chapter 1 §D.2).

**Exact two-sided p-value.** `stats.binomial_two_sided_p_value(k, n, p)` returns

$$
\text{p-value} = \min\Big(1,\ 2\min\big(\Pr(X \le k),\ \Pr(X \ge k)\big)\Big), \qquad X \sim \text{Binomial}(n, P_L) .
\tag{10.5}
$$

In words: *if the prediction were exactly right, how often would a count at least this far out on the same side occur,
doubled to cover both sides?* A small p-value means "surprising if the prediction is right". It is **not** the
probability that the prediction is wrong. "Exact" means it uses binomial tail sums (computed in `stats.binomial_tail`
and `stats.binomial_cdf`), not a normal approximation. Example, arm C at $p = 0.005$: $n = 3{,}121{,}996$, $P_L = 3.2031\times10^{-4}$,
expected count $1000.0$, observed 1102. $\Pr(X \ge 1102) = 0.00078$, doubled: $0.00156$ (verified; it is the CSV value). The
normal approximation, $z = (1102 - 1000)/\sqrt{1000(1 - 3.2\times10^{-4})} = 3.23$, would give $0.00125$: close, but the exact
value is the one the project uses.

**Many points, one rule: Bonferroni.** E4.1 tests 29 points. Even if every prediction were perfect, some p-values would
be small by chance. If each point were declared a disagreement at p-value $< 0.01$, the chance of *at least one* false
alarm among 29 independent points would be $1 - 0.99^{29} = 25.3\%$ (verified). So the rule uses a stricter cut-off per
point:

$$
\text{a point disagrees if its p-value} < \frac{\alpha}{m} = \frac{0.01}{29} = 3.45\times10^{-4} .
\tag{10.6}
$$

*Why this works (DERIVED).* For a correct prediction, the chance that one point's p-value falls below a cut-off $c$ is
at most $c$ (that is what a p-value means; for a discrete test it is "at most", not "exactly"). The chance that *some*
point does is at most the sum of the individual chances, by the union bound
$\Pr(A_1 \cup \dots \cup A_m) \le \Pr(A_1) + \dots + \Pr(A_m)$, so at most $m \cdot \alpha/m = \alpha = 1\%$. No independence is
needed. (For 29 independent points the exact value is $1 - (1 - 0.01/29)^{29} = 0.995\%$; verified.) This is the
**Bonferroni correction**; Chapter 21 treats multiple comparisons properly. The verdict is PASS if no point disagrees.

**The follow-up rule.** A PASS says no point is *grossly* off. A subtler warning sign would be too many moderate misses.
For each point with a random outcome, the 95% Wilson interval should miss the prediction about 5% of the time
(Chapter 1 §D.7). Treating the 29 misses as independent with probability 0.05 each, the number of misses is roughly
Binomial(29, 0.05), with mean 1.45. The rule (`experiment.summarise`): if the chance of seeing at least the observed
number of misses is below 1%, replicate the run with seed + 1. With 29 points this would fire at 6 or more misses
(chance 0.0027; 5 or more has chance 0.0136, which is above 1%). (Verified.)

**Why fix rules in advance?** Because after seeing data, it is always possible to find a rule that makes the data look
good, or bad. Writing the rule first, and recording it in a committed file (the plan is in the script's docstring at
commit `3c5da78`, before the run), turns "it looks fine to me" into a test that could have failed. This is the habit
Chapter 7 met in E3.1 and E3.2, and that Volume III relies on for Phases 9 and 10.

### D.5 Reading E4.1's table and figure

**The verdict (SIMULATED; `results/phase4_logical_error.json`, `summary`).** 29 points, 26,347,701 shots, seed 20261111,
commit `3c5da78`, Python 3.14.7, numpy 2.5.4. No point disagrees (smallest p-value 0.00156, above $3.45\times10^{-4}$):
**PASS**. Two of 29 intervals miss (1.45 expected; chance of 2 or more 0.429): the follow-up rule does not fire.

**Deviations in standard errors** ($z = (\hat p - P_L)/\sqrt{P_L(1-P_L)/n}$, the quantity in the figure's lower panels;
recomputed from the CSV together with all 29 intervals and p-values):

| Arm | $p$ values | $z$ |
|---|---|---|
| A | 0.05, 0.1, 0.2, 0.3, 0.5 | $-0.02$, $0.25$, $1.31$, $1.36$, $0.81$ |
| B | 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5 | $0.06$, $-0.55$, $-0.38$, $0.15$, $-1.45$, $-0.12$, $-0.79$ |
| C | 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3 | $\mathbf{3.23}$, $-1.26$, $1.67$, $-0.14$, $0.44$, $0.62$, $-0.13$ |
| D | 0.05, 0.1, 0.2 | $-0.33$, $\mathbf{1.99}$, $0.16$ |
| E | 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3 | $-1.49$, $0.65$, $1.21$, $-0.40$, $-0.78$, $-0.28$, $-0.73$ |

What a statistician looks for, and finds:
- **Scatter of the right size.** 27 of 29 values lie within $\pm1.96$; two lie outside (3.23 and 1.99). For 29 points about
  1.45 are expected outside. Fine.
- **No systematic sign.** 14 positive, 15 negative. A bug that biased every rate upward would show up as mostly
  positive values.
- **No trend with $p$.** No arm drifts from negative to positive across its row.

**The two interval misses.**
1. *Arm C, $p = 0.005$* ($z = 3.23$, p-value 0.00156). The most extreme point of the run. It passes the rule (it is above
   $3.45\times10^{-4}$), and by the follow-up rule no replication is required. But the chance that the *smallest* of 29
   p-values is this small, if everything is right, is about $1 - (1 - 0.00156)^{29} = 4.4\%$ (the log quotes this; verified).
   That is unusual but not alarming, and it is also the point that tests the $13p^2$ behaviour of Chapter 9 most directly,
   at the smallest $p$. Its neighbours do not lean the same way ($p = 0.01$: $-1.26$; $p = 0.02$: $+1.67$). The project
   rechecked it anyway (D.6).
2. *Arm D, $p = 0.1$* ($z = 1.99$, p-value 0.048): 3988 failures in 40,000 statevector shots, $\hat p = 0.0997$, against
   $0.09676$. A borderline miss of exactly the kind expected about once in 20.

**Figure** `figures/phase4_logical_error.png`, read panel by panel:
- *Top left* (three-qubit code): log-log axes, physical $p$ against logical error rate per shot. Grey line: no code
  ($P_L = p$). Blue line and points: bit-flip noise, (8.7); slope 2 at small $p$, below the grey line until $p = 0.5$. Orange:
  depolarizing noise, (8.9); slope 1, *above* the grey line everywhere. Rings: arm A (every shot simulated); dots: arms B
  and E. The error bars are smaller than the dots.
- *Top right* (Shor code): green line (9.6) and points, crossing the grey line at the vertical marker "equal at
  p = 0.105", the break-even (9.7). Slope 2 at small $p$: the code is quadratic, as distance 3 requires.
- *Bottom panels*: the $z$ values of the table, with the band $[-1.96, 1.96]$ shaded ("about 95% of points should fall in
  the shaded band"). The Shor panel shows the two points outside the band (3.23 at the far left, 1.99 as a ring at
  $p = 0.1$).
- *Caption line*: the verdict and the miss count, printed from the JSON, so the figure cannot disagree with the data.

**Evidence labels for the claims E4.1 supports.**
- "The three-qubit code's logical error rate under bit flips is $3p^2 - 2p^3$": DERIVED (Chapter 8), confirmed by exact
  enumeration, and SIMULATED through the state vector (arm A).
- "The Shor code's rate under depolarizing noise is (9.6)": $N_0$–$N_2$ DERIVED, the rest computed by enumeration with
  the repository's decoder; SIMULATED through the state vector at three values of $p$ (arm D).
- "The three-qubit code is worse than no code under depolarizing noise": DERIVED for all $p < 3/4$ (Chapter 8 (8.10));
  SIMULATED at seven values of $p$ (arm E, via the shared rule).
- "Break-even of the Shor code at 0.1049": DERIVED from the exact formula; not a sampled number.

### D.6 The E4.2 recheck: how a suspicious point was handled

**The situation.** The rules said PASS and required nothing more. The most extreme point (C, $p = 0.005$) was 3.2 standard
errors high, at the most informative place. Two wrong reactions are tempting: ignore it ("the rule passed"), or quietly
rerun until it looks better. The project did neither.

**The design, written and committed before the run** (`logs/experiment_log.md`, entry E4.2: "This entry is committed
before the run"):
- one point, Shor code, depolarizing, $p = 0.005$, fast route, **60,000,000 shots** (about 19 times E4.1's), new seed
  stream `default_rng([20261111, 4, 99])`, on the unchanged library code;
- prediction $3.20308\times10^{-4}$, so about 19,218 failures expected with standard deviation about 139;
- a quantitative reason for the size: if the true rate were 10% above the prediction (what the E4.1 point suggested),
  the count would be about 14 standard deviations high, impossible to miss;
- **decision rule:** p-value below 0.01 means the discrepancy is real and Phase 4 is marked INCOMPLETE until explained;
  otherwise the E4.1 point is attributed to chance.

**The result (SIMULATED; `results/phase4_recheck_shor_p0005.csv`, commit `d49f816`, library unchanged since `3c5da78`).**
19,169 failures against 19,218.5 expected: $z = (19169 - 19218.5)/138.6 = -0.36$, exact p-value 0.725 (all recomputed;
verified). The 95% Wilson interval $[3.1499, 3.2404]\times10^{-4}$ reaches only 1.2% above the prediction and 1.7% below.
By the rule fixed in advance, the E4.1 point is attributed to chance, and a 10% excess is excluded.

**Why this is convincing, and one subtlety.**
- *Power.* The recheck could have detected the effect it was looking for many times over (14 standard deviations).
  A recheck too small to detect anything would prove nothing.
- *Independence.* New random numbers; the same model, prediction and code. So it tests "was it chance?", not "is the
  model right?" (that is what arms A and D do).
- *Regression to the mean.* A point chosen *because* it was the most extreme of 29 will usually look less extreme when
  repeated, even if nothing is wrong. Among 29 independent standard normal values, the largest $|z|$ has a median of about
  2.3, and it exceeds 3.23 about 3.5% of the time (simulated here with 200,000 sets of 29; verified). So the E4.1 point
  was somewhat unusual, and E4.2 is exactly what chance predicts. The protection against fooling yourself in such
  post-hoc checks is the same as before: fix the rule first, and report the result whichever way it comes out. The log
  says so explicitly ("It is reported whichever way it came out").
- *Do not pool after the fact to make a point disappear.* Adding E4.1's point to E4.2's 60 million shots gives
  $z = 0.37$ (computed here for illustration only). The project did not do this, and should not: the recheck's rule
  was about the new data alone.

### D.7 What E4.1 does and does not show

**It shows (SIMULATED, under the stated model):**
- The repository's statevector simulator, encoders, stabilizer measurements and lookup tables reproduce the derived
  logical error rates of the three-qubit code under bit flips and of the Shor code under depolarizing noise (arms A, D).
- The fast route samples correctly and agrees with the exact rates at 21 points, including small $p$ (arms B, C, E).
- Together with the exhaustive tests, the algebraic failure rule is the same thing as "compare the recovered state with
  the original" for these codes.
- The qualitative picture of Chapters 8–9: the three-qubit code helps against bit flips and hurts under depolarizing
  noise; the Shor code helps below $p = 0.1049$; distance 3 shows as slope 2.

**It does not show:**
- **Anything about hardware.** Every number is a property of a mathematical model (`docs/noise_models.md`: "None of it
  is a measurement of real hardware").
- **Anything about noisy syndrome measurement.** Code capacity assumes perfect checks (Chapter 8 §D.4). With faulty
  ancillas the Shor code does much worse, and nothing here estimates by how much.
- **Anything about larger codes or other decoders.** The lookup table enumerates $4^n$ strings; it is a Phase 4 tool only.
- **That the decoder is "optimal".** It is minimum-weight with a fixed tie-break; Chapter 9 showed that other choices
  (separate X/Z) change the numbers, and Chapter 8 that a different tie-break can be disastrous under biased noise.
- **Novel science.** The results reproduce textbook facts. Their value is that they validate the project's software
  and statistics, which later phases build on. (This is how the project itself describes Phase 4.)

**Three kinds of correctness, kept apart** (master prompt §3; Volume III makes this systematic):
*computational reproducibility* (rerunning the script gives the same numbers: seeds and commits are recorded; not rerun
for this book), *software correctness* (the code implements the model: supported by arms A and D and the tests), and
*agreement with theory* (the model's predictions match the derivations: Chapters 8–9). None of these is *physical
validity*, which E4.1 does not address.

## E. Worked examples

### Example 10.1 (introductory): planning a point from scratch

You want to measure the Shor code at $p = 0.02$ with about 3% relative precision.
- Prediction (9.6): $P_L = 4.905\times10^{-3}$ (the CSV's `expected`).
- Target $k \approx 1000$, so shots $\approx 1000/0.004905 = 203{,}900$. Rule (10.4) raises this to $10^6$, which gives about
  4,905 expected failures and a relative standard error of $1/\sqrt{4905} = 1.4\%$.
- E4.1 observed 5,022 failures in $10^6$ shots: $z = (5022 - 4905.4)/\sqrt{4905.4\times0.9951} = 1.67$, p-value 0.097. Inside
  its 95% interval; consistent.

### Example 10.2 (project-related): the same count judged three ways

Arm D, $p = 0.1$: 3988 failures in 40,000 shots, prediction 0.096755.
1. *Interval:* the 95% Wilson interval $[0.09680, 0.10267]$ just misses 0.096755. "Interval miss."
2. *Point p-value:* 0.048. Below 0.05, far above the Bonferroni cut $3.45\times10^{-4}$. "Does not disagree."
3. *Run level:* one of two misses among 29 points; chance of $\ge 2$ misses is 0.43. "No follow-up."

All three statements are true at once. Which one matters was decided *before* the run: the Bonferroni rule for the
verdict, the miss count for the follow-up. This is the same lesson as Chapter 7, Example 7.5.

### Example 10.3 (computational): exact versus sampled for a biased channel

Run from the repository root (real output, 2026-11-25; the sampled count uses seed 5):

```python
import numpy as np
from qec import codes, noise, stats

three = codes.three_qubit_code()
ch = noise.pauli_channel(p_x=0.01, p_y=0.01, p_z=0.08)
exact = three.exact_logical_error_rate(ch)                       # class sum (10.2)
k = three.sample_failures(ch, 200_000, np.random.default_rng(5))  # fast route
print(round(exact, 6), k, round(k / 200_000, 5), stats.binomial_two_sided_p_value(k, 200_000, exact) > 0.05)
# 0.224908 44961 0.22481 True
```

The sampled rate $0.22481$ agrees with the exact class sum $0.224908$ (p-value 0.91). Note the three steps of this chapter
in miniature: an exact prediction (D.1), a fast-route estimate (D.2), and a judgement (D.4). What it cannot show is that
the failure rule itself is right, because both numbers rely on it (arms C and E again). This example is re-run by the
verification script.

## F. Visual summary

```
 PREDICT (before running)                 MEASURE (two routes)                      JUDGE (rules fixed first)
   exact P_L = Σ_classes m · p_X^a p_Y^b     simulation: random |ψ>, encode,            p-value = 2·min(P(X≤k), P(X≥k))
               p_Z^c p_I^(n−a−b−c)            error, measure checks, correct,           disagree if p < 0.01/29
   depolarizing: Σ_w N_w (p/3)^w (1−p)^(n−w)  fidelity < 1 − 1e−9 → failure             PASS = no point disagrees
   cost: 4^n strings (fine for n ≤ ~10)      fast: sample pattern, failure rule         follow-up if #misses too many
                                             shots ≈ 1000 / P_L  (3% rel. error)         (≥ 6 of 29)

 WHAT AGREES WITH WHAT                                   E4.1 → E4.2
   arm A, D: simulation vs derived/enumerated  INDEPENDENT     C, p = 0.005: z = 3.23 (passes the rule)
   arm B:    fast vs hand formula              independent     recheck, design committed first: 6e7 shots
   arm C, E: fast vs counts from the same rule NOT independent  19,169 vs 19,218.5 → z = −0.36 → chance
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Exact rate, classes | `StabilizerCode.exact_logical_error_rate`, `_group_failing_patterns` (`src/qec/codes.py`) | (10.2) |
| Failing counts by weight | `StabilizerCode.count_failing_patterns_by_weight` | (10.3) |
| Simulation route | `codes.count_failures_by_simulation`, `codes.random_qubit_state`, `StabilizerCode.recover` | D.2 |
| Fast route | `StabilizerCode.sample_failures`, `failures`; `noise.sample_codes` | D.2 |
| Point evaluation | `experiment.evaluate_point` (rate, Wilson interval, p-value, inside/outside) | D.4 |
| Run verdict and follow-up rule | `experiment.summarise` | D.4 |
| Saving and reading results | `experiment.write_results`, `experiment.read_results`; provenance from `provenance.run_metadata` | D.5 |
| p-value, tails, intervals | `stats.binomial_two_sided_p_value`, `binomial_tail`, `binomial_cdf`, `wilson_interval` | D.4 |
| Experiment script | `scripts/phase4_logical_error.py` (plan in the docstring; `--plot-only` redraws the figure from saved results) | |
| Data and figure | `results/phase4_logical_error.csv`, `results/phase4_logical_error.json`, `figures/phase4_logical_error.png` | D.5 |
| Recheck | `results/phase4_recheck_shor_p0005.csv` and `.json`; the code is in the log entry | D.6 |
| Log | `logs/experiment_log.md`: E4.1, E4.2, "Phase 4 summary" | |
| Tests of the two routes | `tests/test_codes.py`: `test_failure_rule_matches_simulation_for_every_three_qubit_error`, `test_failure_rule_matches_simulation_for_the_shor_code`, `test_vectorised_failures_match_the_one_at_a_time_rule`, `test_sampled_failures_agree_with_the_exact_rates`, `test_every_shot_through_the_simulator_agrees_with_3p2_minus_2p3`, `test_negative_controls` | |

**Annotated `experiment.summarise`** (the parts used here):

```python
threshold = family_alpha / len(rows)                               # 0.01 / 29          (10.6)
for row in rows:
    row["disagrees"] = bool(row["p_value"] < threshold)            # per-point verdict
random_rows = [row for row in rows if 0.0 < row["expected"] < 1.0] # certain outcomes cannot miss by chance
misses = sum(not row["inside_wilson"] for row in random_rows)      # 95% Wilson misses
chance = stats.binomial_tail(misses, len(random_rows), 1 - confidence)   # P(>= misses) if each misses w.p. 5%
...
"follow_up_required": bool(chance < follow_up_below),              # replicate if below 1%
"verdict": "PASS" if disagreements == 0 else "FAIL",
```

Algorithmic purpose: turn 29 rows into one verdict by a rule that can be stated in a sentence. Scientific purpose: make
the judgement mechanical and recorded, so that it was fixed before the data existed.

## H. Common misconceptions

1. **"If we have an exact formula, simulation is pointless."** The simulation checks the software that produced the
   formula, by an independent route, and is the only route for large codes (C, D.2).
2. **"All five arms independently confirm the theory."** Arms C and E share the failure rule with their predictions
   (D.2).
3. **"More shots is always better."** Precision depends on the number of *failures*; the shots rule targets that (D.3).
4. **"A p-value of 0.0016 means a 0.16% chance the prediction is right."** It is the chance of so extreme a count *if*
   the prediction is right (D.4).
5. **"An interval miss is a failed test."** About 1 in 20 is expected; the run-level rule decides (D.4, Example 10.2).
6. **"With 29 points, use 0.01 for each."** That gives a 25% chance of at least one false alarm; Bonferroni divides by 29
   (D.4).
7. **"The recheck proves the code is correct."** It shows that one point's excess was chance. Correctness rests on
   arms A, D and the tests (D.6).
8. **"Rerunning a bad-looking point is cheating."** Rerunning *until it looks good* is. Rerunning once, with a stated
   rule and enough power, and reporting the outcome either way, is good practice (D.6).
9. **"E4.1 measured how good these codes are."** It measured how good they are *in a model*: code capacity, one round,
   perfect checks, lookup decoding (D.7).

## I. Exercises

Solutions: [solutions/ch10_solutions.md](solutions/ch10_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**10.1** Give two reasons why E4.1 simulates logical error rates that it can already compute exactly.

**10.2** Why does the simulation route store a *random* state instead of $|0\rangle$? Give an error that a simulation
storing $|0\rangle$ would miss.

**10.3** Explain in plain words what the p-value 0.048 of arm D at $p = 0.1$ means and what it does not mean.

**10.4** Why did E4.2 use 60 million shots rather than, say, another 3 million?

### Mathematical and computational

**10.5** For the three-qubit code and a general channel $(p_X, p_Y, p_Z)$, use rule (8.5) to write down which letter classes
$(n_X, n_Y, n_Z)$ succeed. Then compute $P_L$ for $(0.01, 0.01, 0.08)$ by hand to four decimals, and explain why it is so large.

**10.6** How many shots would the Shor code need at $p = 0.005$ for a relative standard error of 1%? Compare with E4.2.

**10.7** (a) Prove the union bound for two events, $\Pr(A \cup B) \le \Pr(A) + \Pr(B)$, from $\Pr(A\cup B) = \Pr(A) + \Pr(B) - \Pr(A\cap B)$.
(b) Use it to show that the Bonferroni rule (10.6) has at most a 1% chance of any false alarm. (c) Compute the exact
chance for 29 independent tests.

**10.8** For the follow-up rule with 29 points, compute $\Pr(\ge 2)$, $\Pr(\ge 5)$ and $\Pr(\ge 6)$ misses under
Binomial(29, 0.05), and confirm that the rule fires at 6.

**10.9** E4.2: verify the expected count, the standard deviation, $z$, and the claim "a 10% higher rate would be about 14
standard deviations high".

**10.10** Under the assumption that the 29 p-values are independent and uniform on $[0, 1]$, show that the chance that the
smallest is at most $c$ is $1 - (1 - c)^{29}$, and evaluate it at $c = 0.00156$. Why is "uniform" only approximately true
here?

### Project-related

**10.11** From `results/phase4_logical_error.csv`, recompute $z$ for arms C and D and identify the two interval misses.
Then recompute their p-values with `stats.binomial_two_sided_p_value`.

**10.12** Check that every fast point's `shots` follows rule (10.4). Which points are not at the $10^6$ floor, and why?

**10.13** Write a "Methods" paragraph (8–12 sentences) describing E4.1 for a project report. It must state the noise
model, rounds, decoder, metric, both routes, the shots rule, the seed, the pass and follow-up rules, and what was
independent of what.

### Substantial independent exercise

**10.14** *Your own pre-registered mini-experiment.* Study the Shor code under a channel biased towards phase flips:
$p_X = p_Y = 0.05p$, $p_Z = 0.9p$, at $p \in \{0.01, 0.05\}$.
(a) *Before running anything*, write a plan in the docstring of your own script (outside `src/`, e.g. in a folder of
your own): the exact predictions from `exact_logical_error_rate` with `noise.pauli_channel`, the shots (use rule (10.4)),
the seed, the method (fast route), and the pass rule (Bonferroni over your 2 points at family level 0.01).
(b) Run it and judge it by your rule.
(c) Explain, using the structure of the Shor code, why this biased noise gives a *higher* $P_L$ than depolarizing noise of
the same $p$.
(d) Say in two sentences what your experiment checks and what it cannot check (cf. arms C and E).

### Hints

- 10.2: which logical operator leaves $|0_L\rangle$ unchanged?
- 10.5: success needs $n_X + n_Y \le 1$ and $n_Y + n_Z$ even; list the triples. The odd-Z term dominates.
- 10.6: relative SE $\approx 1/\sqrt k$.
- 10.7(b): one event per point, "this point's p-value is below $0.01/29$".
- 10.9: standard deviation $\sqrt{nP_L(1-P_L)}$.
- 10.10: the smallest is $> c$ only if all 29 are.
- 10.12: the floor binds when $1000/P_L < 10^6$.
- 10.14(c): which layer of the Shor code protects against phase flips, and how many "votes" does it have? Count the
  weight-2 Z-only failures.

## J. Chapter summary

**Main concepts.**
- Exact rates come from failing patterns grouped by letter counts (10.2); under depolarizing noise this reduces to weight
  counts (10.3). Exact, but $4^n$ strings.
- Monte Carlo: simulation route (random state, full state vector, fidelity) and fast route (sampled pattern, failure
  rule). Only some arms are independent checks.
- Aim at a fixed number of failures (about 1000, 3% relative error), not shots.
- Judge with exact binomial p-values, a Bonferroni cut $0.01/29$, and a follow-up rule on the number of interval misses,
  all fixed in advance.
- E4.1: PASS, 2 of 29 misses. The extreme point was rechecked in E4.2 with a committed design and 60 million shots:
  chance.
- E4.1 validates software against a model; it says nothing about hardware or noisy checks.

**Important formulas.** (10.1)–(10.3) exact rates · (10.4) shots rule · (10.5) two-sided p-value · (10.6) Bonferroni.

**Key conclusions.** The Phase 4 numbers are trustworthy *as statements about the model*, because two independent routes
agree with derivations under rules fixed in advance, and the one odd point was rechecked properly.

**Connections.** Chapter 21 develops intervals, tests and multiple comparisons properly; Chapters 22–25 apply the same
habits to the surface-code experiments, where exact enumeration is impossible and only Monte Carlo remains.

**Readiness checklist (end of Volume I).**
- [ ] I can compute an exact logical error rate from failing counts, for depolarizing and for biased noise.
- [ ] I can say which arms of E4.1 are independent checks and why.
- [ ] I can choose a number of shots for a target precision.
- [ ] I can explain a p-value, Bonferroni, and the follow-up rule in my own words.
- [ ] I can walk someone through `figures/phase4_logical_error.png`.
- [ ] I can explain how E4.2 was designed and why its result settles the question.

**Volume I milestone** (SYLLABUS): you can derive the three-qubit code's logical error rate at a whiteboard, explain why
it fails under depolarizing noise, and walk someone through `figures/phase4_logical_error.png`. If you can tick the
checklists of Chapters 8–10, you have reached it.

## K. References

- Repository: `scripts/phase4_logical_error.py` (plan), `src/qec/experiment.py`, `src/qec/stats.py`, `src/qec/codes.py`,
  `logs/experiment_log.md` (E4.1, E4.2, Phase 4 summary), `docs/study/phase4.md`.
- C. E. Bonferroni (1936) is the usual attribution of the correction; the union bound itself is elementary probability.
  The attribution and the original reference are recalled, UNVERIFIED; any statistics textbook covers the method.
- For exact binomial tests and the Clopper–Pearson interval, see the references of Chapter 1 (Clopper and Pearson 1934;
  Brown, Cai and DasGupta 2001; bibliographic details in the bibliography).
- On pre-registration and "the garden of forking paths": A. Gelman and E. Loken (2013), "The garden of forking paths"
  (a widely circulated working paper). Recalled, UNVERIFIED; read it if you want the general argument for fixing rules
  in advance.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch10.py` (57 checks, all PASS on 2026-11-25; deterministic
with fixed seeds; output saved next to the script). The script was written before the text and reads E4.1's and
E4.2's CSV and JSON files directly. Its first run had 7 failures, all wrong hand predictions, each re-derived by hand
before the check was changed: the biased-channel rate (0.2249, not 0.2324; the odd-Z term alone is 0.2243); the number of
failing classes (15, not 16; the 5 succeeding classes were then listed by hand); the follow-up rule's tail
probabilities (0.0027 at 6 misses, 0.0136 at 5; a Poisson estimate gives 0.0037 and 0.016, consistent in size); two
rounded $z$-scores of arm C; the sign count (14 positive, not 13); the pooled $z$ (0.37, not 0.48); and the biased-Shor
predictions of Exercise 10.14 ($2.30\times10^{-3}$ and $4.60\times10^{-2}$; the leading term $27\cdot(0.9p)^2$ was then checked by
hand). On the second run one more guess failed, $\Pr(\ge5\text{ misses}) = 0.0136$ (guessed 0.0156), also re-derived
before the check was changed.

| Item | How checked | Result |
|---|---|---|
| (10.2) and classes; (10.3); biased channel | library vs brute force (64 and 262,144 strings) | PASS |
| Random-state argument; routes agree shot by shot (300 errors) | statevector | PASS |
| Shots rule for every fast point; totals; minimum count | CSV | PASS |
| (10.5) example; Bonferroni numbers; follow-up rule; 4.4% | `stats` + CSV/JSON | PASS |
| All 29 Wilson intervals, p-values and $z$; misses; signs | CSV | PASS |
| E4.2 numbers; pooled $z$; extreme-of-29 distribution (200,000 simulated sets) | CSV + `stats`; seeded simulation | PASS |
| Exercise answers 10.5, 10.6, 10.14 | script | PASS |
| Derivation of the Bonferroni bound | by hand | DERIVED |
