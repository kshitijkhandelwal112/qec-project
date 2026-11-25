# Solutions to Chapter 10 exercises

*Numerical answers are checked by `docs/learning_companion/verification/verify_ch10.py` (checks named after the
section or exercise). Try each exercise before reading its solution.*

---

**10.1** (1) To check the *software* that produced the exact formula by a route that does not share its logic (arms A
and D: every shot on the state vector). (2) To validate the Monte Carlo machinery (sampling, counting, intervals,
p-values, pass rules) on a problem with a known answer, because for the surface code exact enumeration over $4^n$
strings is impossible and Monte Carlo is the only route.

**10.2** A logical operator can leave a particular encoded state unchanged. With $|0\rangle$ stored, $|0_L\rangle = |000\rangle$,
and the logical Z error `ZII` (from a single phase flip) gives $Z|000\rangle = |000\rangle$: fidelity 1, counted as success
although the decoder failed. A random stored state is changed by every non-trivial logical operator, so no failure is
missed.

**10.3** "If the Shor code's true failure probability at $p = 0.1$ were exactly the predicted 0.096755, a count of 3988 or
more in 40,000 shots (or a count equally far below on the other side) would happen in about 4.8% of repetitions." It
does **not** mean there is a 4.8% chance the prediction is right, nor a 95.2% chance that it is wrong. Against the
pre-registered cut-off $3.45\times10^{-4}$ it is not a disagreement.

**10.4** It had to be able to detect the suspected effect decisively. With 60 million shots, a rate 10% above the prediction
would have produced a count about 14 standard deviations high. Another 3 million shots would give about 1000 expected
failures and a standard deviation of about 32, so a 10% excess would be only about 3 standard deviations: a second
ambiguous result.

**10.5** Rule (8.5): success iff $n_X + n_Y \le 1$ (at most one X part) and $n_Y + n_Z$ even (Z parts even). With
$n_X + n_Y + n_Z \le 3$, the succeeding classes are:

| class $(n_X, n_Y, n_Z)$ | strings | example | probability of one string | total |
|---|---|---|---|---|
| (0, 0, 0) | 1 | `III` | $0.9^3$ | 0.729 |
| (1, 0, 0) | 3 | `XII` | $0.01\cdot0.9^2$ | 0.0243 |
| (0, 0, 2) | 3 | `ZZI` | $0.08^2\cdot0.9$ | 0.01728 |
| (0, 1, 1) | 6 | `YZI` | $0.01\cdot0.08\cdot0.9$ | 0.00432 |
| (1, 0, 2) | 3 | `XZZ` | $0.01\cdot0.08^2$ | 0.000192 |

Success probability $0.775092$, so $P_L = 0.224908 \approx 0.2249$. It is large because 90% of this channel's errors carry a Z
part ($p_Y + p_Z = 0.09$ per qubit), and the code cannot see Z parts: an odd number of them already gives
$(1 - 0.82^3)/2 = 0.2243$.

**10.6** Relative SE $1/\sqrt k = 0.01$ needs $k \approx 10{,}000$ failures, i.e. $10{,}000/3.2031\times10^{-4} \approx 3.12\times10^7$
shots. E4.2 used $6\times10^7$ shots, about 19,200 failures, a relative SE of about 0.72%.

**10.7** (a) $\Pr(A \cap B) \ge 0$, so $\Pr(A\cup B) = \Pr(A) + \Pr(B) - \Pr(A\cap B) \le \Pr(A) + \Pr(B)$. By induction the same holds
for any number of events. (b) Let $A_i$ = "point $i$'s p-value is below $0.01/29$". If point $i$'s prediction is correct,
$\Pr(A_i) \le 0.01/29$. The chance of any false alarm is $\Pr(A_1\cup\dots\cup A_{29}) \le 29\cdot0.01/29 = 0.01$. No
independence assumption is needed. (c) $1 - (1 - 0.01/29)^{29} = 0.00995$.

**10.8** $\Pr(\ge2) = 0.429$, $\Pr(\ge5) = 0.0136$, $\Pr(\ge6) = 0.0027$. The rule replicates when the chance is below 1%: 5 misses
($0.0136$) would not trigger it; 6 would.

