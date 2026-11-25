# Chapter 6. Gates and Pauli Operators: the Algebra of Quantum Errors

*Volume I, Chapter 6. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 5–7 hours.
Target levels: L2 (mathematics), L3 (read and test `src/qec/pauli.py`). ✔ revisit after linear algebra
(eigenvectors, projectors and the ⭑ sections become routine there).*

---

## A. Learning objectives

After this chapter you should be able to:

1. **Multiply** gates as matrices, explain why the order matters, and check that a matrix is unitary and/or
   Hermitian.
2. **Derive** the Pauli product rules ($X^2 = I$, $XY = iZ$, $YX = -iZ$, $Y = iXZ$, …) by matrix
   multiplication, and use Table 6.1 fluently.
3. **Explain** why every Pauli operator has eigenvalues $+1$ and $-1$ only, and translate between a
   measurement result $m = \pm1$ and the repository's syndrome bit $b = (1-m)/2$.
4. **Multiply** Pauli strings such as `"XYZ"` and `"ZZZ"` qubit by qubit, keeping track of the phase.
5. **Decide** in one line whether two Pauli strings commute or anticommute by counting clashes, and **prove**
   that this rule is correct.
6. **Compute** what measuring a Pauli observable such as $Z_0Z_1$ does to a state, using the projectors
   $(I \pm P)/2$, and **prove** that an error which anticommutes with a check flips that check's result.
