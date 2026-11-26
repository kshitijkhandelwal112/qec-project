# Chapter 8. The Three-Qubit Bit-Flip Code

*Volume I, Chapter 8. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 5–7 hours.
Target levels: L2 (derive the syndrome table, the logical operators and every logical error rate in this chapter),
L3 (read and explain `src/qec/codes.py` for this code). This is the chapter the Volume I milestone is built around.*

*Section numbering.* The syllabus outline numbers this chapter's topics 8.1–8.8. Here they are sections D.1–D.8, in
the same order, so "§8.4" in an earlier chapter means section D.4 below.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** why $\alpha|000\rangle + \beta|111\rangle$ protects a qubit against one bit flip although it is not
   three copies of it, and why measuring the two parity checks does not disturb $\alpha$ and $\beta$.
2. **Define** for this code: code space, stabilizer, syndrome, decoder (lookup table), residual error, logical
   operator, logical error and distance. Say which of these the repository stores and where.
3. **Derive** the complete syndrome table for all 64 three-qubit Pauli errors from the clash rule of Chapter 6, and
   the decoder's action on each.
4. **Explain** the ancilla circuit that hardware would use to measure $Z_0Z_1$ and $Z_1Z_2$, as implemented in
   `codes.measure_syndrome_with_ancillas`, and what a single fault on an ancilla does.
5. **Derive** the logical error rate under three noise models:
   bit flips $3p^2 - 2p^3$; phase flips $3p - 6p^2 + 4p^3$; depolarizing noise $2p - 2p^2 + \tfrac89p^3$, and from
   the last one prove that the code is *worse than no code* for every $0 < p < 3/4$.
6. **Read** arms A, B and E of experiment E4.1 and say what each one tests.

## B. Prerequisite check and QFF recap map

| Topic | Source | Used in |
|---|---|---|
| Repetition code, majority vote, $3p^2 - 2p^3$, syndrome table of 3 bits | Chapter 2 §D.2–D.3, §D.7 | D.3, D.6 |
| Syndrome $s = He$, minimum-weight lookup decoder | Chapter 4 §D.3, §D.7 | D.3 |
| Tensor products, entangled state $\alpha\lvert000\rangle + \beta\lvert111\rangle$, qubit 0 leftmost | Chapter 5 §D.5–D.7 | D.1 |
| No-cloning | Chapter 5 §D.9; QFF P3 §1.5 | C |
| Pauli strings, clash rule (Theorem 6.2), Theorem 6.3, projectors $(I\pm P)/2$ | Chapter 6 §D.4–D.6 | D.2–D.5 |
| CNOT copies X forward and Z backward; ancilla measurement of $Z_0Z_1$ | Chapter 6 §D.7 | D.4 |
| Example 6.2 (single-error syndrome table), Example 6.4 (fault in the encoder) | Chapter 6 §E | D.3, D.4 |
| Bit-flip, phase-flip and depolarizing channels; $(p/3)^w(1-p)^{n-w}$; code capacity | Chapter 7 §D.2, §D.4, §D.7 | D.6, D.7 |
| Wilson interval, exact p-value | Chapter 1 §D.7; Chapter 7 Example 7.5 | D.8 |
| GHZ circuit | QFF P2 §3.5 | D.1 |
| Phase kickback (an ancilla in $\lvert+\rangle$ sees a sign) | QFF P3 §5.1–5.3 | D.4 (X-type checks) |

The QFF notes do not cover error-correcting codes. Everything from D.2 on is new material, but each step uses only
tools from Chapters 1–7.

## C. Motivation and intuition

Chapter 2 protected a classical bit by writing it three times and taking a majority vote. Two facts seem to forbid
doing the same with a qubit:

1. **No cloning** (Chapter 5 §D.9): there is no circuit that turns $|\psi\rangle|0\rangle|0\rangle$ into
   $|\psi\rangle|\psi\rangle|\psi\rangle$ for every $|\psi\rangle$.
2. **Measurement disturbs** (Chapter 5 §D.2): to take a majority vote you must *read* the three copies, and reading a
   qubit in a superposition destroys the superposition.

The three-qubit code gets around both with two ideas.

- **Spread, don't copy.** Two CNOTs turn $\alpha|0\rangle + \beta|1\rangle$ into $\alpha|000\rangle + \beta|111\rangle$.
  This is one entangled state of three qubits, not three copies. (Three copies would be
  $(\alpha|0\rangle + \beta|1\rangle)^{\otimes3}$, which has eight non-zero amplitudes when $\alpha\beta \ne 0$;
  Chapter 5 §D.6.) Linearity is not violated: the circuit maps $|0\rangle \mapsto |000\rangle$ and
  $|1\rangle \mapsto |111\rangle$ and extends linearly, exactly as no-cloning allows.
- **Ask about agreement, not about values.** Instead of reading each qubit, ask two yes/no questions: "do qubits 0
  and 1 agree?" and "do qubits 1 and 2 agree?". On $\alpha|000\rangle + \beta|111\rangle$ both answers are "yes" in
  both branches, so the answers carry no information about $\alpha$ and $\beta$, and asking them leaves the state
  alone. After one bit flip, say on qubit 0, *both branches* $|100\rangle$ and $|011\rangle$ answer "no, yes", so the
  answers locate the flip without revealing the data.

This chapter makes both ideas precise, builds the complete error table, measures the checks the way hardware would,
and then computes how often the code fails. The punchline is mixed: against bit flips the code works exactly like the
classical repetition code; against phase flips it is useless; and against the depolarizing noise used by the project
it is **worse than an unprotected qubit**. Chapter 9 repairs this with the Shor code.

## D. Formal theory

### D.1 Encoding and the code space

**The encoder.** The repository's encoding circuit (`encoding_circuit` in `codes.three_qubit_code`) is
$\text{CNOT}(0\to1)$ followed by $\text{CNOT}(0\to2)$, with the data on qubit 0 and qubits 1, 2 starting in $|0\rangle$.
Step by step, with qubit 0 written leftmost (the repository convention, Chapter 5 §D.7):

$$
(\alpha|0\rangle + \beta|1\rangle)|00\rangle
\;\xrightarrow{\text{CNOT}(0\to1)}\;
\alpha|000\rangle + \beta|110\rangle
\;\xrightarrow{\text{CNOT}(0\to2)}\;
\alpha|000\rangle + \beta|111\rangle .
\tag{8.1}
$$

Each CNOT flips its target only in the branch where qubit 0 is 1. This is the GHZ circuit of QFF P2 §3.5 with the
input $\alpha|0\rangle + \beta|1\rangle$ instead of $|+\rangle$. (Both intermediate states verified with the statevector
simulator.) We write

$$
|0_L\rangle = |000\rangle, \qquad |1_L\rangle = |111\rangle, \qquad
|\psi_L\rangle = \alpha|0_L\rangle + \beta|1_L\rangle ,
$$

and call these the **logical basis states** and the **encoded state** ("L" for logical).

**The checks.** The two parity checks are the Pauli strings $S_1 = Z_0Z_1$ (`ZZI`) and $S_2 = Z_1Z_2$ (`IZZ`).
On a basis state $|b_0b_1b_2\rangle$, $Z_iZ_j$ has eigenvalue $(-1)^{b_i \oplus b_j}$: $+1$ if bits $i$ and $j$ agree,
$-1$ if they differ (Chapter 6 §D.4).

**Definition (code space).** The **code space** is the set of three-qubit states $|\psi\rangle$ with
$S_1|\psi\rangle = |\psi\rangle$ and $S_2|\psi\rangle = |\psi\rangle$: the states on which both checks are certainly $+1$.

Which basis states are in it? Both checks $+1$ means $b_0 = b_1$ and $b_1 = b_2$, so only $|000\rangle$ and $|111\rangle$.
Every combination $\alpha|000\rangle + \beta|111\rangle$ is also in it (each check acts as $+1$ on both terms), and nothing
else is. So the code space is exactly the set of encoded states: **a two-dimensional space inside the
eight-dimensional space of three qubits**, i.e. room for exactly one qubit.