**10.9** Expected $60{,}000{,}000 \times 3.20308\times10^{-4} = 19{,}218.5$. Standard deviation
$\sqrt{19{,}218.5\times(1 - 3.2\times10^{-4})} = 138.6$. $z = (19{,}169 - 19{,}218.5)/138.6 = -0.36$. A 10% excess adds $1{,}921.8$ to the
expected count: $1{,}921.8/138.6 = 13.9$ standard deviations.

**10.10** The smallest exceeds $c$ only if all 29 do; by independence that has probability $(1-c)^{29}$, so the smallest is
$\le c$ with probability $1 - (1-c)^{29}$. At $c = 0.00156$: $1 - 0.99844^{29} = 0.044$. "Uniform" is approximate because
binomial counts are integers, so the p-value takes only certain values, and the doubled-tail p-value tends to be
slightly *larger* than a uniform one (the test is conservative). The 4.4% is therefore a rough guide, not an exact
probability.

**10.11** Arm C ($p = 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3$): $3.23, -1.26, 1.67, -0.14, 0.44, 0.62, -0.13$. Arm D
($0.05, 0.1, 0.2$): $-0.33, 1.99, 0.16$. Misses: C at $p = 0.005$ (p-value 0.00156) and D at $p = 0.1$ (p-value 0.048).

**10.12** All fast points follow (10.4). Two are above the floor: arm B at $p = 0.01$ ($P_L = 2.98\times10^{-4}$, $\lceil1000/P_L\rceil = 3{,}355{,}705$)
and arm C at $p = 0.005$ ($3.2031\times10^{-4}$, $3{,}121{,}996$). For every other fast point, $1000/P_L < 10^6$, so the floor of $10^6$ applies.

**10.13** (Model answer; yours should contain the same facts.) "We estimated per-shot logical error rates of the
three-qubit bit-flip code and the Shor nine-qubit code under code-capacity noise: each data qubit independently
received one Pauli error from a bit-flip or depolarizing channel ($p/3$ per Pauli), with perfect encoding, a single
perfect syndrome measurement and a minimum-weight lookup-table decoder. Predictions were fixed before the run: the
derived formula $3p^2 - 2p^3$, and sums over failing-pattern counts obtained by exhaustive enumeration. Five arms covered
29 values of $p$. Two arms ran every shot on a statevector simulator with a random stored state, measuring the
stabilizers and declaring failure when the fidelity with the encoded original was below $1 - 10^{-9}$; these arms are
independent of the algebraic failure rule. Three arms sampled error patterns and applied that rule; two of them share
the rule with their predictions and therefore test only the sampling. Fast arms used $\lceil 1000/P_L\rceil$ shots clamped to
$[10^6, 2\times10^7]$; simulation arms used 150,000 and 40,000 shots. Each point used its own seed stream derived from seed
20261111. A point was declared in disagreement if its exact two-sided binomial p-value was below $0.01/29$; the run
passed if no point disagreed. A replication was required if the number of 95% Wilson-interval misses had probability
below 1% under chance. Code, data and provenance (commit `3c5da78`) are recorded in the repository."

**10.14** No model solution; this is your experiment. Acceptance criteria:

1. The plan (predictions, shots, seed, method, rule) is in the script's docstring before the first run, and the script
   lives outside `src/`.
2. Predictions: $P_L = 2.3043\times10^{-3}$ at $p = 0.01$ and $4.5966\times10^{-2}$ at $p = 0.05$ (depolarizing at the same $p$:
   $1.2627\times10^{-3}$ and $2.8071\times10^{-2}$). Rule (10.4) gives $10^6$ shots at both points. Bonferroni cut-off
   $0.01/2 = 0.005$.
3. The verdict is reported exactly as the rule gives it, including if it fails (then investigate, do not rerun silently).
4. (c) explains: phase flips are corrected only by the outer layer, a 3-block repetition code, so two Z's in different
   blocks already fail (27 weight-2 patterns, each of probability about $(0.9p)^2$, leading term $27\cdot0.81\,p^2 = 21.9\,p^2$).
   Under depolarizing noise only a third of errors are Z, and the leading term is $13p^2$. The inner layer's bit-flip
   protection is "wasted" on noise that is mostly Z.
5. (d) says that the fast route plus `exact_logical_error_rate` share the failure rule, so agreement checks sampling and
   bookkeeping for a new channel, not the decoder (as for arms C and E).

Ask Claude to review your plan *before* you run it, and your report after.
