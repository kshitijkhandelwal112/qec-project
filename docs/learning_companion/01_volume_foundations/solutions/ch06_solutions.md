# Solutions to Chapter 6 exercises

*Every numerical answer below is checked by `docs/learning_companion/verification/verify_ch06.py` (checks whose
names start with the exercise number). Try each exercise before reading its solution.*

---

**6.1** (Model answer.) "A Pauli $P$ satisfies $P^2 = I$. If $Pv = \lambda v$, applying $P$ twice gives $\lambda^2 v$,
but $P^2 v = v$, so $\lambda^2 = 1$ and $\lambda = \pm1$. The results of measuring an observable are its
eigenvalues, so the only possible results are $+1$ and $-1$."

**6.2** Only $Z$: $Z|0\rangle = +|0\rangle$. $X|0\rangle = |1\rangle$ and $Y|0\rangle = i|1\rangle$; neither is a multiple of
$|0\rangle$, so $|0\rangle$ is not an eigenvector of $X$ or $Y$.

**6.3** Two clashes (positions 0 and 1), so they commute: $(-1)^2 = 1$. Directly:
$\texttt{XX}\cdot\texttt{ZZ} = (XZ)\otimes(XZ) = (-iY)\otimes(-iY) = -YY$ and
$\texttt{ZZ}\cdot\texttt{XX} = (ZX)\otimes(ZX) = (iY)\otimes(iY) = -YY$: equal. It is surprising because $X$ and $Z$
anticommute on each qubit separately; the two minus signs cancel.

**6.4** Measuring qubit 0 of $\alpha|000\rangle+\beta|111\rangle$ collapses the state to $|000\rangle$ (probability
$|\alpha|^2$) or $|111\rangle$ (probability $|\beta|^2$), Chapter 5 §D.8. The product of the two $\pm1$ results would
still be $+1$, the correct parity, but the superposition, and with it $\alpha$ and $\beta$, is destroyed. The
friend's method gets the right syndrome and loses the data. A true $Z_0Z_1$ measurement asks only for the parity
and leaves the state unchanged (D.6).

**6.5**
$YZ = \begin{pmatrix}0&-i\\i&0\end{pmatrix}\begin{pmatrix}1&0\\0&-1\end{pmatrix} = \begin{pmatrix}0& i\\ i&0\end{pmatrix} = iX$;
$ZY = \begin{pmatrix}1&0\\0&-1\end{pmatrix}\begin{pmatrix}0&-i\\i&0\end{pmatrix} = \begin{pmatrix}0&-i\\-i&0\end{pmatrix} = -iX$.

**6.6**
(a) $XY = iZ$, $YY = I$, $ZY = -iX$; phase $i\cdot(-i) = 1$: **$+$`ZIX`**.
(b) **$+$`ZIZ`** (worked in (6.6)).
(c) $XZ = -iY$, $ZX = iY$, $IY = Y$, $YI = Y$; phase $(-i)(i) = 1$: **$+$`YYYY`**.

**6.7** Clash counts: (a) `XZIY`/`ZXYI`: positions 0 (X/Z) and 1 (Z/X); positions 2 (I/Y) and 3 (Y/I) are not
clashes. $c = 2$, **commute**. (b) `XXXX`/`ZZII`: $c = 2$, **commute**. (c) `XZZXI`/`IXZZX`: positions 1 (Z/X) and
3 (X/Z), $c = 2$, **commute**. (These are two checks of the five-qubit code, which you will meet in Volume II.)
(d) `YYY`/`XXX`: $c = 3$, **anticommute**. (e) `XXXX`/`ZIII`: $c = 1$, **anticommute**.

