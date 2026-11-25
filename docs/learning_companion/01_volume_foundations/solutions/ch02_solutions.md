# Solutions to Chapter 2 exercises

*Try each exercise before reading its solution. Numerical answers were computed by
`verification/verify_ch01_ch02_solutions.py` (run 2026-11-25; all checks passed).*

---

**2.1** A received word $r$ can be explained by either codeword. Explaining it by `000` needs $w$ flips
(probability $p^w(1-p)^{n-w}$), by `111` needs $n - w$ flips. The ratio of the two probabilities is
$\left(\frac{p}{1-p}\right)^{w-(n-w)}$. When $p < 1/2$, $p/(1-p) < 1$, so the explanation with fewer
flips is more likely, and majority vote picks it. When $p > 1/2$ the inequality reverses: *more* flips are
more likely, and majority vote picks the less likely codeword. (Then the best decoder would be "minority
vote", i.e. invert the output.)

**2.2** The syndrome of `110` is `01`, the same as the syndrome of `001`. The decoder sees only the
syndrome and cannot tell these two errors apart; it must choose one correction for syndrome `01`, and the
sensible choice is the more likely error `001`. When the actual error was `110`, applying `001` gives
`111`, a valid codeword encoding the wrong bit: a logical error. No decoder can avoid failing on some
errors, because $2^3 = 8$ errors map onto only $2^2 = 4$ syndromes.

**2.3** The checks are XORs: $r_i \oplus r_{i+1} = (c_i \oplus e_i)\oplus(c_{i+1}\oplus e_{i+1}) = (c_i
\oplus c_{i+1}) \oplus (e_i \oplus e_{i+1})$, using that XOR is associative and commutative. Every
codeword has $c_i = c_{i+1}$, so $c_i\oplus c_{i+1} = 0$ and the syndrome equals the error's.

**2.4** Only 0→1 flips occur (probability $q$ each). Sending `000`: the vote fails when at least two
zeros flip: $3q^2(1-q) + q^3 = 3q^2 - 2q^3$. Sending `111`: no bit can flip, so $P_L = 0$. Averaged over
equally likely messages: $\frac12(3q^2 - 2q^3)$. (Lesson: the failure probability can depend on the
message when the channel is not symmetric. The quantum analogue: a bit-flip channel affects logical
$|0\rangle$ and $|1\rangle$ alike, but channels that are not Pauli channels can be asymmetric, e.g.
amplitude damping; the repository does not model those.)

**2.5** Expansion as in (2.4). Values: $p = 0.01$: $9.8506\times10^{-6}$; $p = 0.2$: $0.05792$.

**2.6** $P_L(7) = 35p^4(1-p)^3 + 21p^5(1-p)^2 + 7p^6(1-p) + p^7$. Expanding:

| Source | $p^4$ | $p^5$ | $p^6$ | $p^7$ |
|---|---|---|---|---|
| $35p^4(1 - 3p + 3p^2 - p^3)$ | 35 | −105 | 105 | −35 |
| $21p^5(1 - 2p + p^2)$ | | 21 | −42 | 21 |
| $7p^6(1-p)$ | | | 7 | −7 |
| $p^7$ | | | | 1 |
| **Sum** | **35** | **−84** | **70** | **−20** |

$P_L(7) = 35p^4 - 84p^5 + 70p^6 - 20p^7$. At $p = 0.01$: $3.4167\times10^{-7}$; the approximation $35p^4 =
3.5\times10^{-7}$ is 2.4% high.

**2.7** $n = 3$: $3p^2 = 10^{-9} \Rightarrow p = \sqrt{3.33\times10^{-10}} = 1.826\times10^{-5}$ (exact
root of the full formula: $1.8258\times10^{-5}$). $n = 7$: $35p^4 = 10^{-9} \Rightarrow p =
(2.857\times10^{-11})^{1/4} = 2.31\times10^{-3}$ (exact: $2.3152\times10^{-3}$). With seven bits, hardware
100 times worse still reaches the same reliability: longer codes tolerate much worse components.

**2.8** Reference run by Claude (seed chosen before running; $p = 0.05$, 200,000 shots, exact
$P_L = 0.00725$):

| Seed | Failures | Rate | Wilson 95% | Contains 0.00725? |
|---|---|---|---|---|
| 7 | 1446 | 0.00723 | [0.00687, 0.00761] | yes |
| 8 | 1528 | 0.00764 | [0.00727, 0.00803] | **no** (about +2.1 SE) |
| 9 | 1477 | 0.00739 | [0.00702, 0.00777] | yes |
| 10 | 1374 | 0.00687 | [0.00652, 0.00724] | **no** (about −2.0 SE) |

Two of four intervals miss, each by about two standard errors. If the simulation is correct, each miss has
probability 5%, and two or more misses out of four has probability
$1 - 0.95^4 - 4(0.05)(0.95)^3 \approx 1.4\%$. Unusual, but not alarming on its own: both misses are
borderline and in opposite directions, and the script also confirmed that every residual is `000` or `111`
(the decoder logic is right). This is exactly the situation of E1.1 (5 of 36 misses). The right response is
the one the repository used: decide in advance what counts as a real disagreement (an exact test with a
correction for many comparisons), and, if something looks unusual, replicate with *new* seeds rather than
rerunning until the result looks nice. If you rerun with more seeds, record all of them.

**2.9** For $n = 5$ only one point misses: $p = 0.02$, rate $7.2496\times10^{-5}$ against the formula
$7.7619\times10^{-5}$, i.e. −2.09 standard errors. Across all codes the five misses are: $n=3$, $p=0.02$
(−2.09 SE); $n=5$, $p=0.02$ (−2.09); $n=7$, $p=0.05$ (−1.96); $n=7$, $p=0.2$ (+2.34); $n=7$, $p=0.3$
(+1.98). This matches the log's caveat 1 ("all five are borderline, between 1.96 and 2.35 standard errors,
three low and two high, none in the Hamming code").

**2.10** ⭑ Let $m = n - 2$ and $t' = (m+1)/2 = (n-1)/2$; the $n$-bit vote fails at $t'+1$ or more flips.
Let $W'$ be the number of flips among the first $m$ bits and $X \in\{0,1,2\}$ among the last two.
Conditioning on $X$:

$$
P_L(n) = (1-p)^2 P(W' \ge t'+1) + 2p(1-p)P(W'\ge t') + p^2 P(W' \ge t'-1).
$$

Write $P(W'\ge t'+1) = P(W'\ge t') - P(W'=t')$ and $P(W'\ge t'-1) = P(W'\ge t') + P(W'=t'-1)$. Since
$(1-p)^2 + 2p(1-p) + p^2 = 1$ and $P_L(m) = P(W'\ge t')$:

$$
P_L(n) - P_L(m) = -(1-p)^2 P(W'=t') + p^2 P(W'=t'-1).
$$

Now $m - t' = t' - 1$, and $\binom{m}{t'} = \binom{m}{t'-1}$, so

$$
P_L(n) - P_L(n-2) = \binom{m}{t'}\left[-(1-p)^2 p^{t'}(1-p)^{t'-1} + p^2 p^{t'-1}(1-p)^{t'}\right]
= \binom{n-2}{t'}\,p^{t'}(1-p)^{t'}\,(2p - 1).
$$

For $0 < p < 1/2$ this is negative, so $P_L(n) < P_L(n-2) < \dots < P_L(1) = p$. (For $n = 3$ it gives
$p(1-p)(2p-1)$, which is (2.2) with the sign flipped, as it should be. The identity was checked
numerically at 12 points by the verification script.) It also shows all curves are equal at $p = 1/2$ and
ordered the other way for $p > 1/2$.

**2.11** No model solution: this is your own code. Checklist for self-review:
- Does your shot rule reproduce 3,355,705 for $n = 3$, $p = 0.01$ (if you use exactly 1000 / rate, rounded
  up)?
- Did you fix the seed *before* looking at results, and do you report every run?
- Is your count of misses compared with Binomial(10, 0.05)? ($P(\ge 2\text{ misses}) \approx 8.6\%$,
  $P(\ge3) \approx 1.2\%$.)
- Ask Claude to *review* your script (not write it), and record that in your contribution log.
