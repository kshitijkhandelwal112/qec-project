# Chapter 14. Clifford Circuits and Stabilizer Simulation (Tableaux, Stim)

*Volume II, Chapter 14. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 5–7 hours.
Target levels: L1 for the whole chapter (explain why Clifford circuits can be simulated efficiently and what Stim
does); L2/L3 for D.2–D.4 (derive the conjugation tables and run a tableau by hand); ⭑ D.5 is optional, except the statement of Theorem 14.1,
which Chapters 15–17 use.*

*Section numbering.* The syllabus outline numbers this chapter's topics 14.1–14.7; here they are D.1–D.7 in the same
order (§14.5 is the optional ⭑ section D.5).

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** why a statevector simulator needs $2^n$ numbers, and estimate the memory for the circuits of this
   project.
2. **Define** a Clifford gate (it maps Pauli strings to signed Pauli strings under conjugation) and **derive** the
   tables for $H$, $S$ and CNOT, including the two sign changes of CNOT. Say why $T$ is not Clifford.
3. **Explain** the Gottesman–Knill idea: track the $n$ stabilizers of the state instead of its $2^n$ amplitudes.
4. **Run** the repository's tableau update rules by hand on a small circuit (Bell pair, GHZ state).
5. **Derive** ⭑ why every measurement in a Clifford circuit is either certain or a fair coin flip, and why all
   possible measurement records are equally likely.
6. **Explain** at a conceptual level how Stim is fast: Pauli frames, i.e. simulating the noiseless circuit once and
   then only tracking how the errors spread.
7. **Read** experiments E6.1 and E6.2: what "Stim agrees with our code" tested, and what it did not. Explain one small
   inaccuracy in the E6.2 bookkeeping that this chapter found.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Statevector simulation, $2^n$ amplitudes, qubit 0 leftmost | Chapter 5 §D.5, §D.7 | D.1 |
| Gates as unitaries; $H$, CNOT; conjugation $UPU^\dagger$; "CNOT copies $X$ forward and $Z$ backward" | Chapter 6 §D.1, §D.7 | D.2 |
| Eigenvalues $\pm1$; expectation value; $P(+1) = (1 + \langle P\rangle)/2$ | Chapter 6 §D.3, §D.6 | D.5 |
| Stabilizer groups; $n$ independent generators fix one state ($k = 0$) | Chapter 11 §D.3, §D.5 | D.3 |
| Binary form $(x\vert z)$, XOR products, symplectic product | Chapter 12 §D.1–D.3 | D.4, D.5 |
| Wilson intervals, exact p-values, Bonferroni, follow-up rule | Chapter 10 §D.4 | D.7 |
| QFF notes: phase gate $S$, $T$ gate, Bloch sphere | QFF P1 §3 (gates); see the QFF mapping file | D.2 |

## C. Motivation and intuition

Every experiment from Phase 6 on uses **Stim** instead of the repository's own statevector simulator. Why could the
project trust a 49-qubit or 97-qubit simulation, when the statevector simulator cannot even store the state of 30
qubits?

The answer is a special property of the circuits QEC uses. They are built from $H$, $S$, CNOT, Pauli gates,
measurements and resets, the **Clifford** operations, plus random Pauli errors. Such circuits have a short description
that is updated cheaply:

- The state is described by its **stabilizers** (Chapter 11): $n$ signed Pauli strings instead of $2^n$ amplitudes.
- A Clifford gate turns every Pauli string into another Pauli string. So applying a gate just **rewrites the list**.
- A measurement either has a certain answer, which can be read off the list, or is a fair coin flip.
- A Pauli error is itself a Pauli string; how it spreads through a Clifford circuit is again a rewrite of a list of bits.

This is the **Gottesman–Knill theorem** (ESTABLISHED): circuits of this kind can be simulated efficiently on an
ordinary computer. It also explains a limitation that matters for interpreting the project: Clifford circuits alone
cannot do universal quantum computing (they are classically simulable), and the noise Stim can simulate is Pauli noise.

The repository contains *three* simulators that implement the same physics in different ways, and the Phase 6
experiments compare them:

| Simulator | File | Stores | Scales to |
|---|---|---|---|
| statevector | `src/qec/statevector.py`, `src/qec/clifford.py` | $2^n$ amplitudes | about 20 qubits here |
| tableau (our own, for learning) | `src/qec/tableau.py` | $(2n+1)\times(2n+1)$ bits | hundreds of qubits, slowly |
| Stim | external package | tableau and Pauli frames, heavily optimised | thousands of qubits, millions of shots |

## D. Formal theory

### D.1 Why a general quantum simulator needs $2^n$ numbers

A state of $n$ qubits is a vector of $2^n$ complex amplitudes (Chapter 5 §D.5). Stored as two 64-bit floats each, that is
16 bytes per amplitude:

| $n$ | where in the project | amplitudes | memory |
|---|---|---|---|
| 17 | distance-3 surface code with its measure qubits | $1.3\times10^5$ | 2.1 MB |
| 30 | — | $1.1\times10^9$ | 17.2 GB |
| 49 | distance-5 surface code with measure qubits | $5.6\times10^{14}$ | $9\times10^{15}$ B (9 petabytes) |
| 97 | distance-7 surface code with measure qubits | $1.6\times10^{29}$ | impossible |

(Arithmetic verified.) A gate on one qubit touches all $2^n$ amplitudes, so time grows the same way. The repository's
statevector simulator is therefore used only for the small codes of Phases 2–5 and as an independent check on small
circuits (E6.2 goes up to 6 qubits).

