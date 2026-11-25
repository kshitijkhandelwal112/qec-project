# Chapter 9. Phase Flips, the Shor Nine-Qubit Code, and Why Correcting Pauli Errors Is Enough

*Volume I, Chapter 9. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 6–8 hours.
Target levels: L1–L2 (construct the code, derive its stabilizers and logical operators, count its failing
patterns of weight 2, explain discretisation); ⭑ sections at L1. ✔ revisit §D.6 ⭑ after linear algebra.*

*Section numbering.* The syllabus outline numbers this chapter's topics 9.1–9.8; here they are D.1–D.8 in the same
order, so "Chapter 9 §9.6" in earlier chapters means section D.6 below.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Construct** the three-qubit phase-flip code from the bit-flip code by a change of basis, and explain why it
   protects against $Z$ but not $X$.
2. **Build** the Shor code by concatenation, write $|0_L\rangle$ and $|1_L\rangle$, and follow the repository's
   encoding circuit step by step.
3. **Derive** its eight stabilizer generators and its logical operators, and explain why the repository's logical X
   is `ZIIZIIZII` (made of Z's) and its logical Z is `XXXIIIIII`.
4. **Prove** that the code has distance 3, that it corrects all 27 single-qubit Pauli errors, and explain
   *degeneracy*.
5. **Explain** why correcting $X$, $Y$ and $Z$ is enough to correct *every* single-qubit error (discretisation), with
   a worked example of a small rotation.
6. **Count** the 117 failing weight-2 errors by category, derive the leading behaviour $13p^2$, and explain the exact
   break-even point $p = 0.1049$ and why it is *not* a threshold.

## B. Prerequisite check and QFF recap map

| Topic | Source | Used in |
|---|---|---|
| Everything about the three-qubit code: checks, rooms, table, residual, rule (8.5), logical operators, distance | Chapter 8 | throughout |
| $HXH = Z$, $HZH = X$; X basis $\lvert\pm\rangle$; relative phase | Chapter 5 §D.3–D.4, Chapter 6 §D.7; QFF P2 §2.4 | D.1 |
| Pauli decomposition $E = c_II + c_XX + c_YY + c_ZZ$ ⭑ | Chapter 6 §D.9 | D.6 |
| Projectors and the Born rule for Pauli measurements | Chapter 6 §D.6 | D.6 |
| Measuring X-type checks with an ancilla in $\lvert+\rangle$ | Chapter 8 §D.4 | D.3 |
| Depolarizing noise, $(p/3)^w(1-p)^{n-w}$ | Chapter 7 §D.2, §D.4 | D.7 |
| GF(2) rank and independence | Chapter 3 §D.6–D.7 | D.3 |
| Linearity of quantum operations | QFF P2 §6.1 (Supplementary) | D.6 |
| Measurement is not unitary | QFF P2 §6.8 (Supplementary) | D.6 |
| Rotations as continuous errors | QFF P2 §2.3; P1 §4 (Bloch sphere) | D.6 |

## C. Motivation and intuition

Chapter 8 ended with a clear diagnosis. The three-qubit code turns $X$ errors into something it can see and fix, but
it is blind to $Z$ errors, and under depolarizing noise six of the nine single-qubit errors defeat it. To beat an
unprotected qubit, a code must correct *every* single-qubit error.

Two observations suggest the cure.

1. **$Z$ is just $X$ in another basis.** $HZH = X$: a phase flip looks like a bit flip if you look in the
   $|\pm\rangle$ basis. So the same repetition trick, done in the $|\pm\rangle$ basis, protects against phase flips
   (D.1). Of course it then becomes blind to bit flips.
2. **Codes can be nested.** Protect each of three "block qubits" against bit flips with the three-qubit code, then
   protect the three blocks against phase flips with the phase-flip code. That uses $3 \times 3 = 9$ qubits. This is
   Peter Shor's 1995 construction, generally credited as the first quantum error-correcting code (ESTABLISHED;
   Shor 1995, citation verified) (D.2–D.4).

Then a deeper question appears. Real errors are not only $X$, $Y$, $Z$: a qubit can rotate by a small angle, decay
from $|1\rangle$ to $|0\rangle$, and so on, a continuum of possibilities. How can a code with a finite lookup table
correct infinitely many errors? The answer (D.6) is one of the central facts of the subject: **measuring the syndrome
forces the error to "choose" one of the Paulis, and correcting those is enough.** This is why the whole project, and
this whole book, can work with Pauli errors only.

## D. Formal theory

### D.1 The phase-flip code: the bit-flip code in the $|\pm\rangle$ basis

Take the three-qubit code of Chapter 8 and apply $H$ to every qubit after encoding. The encoder becomes
$\text{CNOT}(0\to1)$, $\text{CNOT}(0\to2)$, then $H\otimes H\otimes H$, and since $H|0\rangle = |+\rangle$, $H|1\rangle = |-\rangle$:

$$
|0\rangle \mapsto |{+}{+}{+}\rangle, \qquad |1\rangle \mapsto |{-}{-}{-}\rangle .
\tag{9.1}
$$

Every Pauli statement about the old code turns into a statement about the new one by the rule "conjugate by
$H^{\otimes3}$", which swaps $X \leftrightarrow Z$ on every qubit (and sends $Y \mapsto -Y$; Chapter 6 §D.7). So:

| | bit-flip code (Ch 8) | phase-flip code |
|---|---|---|
| checks | `ZZI`, `IZZ` | `XXI`, `IXX` |
| logical X | `XXX` | `ZZZ` |
| logical Z | `ZII` | `XII` |
| corrects one | $X$ | $Z$ |
| blind to | $Z$ (distance 1) | $X$ (distance 1) |

(Each pair verified: $H^{\otimes3}PH^{\otimes3}$ equals the partner.) Check the logical operators directly: $Z|+\rangle = |-\rangle$,
so `ZZZ` sends $|{+}{+}{+}\rangle \mapsto |{-}{-}{-}\rangle$, a logical X. And $X|\pm\rangle = \pm|\pm\rangle$, so `XII` gives
$+1$ on $|{+}{+}{+}\rangle$ and $-1$ on $|{-}{-}{-}\rangle$, a logical Z. A single `ZII`, on the other hand, sends
$|{+}{+}{+}\rangle$ to $|{-}{+}{+}\rangle$, which is outside the code space; the check `XXI` catches it.