The same fact in projector form (Chapter 6 §D.6): the projector onto "$S_1 = +1$ and $S_2 = +1$" is

$$
\Pi_{\text{code}} = \frac{I + Z_0Z_1}{2}\cdot\frac{I + Z_1Z_2}{2}
= |000\rangle\langle000| + |111\rangle\langle111| ,
\qquad \operatorname{tr}\Pi_{\text{code}} = 2 = 2^{3-2}.
\tag{8.2}
$$

(Exercise 8.5 asks you to check the middle equality; verified numerically.)

**The trace (new notation).** The **trace** of a square matrix $M$, written $\operatorname{tr} M$, is the sum of its
diagonal entries. For a projector, the trace counts the dimension of the space it projects onto. In (8.2),
$\Pi_{\text{code}}$ is diagonal in the basis $\lvert000\rangle, \lvert001\rangle, \dots, \lvert111\rangle$, with 1 at
$\lvert000\rangle$ and $\lvert111\rangle$ and 0 everywhere else, so $\operatorname{tr}\Pi_{\text{code}} = 1 + 1 = 2$: two
basis states survive, so the code space is two-dimensional. In general a projector need not be diagonal in the basis you
happen to use, but its trace is still the dimension of its space. This rests on a fact your linear algebra course will prove: the
trace is the same in every basis, and in a basis built from the space's own vectors the projector is diagonal with 1s and
0s.

> *Worked mini-example (one qubit).* $\operatorname{tr} I = 1 + 1 = 2$ and $\operatorname{tr} Z = 1 + (-1) = 0$. The
> projector onto $\lvert0\rangle$ is $\frac{I+Z}{2} = \begin{pmatrix}1&0\\0&0\end{pmatrix}$, trace 1: a one-dimensional
> space. The projector onto $\lvert+\rangle$ is $\frac{I+X}{2} = \frac12\begin{pmatrix}1&1\\1&1\end{pmatrix}$. It is not
> diagonal, yet its trace is $\frac12 + \frac12 = 1$, again the dimension of the space it projects onto (the line through
> $\lvert+\rangle$). (DERIVED; all values checked in `docs/learning_companion/verification/verify_ch08.py`.)

The value $2 = 2^{3-2}$ anticipates the general rule of Chapter 11: $n$ qubits and $r$ independent checks leave a code
space of dimension $2^{n-r}$.

**The other three "rooms".** The eight basis states split into four pairs according to the two check values, written
as syndrome bits $b = (1 - m)/2$ (bit 1 for eigenvalue $-1$; the repository's convention, Chapter 6 §D.3):

| syndrome $(s_1 s_2)$ | basis states with these check values | reached from the code space by |
|---|---|---|
| `00` | $\lvert000\rangle, \lvert111\rangle$ | nothing (the code space) |
| `10` | $\lvert100\rangle, \lvert011\rangle$ | $X_0$ |
| `11` | $\lvert010\rangle, \lvert101\rangle$ | $X_1$ |
| `01` | $\lvert001\rangle, \lvert110\rangle$ | $X_2$ |

(Verified by building the four projectors.) **The syndrome tells you which room the state is in, never where inside
the room.** That is the whole trick: a single bit flip moves $\alpha|000\rangle + \beta|111\rangle$ into another room
*with the same $\alpha$ and $\beta$*, e.g. $X_0$ gives $\alpha|100\rangle + \beta|011\rangle$, and the measurement of the
checks reports the room.

**The stabilizer group.** Products of checks are also checks: $Z_0Z_1 \cdot Z_1Z_2 = Z_0Z_2$ (`ZIZ`, since $Z_1^2 = I$).
Together with $I$ these form the set

$$
\mathcal S = \{\texttt{III},\ \texttt{ZZI},\ \texttt{IZZ},\ \texttt{ZIZ}\},
$$

the **stabilizer group** of the code: every element acts as $+1$ on every encoded state. `ZZI` and `IZZ` are its
**generators**; the repository stores only the generators (`stabilizers=["ZZI", "IZZ"]`). Measuring `ZIZ` as well
would add no information, because its value is the product of the other two. Chapter 11 develops this properly.

### D.2 The parity checks, and why measuring them reveals nothing about $\alpha$ and $\beta$

By Theorem 6.3, measuring a Pauli check $S$ on a state that is a $+1$ eigenvector of $S$ gives $+1$ with probability 1
and leaves the state unchanged. Every encoded state is a $+1$ eigenvector of both checks (D.1). Therefore:

> **(DERIVED)** Measuring $Z_0Z_1$ and $Z_1Z_2$ on $\alpha|000\rangle + \beta|111\rangle$ gives $(+1, +1)$ with certainty,
> for every $\alpha, \beta$, and leaves the state exactly as it was.

The outcome probabilities do not depend on $\alpha, \beta$ at all, so the measurement cannot reveal them. (Checked: on
20 random encoded states the expectation of each of `ZZI`, `IZZ`, `ZIZ` is $+1$ to machine precision.)

**Contrast: measuring a qubit.** Measuring qubit 0 alone in the Z basis asks "is the stored value 0 or 1?". With
$\alpha = 0.6$, $\beta = 0.8i$ it gives 1 with probability $|\beta|^2 = 0.64$ and 0 with probability 0.36, and after the
answer 0 the state is $|000\rangle$: the superposition is gone (verified). That single-qubit measurement is exactly the
"read the copies" step of the classical majority vote, and it is what the code must avoid.

**After an error.** Suppose a Pauli error $E$ has hit the encoded state. By Theorem 6.3 applied to each check: the
outcome of check $S$ is $-1$ with certainty if $E$ anticommutes with $S$, and $+1$ with certainty if they commute, and
again the state is not disturbed. So for a Pauli error:

$$
\text{syndrome bit } s_k = \begin{cases} 1 & \text{if } E \text{ anticommutes with } S_k,\\ 0 & \text{if it commutes,}\end{cases}
\tag{8.3}
$$

which depends on $E$ only, never on $\alpha, \beta$. This is the quantum version of Chapter 4's $s = He$.

*A remark for later.* Rule (8.3) assumes $E$ is a Pauli string. Chapter 9 §D.6 shows what happens for any other
error (for example a small rotation): the syndrome measurement is then genuinely random, and the act of measuring
turns the error into a Pauli error. That is why everything in this book can be done with Pauli errors.

### D.3 The syndrome table and the decoder

**All single errors.** Chapter 6, Example 6.2, computed the syndromes of the nine single-qubit errors by counting
clashes. The result:

| error on qubit 0 / 1 / 2 | syndrome |
|---|---|
| $X$ or $Y$ on qubit 0 | `10` |
| $X$ or $Y$ on qubit 1 | `11` |
| $X$ or $Y$ on qubit 2 | `01` |
| $Z$ on any qubit | `00` |

A Z check clashes only with an $X$ or $Y$, so **the syndrome sees only the bit-flip part of an error**. In the binary
form of Chapter 6 §D.8, the syndrome is computed from the $x$-bits alone.

**The decoder.** A decoder is a rule "syndrome $\mapsto$ correction". The repository's decoder (Chapter 4 §D.7, now for
Pauli strings) stores, for each syndrome, *one Pauli error of the smallest possible weight* with that syndrome:

$$
\texttt{00} \mapsto \texttt{III},\qquad
\texttt{10} \mapsto \texttt{XII},\qquad
\texttt{11} \mapsto \texttt{IXI},\qquad
\texttt{01} \mapsto \texttt{IIX}.
\tag{8.4}
$$

