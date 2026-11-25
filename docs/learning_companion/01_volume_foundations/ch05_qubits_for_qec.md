# Chapter 5. Qubits for Error Correction: States, Measurement and Many-Qubit Notation

*Volume I, Chapter 5. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 4–6 hours
(less if QFF Part 1 is fresh). Target levels: L1, L2. ✔ revisit after linear algebra.*

---

## A. Learning objectives

After this chapter you should be able to:

1. **Write** single- and multi-qubit states as vectors of amplitudes, and compute measurement probabilities
   with the Born rule.
2. **Explain** the difference between global and relative phase, and why a phase flip changes $|+\rangle$
   into $|-\rangle$.
3. **Compute** tensor products and decide whether a two- or three-qubit state is a product or entangled.
4. **Translate** between the repository's qubit ordering, Qiskit's, and Stim's.
5. **Compute** the effect of measuring one qubit of a multi-qubit state, and explain why measuring the data
   qubits of $\alpha|000\rangle + \beta|111\rangle$ destroys the encoded information.
6. **Prove** the no-cloning theorem by linearity, and explain why the CNOT "copies" $|0\rangle$ and
   $|1\rangle$ but not $|+\rangle$.

## B. Prerequisite check and QFF recap map

This chapter is mostly a **recap** of QFF Part 1 with the emphasis QEC needs. Read these QFF sections first
(Track B of the roadmap); then the corresponding sections here will be quick.

| Topic | QFF first | Here |
|---|---|---|
| Complex numbers, phase $e^{i\theta}$ | P1 §2.1 | D.1 (2 lines) |
| Kets, bases, X basis | P1 §2.2 | D.1, D.3 |
| Inner products, Born rule | P1 §2.3–2.4, §2.7 | D.2 |
| Gates as matrices; measurement cannot be undone | P1 §3.1–3.3 | D.2 |
| Global vs relative phase | P1 §3.4 (subsection "Relative phase is physical; global phase is invisible") | D.4 |
| Tensor products, Bell state, measuring one qubit | P1 §5.1–5.4 | D.5–D.6, D.8 |
| Qiskit bit order | P2 §1.5 | **D.7 (new material)** |
| No-cloning | P3 §1.5 | D.9 |

From earlier chapters you need only Chapter 1's probability.

## C. Motivation and intuition

Chapters 1–4 protected *bits*. A qubit carries more than a bit: two complex amplitudes. Error correction must
protect those amplitudes without ever learning them, because learning them (measuring) would destroy them.
To see exactly what can and cannot be done, we need four precise facts:

1. what a multi-qubit state is (so we can write down encoded states),
2. what measuring one qubit does to the others (so we see what *not* to do),
3. what "phase" is (because qubits suffer a second kind of error, the phase flip, with no classical
   counterpart),
4. why copying is impossible (so we understand why the repetition code must be reinvented).

And one practical fact: how the repository, Qiskit and Stim number qubits, because every bug-hunt in this
project starts with "which qubit is which?".

## D. Formal theory

### D.1 One qubit (recap)

A qubit's state is a column vector of two complex numbers, the **amplitudes**:

$$
|\psi\rangle = \alpha|0\rangle + \beta|1\rangle = \begin{pmatrix}\alpha\\\beta\end{pmatrix},
\qquad |\alpha|^2 + |\beta|^2 = 1. \tag{5.1}
$$

$|0\rangle = (1, 0)^T$ and $|1\rangle = (0, 1)^T$ form the **computational basis** (Z basis). A complex number
$z = a + ib$ has modulus $|z| = \sqrt{a^2+b^2}$; a number of modulus 1 can be written $e^{i\theta}$ (QFF P1
§2.1).

### D.2 Measurement and the Born rule (recap)

Measuring $|\psi\rangle$ in the Z basis gives 0 with probability $|\alpha|^2$ and 1 with probability $|\beta|^2$
(**Born rule**, ESTABLISHED; QFF P1 §2.7), and afterwards the qubit **is** $|0\rangle$ or $|1\rangle$
respectively. Measuring again gives the same answer. The amplitudes are gone: from one outcome you cannot
reconstruct $\alpha$ and $\beta$, and the change cannot be undone (QFF P1 §3.3). Gates, in contrast, are
unitary matrices and can always be undone by applying their inverse.

For error correction this is the central constraint: **reading the data destroys it.**

### D.3 The X basis