**6.8** (a) $\Pi_+ = \frac12\begin{pmatrix}1&1\\1&1\end{pmatrix}$, $\Pi_- = \frac12\begin{pmatrix}1&-1\\-1&1\end{pmatrix}$.
$\Pi_+|0\rangle = \frac12(1, 1)^T$, squared length $\frac14+\frac14 = \frac12$; normalised: $|+\rangle$.
$\Pi_-|0\rangle = \frac12(1,-1)^T$, probability $\frac12$; normalised: $|-\rangle$. So measuring $X$ on $|0\rangle$ gives
$\pm1$ with probability $\frac12$ each and leaves $|\pm\rangle$.
(b) The state contains only $|01\rangle$ and $|10\rangle$, and on each $Z_0Z_1 = (+1)(-1) = (-1)(+1) = -1$. So the state is
a $-1$ eigenvector: result $-1$ with certainty. $X_0X_1$ flips both bits, swapping $|01\rangle \leftrightarrow |10\rangle$,
so it maps the state to itself: $X_0X_1 = +1$.

**6.9** (a) $\text{CNOT}(I\otimes X)\text{CNOT}|a,b\rangle = \text{CNOT}(I\otimes X)|a, b\oplus a\rangle = \text{CNOT}|a, b\oplus a\oplus1\rangle
= |a, b\oplus a\oplus 1\oplus a\rangle = |a, b\oplus1\rangle = (I\otimes X)|a,b\rangle$. So $X_t\mapsto X_t$.
(b) By (6.9), $X_cZ_t \mapsto (X_cX_t)(Z_cZ_t)$. Qubit by qubit: control $XZ = -iY$, target $XZ = -iY$. Total
$(-i)^2\,YY = -YY$, i.e. **`XZ` → −`YY`**, as in Table 6.2.

**6.10** `XZIY`: $x = 1001$, $z = 0101$. `ZXYI`: $x = 0110$, $z = 1010$.
$x_A\cdot z_B = 1+0+0+0 = 1$, $z_A\cdot x_B = 0+1+0+0 = 1$; sum $= 0 \pmod 2$: commute, agreeing with 6.7(a).

**6.11** $H$: $m_{00} = m_{01} = m_{10} = \frac{1}{\sqrt2}$, $m_{11} = -\frac{1}{\sqrt2}$. Coefficients: $I$: $0$;
$X$: $\frac{1}{\sqrt2}$; $Y$: $\frac{i(0)}{2} = 0$; $Z$: $\frac{1}{\sqrt2}$. So $H = (X+Z)/\sqrt2$.
$S$: $m_{00} = 1$, $m_{11} = i$, off-diagonal 0. $S = \frac{1+i}{2}I + \frac{1-i}{2}Z$. (Check the bottom-right
entry: $\frac{1+i}{2} - \frac{1-i}{2} = i$. ✓)

**6.12** The single-qubit table is Example 6.2. Of the 27 weight-2 errors, exactly **3** have syndrome `00`:
`ZZI`, `IZZ`, `ZIZ`. Reason: by (6.14), the syndrome is $S_Zx_e$, which is zero only for $x_e = 000$ or $111$; a
weight-2 error cannot have $x_e = 111$, so $x_e = 000$, which means both letters are $Z$. These are harmless:
`ZZI` and `IZZ` are the checks themselves, and every code state is a $+1$ eigenvector of them (D.6), so they act
as the identity; `ZIZ` $=$ `ZZI`·`IZZ` (6.6), so it also acts as the identity. In contrast, a weight-1 $Z$ such as
`ZII` maps $\alpha|000\rangle+\beta|111\rangle$ to $\alpha|000\rangle-\beta|111\rangle$, a *different* code state: a logical
error the code cannot see. (Both facts verified.) "Some undetected errors are harmless because they act trivially
on the code" is called *degeneracy*; Chapter 9 §9.5.

**6.13** For `YII` the integer codes are `[2, 0, 0]`, so `x = [1, 0, 0]` and `z = [1, 0, 0]`.
For the checks `ZZI`, `IZZ`: `self._stab_x` $= \begin{pmatrix}0&0&0\\0&0&0\end{pmatrix}$,
`self._stab_z` $= \begin{pmatrix}1&1&0\\0&1&1\end{pmatrix}$.
`x @ self._stab_z.T` $= (1\cdot1+0+0,\ 1\cdot0+0+0) = (1, 0)$; `z @ self._stab_x.T` $= (0, 0)$. Sum mod 2:
**(1, 0)**, the same as `XII` (Example 6.2).