(Read from `codes.three_qubit_code().correction_for`; verified.) Note a choice hidden here: syndrome `10` has *two*
weight-1 explanations, `XII` and `YII`. The table holds `XII` because of how it is built: all $4^3 = 64$ Pauli
strings are listed with the letter codes $I=0, X=1, Y=2, Z=3$, sorted by weight with a *stable* sort, and the first
string of each syndrome is kept, and `XII` (codes 1, 0, 0) comes before `YII` (2, 0, 0). Exercise 8.13 shows that
this tie-break is harmless under depolarizing noise but disastrous under bit-flip noise.

**What is left after correcting: the residual.** Apply error $E$, measure syndrome $s(E)$, apply correction
$C = C(s(E))$. The net effect on the qubits is the Pauli string $R = CE$ (up to a global phase), the **residual**.
Because $C$ was chosen to have the same syndrome as $E$, the syndrome of $R$ is $s(C) \oplus s(E) = \texttt{00}$.
(Syndromes add mod 2 under multiplication, because anticommuting with both factors cancels:
$(-1)^{c_1}(-1)^{c_2} = (-1)^{c_1 + c_2}$.) So **$R$ always lands back in the code space.** The question is only
*what it does there*.

**Three kinds of zero-syndrome Pauli.** Of the 64 Pauli strings, 16 have syndrome `00` (verified): exactly the strings
whose letters on all three qubits are drawn from $\{I, Z\}$, or all three from $\{X, Y\}$. They fall into two kinds:

- the 4 elements of the stabilizer group $\mathcal S$: they act as $+1$ on every encoded state, so the residual did
  nothing. **Success.**
- the other 12: they map the code space to itself but change the encoded state, for example $Z_0$ sends
  $\alpha|000\rangle + \beta|111\rangle$ to $\alpha|000\rangle - \beta|111\rangle$. **Failure: a logical error.** These are
  the logical operators of D.5.

This gives the **failure rule** that the repository uses everywhere (method `StabilizerCode.failures`):

> **(DERIVED for this code; general version in Chapter 11.)** Decoding error $E$ fails if and only if the residual
> $R = C(s(E))\,E$ anticommutes with $\bar X = $ `XXX` or with $\bar Z = $ `ZII`.

Why does "anticommutes with a logical operator" detect the 12 bad residuals? Among the 16 zero-syndrome strings, the
ones that commute with both `XXX` and `ZII` are exactly the four stabilizers (verified by listing them). So
"commutes with both" $\Leftrightarrow$ "in $\mathcal S$" $\Leftrightarrow$ success.

**Worked use of the rule.**

| error $E$ | syndrome | correction $C$ | residual $R = CE$ | verdict |
|---|---|---|---|---|
| `XII` | `10` | `XII` | `III` | success |
| `YII` | `10` | `XII` | `ZII` (since $XY = iZ$) | **failure**: logical Z |
| `ZII` | `00` | `III` | `ZII` | **failure**: logical Z |
| `XXI` | `01` | `IIX` | `XXX` | **failure**: logical X |
| `ZZI` | `00` | `III` | `ZZI` $\in \mathcal S$ | success (the error did nothing) |
| `XZZ` | `10` | `XII` | `IZZ` $\in \mathcal S$ | success |

(Every row verified with the library and, for `YII`, `ZII` and `XXI`, on the statevector simulator with a random
stored state.) A **logical error is silent**: after the correction, both checks read $+1$ again, so nothing in the
syndrome tells you that something went wrong. Exactly as with the classical repetition code (Chapter 2), you only find
out by comparing with the original, which a simulation can do and a real device cannot.

**The complete rule for this code.** Write $n_X(E)$ for the number of qubits on which $E$ has an X part ($X$ or $Y$) and
$n_Z(E)$ for the number with a Z part ($Z$ or $Y$). Then

$$
\text{decoding } E \text{ fails} \iff n_X(E) \ge 2 \quad\text{or}\quad n_Z(E) \text{ is odd.}
\tag{8.5}
$$

*Derivation.* The decoder handles the X parts exactly like majority vote: if $n_X \le 1$ it removes them, if
$n_X \ge 2$ it completes them to `XXX` (the classical failure of Chapter 2). It never touches the Z parts, because the
correction table (8.4) contains only X's. So the residual's Z part is the error's Z part. A Z-only string with an even
number of Z's is a stabilizer ($\texttt{ZZI}, \texttt{IZZ}, \texttt{ZIZ}, \texttt{III}$); with an odd number it is
$\texttt{ZII}, \texttt{IZI}, \texttt{IIZ}$ or $\texttt{ZZZ}$, each a logical Z (D.5). Combining: success needs the X part
removed ($n_X \le 1$) and the Z part trivial ($n_Z$ even). (Rule (8.5) checked against the library on all 64 strings.)

### D.4 Measuring the syndrome with ancilla qubits

Hardware measures single qubits in the Z basis, not $Z_0Z_1$. Chapter 6 §D.7 showed the standard trick for one
check: an extra **ancilla** (helper) qubit in $|0\rangle$, a CNOT from each data qubit of the check onto the ancilla,
then a Z measurement of the ancilla. The proof there: measuring $Z_a$ after the circuit $V$ is the same as measuring
$V^\dagger Z_a V = Z_0Z_1Z_a$ before it, and $Z_a = +1$ on the fresh ancilla.

The repository applies this to both checks at once (`codes.measure_syndrome_with_ancillas`):

```
 data 0  ──●──────────────────────
 data 1  ──┼────●────●────────────
 data 2  ──┼────┼────┼────●───────
 anc. 3  ──⊕────⊕────┼────┼───[M] → s1  (parity of data 0, 1)
 anc. 4  ────────────⊕────⊕───[M] → s2  (parity of data 1, 2)
           CNOT(0→3) CNOT(1→3) CNOT(1→4) CNOT(2→4)
```

```python
def measure_syndrome_with_ancillas(state, rng):
    full = np.kron(np.asarray(state, dtype=complex), sv.zero_state(2))   # data (x) |00>: qubits 3, 4 are helpers
    full = sv.apply_circuit(full, [(sv.CNOT, [0, 3]), (sv.CNOT, [1, 3]), (sv.CNOT, [1, 4]), (sv.CNOT, [2, 4])])
    first, full = sv.measure(full, 3, rng)                 # s1
    second, full = sv.measure(full, 4, rng)                # s2
    data = full.reshape(8, 4)[:, 2 * first + second]       # amplitudes with helpers = |first second>
    return (first, second), data
```

*The last line, decoded.* With qubit 0 leftmost, the index of the five-qubit basis state $|d_0d_1d_2\,a_3a_4\rangle$ is
$4\cdot(\text{data index}) + 2a_3 + a_4$. Reshaping the 32 amplitudes into an $8\times4$ table puts the data index in the
row and $2a_3 + a_4$ in the column. After the measurements only one column is non-zero, the one with
$(a_3, a_4) = (s_1, s_2)$, and that column is the data state. (Checked for `IXI`: the helpers end in $|11\rangle$ with
certainty and column 3 equals the damaged data state.)

**Why it works, in one line per branch.** On a Pauli-damaged encoded state, every branch has the same parities
(that is what the room table of D.1 says), so the CNOTs write the *same* bits $s_1, s_2$ into the helpers in every
branch: the five-qubit state is (damaged data) $\otimes |s_1s_2\rangle$, a product state. Measuring the helpers then
reads $s_1, s_2$ with certainty and leaves the data alone. (Verified for all 64 Pauli errors: the syndrome equals the
clash-rule syndrome, and the data state is unchanged up to global phase.)

**X-type checks: the ancilla starts in $|+\rangle$.** The Shor code of Chapter 9 also needs checks made of X's, such as
$X_0X_1$. The mirror-image circuit is: ancilla in $|0\rangle$, $H$ on the ancilla (making $|+\rangle$), CNOTs *from* the
ancilla *onto* each data qubit of the check, $H$ again, measure. Reason: a CNOT copies X *forward* from control to
target (Chapter 6 §D.7), so with $V = \text{CNOT}(a\to1)\,\text{CNOT}(a\to0)$, $V^\dagger X_a V = X_aX_0X_1$; the ancilla
in $|+\rangle$ has $X_a = +1$, and "$H$ then measure Z" is a measurement of $X$ (Chapter 5 §D.3). This is QFF P3's phase
kickback: the ancilla in $|+\rangle$ picks up the sign $\pm1$ of $X_0X_1$. (Verified on 10 random two-qubit data
states: the ancilla reads 1 with probability $\Pr(X_0X_1 = -1)$, and the data are left in the matching eigenstate.)