$$
|+\rangle = \tfrac{1}{\sqrt2}(|0\rangle + |1\rangle), \qquad |-\rangle = \tfrac{1}{\sqrt2}(|0\rangle - |1\rangle). \tag{5.2}
$$

They are orthogonal ($\langle +|-\rangle = \frac12(1 - 1) = 0$) and form another basis. The Hadamard gate
$H = \frac{1}{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix}$ maps $|0\rangle \mapsto |+\rangle$ and
$|1\rangle \mapsto |-\rangle$ (and back, since $H^2 = I$). To **measure in the X basis**, apply $H$ and then
measure in the Z basis: outcome 0 means "$+$", outcome 1 means "$-$" (QFF P2 §1.6, "Measuring X and Y").
The repository's X-basis surface-code experiments (Phase 9, "X basis") store the logical $|+\rangle$ and read
out this way.

### D.4 Global phase and relative phase

**Global phase.** $|\psi\rangle$ and $e^{i\theta}|\psi\rangle$ give identical probabilities for *every*
measurement (each amplitude is multiplied by a number of modulus 1). They are the **same physical state**.
Example: $-|1\rangle$ and $|1\rangle$. The repository's `statevector.equal_up_to_global_phase` compares states
this way.

**Relative phase.** Inside a superposition, the phase *between* components is physical. $|+\rangle$ and
$|-\rangle$ differ only by the sign of the $|1\rangle$ component, yet they are orthogonal: measured in the X
basis they give opposite results with certainty.

**Why QEC cares.** The **phase flip** $Z = \begin{pmatrix}1&0\\0&-1\end{pmatrix}$ multiplies the $|1\rangle$
component by $-1$:

$$
Z(\alpha|0\rangle + \beta|1\rangle) = \alpha|0\rangle - \beta|1\rangle, \qquad Z|+\rangle = |-\rangle .
$$

A Z-basis measurement cannot see it (probabilities $|\alpha|^2$, $|\beta|^2$ are unchanged), but it changes the
state completely. A classical bit has no such error. A quantum code must catch both bit flips ($X$) and phase
flips ($Z$); Chapter 9 shows how.

### D.5 Many qubits: tensor products

Two qubits have four basis states $|00\rangle, |01\rangle, |10\rangle, |11\rangle$, so a general two-qubit state has
four amplitudes; $n$ qubits have $2^n$ (QFF P1 §5.2). If qubit A is in $\alpha|0\rangle+\beta|1\rangle$ and B
independently in $\gamma|0\rangle+\delta|1\rangle$, the joint state is the **tensor product**

$$
(\alpha|0\rangle+\beta|1\rangle)\otimes(\gamma|0\rangle+\delta|1\rangle) =
\alpha\gamma|00\rangle + \alpha\delta|01\rangle + \beta\gamma|10\rangle + \beta\delta|11\rangle. \tag{5.3}
$$

In column form, each entry of the first vector multiplies the whole second vector. For operators the same rule
gives $A\otimes B$ (the Kronecker product, `np.kron`): apply $A$ to the first qubit and $B$ to the second.

Why $2^n$ matters for this project: a statevector simulator stores $2^n$ complex numbers, which is fine for the
9-qubit Shor code (512) but impossible for the 241-qubit distance-11 surface code. That is why Phases 6–10 use
a *stabilizer* simulator (Stim; Chapter 14).

### D.6 Entanglement, and why the encoded state is not three copies

A multi-qubit state that can be written as a tensor product of single-qubit states is a **product state**;
otherwise it is **entangled** (QFF P1 §5.3; P3 §1.1 gives the test $ad = bc$ for two qubits).

The three-qubit code (Chapter 8) stores $\alpha|0\rangle + \beta|1\rangle$ as

$$
\alpha|000\rangle + \beta|111\rangle. \tag{5.4}
$$

Compare with three copies:

$$
(\alpha|0\rangle+\beta|1\rangle)^{\otimes3} = \alpha^3|000\rangle + \alpha^2\beta\,(|001\rangle+|010\rangle+|100\rangle) + \alpha\beta^2\,(|011\rangle+|101\rangle+|110\rangle) + \beta^3|111\rangle .
$$

Count the non-zero amplitudes, case by case:

- **Both $\alpha \ne 0$ and $\beta \ne 0$.** Every coefficient $\alpha^3, \alpha^2\beta, \alpha\beta^2, \beta^3$ is a
  product of non-zero numbers, so it is non-zero. The copies have **all eight** basis amplitudes non-zero, while
  the encoded state (5.4) has only two. The two states are different.