For comparison, a tableau for $n = 97$ qubits has $(2n)\times(2n+1) = 37{,}830$ bits, under 5 kB (verified). The rest of the
chapter explains why that is enough.

### D.2 Clifford gates map Paulis to Paulis

**Definition.** A unitary $U$ on $n$ qubits is a **Clifford** operation if, for every Pauli string $P$,
$UPU^\dagger = \pm Q$ for some Pauli string $Q$. In words: conjugating by $U$ turns Pauli strings into signed Pauli strings.

Conjugation has two properties that make this definition useful (both checked numerically):
- *It preserves products:* $U(AB)U^\dagger = (UAU^\dagger)(UBU^\dagger)$, because $U^\dagger U = I$ in the middle.
- *Hence it preserves commutation:* if $AB = \pm BA$ then the images satisfy the same relation.

So a Clifford is fixed (up to a global phase) by what it does to the generators $X_j$, $Z_j$ of each qubit; $Y_j$ follows
from $Y = iXZ$.

**The three generating gates.** (Chapter 6 §D.7 derived $H$ and CNOT; $S$ is new.)

| Gate | $X\mapsto$ | $Y\mapsto$ | $Z\mapsto$ |
|---|---|---|---|
| $H = \frac{1}{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix}$ | $Z$ | $-Y$ | $X$ |
| $S = \begin{pmatrix}1&0\\0&i\end{pmatrix}$ | $Y$ | $-X$ | $Z$ |

*Deriving the $S$ row.* $S$ is diagonal, so it commutes with $Z$: $SZS^\dagger = Z$. For $X$:
$SXS^\dagger = \begin{pmatrix}1&0\\0&i\end{pmatrix}\begin{pmatrix}0&1\\1&0\end{pmatrix}\begin{pmatrix}1&0\\0&-i\end{pmatrix} =
\begin{pmatrix}0&-i\\i&0\end{pmatrix} = Y$. For $Y = iXZ$: $SYS^\dagger = i(SXS^\dagger)(SZS^\dagger) = iYZ = i(iX) = -X$.
(Also $S^2 = Z$, and $H^2 = I$; verified.)

**CNOT** (control $a$ = first, target $b$ = second): $X_a\mapsto X_aX_b$, $X_b\mapsto X_b$, $Z_a\mapsto Z_a$, $Z_b\mapsto Z_aZ_b$
("X forward, Z backward", Chapter 6 §D.7). Every other two-qubit Pauli follows by multiplying, *with care about signs*.
Two of the 16 pick up a minus sign:

$$
X_aZ_b \;\mapsto\; (X_aX_b)(Z_aZ_b) = (XZ)\otimes(XZ) = (-iY)\otimes(-iY) = -\,Y_aY_b , \tag{14.1}
$$

and, writing $Y_a = iX_aZ_a \mapsto iX_aX_bZ_a = Y_aX_b$ and $Y_b = iX_bZ_b\mapsto iX_bZ_aZ_b = Z_aY_b$,

$$
Y_aY_b \;\mapsto\; (Y_aX_b)(Z_aY_b) = (Y_aZ_a)\otimes(X_bY_b) = (iX_a)\otimes(iZ_b) = -\,X_aZ_b . \tag{14.2}
$$

All other 14 map with a $+$ sign. (All 16 computed with matrices: exactly `XZ` and `YY` change sign.)

**Not every gate is Clifford.** The $T$ gate, $\mathrm{diag}(1, e^{i\pi/4})$, gives $TXT^\dagger = (X+Y)/\sqrt2$, which is not $\pm$ a Pauli
(verified). Circuits with $T$ gates can be universal for quantum computing; they are outside what Stim and the tableau can
simulate. That $H$, $S$ and CNOT generate all Clifford operations (up to phase) is ESTABLISHED; we do not prove it.

### D.3 Tracking stabilizers instead of amplitudes

**The key one-line fact (DERIVED).** If $g|\psi\rangle = |\psi\rangle$ and $U$ is any unitary, then

$$
(UgU^\dagger)\,(U|\psi\rangle) = Ug|\psi\rangle = U|\psi\rangle . \tag{14.3}
$$

So if $g_1,\dots,g_n$ stabilize $|\psi\rangle$, then $Ug_1U^\dagger,\dots,Ug_nU^\dagger$ stabilize $U|\psi\rangle$. For a Clifford $U$ the new
stabilizers are again signed Pauli strings, computed with the tables of D.2.

**Why $n$ strings are enough.** $|0\cdots0\rangle$ is stabilized by $Z_0, Z_1,\dots,Z_{n-1}$: $n$ independent commuting
generators. By Chapter 11 §D.5, $n$ independent generators on $n$ qubits fix a single state ($k = 0$). Conjugation keeps
them independent and commuting (it preserves products), so after any Clifford circuit the state is still fixed by $n$
signed Pauli strings: a **stabilizer state**.