**What can go wrong on the ancilla (preview of Volume III).** The analysis above assumes perfect gates. Two single
faults show why real syndrome extraction is harder (both verified on the five-qubit simulator):

1. **An X error on ancilla 3 just before it is measured** flips $s_1$. On a perfectly clean encoded state the decoder
   then sees `10` and applies `XII`, *creating* a data error. In one round this is not yet a logical error (a later
   perfect round would remove it), but it shows that a syndrome cannot simply be trusted. The cure, repeating the
   measurement over several rounds, is the subject of Chapters 17 and 20.
2. **A Z error on ancilla 3 between its two CNOTs** is copied *backward* by $\text{CNOT}(1\to3)$ onto the control, data
   qubit 1: the data end up with $Z_1$, and the syndrome reads `00`. For this code $Z_1$ is a logical Z (D.5). So
   one fault on a helper qubit produced an undetected logical error. This is the same mechanism as Example 6.4 and as
   the "hook" errors of the surface code (Chapter 16 §16.6).

The project's Phase 4 experiments use **code-capacity noise** (Chapter 7 §D.7): errors only on the data, once, and
perfect syndrome measurement. Neither fault above can happen there. Keep that in mind when reading E4.1.

### D.5 Logical operators and distance

**Definition (logical operator, for this book).** A **logical operator** is a Pauli string that maps the code space
to itself (so it commutes with every check) but is not in the stabilizer group (so it changes some encoded state).

The repository's choices are $\bar X = $ `XXX` and $\bar Z = $ `ZII`. Their action on the logical basis:

$$
\bar X|0_L\rangle = XXX|000\rangle = |111\rangle = |1_L\rangle,\quad \bar X|1_L\rangle = |0_L\rangle;\qquad
\bar Z|0_L\rangle = |0_L\rangle,\quad \bar Z|1_L\rangle = -|1_L\rangle .
\tag{8.6}
$$

So on the encoded qubit, `XXX` acts exactly as $X$ and `ZII` exactly as $Z$ act on a bare qubit. Also, like $X$ and
$Z$, they anticommute (one clash: position 0). (Verified.)

**Many strings, one logical operator.** Multiplying a logical operator by a stabilizer does not change its action on
the code space, because the stabilizer acts as $+1$ there: if $S|\psi_L\rangle = |\psi_L\rangle$ then
$\bar Z S|\psi_L\rangle = \bar Z|\psi_L\rangle$. So

$$
\bar Z = \texttt{ZII} \sim \texttt{ZII}\cdot\texttt{ZZI} = \texttt{IZI} \sim \texttt{ZII}\cdot\texttt{ZIZ} = \texttt{IIZ}
\sim \texttt{ZII}\cdot\texttt{IZZ} = \texttt{ZZZ},
$$

where $\sim$ means "acts identically on the code space". This is the syllabus's "$\bar Z = ZII \sim ZZZ$". Likewise
$\bar X = $ `XXX` $\sim$ `XXX`$\cdot$`ZZI` $= -$`YYX` (qubit by qubit: $XZ = -iY$, $XZ = -iY$, $X$, and
$(-i)^2 = -1$). So `YYX` acts as $-\bar X$ on the code space: the same logical operation up to a global phase.
(All verified on the code-space projector.) Altogether the 12 non-trivial zero-syndrome strings of D.3 are the four
versions each of $\bar X$, $\bar Y$ and $\bar Z$.

**Definition (distance).** The **distance** $d$ of a code is the smallest weight of a logical operator: the fewest
qubits an error must touch to change the encoded state without being detected.

For this code `ZII` has weight 1, so **$d = 1$**: a single phase flip is an undetectable logical error. The code is a
$[[3, 1, 1]]$ code in the standard notation $[[n, k, d]]$ ($n$ physical qubits, $k$ encoded qubits; Chapter 13). If we
look only at errors made of X's, the lightest logical is `XXX`, weight 3: **against bit flips only, the distance is 3**
(verified by listing). The repository records both facts (`DISTANCE` in `scripts/phase4_logical_error.py`:
"3 against X only (1 as a quantum code)").

*Compare with Chapter 4.* For a classical code the distance is the smallest weight of a non-zero codeword. Here the
role of "non-zero codeword" is played by "logical operator": both are the smallest change that the checks cannot
see and that matters.

### D.6 The logical error rate under bit-flip noise

**Setting (code capacity, Chapter 7 §D.7).** The qubit is encoded perfectly. Each of the three qubits independently
suffers bit flip($p$): $X$ with probability $p$, nothing otherwise. The syndrome is measured perfectly, once; the
correction is applied perfectly. **Logical error rate per shot** $P_L$ = probability that the final state differs from
the encoded original.

Only X-only patterns occur, so $n_Z = 0$ and by (8.5) decoding fails iff $n_X \ge 2$: on `XXI`, `XIX`, `IXX`, `XXX`
(4 of the 8 patterns; verified). By the product rule (Chapter 1, (1.1)) a pattern with $w$ flips has probability
$p^w(1-p)^{3-w}$, so

$$
P_L^{\text{bit flip}}(p) = 3p^2(1-p) + p^3 = 3p^2 - 2p^3 .
\tag{8.7}
$$

This is formula (2.1) of the classical repetition code, for a good reason: under bit-flip noise the quantum code
*is* the repetition code applied to both branches $|000\rangle$ and $|111\rangle$ at once. Every consequence from
Chapter 2 carries over: $P_L < p$ for $0 < p < 1/2$, the leading term $3p^2$, slope 2 on a log-log plot.
$P_L(0.1) = 0.028$ and $P_L(0.2) = 0.104$. (Checked against `exact_logical_error_rate(noise.bit_flip(p))` at six
values of $p$.)

### D.7 Phase flips and depolarizing noise: when the code makes things worse

**Phase-flip noise** ($Z$ with probability $p$ on each qubit). Now $n_X = 0$ always, the syndrome is always `00`, the
decoder never acts, and by (8.5) decoding fails iff the number of $Z$'s is odd:

$$
P_L^{\text{phase flip}}(p) = 3p(1-p)^2 + p^3 = 3p - 6p^2 + 4p^3 = \frac{1 - (1-2p)^3}{2} .
\tag{8.8}
$$

The last form is the classical "probability that an odd number of three independent coins come up heads" (Exercise
8.8). For small $p$, $P_L \approx 3p$: **three times worse than a bare qubit**, because we have given the noise three
qubits to hit instead of one and the code cannot see any of the hits. (Verified against the library.)

**Depolarizing noise** ($X$, $Y$, $Z$ each with probability $p/3$; Chapter 7 §D.2). Count failing patterns by weight with
rule (8.5).

- *Weight 1 (9 patterns).* $X$ is corrected; $Y$ leaves a Z after correction (odd $n_Z$); $Z$ is unseen. **6 fail.**
- *Weight 2 (27 patterns: 3 pairs of positions, 9 letter pairs each).*
  - both letters have an X part ($X$ or $Y$ on both: 4 letter pairs per position pair, 12 patterns): $n_X = 2$, **all
    12 fail**;
  - exactly one X part (one of $\{X, Y\}$ with a $Z$: 4 per position pair, 12 patterns): the X part is corrected; with
    $X$+$Z$, $n_Z = 1$ (fail), with $Y$+$Z$, $n_Z = 2$ (success): **6 fail**;
  - $ZZ$ (3 patterns): a stabilizer, **0 fail**.
  Total **18 fail**.
