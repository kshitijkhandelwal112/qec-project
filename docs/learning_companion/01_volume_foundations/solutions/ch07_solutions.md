# Solutions to Chapter 7 exercises

*Numerical answers are checked by `docs/learning_companion/verification/verify_ch07.py` (checks named after the
exercise). Try each exercise before reading its solution.*

---

**7.1** (Model answer.) "Depolarizing($p$) applies X, Y or Z, each with probability $p/3$. Measuring $|0\rangle$ in
the 0/1 basis only notices errors that flip the bit, which are X and Y; Z only changes a sign that this
measurement cannot see. So the readout flips with probability $p/3 + p/3 = 2p/3$."

**7.2** (Model answer.) "Code capacity assumes only the stored qubits go wrong, once, and that checking them is
perfect. Circuit-level noise lets *every* operation fail, including the gates, resets and measurements used for
checking. Real devices need the second because the checks are themselves done by imperfect gates and readouts (QFF
P2 §5.1: two-qubit gates are the worst offenders), so checking can introduce errors and even spread them."

**7.3** The phase-flip channel only ever applies $I$ or $Z$, and both leave $|0\rangle$ unchanged ($Z|0\rangle = |0\rangle$).
So the 0/1 readout is 0 in every shot, with probability exactly 1: no randomness, hence exactly 0 flips in any
number of shots.

**7.4** No. At $p = 0.15$ both have marginal depolarizing(0.12) on each qubit, but
$\Pr(\texttt{XX}) = 0.01$ for two-qubit depolarizing against $0.0016$ for independent channels, and
$\Pr(\text{both qubits hit}) = 0.09$ against $0.0144$.

**7.5** By (7.1)–(7.2): 0/1 readout flips with $p_X + p_Y$, $\pm$ readout with $p_Z + p_Y$. For $(0.1, 0.05, 0.2)$:
$0.15$ and $0.25$. (Verified with exact density matrices.)

**7.6** ⭑ The expectation of an observable $A$ after the channel is
$\operatorname{tr}\!\big(A\sum_P p_PP\rho P\big) = \sum_P p_P\operatorname{tr}(PAP\,\rho) = \sum_P p_P\langle PAP\rangle$
(using $\operatorname{tr}(ABC) = \operatorname{tr}(BCA)$, a rule your linear algebra course proves). For bit flip($p$):
$\langle X\rangle \mapsto (1-p)\langle X\rangle + p\langle XXX\rangle = \langle X\rangle$, and
$\langle Y\rangle \mapsto (1-p)\langle Y\rangle + p\langle XYX\rangle = (1-p)\langle Y\rangle - p\langle Y\rangle = (1-2p)\langle Y\rangle$.

**7.7** ⭑ With $\rho = |0\rangle\langle0|$: $X\rho X = |1\rangle\langle1|$; $Y\rho Y^\dagger = (i|1\rangle)(-i\langle1|) = |1\rangle\langle1|$;
$Z\rho Z = |0\rangle\langle0|$. At $p = 3/4$ each error has probability $1/4$ and $p_I = 1/4$:
$\frac14|0\rangle\langle0| + \frac14|1\rangle\langle1| + \frac14|1\rangle\langle1| + \frac14|0\rangle\langle0| = \frac12|0\rangle\langle0| + \frac12|1\rangle\langle1| = I/2$.

**7.8** Binomial theorem: $(3 + 1)^n = \sum_w\binom nw3^w1^{n-w}$. Counting: a Pauli string chooses one of 4 letters on
each of $n$ qubits ($4^n$ strings). Group them by the number $w$ of non-identity letters: choose which $w$ positions
($\binom nw$) and a letter from $\{X, Y, Z\}$ at each ($3^w$).

**7.9** (a) Qubit 0 has an X part when its letter is X or Y: 8 of the 15 non-identity pairs (`XI, XX, XY, XZ, YI,
YX, YY, YZ`), probability $8p/15 = 0.08$. (b) Both letters in $\{X, Y\}$: 4 pairs, $4p/15 = 0.04$. (c)
$0.08^2 = 0.0064$. Since $0.04 \gg 0.0064$, the X parts of the two qubits are strongly (positively) correlated.

**7.10** $p = 3\lambda/4 = 0.15$. Stim's `DEPOLARIZE1(0.75)` is $p = 0.75$, i.e. $\lambda = 4(0.75)/3 = 1$: complete
replacement by $I/2$.

**7.11** ⭑ With $M = \begin{pmatrix}a&b\\c&d\end{pmatrix}$:
$XMX = \begin{pmatrix}d&c\\b&a\end{pmatrix}$ (swap rows and columns),
$ZMZ = \begin{pmatrix}a&-b\\-c&d\end{pmatrix}$ (negate the off-diagonal),
$YMY = \begin{pmatrix}d&-c\\-b&a\end{pmatrix}$ (both). Adding $M$ and the three:
diagonal entries $a + d + d + a = 2(a+d)$ and $d + a + a + d = 2(a+d)$; off-diagonal $b + c - c - b = 0$ and
$c + b - b - c = 0$. So the sum is $2(a+d)I = 2\operatorname{tr}(M)I$. (The three conjugates verified numerically.)

**7.12** Row "bit flip, 0.5, Z": 498,690 flips in $10^6$; rate 0.49869; Wilson interval $[0.49771, 0.49967]$, which
misses 0.5; two-sided p-value 0.0088, the smallest of the experiment but far above $2.38\times10^{-4}$. Over the file:
4 misses among 28 random-outcome rows; $\Pr(\ge4 \mid \text{Binomial}(28, 0.05)) = 4.9\%$.

**7.13** (Model answer.) "Each shot's Pauli was converted to flip/no-flip by the rule 'X and Y flip a 0/1 readout,
Z and Y flip a ± readout', instead of being simulated on a statevector. The rule is exact for single Paulis, and
`tests/test_noise.py::test_which_paulis_flip_which_measurement` checks it against the simulator for all four
Paulis and both bases. In addition, `test_end_to_end_through_the_statevector_simulator` pushes 5,000 shots through
the simulator and finds a rate consistent with the shortcut's. So the shortcut changes the speed, not the
statistics."

**7.14** `before_round_data_depolarization`: needed already by code capacity (one round, data noise only).
`before_measure_flip_probability`: first needed by phenomenological noise (wrong syndrome bits).
`after_clifford_depolarization` and `after_reset_flip_probability`: circuit level (faulty gates and resets).

**7.15** No model solution; this is your experiment. Acceptance criteria:

1. Seeds, shot numbers and the pass rule are written in the script's docstring before the first run.
2. Exact values in the table: depolarizing has $\Pr(X) = \Pr(Z) = 2p/3$ and $\Pr(\text{both}) = p/3$; TWIN has the same
   marginals and $\Pr(\text{both}) = (2p/3)^2$. At $p = 0.03$: $0.02$, $0.02$, $0.01$ against $0.02$, $0.02$, $0.0004$.
3. Every exact value lies inside its 99% Wilson interval, or the failure is reported honestly and investigated.
4. The closing paragraph says what TWIN controls for in Phase 10 (a decoder that exploits the X–Z link should gain
   in DEP but not in TWIN), and does not claim more than the single-qubit experiment shows.

Ask Claude to review the script against these criteria rather than to write it.