**Example: a Bell pair** (verified with the repository's `tableau.run`):

```
  start                 +ZI   +IZ
  H on qubit 0          +XI   +IZ        (Z -> X on qubit 0)
  CNOT 0 -> 1           +XX   +ZZ        (XI -> XX;  IZ -> ZZ)
```

**Example: GHZ** (one more CNOT 0 → 2): the repository's tableau prints `+XXX`, `+ZZI`, `+ZIZ`. Chapter 11's Exercise 11.2
used the generators `XXX`, `ZZI`, `IZZ`; since $ZIZ = ZZI\cdot IZZ$, both lists generate the same group (verified: each fixes
$(|000\rangle+|111\rangle)/\sqrt2$).

**The theorem (ESTABLISHED).** *Gottesman–Knill:* a circuit that starts in $|0\cdots0\rangle$ and uses only Clifford gates,
Pauli measurements and classical control on their outcomes can be simulated on a classical computer in time polynomial in
the number of qubits and gates. The tableau algorithm of D.4–D.5 is a proof by construction. (Attribution: Gottesman, 1997
thesis and later papers; the algorithm used in the repository is that of Aaronson and Gottesman, 2004; see K.)

(Checked on 40 random Clifford circuits on 2–5 qubits: every stabilizer the repository's tableau reports, with its sign,
fixes the state computed by the statevector simulator.)

### D.4 The tableau and its update rules

**What is stored.** `tableau.Tableau(n)` keeps $2n+1$ rows, each a Pauli string in binary form $(x\vert z)$ plus a **sign bit**
$r$ (0 for $+$, 1 for $-$). Rows $n,\dots,2n-1$ are the **stabilizers**. Rows $0,\dots,n-1$ are **destabilizers**, partner strings
that make measurements fast (D.5); row $2n$ is scratch space. A row with $(x_j, z_j) = (1,1)$ means $Y$ on qubit $j$ (the Hermitian
Pauli), so a row stands for $(-1)^r$ times a Hermitian Pauli string. This is Chapter 12's binary form plus the one bit it
dropped.

**The update rules,** copied from `Tableau.apply` (each line applied to every row at once; $a$ is the target or the control,
$b$ the CNOT target):

| Gate | Sign update | Bit update |
|---|---|---|
| $H$ on $a$ | $r \mathrel{\oplus}= x_a z_a$ | swap $x_a \leftrightarrow z_a$ |
| $S$ on $a$ | $r \mathrel{\oplus}= x_a z_a$ | $z_a \mathrel{\oplus}= x_a$ |
| $X$ on $a$ | $r \mathrel{\oplus}= z_a$ | — |
| $Z$ on $a$ | $r \mathrel{\oplus}= x_a$ | — |
| $Y$ on $a$ | $r \mathrel{\oplus}= x_a\oplus z_a$ | — |
| CNOT $a\to b$ | $r \mathrel{\oplus}= x_a z_b (x_b\oplus z_a\oplus1)$ | $x_b \mathrel{\oplus}= x_a$, $z_a \mathrel{\oplus}= z_b$ |

**Reading the rules against D.2.**
- $H$ swaps the $x$ and $z$ bits ($X\leftrightarrow Z$, and $Y = (1,1)$ stays $(1,1)$); the sign flips exactly when $x_a = z_a = 1$,
  i.e. for $Y\mapsto -Y$.
- $S$: $z_a \mathrel{\oplus}= x_a$ turns $X = (1,0)$ into $(1,1) = Y$ and $Y = (1,1)$ into $(1,0) = X$; the sign flips for $Y$ only,
  matching $Y\mapsto -X$.
- A Pauli gate $X$ on qubit $a$ commutes or anticommutes with each row: $XPX^\dagger = -P$ exactly when the row has a $Z$ part
  on qubit $a$ ($z_a = 1$). Same idea for $Z$ ($x_a = 1$) and $Y$ (exactly one of $x_a$, $z_a$ is 1).
- CNOT: the bit update is "X forward, Z backward". The sign formula $x_az_b(x_b\oplus z_a\oplus1)$ is 1 exactly when
  $(x_a, z_a, x_b, z_b) = (1,0,0,1)$ or $(1,1,1,1)$ (verified by listing all 16), that is for $X_aZ_b$ and $Y_aY_b$: the two
  sign changes (14.1)–(14.2) and no others.

(Every rule checked against the matrices: the repository's update on a single row gives the same signed Pauli as $UPU^\dagger$, for
all 4 one-qubit Paulis under each one-qubit gate and all 16 two-qubit Paulis under CNOT.)

**Cost.** A gate updates $2n+1$ rows, a few bit operations each: $O(n)$ work per gate, against $O(2^n)$ for the statevector. Memory
$O(n^2)$ bits.

### D.5 ⭑ Measurement in the tableau (optional)

> **Prerequisite note (added 2026-11-26, integration).** The *proof* and the tableau update below are optional, but the
> **statement of Theorem 14.1** is not: Chapters 15, 16 and 17 use it (a measurement in a Clifford circuit is either
> certain or a fair coin flip, so all possible records are equally likely). On a first, L1 reading, read the theorem
> and the "Consequence" paragraph, and skip the rest.

**Theorem 14.1 (DERIVED; ESTABLISHED).** *Let $|\psi\rangle$ be a stabilizer state with stabilizer group $\mathcal S$, and measure
$Z_a$ (qubit $a$ in the 0/1 basis).*
1. *If some $g\in\mathcal S$ anticommutes with $Z_a$, the outcome is $0$ or $1$ with probability exactly $1/2$ each.*
2. *Otherwise $\pm Z_a\in\mathcal S$ and the outcome is certain: 0 if $+Z_a\in\mathcal S$, 1 if $-Z_a\in\mathcal S$.*

*Proof of 1.* By Chapter 6, $P(\text{outcome } 0) = (1 + \langle Z_a\rangle)/2$ with $\langle Z_a\rangle = \langle\psi|Z_a|\psi\rangle$. Using
$g|\psi\rangle = |\psi\rangle$, $g^\dagger = g$ and $Z_ag = -gZ_a$:

$$
\langle Z_a\rangle = \langle\psi|Z_a g|\psi\rangle = -\langle\psi|gZ_a|\psi\rangle = -\langle g\psi|Z_a|\psi\rangle = -\langle\psi|Z_a|\psi\rangle ,
$$

so $\langle Z_a\rangle = 0$ and both outcomes have probability $1/2$. ∎

*Proof of 2 (sketch).* If $Z_a$ commutes with all of $\mathcal S$, it is in the normalizer. A stabilizer state has $k = 0$: by
Chapter 11's count, $N(\mathcal S)$ then has $4^n/2^n = 2^n$ strings, the same number as $\mathcal S$ itself, so every element of
$N(\mathcal S)$ is (up to sign) in $\mathcal S$. Hence $\pm Z_a\in\mathcal S$, and the outcome is fixed by that sign. ∎

(Checked on 30 random circuits: every $Z_a$ measurement is exactly 50/50 when some reported stabilizer anticommutes with $Z_a$,
and certain otherwise.)

**What the tableau does.** In case 1, it picks such a $g$, replaces it by $\pm Z_a$ according to the (random) outcome, and
multiplies every other row that anticommutes with $Z_a$ by $g$ so that it commutes (the sign bookkeeping of that
multiplication is the `_phase_exponent` function, which the repository's planted-bug check showed was hard to test; see D.7).
In case 2 it computes the product of stabilizers equal to $\pm Z_a$ with the help of the destabilizers and reads off the sign.

**Consequence: all possible records are equally likely (DERIVED).** Each measurement is certain or a fair coin flip.
If a run has $r$ coin flips, its record has probability $2^{-r}$; and the set of possible records has $2^r$ elements, all with
the same probability. (Checked on 40 random circuits with mid-circuit measurements: the exact record distribution from the
statevector route is uniform over a power-of-two number of records, and the tableau, forced along each record, reports
$2^{-r}$.)

**Example 14.1 (Bell pair, measured).** Stabilizers $+XX$, $+ZZ$. Measure qubit 0: $Z_0$ anticommutes with $XX$, so the outcome is
random. Suppose it is 1: $XX$ is replaced by $-ZI$; the list is $-ZI$, $+ZZ$. Measure qubit 1: $Z_1 = (ZI)(ZZ)$ is a product of
listed stabilizers with sign $(-1)(+1) = -1$, so the outcome is 1, certainly. (Verified with `Tableau.measure`.)

### D.6 Stim: what it simulates and why it is fast

Stim (Gidney, 2021; citation verified, see K) simulates stabilizer circuits with Pauli noise. For QEC sampling it uses a
second idea on top of the tableau.

**Pauli frames (DERIVED).** Write a noisy run as the noiseless circuit with Pauli errors $E$ inserted. If $E$ occurs just
before a Clifford block $V$, then

$$
V E = (VEV^\dagger)\,V , \tag{14.4}
$$

so the noisy run equals the noiseless run followed by the **propagated error** $VEV^\dagger$, another Pauli string computed with
D.2's tables. Several errors combine by multiplication (XOR of their binary forms). A measurement of $Z_a$ is flipped exactly
when the propagated error has an $X$ part on qubit $a$ (Chapter 7 §D.3), i.e. when it anticommutes with $Z_a$.

So, to sample many noisy shots:
1. simulate the noiseless circuit **once** (with a tableau) to get a reference record;
2. for each shot, track only a Pauli string, the **frame**, through the circuit: start with no error, XOR in each sampled error,
   update the frame at each gate with D.2's bit rules (signs are not needed: a sign does not change which measurements flip),
   and record a flip whenever the frame anticommutes with a measured observable;
3. shot record = reference record XOR flips.

Step 2 is pure bit manipulation, and Stim does it for many shots at once by packing one shot per bit of a machine word
(ESTABLISHED as a description of Stim's design, from the Stim paper; details of the implementation are not used in this book).
(Measurements whose noiseless outcome is random need one more trick, a random $Z$ added to the frame, which we do not need here.)

**Verified here.** For 60 random 3-qubit circuits $U$ followed by $U^{-1}$ (so the noiseless record is all 0), with a random Pauli
error between them: the measured bits equal the $x$ part of the frame $U^\dagger EU$, computed with matrices. The same holds for 30
random 4-qubit circuits run in Stim with the error inserted as `X_ERROR(1)` etc., with the frame computed by
`stim.PauliString.after`. And on 30 random circuits, the repository's tableau stabilizers fix Stim's state vector (to Stim's
single-precision accuracy).

**What Stim does not do.** It does not simulate non-Clifford gates (e.g. $T$), non-Pauli noise (e.g. amplitude damping, coherent
over-rotations) or leakage. Every Stim result in this project is therefore a statement about **Pauli noise models** (Chapter 20).

### D.7 Experiments E6.1 and E6.2: what "agreement" was tested

**E6.2: Stim against the statevector simulator, no noise** (`scripts/phase6_random_clifford.py`; log entry E6.2; commit
`3534516`). 300 random circuits on 2–6 qubits from $H$, $S$, $X$, $Y$, $Z$, CNOT, with measurements in the middle (probability 0.12
per step) and every qubit measured at the end. For each circuit, `clifford.record_distribution` computes the exact probability of
every possible record by following every branch on the statevector simulator; Stim samples 20,000 records. The pre-registered
checks:

| Check | Kind | Result (recomputed from `results/phase6_random_clifford.csv`) |
|---|---|---|
| 1 state vector before the first measurement agrees up to phase | exact | 0 mismatches in 300 |
| 2 Stim never produces a record we call impossible | exact | 0 in 6,000,000 records |
| 3 every possible record appears (circuits with $\le 64$ possible records) | exact | none missing (295 circuits) |
| 4 one record chosen in advance appears as often as predicted | sampled | no disagreement; smallest p-value 0.0017 against a threshold $0.01/300 = 3.3\times10^{-5}$ |

Every possible-record count is a power of two (largest 128), as D.5 predicts.

**A bookkeeping inaccuracy found while recomputing E6.2 (SIMULATED; minor).** The log says "7 circuits have a single possible
record" and the summary counts 293 "points with random outcome". The CSV shows **13** circuits with exactly one possible record.
In 6 of them the stored probability of that record is $0.99999999999999xx$ instead of exactly 1: floating-point rounding in the
product of branch probabilities. `experiment.summarise` treats a point as random when `0.0 < expected < 1.0`, with no tolerance,
so it counted those 6 as random. Corrected figures: 287 random points, 14 intervals missing ($287\times0.05 = 14.35$ expected), chance of
14 or more misses 0.576 instead of 0.607. In all 6 rounding cases Stim produced the one record in 20,000 of 20,000 shots
(p-value 1). **The verdict (PASS) and the follow-up decision (not needed) are unchanged.** This is recorded as a proposal (open
questions, section C); nothing in the repository was changed.

**E6.1: the three small codes with Stim as the sampler** (`scripts/phase6_stim_codes.py`; log entry E6.1). Code-capacity noise
applied by Stim (`X_ERROR(p)` or `DEPOLARIZE1(p)`), the repository's lookup decoder, 36 points, 405,127,717 shots in 14.7 s.
Pass rule: no exact p-value below $0.01/36 = 2.78\times10^{-4}$. Result: PASS; smallest p-value 0.011; 3 of 36 intervals miss the
prediction (1.8 expected; chance of 3 or more 0.27); one point (three-qubit code, bit flips, $p = 0.001$) has 289 failures in $10^8$
shots, below the 1000 target. (All recomputed.)

*How Stim sees a logical error* (`stim_tools.memory_circuit`): Stim returns measurement results, not the errors it sampled. The
circuit therefore stores half of a Bell pair in the code and keeps the other half on a noiseless reference qubit; at the end it
measures the products $X_{\rm ref}\bar X$ and $Z_{\rm ref}\bar Z$, which are $+1$ without error. A logical $X$ error flips the second,
a logical $Z$ the first, a logical $Y$ both. The repository's decoder table then says how its correction would change those two
signs (`StabilizerCode.table_logical_flips`). Chapter 15 reads this circuit line by line.

**What each experiment establishes.**
- E6.2 is a genuinely independent comparison of two simulators (no shared code), but only on noiseless circuits of at most 6
  qubits and 54 operations, with $Z$-basis measurements and no resets (log caveats 1–3).
- E6.1 shares the decoder table on both sides; it shows that Stim's noise sampling, our translation of the circuits and our
  decoding bookkeeping agree with the exact enumeration. It does not test the table independently (log caveat 1); E4.1 and E5.1
  did that.
- Neither shows that Stim is correct on the large surface-code circuits of Phases 7–10. That rests on Stim being a widely used,
  published tool (ESTABLISHED as a description of its status; not something this project tested) plus the project's own small
  cross-checks and the exact bounds of E9.1 (Chapter 21).

**A lesson from the planted bugs** (`docs/study/phase6.md`). One deliberate bug in the tableau, a wrong sign when a row containing
$Y$ is multiplied into another, passed every random test, because only about 1 random circuit in 300 uses that rule in a way that
matters. Three tests were added (`test_phase_rule_matches_pauli_products_for_all_sixteen_pairs`,
`test_circuit_that_multiplies_rows_containing_y`, `test_negative_control_wrong_phase_rule_fails_on_that_circuit`). Random testing
can miss rarely used branches; that is what mutation testing is for (Chapter 26).

## E. Worked examples

### Example 14.1 (introductory): a Bell pair, gate by gate and measured

See D.3 and D.5. Exercise: repeat it yourself on paper with the update rules of D.4, writing the $(x\vert z\vert r)$ bits of each row.

### Example 14.2 (introductory): one CNOT, sixteen Paulis

*Question.* Which two-qubit Paulis change sign under CNOT, and why only those?

*Answer.* Use the bit rule: $(x_a, z_a, x_b, z_b)\mapsto(x_a, z_a\oplus z_b, x_b\oplus x_a, z_b)$, and the sign rule $x_az_b(x_b\oplus z_a\oplus1)$.
The sign term needs $x_a = z_b = 1$ (the control has an $X$ part and the target a $Z$ part: the two parts that CNOT spreads
*towards each other*). Of the four cases for $(z_a, x_b)$, the formula is 1 when they are equal: $(0,0)$ gives $X_aZ_b\mapsto-YY$;
$(1,1)$ gives $Y_aY_b\mapsto-XZ$; the mixed cases $X_aY_b$ and $Y_aZ_b$ keep their sign (they map to $+YZ$ and $+XY$; verified).

### Example 14.3 (project-related): a two-qubit state from Phase 6's study note

*Question.* $H$ on 0, CNOT $0\to1$, then $X$ on 1. What are the stabilizers? Measure qubit 0 and get 0; what does qubit 1 give?

*Answer.* After $H$, CNOT: $+XX$, $+ZZ$. The $X$ gate on qubit 1 flips the sign of every row with a $Z$ part on qubit 1: $+XX$ stays,
$+ZZ\to-ZZ$. The state is $(|01\rangle+|10\rangle)/\sqrt2$. Measuring qubit 0 is random ($Z_0$ anticommutes with $XX$); with outcome 0 the
list becomes $+ZI$, $-ZZ$, and $Z_1 = (ZI)(ZZ)$ has sign $(+1)(-1) = -1$: qubit 1 gives 1, certainly. (Verified; this is question 1 of
`docs/study/phase6.md`.)

### Example 14.4 (project-related): watching an error through a Pauli frame

*Question.* In the three-qubit encoder (CNOT $0\to1$, CNOT $0\to2$), an $X$ error hits qubit 0 *before* the encoder. Which final $Z$
measurements flip?

*Answer.* Propagate the frame: CNOT $0\to1$ maps $X_0\mapsto X_0X_1$; CNOT $0\to2$ maps $X_0X_1\mapsto X_0X_1X_2$. The frame is `XXX`: all three
$Z$ measurements flip. Physically: the error turned the input $|0\rangle$ into $|1\rangle$, and the encoder copied it, so the code holds a
perfect $|1_L\rangle$, a logical error the checks cannot see. This is Chapter 6's Example 6.4 seen as a frame calculation; it is why
faults *during* encoding and syndrome extraction need the circuit-level analysis of Chapters 16–17 and 20.

## F. Visual summary

```
  STATE VECTOR   2^n amplitudes            gate: O(2^n)     n = 49 → 9 PB
  TABLEAU        n stabilizers (+n destab.), each (x|z|r)   gate: O(n) bit ops    n = 97 → < 5 kB

  CLIFFORD = maps Paulis to ±Paulis        H: X↔Z, Y→−Y      S: X→Y, Y→−X, Z→Z
                                           CNOT: X forward, Z backward; XZ→−YY, YY→−XZ
  g ψ = ψ  ⇒  (U g U†)(U ψ) = U ψ           (14.3)  track the list, not the amplitudes
  MEASURE Z_a:  anticommutes with some g → 50/50, replace g by ±Z_a
                otherwise ±Z_a ∈ S → certain        records: all 2^r equally likely
  PAULI FRAME:  noisy run = noiseless run · propagated error   (14.4)
                flip of a Z measurement ⇔ frame has an X part there   (Stim samples this, many shots per word)
  E6.2 independent, small, noiseless   E6.1 shares the decoder table   neither tests large circuits
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Clifford circuits on the statevector simulator | `clifford.random_clifford_circuit`, `clifford.final_state`, `clifford.record_distribution`, `clifford.sample_record` in `src/qec/clifford.py` | gate set H, S, X, Y, Z, CNOT; "M" = $Z$ measurement |
| Tableau simulator | `tableau.Tableau` (`apply`, `measure`, `stabilizers`), `tableau.run` in `src/qec/tableau.py` | Aaronson–Gottesman layout; written for clarity, not speed |
| Translation to Stim | `stim_tools.to_stim_circuit`, `stim_tools.gate_name` | CNOT → `CX` |
| Logical errors seen by Stim | `stim_tools.memory_circuit`, `stim_tools.failed_shots`, `stim_tools.sample_logical_failures` | reference-qubit trick (D.7); Chapter 15 |
| Tests | `tests/test_tableau.py` (`test_single_qubit_gate_rules_by_hand`, `test_cnot_rules_by_hand`, `test_measurement_hand_cases`, `test_stabilizers_match_the_state_vector_and_stim_on_random_circuits`, `test_every_possible_record_can_be_followed_with_the_right_probability`, the three phase-rule tests of D.7); `tests/test_clifford.py` (`test_records_of_clifford_circuits_are_equally_likely`, `test_stim_records_agree_with_our_exact_distribution`); `tests/test_stim_crosscheck.py`; `tests/test_stim_tools.py` (`test_inserted_errors_give_our_syndromes_and_our_failure_verdicts`) | |
| Experiments | `scripts/phase6_random_clifford.py` (E6.2), `scripts/phase6_stim_codes.py` (E6.1); `results/phase6_random_clifford.csv`, `results/phase6_random_clifford.json`, `results/phase6_stim_codes.csv`, `results/phase6_stim_codes.json`; `figures/phase6_random_clifford.png`, `figures/phase6_stim_codes.png` | D.7 |
| Study note | `docs/study/phase6.md` | the project's own short version |

The CNOT rule in code, with this chapter's reading:

```python
elif name == "CNOT":        # src/qec/tableau.py, Tableau.apply
    b = targets[1]
    self.r ^= self.x[:, a] & self.z[:, b] & (self.x[:, b] ^ self.z[:, a] ^ 1)   # sign: only XZ -> -YY and YY -> -XZ
    self.x[:, b] ^= self.x[:, a]                                                # X spreads control -> target
    self.z[:, a] ^= self.z[:, b]                                                # Z spreads target -> control
```

## H. Common misconceptions

1. **"Stim simulates quantum computers."** It simulates stabilizer circuits with Pauli noise: a special, classically efficient
   case (D.2, D.6).
2. **"Signs don't matter, as in Chapter 12."** In a tableau they decide the state and the measurement outcomes (D.4, D.5).
3. **"A measurement in a Clifford circuit can come out 0 with probability 0.3."** Never: every outcome is certain or 50/50
   (Theorem 14.1).
4. **"Agreement on random 6-qubit circuits proves Stim right for the surface code."** It shows agreement on small circuits; large
   ones were not compared (D.7).
5. **"E6.1 independently tests the decoder."** It shares the decoder table with its prediction (D.7).
6. **"Passing many random tests means every branch is tested."** The tableau's $Y$-sign rule passed 276 tests while wrong (D.7).
7. **"A Pauli frame needs the signs."** Which measurements flip depends only on commutation, not on signs (D.6).
8. **"0.99999999999999 is 1."** For a computer it is not; the E6.2 summary miscounted six points that way (D.7).

## I. Exercises

Solutions: [solutions/ch14_solutions.md](solutions/ch14_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**14.1** In three sentences, explain why a list of $n$ stabilizers is enough to describe the state after a Clifford circuit,
and why the same is not true after a $T$ gate.

**14.2** Why does a Pauli frame not need the sign bits, while a tableau does?

**14.3** A Clifford circuit has 6 measurements and exactly 16 possible records. What is the probability of each record, and
how many of the 6 outcomes were coin flips?

### Mathematical and computational

**14.4** Derive $HYH^\dagger = -Y$ and $SYS^\dagger = -X$ from $Y = iXZ$ and the $X$, $Z$ rows of the tables.

**14.5** Using only the bit and sign rules of D.4, compute the images of $X_aY_b$ and $Y_aZ_b$ under CNOT. Check that the sign
formula gives 0 for both.

**14.6** Run the GHZ circuit ($H_0$, CNOT $0\to1$, CNOT $0\to2$) through the tableau by hand, starting from $+ZII$, $+IZI$, $+IIZ$. Do you get
the repository's `+XXX`, `+ZZI`, `+ZIZ`? Then measure qubit 2: is it random? If the outcome is 1, what are qubits 0 and 1 certain to
give?

**14.7** ⭑ Prove part 2 of Theorem 14.1 in your own words, using the count $|N(\mathcal S)| = 4^n/2^m$ of Chapter 11.

**14.8** Show that if $V$ is Clifford and $E$, $F$ are Pauli errors, the frame of $EF$ is the product of the frames of $E$ and $F$.
Why does this let Stim combine errors by XOR?

### Project-related

**14.9** Open `results/phase6_random_clifford.csv`. (a) Count the circuits with `possible_records == 1`. (b) Among them, find
those whose `expected` is not exactly 1.0. (c) Recompute the chance of at least 14 misses among the 287 truly random circuits
with `stats.binomial_tail`. Does any conclusion of E6.2 change?

**14.10** In `stim_tools.memory_circuit` for the three-qubit code, which two products are measured at the end? For the error
`ZII`, say which of the two final checks flips and whether the decoder's correction (for syndrome `00`) changes it back.

**14.11** Read `test_negative_control_wrong_phase_rule_fails_on_that_circuit` in `tests/test_tableau.py`. In two sentences: what
is a "negative control", and why is it needed to trust the test before it?

### Substantial independent exercise

**14.12** *Your own frame sampler.* Write a program (NumPy only; Stim allowed *only* to check your answer) that samples the
three-qubit code under circuit-level noise with Pauli frames: encode $|0\rangle$ with two CNOTs, apply `X_ERROR(p)` after every gate on
every qubit it touched, then measure $Z_0Z_1$ and $Z_1Z_2$ with two ancillas (Chapter 8 §D.4) and all data qubits. Track a frame of
$x$ bits only (why is that enough here?), with one shot per row of a NumPy array. *Acceptance criteria:* fix them before running:
(a) with $p = 0$, every record is the noiseless one; (b) for a single inserted error, your flips equal Stim's (use `X_ERROR(1)` at
the same place); (c) at $p = 0.01$ and $10^6$ shots, the frequency of a non-zero syndrome agrees with Stim's at a Bonferroni-corrected
level you state in advance. Write three sentences on what your sampler leaves out compared with Stim.

### Hints

- 14.1: (14.3); is $TXT^\dagger$ a Pauli?
- 14.2: does $-P$ commute with the same strings as $P$?
- 14.3: D.5, "all possible records equally likely".
- 14.4: conjugation preserves products.
- 14.5: $(x_a,z_a,x_b,z_b) = (1,0,1,1)$ and $(1,1,0,1)$.
- 14.6: $Z_2$ anticommutes with `XXX`.
- 14.7: for a stabilizer state, $m = n$.
- 14.8: (14.4) with $VEFV^\dagger = (VEV^\dagger)(VFV^\dagger)$.
- 14.9: compare `float(row["expected"]) == 1.0` with `int(row["possible_records"]) == 1`.
- 14.10: the reference qubit is qubit 3; $\bar Z$ is `ZII`.
- 14.11: what would a test that can never fail tell you?
- 14.12: only $X$ errors and $Z$ measurements appear, so the $z$ part of the frame never matters.

## J. Chapter summary

**Main concepts.**
- Statevector simulation costs $2^n$; the project's surface-code circuits are far beyond it.
- Clifford gates map Pauli strings to signed Pauli strings; $H$, $S$, CNOT generate them; CNOT changes the sign of exactly $X_aZ_b$ and $Y_aY_b$.
- A stabilizer state is fixed by $n$ signed Paulis; gates rewrite the list (14.3); this is the Gottesman–Knill theorem.
- The tableau stores $(x\vert z\vert r)$ rows and updates them with a few bit operations per gate.
- ⭑ Measurements are certain or 50/50; all possible records are equally likely.
- Stim samples noise with Pauli frames: noiseless reference plus propagated errors (14.4), many shots per machine word.
- E6.2 (independent, small, noiseless) and E6.1 (shared decoder) both passed; E6.2's summary miscounted 6 deterministic circuits
  as random because of rounding, without changing the verdict.

**Important formulas.** (14.1)–(14.2) the two CNOT sign changes · (14.3) stabilizers follow conjugation · Theorem 14.1 ·
(14.4) Pauli frame.

**Key conclusions.** The project can simulate hundred-qubit circuits because they are Clifford circuits with Pauli noise; its
trust in Stim rests on small independent cross-checks and on Stim's standing, not on a test of the large circuits.

**Connections.** Chapter 15 reads Stim circuits, detectors and detector error models; Chapter 17 uses frames to explain detection
events; Chapter 20 lists what Pauli noise models leave out; Chapter 26 returns to mutation testing.

**Readiness checklist.**
- [ ] I can say why $2^n$ is the obstacle and what replaces it.
- [ ] I can write the conjugation tables of $H$, $S$, CNOT, including the two CNOT signs.
- [ ] I can run a small circuit through the tableau by hand.
- [ ] I can explain why every Clifford measurement is certain or 50/50.
- [ ] I can explain a Pauli frame and why Stim is fast.
- [ ] I can say what E6.1 and E6.2 do and do not show, and explain the rounding issue in E6.2.

**Next:** Chapter 15, Stim's circuit language: measurement records, detectors, observables and detector error models.

## K. References

- D. Gottesman, *Stabilizer Codes and Quantum Error Correction*, PhD thesis, Caltech (1997), arXiv:quant-ph/9705052 (citation
  verified in session 3). Gottesman–Knill theorem: ESTABLISHED; the exact statement and its location in the literature are recalled.
- S. Aaronson and D. Gottesman, "Improved simulation of stabilizer circuits", *Phys. Rev. A* 70, 052328 (2004),
  doi:10.1103/PhysRevA.70.052328, arXiv:quant-ph/0406196. Citation verified in session 4 (APS/arXiv records). The tableau with
  destabilizers used by `src/qec/tableau.py`.
- C. Gidney, "Stim: a fast stabilizer circuit simulator", *Quantum* 5, 497 (2021), arXiv:2103.02202 (verified in session 3). Pauli
  frame simulation; the description in D.6 is conceptual and recalled from the paper, not checked line by line.
- M. A. Nielsen and I. L. Chuang (2010), Chapter 10, section on the Gottesman–Knill theorem (section number UNVERIFIED).
- Stim 1.16.0 documentation (built-in help): `stim.TableauSimulator`, `stim.PauliString.after`, `compile_sampler` (used in the
  verification script; behaviour checked by running it).
- Repository: `src/qec/clifford.py`, `src/qec/tableau.py`, `src/qec/stim_tools.py`, `docs/study/phase6.md`,
  `logs/experiment_log.md` (E6.1, E6.2).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch14.py` (50 checks, all PASS on 2026-11-25; deterministic; reads
the four Phase 6 files in `results/`; output saved next to the script). The script was written before the text. Hand predictions that held: the
conjugation tables, the two CNOT sign changes (14.1)–(14.2), the GHZ rows, Theorem 14.1 on random circuits, the frame rule. What
did not: (1) the prediction "7 single-record circuits" in E6.2 was copied from the log, and the CSV contradicted it (13; the finding
of D.7, re-derived from the raw rows and traced to `experiment.summarise`); (2) two errors in the script itself, not in the
physics: Stim's state vector is shorter when a random circuit never touches its last qubit (fixed with `set_num_qubits`), and
Stim returns single-precision amplitudes (tolerance set to $10^{-6}$).

| Item | How checked | Result |
|---|---|---|
| D.1 memory figures | arithmetic | PASS |
| D.2 tables for $H$, $S$; all 16 CNOT images and their signs; $T$ not Clifford; products preserved | matrices | PASS |
| (14.3), Bell and GHZ tableaux; 40 random circuits: stabilizers fix the state | tableau vs statevector | PASS |
| D.4 update rules vs matrices (all cases); sign formula cases | repository rules on single rows | PASS |
| Theorem 14.1 on 30 random circuits; Examples 14.1, 14.3; uniform records ($2^{-r}$) on 40 circuits | statevector, tableau | PASS |
| (14.4) frames: 60 trials with matrices, 30 with Stim; tableau vs Stim states (30 circuits) | matrices, Stim | PASS |
| E6.1: 36 points, intervals, p-values, misses and tail, provenance | `results/phase6_stim_codes.csv` and `.json` + `stats` | PASS |
| E6.2: exact checks, record counts, the 13/7 and 287/293 finding, corrected tail 0.576 | `results/phase6_random_clifford.csv` and `.json` | PASS |
| Examples 14.2, 14.4; Exercises 14.3, 14.6, 14.10 (memory circuit with inserted `ZII` and `XII`) | tableau, Stim, `stim_tools` | PASS |
| Proofs of (14.1)–(14.4), Theorem 14.1 | by hand | DERIVED |