- *Weight 3 (27 patterns).* Success needs $n_X \le 1$ and $n_Z$ even. $n_X = 0$ means `ZZZ` ($n_Z = 3$, fail). $n_X = 1$
  with an $X$: two $Z$'s, $n_Z = 2$, success; with a $Y$: $n_Z = 3$, fail. So only `XZZ`, `ZXZ`, `ZZX` survive:
  **24 fail.**

The failing counts by weight are therefore $N = (0, 6, 18, 24)$, the numbers previewed in Chapter 7, Example 7.2, and
written into E4.1's plan. (All three category counts and the three survivors verified against the library.) With
(7.3), the probability of one weight-$w$ pattern is $(p/3)^w(1-p)^{3-w}$, so

$$
\begin{aligned}
P_L^{\text{dep}}(p) &= 6\cdot\tfrac p3(1-p)^2 + 18\left(\tfrac p3\right)^2(1-p) + 24\left(\tfrac p3\right)^3\\
&= 2p(1-p)^2 + 2p^2(1-p) + \tfrac{8}{9}p^3\\
&= 2p(1-p)\,[(1-p) + p] + \tfrac89p^3 \;=\; 2p - 2p^2 + \tfrac89p^3 .
\end{aligned}
\tag{8.9}
$$

$P_L^{\text{dep}}(0.1) = 0.2 - 0.02 + 0.000889 = 0.180889$ (Example 7.2 found the same 0.1809 by summing the three
terms). (Closed form checked against the library at eight values of $p$ from 0.001 to 0.9.)

**Worse than no code, and for how long?** A bare qubit under depolarizing($p$) is changed with probability $p$. Compare:

$$
P_L^{\text{dep}}(p) - p = p - 2p^2 + \tfrac89p^3 = p\left(1 - 2p + \tfrac89p^2\right) = \tfrac89\,p\,(p - \tfrac34)(p - \tfrac32).
\tag{8.10}
$$

(Expand $\tfrac89(p - \tfrac34)(p - \tfrac32) = \tfrac89(p^2 - \tfrac94p + \tfrac98) = \tfrac89p^2 - 2p + 1$.) For
$0 < p < 3/4$ both brackets are negative, their product positive, so $P_L^{\text{dep}} > p$. **The three-qubit code is
worse than an unprotected qubit at every depolarizing strength below $3/4$** (DERIVED; checked on a grid). At small
$p$, $P_L \approx 2p$: twice as bad. At exactly $p = 3/4$, depolarizing noise scrambles every state (Chapter 7 §D.5),
and the two rates meet; above that the comparison has no practical meaning. E4.1 tested $p \le 0.3$ and reports that
the code is above the bare qubit's rate at every $p$ tested, which is consistent with (8.10).

**Why it is worse: the counting picture.** Six of the nine single-qubit errors already defeat the code, each with
probability $p/3$: that is $6 \cdot p/3 = 2p$. A bare qubit has only three ways to fail, total probability $p$. A code
can only beat "no code" if *no* weight-1 error defeats it, i.e. if its distance is at least 3 against *every* kind of
error. That is precisely what the Shor code achieves (Chapter 9).

**One more view (optional).** Under depolarizing noise each qubit gets a Z part with probability $2p/3$
(Chapter 7 §D.3). Ignoring X parts, the code fails when the number of Z parts is odd, which by (8.8) with $2p/3$ in
place of $p$ happens with probability $(1 - (1 - 4p/3)^3)/2 = 0.1745$ at $p = 0.1$. The rest of the 0.1809 comes from
patterns with two or more X parts and an even number of Z parts. (Both numbers verified.)

### D.8 Repository walk-through and experiment E4.1, arms A, B and E

**The class.** `codes.StabilizerCode` (in `src/qec/codes.py`) holds a code as data: the list of stabilizer
generators, `logical_x`, `logical_z`, an `encoding_circuit` and `data_qubit`. The three-qubit code is the instance
returned by `codes.three_qubit_code()`:

```python
def three_qubit_code():
    """|0> -> |000>, |1> -> |111>. Protects against one bit flip, not against phase flips."""
    return StabilizerCode(
        name="3-qubit bit-flip code",
        stabilizers=["ZZI", "IZZ"],           # S1 = Z0 Z1, S2 = Z1 Z2           (D.1)
        logical_x="XXX",                     # X-bar                            (D.5)
        logical_z="ZII",                     # Z-bar
        encoding_circuit=[(sv.CNOT, [0, 1]), (sv.CNOT, [0, 2])],   # (8.1)
    )
```

When the object is created, the constructor enumerates all $4^n$ Pauli strings as rows of letter codes (0–3),
builds the lookup table, and marks which strings fail. Everything else is read off these arrays.

| What | Method | Chapter section |
|---|---|---|
| syndrome of a label | `syndrome_of(error)` (binary form, (6.14)) | D.2, (8.3) |
| correction for a syndrome | `correction_for(syndrome)` | D.3, (8.4) |
| failure of one error | `is_logical_error(error)` | D.3, (8.5) |
| failure of many errors at once | `failures(codes)` | D.3 |
| failing counts by weight | `count_failing_patterns_by_weight()` | D.7 |
| exact $P_L$ for any single-qubit Pauli channel | `exact_logical_error_rate(channel)` | D.6, D.7; Chapter 10 §D.1 |
| sampled failures ("fast" route) | `sample_failures(channel, shots, rng)` | Chapter 10 §D.2 |
| encode / measure stabilizers / recover on a state vector | `encode`, `measure_syndrome`, `recover` | D.1, D.2 |
| every shot on the simulator ("simulation" route) | `codes.count_failures_by_simulation` | Chapter 10 §D.2 |
| ancilla circuit | `codes.measure_syndrome_with_ancillas` (three-qubit code only) | D.4 |

**The failure rule in code** (annotated excerpt of `StabilizerCode.failures`):

```python
codes = np.atleast_2d(np.asarray(codes))                       # one error per row, letters as 0..3
correction = self._table[self._syndrome_index(codes)]          # look up C(s(E)) for every row      (8.4)
x = (noise.has_x(codes) ^ noise.has_x(correction)).astype(np.int64)   # residual R = C E, X part (XOR)
z = (noise.has_z(codes) ^ noise.has_z(correction)).astype(np.int64)   # residual, Z part
failed = np.zeros(codes.shape[0], dtype=np.int64)
for logical in self._logicals:                                 # X-bar and Z-bar in binary form
    failed |= _anticommutes(x, z, logical)                     # clash count mod 2, (6.13)
return failed.astype(np.uint8)
```

Algorithmic purpose: the multiplication $R = CE$ becomes an XOR of $(x|z)$ bit-vectors (phases are irrelevant), and
"anticommutes" becomes a dot product mod 2, so millions of errors are decided with a few array operations. Scientific
purpose: this is the "fast" route of E4.1, and it rests on the failure rule of D.3. That rule is checked against the
statevector simulator for all 64 patterns by `test_failure_rule_matches_simulation_for_every_three_qubit_error`.

**The tests that pin the chapter's claims down** (all in `tests/test_codes.py`):
`test_three_qubit_encoding_by_hand` (8.1), `test_encoded_states_are_plus_one_eigenstates_of_every_stabilizer` (D.2),
`test_logical_operators_act_as_x_and_z_on_the_encoded_qubit` (8.6),
`test_three_qubit_syndrome_table_by_hand` (D.3),
`test_ancilla_circuit_gives_the_same_syndrome_as_direct_measurement` (D.4),
`test_three_qubit_code_corrects_one_bit_flip_and_fails_on_two` (8.7),
`test_three_qubit_code_does_not_see_phase_flips` (D.7),
`test_three_qubit_code_under_bit_flips_is_3p2_minus_2p3` (8.7),
`test_three_qubit_code_under_depolarizing_noise_is_worse_than_no_code` (8.9),
`test_every_shot_through_the_simulator_agrees_with_3p2_minus_2p3` (Monte Carlo through the simulator).
The ancilla circuit is also compared with Qiskit in `tests/test_qiskit_crosscheck.py`.