Under phase-flip noise this code has $P_L = 3p^2 - 2p^3$, and under bit-flip noise $P_L = 3p - 6p^2 + 4p^3$: Chapter 8's
results with the roles exchanged. (Verified with a minimum-weight table that stores $Z$ corrections.)

> **A trap worth seeing once.** If you build this code with the repository's general class,
> `codes.StabilizerCode(name=..., stabilizers=["XXI", "IXX"], logical_x="ZZZ", logical_z="XII", encoding_circuit=[...])`,
> its table stores `YII`, `IYI`, `IIY`, not `ZII`, `IZI`, `IIZ`. The reason is the tie-break of Chapter 8 §D.3: among
> errors of the same weight and syndrome the table keeps the one listed first, and the letter codes order
> $X < Y < Z$. With that table the code fails under pure phase flips on *every* non-identity pattern,
> $P_L = 1 - (1-p)^3 = 0.271$ at $p = 0.1$ (verified). This is exactly Exercise 8.13. It does not affect the
> repository's own codes. In the bit-flip code and the Shor code, the weight-1 ties are always between an $X$ and a
> $Y$ (resolved towards $X$), or among $Z$'s *inside one block*, which are equivalent (D.5). But it is a real
> property of `StabilizerCode`: its "minimum-weight" table ignores which errors the noise actually produces.

### D.2 Concatenation: the Shor code

**Idea.** Use the phase-flip code as the *outer* code on three "block qubits", and encode each block qubit with the
bit-flip code (the *inner* code). In the outer code each block qubit must hold $|+\rangle$ or $|-\rangle$. In the inner
code, the encoded versions of these are

$$
|{+}_{\text{block}}\rangle = \tfrac{1}{\sqrt2}(|000\rangle + |111\rangle), \qquad
|{-}_{\text{block}}\rangle = \tfrac{1}{\sqrt2}(|000\rangle - |111\rangle),
$$

since $|+\rangle = (|0\rangle + |1\rangle)/\sqrt2$ encodes to $(|000\rangle + |111\rangle)/\sqrt2$. Substituting into (9.1):

$$
|0_L\rangle = \frac{(|000\rangle + |111\rangle)^{\otimes 3}}{2\sqrt2}, \qquad
|1_L\rangle = \frac{(|000\rangle - |111\rangle)^{\otimes 3}}{2\sqrt2} .
\tag{9.2}
$$

*Numbering convention for this chapter.* Qubits keep the repository's 0-based numbers 0–8 (Chapter 5 §D.7). The three
blocks are numbered **1, 2, 3** (block 1 = qubits 0–2, block 2 = qubits 3–5, block 3 = qubits 6–8), as in
`docs/study/phase4.md`. So "qubit 3" is the *first* qubit of *block 2*.

Each is a superposition of $2^3 = 8$ basis states of 9 qubits with amplitudes $\pm\frac{1}{2\sqrt2} \approx \pm0.354$
(verified). This construction, building a code out of encoded qubits of another code, is called **concatenation**.
The result is a $[[9, 1, 3]]$ code (D.3).

**The repository's encoder** (`encoding_circuit` in `codes.shor_code`; data on qubit 0, all others start in $|0\rangle$):

```
step 1  CNOT(0→3), CNOT(0→6)        a|0⟩+b|1⟩ spread to the first qubit of each block (outer code, Z basis)
step 2  H on 0, 3, 6                switch the outer code to the ± basis
step 3  CNOT(0→1), CNOT(0→2),       inner bit-flip code inside each block
        CNOT(3→4), CNOT(3→5),
        CNOT(6→7), CNOT(6→8)
```

Following $a|0\rangle + b|1\rangle$ through it (each line verified on the statevector simulator):

$$
\begin{aligned}
&\xrightarrow{\text{step 1}} a|000\,000\,000\rangle + b|100\,100\,100\rangle\\
&\xrightarrow{\text{step 2}} a\,|{+}00\rangle|{+}00\rangle|{+}00\rangle + b\,|{-}00\rangle|{-}00\rangle|{-}00\rangle\\
&\xrightarrow{\text{step 3}} a|0_L\rangle + b|1_L\rangle ,
\end{aligned}
$$

where in step 3 each block's CNOTs turn $|{\pm}00\rangle = (|000\rangle \pm |100\rangle)/\sqrt2$ into $(|000\rangle \pm |111\rangle)/\sqrt2$.
Steps 1–2 are the phase-flip encoder of D.1 acting on qubits 0, 3, 6; step 3 is three copies of Chapter 8's encoder.

### D.3 Stabilizers, logical operators and distance

**Stabilizers.** They come from both levels of the construction.

- *Inner level:* inside each block, the bit-flip code's checks $Z_0Z_1$, $Z_1Z_2$. That gives six checks:
  `ZZIIIIIII`, `IZZIIIIII`, `IIIZZIIII`, `IIIIZZIII`, `IIIIIIZZI`, `IIIIIIIZZ`.
- *Outer level:* the phase-flip code's checks "$X$ on block qubits 1 and 2" and "$X$ on block qubits 2 and 3". A
  block qubit's $X$ is the inner code's logical $\bar X = $ `XXX` on that block. So the outer checks are
  `XXXXXXIII` and `IIIXXXXXX`: six-qubit X checks that compare the *phases* of neighbouring blocks.

These are exactly the eight strings in `codes.shor_code()` (verified). They all commute: two Z checks trivially; two X
checks trivially; an X check and a Z check overlap on either 0 or 2 positions (a Z check sits inside one block, an
X check covers whole blocks), so they have an even number of clashes (verified for all pairs). They are independent:
the $8 \times 18$ binary check matrix has GF(2) rank 8 (verified with `gf2.rank`). By the counting rule anticipated in
Chapter 8 §D.1, the code space has dimension $2^{9-8} = 2$: one logical qubit, spanned by (9.2) (verified with the
projector, whose trace is 2).

**Logical operators: why logical X is made of Z's.** By construction:
- *Logical X* must swap $|0_L\rangle \leftrightarrow |1_L\rangle$, i.e. turn each block's $(|000\rangle + |111\rangle)$ into
  $(|000\rangle - |111\rangle)$. A single $Z$ on any one qubit of a block does exactly that (it puts a $-$ on $|111\rangle$).
  So $\bar X = $ `ZIIZIIZII`, one $Z$ per block. In the concatenation picture: the outer code's logical X is
  `ZZZ` on the block qubits (D.1), and a block qubit's $Z$ is the inner code's $\bar Z = $ `ZII`.
