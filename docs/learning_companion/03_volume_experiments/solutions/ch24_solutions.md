# Solutions to Chapter 24 exercises

*Back to [the chapter](../ch24_correlated_matching_paired.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch24.py` unless marked "by hand". Try each exercise before reading its solution.*

**24.1** Matching needs a graph whose edges join at most two detectors. Stim's linked mechanisms (a $Y$ fires $Z$-type *and* $X$-type detectors) are hyperedges. With `decompose_errors=True`
each is split into a $Z$-type piece and an $X$-type piece, and plain matching puts the pieces into two separate graphs that are matched independently. The fact that the two pieces came
from one mechanism is not used.

**24.2** A shot on which both fail counts once against each decoder. It raises both failure counts equally and so cannot favour either. Only shots on which exactly one fails say which
decoder did better on that shot. Formally they cancel in (24.3) and do not appear in (24.4).

**24.3** TWIN keeps the probability of each kind of error ($X$ part $2p/3$, $Z$ part $2p/3$) and the measurement flips. So plain matching, which looks at one kind at a time, sees exactly the same
input distribution (Theorem 20.1). It removes the link: an $X$ part no longer makes a $Z$ part more likely, (24.1). So whatever correlated matching gains in DEP *by using the link* must vanish.

**24.4** `stats.paired_p_value(30, 12)` = 0.0079; $z = 18/\sqrt{42} = 2.78$ (verified; my first hand value, 0.0080, was a rounding slip).

**24.5** $R = 130/112 = 1.161$; $\mathrm{se} = \sqrt{42/(130\times112)} = \sqrt{0.002885} = 0.0537$; factor $e^{1.96\times0.0537} = 1.111$; interval $1.161/1.111 = 1.045$ to $1.161\times1.111 = 1.290$
(verified: 1.0447 to 1.2896).

**24.6** Let $X = a + b$, $Y = a + c$, $g = \log X - \log Y$. Gradient at the means: $(1/X, -1/Y)$. Approximations:
1. With many shots and small cell probabilities, $a$, $b$, $c$ are nearly independent Poisson counts, so $\operatorname{Var}X \approx X$, $\operatorname{Var}Y \approx Y$, $\operatorname{Cov}(X,Y) = \operatorname{Var}a \approx a$.
2. The delta method: first-order Taylor expansion, valid when the relative spreads are small.

Then $\operatorname{Var} g \approx X/X^2 + Y/Y^2 - 2a/(XY) = (Y + X - 2a)/(XY) = (b + c)/(XY)$, which is (24.5).

**24.7** ⭑ With $m = 4$ and $\theta = \frac12$: $\Pr(b) = 1, 4, 6, 4, 1$ over 16. p-values by (24.4): $b = 0$: $2\times\frac1{16} = 0.125$; $b = 1$: $2\times\frac5{16} = 0.625$; $b = 2$: 1; and symmetrically
(verified). No outcome has a p-value below 0.05, so the true rejection probability is **0**. With few discordant shots the test cannot reject at all, which is why it is conservative (D.4's
simulation: 2.96% with about 20 discordant shots).

**24.8** DEP: $\Pr(Z\text{ part} \mid X\text{ part}) = \Pr(Y)/\Pr(X\text{ or }Y) = (p/3)/(2p/3) = \frac12$. TWIN: the parts are independent, so it is $\Pr(Z\text{ part}) = 2p/3$. At $p = 0.01$:
$0.5/0.00667 = 75$ (verified).

**24.9** Following the verification script: `probs, dets, obs = decoders.fault_list(circuit)`; `wrong = (decoders.predict(decoders.stim_matching(circuit, correlated=True), dets, correlated=True) != obs).any(axis=1)`.
Six faults have `wrong` true. In (number of $Z$-type detectors, number of $X$-type detectors, flips the observable) they are:
- (1, 2, True): the study note's example;
- (1, 2, False);
- (2, 2, False), four times.

Only one flips the observable. On the other five, correlated matching predicts a flip that did not happen (verified).

**24.10** Example from part C: take any row, call `stats.paired_ratio_interval(both, only_plain, only_correlated)` and `stats.paired_p_value(only_plain, only_correlated)`. All 422 rows agree with
the stored `ratio`, `ratio_low`, `ratio_high` and `paired_p_value` to $10^{-9}$ (verified).

**24.11** No model solution (decision L12); the acceptance criteria are in the question. Guidance: decode one batch from `circuit.compile_detector_sampler(seed=...)` with both decoders, as
`decoders.count_paired_failures` does. For (d), predict *before running*:
- if neither decoder uses the $X$/$Z$ link, nothing should change between DEP and TWIN;
- if one does, its advantage should vanish in TWIN.