**Experiment E4.1, the three-qubit arms.** The plan (docstring of `scripts/phase4_logical_error.py`, fixed before the
run; log entry E4.1 in `logs/experiment_log.md`) has five arms. Three concern this chapter:

| Arm | Noise | Method | $p$ values | Shots per point | Prediction |
|---|---|---|---|---|---|
| A | bit flip | **simulation**: every shot on the statevector simulator | 0.05, 0.1, 0.2, 0.3, 0.5 | 150,000 | (8.7), derived by hand |
| B | bit flip | **fast**: sampled pattern + failure rule | 0.01 … 0.5 (7 values) | about 1000/prediction, clamped to $[10^6, 2\times10^7]$ | (8.7) |
| E | depolarizing | fast | 0.005 … 0.3 (7 values) | same rule | (8.9) via $N = (0, 6, 18, 24)$ |

*What each arm tests.*
- **Arm A** is the independent check of this chapter's theory. Each shot encodes a random qubit state, applies sampled
  X errors, measures both stabilizers on the state vector, applies the table's correction, and compares the result
  with the original (a failure is fidelity below $1 - 10^{-9}$). Nothing in this route uses the failure rule (8.5). So
  agreement with (8.7) checks the encoder, the syndrome measurement, the table and the formula together.
- **Arm B** uses the failure rule, but the prediction (8.7) was derived by hand. Agreement checks the rule and the
  sampler against an independent formula, at small $p$ where arm A would be slow.
- **Arm E** uses the failure rule *and* a prediction built from counts that came partly from the same rule (only
  $N_1 = 6$ was derived by hand in the plan; this chapter has now derived all four). So arm E checks the sampling and
  the bookkeeping, not the decoder. The script's docstring says so explicitly.

*Results (SIMULATED; read from `results/phase4_logical_error.csv`, seed 20261111, commit `3c5da78`).* All 19 points of
arms A, B and E are inside their 95% Wilson intervals. The deviations from the prediction, in standard errors
$z = (\hat p - P_L)/\sqrt{P_L(1-P_L)/n}$:

| Arm | $z$ at each $p$ (in the order listed above) |
|---|---|
| A | $-0.02$, $0.25$, $1.31$, $1.36$, $0.81$ |
| B | $0.06$, $-0.55$, $-0.38$, $0.15$, $-1.45$, $-0.12$, $-0.79$ |
| E | $-1.49$, $0.65$, $1.21$, $-0.40$, $-0.78$, $-0.28$, $-0.73$ |

(Recomputed from the CSV, together with every interval and p-value; verified.) The largest $|z|$ is 1.49: entirely
ordinary for 19 points. For example, at arm A, $p = 0.1$: 4216 failures in 150,000 shots, $\hat p = 0.028107$, against
$P_L = 0.028$.

*In the figure* `figures/phase4_logical_error.png`, left panels: the blue line is (8.7), the orange line (8.9), the
grey line "no code: fails with probability $p$". Rings are arm A, dots arms B and E. The orange line lies *above* the
grey line everywhere: that is (8.10) made visible. The blue line crosses the grey one only at $p = 0.5$, the classical
break-even of Chapter 2. The lower panel shows the $z$ values in the table, all inside the shaded band $[-2, 2]$.
Chapter 10 reads the whole figure, including the Shor panel and the two interval misses.

## E. Worked examples

### Example 8.1 (introductory): one bit flip, followed through every step

Store $|\psi\rangle = 0.6|0\rangle + 0.8i|1\rangle$.

1. *Encode* (8.1): $0.6|000\rangle + 0.8i|111\rangle$.
2. *Error* $X_1$: $0.6|010\rangle + 0.8i|101\rangle$. Both branches have bits (0,1) disagreeing and bits (1,2) disagreeing.
3. *Syndrome*: $Z_0Z_1 = -1$, $Z_1Z_2 = -1$ in both branches, so the measurement gives syndrome `11` with
   certainty and does not change the state (it is an eigenstate of both checks).
4. *Correction*: the table (8.4) gives `IXI`. Applying $X_1$ restores $0.6|000\rangle + 0.8i|111\rangle$.

At no point did anything depend on 0.6 or $0.8i$; at no point did we learn them. Now repeat with error $Y_1$:
$Y|0\rangle = i|1\rangle$ and $Y|1\rangle = -i|0\rangle$, so step 2 gives $0.6i|010\rangle + 0.8|101\rangle$. The syndrome
is still `11`, the correction $X_1$ gives $0.6i|000\rangle + 0.8|111\rangle = i\,(0.6|000\rangle - 0.8i|111\rangle)$. Up to
the global phase $i$ this is the encoded state of $0.6|0\rangle - 0.8i|1\rangle = Z|\psi\rangle$: a logical Z error,
exactly as the residual $R = X_1Y_1 = iZ_1$ predicted.

### Example 8.2 (project-related): reproducing E4.1's number at arm E, $p = 0.01$

E4.1 reports, for the three-qubit code under depolarizing(0.01), 19,892 failures in $10^6$ shots.

- Prediction from (8.9): $2(0.01) - 2(0.0001) + \tfrac89(10^{-6}) = 0.02 - 0.0002 + 0.00000089 = 0.0198009$.
  This equals the CSV's `expected` column (verified).
- Observed rate $\hat p = 0.019892$. Standard error at the prediction:
  $\sqrt{0.0198009 \times 0.9801991 / 10^6} = 1.393\times10^{-4}$. So $z = (0.019892 - 0.0198009)/1.393\times10^{-4} = 0.65$.
- Interpretation: consistent with the prediction, and $\hat p \approx 2p$, twice the bare-qubit rate of $0.01$.

### Example 8.3 (project-related): two faults that beat the code in different ways

(a) $E = $ `XIX` (two bit flips). Syndrome: `XIX` clashes once with `ZZI` (position 0) and once with `IZZ` (position 2),
so `11`. Correction `IXI`. Residual `XXX` $= \bar X$. Failure: the decoder "repaired" the middle qubit, which was fine, and
flipped the stored qubit.

(b) $E = $ `YIZ` ($n_X = 1$, $n_Z = 2$). Syndrome `10` (the X part on qubit 0), correction `XII`, residual
$XY \otimes I \otimes Z = iZ \otimes I \otimes Z$, i.e. `ZIZ` $\in \mathcal S$. **Success**, although two qubits were hit.
Rule (8.5): $n_X = 1 \le 1$ and $n_Z = 2$ is even. Errors that *look* worse are not always worse; what matters is the
residual's class.

### Example 8.4 (computational): the same facts from the repository

Run from the repository root with the virtual environment active (real output, 2026-11-25):

```python
from qec import codes, noise

three = codes.three_qubit_code()
print(three.syndrome_of("IXI"), three.correction_for((1, 1)))      # (1, 1) IXI
print(three.is_logical_error("YII"), three.is_logical_error("XZZ")) # True False
print(three.count_failing_patterns_by_weight())                     # [0, 6, 18, 24]
print(round(three.exact_logical_error_rate(noise.bit_flip(0.1)), 6))      # 0.028
print(round(three.exact_logical_error_rate(noise.depolarizing(0.1)), 6))  # 0.180889
print(round(three.exact_logical_error_rate(noise.phase_flip(0.1)), 6))    # 0.244
```

(Each value is also checked in `verify_ch08.py`; $3(0.1) - 6(0.01) + 4(0.001) = 0.244$.)

## F. Visual summary