- *Logical Z* must give $+1$ on $|0_L\rangle$ and $-1$ on $|1_L\rangle$. `XXX` on one block maps $(|000\rangle + |111\rangle)$ to
  itself and $(|000\rangle - |111\rangle)$ to minus itself, so $\bar Z = $ `XXXIIIIII`. Concatenation picture: the outer
  logical Z is `XII` on the block qubits, and a block qubit's $X$ is the inner `XXX`.

So the "surprising" letters are the price of putting the phase-flip code on the outside. (Both actions verified on
the encoded states.) As always, many strings represent the same logical operator: multiplying by stabilizers gives
$\bar Z \sim$ `IIIXXXIII` $\sim$ `IIIIIIXXX` $\sim$ `XXXXXXXXX`, and $\bar X \sim$ `ZZZZZZZZZ` $\sim$ `IZIIZIIIZ`
(verified on the code space). Note the pleasing fact that $X$ on *all nine* qubits acts as logical **Z**.

**Distance 3 (DERIVED).** We show that every Pauli error of weight 1 or 2 is either detected or a stabilizer.
An error has zero syndrome only if:
- its X part has zero syndrome under the six Z checks: within each block, the X-part pattern is `000` or `111`. A
  non-zero X part therefore has weight at least 3 on its own;
- its Z part has zero syndrome under the two X checks: the three blocks have the same "phase", i.e. the number of
  Z parts in each block has the same parity in all three blocks. If all three parities are odd, each block contains at
  least one Z part, so the weight is at least 3.

