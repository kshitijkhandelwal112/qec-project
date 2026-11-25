# Chapter 7. Quantum Noise: Pauli Channels, Depolarizing Noise and Noise Models

*Volume I, Chapter 7. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 4–6 hours.
Target levels: L1 (concepts), L2 (flip probabilities, the $p/3$ convention, correlations); ⭑ density matrices
at L1 only. ✔ revisit §D.5 after linear algebra.*

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** what the project means by a "quantum error" and a "noise model", and why a noise model is an
   *assumption* rather than a fact about hardware.
2. **Write down** the bit-flip, phase-flip, depolarizing and general Pauli channels as probability tables, and
   state the repository's depolarizing convention ($p$ = probability of *some* error, $p/3$ each).
3. **Derive** which errors flip which measurements, and hence why depolarizing($p$) flips a 0/1 readout with
   probability $2p/3$, not $p$.
4. **Compute** the probability of any error pattern on $n$ qubits under independent noise, and the probability of
   each error weight.
5. ⭑ **Use** density matrices to show that depolarizing($p$) is "replace the state by $I/2$ with probability
   $4p/3$", and that $p = 3/4$ scrambles every state.
6. **Explain** why two-qubit depolarizing noise and single-qubit depolarizing noise both create *correlations*
   (between two qubits, and between the X and Z parts of one error), and why Phase 10 of the project depends on
   the second kind.
7. **Distinguish** code-capacity, phenomenological and circuit-level noise, and say which phase uses which.
8. **Read** experiment E3.1 (its plan, table, figure and caveats) and say what it does and does not establish.

## B. Prerequisite check and QFF recap map

| Topic | Source | Here |
|---|---|---|
| Independent events, binomial distribution, $1 - (1-p)^n$ | Chapter 1 | D.4 |
| Wilson interval, standard error, Monte Carlo | Chapter 1 | D.8, Example 7.4 |
| Pauli matrices, $Y = iXZ$, binary $(x\|z)$ form | Chapter 6 §D.2, §D.8 | D.2, D.3 |
| Global phase is invisible | Chapter 5 §D.4 | D.3 |
| Measuring in the X basis = $H$ then Z measurement | Chapter 5 §D.3 | D.3 |
| Pauli decomposition of a $2\times2$ matrix ⭑ | Chapter 6 §D.9 | D.5 ⭑ |
| Why noise limits circuit size ("0.97 per CNOT") | QFF P2 §5.1 (motivation only) | C |
| Outer products $\lvert\psi\rangle\langle\phi\rvert$ | QFF P1 §2.5 | D.5 ⭑ |

The QFF notes do **not** define depolarizing noise (see the QFF mapping, "Notation"), so everything about
channels here is new material.

## C. Motivation and intuition

QFF P2 §5.1 makes the basic point: every real operation is a little wrong. A gate rotates by slightly the wrong
angle, a measurement sometimes reports the wrong bit, and a qubit slowly loses its state to its surroundings. If
each CNOT works with probability 0.97, a circuit with 100 of them works with probability about
$0.97^{100} \approx 5\%$, which is the formula $1 - (1-p)^n$ of Chapter 1 in another form.

To *simulate* error correction we need something more precise than "a little wrong": a rule that says which
errors happen and how often. Such a rule is a **noise model**. Two facts about noise models frame the whole
project.

1. **A noise model is a choice, not a measurement.** Every result in this repository is conditional on the
   model used (`docs/noise_models.md` states this at the top: "None of it is a measurement of real hardware").
   When you read "the logical error rate is $X$", always ask "under which noise model?".
2. **The project uses Pauli noise only.** Every error is a random Pauli string: with some probability nothing
   happens, otherwise $X$, $Y$ or $Z$ hits some qubits. That is a strong simplification (real errors include
   small rotations, leakage, drifts), but it is the standard starting point, and Chapter 9 §9.6 explains why
   it is more general than it looks: a code that corrects $X$, $Y$ and $Z$ also corrects every other
   single-qubit error.

Pauli noise has one huge practical advantage: we can simulate it by **sampling**. For each shot, draw a random
Pauli for each qubit, apply it, run the decoder, record success or failure. That is the Monte Carlo method of
Chapter 1, and every experiment in Phases 3–10 works this way.

## D. Formal theory

### D.1 What a quantum error is, in this project

**Definition (for this book).** A *quantum error* is an unwanted operation applied to the qubits. A *Pauli error*
on $n$ qubits is a Pauli string $E$ (Chapter 6 §D.4) applied to the state: $|\psi\rangle \mapsto E|\psi\rangle$. A
*noise model* says, for every place in a computation where errors can happen, which Pauli strings occur and with
which probabilities.

Three remarks.

- **Errors are random, the operations are not.** Each individual error $X$, $Z$, … is a perfectly definite,
  reversible operation (it is unitary; Chapter 6 §D.1). What is uncertain is *which* one happened. That is why a
  known error could simply be undone, and why the real difficulty is *finding out* which error happened without
  measuring the data: the job of the syndrome.
- **Global phases do not matter for errors.** $Y$ and $XZ$ differ by the factor $i$, so they are the same
  physical error (Chapter 6 §D.2). The repository therefore stores a single-qubit error as one of four letters
  $I, X, Y, Z$ (integer codes 0, 1, 2, 3), with no phase.
- **Real noise is broader.** Over-rotations, amplitude damping (a $|1\rangle$ decaying to $|0\rangle$) and leakage
  out of the two qubit levels are not Pauli errors (ESTABLISHED). The repository does not model them;
  `docs/noise_models.md` ("Limits of this noise description") lists this as a limitation.

### D.2 Pauli channels

**Definition.** A **single-qubit Pauli channel** applies $I$, $X$, $Y$ or $Z$ with probabilities
$p_I, p_X, p_Y, p_Z$, where $p_I + p_X + p_Y + p_Z = 1$. The repository stores a channel as exactly this
probability table, a Python dictionary in the fixed order I, X, Y, Z:

```python
noise.bit_flip(0.1)        # {"I": 0.9, "X": 0.1, "Y": 0.0, "Z": 0.0}
noise.depolarizing(0.3)    # {"I": 0.7, "X": 0.1, "Y": 0.1, "Z": 0.1}   (up to rounding in the last digit)
noise.pauli_channel(p_x=0.1, p_y=0.05, p_z=0.2)   # I gets 1 - 0.35 = 0.65
```