- **$\beta = 0$** (so $|\alpha| = 1$). Only the $|000\rangle$ term survives in both: the copies are
  $\alpha^3|000\rangle$ and the encoded state is $\alpha|000\rangle$. These differ only by the global phase
  $\alpha^2$ (§D.4), so they are the same physical state. The case $\alpha = 0$ is the same with $|111\rangle$.

So "three copies have eight non-zero amplitudes" is true **only when both $\alpha$ and $\beta$ are non-zero**,
and in that case the encoded state is not three copies. (With $\alpha = 0.6$, $\beta = 0.8$: the copies have
amplitudes 0.216, 0.288 (×3), 0.384 (×3), 0.512; the encoded state has 0.6 and 0.8 only. Verified.) The encoded
state (5.4) is entangled when $\alpha\beta \ne 0$: it is a GHZ-type state (QFF P2 §3.5).

### D.7 Qubit ordering: three conventions

When a state is stored as a list of $2^n$ amplitudes, someone must decide which qubit corresponds to which bit
of the list index. There are two common choices, and the tools in this project use both.

| Tool | Convention | $\lvert q_0 q_1\rangle$ with $q_0 = 1$, $q_1 = 0$ is stored at index | Result string for "qubit 0 measured 1, qubit 1 measured 0" |
|---|---|---|---|
| **This repository** (`src/qec/statevector.py`) | Qubit 0 is the **leftmost** (most significant) bit: index $= 4q_0 + 2q_1 + q_2$ for 3 qubits | **2** (binary `10`) | Arrays have one column per qubit, column 0 = qubit 0 |
| **Qiskit** (QFF P2 §1.5) | Qubit 0 is the **rightmost** (least significant) bit; kets printed as $\lvert q_1 q_0\rangle$ | **1** (binary `01`) | Bit string `"01"` (read right to left) |
| **Stim** | `state_vector()` default: qubit 0 least significant (like Qiskit); `state_vector(endian="big")` matches the repository. Measurement records list results **in the order measured** | **1** by default, **2** with `endian="big"` | Record `[1, 0]` for `M 0 1` |

(Repository and Stim rows verified by running both on 2026-11-25, `verification/verify_ch05.py`; the Qiskit row
is from QFF P2 §1.5 and was not run here.)

The repository's docstring states the rule:

```python
# QUBIT ORDER (used everywhere in this project): qubit 0 is the LEFTMOST bit.
#     |q0 q1 q2>  ->  index 4*q0 + 2*q1 + q2          so |10> is index 2.
# This matches how kets are written in textbooks and how np.kron combines
# matrices: np.kron(A, B) puts A on qubit 0 and B on qubit 1.
```

and the project-state file warns: "Qiskit and Stim's default are the other way round; use
`state_vector(endian="big")` with Stim." Pauli labels like `"XIZ"` follow the repository's convention: letter
$q$ acts on qubit $q$, so `"XIZ"` is $X$ on qubit 0 and $Z$ on qubit 2.

**Practical rule:** whenever you move a state or a bit string between tools, write down a one-qubit test (apply
$X$ to qubit 0 and look where the 1 appears) before trusting anything.

### D.8 Measuring one qubit of many

To measure qubit $q$ of an $n$-qubit state in the Z basis:

1. $P(\text{outcome } b)$ = sum of $|\text{amplitude}|^2$ over all basis states whose bit $q$ equals $b$.
2. After outcome $b$: delete (set to zero) all amplitudes whose bit $q$ is not $b$, and divide the rest by
   $\sqrt{P(b)}$ so the state is normalised again.

This is exactly `statevector.project` (read its code in §G).

**Example: measuring a data qubit of the encoded state.** In $0.6|000\rangle + 0.8|111\rangle$, qubit 0 is 1
only in $|111\rangle$, so $P(1) = 0.64$ and $P(0) = 0.36$. After outcome 0 the state is $|000\rangle$; after outcome 1,
$|111\rangle$. Either way the superposition, and with it the information $(\alpha,\beta) = (0.6, 0.8)$, is destroyed.
**One careless measurement of one data qubit erases the logical qubit.** That is why Chapter 8 measures only
*parities* such as "do qubits 0 and 1 agree?", which have the same answer for $|000\rangle$ and $|111\rangle$.

### D.9 No-cloning

