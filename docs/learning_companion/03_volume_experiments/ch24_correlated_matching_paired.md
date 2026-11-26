# Chapter 24. Correlated Errors, Correlated Matching and Paired Comparisons

*Volume III, Chapter 24. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 5–7 hours.
Target levels: L1 (say what correlated matching uses and what a control removes), L2 (derive McNemar's test and the delta-method interval for $R$) and L4
(judge whether a decoder comparison is fair and convincing).*

*Section numbering.* The syllabus outline numbers this chapter's topics 24.1–24.6; here they are D.1–D.6 in the same order. This chapter teaches the *methods* of
Phase 10. Chapter 25 reads the Phase 10 investigation itself critically (its plan, hypotheses H0–H5, the growth of $R$, the crossings). It leans on Chapter 7 §D.6 (Vol. I)
(the link inside $Y$), Chapter 19 §D.4 (PyMatching), Chapter 20 §D.4–D.5 (Stim's mechanisms; DEP and TWIN) and Chapter 21 (binomial tests, exact bounds).

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** how $Y$ errors link the $X$ and $Z$ decoding problems, and count the linked mechanisms in a small circuit.
2. **Describe** correlated matching as a two-pass method (as a black box), and explain how one fault can fool it while plain matching is never fooled by one.
3. **Derive** why comparing two decoders on the *same* shots is far more precise than comparing them on separate samples.
4. **Derive** McNemar's exact test from the binomial test, and apply it.
5. **Derive** the delta-method interval for the ratio $R$ of failure counts on paired shots, and check its coverage.
6. **Design** a control experiment that removes exactly one ingredient, and say what it can and cannot prove.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| $Y$ is both an $X$ and a $Z$ part; two-qubit depolarizing; the link | Chapter 7 §D.6 (Vol. I) | D.1 |
| Matching with PyMatching; plain MWPM decodes $X$ and $Z$ separately | Chapter 18 §D.5; Chapter 19 §D.4 | D.1, D.2 |
| Stim's independent mechanisms, $q_1$ (20.2); DEP, TWIN, Theorem 20.1 | Chapter 20 §D.4–D.5 | D.1, D.6 |
| Exact binomial test (21.2); exact fault-set bounds (21.5) | Chapter 21 §D.3, §D.8 | D.2, D.4, D.5 |
| Variance, covariance, a function of a random quantity | Chapter 1 §D.6 (Vol. I); new here: the delta method | D.3, D.5 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch24.py` from `results/phase10_exact.json`, `results/phase10_compare.csv` and the
repository's own circuits and decoders.

## C. Motivation and intuition

Plain matching solves two separate problems: one for $X$ errors (seen by the $Z$-type checks) and one for $Z$ errors (seen by the $X$-type checks). But under depolarizing noise a $Y$
error is *both*. If an $X$-type check next to a qubit fires, a $Y$ there becomes more likely than usual, and so does an $X$ part on that qubit. Plain matching throws that hint away.
**Correlated matching** tries to use it.

Does it help? Answering that needs three things:
1. A way to compare two decoders that is sensitive enough to see a 12% difference.
2. An honest measure of *how big* the difference is, with an interval.
3. A way to show that the difference is caused by the link and not by something else.

This chapter builds all three:
1. paired comparisons on the same shots;
2. the ratio $R$ with a delta-method interval;
3. a control experiment, TWIN, that removes the link and nothing else.

## D. Formal theory

### D.1 $Y$ errors link the $X$ and $Z$ problems

**One qubit (Chapter 7 §D.6 (Vol. I)).** Under DEP noise a data qubit gets $X$, $Y$ or $Z$ with probability $p/3$ each. The $X$ part ($X$ or $Y$) has probability $2p/3$. Given that it
is there, the qubit also has a $Z$ part with probability

$$
\Pr(\text{Z part}\mid\text{X part}) = \frac{\Pr(Y)}{\Pr(X \text{ or } Y)} = \frac{p/3}{2p/3} = \frac12 \quad(\text{DEP}),\qquad = \frac{2p}{3}\quad(\text{TWIN}). \tag{24.1}
$$

At $p = 0.01$ that is 0.5 against 0.0067: in DEP, seeing one kind of error makes the other kind about 75 times more likely than usual. (DERIVED.)

**In the circuit.** In Stim's error model a $Y$ on a data qubit is one mechanism that fires **both** $Z$-type and $X$-type detectors. For DEP at $d = 3$, $r = 3$ (verified):
- 18 of the 76 mechanisms are linked in this way, each with probability $q_1 = 3.3344\times10^{-4}$ at $p = 0.001$ (Chapter 20 (20.2)).
- The count is $9$ data qubits $\times$ 2 rounds. Before the first round no $X$-type detector exists yet (the data start in $\lvert0\rangle$), so that $Y$ looks like an $X$ and merges with it.
- And $76 - 18 = 58$ is exactly the number of TWIN's mechanisms, none of them linked.

Plain matching uses `decompose_errors=True` (Chapter 15 §D.6): every linked mechanism is split into its $Z$-type piece and its $X$-type piece, and the two pieces go into two
separate graphs. The link is lost.

### D.2 Correlated matching as a two-pass idea (black box)

PyMatching's correlated matching (`decoders.stim_matching(circuit, correlated=True)`, `decoders.predict(..., correlated=True)`) is described by its documentation as follows
(recalled from the study note; the reference behind it is Fowler (2013), arXiv:1310.0863, ID-checked; whether PyMatching implements exactly that paper is UNVERIFIED, open question A4):
1. Match as usual.
2. For every edge in the answer that is one piece of a linked mechanism, make the partner pieces cheaper.
3. Match again with the new weights. That answer is the prediction.

**One fault can fool it** (DERIVED by enumeration, E10.1; verified). Circuit-level noise, $d = 3$, $r = 3$, $Z$ basis, $p = 0.001$:
- *Plain matching* is fooled by **0** of the 219 single faults. That is what fault distance 3 promises for a good decoder.
- *Correlated matching* is fooled by **6** of them (4 of 221 in the $X$ basis). All six fire detectors of both types: the $X$-type detectors are what misleads the second pass.
- *Direction (computed, not predicted):* only **one** of the six actually flips the observable, and the decoder misses it. On the other **five** the decoder predicts a flip that did not happen.
  So the second pass can be misled in both directions.
- *Dependence on $p$:* the number depends on $p$, because the weights do: 6 at $p \le 0.003$, 2 at 0.004, 0 from 0.008 (E10.1 table; 2 at 0.004 verified).

**Consequence (DERIVED, leading order).** With failing single faults, the correlated decoder's rate has a term proportional to $p$; plain matching's starts at $p^2$ (Chapter 21 §D.8). So at small
enough $p$ the correlated decoder **must** lose at $d = 3$:

$$
P_L^{\text{corr}} \approx \alpha\,p + \beta\,p^2,\qquad P_L^{\text{plain}} \approx \gamma\,p^2 \quad\Rightarrow\quad R = \frac{P_L^{\text{plain}}}{P_L^{\text{corr}}} \to 0 \text{ as } p \to 0 . \tag{24.2}
$$

At $p = 0.001$ the six faults carry probability $\sum p_i = 4.00\times10^{-4}$. The probability that exactly one of them happens and nothing else is $3.37\times10^{-4}$ (verified; E10.1's
`probability_1`). That alone is almost half of plain matching's whole failure rate ($7.6\times10^{-4}$). E10.1 measured $R = 0.68$ there (Chapter 25).

### D.3 Paired designs, and why they are powerful

Decode the **same** shots with both decoders. Each shot falls into one of four cells:

| | correlated right | correlated wrong |
|---|---|---|
| **plain right** | (no information) | $c$ = only correlated fails |
| **plain wrong** | $b$ = only plain fails | $a$ = both fail |

`decoders.count_paired_failures` returns exactly these counts. Plain fails $a + b$ times, correlated $a + c$ times.

**Why pairing helps (DERIVED).** Let $\pi_a, \pi_b, \pi_c$ be the cell probabilities per shot. For $n$ shots and small $\pi$'s, the counts are nearly independent Poisson, so
$\operatorname{Var}(a+b) \approx a + b$, $\operatorname{Var}(a+c) \approx a + c$, and $\operatorname{Cov}(a+b, a+c) \approx \operatorname{Var}(a) \approx a$. Hence

$$
\operatorname{Var}\big((a+b) - (a+c)\big) \approx (a+b) + (a+c) - 2a = b + c . \tag{24.3}
$$

The $a$ shots on which both fail cancel. With two *separate* samples there is no covariance, and the variance is $(a+b) + (a+c)$.

**E10.1 example** (DEP, $Z$, $p = 0.001$, $1.06\times10^8$ shots; verified): $a = 8{,}041$, $b = 2{,}035$, $c = 934$.
- *Paired:* the standard error of $\log R$ is 0.00573 ((24.5) below).
- *Separate samples of the same size:* $\sqrt{1/(a+b) + 1/(a+c)} = 0.0145$, **2.53 times larger**.
- *Cost:* matching the paired precision with separate samples would need $2.53^2 = 6.4$ times the shots.

This is why the repository decodes the same shots twice.

### D.4 McNemar's test (derived)

**Question.** Are the two decoders equally good, i.e. $\pi_a + \pi_b = \pi_a + \pi_c$, equivalently $\pi_b = \pi_c$?

**Derivation (DERIVED).** Condition on the number of *discordant* shots $m = b + c$. Each discordant shot is "only plain" with probability $\theta = \pi_b/(\pi_b + \pi_c)$, independently,
so $b \mid m \sim \mathrm{Binomial}(m, \theta)$. The hypothesis $\pi_b = \pi_c$ is $\theta = \frac12$. The test is the exact binomial test of Chapter 21 (21.2) with $P = \frac12$:

$$
\text{p-value} = \min\Big(1,\ 2\min\big(\Pr(B \le b),\ \Pr(B \ge b)\big)\Big),\quad B \sim \mathrm{Binomial}(b + c, \tfrac12). \tag{24.4}
$$

`stats.paired_p_value(only_first, only_second)` implements (24.4); it returns 1 when $m = 0$. The $a$ shots on which both fail do not enter at all.

**By hand** (E10.1, DEP, $p = 0.001$): $m = 2{,}969$; under $\theta = \frac12$, $b$ would be $1{,}484.5 \pm 27$. Observed 2,035: $z = (b - c)/\sqrt{b+c} = 20.2$. The exact p-value is
$9\times10^{-93}$, equal to SciPy's `binomtest` (verified). Correlated matching is better here beyond any doubt.

**The test is conservative.** Because $b$ is discrete, the exact test rejects a true $\theta = \frac12$ *at most* 5% of the time. Simulated with about 20 discordant shots per experiment
(20,000 experiments): 2.96% (verified). With thousands of discordant shots it comes close to 5%.

*McNemar answers "is there a difference?", not "how big?".* A tiny, useless difference becomes "significant" with enough shots. That is why the size is reported separately, as $R$.

### D.5 The ratio $R$ and its delta-method interval (derived)

$$
R = \frac{\text{failures of plain}}{\text{failures of correlated}} = \frac{a + b}{a + c} .
$$

$R = 1$: no gain. $R = 2$: correlated fails half as often.

**Delta method (DERIVED).** For a smooth function $f$ of random quantities with small spread, $\operatorname{Var} f \approx \sum_{ij}\partial_i f\,\partial_j f\,\operatorname{Cov}_{ij}$. With
$\log R = \log(a+b) - \log(a+c)$ and the Poisson approximations of D.3:

$$
\operatorname{Var}(\log R) \approx \frac{a+b}{(a+b)^2} + \frac{a+c}{(a+c)^2} - \frac{2a}{(a+b)(a+c)} = \frac{b + c}{(a+b)(a+c)} . \tag{24.5}
$$

The 95% interval is $R \cdot e^{\pm 1.96\,\mathrm{se}}$ (`stats.paired_ratio_interval`). It is built on the log scale, so it is not symmetric around $R$ and never goes below 0.

**E10.1** (verified): $R = 10{,}076/8{,}975 = 1.1227$, se $= 0.00573$, interval **1.1101 to 1.1354**. The exact fault-set bounds of both decoders (Chapter 21 §D.8) give
$R \in [L_{\text{plain}}/U_{\text{corr}},\ U_{\text{plain}}/L_{\text{corr}}] = [1.1121, 1.1215]$. The sample agrees with the exact range.

**Does the interval cover 95%?** Simulated with E10.1's cell probabilities (4,000 experiments of $1.06\times10^8$ shots, drawn as multinomial counts): the sd of $\log R$ is 0.00583, within 2% of
(24.5); coverage 0.945 (verified). With only about 14 failures per experiment, coverage is still 0.946 (computed, not predicted).

**Everything recomputed.** For all 422 rows of E10.3, the stored $R$, its interval and the McNemar p-value equal the values recomputed from the three counts (to $10^{-9}$), and every row has
plain = $a + b$ and correlated = $a + c$ (verified).

*Thinking about $R$.* If both fail on many more shots (larger $a$) while $b$ and $c$ stay the same, McNemar's p-value does not change, but $R$ moves towards 1. For example, with $a = 80{,}410$:
$R = 82{,}445/81{,}344 = 1.0135$. The same absolute advantage is a smaller share of more failures.

### D.6 Control experiments: designing TWIN

**What a control must do.** To show that the link *causes* the gain, change the link and **nothing else** that the decoders can see. TWIN (Chapter 20 §D.5) does this for data-qubit noise:
- It keeps every marginal rate, so plain matching's input distribution is identical (Theorem 20.1).
- It removes the $X$/$Z$ link: (24.1) drops from ½ to $2p/3$, and there are no linked mechanisms (D.1: 0 of 58).

**What it predicts, written before the run** (`docs/experiment_plan.md`):
1. plain matching fails equally often in DEP and TWIN;
2. correlated matching gains in DEP;
3. correlated matching gains nothing in TWIN.

**What came out** (verified):
- *E10.1 (exact and sampled, $d = 3$):* in TWIN, 0 discordant shots in 533,000,000. The exact $R$ ranges contain 1. Plain matching's exact bounds in DEP and TWIN overlap at all three $p$.
- *E10.3 ($d = 3, 5, 7$):* in DEP, all 18 intervals of $R$ lie above 1 (smallest lower end 1.07). In TWIN, 0 discordant shots in 90,000,000 (Chapter 20 §D.5).

**What it cannot prove.**
- *Zero discordant shots in a sample is not identity.* Rare syndromes on which the two decoders differ may simply not have occurred. A proof needs every syndrome. The repository's unit test does
  this for $d = 3$ with 2 rounds (65,536 syndromes, all equal; `docs/study/phase10.md`); for larger codes there are only samples.
- *The control covers data-qubit noise only.* There is no twin for two-qubit gate noise (`uncorrelated_twin` refuses `DEPOLARIZE2`; open item R12). So for circuit-level noise the causal
  claim is only *suggested*.

**Design principles you can reuse:**
1. Name the one ingredient you want to test.
2. Build the control so that a decoder that does *not* use that ingredient cannot tell the two apart. Prove it if you can (Theorem 20.1).
3. Write the predictions for both arms before running.
4. Decode the same shots with both methods in each arm (pairing).
5. Say what the control cannot reach.

## E. Worked examples

### Example 24.1 (introductory): McNemar by hand

30 shots fail only with decoder 1, 12 only with decoder 2. $z = 18/\sqrt{42} = 2.78$; exact p-value 0.0079 (verified). At level 0.01 decoder 2 is better.

### Example 24.2 (introductory): $R$ with an interval

$a = 100$, $b = 30$, $c = 12$: $R = 130/112 = 1.161$; se $= \sqrt{42/(130\times112)} = 0.0539$; interval 1.04 to 1.29 (verified).

### Example 24.3 (project-related): why pairing pays

From D.3: separate samples would need 6.4 times as many shots as the paired run of E10.1 for the same precision on $R$. At 1.06×10⁸ shots per point, that is about $5.7\times10^8$ shots more for
one point (by hand).

### Example 24.4 (project-related): the five false alarms

Of the six single faults that fool correlated matching at $d = 3$ (Z basis), five do not flip the observable, yet the decoder predicts a flip. Plain matching gets all six right. So the
correlated decoder pays at order $p$ for *inventing* a logical error as often as for missing one (verified by enumeration).

## F. Visual summary

```
  THE LINK      Y = X and Z together;  P(Z part | X part) = 1/2 (DEP)  vs  2p/3 (TWIN)          (24.1)
                DEP d=3 r=3: 18 of 76 mechanisms fire both types (= 76 - 58); TWIN: 0
  CORRELATED    pass 1: match;  pass 2: cheapen partners of used linked pieces;  match again   (black box)
  MATCHING      fooled by 6/219 single faults (plain: 0) -> P_L ~ alpha p  ->  R -> 0 at small p, d = 3   (24.2)
  PAIRED        cells: a both, b only plain, c only correlated;  Var(diff) ~ b + c          (24.3)
                E10.1: se(log R) 0.00573 paired vs 0.0145 separate (6.4x the shots)
  McNEMAR       b | b+c ~ Bin(b+c, 1/2) under "equally good"                                  (24.4)
                E10.1: z = 20.2, p ~ 9e-93; conservative with few discordant shots
  RATIO R       (a+b)/(a+c);  Var(log R) ~ (b+c)/((a+b)(a+c))                                  (24.5)
                E10.1: 1.1227 [1.1101, 1.1354] vs exact [1.1121, 1.1215]; coverage 0.945 (simulated)
  CONTROL TWIN  same marginals, no link -> plain equal, correlated = plain (0 discordant in 623M shots)
                limits: samples are not proofs; data-qubit noise only (R12)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Correlated matching | `decoders.stim_matching(circuit, correlated=True)`, `decoders.predict(..., correlated=True)` | PyMatching's `enable_correlations` (A4) |
| Paired counts | `decoders.count_paired_failures`, `threshold.paired_sweep` | D.3 |
| McNemar, $R$ | `stats.paired_p_value`, `stats.paired_ratio_interval`, `experiment.paired_verdict`, `experiment.summarise_comparisons` | D.4, D.5 |
| DEP, TWIN | `surface.noise_model_circuit`, `surface.uncorrelated_twin` | D.6 |
| Exact single faults and bounds | `decoders.fault_list`, `decoders.fault_set_terms`, `decoders.failure_bounds(..., correlated=True)` | D.2, D.5 |
| Experiments | `scripts/phase10_exact.py` (E10.1), `scripts/phase10_compare.py` (E10.3); results `results/phase10_exact.json`, `results/phase10_compare.csv` | Chapter 25 reads them critically |
| Plan | `docs/experiment_plan.md` (written before any code; amendments marked) | Chapter 25 |
| Tests, study note | `tests/test_correlated.py`; `docs/study/phase10.md` | |

**Annotated excerpt** (`stats.paired_ratio_interval`):

```python
first, second = both + only_first, both + only_second        # failures of each decoder on the same shots
ratio = first / second                                         # R
factor = math.exp(z_score(confidence) * math.sqrt((only_first + only_second) / (first * second)))   # (24.5)
return (ratio, ratio / factor, ratio * factor)                 # interval on the log scale
```

Algorithmic purpose: an interval for a ratio of correlated counts. Scientific purpose: lets a 12% decoder difference be stated with a ±1.1% interval from about 10,000 failures.

## H. Common misconceptions

1. **"Correlated matching is strictly better than plain matching."** It is fooled by single faults that plain matching handles, so at $d = 3$ and small $p$ it loses (D.2).
2. **"Comparing failure rates from two separate runs is just as good."** It works, but needs about 6 times the shots here (D.3).
3. **"McNemar's test uses all the shots."** Only the discordant ones matter; the "both fail" shots cancel (D.4).
4. **"A significant McNemar test means a large gain."** It means a detectable one; $R$ and its interval say how large (D.4–D.5).
5. **"Zero differences in 90 million TWIN shots proves the decoders are identical there."** It shows they rarely, if ever, differ on the syndromes that occurred (D.6).
6. **"TWIN shows the gain under circuit noise comes from the link."** TWIN exists for data-qubit noise only (D.6).

## I. Exercises

Solutions: [solutions/ch24_solutions.md](solutions/ch24_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**24.1** Why does plain matching ignore the link between $X$ and $Z$ errors, even though Stim's error model contains it?

**24.2** In your own words: why do the "both fail" shots tell you nothing about which decoder is better?

**24.3** Name one thing TWIN keeps and one thing it removes, and why each matters for the control.

### Mathematical and computational

**24.4** 30 shots fail only with decoder 1 and 12 only with decoder 2. Compute McNemar's exact p-value and the normal $z$.

**24.5** For $a = 100$, $b = 30$, $c = 12$ compute $R$ and its 95% interval by (24.5).

**24.6** Derive (24.5) from the delta method, stating each approximation.

**24.7** ⭑ Show that the exact McNemar test is conservative: for $m = 4$ discordant shots, list all outcomes $b = 0..4$ and their p-values, and compute the true rejection probability at level 0.05
under $\theta = \frac12$.

**24.8** Derive (24.1) for DEP and for TWIN, and evaluate the "75 times" of D.1 at $p = 0.01$.

### Project-related

**24.9** With `decoders.fault_list` and `decoders.predict`, find the six single faults that fool correlated matching at $d = 3$, $Z$ basis, $p = 0.001$. For each, list the detectors it fires
(with `surface.detector_table`) and whether it flips the observable.

**24.10** Recompute $R$ and its interval for one row of `results/phase10_compare.csv` part C from its three counts, and compare with the stored values.

### Substantial independent exercise

**24.11** *A paired comparison of your own.* Compare two decoders of your choice (e.g. plain matching and the repository's union-find, or plain matching with and without weights) on the same shots of a
DEP circuit. *Acceptance criteria:*
- (a) a written plan with predictions, shots, level and decision rule before running;
- (b) both decoders run on identical detection events, with the four cells reported;
- (c) McNemar's p-value and $R$ with its interval, computed by your own code and checked against `stats`;
- (d) a TWIN arm, with a prediction of what *should* change and what should not, and the result.

### Hints

- 24.1: `decompose_errors=True` and two separate graphs.
- 24.2: such a shot would count against both.
- 24.3: marginal rates; the link.
- 24.4: `stats.paired_p_value(30, 12)`.
- 24.5: $\mathrm{se} = \sqrt{(b+c)/((a+b)(a+c))}$.
- 24.6: gradient of $\log(a+b) - \log(a+c)$; Poisson variances; covariance from the shared $a$.
- 24.7: $\Pr(b) = \binom4b/16$.
- 24.8: conditional probability.
- 24.9: `wrong = (predict(..., correlated=True) != obs).any(axis=1)`.
- 24.10: `stats.paired_ratio_interval(both, only_plain, only_correlated)`.
- 24.11: `decoders.count_paired_failures` shows how to decode the same batch twice.

## J. Chapter summary

**Main concepts.**
- $Y$ errors link the two decoding problems; in DEP at $d = 3$ there are 18 linked mechanisms, in TWIN none.
- Correlated matching (two passes, black box) uses the link. It can be fooled by single faults, in both directions, so at $d = 3$ and small $p$ it must lose.
- On the same shots, only the discordant shots matter: (24.3), McNemar (24.4) and the ratio interval (24.5).
- Pairing saved a factor 6.4 in shots in E10.1; the interval is calibrated in simulation.
- TWIN removes the link and nothing plain matching can see. In it the decoders never disagreed in 623 million sampled shots. It covers data-qubit noise only.

**Important formulas.** (24.1) conditional link · (24.2) leading orders · (24.3) paired variance · (24.4) McNemar · (24.5) se of $\log R$.

**Key conclusion.** Phase 10's comparison method is the right one: paired, exact where possible, with a control that isolates one cause. What it found is the subject of Chapter 25.

**Readiness checklist.**
- [ ] I can explain the $X$/$Z$ link and count linked mechanisms.
- [ ] I can say how one fault fools the correlated decoder, and why that matters at small $p$.
- [ ] I can derive and apply McNemar's test.
- [ ] I can derive and apply the interval for $R$.
- [ ] I can design a control and state its limits.

**Next:** Chapter 25, the Phase 10 investigation read critically.

## K. References

- Q. McNemar, "Note on the sampling error of the difference between correlated proportions or percentages", *Psychometrika* **12**(2), 153–157 (1947), doi:10.1007/BF02295996 (verified in
  session 11). The test of D.4; the exact binomial form used here is a standard variant (recalled).
- A. G. Fowler, "Optimal complexity correction of correlated errors in the surface code", arXiv:1310.0863 (2013) (ID-checked by the repository; not read). Cited by PyMatching's documentation
  for correlated matching; whether PyMatching implements it exactly is UNVERIFIED (A4).
- O. Higgott, C. Gidney, *Quantum* **9**, 1600 (2025) (verified in session 6): PyMatching 2. That PyMatching's `enable_correlations` performs the two-pass procedure of D.2 is from the study note,
  UNVERIFIED against PyMatching's source.
- The delta method is standard (e.g. in any mathematical statistics text; recalled, no specific source checked).
- Repository: `docs/experiment_plan.md`, `docs/study/phase10.md`, `src/qec/stats.py`, `src/qec/decoders.py`, `logs/experiment_log.md` (E10.1, E10.3).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch24.py` (29 checks, all PASS on 2026-11-26; deterministic, about a second; output saved next to the script).
The script was written before the text. Hand predictions that held:
- 18 linked mechanisms in DEP ($= 76 - 58$) with probability $q_1$, none in TWIN;
- 0 and 6 failing single faults (4 in the $X$ basis, 2 at $p = 0.004$), all six of both detector types, the study note's shape among them;
- the E10.1 counts, the paired and separate standard errors, the factor 6.4;
- McNemar by hand and against SciPy; its conservatism; $R$ and its interval; the exact range of $R$; question 1's 1.0135;
- the simulated sd and coverage of the ratio interval;
- all 422 E10.3 rows recomputed; the TWIN results; the 18 DEP intervals above 1.

Wrong at first and corrected:
1. I compared E10.1's `probability_1` with the plain sum of the six fault probabilities ($4.00\times10^{-4}$). It is the probability that exactly one of them happens and nothing else ($3.37\times10^{-4}$).
2. Exercise 24.4's p-value (0.0080; it is 0.0079).
3. Exercise 24.5's upper end (1.30; it is 1.29).

Computed, not predicted: only 1 of the 6 failing single faults flips the observable; the small-count coverage 0.946.

| Item | How checked | Result |
|---|---|---|
| D.1 linked mechanisms and their probability | Stim DEM, detector types | PASS |
| D.2 failing single faults (counts, shapes, direction, $p$-dependence, probability) | `fault_list`, `predict`, E10.1 JSON | PASS |
| D.3 counts; paired vs separate standard errors | JSON, arithmetic | PASS |
| D.4 McNemar by hand, vs SciPy; ignores $a$; conservatism (simulated) | `stats`, SciPy, NumPy | PASS |
| D.5 $R$, interval, exact range, question 1; simulated sd and coverage (two regimes); 422 rows | `stats`, JSON, CSV, NumPy | PASS |
| D.6 TWIN discordant counts; DEP/TWIN plain bounds; DEP intervals above 1; TWIN exact ranges | JSON, CSV | PASS |
| Exercises 24.4, 24.5, 24.7, 24.8; total TWIN shots | `stats`, CSV | PASS |
| (24.1)–(24.5) | by hand | DERIVED |
