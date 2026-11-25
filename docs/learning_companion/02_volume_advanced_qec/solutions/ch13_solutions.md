# Solutions to Chapter 13 exercises

*Numerical answers are checked by `docs/learning_companion/verification/verify_ch13.py` (checks named after the
section or exercise). Try each exercise before reading its solution.*

---

**13.1** (Model answer.) "An $X$-type check $X^{\mathbf r}$ has an $X$ on every qubit where $\mathbf r$ has a 1. A phase flip $Z_j$ on one of
those qubits clashes there (since $XZ = -ZX$) and nowhere else: one clash, so the check anticommutes with the error and
reports $-1$. A bit flip $X_j$ never clashes with an all-$X$ check, so $X$-type checks are blind to bit flips and see only
phase flips."

**13.2** Every pair of checks must commute, or the code space is empty (Chapter 11, (11.2)). An $X$-type and a $Z$-type check
clash exactly where both have a 1, so the number of clashes is their overlap, which must be even (Theorem 6.2). `XXI` and
`ZII` overlap on qubit 0 only: one clash, they anticommute, and no state is a $+1$ eigenvector of both.

**13.3** The Steane code uses the Hamming matrix **twice**: as $Z$-type checks, which locate a bit flip, and as $X$-type checks,
which locate a phase flip. A $Y$ error shows up in both halves. So it corrects any single-qubit Pauli error ($X$, $Y$ or $Z$)
and, by the discretisation argument of Chapter 9 §D.6, any error on a single qubit.

**13.4** $H_X$ has no rows; $H_Z = \left(\begin{smallmatrix}1&1&0\\0&1&1\end{smallmatrix}\right)$. $k = 3 - 0 - 2 = 1$. $d_X$: words with $H_Z\mathbf a = 0$
are $000$, $111$; $111\notin\operatorname{row}H_X = \{000\}$, so $d_X = 3$. $d_Z$: every $\mathbf b$ satisfies $H_X\mathbf b = 0$ (no rows), and
$\operatorname{row}H_Z = \{000, 110, 011, 101\}$ (the even words), so the lightest $\mathbf b$ outside it is any single bit: $d_Z = 1$.
$d = \min(3, 1) = 1$: $[[3,1,1]]$, as in Chapter 8.

**13.5** Each $Z$ row has two adjacent 1s inside one block. The $X$ row $111111000$ covers blocks 1 and 2 completely, so it
overlaps a $Z$ row of block 1 or 2 on 2 positions and a row of block 3 on 0. Likewise for $000111111$. All overlaps are even:
$H_XH_Z^{T} = 0$. $k = 9 - 2 - 6 = 1$.

**13.6** $\operatorname{wt}(X^{\mathbf a}Z^{\mathbf b}) = \vert\operatorname{supp}\mathbf a\cup\operatorname{supp}\mathbf b\vert$. Cases ($W$ has the zero word and seven words
of weight 4; two different non-zero words overlap on 2 positions):
- $\mathbf a = \mathbf b = 0$: weight 0 (1 element).
- exactly one of them non-zero: weight 4 (7 + 7 = 14 elements).
- $\mathbf a = \mathbf b \ne 0$: weight 4, and on each of the 4 qubits the letter is $Y$ ($XZ\propto Y$): 7 $Y$-type elements, e.g.
  `IIIYYYY`.
- $\mathbf a\ne\mathbf b$, both non-zero: $4 + 4 - 2 = 6$ ($7\times6 = 42$ elements).
Total weight 4: $14 + 7 = 21$; weight 6: 42; $1 + 21 + 42 = 64$.

**13.7** $Z^{\mathbf r}|\mathbf c\oplus\mathbf 1\rangle = (-1)^{\mathbf r\cdot(\mathbf c\oplus\mathbf 1)}|\mathbf c\oplus\mathbf 1\rangle$, and
$\mathbf r\cdot(\mathbf c\oplus\mathbf 1) = \mathbf r\cdot\mathbf c + \mathbf r\cdot\mathbf 1 = 0 + \operatorname{wt}(\mathbf r) = 0 + 4 \equiv 0$. So every term is fixed and
$Z^{\mathbf r}|1_L\rangle = |1_L\rangle$. (It uses $\mathbf r\cdot\mathbf c = 0$, true because $\mathbf c\in W\subseteq\ker\mathbf h$, and the even weight of the
rows.)