**Theorem (no-cloning; ESTABLISHED, QFF P3 §1.5).** There is no unitary $U$ and fixed "blank" state $|0\rangle$
such that $U(|\psi\rangle\otimes|0\rangle) = |\psi\rangle\otimes|\psi\rangle$ for every single-qubit state $|\psi\rangle$.

*Proof by linearity.* Suppose such a $U$ existed. Then $U|0\rangle|0\rangle = |0\rangle|0\rangle$ and
$U|1\rangle|0\rangle = |1\rangle|1\rangle$. Unitary maps are linear (QFF P2 §6.1), so for
$|\psi\rangle = \alpha|0\rangle + \beta|1\rangle$:

$$
U(|\psi\rangle|0\rangle) = \alpha\,U|00\rangle + \beta\,U|10\rangle = \alpha|00\rangle + \beta|11\rangle .
$$

But cloning requires
$|\psi\rangle|\psi\rangle = \alpha^2|00\rangle + \alpha\beta|01\rangle + \alpha\beta|10\rangle + \beta^2|11\rangle$.
These agree only if $\alpha\beta = 0$, i.e. $|\psi\rangle$ is $|0\rangle$ or $|1\rangle$ (up to phase). So no $U$ clones
every state. ∎

The CNOT is exactly such a "$|0\rangle,|1\rangle$-copier": CNOT$|0\rangle|0\rangle = |00\rangle$, CNOT$|1\rangle|0\rangle = |11\rangle$,
and on $|+\rangle|0\rangle$ it produces the Bell state $(|00\rangle+|11\rangle)/\sqrt2$, not $|+\rangle|+\rangle$ (verified). This
is not a failure for QEC; it is the tool. Two CNOTs turn $(\alpha|0\rangle+\beta|1\rangle)|00\rangle$ into
$\alpha|000\rangle+\beta|111\rangle$: **redundancy through entanglement, which no-cloning permits**.

### D.10 ⭑ A second proof via inner products

Unitaries preserve inner products. If $U$ cloned two states $|\psi\rangle$, $|\phi\rangle$, then
$\langle\phi|\psi\rangle = \langle\phi|\psi\rangle\langle 0|0\rangle = (\langle\phi|\langle\phi|)(|\psi\rangle|\psi\rangle) = \langle\phi|\psi\rangle^2$,
so $\langle\phi|\psi\rangle$ is 0 or 1: a cloner can only copy states that are identical or orthogonal. (Uses the rule
$(\langle a|\langle b|)(|c\rangle|d\rangle) = \langle a|c\rangle\langle b|d\rangle$, which your linear algebra course will justify.)

## E. Worked examples

### Example 5.1 (introductory): probabilities and phase

$|\psi\rangle = \frac{1}{\sqrt3}|0\rangle + \sqrt{\frac{2}{3}}\,e^{i\pi/4}|1\rangle$.

- Z basis: $P(0) = 1/3$, $P(1) = 2/3$ (the phase $e^{i\pi/4}$ has modulus 1).
- After a phase flip $Z$: $\frac{1}{\sqrt3}|0\rangle - \sqrt{\frac23}e^{i\pi/4}|1\rangle$; Z-basis probabilities
  unchanged, but the state is different (its overlap with the original is
  $\frac13 - \frac23 = -\frac13$, not of modulus 1).
- Multiply the whole state by $-1$: same physical state (global phase).

### Example 5.2 (project-related): one state, three spellings

The state with qubit 0 in $|1\rangle$ and qubit 1 in $|0\rangle$:

- In this book and in the repository: $|10\rangle$, index 2, `basis_state("10")`.
- In Qiskit: printed $|01\rangle$, index 1, count key `"01"`.
- In Stim: `t.x(0)` then `t.state_vector()` has its 1 at index 1; `t.state_vector(endian="big")` at index 2.

Same physical state each time.

### Example 5.3 (project-related): what measurement does to an encoded qubit

Using the repository (output verified):

```python
import numpy as np
from qec import statevector as sv

a, b = 0.6, 0.8
encoded = sv.apply_circuit(np.kron([a, b], sv.zero_state(2)),          # (a|0> + b|1>)|00>
                           [(sv.CNOT, [0, 1]), (sv.CNOT, [0, 2])])     # -> a|000> + b|111>
print(sv.probability_of_one(encoded, 0))                               # 0.64
p, after = sv.project(encoded, 0, 0)                                   # outcome 0
print(p, np.nonzero(np.abs(after) > 1e-12)[0])                         # 0.36 [0]  -> the state is |000>
```

