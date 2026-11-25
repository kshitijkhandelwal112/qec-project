# Solutions to Chapter 8 exercises

*Numerical answers are checked by `docs/learning_companion/verification/verify_ch08.py` (checks named after the
section or exercise). Try each exercise before reading its solution.*

---

**8.1** (Model answer.) "No-cloning forbids a circuit that maps every $|\psi\rangle|00\rangle$ to $|\psi\rangle|\psi\rangle|\psi\rangle$.
The encoder only maps $|0\rangle\mapsto|000\rangle$ and $|1\rangle\mapsto|111\rangle$ and extends this linearly, giving
$\alpha|000\rangle+\beta|111\rangle$, which is one entangled state, not $(\alpha|0\rangle+\beta|1\rangle)^{\otimes3}$. Measuring
$Z_0Z_1$ asks only whether qubits 0 and 1 agree. In both branches $|000\rangle$ and $|111\rangle$ they agree, so the answer is
$+1$ with certainty whatever $\alpha$ and $\beta$ are: the outcome carries no information about them and, being certain,
does not change the state (Theorem 6.3)."

**8.2**

| error | syndrome | correction | residual | result |
|---|---|---|---|---|
| `XII` | `10` | `XII` | `III` | success |
| `YII` | `10` | `XII` | $XY = iZ$ on qubit 0: `ZII` | failure (logical Z) |
| `ZII` | `00` | `III` | `ZII` | failure (logical Z) |

**8.3** The distance is the smallest weight of a logical operator. `ZII` is a logical operator (it changes the sign of
$\beta$ and commutes with both checks) of weight 1, so $d = 1$. If only X-type errors are allowed, the lightest logical
operator is `XXX`, of weight 3. Under depolarizing noise, Z and Y errors occur, so the relevant number is $d = 1$: a single
error already causes a logical error, which is why $P_L \approx 2p$.

**8.4** Counterexample: error `ZII` (or `XXI`). After decoding both checks read $+1$, yet the stored qubit has been
changed ($\beta \to -\beta$, or $\alpha\leftrightarrow\beta$). The mistake: the residual of *every* decoding has syndrome
`00`, whether it is a stabilizer (harmless) or a logical operator (harmful). Checks cannot tell these apart; that is the
definition of a logical operator.

**8.5** $\frac{(I + Z_0Z_1)(I + Z_1Z_2)}{4} = \frac{I + Z_0Z_1 + Z_1Z_2 + Z_0Z_1Z_1Z_2}{4} = \frac{I + Z_0Z_1 + Z_1Z_2 + Z_0Z_2}{4}$.
On $|b_0b_1b_2\rangle$ each term is a sign: the value is $\frac14\left(1 + (-1)^{b_0\oplus b_1} + (-1)^{b_1\oplus b_2} + (-1)^{b_0\oplus b_2}\right)$.
For $000$ and $111$ all three signs are $+1$: value 1. For any other string exactly two of the three pairs disagree
(one bit differs from the other two), so the value is $\frac14(1 + 1 - 1 - 1) = 0$. The operator is diagonal with 1 on
$|000\rangle$, $|111\rangle$ and 0 elsewhere: $|000\rangle\langle000| + |111\rangle\langle111|$. Its trace is 2.

**8.6** Use (8.5): fail iff $n_X \ge 2$ or $n_Z$ odd.

*Weight 2* (27 = 3 position pairs × 9 letter pairs):
- letter pairs from $\{X,Y\}\times\{X,Y\}$ (4 per position pair, 12): $n_X = 2$, all fail → 12;
- one letter from $\{X,Y\}$, the other $Z$ (4 per position pair, 12): $XZ$/$ZX$ have $n_Z = 1$ (fail), $YZ$/$ZY$ have $n_Z = 2$
  (success) → 6;
- $ZZ$ (1 per position pair, 3): $n_X = 0$, $n_Z = 2$ → 0.
Total 18.

*Weight 3* (27 patterns, letters from $\{X,Y,Z\}$ on every qubit): success needs $n_X \le 1$ and $n_Z$ even. $n_X = 0$ is `ZZZ`
($n_Z = 3$): fail. $n_X = 1$: the single X-part letter is $X$ (then $n_Z = 2$, success) or $Y$ (then $n_Z = 3$, fail).
Survivors: `XZZ`, `ZXZ`, `ZZX`. Failures: $27 - 3 = 24$.

**8.7** (a) See (8.9): $6\cdot\frac p3(1-p)^2 = 2p(1-p)^2$; $18\cdot\frac{p^2}{9}(1-p) = 2p^2(1-p)$; $24\cdot\frac{p^3}{27} = \frac89p^3$.
The first two sum to $2p(1-p)[(1-p)+p] = 2p(1-p) = 2p - 2p^2$.
(b) $P_L - p = p - 2p^2 + \frac89p^3 = p\,(1 - 2p + \frac89p^2)$. The quadratic $\frac89p^2 - 2p + 1$ has roots
$p = \frac{2 \pm \sqrt{4 - 32/9}}{16/9} = \frac{2 \pm 2/3}{16/9}$, i.e. $\frac{8/3}{16/9} = \frac32$ and $\frac{4/3}{16/9} = \frac34$.
So $P_L - p = \frac89p(p - \frac34)(p - \frac32)$. For $0 < p < \frac34$: $p > 0$, $(p - \frac34) < 0$, $(p - \frac32) < 0$, product
positive. Hence $P_L > p$.
(c) $P_L/p = 2 - 2p + \frac89p^2 \to 2$. Near $p = 0$ only weight-1 patterns matter; each has probability $\approx p/3$, and 6
of them fail, so $P_L \approx 6\cdot\frac p3 = 2p$.