```
  ENCODE                         CHECKS (both +1 on the code space)       ROOMS (syndrome s1 s2)
  a|0>+b|1> ─●──●─               S1 = Z0 Z1   "do 0 and 1 agree?"         00: a|000> + b|111>   code space
  |0>  ──────⊕──┼─               S2 = Z1 Z2   "do 1 and 2 agree?"         10: a|100> + b|011>   after X0
  |0>  ─────────⊕─                                                        11: a|010> + b|101>   after X1
  = a|000> + b|111>              syndrome bit = 1 iff error anticommutes  01: a|001> + b|110>   after X2

  DECODE: 00→III 10→XII 11→IXI 01→IIX        residual R = C·E has syndrome 00:
                                             R ∈ {III, ZZI, IZZ, ZIZ}  → success
                                             R ~ XXX, ZII, or both      → logical error (silent)

  FAILS  ⇔  ≥ 2 qubits with an X part   OR   an odd number of Z parts           (8.5)

  NOISE          FAILING COUNTS (w = 0..3)     P_L                        vs bare qubit p
  bit flip       0, 0, 3, 1   (X only)          3p² − 2p³                  better for p < 1/2
  phase flip     0, 3, 0, 1   (Z only)          3p − 6p² + 4p³ ≈ 3p        worse
  depolarizing   0, 6, 18, 24                   2p − 2p² + 8p³/9 ≈ 2p      worse for all p < 3/4
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Code definition | `codes.three_qubit_code()` in `src/qec/codes.py` | stabilizers `ZZI`, `IZZ`; $\bar X$ `XXX`; $\bar Z$ `ZII` |
| General small-code machinery | `codes.StabilizerCode` | enumerates all $4^n$ Paulis; only for small $n$ |
| Lookup table and its tie-break | `StabilizerCode._build_table` | stable sort by weight; first string per syndrome |
| Failure rule | `StabilizerCode.failures`, helper `_anticommutes` | (8.5) in binary form |
| Exact rates | `count_failing_patterns_by_weight`, `exact_logical_error_rate` | (8.7)–(8.9) |
| Statevector route | `encode`, `measure_syndrome`, `recover`, `codes.count_failures_by_simulation` | used by arm A |
| Ancilla extraction | `codes.measure_syndrome_with_ancillas` | D.4; data qubits 0–2, helpers 3–4 |
| Pauli measurement | `pauli.measure_pauli` (used by `measure_syndrome`) | (6.4), Theorem 6.3 |
| Tests | `tests/test_codes.py` (list in D.8); `tests/test_qiskit_crosscheck.py` | |
| Experiment | `scripts/phase4_logical_error.py`; `results/phase4_logical_error.csv` and `.json`; `figures/phase4_logical_error.png`; log entry E4.1 | arms A, B, E |
| Study note | `docs/study/phase4.md` | the project's own short version of this chapter |

## H. Common misconceptions

1. **"The code stores three copies of the qubit."** It stores one entangled state; three copies would violate
   no-cloning and would have eight amplitudes, not two (C, D.1).
2. **"Measuring the checks measures the qubits."** It measures only parities. On the code space the outcome is
   certain and the state is untouched (D.2). Measuring a single data qubit would destroy the superposition.
3. **"The syndrome tells you the error."** It tells you which room the state is in. Different errors share a syndrome
   (`XII` and `YII`; all three $Z$'s and $I$), and the decoder must guess (D.3).
4. **"After decoding, all checks pass, so the qubit is fine."** A logical error is silent: the residual has syndrome
   `00` whether it is a stabilizer or a logical operator (D.3).
5. **"The three-qubit code corrects one error."** It corrects one *bit flip*. As a quantum code its distance is 1, and
   under depolarizing noise it is worse than no code for every $p < 3/4$ (D.5, D.7).
6. **"Logical Z is `ZZZ`" (or "is `ZII`").** Both: they differ by a stabilizer and act identically on the code space.
   The repository chose `ZII` (D.5).
7. **"Any minimum-weight table is as good as any other."** The tie-break matters; it must match the noise
   (Exercise 8.13).
8. **"Arm E independently confirms the decoder."** Arm E shares the failure rule with its prediction; the independent
   checks are arm A and the tests (D.8).
9. **"An ancilla can only report an error, not cause one."** One fault on an ancilla can become a data error, even a
   logical one (D.4). Code-capacity noise rules this out by assumption.

## I. Exercises

Solutions: [solutions/ch08_solutions.md](solutions/ch08_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**8.1** Explain to a classmate, in at most five sentences, why $\alpha|000\rangle + \beta|111\rangle$ does not violate
no-cloning and why measuring $Z_0Z_1$ does not reveal $\alpha$ or $\beta$.

**8.2** For each of `XII`, `YII`, `ZII`: give the syndrome, the correction, the residual, and say whether decoding
succeeds.

**8.3** Why is the distance of the three-qubit code 1, while its distance "against bit flips" is 3? Which of the two
numbers decides how it does under depolarizing noise?

**8.4** A friend says: "After correction both checks read +1, so we can be sure the qubit is right." Give a
counterexample and explain the mistake.

### Mathematical and computational

**8.5** Multiply out $\frac{I + Z_0Z_1}{2}\cdot\frac{I + Z_1Z_2}{2}$ (use $Z_1^2 = I$), and evaluate the result on each of
the eight basis states to show that it equals $|000\rangle\langle000| + |111\rangle\langle111|$.

**8.6** Without a computer, list (by categories, as in D.7) which of the 27 weight-2 and the 27 weight-3 Pauli errors
the decoder fails on. Confirm the counts 18 and 24.

**8.7** (a) Derive the closed form (8.9) from the counts $(0, 6, 18, 24)$. (b) Prove (8.10) and conclude that the
code is worse than a bare qubit for $0 < p < 3/4$. (c) What is $\lim_{p\to0} P_L^{\text{dep}}(p)/p$, and why does it
equal "number of failing single errors $\times$ 1/3"?

**8.8** Show that $3p(1-p)^2 + p^3 = \frac{1 - (1-2p)^3}{2}$. *Hint for a slick proof:* expand $((1-p) + p)^3$ and
$((1-p) - p)^3$ with the binomial theorem and subtract.

**8.9** In the ancilla circuit of D.4: (a) an $X$ error hits ancilla 4 just before it is measured, on an encoded state
with no data error. What syndrome is reported and what does the decoder do? (b) A $Z$ error hits ancilla 4 between
$\text{CNOT}(1\to4)$ and $\text{CNOT}(2\to4)$. Push it through the remaining CNOT: where does it end up, and is the result
a logical error?

**8.10** (a) Show that `IZI` and `ZZZ` act on the code space exactly as `ZII` does. (b) Compute `XXX` $\cdot$ `IZZ` with
its sign, and say how it acts on the code space.

### Project-related

**8.11** Run Example 8.4 yourself. Then use `three.failures` on all 64 patterns (build them with
`itertools.product(range(4), repeat=3)`) and check rule (8.5) in your own code: count $n_X$ and $n_Z$ from the letter
codes (1 = X, 2 = Y, 3 = Z).

**8.12** Open `results/phase4_logical_error.csv`. For the five arm-A rows, recompute the prediction (8.7), the rate,
the 95% Wilson interval (with `stats.wilson_interval`) and $z$. Which point is furthest from its prediction? Is that
surprising for five points?

**8.13** *The tie-break.* Suppose the table stored `YII`, `IYI`, `IIY` instead of `XII`, `IXI`, `IIX`. (a) Recount the
failing patterns by weight under depolarizing noise. (b) Compute $P_L$ under bit-flip noise for this table. (c) Explain
in two sentences why the first answer did not change and the second did.

### Substantial independent exercise

**8.14** *Your own three-qubit code, from scratch.* Using only NumPy (no `qec` imports except, if you want,
`stats.wilson_interval`), write a small program that:
(a) builds $|\psi_L\rangle$ for a random $|\psi\rangle$ with your own CNOT matrices (qubit 0 leftmost);
(b) applies sampled bit-flip errors with probability $p$ per qubit;
(c) measures $Z_0Z_1$ and $Z_1Z_2$ with projectors $(I \pm S)/2$ and the Born rule (not with the clash rule);
(d) applies the correction (8.4) and decides failure by the fidelity with the original;
(e) estimates $P_L$ at $p \in \{0.05, 0.1, 0.2\}$ with $2\times10^4$ shots each and a 95% Wilson interval.
Fix the seed and your pass rule *before* running (suggestion: each exact value (8.7) inside its 99% interval). Then
compare your three estimates with arm A of E4.1 and write three sentences on what your program checks that the
repository's fast route does not.

### Hints

- 8.1: what does the encoder do to $|0\rangle$ and to $|1\rangle$ separately? Which state is a $+1$ eigenvector of $Z_0Z_1$?
- 8.2: $XY = iZ$; the correction for `10` is `XII`.
- 8.3: which Pauli string is the lightest logical operator? Which kind of error does depolarizing noise contain that bit-flip noise does not?
- 8.5: the product has four terms; on $|b_0b_1b_2\rangle$, $Z_iZ_j$ is $(-1)^{b_i\oplus b_j}$.
- 8.6: classify by $n_X$ first, then by the parity of $n_Z$, using (8.5).
- 8.7(b): factor out $p$, then find the roots of $1 - 2p + \frac89p^2$ with the quadratic formula.
- 8.9(b): a CNOT copies Z backward from target to control (Chapter 6 §D.7).
- 8.10(b): qubit by qubit, $X\cdot I = X$, $X\cdot Z = -iY$.
- 8.13: compare the new residuals with the old ones: `YII` $= i\,$`XII`$\cdot$`ZII`, and `ZII` is a logical operator.
- 8.14: the fidelity $|\langle\phi|\chi\rangle|^2$ is `abs(np.vdot(phi, chi))**2`; with a random stored state, a logical
  error gives fidelity below 1 with probability 1.

## J. Chapter summary

**Main concepts.**
- Encoding spreads a qubit into $\alpha|000\rangle + \beta|111\rangle$ (two CNOTs); this is not copying.
- The code space is the joint $+1$ space of the checks $Z_0Z_1$, $Z_1Z_2$: dimension 2. The other three syndrome values
  label three other two-dimensional "rooms".
- Measuring the checks reveals only the room, never $\alpha, \beta$; on Pauli errors the syndrome is certain (8.3).
- Lookup decoding applies a minimum-weight error with the observed syndrome; the residual always has syndrome `00`
  and is either a stabilizer (success) or a logical operator (silent failure).
- Logical operators commute with the checks but are not stabilizers; $\bar X = $ `XXX`, $\bar Z = $ `ZII` $\sim$ `ZZZ`.
  Distance = smallest weight of a logical operator: 1 for this code (3 against bit flips only).
- Ancillas measure checks in hardware (Z-type with $|0\rangle$ and CNOTs onto the ancilla; X-type with $|+\rangle$ and
  CNOTs from the ancilla). One ancilla fault can corrupt the data, which code-capacity noise ignores.

**Important formulas.** (8.1) encoder · (8.2) code-space projector · (8.3) syndrome bit · (8.4) lookup table ·
(8.5) failure rule · (8.7) $3p^2 - 2p^3$ · (8.8) $3p - 6p^2 + 4p^3$ · (8.9) $2p - 2p^2 + \tfrac89p^3$ · (8.10) worse than
no code below $p = 3/4$.

**Key conclusions.** Against bit flips the quantum code reproduces the classical repetition code exactly. A code
helps against a noise model only if no single error from that model defeats it; the three-qubit code fails this test
for depolarizing noise, as arm E of E4.1 shows numerically.

**Connections.** Chapter 9 fixes the phase-flip weakness (Shor code) and explains why Pauli errors are enough;
Chapter 10 turns failing counts into exact rates for any code and reads all of E4.1; Chapter 11 generalises code
space, stabilizer group and logical operators; Chapters 16, 17 and 20 deal with faulty ancillas.

**Readiness checklist.**
- [ ] I can write the encoder and the code space, and explain why measuring the checks is harmless.
- [ ] I can produce the syndrome table and the decoder's action for any three-qubit Pauli error, and decide success
      with (8.5).
- [ ] I can explain what a logical operator is and why `ZII` and `ZZZ` are "the same".
- [ ] I can derive $3p^2 - 2p^3$, $3p - 6p^2 + 4p^3$ and $2p - 2p^2 + \frac89p^3$.
- [ ] I can explain the ancilla circuit and one way a fault on an ancilla hurts.
- [ ] I can say what arms A, B and E of E4.1 each test, and why arm A is the independent one.

**Next:** Chapter 9 puts a phase-flip code around three copies of this code and obtains a code that corrects every
single-qubit error.

## K. References

- QFF notes: P2 §3.5 (GHZ circuit), P3 §1.5 (no-cloning), P3 §5.1–5.3 (phase kickback). Section numbers taken from the
  QFF mapping file of this companion (checked against the HTML files in session 1).
- Repository: `src/qec/codes.py`; `tests/test_codes.py`; `docs/study/phase4.md`; `scripts/phase4_logical_error.py`;
  `logs/experiment_log.md` (entry E4.1).
- M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information*, 10th anniversary edition (Cambridge
  University Press, 2010), Chapter 10, section on the three-qubit bit-flip code. The section number (10.1.1) is
  recalled, UNVERIFIED; check it in the book.
- A. Peres, "Reversible logic and quantum computers", *Physical Review A* 32, 3266–3276 (1985). Citation verified in
  session 3 (see the bibliography). That it is an early appearance of the three-qubit repetition idea for quantum
  states is recalled and UNVERIFIED: no abstract or full text was read.
- J. Preskill, Lecture Notes for Physics 219 (Caltech), Chapter 7, "Quantum Error Correction", at
  https://www.preskill.caltech.edu/ph219/ (chapter number and title verified against the course page in session 3).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch08.py` (76 checks, all PASS on 2026-11-25; 81 since 2026-11-26, when five checks for the trace paragraph of D.1 were added before
that paragraph was written; deterministic;
output saved next to the script). The script was written before the text. Five of its first hand predictions were
wrong and were corrected only after recomputing by hand: the odd-Z probability at $p = 0.1$ (0.1745, not 0.1787); the
Y-table under bit flips (it fails on every non-identity X pattern, so $1 - (1-p)^3 = 0.271$; the draft had wrongly
assumed that double flips succeed); and three rounded $z$-scores of E4.1 (1.31, 1.36, 0.81 for arm A; largest $|z|$
1.49, not 1.53).