The amplitudes 0.6 and 0.8 cannot be recovered from `after`.

## F. Visual summary

```
 one qubit           α|0⟩ + β|1⟩                    2 amplitudes
 three copies        (α|0⟩+β|1⟩)⊗3                  8 non-zero amplitudes*  ← forbidden (no-cloning)
 encoded (Ch 8)      α|000⟩ + β|111⟩                2 non-zero amplitudes*  ← allowed (two CNOTs)

 * when both α and β are non-zero (see §D.6)

 measure qubit 0 of the encoded state:
     prob |α|² → |000⟩      prob |β|² → |111⟩       information about α, β destroyed
 measure "do qubits 0 and 1 agree?" (Ch 8):
     answer "yes" for both |000⟩ and |111⟩           information preserved
```

## G. Connection to the repository

| Concept | `src/qec/statevector.py` | Notes |
|---|---|---|
| Basis states | `basis_state(bits)`, `zero_state(n)` | Qubit 0 leftmost |
| Tensor products | `kron(*operators)` | First argument acts on qubit 0 |
| Gates | constants `I2, X, Y, Z, H, S, T, CNOT` (read-only arrays); `apply_gate(state, gate, targets)`, `apply_circuit(state, circuit)` | CNOT: first target = control |
| Born rule | `probabilities(state)`, `probability_of_one(state, qubit)` | |
| Measurement | `project(state, qubit, outcome)`, `measure(state, qubit, rng)` | Implements §D.8 |
| Global phase | `equal_up_to_global_phase(a, b)` | |
| Sampling all qubits | `sample_bitstrings(state, shots, rng)` | Column $q$ = qubit $q$ |
| Tests | `tests/test_statevector.py`, `tests/test_gates.py` (e.g. $H^2 = I$, Bell state, norm preservation) | Phase 2 exit criteria |
| Cross-check with Qiskit | `tests/test_qiskit_crosscheck.py` (optional) | Handles the ordering difference |

Annotated `project` (§D.8 in code):

```python
psi = state.reshape((2,) * n).copy()      # one axis per qubit; axis 0 = qubit 0
discard = [slice(None)] * n
discard[qubit] = 1 - outcome              # the half of the amplitudes that disagree with the outcome
psi[tuple(discard)] = 0                   # delete them
probability = float(np.sum(np.abs(psi) ** 2))
return probability, psi.reshape(-1) / np.sqrt(probability)   # renormalise
```

## H. Common misconceptions

1. **"$\alpha$ and $\beta$ are probabilities."** Their squared moduli are (QFF P1 "Small corrections").
2. **"A Z-basis measurement would notice a phase flip."** It cannot; only measurements sensitive to relative phase
   (e.g. X basis) can.
3. **"$\alpha|000\rangle+\beta|111\rangle$ is three copies of the qubit."** It is one entangled state; three copies
   would be $(\alpha|0\rangle+\beta|1\rangle)^{\otimes3}$.
4. **"The CNOT copies qubits."** It copies basis states only, which is why it entangles instead.
5. **"$|10\rangle$ means the same thing in every tool."** Not between this repository, Qiskit and Stim's defaults.
6. **"Measuring one qubit leaves the others alone."** In an entangled state it changes the whole state.

## I. Exercises

Solutions: [solutions/ch05_solutions.md](solutions/ch05_solutions.md).

### Beginner (conceptual)

**5.1** Why is $-|+\rangle$ the same state as $|+\rangle$, but $|-\rangle$ a different state?

**5.2** In one paragraph, explain to a classmate why quantum error correction cannot simply measure every
qubit and take a majority vote.

**5.3** Is $\frac{1}{\sqrt2}(|00\rangle + |01\rangle)$ entangled? Show your reasoning.

### Mathematical and computational

**5.4** Compute $(\frac{1}{\sqrt2}(|0\rangle+|1\rangle))\otimes|1\rangle$ as a 4-entry column vector in the repository's
ordering, then in Qiskit's ordering.