The three named channels used in the project:

| Channel | $p_X$ | $p_Y$ | $p_Z$ | $p_I$ | Models |
|---|---|---|---|---|---|
| bit flip($p$) | $p$ | 0 | 0 | $1-p$ | the classical BSC of Chapter 1, on a qubit |
| phase flip($p$) | 0 | 0 | $p$ | $1-p$ | the error with no classical counterpart (Chapter 5 §D.4) |
| depolarizing($p$) | $p/3$ | $p/3$ | $p/3$ | $1-p$ | "something went wrong, no direction preferred" |

**The depolarizing convention (important).** In this repository, the parameter $p$ of depolarizing($p$) is the
**probability that some error happens**; the three errors then share it equally, $p/3$ each
(`src/qec/noise.py`, module docstring: "CONVENTION for depolarizing(p)"). This is the convention Stim uses for
`DEPOLARIZE1` (`docs/noise_models.md` quotes Stim's help text). Other books parametrise the same channel
differently; §D.5 gives the conversion. Whenever you compare a number from this project with a number from a
paper, check the convention first.

**Why depolarizing noise is the default.** It treats $X$, $Y$ and $Z$ symmetrically, so it does not favour any
code that happens to be good against one kind of error. That makes it a fair, if crude, benchmark, and it is the
noise used in Phases 4, 5, 8, 9 and 10. It has one feature that turns out to matter a great deal (§D.6): a
single event, $Y$, carries both a bit flip and a phase flip.

### D.3 Which errors flip which measurements

A measurement does not see an error directly; it sees whether its outcome changed. So the first useful question
about any error is: *which measurements does it flip?*

**Z-basis readout (prepare $|0\rangle$, measure 0/1).** Apply each Pauli to $|0\rangle$:

$$
I|0\rangle = |0\rangle,\qquad X|0\rangle = |1\rangle,\qquad Y|0\rangle = i|1\rangle,\qquad Z|0\rangle = |0\rangle .
$$

$X$ and $Y$ turn the outcome 0 into 1 (the factor $i$ in $Y|0\rangle$ is a global phase and changes no
probability). $Z$ changes nothing visible.

**X-basis readout (prepare $|+\rangle$, measure $\pm$, i.e. apply $H$ then measure 0/1).**

$$
I|+\rangle = |+\rangle,\qquad X|+\rangle = |+\rangle,\qquad Y|+\rangle = -i|-\rangle,\qquad Z|+\rangle = |-\rangle .
$$

(Check $Y|+\rangle$: $\frac{1}{\sqrt2}(Y|0\rangle + Y|1\rangle) = \frac{1}{\sqrt2}(i|1\rangle - i|0\rangle) = -i\cdot\frac{1}{\sqrt2}(|0\rangle - |1\rangle)$.)
Here $Z$ and $Y$ flip the outcome, and $X$ does nothing visible.

**The rule (DERIVED; tested in `tests/test_noise.py::test_which_paulis_flip_which_measurement`).**

$$
\boxed{\text{a 0/1 readout is flipped by the bit-flip part } (X \text{ or } Y);\quad
\text{a } \pm \text{ readout is flipped by the phase-flip part } (Z \text{ or } Y).} \tag{7.1}
$$

In the binary form of Chapter 6 §D.8: a Z-basis readout sees the $x$ bit, an X-basis readout sees the $z$ bit. The
repository's helpers are named accordingly: `noise.has_x(codes)` is 1 for X or Y, `noise.has_z(codes)` is 1 for
Z or Y.

**Flip probabilities.** Add the probabilities of the errors that flip each readout:

$$
\Pr(\text{0/1 flips}) = p_X + p_Y, \qquad \Pr(\pm \text{ flips}) = p_Z + p_Y. \tag{7.2}
$$

| Channel | 0/1 readout flips | $\pm$ readout flips |
|---|---|---|
| bit flip($p$) | $p$ | 0 |
| phase flip($p$) | 0 | $p$ |
| depolarizing($p$) | $p/3 + p/3 = \mathbf{2p/3}$ | $p/3 + p/3 = \mathbf{2p/3}$ |

The last row is the single most common source of mistakes with this project. **Depolarizing($p$) flips a given
readout with probability $2p/3$, not $p$**, because one of the three errors ($Z$ for a 0/1 readout, $X$ for a
$\pm$ readout) is invisible to it. The test suite contains a *negative control* that checks the wrong answer is
rejected: `test_negative_control_depolarizing_does_not_flip_with_probability_p` samples 200,000 shots at $p = 0.3$
and requires the flip count to be consistent with $0.2$ and inconsistent with $0.3$.

### D.4 Sampling errors on many qubits, and error weights

**Independent noise.** In the simplest model (code capacity, §D.7), each of $n$ qubits independently suffers an
error from the same single-qubit channel. By the product rule for independent events (Chapter 1, (1.1)), the
probability of a whole error pattern is the product of the per-qubit probabilities. For depolarizing($p$) on three
qubits:

$$
\Pr(\texttt{XIZ}) = \frac p3\cdot(1-p)\cdot\frac p3, \qquad\text{e.g. } p = 0.1:\ \ \frac{0.1}{3}\cdot 0.9\cdot\frac{0.1}{3} = 0.001.
$$

In general, a specific pattern of weight $w$ (Chapter 6 §D.4) on $n$ qubits has probability

$$
\Pr(\text{a given weight-}w\text{ pattern}) = \left(\frac p3\right)^w (1-p)^{n-w}, \tag{7.3}
$$

and there are $\binom nw 3^w$ such patterns (choose the $w$ positions, then one of 3 letters at each). The
total over all weights is $\sum_w\binom nw 3^w = 4^n$, the number of Pauli strings (Exercise 7.8).

**Error weight is binomial.** Each qubit is hit (by *some* error) with probability $p$, independently, so the
number of hit qubits $W$ is Binomial($n, p$), exactly as for bit flips in Chapter 1:

$$
\Pr(W = w) = \binom nw 3^w\left(\frac p3\right)^w(1-p)^{n-w} = \binom nw p^w(1-p)^{n-w}. \tag{7.4}
$$

(The $3^w$ and the $(1/3)^w$ cancel.) So everything from Chapters 1–2 about weights carries over; what is new is
that *which* letters occur matters for whether a code fails (Example 7.2).

**How the repository samples.** `noise.sample_codes(channel, shape, rng)` draws an integer array of the given
shape, each entry independently from the channel's table (0 = I, 1 = X, 2 = Y, 3 = Z for a single-qubit channel).
With `shape = (shots, n)` it returns one row per shot and one column per qubit:

```python
probabilities = np.array(list(channel.values()), dtype=float)      # [p_I, p_X, p_Y, p_Z]
codes = rng.choice(probabilities.size, size=shape, p=probabilities / probabilities.sum())
```

Independence across qubits and shots comes from drawing every entry separately
(`test_errors_on_different_qubits_are_independent`). That one line, plus a fast rule for "does this pattern
defeat the code?", is the core of the Phase 4 and Phase 5 experiments (Chapter 10).

### D.5 ⭑ Exact averaging: density matrices (optional on first reading)

Sampling gives a different Pauli in each shot. Sometimes we want the *average* effect of a channel, exactly,
without sampling. That needs one new object.

**Why a state vector is not enough.** Suppose a qubit is $|0\rangle$ with probability $\frac12$ and $|1\rangle$ with
probability $\frac12$, because a bit-flip channel with $p = \frac12$ acted on $|0\rangle$. This is *not* the state
$|+\rangle = (|0\rangle + |1\rangle)/\sqrt2$: measured in the X basis, $|+\rangle$ gives $+$ with certainty, while the 50/50
mixture gives $\pm$ with probability $\frac12$ each. A random mixture of states ("we don't know which") is a
different thing from a superposition ("both, coherently").

**Density matrix.** For a pure state, $\rho = |\psi\rangle\langle\psi|$, the outer product (QFF P1 §2.5): the
$2\times2$ matrix with entries $\rho_{jk} = \psi_j\overline{\psi_k}$. For a mixture "state $|\psi_k\rangle$ with
probability $q_k$", $\rho = \sum_k q_k|\psi_k\rangle\langle\psi_k|$. Examples (verified):

$$
|0\rangle\langle0| = \begin{pmatrix}1&0\\0&0\end{pmatrix},\quad
|+\rangle\langle+| = \begin{pmatrix}\frac12&\frac12\\\frac12&\frac12\end{pmatrix},\quad
\tfrac12|0\rangle\langle0| + \tfrac12|1\rangle\langle1| = \begin{pmatrix}\frac12&0\\0&\frac12\end{pmatrix} = \frac I2 .
$$

The diagonal holds the Z-basis probabilities; the off-diagonal entries record the coherence that distinguishes
$|+\rangle$ from the 50/50 mixture. $I/2$ is called the **maximally mixed state**: it gives 50/50 results in *every*
basis (the 50/50 mixture of $|+\rangle$ and $|-\rangle$ is also $I/2$).

**A channel on a density matrix.** If error $P$ happens with probability $p_P$, the state is $P|\psi\rangle$ with
probability $p_P$, so

$$
\rho \;\mapsto\; \sum_{P\in\{I,X,Y,Z\}} p_P\, P\rho P^\dagger . \tag{7.5}
$$

This is `noise.apply_channel(rho, channel, qubits)`. The matrices $\sqrt{p_P}\,P$ are called the channel's
**Kraus operators** (`noise.kraus_operators`); they satisfy $\sum_P (\sqrt{p_P}P)^\dagger(\sqrt{p_P}P) = \sum_P p_P I = I$,
which guarantees that probabilities still add up to 1.

**Depolarizing noise is "replace by $I/2$".** One identity does all the work:

$$
\sum_{P\in\{I,X,Y,Z\}} P M P = 2\operatorname{tr}(M)\, I \quad\text{for every } 2\times2 \text{ matrix } M. \tag{7.6}
$$

*Proof (DERIVED, using Chapter 6).* Write $M = c_I I + c_X X + c_Y Y + c_Z Z$ (Chapter 6 (6.15)). For a fixed
non-identity $Q$, the four conjugates $PQP$ are: $IQI = Q$, $QQQ = Q$, and $-Q$ for the two Paulis that
anticommute with $Q$ (since $PQP = -QPP = -Q$). They sum to $Q + Q - Q - Q = 0$. For $Q = I$ they sum to $4I$. So
$\sum_P PMP = 4c_I I$, and $c_I = \operatorname{tr}(M)/2$ (the trace of $X, Y, Z$ is 0, of $I$ is 2). ∎

For a density matrix, $\operatorname{tr}\rho = 1$, so $X\rho X + Y\rho Y + Z\rho Z = 2I - \rho$. Then

$$
\text{depolarizing}(p):\quad (1-p)\rho + \frac p3(2I - \rho) = \Big(1 - \frac{4p}{3}\Big)\rho + \frac{4p}{3}\cdot\frac I2 . \tag{7.7}
$$

Read it as: **with probability $\lambda = 4p/3$ the state is replaced by the maximally mixed state; otherwise it is
left alone.** (`docs/noise_models.md` calls this parameter $L$.) Consequences:

- At $p = 3/4$ ($\lambda = 1$) every input becomes $I/2$: **maximal mixing happens at $p = 3/4$, not at $p = 1$.**
  This matches Stim's documentation of `DEPOLARIZE1` ("maximal mixing occurs when the probability parameter is set
  to 75%", quoted in `docs/noise_models.md`).
- Many textbooks write the depolarizing channel as $(1-\lambda)\rho + \lambda I/2$. Their parameter is our
  $\lambda = 4p/3$, so their $\lambda$ corresponds to our $p = 3\lambda/4$. (Which convention a given textbook uses
  is UNVERIFIED here; check each source.)

**Bloch-vector picture.** The expectation values $(\langle X\rangle, \langle Y\rangle, \langle Z\rangle)$ of a qubit
(its Bloch vector, QFF P1 §4) shrink under noise. For bit flip($p$): $\langle Z\rangle \mapsto (1-p)\langle Z\rangle + p\langle XZX\rangle = (1-p)\langle Z\rangle - p\langle Z\rangle = (1-2p)\langle Z\rangle$,
using $XZX = -Z$. In general, if a readout flips with probability $f$, the corresponding expectation value is
multiplied by $1 - 2f$. So the factors are:

| Channel | $\langle X\rangle$ | $\langle Y\rangle$ | $\langle Z\rangle$ |
|---|---|---|---|
| bit flip($p$) | 1 | $1-2p$ | $1-2p$ |
| phase flip($p$) | $1-2p$ | $1-2p$ | 1 |
| depolarizing($p$) | $1 - \frac{4p}{3}$ | $1 - \frac{4p}{3}$ | $1-\frac{4p}{3}$ |

(Tested in `tests/test_noise.py::test_bloch_vector_shrink_factors`; for depolarizing, $f = 2p/3$ gives
$1 - 4p/3$, consistent with (7.7).)

**Sampling and averaging agree.** Averaging $P\rho P^\dagger$ over many sampled Paulis approaches (7.5). With
100,000 samples of depolarizing(0.3) the largest entry-wise difference was 0.0004 (verified;
`test_averaging_over_random_paulis_is_the_channel` is the repository's own version). This is the justification
for the whole sampling approach: it is exact *on average* for Pauli channels.

### D.6 Correlated errors: two-qubit depolarizing noise, and the hidden link inside $Y$

**Two-qubit depolarizing($p$).** A faulty two-qubit gate (a CNOT) is modelled by: with probability $p$, apply one
of the 15 non-identity two-qubit Pauli strings (`XI`, `IX`, `XX`, …, `ZZ`), each with probability $p/15$
(`noise.two_qubit_depolarizing`; Stim's `DEPOLARIZE2`). Two facts:

1. **Each qubit alone sees depolarizing($4p/5$).** Fix qubit 0 and the letter X: the pairs `XI`, `XX`, `XY`, `XZ`
   put an X there, 4 pairs of probability $p/15$ each, total $4p/15 = (4p/5)/3$. The same for Y and Z. So the
   marginal (`noise.marginal`) is depolarizing with parameter $4p/5$. (DERIVED; tested.)
2. **The two qubits are not independent.** At $p = 0.15$: the channel gives $\Pr(\texttt{XX}) = p/15 = 0.01$. Two
   *independent* depolarizing($4p/5$) channels with the same marginals would give $(4p/15)^2 = 0.0016$, six times
   less. Likewise "both qubits hit" has probability $9p/15 = 0.09$ (the 9 pairs with no `I`) versus
   $(4p/5)^2 = 0.0144$. (Verified; `test_two_qubit_depolarizing_is_not_two_independent_channels`.)

So a *single* fault can produce a weight-2 error, with probability of order $p$ rather than $p^2$. Combined with
the CNOT spreading of Chapter 6 §D.7, this is why circuit-level noise is harder for codes than independent noise.
At $p = 15/16$ all 16 two-qubit Paulis are equally likely and every state becomes $I/4$ (Stim: "93.75%").

**The link inside a single depolarizing error.** Look at one qubit under depolarizing($p$) and ask two yes/no
questions: does the error have an X part? does it have a Z part?

$$
\Pr(X\text{ part}) = p_X + p_Y = \tfrac{2p}{3},\qquad \Pr(Z\text{ part}) = p_Z + p_Y = \tfrac{2p}{3},\qquad
\Pr(\text{both}) = p_Y = \tfrac p3 .
$$

If the two parts were independent, $\Pr(\text{both})$ would be $(2p/3)^2 = 4p^2/9$. At $p = 0.03$: $p/3 = 0.01$
against $4p^2/9 = 0.0004$, 25 times less. Equivalently, *given* that the error has an X part, it has a Z part with
probability $\frac{p/3}{2p/3} = \frac12$ under depolarizing noise, but only $2p/3 = 0.02$ if the parts were
independent. (Verified.) **Under depolarizing noise, seeing a bit flip makes a phase flip on the same qubit much
more likely, because both come from one $Y$.**

Why this matters for the project:
- Surface-code decoders usually split the problem into an "X part" and a "Z part" and decode them separately
  (Chapters 17–19). That throws away the link above.
- Phase 10's *correlated matching* tries to use it. To test whether any improvement really comes from the link,
  Phase 10 built a control noise model, **TWIN**: X parts and Z parts independent, each with probability $2p/3$.
  TWIN has exactly the same marginals as depolarizing noise (**DEP**), but no link (`docs/noise_models.md`, "Two
  reduced models used only in Phase 10"). A decoder that gains from the link must gain in DEP and gain nothing in
  TWIN, which is what E10.3 observed (SIMULATED; Chapter 24 analyses it).

### D.7 Three levels of noise model

Where errors are allowed to happen matters as much as which errors happen. The project uses three levels
(`docs/noise_models.md`, the source for this section):

| Level | What can fail | What is assumed perfect | Consequence | Used in |
|---|---|---|---|---|
| **Code capacity** | each data qubit, once (independent channel) | encoding, gates, syndrome measurement | one round of checks is enough | Phases 1 (classical form), 4, 5, 8 |
| **Phenomenological** | data qubits before every round; each syndrome bit is wrong with some probability | the measurement circuit (errors do not spread) | checks must be repeated; the decoder works on the whole history | not required by any phase; Phase 10's DEP and TWIN are close to it |
| **Circuit level** | every gate (1- and 2-qubit depolarizing), reset, measurement, plus data noise each round | nothing | errors spread through CNOTs; a single fault can cause several errors | Phases 7, 9, 10 |

In Stim's generated surface-code circuits (Phases 7, 9, 10), circuit-level noise is set by four arguments, which
the repository sets all equal to $p$: `after_clifford_depolarization`, `before_round_data_depolarization`,
`before_measure_flip_probability`, `after_reset_flip_probability`. What each adds to the circuit is tabulated in
`docs/noise_models.md`; Chapter 20 studies them.

**Why the level matters.** A more detailed model has more ways to fail, so the same code does worse, and
thresholds (Chapter 22) are lower. Threshold numbers are therefore only comparable *within* one level and one
convention. `docs/noise_models.md` lists recalled literature values (about 10%, 3%, 0.5–1% for the three levels)
and marks them **UNVERIFIED**; open question A2 asks you to check them. Do not quote them as facts.

### D.8 Experiment E3.1: do the samplers produce the rates the theory predicts?

E3.1 is the first experiment in the project that involves qubits. It contains no code and no decoder; it checks
the *noise machinery* itself. All details below are from `logs/experiment_log.md` (entry E3.1) and the raw data
in `results/phase3_channel_statistics.csv`, re-read on 2026-11-25.

**Plan (fixed before the run).**

| Item | Value |
|---|---|
| Channels | bit flip, phase flip, depolarizing |
| Tests | "Z": prepare $\lvert0\rangle$, apply the sampled Pauli, measure 0/1. "X": prepare $\lvert+\rangle$, apply it, measure $\pm$. A flip = wrong outcome |
| Theory (DERIVED, §D.3) | bit flip: $p$ (Z test), 0 (X test); phase flip: 0, $p$; depolarizing: $2p/3$, $2p/3$ |
| $p$ values | 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5 |
| Counts | 3 channels × 7 values × 2 tests = 42 counts of 1,000,000 shots each |
| Uncertainty | 95% Wilson interval per count (Chapter 1) |
| Agreement rule | a count *disagrees* if its exact two-sided binomial p-value is below $0.01/42 = 2.38\times10^{-4}$ (a Bonferroni correction, Chapter 10 §10.4); PASS = no count disagrees |
| Seeds | 20261111; each count has its own generator `default_rng([seed, 3, channel, p, test])` |

**A shortcut, stated in the log.** Shots are not pushed through the statevector simulator. Each sampled Pauli is
turned into flip/no-flip with rule (7.1). That is legitimate because the rule is checked exactly against the
simulator (`test_which_paulis_flip_which_measurement`), and a slower end-to-end test (5,000 shots through the
simulator) agrees (`test_end_to_end_through_the_statevector_simulator`).

**Result (SIMULATED, commit `4abdf21`, clean tree, 42,000,000 shots).** PASS by the pre-registered rule:

- The 14 counts whose theory value is 0 (bit flip in the X test, phase flip in the Z test) were exactly 0.
- Of the 28 counts with a random outcome, none disagrees. The smallest p-value is 0.0088 (bit flip, $p = 0.5$,
  Z test: 498,690 flips against 500,000 expected), well above $2.38\times10^{-4}$.
- **But 4 of the 28 Wilson intervals miss the theory value**, where about $28\times0.05 = 1.4$ would be expected.
  The misses are: bit flip $p = 0.02$ (Z), bit flip $p = 0.5$ (Z), phase flip $p = 0.3$ (X), depolarizing
  $p = 0.1$ (X). The binomial probability of 4 or more misses out of 28 is 4.9%. The pre-registered follow-up
  trigger was 1%, so this run on its own asked for no rerun.

**The figure** (`figures/phase3_channel_statistics.png`). Top row: flip fraction against $p$. Left panel is the Z
test, right panel the X test; lines are theory, dots simulation. You can read off §D.3 directly: in the left
panel the bit-flip line has slope 1, depolarizing has slope $2/3$, and phase flip lies on 0; in the right panel the
roles of bit flip and phase flip swap. Bottom row: the difference simulation − theory in units of the standard
error; about 95% of the dots should fall in the shaded band $[-2, 2]$. Four dots lie outside it: bit flip
$p = 0.02$ ($+2.3$) and $p = 0.5$ ($-2.6$) on the left, phase flip $p = 0.3$ ($-2.3$) and depolarizing $p = 0.1$ ($+2.2$,
just outside) on the right. (Values recomputed from the CSV; verified.) These are the four interval misses.

**Caveat 2 and experiment E3.2: what a careful experimenter does next.** Looking *across* runs, E1.1 and E3.1
together had 9 misses in 64 intervals (chance of 9 or more: 0.44%), and all runs up to then had 12 in 106
(0.68%). (Both tail probabilities re-computed; verified.) No single run had tripped its rule, but together this
looked too unusual to dismiss. So an unplanned calibration experiment, **E3.2**, was designed *before* being run,
with its own pass rules: each of three samplers was run 2000 times and its scatter compared with the binomial
prediction. Result (SIMULATED): CALIBRATED; 300 of 6,000 intervals missed, exactly 5.0%. The earlier excess was
attributed to chance, with independent evidence rather than by assumption. Chapter 10 §10.6 and Chapter 21 return
to this way of handling a suspicious result.

**What E3.1 does and does not show.**
- It **does** show that `noise.sample_codes` with the three channels produces flip rates consistent with the
  derived theory: every count is within 2.7 standard errors of it (the largest absolute difference is 0.0013, at
  $p = 0.5$ where one standard error is 0.0005), and the $2p/3$ rule (not $p$) is right.
- It is a test of **software**, not of physics: the "theory" is the definition of the model, so agreement means
  the code implements the model, nothing about real qubits.
- It does not test multi-qubit noise, correlations, or anything involving a code; those come in E4.1 onward.

## E. Worked examples

### Example 7.1 (introductory): one qubit under depolarizing(0.3)

Table: $p_I = 0.7$, $p_X = p_Y = p_Z = 0.1$.
- Probability that *some* error happens: $0.3$.
- A 0/1 readout of $|0\rangle$ flips with probability $p_X + p_Y = 0.2$; a $\pm$ readout of $|+\rangle$ flips with
  probability $p_Z + p_Y = 0.2$.
- ⭑ The density matrix after the channel, starting from $|0\rangle$: by (7.7) with $\lambda = 0.4$,
  $0.6|0\rangle\langle0| + 0.4\cdot\frac I2 = \begin{pmatrix}0.8&0\\0&0.2\end{pmatrix}$. The diagonal confirms the
  flip probability 0.2. (Also $\operatorname{diag}(1 - 2p/3, 2p/3)$, the form in
  `test_depolarizing_on_zero_flips_with_probability_two_thirds_p`.)
- $\langle Z\rangle$ shrinks from 1 to $1 - 4(0.3)/3 = 0.6$.

### Example 7.2 (project-related): three qubits under depolarizing(0.1), and a preview of Chapter 8

Error weights by (7.4) at $p = 0.1$, $n = 3$:

| weight $w$ | number of patterns $\binom3w3^w$ | probability of one pattern $(p/3)^w(1-p)^{3-w}$ | $\Pr(W = w)$ |
|---|---|---|---|
| 0 | 1 | 0.729 | 0.729 |
| 1 | 9 | 0.0270 | 0.243 |
| 2 | 27 | 0.001 ($= 0.9/900$) | 0.027 |
| 3 | 27 | $3.7\times10^{-5}$ | 0.001 |

(Verified, also by brute force over all 64 three-qubit Pauli strings.)

*Preview.* Chapter 6, Example 6.2 showed that the three-qubit code cannot see $Z$ errors. Counting with the
repository (`codes.three_qubit_code().is_logical_error` over all 64 strings) gives the number of patterns of each
weight that end in a logical error: **0, 6, 18, 24** (verified). Weighting each count by (7.3),

$$
P_L(0.1) = 6\cdot\tfrac{0.1}{3}\cdot0.9^2 + 18\left(\tfrac{0.1}{3}\right)^2\cdot0.9 + 24\left(\tfrac{0.1}{3}\right)^3
= 0.162 + 0.018 + 0.000889 = 0.1809 .
$$

The leading term is *linear* in $p$ (6 of the 9 single-qubit errors already fail). Chapter 8 §8.7 explains which
six, and compares this with an unprotected qubit; Chapter 10 §10.1 turns the counting into the general exact
formula.

### Example 7.3 (project-related): one bad CNOT

A CNOT is followed by two-qubit depolarizing($p$) with $p = 0.15$ (large, to make the numbers easy).
- Each qubit separately has an error with probability $4p/5 = 0.12$.
- Both qubits have an error with probability $9p/15 = 0.09$. If the qubits were independent with the same
  marginals this would be $0.12^2 = 0.0144$.
- The specific error `XX` has probability $0.01$, against $0.0016$ for independent qubits.

So a model that replaced each two-qubit fault with two independent single-qubit faults would underestimate
weight-2 errors by a factor of about 6 here, and by more at small $p$ (the ratio is $9p/15$ against $(4p/5)^2$, i.e.
$15/(16p)$, which grows as $p$ shrinks). This is one of the reasons Phase 9 uses Stim's full circuit-level model
rather than independent noise.

### Example 7.4 (computational): sampling with the repository, and the $2p/3$ check

Run from the repository root with the virtual environment active (real output, seed 2026, run on 2026-11-25):

```python
import numpy as np
from qec import noise, stats

rng = np.random.default_rng(2026)
codes = noise.sample_codes(noise.depolarizing(0.3), 10_000, rng)   # one Pauli per shot: 0=I, 1=X, 2=Y, 3=Z
print(np.bincount(codes, minlength=4))                              # [6930 1033  960 1077]
flips = int(noise.has_x(codes).sum())                               # X or Y flips the 0/1 readout of |0>
low, high = stats.wilson_interval(flips, 10_000)
print(flips, flips / 10_000, round(low, 4), round(high, 4))         # 1993 0.1993 0.1916 0.2072
```

The 95% Wilson interval $[0.1916, 0.2072]$ contains the theory value $2p/3 = 0.2$ and excludes the mistaken value
$p = 0.3$ by a wide margin. Notice also the counts of each letter: about 7,000 I and about 1,000 each of X, Y, Z, as
the table says.

### Example 7.5 (project-related): one row of E3.1, read carefully

Row: depolarizing, $p = 0.1$, X test. Theory $2p/3 = 0.0\overline{6}$. Observed 67,214 flips in $10^6$ shots, rate
0.067214, Wilson interval $[0.06672, 0.06771]$.
- The standard error at the theory value is $\sqrt{0.0667\times0.9333/10^6} = 0.000249$. The observation is
  $(0.067214 - 0.066667)/0.000249 \approx 2.2$ standard errors high.
- So the 95% interval just misses 0.06667: an "interval miss".
- The exact two-sided p-value is 0.029 (0.0285 unrounded; recomputed with `stats.binomial_two_sided_p_value`).
  The agreement threshold was $2.38\times10^{-4}$, so the count does **not** disagree.

Lesson: "the interval misses the theory" and "the count disagrees with the theory" are different statements. With
42 counts, a few 95% misses are expected by chance; that is exactly why the agreement rule used a much stricter,
Bonferroni-corrected threshold. Chapter 10 §10.4 explains the reasoning; Chapter 21 treats it properly.

## F. Visual summary

```
 ONE QUBIT, ONE SHOT                      WHAT EACH READOUT SEES
   draw P from {I: 1-p, X: p/3,             0/1 readout  (|0>):  flipped by X, Y   → 2p/3
                Y: p/3, Z: p/3}             ± readout    (|+>):  flipped by Z, Y   → 2p/3
   apply P to the qubit                     Y is the only error both readouts see

 MANY QUBITS (code capacity)              EXACT AVERAGE ⭑
   independent draw per qubit               ρ → Σ_P p_P P ρ P†
   Pr(pattern of weight w)                  depolarizing(p) = (1 − 4p/3) ρ + (4p/3) I/2
      = (p/3)^w (1 − p)^(n − w)             fully mixed at p = 3/4
   weight W ~ Binomial(n, p)

 CORRELATIONS                             LEVELS OF NOISE MODEL
   two-qubit depolarizing: one fault,       code capacity  ⊂  phenomenological  ⊂  circuit level
     two qubits hit with prob ~ 9p/15       (data once)       (+ wrong syndrome     (+ every gate, reset,
   one-qubit depolarizing: X part and                           bits, many rounds)    measurement; spreading)
     Z part linked through Y (DEP vs TWIN)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Channel tables | `noise.pauli_channel`, `bit_flip`, `phase_flip`, `depolarizing`, `two_qubit_depolarizing` | dicts in order I, X, Y, Z |
| Independent channels on separate qubits; marginals | `noise.tensor`, `noise.marginal` | used to test correlations |
| Kraus operators, density matrices, exact action | `noise.kraus_operators`, `density_matrix`, `apply_channel`, `bloch_vector` | (7.5) |
| Sampling | `noise.sample_codes(channel, shape, rng)` | codes 0–3 = I, X, Y, Z |
| What flips what | `noise.has_x`, `noise.has_z`, `noise.codes_to_label` | rule (7.1) |
| Noise-model definitions and the levels | `docs/noise_models.md` | the source of §D.7 |
| TWIN control model | `surface.uncorrelated_twin` (`src/qec/surface.py`) | Phase 10; §D.6 |
| Tests | `tests/test_noise.py` (tables, Kraus completeness, $2p/3$, Bloch factors, mixing form, two-qubit marginals and correlations, sampled frequencies, independence, end-to-end, negative control) | |
| Experiment E3.1 | `scripts/phase3_channel_statistics.py`; `results/phase3_channel_statistics.csv` and `.json`; `figures/phase3_channel_statistics.png` | §D.8 |
| Experiment E3.2 | `scripts/phase3_calibration.py`; `results/phase3_calibration.csv` and `.json`; `figures/phase3_calibration.png` | §D.8 |

**Annotated `apply_channel`** (§D.5 in code):

```python
n = sv.num_qubits(rho[0])                         # rho is 2^n x 2^n; one row has 2^n entries
result = np.zeros_like(rho)
for label, probability in channel.items():        # e.g. ("X", 0.1)
    if probability > 0:
        full = sv.operator_on(pauli.pauli_matrix(label), qubits, n)   # the Pauli on the chosen qubits
        result += probability * full @ rho @ full.conj().T            # p_P · P rho P^dagger, eq. (7.5)
return result
```

Algorithmic purpose: compute the *exact* average over all errors, which costs $4^k$ terms for a $k$-qubit channel and
$2^n\times2^n$ matrices, so it is only usable for small $n$. Scientific purpose: it is the reference against which the
fast sampled route is tested (`test_averaging_over_random_paulis_is_the_channel`). The experiments themselves always
use sampling.

## H. Common misconceptions

1. **"Depolarizing($p$) flips a measurement with probability $p$."** It flips a given readout with probability
   $2p/3$ (§D.3). The repository has a test to make sure nobody makes this mistake (the negative control).
2. **"Depolarizing($p$) at $p = 1$ is complete randomness."** In this convention, complete mixing is at $p = 3/4$.
   At $p = 1$ an error *certainly* happens, which is not the same as "no information left".
3. **"$p$ means the same thing in every paper."** Different conventions differ by a factor $4/3$ (§D.5). Check before
   comparing numbers.
4. **"A 50/50 mixture of $|0\rangle$ and $|1\rangle$ is $|+\rangle$."** One is a mixture, the other a superposition; the X
   basis tells them apart (§D.5).
5. **"Two-qubit depolarizing noise is two single-qubit channels."** It produces weight-2 errors far more often (§D.6).
6. **"X and Z errors are independent under depolarizing noise."** They are linked through $Y$ (§D.6). The TWIN model
   exists precisely to remove that link.
7. **"E3.1 shows the noise model is realistic."** E3.1 tests that the *code implements the model*. It says nothing
   about real hardware.
8. **"An interval that misses the theory means a bug."** At 95% confidence, about 1 in 20 intervals miss by chance.
   Decide in advance what counts as disagreement (Example 7.5).

## I. Exercises

Solutions: [solutions/ch07_solutions.md](solutions/ch07_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**7.1** In two or three sentences, explain to a classmate why depolarizing($p$) flips a 0/1 readout with
probability $2p/3$.

**7.2** Explain the difference between code-capacity and circuit-level noise in your own words, and give one
physical reason why a real device needs the second.

**7.3** In E3.1, why is the phase-flip count in the Z test exactly 0 at every $p$, even with a million shots?

**7.4** Is two-qubit depolarizing($p$) on a pair of qubits the same as single-qubit depolarizing($4p/5$) on each
qubit independently? Give a number that shows the difference.

### Mathematical and computational

**7.5** For the general Pauli channel $(p_X, p_Y, p_Z)$, find the flip probability of a 0/1 readout of $|0\rangle$ and
of a $\pm$ readout of $|+\rangle$. Evaluate for $(0.1, 0.05, 0.2)$.

**7.6** ⭑ Show that bit flip($p$) multiplies $\langle Y\rangle$ by $1-2p$ and leaves $\langle X\rangle$ unchanged. (Use
$XYX = -Y$ and $XXX = X$.)

**7.7** ⭑ Starting from $\rho = |0\rangle\langle0|$, compute depolarizing(3/4)$(\rho)$ term by term from (7.5) and show
that it equals $I/2$.

**7.8** Show that $\sum_{w=0}^{n}\binom nw3^w = 4^n$, and explain the identity by counting Pauli strings.

**7.9** For two-qubit depolarizing($p$), compute (a) the probability that qubit 0's error has an X part,
(b) the probability that both qubits' errors have X parts, and (c) the product of the two marginal probabilities.
Evaluate at $p = 0.15$. Are the X parts of the two qubits correlated?

**7.10** A paper writes the depolarizing channel as $(1-\lambda)\rho + \lambda I/2$ and uses $\lambda = 0.2$. What is
the repository's $p$ for the same channel? What $\lambda$ corresponds to Stim's `DEPOLARIZE1(0.75)`?

**7.11** ⭑ Prove identity (7.6) directly, for a general $M = \begin{pmatrix}a&b\\c&d\end{pmatrix}$, by computing
$XMX$, $YMY$, $ZMZ$.

### Project-related

**7.12** Open `results/phase3_channel_statistics.csv`. For the row "bit flip, 0.5, Z", recompute the rate and the
95% Wilson interval with `stats.wilson_interval`, and the p-value with `stats.binomial_two_sided_p_value`. Then
recompute, for the whole file, the number of interval misses among the 28 random-outcome rows and the binomial
probability of at least that many.

**7.13** E3.1 did not run shots through the statevector simulator. Write a short paragraph (as for a reviewer)
explaining why this shortcut is legitimate, naming the two tests that support it.

**7.14** In `docs/noise_models.md`, find the table of Stim's four noise arguments. For each argument, say which of
the three levels of §D.7 first needs it.

### Substantial independent exercise

**7.15** *DEP versus TWIN on one qubit.* Write your own script (repository functions allowed for sampling and
intervals) that, for $p \in \{0.01, 0.03, 0.1\}$ and $10^5$ shots each:
(a) samples single-qubit depolarizing($p$) errors and, separately, TWIN errors (an X part with probability $2p/3$
and, independently, a Z part with probability $2p/3$);
(b) estimates, for both models, $\Pr(X\text{ part})$, $\Pr(Z\text{ part})$ and $\Pr(\text{both})$ with Wilson intervals;
(c) shows in a table that the marginals agree between the models while $\Pr(\text{both})$ differs, and compares
every estimate with its exact value.
Fix the seeds and the pass rule ("every exact value inside its 99% interval") *before* running. Finish with three
sentences connecting the result to Phase 10's control experiment.

### Hints

- 7.1: which of $X$, $Y$, $Z$ change the outcome of measuring $|0\rangle$? (§D.3)
- 7.3: which Paulis does the phase-flip channel ever apply, and what do they do to $|0\rangle$?
- 7.4: compare $\Pr(\texttt{XX})$ or $\Pr(\text{both hit})$ in the two models.
- 7.7: $X|0\rangle\langle0|X = |1\rangle\langle1|$; what are $Y|0\rangle\langle0|Y^\dagger$ and $Z|0\rangle\langle0|Z$?
- 7.8: the binomial theorem $(a+b)^n$ with $a = 3$, $b = 1$.
- 7.9: list the pairs whose first letter is X or Y (8 of them).
- 7.11: $YMY$ needs care with the signs: $Y^\dagger = Y$, and $(-i)(i) = 1$.
- 7.12: the CSV has columns `count`, `shots`, `expected`, `inside_wilson`.
- 7.15: TWIN on one qubit is the Pauli channel with $p_Y = (2p/3)^2$ and $p_X = p_Z = (2p/3)(1 - 2p/3)$. Check this
  first.

## J. Chapter summary

**Main concepts.**
- The project's noise is Pauli noise: random Pauli strings, chosen by a noise model. All results are conditional on
  that model.
- Bit flip, phase flip, depolarizing; depolarizing($p$) means "some error with probability $p$, $p/3$ each".
- 0/1 readouts see the X part (X, Y); $\pm$ readouts see the Z part (Z, Y). Depolarizing flips each with $2p/3$.
- Under independent noise, pattern probabilities multiply; error weight is Binomial($n, p$).
- ⭑ Exact averages use density matrices; depolarizing($p$) = replace by $I/2$ with probability $4p/3$; full mixing at
  $p = 3/4$.
- Two-qubit depolarizing makes weight-2 errors likely; single-qubit depolarizing links X and Z parts through $Y$
  (the DEP/TWIN distinction of Phase 10).
- Code capacity ⊂ phenomenological ⊂ circuit level; numbers are comparable only within a level and a convention.
- E3.1 validated the samplers against the model (PASS); its interval misses led to E3.2 (CALIBRATED).

**Important formulas.** (7.1) the flip rule · (7.2) $\Pr(\text{flip}) = p_X + p_Y$ or $p_Z + p_Y$ ·
(7.3) $(p/3)^w(1-p)^{n-w}$ · (7.4) weight is binomial · (7.5) $\rho\mapsto\sum p_PP\rho P^\dagger$ ·
(7.6) $\sum_P PMP = 2\operatorname{tr}(M)I$ · (7.7) depolarizing as mixing.

**Connections.** Chapter 8 puts these errors on the three-qubit code; Chapter 10 turns (7.3) into the exact
logical-error formula of E4.1; Chapter 20 builds circuit-level noise in Stim; Chapter 24 uses DEP and TWIN.

**Readiness checklist.**
- [ ] I can write the table of depolarizing($p$) and explain the $p/3$ convention.
- [ ] I can derive $2p/3$ and explain the negative-control test.
- [ ] I can compute the probability of an error pattern and of an error weight on $n$ qubits.
- [ ] I can explain why DEP and TWIN have the same marginals but different joint probabilities.
- [ ] I can name the three levels of noise model and which phases use which.
- [ ] I can explain the E3.1 figure and why 4 interval misses did not mean a bug.

**Next:** Chapter 8 uses everything so far to build, measure and break the three-qubit bit-flip code.

## K. References

- QFF notes: P1 §2.5 (outer products), §4 (Bloch sphere); P2 §5.1 (noise, the $0.97^n$ example). Section titles
  checked against the files on 2026-11-25.
- Repository documents: `docs/noise_models.md` (levels, conventions, Stim's arguments, DEP/TWIN; written in
  Phase 3 and extended later), `logs/experiment_log.md` (entries E3.1, E3.2), `docs/study/phase3.md`.
- Stim's documentation of `DEPOLARIZE1` and `DEPOLARIZE2` (the 75% and 93.75% maximal-mixing statements are quoted
  in `docs/noise_models.md` from Stim 1.16.0's built-in help; not re-read for this chapter).
- M. A. Nielsen and I. L. Chuang (2010), Chapter 8 (quantum noise, density matrices, the depolarizing channel). The
  chapter location is recalled and the exact form of their depolarizing parameter is UNVERIFIED; check it against
  §D.5 before comparing.
- Dennis, Kitaev, Landahl and Preskill (2002), arXiv:quant-ph/0110143, and Fowler, Mariantoni, Martinis and Cleland
  (2012), arXiv:1208.0928, are the sources `docs/noise_models.md` names for the recalled threshold values. Both
  identifiers are recalled in that file and UNVERIFIED here.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch07.py` (53 checks, all PASS on 2026-11-25;
deterministic; output saved next to the script). The script reads E3.1's CSV and JSON directly, so every E3.1 number
above comes from the raw data, not from the log. One label in the draft script was wrong (it quoted
$P_L(0.1) = 0.1424$ for Example 7.2); recomputing by hand gave 0.1809, and the check was tightened to compare the
value itself.

| Item | How checked | Result |
|---|---|---|
| Channel tables | `noise.*` functions | PASS |
| Flip rule (7.1), flip probabilities (7.2), $2p/3$ | statevector + `has_x`/`has_z`; exact density matrices | PASS |
| (7.3), (7.4), Example 7.2 table | formula and brute force over 64 strings | PASS |
| Failing counts 0, 6, 18, 24 and $P_L(0.1) = 0.1809$ | `codes.three_qubit_code().is_logical_error` | PASS |
| Independence of sampled qubits | covariance on 200,000 shots | PASS |
| Density-matrix examples; (7.6); (7.7); $p = 3/4$; Bloch factors; Kraus completeness | random matrices and states | PASS |
| Sampled average → exact channel | 100,000 samples | PASS (max error 0.0004) |
| Two-qubit marginals and correlations; $15/16$ | `two_qubit_depolarizing`, `marginal`, `tensor` | PASS |
| DEP vs TWIN joint and conditional probabilities | exact | PASS |
| E3.1 counts, misses, p-values, tail probabilities 4.9%, 0.44%, 0.68% | CSV/JSON + `stats` + binomial tail | PASS |
| Example 7.4 output | run on 2026-11-25 (seed 2026) | as printed |
| Exercise answers 7.5, 7.7–7.12 | script | PASS |
| Figure description (the four dots outside $[-2, 2]$ and their values) | recomputed from the CSV; matches the image | PASS |
| Derivations of (7.6), (7.7), Bloch factors | by hand | DERIVED |