| Item | How checked | Result |
|---|---|---|
| (8.1) step by step; (8.2); the four rooms; $\mathcal S$ | statevector, projector matrices | PASS |
| D.2 eigenvalue $+1$ on random encoded states; single-qubit measurement collapses | statevector | PASS |
| (8.4) table and its tie-break; six failing single errors; residuals in D.3's table | library + `pauli_multiply` + simulator | PASS |
| Rule (8.5) | all 64 strings against `is_logical_error` | PASS |
| Failure rule ⇔ stabilizer group | listing the 16 zero-syndrome strings | PASS |
| Ancilla circuit (all 64 errors), reshape index, X-type check with $\lvert+\rangle$ ancilla, two ancilla faults | 5-qubit statevector | PASS |
| (8.6), equivalent logicals, $-$`YYX`, distances 1 and 3 | matrices on the code space; enumeration | PASS |
| (8.7), (8.8), (8.9), (8.10) | library at 6–8 values of $p$; sign on a grid | PASS |
| Weight-2 and weight-3 categories of D.7 | enumeration by category | PASS |
| Exercise 8.13 (Y-table) | enumeration | PASS |
| E4.1 arms A, B, E: predictions, Wilson intervals, p-values, $z$-scores, shots rule | `results/phase4_logical_error.csv` + `stats` | PASS |
| Example 8.4 output | run on 2026-11-25 | as printed |
| Derivations of (8.5), (8.9), (8.10) | by hand | DERIVED |