7. **Track** how $X$ and $Z$ errors move through $H$ and CNOT gates ("CNOT copies $X$ forward and $Z$
   backward"), and use this to explain how an ancilla qubit measures $Z_0Z_1$.
8. **Write** a Pauli in binary $(x|z)$ form and compute commutation and syndromes as GF(2) arithmetic, exactly
   as `src/qec/codes.py` does.

## B. Prerequisite check and QFF recap map

| Topic | QFF first | Here |
|---|---|---|
| Matrices act on kets; order of gates | P1 §3.1 | D.1 |
| Unitary = evolution; gates can be undone | P1 §3.2–3.3 | D.1 |
| Eigenvectors; Hermitian = measurement; Hermitian vs unitary | P1 §3.5–3.7 | D.3 (recap, then extended to many qubits) |
| Outer products, $AB \ne BA$ | P1 §2.5–2.6 | D.6 (projectors) — supplementary |
| Hadamard; Pauli gates X, Y, Z ("each squares to I, and any two anticommute") | P2 §2.1–2.2 | D.2 |
| $HZH = X$, $HXH = Z$ | P2 §2.4 | D.7 |
| CNOT, Bell state, GHZ | P2 §3.1–3.3, §3.5 | D.7, Example 6.4 |
| H on both qubits reverses a CNOT ("identity 1") | P2 §4.2 | Exercise 6.16 ⭑ |

From this book you need: Chapter 3 (XOR, dot product mod 2; used in D.8), Chapter 4 §D.3 (syndrome $s = He$;
used in D.8), and Chapter 5 (states, tensor products, measuring one qubit, qubit order).

**Mathematics introduced here from scratch:** conjugate transpose, unitary and Hermitian matrices (D.1),
eigenvalues and eigenvectors (D.3), the tensor product of *matrices* and the mixed-product rule (D.4),
projectors (D.6), conjugation $UPU^\dagger$ (D.7). Your linear algebra course will treat each of these
generally; here you only need them for $2\times2$ and small Kronecker-product matrices.

**Notation used from this chapter on.** Qubits are numbered from 0, as in the repository. $Z_0Z_1$ means
"$Z$ on qubit 0 and $Z$ on qubit 1, identity elsewhere", which on three qubits is the label `"ZZI"`. Many
textbooks (and parts of `SYLLABUS.md` written before this decision) number qubits from 1 and would write the
same operator $Z_1Z_2$. Always check which convention a source uses.

## C. Motivation and intuition

In Chapter 4 a classical error was a bit vector $e$, and everything the decoder needed followed from one
formula: the syndrome $s = He$. Chapters 7–19 need the quantum version of that toolkit, and this chapter
builds it. There are three jobs.

1. **Name the errors.** A quantum error is not a bit vector; it is an *operation* applied to the state. The
   errors the whole project simulates are products of three $2\times2$ matrices, $X$ (bit flip), $Z$ (phase
   flip) and $Y$ (both). In the repository they are strings such as `"XIZ"`. We need their algebra: what is
   $X$ followed by $Z$? Does the order matter?
2. **Predict which checks an error triggers.** A quantum code's checks are *also* Pauli strings, such as
   $Z_0Z_1$ (`"ZZI"`). The quantum analogue of "$s = He$" turns out to be: **the syndrome bit is 1 exactly when
   the error anticommutes with the check.** Section D.5 gives a one-line rule for deciding that, and D.6 proves
   why it is the right rule.
3. **Follow errors through circuits.** Checks are measured with circuits made of CNOT and $H$ gates. An error
   in the middle of such a circuit does not stay put: a CNOT can turn one $X$ error into two. Section D.7 gives
   the rules, which are the seed of everything in Volume III about "circuit-level noise".

A useful one-sentence summary to keep in mind: *Pauli operators play two roles at once. Applied to a state they
are errors; measured, they are checks. This chapter is about what happens when the two roles meet.*

## D. Formal theory

### D.1 Gates as matrices (recap, with the definitions we need)

**Matrix times vector.** A one-qubit gate is a $2\times2$ matrix $U$, and applying it to $|\psi\rangle$ means
the matrix–vector product $U|\psi\rangle$ (QFF P1 §3.1). Row $i$ of the result is row $i$ of $U$ "dotted" with
the column:

$$
\begin{pmatrix} a & b \\ c & d \end{pmatrix}\begin{pmatrix}\alpha\\\beta\end{pmatrix}
= \begin{pmatrix} a\alpha + b\beta \\ c\alpha + d\beta \end{pmatrix}.
$$

**Order.** "First $A$, then $B$" is the product $BA|\psi\rangle$: the matrix written *nearest the ket acts
first*. Circuits are drawn left to right, but the matrices are written right to left. Order matters, because
matrix multiplication is not commutative. Example: $H X |0\rangle = H|1\rangle = |-\rangle$, but
$X H |0\rangle = X|+\rangle = |+\rangle$. (Both verified.)

**Conjugate transpose.** For a matrix $A$, $A^\dagger$ ("$A$ dagger") is obtained by transposing (swapping
rows and columns) *and* taking the complex conjugate of every entry ($i \to -i$):

$$
A = \begin{pmatrix} 1 & 2i \\ 3 & 4 \end{pmatrix} \quad\Longrightarrow\quad
A^\dagger = \begin{pmatrix} 1 & 3 \\ -2i & 4 \end{pmatrix}.
$$

Two properties are used constantly: $(AB)^\dagger = B^\dagger A^\dagger$ (order reverses), and
$(A^\dagger)^\dagger = A$.

**Unitary.** $U$ is **unitary** if $U^\dagger U = I$, i.e. $U^\dagger$ is the inverse of $U$. Every gate is
unitary (QFF P1 §3.2), which is why any gate can be undone: apply $U^\dagger$. This is the reason
error correction is possible at all: if we *know* an error $E$ happened, we can apply $E^\dagger$ and remove
it. (A measurement, in contrast, cannot be undone; Chapter 5 §D.2.)

**Hermitian.** $A$ is **Hermitian** if $A^\dagger = A$. Hermitian matrices describe *measurements*
(observables; QFF P1 §3.6). QFF P1 §3.7 warns not to confuse the two properties: a general gate is unitary but
not Hermitian (e.g. $S$), and a general observable is Hermitian but not unitary. The Pauli matrices are the
important exception: they are **both** (D.2), and that is exactly why they can be errors *and* checks.

### D.2 The Pauli matrices and their products

$$
I = \begin{pmatrix}1&0\\0&1\end{pmatrix},\quad
X = \begin{pmatrix}0&1\\1&0\end{pmatrix},\quad
Y = \begin{pmatrix}0&-i\\i&0\end{pmatrix},\quad
Z = \begin{pmatrix}1&0\\0&-1\end{pmatrix}. \tag{6.1}
$$

**What they do to basis states.**

| | on $\lvert0\rangle$ | on $\lvert1\rangle$ | in words |
|---|---|---|---|
| $X$ | $\lvert1\rangle$ | $\lvert0\rangle$ | bit flip (the quantum NOT) |
| $Z$ | $\lvert0\rangle$ | $-\lvert1\rangle$ | phase flip: sign of the $\lvert1\rangle$ part changes |
| $Y$ | $i\lvert1\rangle$ | $-i\lvert0\rangle$ | bit flip *and* phase flip, with a factor $i$ |

**Each squares to the identity.** Compute $X^2$:

$$
X^2 = \begin{pmatrix}0&1\\1&0\end{pmatrix}\begin{pmatrix}0&1\\1&0\end{pmatrix}
= \begin{pmatrix}0\cdot0+1\cdot1 & 0\cdot1+1\cdot0\\ 1\cdot0+0\cdot1 & 1\cdot1+0\cdot0\end{pmatrix} = I.
$$

The same computation gives $Z^2 = I$, and for $Y$: $Y^2 = \begin{pmatrix}(-i)(i) & 0\\ 0 & (i)(-i)\end{pmatrix} = I$,
because $(-i)(i) = -i^2 = 1$. In words: **applying the same Pauli twice does nothing.** (A bit flipped twice is
back where it started.)

**Products of two different Paulis.** Compute $XY$ entry by entry:

$$
XY = \begin{pmatrix}0&1\\1&0\end{pmatrix}\begin{pmatrix}0&-i\\i&0\end{pmatrix}
= \begin{pmatrix} 0\cdot0 + 1\cdot i & 0\cdot(-i) + 1\cdot0 \\ 1\cdot0 + 0\cdot i & 1\cdot(-i) + 0\cdot 0\end{pmatrix}
= \begin{pmatrix} i & 0 \\ 0 & -i\end{pmatrix} = iZ .
$$

And in the other order:

$$
YX = \begin{pmatrix}0&-i\\i&0\end{pmatrix}\begin{pmatrix}0&1\\1&0\end{pmatrix}
= \begin{pmatrix} -i & 0 \\ 0 & i\end{pmatrix} = -iZ .
$$

So $XY = iZ$ but $YX = -iZ$: **swapping the order changes the sign**. Doing the other four products the same
way (Exercise 6.5 asks you to do two of them) gives the complete table. (All 16 entries verified against the
matrices and against `pauli.pauli_multiply`.)

**Table 6.1.** Product (row) × (column).

| × | $I$ | $X$ | $Y$ | $Z$ |
|---|---|---|---|---|
| $I$ | $I$ | $X$ | $Y$ | $Z$ |
| $X$ | $X$ | $I$ | $iZ$ | $-iY$ |
| $Y$ | $Y$ | $-iZ$ | $I$ | $iX$ |
| $Z$ | $Z$ | $iY$ | $-iX$ | $I$ |

**How to remember it.** Write the letters in a circle $X \to Y \to Z \to X$. Going *forwards* around the
circle gives $+i$ times the third letter ($XY = iZ$, $YZ = iX$, $ZX = iY$); going *backwards* gives $-i$
($YX = -iZ$, $ZY = -iX$, $XZ = -iY$). This is exactly how `src/qec/pauli.py` stores the rule (its `_PRODUCTS`
dictionary; §G).

**Three consequences used everywhere.**

1. **Anticommutation.** For two *different* non-identity Paulis $A, B$, $AB = -BA$ (read off Table 6.1; e.g.
   $XZ = -iY = -(iY) = -ZX$). Matrices with $AB = -BA$ are said to **anticommute**; those with $AB = BA$
   **commute**. Every Pauli commutes with itself and with $I$.
2. **$Y = iXZ$.** From the table, $XZ = -iY$, so $iXZ = -i^2Y = Y$. So $Y$ "is" a bit flip and a phase flip
   together, up to the factor $i$. (This is the convention in `src/qec/statevector.py`, comment `# Y = i X Z`,
   and in `tests/test_gates.py::test_y_equals_i_times_x_times_z`.)
3. **Hermitian and unitary.** Each of $X, Y, Z$ equals its own conjugate transpose (for $Y$: transpose gives
   $\begin{pmatrix}0&i\\-i&0\end{pmatrix}$, conjugating gives back $Y$). Being Hermitian with $P^2 = I$ means
   $P^\dagger P = P^2 = I$, so each is also unitary.

**Why phases such as $i$ do not change which error happened.** $Y$ and $XZ$ differ by the factor $i$, a number
of modulus 1. Applied to a state, $Y|\psi\rangle = i\,(XZ|\psi\rangle)$: the two results differ only by a global
phase, which is physically invisible (Chapter 5 §D.4). So "a $Y$ error" and "an $X$ error and a $Z$ error on the
same qubit" are the same physical error. **Phases matter, however, when we multiply operators that we are going
to *measure*** (D.4, D.6): a check $-Z_0Z_1$ is a different check from $+Z_0Z_1$.

### D.3 Eigenvalues: why a Pauli measurement gives $\pm1$

**Eigenvectors from first principles.** A non-zero vector $v$ is an **eigenvector** of a matrix $A$ with
**eigenvalue** $\lambda$ (a number) if

$$
A v = \lambda v. \tag{6.2}
$$

In words: $A$ does not change the *direction* of $v$, it only multiplies it by $\lambda$ (QFF P1 §3.5, "the
states a matrix leaves alone"). Examples with the Paulis:

| Pauli | eigenvector, eigenvalue $+1$ | eigenvector, eigenvalue $-1$ |
|---|---|---|
| $Z$ | $\lvert0\rangle$ | $\lvert1\rangle$ |
| $X$ | $\lvert+\rangle = (\lvert0\rangle+\lvert1\rangle)/\sqrt2$ | $\lvert-\rangle = (\lvert0\rangle-\lvert1\rangle)/\sqrt2$ |
| $Y$ | $\lvert{+i}\rangle = (\lvert0\rangle+i\lvert1\rangle)/\sqrt2$ | $\lvert{-i}\rangle = (\lvert0\rangle-i\lvert1\rangle)/\sqrt2$ |

Check one: $X|-\rangle = \frac{1}{\sqrt2}(X|0\rangle - X|1\rangle) = \frac{1}{\sqrt2}(|1\rangle - |0\rangle) = -|-\rangle$. ✓
(All six verified.)

**Theorem 6.1 (DERIVED).** *If $P^2 = I$, every eigenvalue of $P$ is $+1$ or $-1$.*

*Proof.* Let $Pv = \lambda v$ with $v \ne 0$. Apply $P$ again: $P^2 v = P(\lambda v) = \lambda Pv = \lambda^2 v$.
But $P^2 = I$, so $P^2 v = v$. Hence $v = \lambda^2 v$, i.e. $(\lambda^2 - 1)v = 0$, and since $v \ne 0$,
$\lambda^2 = 1$, so $\lambda = \pm 1$. ∎

This holds for every Pauli *string* too (D.4), because they also square to $I$. In fact each non-identity Pauli
string on $n$ qubits has exactly half of its $2^n$ eigenvalues equal to $+1$ and half to $-1$ (verified
numerically for 40 random strings; ⭑ the reason is that its trace, the sum of the eigenvalues, is 0).

**Measuring an observable (the rule we use).** For a Hermitian observable $P$ with $P^2 = I$ (ESTABLISHED;
QFF P1 §3.6):

- the possible results are its eigenvalues, $m = +1$ or $m = -1$;
- if the state is an eigenvector with eigenvalue $m$, the result is $m$ with certainty and **the state does not
  change**;
- otherwise the result is random, with probabilities given in D.6, and the state jumps to an eigenvector.

**From $\pm1$ to bits.** Measuring $Z$ on one qubit is the ordinary 0/1 measurement: result $+1$ ↔ state
$|0\rangle$ ↔ bit 0, result $-1$ ↔ $|1\rangle$ ↔ bit 1. The repository uses the same correspondence for
syndrome bits:

$$
b = \frac{1-m}{2}, \qquad m = (-1)^b = 1 - 2b. \tag{6.3}
$$

So **syndrome bit 1 means "the check gave $-1$"**. In code: `bits.append((1 - outcome) // 2)` in
`StabilizerCode.measure_syndrome` (`src/qec/codes.py`).

**Expectation value.** The average result is $\langle P\rangle = \langle\psi|P|\psi\rangle = (+1)\Pr(+1) + (-1)\Pr(-1)$.
Since $\Pr(+1) + \Pr(-1) = 1$, solving gives

$$
\Pr(+1) = \frac{1 + \langle P\rangle}{2}. \tag{6.4}
$$

Check with $Z$ on $\alpha|0\rangle + \beta|1\rangle$: $\langle Z\rangle = |\alpha|^2 - |\beta|^2$, so (6.4) gives
$\frac{(|\alpha|^2+|\beta|^2) + (|\alpha|^2-|\beta|^2)}{2} = |\alpha|^2$, the Born rule. ✓ The repository computes
exactly (6.4) inside `pauli.measure_pauli` (`p_plus = (1 + ...) / 2`).

### D.4 Pauli strings on many qubits

**Tensor product of matrices.** Chapter 5 §D.5 combined *states* with $\otimes$. Matrices combine the same way:
$A\otimes B$ (the Kronecker product, `np.kron(A, B)`) is the $4\times4$ matrix that applies $A$ to qubit 0 and
$B$ to qubit 1. Each entry of $A$ multiplies a whole copy of $B$:

$$
A\otimes B = \begin{pmatrix} a_{00}B & a_{01}B \\ a_{10}B & a_{11}B\end{pmatrix},
\qquad\text{e.g.}\quad Z\otimes Z = \begin{pmatrix} 1&0&0&0\\0&-1&0&0\\0&0&-1&0\\0&0&0&1\end{pmatrix}.
$$

**Pauli strings.** A **Pauli string** on $n$ qubits is a tensor product of $n$ single-qubit Paulis. The
repository writes it as a label with one letter per qubit, letter $q$ acting on qubit $q$ (Chapter 5 §D.7):

$$
\texttt{"ZZI"} = Z\otimes Z\otimes I = Z_0Z_1, \qquad \texttt{"XIZ"} = X\otimes I\otimes Z = X_0Z_2 .
$$

Its **weight** is the number of non-identity letters (`pauli.weight("XIZY") == 3`). Weight matters because,
under independent noise, an error of weight $w$ has probability proportional to about $p^w$ (Chapter 1).

**What a $Z$-string does to a basis state.** $Z$ multiplies $|1\rangle$ by $-1$ and leaves $|0\rangle$ alone, so
a string of $Z$'s multiplies a basis state by $(-1)^{\text{(number of 1s under the Z's)}}$. Example:
$Z_0Z_1|011\rangle = (+1)(-1)|011\rangle = -|011\rangle$: one $Z$ meets a 1. So **$Z_0Z_1$ asks for the parity
$q_0 \oplus q_1$**: it gives $+1$ on basis states where qubits 0 and 1 agree and $-1$ where they disagree. This
is the quantum version of the classical parity check of Chapter 2 §D.7.