**13.8** (a) $P_L(0.01) = 1.578\times10^{-3}$; $P_L/p = 0.158$. (b) The $w = 2$ term is $147(p/3)^2(1-p)^5 = \frac{147}{9}p^2(1 + O(p))$.
Setting $693(p/3)^3 = 0.1\times147(p/3)^2$ gives $231p = 14.7$, $p\approx0.064$; keeping the $(1-p)$ factors,
$231p = 14.7(1-p)$, $p\approx0.060$. So the "$16.3p^2$" approximation is good to about 10% up to $p\approx0.06$.

**13.9** $X_0Z_5\cdot Y_0Z_6 \propto Z_0Z_5Z_6$ (`ZIIIIZZ`): a $Z$-string on the weight-3 codeword $\{0,5,6\}$; it anticommutes
with $\bar X = X^{\otimes7}$ (3 clashes) and commutes with $\bar Z$: class of $\bar Z$. $X_0Z_5\cdot X_6Y_5\propto X_0X_5X_6$ (`XIIIIXX`): class of
$\bar X$. $Y_0Z_6\cdot X_6Y_5\propto Y_0Y_5Y_6$ (`YIIIIYY`): anticommutes with both: class of $\bar Y$.

**13.10**

| $p$ | rate | 95% Wilson | prediction | p-value | $z$ |
|---|---|---|---|---|---|
| 0.02 | $1026/170000 = 6.035\times10^{-3}$ | [5.678, 6.415]$\times10^{-3}$ | $6.099\times10^{-3}$ | 0.750 | −0.34 |
| 0.05 | $1374/40000 = 0.03435$ | [0.03261, 0.03618] | 0.03436 | 1.000 | −0.01 |
| 0.1 | $4661/40000 = 0.1165$ | [0.1134, 0.1197] | 0.1154 | 0.494 | 0.69 |
| 0.2 | $12914/40000 = 0.3229$ | [0.3183, 0.3275] | 0.3242 | 0.571 | −0.57 |

Furthest: $p = 0.1$ ($z = 0.69$), still well inside the expected scatter.

**13.11** (Model answer.) "Arm F samples an error pattern and asks `StabilizerCode.failures` whether decoding fails; the prediction
was built from the same function's counts. If that function had a bug, both would carry it and still agree. Arm S never calls
it: it encodes a real state, applies the error, measures the six checks as observables, applies the table's correction, and
compares states. A bug in the failure rule would therefore make arm S disagree with the prediction while arm F still agreed. Arm F
is still useful: it checks that the error sampler produces the right error probabilities."

**13.12** The counts do not change (verified). Reordering the checks permutes the syndrome bits, which relabels syndromes but
does not change *which errors share a syndrome*. The table stores, for each group, the first lightest error in the listing
order of the $4^7$ patterns, which does not depend on the order of the checks. So the same corrections are stored and the same
errors fail.

**13.13** *Acceptance criteria* are in the exercise (decision L12). Values to check your predictions against: (a) rows of $\mathbf h_{15}$
have weight 8 and any two overlap on 4, so $\mathbf h_{15}\mathbf h_{15}^{T} = 0$; $k = 15 - 4 - 4 = 7$; every non-zero word of
$\operatorname{row}\mathbf h_{15}$ has weight 8, while the Hamming(15,11) code has weight-3 words, so $d_X = d_Z = 3$: a $[[15,7,3]]$ code
(verified with the library). (d) It corrects every single-qubit error and stores $7/15\approx0.47$ logical qubits per physical
qubit, against $1/7\approx0.14$ for Steane. (e) $\mathbf h'$ has rank $4 = n/2$ and the code is self-dual, so
$k = 8 - 4 - 4 = 0$: the stabilizers fix a single state and nothing is stored (verified).
