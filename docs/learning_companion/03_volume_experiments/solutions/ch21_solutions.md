# Solutions to Chapter 21 exercises

*Back to [the chapter](../ch21_monte_carlo_statistics.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch21.py` unless marked "by hand". Try each exercise before reading its solution.*

**21.1** The relative precision of an estimated rate is about $1/\sqrt{\text{expected failures}}$ (21.1), whatever the number of shots. A fixed shot count would give 3%
precision at one rate and 30% at a rate a hundred times smaller. Aiming at 1,000 failures gives about 3.2% everywhere, at a cost that grows like $1/P$.

**21.2** The p-value 0.44 says: *if* the prediction were exactly right, a count at least this far from it would turn up 44% of the time. So the data are unsurprising
under the prediction. It does not say the prediction is right: a slightly wrong prediction would give similar data at this precision. It is also not "the probability
that the prediction is true". That is a different quantity, which this kind of test does not compute.

**21.3** Under circuit noise there is no exact formula; E9.1 has only $L \le P \le U$. A count is evidence against the range only if it is unlikely at *every* rate in
the range. A low count is least surprising at $L$, and a high count at $U$. So (21.3) uses $\Pr_L(K\le k)$ for the lower tail and $\Pr_U(K\ge k)$ for the upper tail,
where (21.2) uses one $P$ for both.

**21.4** Let $P < P'$. Couple the two binomials: give each shot a uniform random number $u$, and let it fail under $P$ if $u < P$ and under $P'$ if $u < P'$. Every shot
that fails under $P$ also fails under $P'$, so $K_P \le K_{P'}$ on every outcome, hence $\Pr(K_{P'} \le k) \le \Pr(K_P \le k)$. With $P = L$ and $P' \in [L, U]$:
$\Pr_{P'}(K \le k) \le \Pr_L(K \le k)$. The upper-tail statement follows the same way (by hand).

**21.5** For $k = 0$ the upper limit $U$ solves $\Pr_U(K \le 0) = \alpha/2$, i.e. $(1-U)^n = \alpha/2$, so $U = 1 - (\alpha/2)^{1/n}$. For $\alpha = 0.05$, $n = 1000$:
$U = 3.68\times10^{-3}$ (verified). Since $-\ln 0.025 = 3.69$, $U \approx 3.69/n$: the "rule of 3.7/$n$" (the one-sided 95% version is the familiar "rule of three").

**21.6** $n = 1000/P$: $10^8$ shots at $P = 10^{-5}$, $10^9$ at $10^{-6}$ (verified). At about 1 core-second per million shots for $d = 3$, that is about 100 and 1,000
core-seconds; at $d = 11$ (134 core-seconds per million) about 3.7 and 37 core-hours (by hand, from the cost guide in `project-state.md`).

**21.7** With $\hat P = 0$ the Wilson limits are $\big(z^2/(2n) \pm z\sqrt{z^2/(4n^2)}\big)/(1 + z^2/n) = \big(z^2/(2n) \pm z^2/(2n)\big)/(1+z^2/n)$, so the lower limit is 0 and
the upper limit is $(z^2/n)/(1+z^2/n) = z^2/(n+z^2)$. With $z = 1.96$, $n = 1000$: $3.8416/1003.84 = 3.83\times10^{-3}$ (verified). It is a little larger than
Clopper–Pearson's here.

**21.8** Let $\Pr_i(w)$ be the probability that exactly $w$ of the first $i$ faults happen. Fault $i$ either does not happen (probability $1-p_i$, still $w$) or happens
(probability $p_i$, from $w-1$). So $\Pr_i(w) = \Pr_{i-1}(w)(1-p_i) + \Pr_{i-1}(w-1)p_i$, starting from $\Pr_0(0) = 1$. For $0.1, 0.2, 0.3$ (by hand):
- after fault 1: $(0.9, 0.1)$;
- after fault 2: $(0.72,\ 0.26,\ 0.02)$;
- after fault 3: $(0.504,\ 0.398,\ 0.092,\ 0.006)$, which sums to 1.

**21.9** Bernoulli's inequality $(1-x)^m \ge 1 - mx$ for $0 \le x \le 1$ and integer $m \ge 1$, with $x = \alpha/m$, gives $(1-\alpha/m)^m \ge 1 - \alpha$, so
$1 - (1-\alpha/m)^m \le \alpha$ (by hand). It is the independent-tests case of the union bound.

**21.10** Sampler C: $n = 20{,}000$, $q = 0.028$, $\sqrt{nq(1-q)} = 23.33$. Over its 2,000 rows: $\overline z = +0.003$, $\overline{z^2} = 1.025$, 107 Wilson misses (verified, the
same as the log).

**21.11** `terms = decoders.fault_set_terms(surface.memory_circuit(3, 3, "x", p=0.001), 2)` gives `terms[1]["failing"] = 0` and `terms[2]["failing"] = 3870`, and
`decoders.fault_list(...)` gives 221 faults; $\binom{221}{2} = 24{,}310$. All four numbers match E9.1's JSON (verified).

**21.12** No model solution (decision L12); the acceptance criteria are in the question. Guidance: E3.2's rule is a good model to compare against. Its false-alarm rate,
about 1.1%, was computed in D.7 by a union bound and by 6,000 simulated calibrations. For power, simulate counts with inflated variance, e.g. a beta-binomial with
the right mean, and count how often your rule fails. Write the rule down, with its numbers, before you run anything.