**Multiplying strings: one qubit at a time.** The rule that makes Pauli strings easy (ESTABLISHED; verified
numerically) is the **mixed-product rule**

$$
(A\otimes B)(C\otimes D) = (AC)\otimes(BD). \tag{6.5}
$$

Why it is true, intuitively: $A\otimes B$ means "do $A$ on qubit 0 and $B$ on qubit 1". Doing $C\otimes D$ and
then $A\otimes B$ means qubit 0 receives $C$ then $A$, i.e. $AC$, and qubit 1 receives $D$ then $B$, i.e. $BD$.
The two qubits never interfere with each other. (Your linear algebra course proves it from the block form.)

So to multiply two Pauli strings, multiply letter by letter with Table 6.1 and **multiply all the phases
together**:

$$
\begin{aligned}
\texttt{XX}\cdot\texttt{ZZ} &= (XZ)\otimes(XZ) = (-iY)\otimes(-iY) = (-i)^2\,YY = -\,\texttt{YY}, \\
\texttt{XYZ}\cdot\texttt{ZZZ} &= (XZ)\otimes(YZ)\otimes(ZZ) = (-iY)\otimes(iX)\otimes I = (-i)(i)\,\texttt{YXI} = +\,\texttt{YXI}, \\
\texttt{ZZI}\cdot\texttt{IZZ} &= (ZI)\otimes(ZZ)\otimes(IZ) = Z\otimes I\otimes Z = +\,\texttt{ZIZ}.
\end{aligned} \tag{6.6}
$$

(All three verified against the matrices and `pauli.pauli_multiply`; the first is also the hand case in
`tests/test_pauli.py::test_multi_qubit_products_match_the_matrices`.) Since each phase is a power of $i$, the
repository adds the *exponents* mod 4 instead of multiplying complex numbers (`power_of_i += power`).

**Phases and Hermiticity.** The product of two Pauli strings is a Pauli string times one of $1, -1, i, -i$.
With phase $\pm1$ the result is Hermitian (an observable we could measure: $-YY$ has eigenvalues $\pm1$);
with phase $\pm i$ it is not ($(iYY)^\dagger = -iYY$). Chapter 11 collects all these operators into the
*Pauli group*.

### D.5 Commute or anticommute? Counting clashes

**The question.** Given Pauli strings $A$ and $B$, is $AB = BA$ or $AB = -BA$? D.6 will show that this one
bit of information is exactly the syndrome bit an error produces on a check. So we want a fast rule.

**Definition.** Call position $j$ a **clash** if $A_j$ and $B_j$ are both non-identity *and different* (e.g.
$X$ against $Z$). Positions where either letter is $I$, or the letters are equal, are not clashes.

**Theorem 6.2 (DERIVED; ESTABLISHED).** *If $A$ and $B$ have $c$ clashes, then $AB = (-1)^c\,BA$. So they commute
when $c$ is even and anticommute when $c$ is odd. In particular, two Pauli strings always do one or the other.*

*Proof.* By the mixed-product rule (6.5), $AB = (A_0B_0)\otimes(A_1B_1)\otimes\cdots$ and
$BA = (B_0A_0)\otimes(B_1A_1)\otimes\cdots$. Compare position by position:
if $j$ is not a clash, $A_jB_j = B_jA_j$ (identity commutes with everything, a Pauli commutes with itself); if
$j$ is a clash, $A_jB_j = -B_jA_j$ (D.2, consequence 1). Pull the $-1$'s out of the tensor product (a number can
be moved to the front): $AB = (-1)^{c}\,(B_0A_0)\otimes(B_1A_1)\otimes\cdots = (-1)^c BA$. ∎

**Examples.**

| $A$ | $B$ | clashes | result |
|---|---|---|---|
| `XX` | `ZZ` | positions 0, 1: $c = 2$ | **commute** (although they anticommute on each qubit!) |
| `ZZI` | `IZZ` | position 1 is Z vs Z: $c = 0$ | commute |
| `ZZI` | `XII` | position 0: $c = 1$ | anticommute |
| `ZZI` | `IIX` | none ($Z$ meets $I$, $I$ meets $X$) | commute |
| `XZZXI` | `IXZZX` | positions 1, 3: $c = 2$ | commute |

(All verified with matrices.) The first row is the surprise worth remembering: **commuting strings can
anticommute on individual qubits**, as long as the number of such qubits is even. The surface code (Chapter 16)
relies on exactly this: its X-type and Z-type checks overlap on 0 or 2 qubits, so they always commute.

This is the whole of `pauli.paulis_commute`:

```python
clashes = sum(x != "I" and y != "I" and x != y for x, y in zip(a, b))
return clashes % 2 == 0
```

and `tests/test_pauli.py::test_commutation_rule_matches_matrices_for_all_two_qubit_pairs` checks it against the
matrices for all 256 pairs of two-qubit strings.

### D.6 Measuring a Pauli observable without measuring the qubits

**The goal.** Chapter 5 §D.8 showed that measuring one data qubit of $\alpha|000\rangle + \beta|111\rangle$
destroys the encoded information. We want instead to measure a *joint* property, "do qubits 0 and 1 agree?",
which is the observable $Z_0Z_1$. What does such a measurement do?

**Projectors.** For a Pauli string $P$ (so $P^2 = I$, $P^\dagger = P$) define

$$
\Pi_{+} = \frac{I + P}{2}, \qquad \Pi_{-} = \frac{I - P}{2}. \tag{6.7}
$$

They have four properties, each a two-line calculation using only $P^2 = I$:

1. $\Pi_+ + \Pi_- = I$.  (Add them: the $P$'s cancel.)
2. $\Pi_\pm^2 = \Pi_\pm$.  ($\left(\frac{I\pm P}{2}\right)^2 = \frac{I \pm 2P + P^2}{4} = \frac{2I \pm 2P}{4} = \frac{I\pm P}{2}$.)
3. $\Pi_+\Pi_- = 0$.  ($\frac{(I+P)(I-P)}{4} = \frac{I - P^2}{4} = 0$.)
4. $P\,\Pi_\pm = \pm\Pi_\pm$.  ($P\frac{I\pm P}{2} = \frac{P \pm I}{2} = \pm\frac{I \pm P}{2}$.)

Property 4 says: whatever $\Pi_+$ produces is an eigenvector of $P$ with eigenvalue $+1$, and similarly for
$\Pi_-$. Property 1 says every state splits into those two pieces: $|\psi\rangle = \Pi_+|\psi\rangle + \Pi_-|\psi\rangle$.
A matrix with property 2 is called a **projector**. (All four verified numerically for random Pauli strings.)

**The measurement rule (ESTABLISHED; the multi-qubit Born rule).** Measuring $P$ on $|\psi\rangle$ gives result
$m \in \{+1, -1\}$ with probability $\Pr(m) = \lVert \Pi_m|\psi\rangle\rVert^2$, and the state afterwards is
$\Pi_m|\psi\rangle / \sqrt{\Pr(m)}$. This is the same "keep the part that agrees with the outcome, renormalise"
recipe as measuring one qubit (Chapter 5 §D.8), except that "the part that agrees" is now defined by $P$.

Consistency with (6.4): $\lVert\Pi_+\psi\rVert^2 = \langle\psi|\Pi_+^\dagger\Pi_+|\psi\rangle = \langle\psi|\Pi_+|\psi\rangle$
(using $\Pi_+^\dagger = \Pi_+$ and property 2) $= \frac{1 + \langle P\rangle}{2}$. ✓ The repository's
`pauli.project_pauli(state, label, outcome)` computes `(state + outcome * apply_pauli(state, label)) / 2`,
which is $\Pi_m|\psi\rangle$, then normalises.

**Measuring $Z_0Z_1$ on the encoded state.** Take $|\bar\psi\rangle = \alpha|000\rangle + \beta|111\rangle$.

$$
Z_0Z_1|000\rangle = (+1)(+1)|000\rangle = |000\rangle, \qquad Z_0Z_1|111\rangle = (-1)(-1)|111\rangle = |111\rangle,
$$

so $Z_0Z_1|\bar\psi\rangle = |\bar\psi\rangle$: the encoded state is a $+1$ eigenvector. By the rule above the
result is $+1$ with certainty and the state **does not change**: $\alpha$ and $\beta$ survive, unknown and
untouched. That is the key difference from measuring qubit 0 alone.

Now suppose a bit flip hit qubit 0: the state is $X_0|\bar\psi\rangle = \alpha|100\rangle + \beta|011\rangle$.
On $|100\rangle$, $Z_0Z_1$ gives $(-1)(+1) = -1$; on $|011\rangle$, $(+1)(-1) = -1$. Both terms have eigenvalue
$-1$, so the result is $-1$ **with certainty**, the state is again unchanged, and the syndrome bit is
$b = (1-(-1))/2 = 1$. Measuring the second check $Z_1Z_2$ gives $+1$ (qubits 1 and 2 agree in both terms). The
syndrome `10` says "qubit 0 disagrees with qubit 1, qubit 1 agrees with qubit 2", which points at qubit 0.
(Verified with `pauli.measure_pauli` and with `codes.three_qubit_code().measure_syndrome`, which returns
`(1, 0)`.)

Why did the error flip $Z_0Z_1$ but not $Z_1Z_2$? Because $X_0$ anticommutes with $Z_0Z_1$ (one clash) and
commutes with $Z_1Z_2$ (no clash). That is not a coincidence:

**Theorem 6.3 (DERIVED; the key fact of stabilizer QEC).** *Let $S$ be a Pauli string (a check) and $|\psi\rangle$ a
$+1$ eigenvector of $S$. Let $E$ be a Pauli string (an error). If $E$ commutes with $S$, then $E|\psi\rangle$ is a
$+1$ eigenvector of $S$; if $E$ anticommutes with $S$, then $E|\psi\rangle$ is a $-1$ eigenvector of $S$.*

*Proof.* $S(E|\psi\rangle) = (SE)|\psi\rangle = (\pm ES)|\psi\rangle = \pm E(S|\psi\rangle) = \pm E|\psi\rangle$, with
$+$ if they commute and $-$ if they anticommute (Theorem 6.2). ∎

Combined with the measurement rule: **after error $E$, measuring check $S$ gives $-1$ (syndrome bit 1) with
certainty if $E$ anticommutes with $S$, and $+1$ (bit 0) with certainty if it commutes, and in both cases the
state is not disturbed.** This is the exact quantum analogue of $s = He$: the syndrome depends only on the error,
never on the encoded data $\alpha, \beta$. (Verified for 30 random check/error/state triples.)

**A measurement can also create entanglement.** If the state is *not* an eigenvector, measuring $P$ changes it.
Example 6.3 measures $Z_0Z_1$ on the product state $|+\rangle|+\rangle$ and obtains a Bell state. So "measuring
$Z_0Z_1$" is genuinely different from "measuring $Z_0$, measuring $Z_1$, and multiplying the answers": the
latter would collapse each qubit separately and destroy any superposition between $|00\rangle$ and $|11\rangle$.

### D.7 H and CNOT as "Pauli translators": how errors move through circuits

**Conjugation.** Suppose an error $P$ hits the state *just before* a gate $U$. The result is $UP|\psi\rangle$.
Insert $I = U^\dagger U$ between $P$ and $|\psi\rangle$:

$$
U P |\psi\rangle = U P (U^\dagger U)|\psi\rangle = (U P U^\dagger)\,(U|\psi\rangle). \tag{6.8}
$$

Read the right-hand side: the ideal circuit ($U|\psi\rangle$) followed by the error $UPU^\dagger$. So **an error
$P$ before $U$ is the same as the error $UPU^\dagger$ after $U$.** The operator $UPU^\dagger$ is called the
**conjugate** of $P$ by $U$. One more fact makes conjugation easy to compute: it respects products,

$$
U(AB)U^\dagger = (UAU^\dagger)(UBU^\dagger), \tag{6.9}
$$

again by inserting $U^\dagger U$ between $A$ and $B$. So it is enough to know what happens to $X$ and $Z$ on each
qubit; $Y = iXZ$ then follows.

**Hadamard.** $H$ is its own inverse ($H^2 = I$, $H^\dagger = H$), so $HPH^\dagger = HPH$. Compute $HXH$:

$$
HX = \frac{1}{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix}\begin{pmatrix}0&1\\1&0\end{pmatrix} = \frac{1}{\sqrt2}\begin{pmatrix}1&1\\-1&1\end{pmatrix},\quad
(HX)H = \frac12\begin{pmatrix}1&1\\-1&1\end{pmatrix}\begin{pmatrix}1&1\\1&-1\end{pmatrix} = \frac12\begin{pmatrix}2&0\\0&-2\end{pmatrix} = Z.
$$

Similarly $HZH = X$, and by (6.9), $HYH = i(HXH)(HZH) = iZX = i(iY) = -Y$. So

$$
H:\quad X \mapsto Z,\qquad Z \mapsto X,\qquad Y \mapsto -Y. \tag{6.10}
$$

**$H$ swaps bit flips and phase flips.** A phase flip before a Hadamard is a bit flip after it (QFF P2 §2.4,
"a Hadamard on each side turns a phase flip into a bit flip"). Chapter 9 uses this to turn the bit-flip code into
a phase-flip code.

**CNOT.** CNOT is also its own inverse, so we need $\text{CNOT}\,P\,\text{CNOT}$. Work on basis states
$|a, b\rangle$ (control $a$, target $b$), where $\text{CNOT}|a,b\rangle = |a, b\oplus a\rangle$:

*$X$ on the control:*
$$
\text{CNOT}\,(X\otimes I)\,\text{CNOT}|a,b\rangle = \text{CNOT}\,(X\otimes I)|a, b\oplus a\rangle
= \text{CNOT}\,|a\oplus1, b\oplus a\rangle = |a\oplus 1,\ b\oplus a\oplus a\oplus 1\rangle = |a\oplus1, b\oplus1\rangle,
$$
which is $(X\otimes X)|a,b\rangle$. So $X_c \mapsto X_cX_t$.

*$Z$ on the target:*
$$
\text{CNOT}\,(I\otimes Z)\,\text{CNOT}|a,b\rangle = \text{CNOT}\,(-1)^{b\oplus a}|a, b\oplus a\rangle
= (-1)^{a\oplus b}|a,b\rangle = (-1)^a(-1)^b|a,b\rangle,
$$
which is $(Z\otimes Z)|a,b\rangle$. So $Z_t \mapsto Z_cZ_t$. (We used $(-1)^{a\oplus b} = (-1)^{a+b}$, true because
$a\oplus b$ and $a+b$ differ by an even number.)

The same method gives $X_t \mapsto X_t$ and $Z_c \mapsto Z_c$ (Exercise 6.9 asks you to check one). Then by
(6.9): $Y_c = iX_cZ_c \mapsto i(X_cX_t)Z_c = (iX_cZ_c)X_t = Y_cX_t$, and $Y_t = iX_tZ_t \mapsto iX_t(Z_cZ_t) = Z_cY_t$.

$$
\text{CNOT}:\quad X_c \mapsto X_cX_t,\quad Z_t \mapsto Z_cZ_t,\quad X_t \mapsto X_t,\quad Z_c\mapsto Z_c. \tag{6.11}
$$

**In words: CNOT copies $X$ forward (control → target) and $Z$ backward (target → control).** This is
`tests/test_gates.py::test_cnot_copies_x_forward_and_z_backward`, and the comment in the repository's
tableau simulator (`# X spreads control -> target, Z spreads target -> control`).

**Table 6.2.** The image of all 16 two-qubit Paulis under CNOT (control = first letter). Computed from (6.11)
and (6.9), and verified by matrix multiplication.

| before | after | before | after | before | after | before | after |
|---|---|---|---|---|---|---|---|
| `II` | `II` | `XI` | `XX` | `YI` | `YX` | `ZI` | `ZI` |
| `IX` | `IX` | `XX` | `XI` | `YX` | `YI` | `ZX` | `ZX` |
| `IY` | `ZY` | `XY` | `YZ` | `YY` | **−**`XZ` | `ZY` | `IY` |
| `IZ` | `ZZ` | `XZ` | **−**`YY` | `YZ` | `XY` | `ZZ` | `IZ` |

Only two entries pick up a minus sign. For example $X_cZ_t \mapsto (X_cX_t)(Z_cZ_t) = (XZ)\otimes(XZ) = (-iY)\otimes(-iY) = -YY$.
Every Pauli is mapped to a Pauli (up to sign): gates with this property are called **Clifford gates**, and
Chapter 14 shows that this is why Stim can simulate thousands of qubits.

**Application 1: errors spread.** Since a CNOT turns $X_c$ into $X_cX_t$, *one* fault before a CNOT can become
*two* errors after it. Example 6.4 shows an $X$ error entering the three-qubit encoding circuit and leaving as
$XXX$, which the code cannot even detect. Chapter 16 (§16.6, "hook errors") and Chapter 20 return to this: it is
the main reason circuit-level noise is harder than the simple noise of Chapters 7–10.

**Application 2: how an ancilla measures $Z_0Z_1$.** Hardware measures single qubits, not $Z_0Z_1$ directly.
The standard trick (ESTABLISHED; Chapter 8 §8.4) uses an extra **ancilla** qubit $a$, prepared in $|0\rangle$,
two CNOTs with the data as controls, and a $Z$ measurement of the ancilla:

```
 data 0  ──●───────────
           │
 data 1  ──┼────●──────
           │    │
 anc. a  ──⊕────⊕────[M]    a starts in |0>;  V = CNOT(1→a) · CNOT(0→a)
```

Why does this measure $Z_0Z_1$? Two steps.

*Step 1 (moving a measurement backwards).* Measuring an observable $Q$ *after* a circuit $V$ has the same
statistics as measuring $V^\dagger Q V$ *before* it. Reason: the probability of result $m$ is
$\lVert\Pi_m(Q)\,V|\psi\rangle\rVert^2 = \langle\psi|V^\dagger\Pi_m(Q)V|\psi\rangle$, and
$V^\dagger \frac{I + mQ}{2} V = \frac{I + m\,V^\dagger QV}{2} = \Pi_m(V^\dagger QV)$.

*Step 2 (compute $V^\dagger Z_aV$ with the CNOT rules).* $V^\dagger = \text{CNOT}(0\to a)\,\text{CNOT}(1\to a)$, so
$V^\dagger Z_a V = \text{CNOT}(0\to a)\,[\text{CNOT}(1\to a)\,Z_a\,\text{CNOT}(1\to a)]\,\text{CNOT}(0\to a)$. The inner bracket is
$Z_1Z_a$ ($Z$ copied backward from target $a$ to control 1). The outer CNOT leaves $Z_1$ alone and turns
$Z_a$ into $Z_0Z_a$. Result: $V^\dagger Z_aV = Z_0Z_1Z_a$.

So measuring the ancilla equals measuring $Z_0Z_1Z_a$ on the input. The ancilla starts in $|0\rangle$, where
$Z_a = +1$, so this is the same as measuring $Z_0Z_1$. (Verified numerically for 10 random data states: the
ancilla reads 1 with probability $\Pr(Z_0Z_1 = -1)$, and the data are left in the matching eigenstate.)
**The $Z$ "flows backward" from the ancilla onto the data qubits**: that is the CNOT rule doing useful work.

### D.8 The binary $(x|z)$ form (preview of Chapter 12)

Ignoring phases, a single-qubit Pauli is fixed by two bits: does it contain a bit flip ($x$) and does it contain
a phase flip ($z$)?

$$
I \leftrightarrow (0|0),\quad X \leftrightarrow (1|0),\quad Z \leftrightarrow (0|1),\quad Y \leftrightarrow (1|1)
\quad(\text{since } Y = iXZ). \tag{6.12}
$$

An $n$-qubit string becomes two bit vectors $x, z \in \mathbb{F}_2^n$. For example `XZIY` → $x = 1001$,
$z = 0101$. This is `pauli.label_to_xz`, and `pauli.xz_to_label` goes back.

**Products become XOR.** Multiplying Paulis adds bit-flip parts and phase-flip parts mod 2 (two $X$'s cancel,
two $Z$'s cancel): the product of $(x_a|z_a)$ and $(x_b|z_b)$ is $(x_a\oplus x_b \mid z_a\oplus z_b)$ up to a
phase. (Verified for 200 random pairs.) Example: $X\cdot Z \to (1|0)\oplus(0|1) = (1|1) = Y$, and indeed
$XZ = -iY$. The phase is lost; Chapter 12 explains when that matters and how the repository's tableau simulator
keeps track of it.

**Commutation becomes a dot product.** On one qubit, look at the number $x_az_b + z_ax_b \pmod 2$:

**Table 6.3.** $x_az_b + z_ax_b \bmod 2$ for single-qubit Paulis $a$ (row), $b$ (column).

| | $I$ (0\|0) | $X$ (1\|0) | $Z$ (0\|1) | $Y$ (1\|1) |
|---|---|---|---|---|
| $I$ | 0 | 0 | 0 | 0 |
| $X$ | 0 | 0 | **1** | **1** |
| $Z$ | 0 | **1** | 0 | **1** |
| $Y$ | 0 | **1** | **1** | 0 |

It is 1 exactly for the six clashing pairs. Summing over qubits counts the clashes mod 2, so by Theorem 6.2:

$$
A \text{ and } B \text{ anticommute} \iff x_A\cdot z_B + z_A\cdot x_B \equiv 1 \pmod 2, \tag{6.13}
$$

where $\cdot$ is the GF(2) dot product of Chapter 3 §D.3. This quantity is called the **symplectic product**
(the name is explained in Chapter 12; you do not need it yet). Example: `XZIY` ($x=1001, z=0101$) and `ZXYI`
($x=0110, z=1010$): $x_A\cdot z_B = 1\cdot1+0\cdot0+0\cdot1+1\cdot0 = 1$ and $z_A\cdot x_B = 0\cdot0+1\cdot1+0\cdot1+1\cdot0 = 1$;
the sum is $0$ mod 2, so they commute (2 clashes, as counting directly confirms).

**Syndromes become matrix arithmetic.** Stack the checks' $x$-parts into a matrix $S_X$ and their $z$-parts into
$S_Z$ (one row per check). By (6.13) and Theorem 6.3, the syndrome of an error $(x_e|z_e)$ is

$$
s = S_Z\,x_e + S_X\,z_e \pmod 2. \tag{6.14}
$$

For the three-qubit code, the checks `ZZI`, `IZZ` have $S_X = 0$ and $S_Z = \begin{pmatrix}1&1&0\\0&1&1\end{pmatrix}$,
so $s = S_Zx_e$: **exactly the classical repetition code's parity-check matrix from Chapter 2 §D.7 and Chapter 4,
applied to the bit-flip part of the error.** Only the bit-flip part is seen; $z_e$ never enters, which is why
this code is blind to phase flips (Chapter 8 §8.7). The repository computes (6.14), written with rows as shots:

```python
def _syndrome_bits(self, codes):          # src/qec/codes.py, StabilizerCode
    x = noise.has_x(codes).astype(np.int64)
    z = noise.has_z(codes).astype(np.int64)
    return (x @ self._stab_z.T + z @ self._stab_x.T) % 2
```

### D.9 ⭑ Why exactly these four matrices? (optional; used in Chapter 9 §9.6)

Every $2\times2$ complex matrix $M = \begin{pmatrix}m_{00}&m_{01}\\m_{10}&m_{11}\end{pmatrix}$ is a combination of
$I, X, Y, Z$:

$$
M = \frac{m_{00}+m_{11}}{2}\,I + \frac{m_{01}+m_{10}}{2}\,X + \frac{i(m_{01}-m_{10})}{2}\,Y + \frac{m_{00}-m_{11}}{2}\,Z. \tag{6.15}
$$

*Check.* Diagonal entries: only $I$ and $Z$ contribute, giving $\frac{m_{00}+m_{11}}{2} \pm \frac{m_{00}-m_{11}}{2}$,
i.e. $m_{00}$ (top) and $m_{11}$ (bottom). Top-right entry: $X$ contributes $\frac{m_{01}+m_{10}}{2}$ and $Y$
contributes $\frac{i(m_{01}-m_{10})}{2}\cdot(-i) = \frac{m_{01}-m_{10}}{2}$; the sum is $m_{01}$. Bottom-left: $X$
gives $\frac{m_{01}+m_{10}}{2}$, $Y$ gives $\frac{i(m_{01}-m_{10})}{2}\cdot i = -\frac{m_{01}-m_{10}}{2}$; the sum is $m_{10}$. ∎
(Also verified numerically, together with the equivalent formula $c_P = \operatorname{tr}(P^\dagger M)/2$.)

Examples: $H = (X + Z)/\sqrt2$ and $S = \frac{1+i}{2}I + \frac{1-i}{2}Z$.

**Why this matters for QEC.** A real error need not be exactly $X$, $Y$ or $Z$; it could be a small rotation or
any other $2\times2$ matrix $E$. By (6.15), $E = c_I I + c_X X + c_Y Y + c_Z Z$. Chapter 9 §9.6 shows that measuring
the syndrome *forces* the state into one of the four branches, so a code that corrects $X$, $Y$ and $Z$ corrects
every single-qubit error. That argument ("discretisation of errors") is why the whole project only ever
simulates Pauli errors. The extension to $n$ qubits (Pauli strings form a basis of all $2^n\times2^n$ matrices)
is a result your linear algebra course will make easy.

## E. Worked examples

### Example 6.1 (introductory): one-qubit products and what they mean

*Compute $ZX$ and $XZ$, and interpret $ZXZ$.*

$$
ZX = \begin{pmatrix}1&0\\0&-1\end{pmatrix}\begin{pmatrix}0&1\\1&0\end{pmatrix} = \begin{pmatrix}0&1\\-1&0\end{pmatrix}, \qquad
iY = i\begin{pmatrix}0&-i\\i&0\end{pmatrix} = \begin{pmatrix}0&1\\-1&0\end{pmatrix}.
$$

So $ZX = iY$, as Table 6.1 says (forwards around the circle $Z \to X$). Then $XZ = -iY$ (backwards), so
$XZ = -ZX$: they anticommute. Multiply $ZX = -XZ$ on the right by $Z$ and use $Z^2 = I$: $ZXZ = -X$.

*Interpretation.* "Phase flip, bit flip, phase flip" equals a bit flip times $-1$, a global phase, so the same
physical error as a single bit flip. Conjugating $X$ by $Z$ only changes its sign. Compare (6.10): conjugating $X$
by $H$ changes it into a *different* Pauli.

### Example 6.2 (project-related): the syndrome table of the three-qubit code, by counting clashes

The checks are $S_1 = $ `ZZI` and $S_2 = $ `IZZ`. For each of the nine single-qubit errors, count clashes with
each check (only an $X$ or $Y$ can clash with a $Z$):

| error | clashes with `ZZI` | clashes with `IZZ` | syndrome $(b_1 b_2)$ |
|---|---|---|---|
| `XII` | 1 | 0 | `10` |
| `YII` | 1 | 0 | `10` |
| `ZII` | 0 | 0 | `00` |
| `IXI` | 1 | 1 | `11` |
| `IYI` | 1 | 1 | `11` |
| `IZI` | 0 | 0 | `00` |
| `IIX` | 0 | 1 | `01` |
| `IIY` | 0 | 1 | `01` |
| `IIZ` | 0 | 0 | `00` |

(Every row verified against `codes.three_qubit_code().syndrome_of`.)

Three lessons, each developed in Chapter 8:

1. The $X$ errors produce the classical syndrome table of Chapter 2 §D.7 (with qubits numbered from 0).
2. $Y$ on a qubit gives the same syndrome as $X$ on that qubit: the code sees only the bit-flip part ($x = 1$).
   Correcting with $X$ leaves a $Z$ behind.
3. **Every $Z$ error has syndrome `00`: the code cannot see phase flips at all.**

One more check: the logical operators the repository uses, $\bar X = $ `XXX` and $\bar Z = $ `ZII`, each commute
with both checks (`XXX` has 2 clashes with each; `ZII` has none), so by Theorem 6.3 they map code states to code
states without triggering the syndrome. And `XXX` anticommutes with `ZII` (1 clash), just as $X$ and $Z$ do on a
single qubit. These two properties, together with the fact that neither is a product of the checks, are what
make them a "logical $X$" and a "logical $Z$" (made precise in Chapter 8 §8.5 and Chapter 11).

### Example 6.3 (project-related): measuring $Z_0Z_1$ on $|+\rangle|+\rangle$ creates a Bell state

$|+\rangle|+\rangle = \frac12(|00\rangle + |01\rangle + |10\rangle + |11\rangle)$. Apply $\Pi_\pm = (I \pm Z_0Z_1)/2$. $Z_0Z_1$ is
$+1$ on $|00\rangle, |11\rangle$ and $-1$ on $|01\rangle, |10\rangle$, so

$$
\Pi_+|{+}{+}\rangle = \tfrac12(|00\rangle + |11\rangle), \qquad \Pi_-|{+}{+}\rangle = \tfrac12(|01\rangle + |10\rangle).
$$

Each has squared length $\frac14 + \frac14 = \frac12$, so $\Pr(+1) = \Pr(-1) = \frac12$, and after renormalising
(divide by $\sqrt{1/2}$) the state is $\frac{1}{\sqrt2}(|00\rangle+|11\rangle)$ or $\frac{1}{\sqrt2}(|01\rangle+|10\rangle)$:
**an entangled Bell state, produced from a product state by a measurement.** (Verified with `pauli.project_pauli`.)

Contrast: measuring qubit 0 alone and getting 0 leaves $|0\rangle|+\rangle$, still a product state. A two-qubit
Pauli measurement asks only "same or different?", and keeps the superposition among the answers that agree.
Chapter 16 uses repeated Pauli measurements of exactly this kind to *create* the surface-code state.

### Example 6.4 (project-related): an error inside the encoding circuit

The three-qubit encoding circuit is $U = \text{CNOT}(0\to2)\,\text{CNOT}(0\to1)$ (`encoding_circuit` in
`codes.three_qubit_code`). What if a bit flip hits qubit 0 *before* encoding?

Push $X_0$ through the first CNOT with (6.11): $X_0 \mapsto X_0X_1$. Push $X_0X_1$ through $\text{CNOT}(0\to2)$: $X_0$ is on
the control, so it becomes $X_0X_2$; $X_1$ is not involved and stays. The result is $X_0X_1X_2 = $ `XXX`.

$$
X_0 \text{ before encoding} \;=\; \texttt{XXX} \text{ after encoding} \;=\; \bar X.
$$

This is the logical operator: it commutes with both checks (Example 6.2), so the syndrome is `00`, nothing is
corrected, and the stored qubit is silently flipped. **One fault at the wrong place defeats a distance-3 code.**
By contrast, $X_1$ or $X_2$ before encoding pass through unchanged (they sit on targets), and are later caught as
ordinary single errors. And a phase flip $Z_2$ before encoding becomes $Z_0Z_2$ (copied backward from target 2 to
control 0). (All four verified with matrices.) The lesson, made precise in Volume III: where a fault occurs in a
circuit matters, not only how many faults occur. Fault-tolerant circuits are designed so that one fault cannot
spread into an uncorrectable error.

### Example 6.5 (computational): the same facts, using the repository

Run from the repository root with the project's virtual environment active. The printed lines are the real
output (seed 1, run on 2026-11-25).

```python
import numpy as np
from qec import pauli, codes

rng = np.random.default_rng(1)
code = codes.three_qubit_code()
encoded = code.encode([0.6, 0.8])                        # 0.6|000> + 0.8|111>
print(pauli.pauli_multiply("XX", "ZZ"))                  # (-1, 'YY')        eq. (6.6)
print(pauli.paulis_commute("ZZI", "XII"),
      pauli.paulis_commute("ZZI", "ZII"))                # False True        D.5
print(pauli.pauli_expectation(encoded, "ZZI"))           # 1.0               a +1 eigenstate
damaged = pauli.apply_pauli(encoded, "XII")              # bit flip on qubit 0
outcome, after = pauli.measure_pauli(damaged, "ZZI", rng)
print(outcome, np.allclose(after, damaged))              # -1 True           Theorem 6.3
print(code.measure_syndrome(damaged, rng)[0],
      code.syndrome_of("XII"))                           # (1, 0) (1, 0)     statevector vs (6.14)
print(pauli.label_to_xz("ZZI"))                          # (array([0, 0, 0], dtype=uint8), array([1, 1, 0], dtype=uint8))
```

Notice the last-but-one line: `measure_syndrome` *simulates the measurement* on the 8-amplitude state, while
`syndrome_of` uses only the binary formula (6.14). They agree, as Theorem 6.3 says they must. Later phases of the
project use only the fast binary route, because the statevector route needs $2^n$ amplitudes.

## F. Visual summary

```
 PAULI PRODUCTS                      COMMUTATION                     ERROR → SYNDROME
   X ──→ Y                           count clashes c                 E commutes with S     → bit 0
   ↑      │   forwards:  +i          (both non-I, different)         E anticommutes with S → bit 1
   └── Z ←┘   backwards: −i          AB = (−1)^c BA                  (state not disturbed either way)

 HOW ERRORS MOVE THROUGH GATES
   ──[X]──[H]──   =   ──[H]──[Z]──        H swaps X and Z

   control ──[X]──●──      ──●──[X]──     X on the control is copied forward
                  │    =     │
   target  ───────⊕──      ──⊕──[X]──

   control ───────●──      ──●──[Z]──     Z on the target is copied backward
                  │    =     │
   target  ──[Z]──⊕──      ──⊕──[Z]──

 MEASURING Z0 Z1 WITH AN ANCILLA (Z flows backward from the ancilla onto both data qubits)
   data 0 ──●────────
   data 1 ──┼───●────
   |0>    ──⊕───⊕──[M]   result 1  ⟺  Z0 Z1 = −1  ⟺  qubits 0 and 1 disagree
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Gate matrices $I, X, Y, Z, H, S, T$, CNOT | `src/qec/statevector.py` (constants `I2, X, Y, Z, H, S, T, CNOT`) | Read-only arrays; CNOT = control first |
| Applying a gate without building $2^n\times2^n$ matrices | `statevector.apply_gate(state, gate, targets)` | Reshapes the state to one axis per qubit |
| Full matrix of a gate on chosen qubits (small $n$) | `statevector.operator_on(gate, targets, n)` | Used in `verify_ch06.py` for Example 6.4 |
| Label → matrix | `pauli.pauli_matrix(label)` | Uses `statevector.kron`; first letter = qubit 0 |
| Weight | `pauli.weight(label)` | |
| Products with phase | `pauli.pauli_multiply(a, b)` → `(phase, label)` | Table 6.1 as `_PRODUCTS`, phases as powers of $i$ |
| Commutation | `pauli.paulis_commute(a, b)` | Clash counting, Theorem 6.2 |
| Applying a string; $\langle P\rangle$ | `pauli.apply_pauli`, `pauli.pauli_expectation` | |
| Projectors, measurement | `pauli.project_pauli(state, label, outcome)`, `pauli.measure_pauli(state, label, rng)` | (6.7), (6.4) |
| Syndrome bit $b = (1-m)/2$ | `codes.StabilizerCode.measure_syndrome` | (6.3) |
| Binary form | `pauli.label_to_xz`, `pauli.xz_to_label` | (6.12) |
| Syndrome by GF(2) arithmetic | `StabilizerCode._syndrome_bits`, `StabilizerCode.syndrome_of`, helper `_anticommutes` in `src/qec/codes.py` | (6.13), (6.14) |
| CNOT rule in binary form | `tableau.Tableau.apply`, branch `"CNOT"` (`src/qec/tableau.py`) | Preview of Chapter 14 |
| Tests | `tests/test_pauli.py` (products, commutation, expectation, binary form, measurement), `tests/test_gates.py` (unitarity, $Y = iXZ$, $H$ swaps X and Z, CNOT truth table and propagation) | |

**Annotated `pauli_multiply`.**

```python
power_of_i = 0
letters = []
for x, y in zip(a, b):                 # qubit by qubit: the mixed-product rule (6.5)
    if x == "I":
        letters.append(y)              # I * y = y
    elif y == "I":
        letters.append(x)              # x * I = x
    elif x == y:
        letters.append("I")            # P * P = I
    else:
        power, letter = _PRODUCTS[(x, y)]   # e.g. ("X","Y") -> (1, "Z"): XY = i^1 Z
        power_of_i += power            # phases multiply = exponents of i add
        letters.append(letter)
return _PHASES[power_of_i % 4], "".join(letters)   # i^0..i^3 = 1, i, -1, -i
```

Algorithmic purpose: multiply two $2^n\times2^n$ matrices in $O(n)$ time instead of $O(8^n)$. Scientific purpose:
every later phase (stabilizer codes, the tableau simulator, the decoders) manipulates Pauli strings, and this is
the ground truth they are tested against.

**The CNOT rule in the tableau simulator.** In binary form, (6.11) says: the target's $x$-bit gains the control's
$x$-bit ($X$ forward), and the control's $z$-bit gains the target's $z$-bit ($Z$ backward). That is literally the
code (plus one line, not shown, that updates the sign):

```python
self.x[:, b] ^= self.x[:, a]     # a = control, b = target
self.z[:, a] ^= self.z[:, b]
```

**A detail worth knowing: two integer encodings.** `noise.py` stores sampled errors as integer codes
0, 1, 2, 3 = I, X, Y, Z (`LETTERS = "IXYZ"`), but `xz_to_label` indexes the string `"IXZY"` with $x + 2z$, so the
integer $x + 2z$ is 0, 1, 2, 3 = I, X, Z, Y. Both are correct for their purpose; just never mix the two
integer meanings when reading the code. (Verified.)

**Your own code is in here.** The first test in `tests/test_gates.py`, `test_hadamard_twice_is_identity`, was
written by you before the Phase 2 library existed; the comment below it records that it was kept unchanged.
Exercise 6.17 is a natural next step from there.

## H. Common misconceptions

1. **"$XY$ and $YX$ are the same error."** As *errors* they differ only by a global phase ($iZ$ vs $-iZ$), so
   physically yes. As *matrices* they differ by a sign, and that sign is exactly what decides commutation. Keep
   the phases when you multiply; drop them only when you ask "which physical error is this?".
2. **"Two strings anticommute if they anticommute somewhere."** No: count the clashes. `XX` and `ZZ` commute.
3. **"Measuring $Z_0Z_1$ means measuring $Z_0$ and $Z_1$ and multiplying."** That would collapse each qubit and
   destroy the encoded superposition. A $Z_0Z_1$ measurement reveals only the parity (Example 6.3).
4. **"A result of $-1$ means the measurement damaged the state."** For an eigenstate the measurement changes
   nothing; the $-1$ reports an error that was already there (Theorem 6.3).
5. **"Errors stay on the qubit where they happened."** CNOTs copy $X$ forward and $Z$ backward (D.7). One fault
   can become a weight-2 or even a logical error (Example 6.4).
6. **"$U P U^\dagger$ and $U^\dagger P U$ are the same thing."** In general they are not: the first moves an error
   from before $U$ to after it, the second moves a measured observable from after $U$ to before it. They coincide
   for $H$ and CNOT because those are their own inverses.
7. **"Syndrome bit 1 means the check gave $+1$."** In this repository bit 1 means $-1$ ($b = (1-m)/2$).
8. **"$Z_1Z_2$ means `ZZI`."** Only if qubits are numbered from 1. This book and the repository number from 0, so
   `ZZI` is $Z_0Z_1$.
9. **"The binary $(x|z)$ form is the whole Pauli."** It drops the phase. Products are XORs only up to a factor
   $\pm1, \pm i$ (D.8).

## I. Exercises

Solutions: [solutions/ch06_solutions.md](solutions/ch06_solutions.md). Try each exercise before reading the hints
at the end of this section.

### Beginner (conceptual)

**6.1** Explain in your own words, in at most four sentences, why measuring a Pauli observable can only give
$+1$ or $-1$.

**6.2** Which of $X$, $Y$, $Z$ have $|0\rangle$ as an eigenvector? For those that do not, what do they turn $|0\rangle$
into?

**6.3** Without computing any matrices, decide whether `XX` and `ZZ` commute. Why is the answer surprising if you
think qubit by qubit?

**6.4** A friend says: "To measure $Z_0Z_1$, just measure qubit 0 and qubit 1 and multiply the $\pm1$ results."
Explain what goes wrong if the two qubits are part of the encoded state $\alpha|000\rangle + \beta|111\rangle$.

### Mathematical and computational

**6.5** Compute $YZ$ and $ZY$ by matrix multiplication and confirm $YZ = iX$, $ZY = -iX$.

**6.6** Compute each product with its phase: (a) `XYZ` · `YYY`; (b) `ZZI` · `IZZ`; (c) `XZIY` · `ZXYI`.
Check your answers with `pauli.pauli_multiply`.

**6.7** Commute or anticommute? (a) `XZIY` and `ZXYI` (the roadmap's checkpoint question); (b) `XXXX` and `ZZII`;
(c) `XZZXI` and `IXZZX`; (d) `YYY` and `XXX`; (e) `XXXX` and `ZIII`.

**6.8** (a) Measure $X$ on $|0\rangle$: write $\Pi_\pm = (I\pm X)/2$ as matrices, and find both probabilities and both
post-measurement states. (b) Show that $\frac{1}{\sqrt2}(|01\rangle + |10\rangle)$ gives $Z_0Z_1 = -1$ with certainty,
and find its $X_0X_1$ value.

**6.9** (a) Verify $X_t \mapsto X_t$ under CNOT by the basis-state method of D.7. (b) Using (6.9) and (6.11), find
the image of $X_cZ_t$ (`XZ`) under CNOT, *with its sign*. Check against Table 6.2.

**6.10** Write the $(x|z)$ forms of `XZIY` and `ZXYI` and compute the symplectic product (6.13). Compare with
6.7(a).

**6.11** ⭑ Use (6.15) to write $H$ and $S = \begin{pmatrix}1&0\\0&i\end{pmatrix}$ as combinations of $I, X, Y, Z$.

### Project-related

**6.12** Using `codes.three_qubit_code().syndrome_of`, reproduce the table of Example 6.2 in Python. Then extend
it to all 27 errors of weight 2 (two non-identity letters on two different qubits). How many of the 27 have
syndrome `00`, and which are they? Show that each of them leaves every encoded state $\alpha|000\rangle +
\beta|111\rangle$ unchanged, so that, unlike the weight-1 $Z$ errors of Example 6.2, they are harmless.
(Preview of *degeneracy*, Chapter 9 §9.5.)

**6.13** Read `StabilizerCode._syndrome_bits` in `src/qec/codes.py`. For the error `YII`, write down `x`, `z`,
`self._stab_x` and `self._stab_z` for the three-qubit code, and compute the syndrome by hand with (6.14).

**6.14** A code on three data qubits (0, 1, 2) has a check $Z_1Z_2$. Draw an ancilla circuit that measures it and
prove, with the method of D.7 (Step 1 and Step 2), that it does.

### ⭑ Harder

**6.15** Prove that two Pauli strings $A, B$ satisfy exactly one of $AB = BA$ and $AB = -BA$ (never both, never
neither). Where does "never both" need $AB \neq 0$?

**6.16** Show that $(H\otimes H)\,\text{CNOT}\,(H\otimes H)$ is the CNOT with control and target swapped (QFF P2 §4.2,
"identity 1"). First do it by the translator rules (what happens to $X_0$, $X_1$, $Z_0$, $Z_1$?), then confirm by
multiplying $4\times4$ matrices. Why does a translator argument alone show equality only *up to a phase*?

### Substantial independent exercise

**6.17** *Your own Pauli algebra, tested against the repository.* Without looking at `src/qec/pauli.py`, write a
small module (suggested file: `scratch/my_pauli.py`, which is outside the scientific code) with:
(a) `multiply(a, b)` returning `(phase, label)`;
(b) `commute(a, b)`;
(c) `to_matrix(label)` built with `np.kron`;
(d) `conjugate_by_cnot(label, control, target)` and `conjugate_by_h(label, qubit)`, using only the rules (6.10)
and (6.11), returning `(sign, label)`.
Then write tests (pytest) that compare (a) and (b) with `to_matrix` on at least 1000 random pairs of lengths 1–5,
compare (a) and (b) with `pauli.pauli_multiply` and `pauli.paulis_commute`, and compare (d) with explicit matrix
conjugation using `statevector.operator_on`. Report: the number of cases tested, any disagreements, and one bug
you made along the way and how a test caught it. *Why this is worth doing:* it is a small but genuine piece of
independent implementation and verification (contribution types B and C in the roadmap), and every later chapter
uses these operations.

### Hints

- 6.1: Theorem 6.1; what does $P^2 = I$ force?
- 6.2: look at the action table in D.2.
- 6.4: Chapter 5 §D.8.
- 6.6: qubit by qubit with Table 6.1; collect the powers of $i$. (b) appears in (6.6).
- 6.7: count clashes. For (c), compare position by position: X/I, Z/X, Z/Z, X/Z, I/X.
- 6.8 (a): $\Pi_+ = \frac12\begin{pmatrix}1&1\\1&1\end{pmatrix}$. (b): which basis states appear, and what is $Z_0Z_1$ on each?
- 6.9 (b): multiply the images of $X_c$ and $Z_t$, then use Table 6.1 on each qubit.
- 6.12: there are 3 pairs of positions and 9 letter pairs for each. By (6.14) the syndrome sees only the
  bit-flip part $x_e$; which weight-2 errors have $x_e = 000$? Compare them with the checks.
- 6.14: copy the construction in D.7 with data qubits 1 and 2.
- 6.15: if $AB = BA$ and $AB = -BA$, then $AB = 0$; but Pauli strings are invertible.
- 6.16: start with $X_0$: $H$ turns it into $Z_0$; CNOT leaves $Z$ on the control alone; $H$ turns it back.
- 6.17: test the phase of `multiply` separately from the label; most bugs are sign bugs.

## J. Chapter summary

**Main concepts.**
- Gates are unitary; observables are Hermitian; Pauli operators are both, so they are errors when applied and
  checks when measured.
- $X$ = bit flip, $Z$ = phase flip, $Y = iXZ$ = both. Each squares to $I$; different ones anticommute.
- Every Pauli (string) has eigenvalues $\pm1$; result $m$ corresponds to bit $b = (1-m)/2$.
- Pauli strings multiply qubit by qubit; phases multiply.
- Strings commute iff they clash on an even number of positions.
- Measuring a Pauli projects with $(I\pm P)/2$. An encoded state that is a $+1$ eigenstate of a check is not
  disturbed by measuring it.
- An error that anticommutes with a check flips the check's result; one that commutes does not (Theorem 6.3).
- $H$ swaps $X$ and $Z$; CNOT copies $X$ forward and $Z$ backward. Errors spread through circuits.
- In binary $(x|z)$ form, products are XOR (up to phase) and commutation is $x_A\cdot z_B + z_A\cdot x_B$ mod 2;
  syndromes are $S_Zx_e + S_Xz_e$.

**Important formulas.** (6.1) Pauli matrices · Table 6.1 · (6.3) $b = (1-m)/2$ · (6.4) $\Pr(+1) = (1+\langle P\rangle)/2$ ·
(6.5) mixed-product rule · Theorem 6.2 $AB = (-1)^cBA$ · (6.7) projectors · Theorem 6.3 · (6.8) $UP = (UPU^\dagger)U$ ·
(6.10), (6.11) $H$ and CNOT rules · (6.13), (6.14) binary commutation and syndrome.

**Connections.** Chapter 7 uses Pauli strings as the *errors* of noise channels. Chapter 8 uses `ZZI`, `IZZ` as
checks and Theorem 6.3 as its correction principle. Chapter 9 uses (6.10) and ⭑ D.9. Chapters 11–13 generalise
D.4–D.8 to stabilizer and CSS codes; Chapter 14 builds a whole simulator out of (6.10)–(6.11).

**Readiness checklist.**
- [ ] I can reproduce Table 6.1 from the circle rule and verify one entry by matrix multiplication.
- [ ] I can prove that a Pauli has eigenvalues $\pm1$.
- [ ] I can decide commutation of two 5-qubit strings in under 30 seconds.
- [ ] I can explain, with Theorem 6.3, why the syndrome does not depend on $\alpha$ and $\beta$.
- [ ] I can push an $X$ or $Z$ error through a CNOT in either direction.
- [ ] I can explain why the ancilla circuit in D.7 measures $Z_0Z_1$.

**Next:** Chapter 7 asks *which* Pauli errors happen, and how often: quantum noise channels.

## K. References

- QFF notes: P1 §2.5–2.6, §3.1–3.7; P2 §2.1–2.4, §3.1–3.5, §4.2 (all section titles checked against the files
  on 2026-11-25; the quoted phrases "each squares to I, and any two anticommute" and "identity 1" are from P2 §2.2
  and §4.2).
- M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information* (Cambridge University Press,
  10th anniversary edition, 2010): Pauli matrices in Chapter 2; projective measurement in Chapter 2; the
  stabilizer formalism and conjugation of Paulis by Clifford gates in Chapter 10. (Chapter locations recalled;
  UNVERIFIED. Check section numbers in your copy.)
- D. Gottesman, *Stabilizer Codes and Quantum Error Correction*, PhD thesis, Caltech (1997),
  arXiv:quant-ph/9705052 (identifier recalled; UNVERIFIED, please check). The origin of the binary and stabilizer
  viewpoint used in D.8 and Chapters 11–14.
- Repository: `src/qec/pauli.py`, `src/qec/statevector.py`, `src/qec/codes.py`, `src/qec/tableau.py`,
  `tests/test_pauli.py`, `tests/test_gates.py`, `docs/study/phase2.md`.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch06.py` (78 checks, all PASS on 2026-11-25; output
saved next to the script; deterministic, two runs identical). Writing the script before the chapter caught three wrong predictions in the author's
draft (the signs in Table 6.2, the phase of `XYZ`·`YYY`, and the sign in Exercise 6.9). All three were
corrected by recomputing by hand, and the repository was right each time.

| Item | How checked | Result |
|---|---|---|
| Table 6.1, $Y = iXZ$, anticommutation, Hermitian/unitary | matrices + `pauli_multiply` | PASS |
| Eigenvectors table; eigenvalues $\pm1$ with equal multiplicity | matrices; `eigvalsh` on 40 random strings | PASS |
| (6.3), (6.4) incl. the $-1/3$ example | script | PASS |
| Mixed-product rule (6.5); products (6.6) | random matrices; repo + matrices | PASS |
| Theorem 6.2 | 300 random pairs, $n = 1$–5 | PASS |
| Projector properties (6.7); $\lVert\Pi_+\psi\rVert^2 = (1+\langle P\rangle)/2$ | random strings and states | PASS |
| D.6 encoded-state example; syndrome `10` | `measure_pauli`, `measure_syndrome` | PASS |
| Theorem 6.3 | 30 random triples | PASS |
| Example 6.3 (Bell state from $\lvert{+}{+}\rangle$) | `project_pauli` | PASS |
| (6.10), (6.11), Table 6.2 (all 16, signs) | matrix conjugation | PASS |
| Example 6.4 (encoding-circuit propagation) | `operator_on` | PASS |
| Ancilla circuit measures $Z_0Z_1$ (operator identity and 10 random states) | script | PASS |
| (6.12)–(6.14), Table 6.3, two integer encodings | `label_to_xz`, `syndrome_of`, 200 random pairs | PASS |
| (6.15) and its trace form; $H$, $S$ decompositions | 10 random matrices | PASS |
| Example 6.2 (9 errors), logical operators | `syndrome_of`, `paulis_commute` | PASS |
| Example 6.5 output | run on 2026-11-25 (seed 1) | as printed |
| Exercise answers 6.5–6.9, 6.11–6.14, 6.16 | script | PASS |
| Solutions 6.1–6.4, 6.10, 6.15 (reasoning) | by hand; 6.10 also by script | DERIVED |
| $HX\lvert0\rangle$ vs $XH\lvert0\rangle$; $X\lvert-\rangle = -\lvert-\rangle$ | script | PASS |
| Derivations of Theorems 6.1–6.3, (6.8), (6.9), CNOT rules on basis states | by hand | DERIVED |