**8.8** With $a = 1-p$, $b = p$: $(a+b)^3 = a^3 + 3a^2b + 3ab^2 + b^3 = 1$ and $(a-b)^3 = a^3 - 3a^2b + 3ab^2 - b^3 = (1-2p)^3$.
Subtracting: $(a+b)^3 - (a-b)^3 = 2(3a^2b + b^3)$, so $3a^2b + b^3 = \frac{1 - (1-2p)^3}{2}$. The left side is
$3p(1-p)^2 + p^3$, the probability of an odd number of flips. Expanded: $3p - 6p^2 + 4p^3$.

**8.9** (a) Ancilla 4 reads 1, ancilla 3 reads 0: syndrome `01`. The decoder applies `IIX` to clean data, creating the
data error $X_2$. In this round that is a weight-1 error, not a logical error; a later round would see syndrome `01`
again and remove it, if that round is not itself faulty. (b) $\text{CNOT}(2\to4)$ copies $Z_4$ backward: $Z_4 \mapsto Z_2Z_4$.
The data now carry $Z_2$ (the $Z_4$ part only changes the ancilla's phase, which a Z measurement does not see). $Z_2$ has
syndrome `00` and is a logical Z (`IIZ` $\sim$ `ZII`): an undetected logical error from one fault. (Both verified on the
five-qubit simulator.)

**8.10** (a) `IZI` $=$ `ZII`$\cdot$`ZZI` and `ZZZ` $=$ `ZII`$\cdot$`IZZ`. On a code state, `ZZI` and `IZZ` act as $+1$, so
`IZI`$|\psi_L\rangle$ = `ZII`$\cdot$`ZZI`$|\psi_L\rangle$ = `ZII`$|\psi_L\rangle$, and likewise for `ZZZ`. Directly: each of
`ZII`, `IZI`, `ZZZ` gives $+1$ on $|000\rangle$ and $-1$ on $|111\rangle$ (an odd number of Z's on three 1's).
(b) Qubit by qubit: $X\cdot I = X$; $X\cdot Z = -iY$; $X\cdot Z = -iY$. Product: $(-i)^2\,XYY = -$`XYY`. Since `IZZ` acts as $+1$,
`XXX` acts as `XXX`$\cdot$`IZZ` $= -$`XYY`, i.e. `XYY` acts as $-\bar X$: the logical X up to a global phase.

**8.11** Expected output of Example 8.4: `(1, 1) IXI`, `True False`, `[0, 6, 18, 24]`, `0.028`, `0.180889`, `0.244`. Your own
$n_X$/$n_Z$ rule should agree with `three.failures` on all 64 rows (the verification script checks exactly this).

**8.12**

| $p$ | prediction $3p^2-2p^3$ | rate | 95% Wilson interval | $z$ |
|---|---|---|---|---|
| 0.05 | 0.00725 | 0.0072467 | [0.006830, 0.007689] | $-0.02$ |
| 0.1 | 0.028 | 0.0281067 | [0.027282, 0.028955] | $0.25$ |
| 0.2 | 0.104 | 0.1050333 | [0.103492, 0.106595] | $1.31$ |
| 0.3 | 0.216 | 0.21744 | [0.215360, 0.219535] | $1.36$ |
| 0.5 | 0.5 | 0.50104 | [0.498510, 0.503570] | $0.81$ |

The furthest is $p = 0.3$ ($z = 1.36$). Not surprising: if the five $z$ values were independent standard normal, the
chance that the largest $|z|$ is at least 1.36 would be $1 - (1 - 0.174)^5 \approx 0.61$. (The four positive values in a row
might look like a pattern; with five points, a run like this is common. Chapter 10 §D.4 explains why the project fixed a
rule in advance instead of reacting to such impressions.)

**8.13** (a) Unchanged: $(0, 6, 18, 24)$. (b) Under bit-flip noise the Y-table fails on *every* non-identity pattern: a single
`XII` gets correction `YII` and residual $YX \propto Z$ on qubit 0, a logical Z; a double flip such as `XXI` gets
correction `IIY` and residual `XXY` (a logical Y up to phase); `XXX` is not seen. So $P_L = 1 - (1-p)^3$, which is $0.271$ at
$p = 0.1$ (against $0.028$ for the X-table, and $0.1$ for no code). (c) The two tables differ by a logical Z on each
non-trivial entry (`YII` $= i\,$`XII`$\cdot$`ZII`). Under depolarizing noise, X and Y are equally likely, so the Y-table simply
swaps which of them is "fixed" and which becomes a logical Z: the counts are the same. Under bit-flip noise only X
occurs, and the Y-table turns every correctable X into a logical Z. *Moral:* the decoder's choices must match the noise.

**8.14** No model solution; this is your own implementation. Acceptance criteria:

1. Seed, shot numbers and the pass rule are written down (e.g. in the docstring) before the first run.
2. Your encoder reproduces $\alpha|000\rangle + \beta|111\rangle$ for at least two hand-picked inputs, e.g. $|0\rangle$ and
   $(|0\rangle + i|1\rangle)/\sqrt2$, compared amplitude by amplitude.
3. Your syndrome comes from projectors and the Born rule; for the 8 X-only patterns it reproduces the table of D.3 with
   probability 1.
4. Exact values to compare with: $P_L = 0.00725$, $0.028$, $0.104$ at $p = 0.05$, $0.1$, $0.2$. With $2\times10^4$ shots the
   standard errors are about $0.0006$, $0.0012$, $0.0022$, so a 99% check allows about 2.6 standard errors either side.
5. The final sentences say what the from-scratch route checks that the fast route cannot: the encoder, the actual
   measurement and collapse, and that "failure = anticommutes with a logical" agrees with "fidelity < 1"; and what it
   does *not* check (noisy measurements, other noise models).

Ask Claude to review your code against these criteria rather than to write it.