**5.5** For $|\psi\rangle = \frac12|000\rangle + \frac12|011\rangle + \frac{1}{\sqrt2}|101\rangle$, compute the probability that
qubit 2 (the rightmost in the repository's convention) gives 1, and the state after that outcome.

**5.6** Show that $\alpha|000\rangle + \beta|111\rangle$ with $\alpha\beta \ne 0$ is not a product of three single-qubit states.
(Hint: assume it is, and compare the coefficients of $|000\rangle$, $|001\rangle$ and $|111\rangle$.)

**5.7** Verify Example 5.2 yourself: in Python, put qubit 0 in $|1\rangle$ with the repository and with Stim (both
`state_vector()` and `state_vector(endian="big")`), and print the index of the non-zero amplitude.

### Project-related

**5.8** Read `codes.measure_syndrome_with_ancillas` in `src/qec/codes.py`. Which qubits does it measure, and which
does it never measure? Relate your answer to §D.8.

### Substantial independent exercise

**5.9** *A three-qubit measurement experiment.* Write a script (your own code, repository functions allowed)
that prepares $\alpha|000\rangle + \beta|111\rangle$ for a random normalised $(\alpha, \beta)$ (seeded), then:
(a) measures qubit 1 in the Z basis 10,000 times on fresh copies and compares the frequency of 1 with $|\beta|^2$
(Wilson interval, Chapter 1); (b) instead computes the expectation of the *parity* of qubits 0 and 1 (outcome
$(-1)^{q_0\oplus q_1}$) on fresh copies, showing it is always $+1$; (c) shows that after (b) the state is unchanged
(compare amplitudes with `np.allclose`). Explain in three sentences why (c) is the foundation of Chapter 8.

### Hints

- 5.3: factor out $|0\rangle$ from the first qubit.
- 5.5: qubit 2 is 1 in $|011\rangle$ and $|101\rangle$.
- 5.6: a product $(a_0|0\rangle+a_1|1\rangle)(b_0|0\rangle+b_1|1\rangle)(c_0|0\rangle+c_1|1\rangle)$ has $|001\rangle$-coefficient $a_0b_0c_1$.
- 5.9 (b): for a basis state, compute $q_0 \oplus q_1$ directly; the encoded state contains only $|000\rangle$ and $|111\rangle$.

## J. Chapter summary

- States are unit vectors of amplitudes; $n$ qubits need $2^n$.
- Born rule; measurement collapses and cannot be undone.
- Global phase is invisible; relative phase is physical; $Z$ flips the relative sign ($|+\rangle \leftrightarrow |-\rangle$).
- Encoded states like $\alpha|000\rangle+\beta|111\rangle$ are entangled, not copies; no-cloning forbids copies.
- Measuring a data qubit destroys the logical information; measuring parities need not.
- Ordering: repository = qubit 0 leftmost; Qiskit = qubit 0 rightmost; Stim's `state_vector` default = qubit 0
  least significant, `endian="big"` = repository.

**Readiness checklist.**
- [ ] I can compute measurement probabilities and post-measurement states for 3 qubits.
- [ ] I can prove no-cloning by linearity.
- [ ] I can convert a ket between the repository's and Qiskit's ordering.
- [ ] I can explain why measuring parities is safe and measuring qubits is not.

**Next:** Chapter 6 makes "measuring a parity" precise with Pauli operators.

## K. References

- QFF notes: P1 §2, §3.1–3.4, §5.1–5.4; P2 §1.5; P3 §1.5 (all read for this chapter).
- Nielsen and Chuang (2010), Chapters 1–2 (states, measurement, tensor products) and Box 12.1 or §12.1 for
  no-cloning (locations recalled; UNVERIFIED).
- W. K. Wootters and W. H. Zurek, "A single quantum cannot be cloned", *Nature* (1982); D. Dieks (1982) (both
  recalled; UNVERIFIED).
- Stim documentation for `TableauSimulator.state_vector(endian=...)` (behaviour verified by running Stim 1.16.0).
- Repository: `src/qec/statevector.py`, `docs/study/phase2.md` ("Qubit order used in this project").

---

### Verification record

| Item | How checked | Result |
|---|---|---|
| Ordering table (repository, Stim) | `verify_ch05.py` (runs both tools) | PASS |
| Qiskit ordering | QFF P2 §1.5 (read), not run | as documented in the notes |
| $Z|+\rangle = |-\rangle$, $\langle+|-\rangle = 0$, global vs relative phase | `verify_ch05.py` | PASS |
| Encoded state vs three copies (0.6/0.8 example) | `verify_ch05.py` | PASS |
| Example 5.3 | `verify_ch05.py` | PASS |
| CNOT on $|+\rangle|0\rangle$ | `verify_ch05.py` | PASS |
| Example 5.1 overlap $-1/3$ | By hand: $\frac13 - \frac23$ | DERIVED |