So an undetected error of weight $\le 2$ has no X part and an even number of Z's in every block, and such a string is a
product of the ZZ checks: a stabilizer, which does nothing. Hence no logical operator has weight below 3, while
`ZIIZIIZII` has weight 3: **$d = 3$**. (Verified by listing all 351 non-identity Paulis of weight $\le 2$; the
repository's `stabilizer.distance` also returns 3.)

### D.4 Correcting any single-qubit Pauli error (27 of 27)

The Shor code has distance 3, so by the argument of Chapter 4 §D.4 (now with Pauli errors) a minimum-weight decoder
corrects every error of weight $\lfloor (3-1)/2 \rfloor = 1$. Concretely, the syndrome has two parts:

- **The six Z-check bits locate a bit flip within its block**, exactly as in Chapter 8: an X part on qubit 0 gives
  `10` on block 1's two checks, qubit 1 gives `11`, qubit 2 gives `01`.
- **The two X-check bits locate which block has a phase flip.** A Z part anywhere in block 1 anticommutes with
  `XXXXXXIII` only: `10`; block 2 with both: `11`; block 3 with `IIIXXXXXX` only: `01`.

A $Y$ has both parts, so it lights up both. All 27 single-qubit errors have non-zero syndromes (none is invisible), and
the lookup table corrects every one of them (verified with the library, and on the statevector simulator with a
random stored state for each of the 27). Compare: the three-qubit code failed on 6 of its 9.

### D.5 Degeneracy: different errors, same correction

The 27 single-qubit errors produce only **21** different syndromes (verified; also
`test_shor_code_is_degenerate`): 9 for the $X$'s, 9 for the $Y$'s, but only 3 for the nine $Z$'s, because $Z_0$, $Z_1$
and $Z_2$ all flip the phase of block 1 and look identical to the checks.

In a classical code that would be fatal: two errors with the same syndrome cannot both be corrected. Here it is
harmless. The table stores *one* correction for the shared syndrome; for block 1 it is $Z_2$ (`IIZIIIIII`, chosen by
the tie-break of Chapter 8 §D.3). If the error was $Z_0$, the residual is $Z_0Z_2$; if $Z_1$, it is $Z_1Z_2$. Both
are stabilizers ($Z_0Z_2 = Z_0Z_1 \cdot Z_1Z_2$), which act as $+1$ on every encoded state. So all three errors are
corrected by the same operation (verified).

**Definition.** A code is **degenerate** if some different errors that it corrects have the same syndrome, because
they differ by a stabilizer and therefore act identically on the code space. Degeneracy has no classical
counterpart. It is the reason the decoder's job is subtly different from classical decoding: the goal is not to
find *the* error, but to find a correction in the right *class* (Chapters 18–19 return to this for the surface code,
where degeneracy is everywhere).

### D.6 Why correcting $X$, $Y$, $Z$ is enough: discretisation of errors

**The worry.** A real error might be a small rotation, $U = e^{-i\theta X/2} = \cos\frac\theta2\,I - i\sin\frac\theta2\,X$,
for some small $\theta$; or an arbitrary $2\times2$ unitary; or something that is not even unitary. There are
infinitely many such errors and the lookup table has only $2^8 = 256$ entries.

**The core argument (single-qubit errors on the Shor code).** Let $E$ be *any* $2\times2$ matrix acting on qubit $k$.
By Chapter 6 §D.9, $E$ can be written as a combination of Paulis:

$$
E = c_I\,I + c_X\,X_k + c_Y\,Y_k + c_Z\,Z_k, \qquad c_P = \tfrac12\operatorname{tr}(P E) .
\tag{9.3}
$$

Apply it to an encoded state, using linearity:

$$
E|\psi_L\rangle = c_I|\psi_L\rangle + c_X\,X_k|\psi_L\rangle + c_Y\,Y_k|\psi_L\rangle + c_Z\,Z_k|\psi_L\rangle .
\tag{9.4}
$$

The four vectors on the right lie in four *different* syndrome rooms, because $I$, $X_k$, $Y_k$, $Z_k$ have four
different syndromes (D.4; verified for every $k$). Now measure the syndrome. By the Born rule for the check
projectors (Chapter 6 §D.6), the outcome is "the syndrome of $P$" with probability proportional to $|c_P|^2$, and the
state collapses onto the single term $P_k|\psi_L\rangle$. (When $E$ is unitary the probabilities are exactly $|c_P|^2$,
and they sum to 1.) After that, the error *is* the Pauli $P_k$, with a known syndrome, and the table corrects it.

> **(DERIVED, under the stated assumption of a single-qubit error; ESTABLISHED in general.)** Measuring the
> syndrome turns any single-qubit error into one of $I, X, Y, Z$ on that qubit, at random, with probabilities
> $|c_I|^2, |c_X|^2, |c_Y|^2, |c_Z|^2$; the decoder then undoes that Pauli. So a code that corrects every
> single-qubit *Pauli* error corrects every single-qubit error.

**Worked example.** $\theta = \pi/3$ on qubit 4: $c_I = \cos\frac\pi6 = \frac{\sqrt3}{2}$, $c_X = -i\sin\frac\pi6 = -\frac i2$. With
probability $\frac34$ the syndrome is `00000000` and the state collapses back to $|\psi_L\rangle$ (the rotation "did
not happen"); with probability $\frac14$ the syndrome is that of $X_4$ and the table applies $X_4$. Either way the
final state is $|\psi_L\rangle$ exactly. (Verified: the probability of the $X_4$ syndrome is 0.25, and recovery gives
fidelity 1.) The repository tests the same thing with 36 random unitaries in
`test_shor_code_corrects_an_arbitrary_single_qubit_error`, which also asserts that more than 9 distinct syndromes were
seen, i.e. that the outcomes really are random. This chapter's script repeats it for 27 random unitaries and checks
the probabilities $|c_P|^2$ against the projectors; it also corrects a non-unitary error, the "decay" operator
$\sqrt{0.3}\,|0\rangle\langle1|$, on two different qubits.

**Two remarks.**
- *Measurement is doing useful work.* Without the syndrome measurement, the state (9.4) is a superposition of
  "no error" and "an X error"; no single Pauli correction fixes it. The measurement is non-unitary (QFF P2 §6.8),
  and here its "collapse" is exactly what we want.
- *Degenerate errors are even easier.* If two terms share a syndrome, e.g. $E = (Z_0 + Z_1)/\sqrt2$, the measurement
  cannot separate them, but it does not need to: on code states $Z_1 = Z_0\cdot Z_0Z_1$ acts like $Z_0$, so
  $E|\psi_L\rangle = \sqrt2\,Z_0|\psi_L\rangle$ and the usual correction works (verified).

**⭑ The general statement (optional; revisit after linear algebra).** The argument extends from "one qubit" to any
set of errors: if every error $E_a$ in a set is a linear combination of Pauli strings that the decoder corrects, and
those Paulis either have different syndromes or differ by stabilizers, then every $E_a$, and every combination of
them, is corrected. The precise necessary and sufficient condition is the **Knill–Laflamme condition**
$\langle i_L|E_a^\dagger E_b|j_L\rangle = C_{ab}\,\delta_{ij}$ for all logical basis states $|i_L\rangle, |j_L\rangle$
(ESTABLISHED; Knill and Laflamme 1997; Nielsen and Chuang, Theorem 10.1, the theorem number is recalled and
UNVERIFIED). Informally it says: the errors must not reveal which logical state is stored, and must not blur two
logical states together. It also covers noise described by density matrices (Chapter 7 §D.5 ⭑), because a channel
is a set of Kraus operators $E_a$. You do not need this to follow the repository.

**What this does *not* say.** Discretisation is about *one* error location (or, more generally, errors the code can
correct). It does not say that real noise is Pauli noise. A small coherent rotation on *every* qubit, repeated over
many rounds, can build up differently from random Pauli noise; modelling noise as random Paulis (the "Pauli
approximation") is a simplification. The project's noise models are Pauli models by design (`docs/noise_models.md`,
"Limits of this noise description"; Chapter 7 §D.1).

### D.7 Failing patterns of weight 2: 117 of 324

Under depolarizing noise, the first errors the Shor code can fail on have weight 2. There are $\binom92\cdot3^2 = 324$ of
them. The project counted the failures by hand *before* running the enumeration (`docs/study/phase4.md`, worked
example "which two-qubit errors defeat it?"), and the enumeration agrees category by category (verified):

| where | letters | how many | fail | why |
|---|---|---|---|---|
| same block | both have an X part ($X$ or $Y$) | 36 | **36** | two flips out-vote the third qubit of the block; the decoder completes `XXX` on that block, a logical Z |
| same block | both $Z$ | 9 | 0 | $Z\,Z$ inside a block is a stabilizer: nothing happened |
| same block | one $Z$, one $X$ or $Y$ | 36 | 0 | one flip and one block phase: both fixable |
| different blocks | both $Z$ | 27 | **27** | two phase-flipped blocks look like one flip of the third block; correcting it gives $Z$ on every block, a logical X |
| different blocks | one $Z$, one $X$ or $Y$ | 108 | **54** | shared syndromes, see below |
| different blocks | both have an X part | 108 | 0 | one flip per block, each fixed; the Z parts (from $Y$'s) are also fixed jointly |
| **total** | | **324** | **117** | |

*Counts per row.* "Same block": 3 blocks $\times$ 3 position pairs = 9 position pairs; letter pairs with two X parts:
$2\times2 = 4$ (so 36), with two $Z$'s: 1 (so 9), mixed: $2\cdot2 = 4$ (so 36). "Different blocks": $36 - 9 = 27$ position
pairs; both Z: 27; mixed: $27\times4 = 108$; two X parts: $27\times4 = 108$.

*The 108 / 54 row, precisely.* These errors come in 18 groups of six that share a syndrome (verified). Example:

$$
\underbrace{Z_0X_3,\; Z_1X_3,\; Z_2X_3}_{\text{phase flip of block 1 + bit flip of qubit 3}}
\qquad\text{and}\qquad
\underbrace{Y_3Z_6,\; Y_3Z_7,\; Y_3Z_8}_{\text{bit+phase flip on qubit 3 + phase flip of block 3}} .
$$

Both triples flip the same Z check (qubit 3's bit flip) and the same X-check pattern: block 1's phase alone looks
the same as blocks 2 and 3 flipped together, and $Y_3$ supplies block 2's phase flip. Within a triple, the three
errors differ by stabilizers (degeneracy, D.5). Between the triples they differ by a logical operator. The table can
hold only one correction, here `IIIYIIIIZ`, so the triple it matches is corrected and the other triple fails. Every
group contributes 3 failures: $18 \times 3 = 54$. (All verified. Of the 54 failures, 36 contain a $Y$ and 18 an $X$; which
triple wins depends on the tie-break order, not on any physics. Both triples have weight 2, so under depolarizing noise
they are equally likely and the choice does not change $P_L$.) The project's study note describes this row as "two
different errors share each syndrome"; "two different *classes* of three errors" is the precise version.

**Leading behaviour.** Each weight-2 pattern has probability $(p/3)^2(1-p)^7 \approx p^2/9$, so for small $p$

$$
P_L \approx 117\cdot\frac{p^2}{9} = 13\,p^2 .
\tag{9.5}
$$

Quadratic, as a distance-3 code should be: one error is always corrected, two can win. Compare $13p^2$ with Chapter 8:
the three-qubit code started at $2p$.

**The exact rate.** The repository enumerates all $4^9 = 262{,}144$ Pauli strings and finds the failing counts by weight

$$
N = (0,\ 0,\ 117,\ 1437,\ 7677,\ 23949,\ 46791,\ 57519,\ 43335,\ 15783),
$$

so that, by the reasoning of Chapter 7 (7.3),

$$
P_L(p) = \sum_{w=0}^{9} N_w \left(\frac p3\right)^w (1-p)^{9-w} .
\tag{9.6}
$$

Only $N_0, N_1, N_2$ have been derived by hand (here and in the project); $N_3, \dots, N_9$ are SIMULATED in the sense of
"computed by exhaustive enumeration with the repository's decoder" (verified against `exact_logical_error_rate` at
seven values of $p$). Some values:

| $p$ | bare qubit $p$ | $13p^2$ | exact $P_L$ (9.6) |
|---|---|---|---|
| 0.001 | $1.0\times10^{-3}$ | $1.300\times10^{-5}$ | $1.296\times10^{-5}$ |
| 0.005 | $5.0\times10^{-3}$ | $3.250\times10^{-4}$ | $3.203\times10^{-4}$ |
| 0.01 | $1.0\times10^{-2}$ | $1.300\times10^{-3}$ | $1.263\times10^{-3}$ |
| 0.05 | $5.0\times10^{-2}$ | $3.25\times10^{-2}$ | $2.807\times10^{-2}$ |
| 0.1 | $1.0\times10^{-1}$ | $1.30\times10^{-1}$ | $9.676\times10^{-2}$ |
| 0.2 | $2.0\times10^{-1}$ | $5.20\times10^{-1}$ | $2.856\times10^{-1}$ |

(Verified.) The approximation is within 3% at $p = 0.01$ but 34% too high at $p = 0.1$, because the factor $(1-p)^7$ and
the higher-weight terms matter there.

**⭑ Optional: what if X and Z were decoded separately?** The project's study note remarks, derived by hand and not
implemented, that a decoder correcting bit flips and phase flips *independently* (majority vote inside each block for
the X parts, majority vote over the block phases for the Z parts) would fail on 144 weight-2 errors instead of 117.
This chapter's script implements that decoder twice, once vectorised over all $4^9$ patterns and once with explicit
Pauli corrections for weight $\le 3$, and confirms 144 (and 1464 at weight 3). The difference: the separate decoder
fails on all 27 "$Y$ on two different blocks" errors, which the joint decoder corrects, because it treats each $Y$ as
two independent faults. (It also fails on a *different* set of 54 mixed errors, all the $Z$+$Y$ ones, but that changes
nothing at this order.) Its leading term is $144/9 = 16\,p^2$, and its break-even point drops to $p = 0.0846$
(SIMULATED by enumeration; verified two ways). **This is the first appearance of the idea behind Phase 10**: a decoder
that treats $Y$ as one error rather than as an unrelated X and Z can do better under depolarizing noise.
Chapter 24 returns to it.

### D.8 Break-even $p = 0.1049$, and why it is not a threshold

**Break-even (pseudo-threshold).** The Shor code helps if $P_L(p) < p$. The equation $P_L(p) = p$ has a single root
in $(0, 0.5)$, found by bisection on the exact formula (9.6) by `codes.pseudo_threshold(shor, noise.depolarizing)`:

$$
p_{\text{break-even}} = 0.10488 \quad(\text{recorded in E4.1's JSON as } 0.104877\ldots).
\tag{9.7}
$$

(Verified, and it matches the JSON file.) The crude estimate from (9.5), $13p^2 = p \Rightarrow p = 1/13 = 0.077$, is too low
because (9.5) overestimates $P_L$ at these values of $p$. Below 0.1049 the code helps; at $p = 0.05$ it fails 1.8 times
less often than a bare qubit ($0.0281$ against $0.05$). Above, it hurts. In `figures/phase4_logical_error.png`, right
panel, this is where the green curve crosses the grey "no code" line, marked "equal at p = 0.105". For comparison,
`codes.pseudo_threshold` raises an error for the three-qubit code under depolarizing noise: it never wins (verified;
Chapter 8 (8.10)).

**Why this is not a threshold.** It is tempting to call 0.1049 "the threshold of the Shor code". The project
deliberately does not, and neither should you (`docs/study/phase4.md`, "A pseudo-threshold is not a threshold"):

1. **It compares one code with no code.** A **threshold** (Chapter 22) is a property of a *family* of codes of
   growing size: below it, making the code bigger makes $P_L$ go to zero; above it, bigger codes are worse. A single
   nine-qubit code has no "bigger" to compare with.
2. **It depends on everything.** The number belongs to this code, this decoder (with its tie-breaks), code-capacity
   noise (perfect syndrome measurement), the depolarizing convention, and the "compare with $p$" baseline. Change any
   one and the number moves; the separate X/Z decoder above already moves it to 0.0846.
3. **It is not a hardware target.** With noisy syndrome extraction (Chapter 8 §D.4's ancilla faults; circuit-level
   noise) the Shor code does much worse than these numbers.

*(ESTABLISHED, for context only.)* Concatenating the Shor code with itself again and again does produce a family with a
genuine threshold; this is the route of the original threshold theorems of the late 1990s. The project does not study
concatenated codes; its threshold investigation (Phase 9) uses the surface code. Do not compare 0.1049 with the surface
code numbers in `docs/noise_models.md` (open question A2).

**E4.1, arms C and D.** The experiment that tested this chapter's formulas: arm C samples error patterns and applies
the failure rule at seven values of $p$ from 0.005 to 0.3; arm D runs every shot through the statevector simulator at
$p = 0.05, 0.1, 0.2$ (40,000 shots each), the independent check of the decoder. Both passed the rule fixed in advance.
Two of their points are the interesting ones of the whole experiment (arm C at $p = 0.005$ was 3.2 standard errors high
and was rechecked in E4.2; arm D at $p = 0.1$ is an interval miss). Chapter 10 reads them in detail.

## E. Worked examples

### Example 9.1 (introductory): a phase flip on the Shor code, step by step

Stored state $a|0_L\rangle + b|1_L\rangle$; error $Z_4$ (a phase flip on the middle qubit of block 2).

1. *Syndrome.* $Z_4$ commutes with all six Z checks (no X part). Among the X checks, it clashes with `XXXXXXIII`
   (qubit 4 is in it) and with `IIIXXXXXX`: syndrome `000000` + `11`, "block 2's phase is wrong".
2. *Correction.* The table stores $Z_5$ (`IIIIIZIII`, the tie-break's choice within block 2).
3. *Residual.* $Z_5Z_4 = $ `IIIIZZIII`, which is one of the generators: a stabilizer. Success.
4. *What happened to the state?* $Z_4$ changed block 2 from $(|000\rangle \pm |111\rangle)$ to $(|000\rangle \mp |111\rangle)$, in
   *both* branches; $Z_5$ changed it back.

### Example 9.2 (project-related): two errors that defeat the code, and two that do not

(a) `XIXIIIIII`: two bit flips in block 1. The block's checks read `11` (qubits 0 and 2 disagree with qubit 1), which
is the syndrome of $X_1$. The decoder applies $X_1$, completing `XXX` on block 1: that is $\bar Z$. **Logical error.**

(b) `ZIIZIIIII`: phase flips in blocks 1 and 2. X checks: `XXXXXXIII` sees two Z's (even, no flip); `IIIXXXXXX` sees
one: syndrome `01`, which says "block 3". The decoder applies $Z_8$. Residual `ZIIZIIIIZ`: one Z per block, which
is $\bar X$. **Logical error.**

(c) `YIIIIIYII`: $Y$ on two different blocks. Syndrome: Z checks see bit flips on qubits 0 and 6; X checks see phase
flips on blocks 1 and 3 (`XXXXXXIII` sees block 1 only, `IIIXXXXXX` sees block 3 only), so `11`, the same as a phase
flip of block 2. The joint table explains the whole syndrome by $Y_0Y_6$ (weight 2); no other explanation has weight
$\le 2$. **Corrected.** The separate decoder of D.7 would treat the phase part on its own, apply a $Z$ to block 2, and
fail.

(d) `ZIIIZIIII`: $Z$ on blocks 1 and 2 again, but on different qubits from (b). The same reasoning applies: syndrome
`01`, correction $Z_8$, residual one Z per block. **Logical error.** The positions inside a block do not matter
(degeneracy).

### Example 9.3 (computational): the chapter's numbers from the repository

Run from the repository root with the virtual environment active (real output, 2026-11-25):

```python
from qec import codes, noise

shor = codes.shor_code()
print(shor.syndrome_of("IIIIZIIII"), shor.correction_for(shor.syndrome_of("IIIIZIIII")))
# (0, 0, 0, 0, 0, 0, 1, 1) IIIIIZIII
print(shor.count_failing_patterns_by_weight())
# [0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783]
print(round(shor.exact_logical_error_rate(noise.depolarizing(0.01)), 7))   # 0.0012627
print(round(codes.pseudo_threshold(shor, noise.depolarizing), 5))          # 0.10488
print(len({shor.syndrome_of(e) for e in ["IIIIIIIII"[:q] + l + "IIIIIIIII"[q + 1:]
                                          for q in range(9) for l in "XYZ"]}))  # 21
```

## F. Visual summary

```
 CONCATENATION                             STABILIZERS (8)                         LOGICALS
   outer: phase-flip code on 3 blocks       Z Z . | . . . | . . .   bit flips      X̄ = Z . . | Z . . | Z . .
   inner: bit-flip code in each block       . Z Z | . . . | . . .   inside each    Z̄ = X X X | . . . | . . .
                                            . . . | Z Z . | . . .   block          (X̄ made of Z's because the
   |0_L> = (|000>+|111>)^⊗3 / 2√2           . . . | . Z Z | . . .                   phase-flip code is outside)
   |1_L> = (|000>−|111>)^⊗3 / 2√2           . . . | . . . | Z Z .
                                            . . . | . . . | . Z Z                   distance 3:  [[9, 1, 3]]
                                            X X X | X X X | . . .   phases of
                                            . . . | X X X | X X X   neighbouring blocks

 DISCRETISATION                                     FAILURES (depolarizing)
   E = c_I I + c_X X + c_Y Y + c_Z Z  on qubit k      weight 1:   0 of 27
   measure syndrome → one Pauli survives,             weight 2: 117 of 324  →  P_L ≈ 13 p²
      with probability |c_P|²                         exact: Σ N_w (p/3)^w (1−p)^(9−w)
   correct that Pauli → done                          break-even P_L = p at p = 0.1049  (NOT a threshold)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Shor code definition | `codes.shor_code()` in `src/qec/codes.py` | stabilizers, `logical_x="ZIIZIIZII"`, `logical_z="XXXIIIIII"`, encoder |
| Lookup decoder, failure rule, exact rate | `codes.StabilizerCode` (Chapter 8 §D.8) | enumerates $4^9$ strings once, at construction |
| Break-even | `codes.pseudo_threshold(code, make_channel)` | bisection on $P_L(p) - p$ |
| Independence of the generators, distance | `stabilizer.check_matrix`, `stabilizer.distance` (`src/qec/stabilizer.py`, Phase 5) | Chapter 12 explains these |
| Tests | `tests/test_codes.py`: `test_shor_encoding_by_hand`, `test_shor_code_is_degenerate`, `test_shor_code_corrects_every_single_qubit_pauli_error`, `test_shor_code_corrects_an_arbitrary_single_qubit_error`, `test_failure_rule_matches_simulation_for_the_shor_code`, `test_shor_failing_patterns_by_weight`, `test_shor_exact_rate_is_the_polynomial_built_from_the_counts`, `test_shor_code_helps_only_below_its_pseudo_threshold`, `test_every_shot_through_the_simulator_for_the_shor_code` | |
| Hand count of the 117 | `docs/study/phase4.md` | written before the enumeration ran |
| Experiment | `scripts/phase4_logical_error.py` arms C and D; `results/phase4_logical_error.csv`; `results/phase4_recheck_shor_p0005.csv` (E4.2) | Chapter 10 |

**Annotated `pseudo_threshold`:**

```python
def pseudo_threshold(code, make_channel, low=1e-6, high=0.5):
    def gain(p):
        return code.exact_logical_error_rate(make_channel(p)) - p    # P_L(p) - p: negative = the code helps
    if gain(low) >= 0 or gain(high) <= 0:                            # no sign change: no crossing in [low, high]
        raise ValueError(...)
    for _ in range(60):                                              # 60 halvings: interval width 0.5 / 2^60
        middle = (low + high) / 2
        if gain(middle) < 0:
            low = middle                                             # still helping: the crossing is to the right
        else:
            high = middle
    return (low + high) / 2
```

Algorithmic purpose: bisection needs only a sign change, and the exact formula (9.6) is cheap to evaluate, so the
result is exact to floating-point precision. No sampling, so no statistical error. Scientific purpose: the number is
DERIVED from the model, which is why the project can quote it to four digits while being careful about what it means.

## H. Common misconceptions

1. **"The Shor code's logical X is X on all nine qubits."** In the repository's convention $X^{\otimes9}$ acts as logical
   **Z**, and logical X is `ZIIZIIZII` (D.3). Which letters appear depends on which code is outside.
2. **"Different errors with the same syndrome means the code cannot correct them."** True classically; false for a
   degenerate quantum code when the errors differ by a stabilizer (D.5).
3. **"Real errors are rotations, so a Pauli code cannot fix them."** Measuring the syndrome discretises a single-qubit
   error into a Pauli, which is then fixed (D.6). (What it does not do is make many-qubit coherent noise
   equivalent to Pauli noise.)
4. **"The syndrome measurement is a necessary evil."** It is the very thing that turns a continuous error into a
   correctable discrete one.
5. **"Distance 3 means the code corrects all errors of weight 2 that it can detect."** It corrects all of weight 1;
   117 of the 324 weight-2 errors defeat it (D.7).
6. **"0.1049 is the Shor code's threshold."** It is a break-even point (pseudo-threshold) for one code, one decoder,
   code-capacity noise; a threshold is a property of a growing family (D.8).
7. **"A minimum-weight table is automatically right for the noise."** Ties are broken by listing order, which can be
   disastrous for a biased noise model (D.1 trap; Exercise 8.13).
8. **"Decoding X and Z parts separately loses nothing."** Under depolarizing noise it loses: 144 against 117 weight-2
   failures, because a $Y$ is one fault, not two (D.7 ⭑).

## I. Exercises

Solutions: [solutions/ch09_solutions.md](solutions/ch09_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**9.1** Explain in your own words why the phase-flip code is "the bit-flip code in another basis", and why it must be
blind to bit flips.

**9.2** Why is the Shor code's logical X made of $Z$'s? Answer in two or three sentences, using the words "outer" and
"inner".

**9.3** What is degeneracy? Give an example from the Shor code and explain why it does not cause a logical error.

**9.4** Your friend says: "The Shor code has a threshold of about 10%." Write a two-sentence correction.

### Mathematical and computational

**9.5** (a) Compute $H^{\otimes3}|000\rangle$ and $H^{\otimes3}|111\rangle$ and confirm (9.1). (b) Using $HZH = X$, show that the
checks of the phase-flip code are `XXI` and `IXX`.

**9.6** Starting from $|1\rangle$ on qubit 0, follow the three steps of the repository's encoder and obtain $|1_L\rangle$ of (9.2).

**9.7** (a) Show by counting clashes that every X check of the Shor code commutes with every Z check. (b) Explain why
`XXXXXXIII` is not a product of the other seven generators. (One sentence is enough.)

**9.8** A rotation $U = e^{-i\theta Z/2}$ hits qubit 7 of an encoded state. (a) Write $U$ in the form (9.3). (b) Which two
syndromes can be observed, with which probabilities? (c) For $\theta = 0.2$, compute both probabilities.

**9.9** Derive, without a computer, the "same block, both with an X part: 36 of 36 fail" and "different blocks, both
$Z$: 27 of 27 fail" rows of the table in D.7, including the residual in each case.

**9.10** (a) Compute $13p^2/P_L(p)$ at $p = 0.05$ and $0.1$ using the table in D.7. (b) Explain why the crude break-even
$1/13$ is lower than the exact 0.1049.

**9.11** ⭑ For the separate X/Z decoder of D.7: (a) show by hand that it fails on `YIIIIIYII`; (b) explain why it fails on
exactly $144 = 117 + 27$ weight-2 errors; (c) what is its leading term?

### Project-related

**9.12** Run Example 9.3. Then explain, in terms of D.5, why `shor.correction_for(shor.syndrome_of("ZIIIIIIII"))`
returns `IIZIIIIII` and why that is not a bug.

**9.13** Build the phase-flip code with `codes.StabilizerCode` as in the D.1 box (the encoder can be
`[(sv.CNOT, [0, 1]), (sv.CNOT, [0, 2]), (sv.H, 0), (sv.H, 1), (sv.H, 2)]`). (a) Print its table and
`exact_logical_error_rate(noise.phase_flip(0.1))`. (b) Explain the result. (c) Without editing `src/`, describe in a
paragraph how `StabilizerCode` could be given a table that depends on the noise model, and what test you would write
first.

**9.14** Read `test_shor_code_corrects_an_arbitrary_single_qubit_error` in `tests/test_codes.py`. What does each of its
three assertions check, and why is `len(seen_syndromes) > 9` there?

### Substantial independent exercise

**9.15** *The separate decoder, yourself.* Write your own decoder for the Shor code that corrects the X part by majority
vote inside each block and the Z part by majority vote over the three block phases. Using exhaustive enumeration of
all $4^9$ Pauli strings (your own enumeration; you may use `noise.has_x`, `noise.has_z` and the library's logical
operators), compute: (a) the failing counts by weight; (b) the exact $P_L$ under depolarizing noise at
$p \in \{0.01, 0.05, 0.1\}$; (c) the break-even point by bisection. Compare all three with the library's joint decoder in
a table, and write a paragraph on what the comparison suggests about Phase 10. Decide in advance how you will test
your decoder before trusting its numbers.

### Hints

- 9.1: what does $H$ do to the eigenstates of $Z$? Which errors anticommute with `XXI`?
- 9.2: the outer code's logical X is `ZZZ` on the block qubits; how is a block qubit's $Z$ implemented?
- 9.5(b): conjugate `ZZI` by $H^{\otimes3}$ qubit by qubit.
- 9.7(b): it is the only generator with an X on qubits 0–2.
- 9.8: $e^{-i\theta Z/2} = \cos\frac\theta2 I - i\sin\frac\theta2 Z$.
- 9.9: use the block structure: the X part is decoded per block, the Z part per block phase.
- 9.11(a): what does the separate decoder do with the Z parts of $Y_0$ and $Y_6$?
- 9.13(b): look at the tie-break in Chapter 8 §D.3.
- 9.15: test your decoder first on all 27 single errors (none may fail) and on the 324 weight-2 errors (144 must fail).

## J. Chapter summary

**Main concepts.**
- The phase-flip code is the bit-flip code conjugated by $H$; it corrects $Z$ and is blind to $X$.
- Concatenating them gives the Shor $[[9, 1, 3]]$ code: six ZZ checks inside blocks, two six-qubit X checks between
  blocks; logical X `ZIIZIIZII`, logical Z `XXXIIIIII`.
- Distance 3; all 27 single-qubit Paulis are corrected; the code is degenerate (21 syndromes for 27 errors).
- Measuring the syndrome discretises any single-qubit error into a Pauli: correcting $X$, $Y$, $Z$ is enough.
- 117 of 324 weight-2 errors fail; $P_L \approx 13p^2$; exact rate from failing counts; break-even 0.1049, which is not a
  threshold.
- Decoding X and Z separately would give 144 failures and $16p^2$: treating $Y$ as one error matters.

**Important formulas.** (9.1) phase-flip encoding · (9.2) Shor states · (9.3)–(9.4) Pauli decomposition of an error ·
(9.5) $13p^2$ · (9.6) exact $P_L$ · (9.7) break-even.

**Key conclusions.** The Shor code achieves what the three-qubit code could not: it beats an unprotected qubit under
depolarizing noise, for $p < 0.1049$, under code-capacity assumptions.

**Connections.** Chapter 10 tests (9.6) against simulation (E4.1 arms C, D; E4.2). Chapter 11 generalises stabilizers
and logical operators; Chapter 13 builds the Steane $[[7, 1, 3]]$ code (distance 3 with seven qubits); Chapters 18–19
meet degeneracy again in surface-code decoding; Chapter 22 defines thresholds properly; Chapter 24 studies decoders that
exploit $Y$ (Phase 10).

**Readiness checklist.**
- [ ] I can write $|0_L\rangle$, $|1_L\rangle$, the eight stabilizers and the two logical operators, and explain each.
- [ ] I can explain why the distance is 3.
- [ ] I can explain degeneracy with an example.
- [ ] I can explain discretisation with the rotation example.
- [ ] I can derive at least three rows of the 117 table and the $13p^2$ approximation.
- [ ] I can say what 0.1049 is and what it is not.

**Next:** Chapter 10 turns failing counts into a general recipe for exact logical error rates, and reads experiment
E4.1 line by line.

## K. References

- P. W. Shor, "Scheme for reducing decoherence in quantum computer memory", *Physical Review A* 52, R2493–R2496 (1995).
  The original nine-qubit code. Citation verified in session 3 ([bibliography](../05_reference_material/bibliography.md)).
- E. Knill and R. Laflamme, "Theory of quantum error-correcting codes", *Physical Review A* 55, 900 (1997);
  preprint arXiv:quant-ph/9604034. The general condition of D.6 ⭑. The PRA record was verified in session 3. The
  arXiv page's journal-reference field names a different journal and year; see the bibliography and open
  question A11.
- M. A. Nielsen and I. L. Chuang (2010), Chapter 10: §10.2 (the Shor code), §10.3 (theory of QEC, the
  Knill–Laflamme conditions, discretisation). Section and theorem numbers recalled, UNVERIFIED.
- D. Gottesman, *Stabilizer Codes and Quantum Error Correction*, PhD thesis, Caltech (1997), arXiv:quant-ph/9705052
  (identifier verified in session 3): stabilizer description of the Shor code and degeneracy.
- QFF notes: P2 §2.4 ($HZH = X$), §6.1 (linearity), §6.8 (measurement is not unitary); P1 §4 (Bloch sphere).
- Repository: `src/qec/codes.py`, `tests/test_codes.py`, `docs/study/phase4.md`, `logs/experiment_log.md` (E4.1, E4.2).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch09.py` (87 checks, all PASS on 2026-11-25; deterministic;
output saved next to the script). The script was written before the text. Its first run had 8 failures, each
resolved by recomputing by hand before changing anything:

- Two were **findings**, not slips. (1) A phase-flip code built with `StabilizerCode` gets a Y-table because of the
  tie-break order (now the "trap" box in D.1). (2) The 108 mixed different-block errors share syndromes in *groups of
  six* (two stabilizer-equivalent triples), not in pairs; the failures split 36 ($Y$) / 18 ($X$). This refines the
  wording, not the count, of `docs/study/phase4.md`.
- Six were wrong hand predictions: the tie-break choice for a block's $Z$ (it is the block's *last* qubit, not the
  first); $P_L(0.001) = 1.2962\times10^{-5}$ (the guess was $1.2960\times10^{-5}$); the set (not the count) of the
  separate decoder's failures; and its break-even, 0.0846 (the guess was 0.0915). A later check, added for Exercise 9.15,
  also corrected three guessed values of the separate decoder's $P_L$ (e.g. $1.5433\times10^{-3}$ at $p = 0.01$, not
  $1.550\times10^{-3}$; re-derived by hand from the first three terms of the sum). The value 0.0846 was then checked for
  consistency by hand: the ratio of exact to crude break-even is $0.0846/0.0625 = 1.35$, as for the joint decoder
  ($0.1049/0.0769 = 1.36$).

| Item | How checked | Result |
|---|---|---|
| Phase-flip code: (9.1), $H$-conjugation table, both tables, three rates | statevector; companion-built `StabilizerCode`; own Z-table | PASS |
| (9.2), encoder step by step, amplitudes | statevector | PASS |
| Eight generators; commutation; rank 8; code space dimension 2 and projector | `pauli`, `gf2.rank`, $512\times512$ projectors | PASS |
| Logical operators and their equivalents | matrices on the code space | PASS |
| Distance 3 | all 351 Paulis of weight $\le 2$; `stabilizer.distance` | PASS |
| 27/27 corrected; 21 syndromes; syndrome structure; degeneracy and tie-break | library + statevector | PASS |
| Discretisation: (9.3), probabilities $\lvert c_P\rvert^2$, recovery (27 random unitaries); $\theta = \pi/3$ example; non-unitary error; $(Z_0+Z_1)/\sqrt2$ | 9-qubit statevector and projectors | PASS |
| $N_w$; category table; groups of six; 36/18 split | enumeration | PASS |
| (9.5), (9.6), table of values | formula vs library | PASS |
| Separate decoder: 144, 1464, break-even 0.0846 | two independent implementations | PASS |
| (9.7) and E4.1 JSON; three-qubit code never breaks even | `pseudo_threshold` | PASS |
| Example 9.3 output | run on 2026-11-25 | as printed |
| Distance-3 proof, discretisation argument | by hand | DERIVED |