**6.14** Circuit: ancilla $a$ in $|0\rangle$; $\text{CNOT}(1\to a)$; $\text{CNOT}(2\to a)$; measure $Z_a$. Let
$V = \text{CNOT}(2\to a)\,\text{CNOT}(1\to a)$. Step 1: measuring $Z_a$ after $V$ equals measuring $V^\dagger Z_aV$ before.
Step 2: $V^\dagger Z_aV = \text{CNOT}(1\to a)[\text{CNOT}(2\to a)Z_a\text{CNOT}(2\to a)]\text{CNOT}(1\to a) = \text{CNOT}(1\to a)\,Z_2Z_a\,\text{CNOT}(1\to a) = Z_1Z_2Z_a$.
Since $Z_a = +1$ on the initial ancilla, this is a measurement of $Z_1Z_2$. (Verified for the 4-qubit operator.)

**6.15** By Theorem 6.2, $AB = (-1)^cBA$, so at least one holds. If both held, $BA = AB = -BA$, so $2AB = 0$ and
$AB = 0$. But $A^2 = B^2 = I$, so $(AB)(BA) = AB^2A = A^2 = I$: $AB$ is invertible and cannot be 0. Contradiction.
("Never both" is exactly where $AB \ne 0$ is needed.)

**6.16** Let $W = (H\otimes H)\,\text{CNOT}\,(H\otimes H)$ and conjugate step by step ($H\otimes H$ first, then CNOT
with control 0, then $H\otimes H$):
- $X_0 \to Z_0 \to Z_0 \to X_0$;
- $X_1 \to Z_1 \to Z_0Z_1 \to X_0X_1$;
- $Z_0 \to X_0 \to X_0X_1 \to Z_0Z_1$;
- $Z_1 \to X_1 \to X_1 \to Z_1$.

These are the CNOT rules (6.11) with **control 1 and target 0**: $X$ on the new control (qubit 1) is copied to the
new target ($X_1\to X_0X_1$), and $Z$ on the new target (qubit 0) is copied to the new control ($Z_0\to Z_0Z_1$).
Multiplying the $4\times4$ matrices confirms
$W = \begin{pmatrix}1&0&0&0\\0&0&0&1\\0&0&1&0\\0&1&0&0\end{pmatrix}$, the reversed CNOT. (Verified.)
*Why only up to a phase:* if two unitaries $W$ and $W'$ conjugate every Pauli in the same way, then $W'^\dagger W$
commutes with every Pauli string, hence (by the two-qubit version of D.9) with every $4\times4$ matrix, so it is a
multiple $cI$. The translator argument fixes $W$ only up to that number $c$; the matrix product shows $c = 1$.

**6.17** No model solution is given. This is your independent implementation. Acceptance criteria:

1. `multiply` and `commute` agree with `to_matrix` (by `np.allclose` of $AB$ with phase·$C$, and of $AB$ with
   $\pm BA$) on at least 1000 random pairs of lengths 1–5, including pairs containing `I`-only labels.
2. They agree with `pauli.pauli_multiply` and `pauli.paulis_commute` on the same pairs.
3. `conjugate_by_cnot` and `conjugate_by_h` agree with `U @ to_matrix(label) @ U.conj().T`, where `U` comes from
   `statevector.operator_on`, for all $4^n$ labels with $n \le 3$ and every choice of qubits. They must reproduce
   the two minus signs of Table 6.2 and $HYH = -Y$.
4. Invalid input (different lengths, letters outside `IXYZ`) raises `ValueError`.
5. A short written report: number of cases, disagreements found (hopefully none in the final version), and one
   bug a test caught.

Ask Claude to *review* your code and tests against these criteria, not to write them.
