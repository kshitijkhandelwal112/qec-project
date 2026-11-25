# Chapter 15. Stim's Language: Circuits, Noise, Detectors, Observables and Detector Error Models

*Volume II, Chapter 15. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 4–6 hours.
Target levels: L1 (explain what a detector, an observable and a detector error model are) and L3 (write a small Stim
circuit with detectors yourself, and read the generated surface-code circuit used in Phases 7–10).*

*Section numbering.* The syllabus outline numbers this chapter's topics 15.1–15.7; here they are D.1–D.7 in the same
order.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Read** a Stim circuit line by line: reset, gates, noise channels, measurements (`M`, `MR`, `MPP`), `TICK`,
   coordinates and `REPEAT` blocks.
2. **Use** the measurement record: say which measurement `rec[-k]` refers to at any point of a circuit.
3. **Define** a detector and a logical observable, explain why both are reported *relative to the noiseless circuit*, and
   write the detectors of a repetition-code memory experiment by hand.
4. **Derive** by hand which detectors a single fault fires (data error, measurement error), and the exact probability that a
   detector fires.
5. **Explain** the detector error model (DEM): the list of independent fault mechanisms with their probabilities, detectors and
   observable flips; how equal mechanisms are merged; what `decompose_errors=True` does and why matching decoders need it.
6. **Read** `stim.Circuit.generated("surface_code:rotated_memory_z", ...)` and the repository functions that inspect it
   (`surface.circuit_counts`, `detector_table`, `detection_probabilities`), and check its sizes: $r(d^2-1)$ detectors,
   $r(d^2-1)+d^2$ measurements.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Repetition code; syndromes $Z_0Z_1$, $Z_1Z_2$ measured with ancillas | Chapter 2; Chapter 8 §D.4 | D.1–D.3 |
| Which errors flip which measurements ($X$/$Y$ flip a 0/1 readout) | Chapter 7 §D.3 | D.3, D.5 |
| Depolarizing noise $p/3$ per Pauli; two-qubit depolarizing; levels of noise model | Chapter 7 §D.2, §D.6–D.7 | D.1, D.5 |
| Probability that an odd number of independent events happen: $\frac12\left(1 - \prod(1-2q_i)\right)$ | Chapter 8, Exercise 8.8; Chapter 7 | D.4 |
| Pauli frames: a fault's effect is its propagated Pauli; effects add by XOR | Chapter 14 §D.6 | D.3, D.5 |
| Clifford measurements are certain or 50/50 | Chapter 14 §D.5 | D.3 |
| `stim_tools.memory_circuit` and the reference-qubit trick | Chapter 14 §D.7 | D.1 |
| Stabilizers, CSS checks, syndromes | Chapters 11–13 | D.6–D.7 |

Python note: the examples call Stim from Python (`import stim`), the way the repository does. Every printed output in this
chapter was produced by running Stim 1.16.0 in the project environment.

## C. Motivation and intuition

From Phase 7 on, the project never builds a quantum state or even a tableau by hand. It asks Stim for a ready-made
surface-code circuit, samples it millions of times, and hands the samples to a decoder. What exactly do those samples
contain?

Not the errors (Stim does not report them), and not, in the end, the raw measurement results. A decoder wants **changes**:
"this check gave a different answer from last time". Raw results are a poor input. In the very first round of a $Z$-basis
memory experiment, every $X$-type check gives a random $\pm1$ even without any noise (Chapter 14 §D.5), and the stored logical
state itself makes some raw results 1 without anything having gone wrong.

Stim's solution is a small vocabulary built on top of the circuit:

- a **detector** is a set of measurements whose parity (XOR) is fixed when there is no noise. Stim reports, for each detector,
  whether that parity came out *different from the noiseless value*: a **detection event**;
- an **observable** is a set of measurements whose parity is the stored logical value; Stim reports whether it was *flipped*;
- the **detector error model** lists every independent way the noise can strike, each with its probability, the detectors it
  fires and the observables it flips. It is exactly what a decoder needs to know about the noise.

Once you can read these three things, Phases 7–10 become readable: E7.1 counts detection events, the decoders of Phases 8–10
turn detection events into a guess about the observable, and E9.1 computes exact bounds from the error model.

## D. Formal theory

### D.1 A Stim circuit, line by line

A Stim circuit is a text file of instructions, one per line, applied in order. Qubits are numbered by non-negative integers.
The instructions used in this project (semantics checked by running Stim 1.16.0):

| Instruction | Meaning |
|---|---|
| `R q…` | reset qubits to $\lvert0\rangle$ |
| `H q…`, `S q…`, `X q…` | Clifford gates (Chapter 14) |
| `CX c t c t …` | CNOTs, read in pairs (control, target) |
| `M q…` | measure in the $Z$ basis; result 1 means $-1$ (the qubit read 1) |
| `MR q…` | measure, then reset to $\lvert0\rangle$ (used for measure qubits every round) |
| `MPP P…` | measure a Pauli product, e.g. `MPP Z0*Z1 X0*X1*X2*X3` (two results) |
| `X_ERROR(p) q…` | independently on each qubit, apply $X$ with probability $p$ |
| `DEPOLARIZE1(p) q…` | independently on each qubit, apply $X$, $Y$ or $Z$ with probability $p/3$ each (Chapter 7's convention) |
| `DEPOLARIZE2(p) a b …` | on each pair, apply one of the 15 non-identity two-qubit Paulis with probability $p/15$ each |
| `TICK` | marks the end of a time step (layout only; no effect on the simulation) |
| `QUBIT_COORDS(x, y) q` | attaches coordinates to a qubit (for plotting and for the repository's layout checks) |
| `DETECTOR(x, y, t) rec[…]…` | declares a detector (D.3) with optional coordinates |
| `OBSERVABLE_INCLUDE(k) rec[…]…` | adds measurements to logical observable $k$ (D.3) |
| `REPEAT n { … }` | the block is repeated $n$ times |
| `SHIFT_COORDS(dx, dy, dt)` | shifts the coordinates of later detectors (used once per round in `REPEAT`) |

**First example: the circuit behind E6.1.** Chapter 14 §D.7 described `stim_tools.memory_circuit`. For the three-qubit code with
depolarizing noise it is (printed by the repository):

```
H 3                          # reference qubit 3 into |+>
CX 3 0 0 1 0 2               # Bell pair between 3 and 0, then the encoder CNOT(0->1), CNOT(0->2)
DEPOLARIZE1(0.01) 0 1 2      # code-capacity noise, once per code qubit
MPP Z0*Z1 Z1*Z2 X0*X1*X2*X3 Z0*Z3   # the two checks, then (logical X)(X_ref), (logical Z)(Z_ref)
```

Four lines contain the whole E6.1 experiment for this code: an entangled reference, the encoder, the noise, and four product
measurements. It has no detectors; the repository interprets the raw `MPP` results itself (`stim_tools.failed_shots`).
From Phase 7 on, circuits use detectors instead, as the rest of this chapter explains.

**Our running example.** A distance-3 repetition code against bit flips, measured for two rounds. Data qubits 0, 1, 2; ancilla 3
measures $Z_0Z_1$ and ancilla 4 measures $Z_1Z_2$ (two CNOTs onto each, Chapter 8 §D.4):

```
R 0 1 2 3 4
TICK
X_ERROR(p) 0 1 2            # data errors before round 1
CX 0 3 1 3 1 4 2 4          # parities onto the ancillas
X_ERROR(q) 3 4              # measurement errors
MR 3 4                      # round 1: results m0 (Z0Z1), m1 (Z1Z2)
DETECTOR rec[-2]
DETECTOR rec[-1]
TICK
X_ERROR(p) 0 1 2            # data errors before round 2
CX 0 3 1 3 1 4 2 4
X_ERROR(q) 3 4
MR 3 4                      # round 2: m2, m3
DETECTOR rec[-2] rec[-4]
DETECTOR rec[-1] rec[-3]
M 0 1 2                     # final data readout: m4, m5, m6
DETECTOR rec[-3] rec[-2] rec[-5]
DETECTOR rec[-2] rec[-1] rec[-4]
OBSERVABLE_INCLUDE(0) rec[-3]
```

It has 5 qubits, 7 measurements, 6 detectors and 1 observable (verified with `num_qubits`, `num_measurements`,
`num_detectors`, `num_observables`). The next two sections explain the `rec[…]` and `DETECTOR` lines.

### D.2 The measurement record

Every measurement result is appended to one list, the **measurement record**, in circuit order. In the running example the
record is $m_0,\dots,m_6$: $m_0, m_1$ from the first `MR 3 4`, $m_2, m_3$ from the second, $m_4, m_5, m_6$ from `M 0 1 2`.

`rec[-k]` means "the $k$-th most recent measurement *at this point of the circuit*". So the same `rec[-1]` names different
measurements in different places:

| Line | `rec[-1]` | `rec[-2]` | `rec[-3]` | `rec[-4]` | `rec[-5]` |
|---|---|---|---|---|---|
| after the first `MR 3 4` | $m_1$ | $m_0$ | — | — | — |
| after the second `MR 3 4` | $m_3$ | $m_2$ | $m_1$ | $m_0$ | — |
| after `M 0 1 2` | $m_6$ | $m_5$ | $m_4$ | $m_3$ | $m_2$ |

Relative indexing is what makes `REPEAT` blocks possible: the same line "compare this round's result with last round's",
`rec[-1] rec[-9]` in a surface code with 8 measure qubits, is correct in every repetition.

### D.3 `DETECTOR` and `OBSERVABLE_INCLUDE`

**Definition (detector).** A **detector** is a set of measurements whose XOR is **deterministic** in the noiseless circuit.
Stim reports, for each shot, the XOR of the detector's measurements **XOR its noiseless value**. A reported 1 is a
**detection event**: the parity differs from what it would have been without noise.

**Definition (observable).** An **observable** is a set of measurements whose XOR gives the stored logical value. Stim reports it
in the same relative way: 1 means "flipped compared with the noiseless circuit". A decoder succeeds if it predicts these flips.

*Why "relative to the noiseless circuit".* Suppose the data stored $|111\rangle$ instead of $|000\rangle$ (add `X 0 1 2` after the
reset). Then the raw data measurements read 1, and so does the raw observable, but nothing went wrong. Stim reports all detectors 0
and the observable flip 0 in this case (verified). So the samples carry only information about noise, which is exactly what a
decoder needs.

**The detectors of the running example.** Without noise, both checks give $+1$ (result 0) in every round, because $|000\rangle$ has
even parities.
- *Round 1:* `DETECTOR rec[-2]` is $m_0$ alone (deterministically 0), likewise $m_1$. These detectors are $D_0, D_1$.
- *Round 2:* `DETECTOR rec[-2] rec[-4]` is $m_2\oplus m_0$: "did the $Z_0Z_1$ check *change* between rounds?". Likewise
  $m_3\oplus m_1$. These are $D_2, D_3$.
- *Final readout:* the data measurements recompute each check: $m_4\oplus m_5$ is the value of $Z_0Z_1$ read from the data. The
  detector `rec[-3] rec[-2] rec[-5]` is $m_4\oplus m_5\oplus m_2$: "does the check computed from the data agree with its last
  measured value?". Likewise $m_5\oplus m_6\oplus m_3$. These are $D_4, D_5$.
- *Observable:* `OBSERVABLE_INCLUDE(0) rec[-3]` is $m_4$, the final value of data qubit 0, which in this code equals the logical
  value ($\bar Z = Z_0$, Chapter 8 §D.5).

Detectors compare *two* things that should agree (two rounds, or a round and the final data); that is why they are deterministic.
Detector $D_0$ compares round 1 with the known starting value.

**Single faults, derived by hand.** With Chapter 14's frame rule (a measurement flips iff the propagated error has an $X$ part on
it), each fault flips some measurements, and the detectors containing an odd number of those fire:

| Fault | Measurements flipped | Detectors fired | Observable |
|---|---|---|---|
| $X$ on data 0 before round 1 | $m_0, m_2, m_4$ | $D_0$ ($D_2 = m_2\oplus m_0$ cancels; $D_4 = m_4\oplus m_5\oplus m_2$ cancels) | flipped |
| $X$ on data 1 before round 1 | $m_0, m_1, m_2, m_3, m_5$ | $D_0, D_1$ | — |
| $X$ on data 2 before round 1 | $m_1, m_3, m_6$ | $D_1$ | — |
| $X$ on data 0 before round 2 | $m_2, m_4$ | $D_2$ | flipped |
| measurement error on ancilla 3, round 1 | $m_0$ | $D_0, D_2$ | — |
| measurement error on ancilla 3, round 2 | $m_2$ | $D_2, D_4$ | — |
| measurement error on ancilla 4, round 2 | $m_3$ | $D_3, D_5$ | — |
| $Z$ on data 1 (any time) | none | none | — |

(Every row verified by inserting the fault into the circuit as `X_ERROR(1)` or `Z_ERROR(1)` and sampling.)

Two patterns are already visible and are the heart of Chapter 17:
- a **data error** fires the detectors of the neighbouring checks *in the same round* (a pair "in space"), or one detector if it is
  at the end of the chain (qubits 0 and 2 have one neighbouring check);
- a **measurement error** fires the *same* check in two consecutive rounds (a pair "in time"), because it spoils one comparison and
  then the next.

### D.4 Sampling detection events

`circuit.compile_detector_sampler(seed=...).sample(shots, separate_observables=True)` returns two Boolean arrays: one row per shot,
one column per detector, and one column per observable. The repository wraps this as `surface.sample_detectors` and, for counting
how often each detector fires, `surface.count_detection_events`.

**Exact firing probabilities.** Faults are independent, and their effects add by XOR (Chapter 14 §D.6). A detector fires when an
**odd** number of the faults touching it occur. If those faults have probabilities $q_1, q_2,\dots$, then

$$
P(\text{detector fires}) = \frac12\Big(1 - \prod_i (1 - 2q_i)\Big). \tag{15.1}
$$

(Derivation: $\prod_i\big((1-q_i) + q_i\big) = 1$ and $\prod_i\big((1-q_i) - q_i\big) = P(\text{even}) - P(\text{odd})$; subtract; Chapter 8,
Exercise 8.8, did the case of three equal $q$.)

*Running example with $p = 0.01$ (data) and $q = 0.02$ (measurement).* From the table above, $D_0$ is touched by $X$ on data 0 and
data 1 in round 1 and by the round-1 measurement error on ancilla 3:

$$
P(D_0) = \tfrac12\big(1 - 0.98^2\times0.96\big) = \tfrac12(1 - 0.921984) = 0.039008 .
$$

$D_2$ is touched by two data faults of round 2 and both measurement faults of ancilla 3: $P(D_2) = \frac12(1 - 0.98^2\times0.96^2) =
0.057448$. $D_4$ is touched only by the round-2 measurement fault: $P(D_4) = q = 0.02$. The repository computes the same numbers
with `surface.detection_probabilities`, which inserts every possible fault one at a time and applies (15.1) (all verified; my first
hand evaluation of the two products had arithmetic slips, caught by the script).

*Sampled (SIMULATED).* $10^6$ shots, seed 20261129: firing rates 0.0389, 0.0391, 0.0572, 0.0573, 0.0201, 0.0200 for $D_0,\dots,D_5$,
against exact 0.0390, 0.0390, 0.0574, 0.0574, 0.0200, 0.0200. Rule fixed before running: no exact two-sided p-value below
$0.01/6$; smallest observed 0.23. Agreement. This is the logic of experiment E7.1 (Chapter 17) on a circuit small enough to do
by hand.

### D.5 The detector error model

Stim can turn a noisy circuit into a **detector error model** (DEM): `circuit.detector_error_model()`. For the running example
with $p = 0.01$, $q = 0.02$ it prints (real output):

```
error(0.01) D0 D1
error(0.02) D0 D2
error(0.01) D0 L0
error(0.01) D1
error(0.02) D1 D3
error(0.01) D2 D3
error(0.02) D2 D4
error(0.01) D2 L0
error(0.01) D3
error(0.02) D3 D5
```

Each line is one **error mechanism**: an independent event with the given probability that, when it happens, fires the listed
detectors (`D`) and flips the listed observables (`L`). These are exactly the 10 mechanisms of D.3's table (6 data faults, 4
measurement faults), with nothing else: the $Z$ errors that fire nothing are omitted, and so are faults on the final readout,
which this circuit does not have (verified). A shot is "pick each mechanism independently with its probability, XOR the
effects".

**What the DEM forgets, on purpose.** Where and when the fault happened, and which Pauli it was. Only its *symptoms* matter to a
decoder. Two faults with the same symptoms are indistinguishable and Stim **merges** them into one mechanism: two independent
mechanisms with probabilities $p_1$, $p_2$ and the same effect act like one with

$$
p_{12} = p_1(1-p_2) + p_2(1-p_1), \tag{15.2}
$$

the probability that exactly one happens (if both happen, they cancel). Example: two `X_ERROR(0.01)` on data 0, one after the
other, give one mechanism `D0 L0` with probability $2(0.01)(0.99) = 0.0198$ (verified).

**Depolarizing noise in a DEM.** `DEPOLARIZE1(r)` on a data qubit of the repetition code produces $X$, $Y$ or $Z$ with $r/3$ each.
$X$ and $Y$ have the same symptoms (both flip the $Z$ checks), $Z$ has none. The DEM contains one mechanism with probability
$2r/3$: for $r = 0.03$, `error(0.02) D0 L0` (verified). In the surface code, where $X$-type checks see $Z$ errors, the three
Paulis have three different symptom sets and stay separate.

**Where the repository uses the DEM.**
- `decoders.fault_list` reads the DEM into three arrays (probabilities, detector rows, observable rows); for the running example it
  returns the 10 mechanisms above (verified). Phase 9 (E9.1) computes exact bounds from it (Chapter 21).
- `decoders.stim_matching` builds a PyMatching decoder from `circuit.detector_error_model(decompose_errors=True)` (Chapter 19).

### D.6 Graph-like errors and `decompose_errors`

**Graph-like mechanisms.** In the running example every mechanism fires one or two detectors. Draw each detector as a node, add one
extra "boundary" node, and draw each mechanism as an edge between the detectors it fires (or between its one detector and the
boundary). A shot's detection events are then the end points of the edges that happened, with pairs cancelling. Finding the most
likely set of edges that explains the events is a matching problem (Chapter 19). This works only if every mechanism is an edge:
at most two detectors.

**Not every mechanism is graph-like.** In the surface code a $Y$ error on a data qubit flips both kinds of checks. Example
(verified): a $Y$ error on the centre data qubit $(3,3)$ of the distance-3 circuit, inserted between rounds 1 and 2, fires **four**
detectors at time slice 1: the $Z$-type detectors at $(2,2)$ and $(4,4)$ and the $X$-type detectors at $(2,4)$ and $(4,2)$. A $Z$
error at the same place fires only the two $X$-type ones. For the distance-3, three-round circuit at $p = 0.001$, 113 of the DEM's
219 mechanisms fire more than two detectors (verified). Faults inside the syndrome circuit (e.g. `DEPOLARIZE2` after a CNOT) produce
more of these.

*Timing matters too.* The same $Y$ error placed *before* round 1 fires only the two $Z$-type detectors at $t = 0$: the $X$-type
checks have no detectors in round 1 (their first results are random, D.7), and from round 2 on they compare with a round-1 result
that already contained the error (verified).

**Decomposition.** `detector_error_model(decompose_errors=True)` asks Stim to write every mechanism as an XOR of graph-like
pieces, separated by `^`; for a $Y$ error, roughly "the $X$ part's two detectors" `^` "the $Z$ part's two detectors". Stim finds the
pieces among its own graph-like mechanisms and fails with an error if it cannot (behaviour from Stim's documentation, recalled;
not triggered in this project). After decomposition, every component of every entry fires at most two detectors (verified for the
distance-3 circuit). The number of entries changes (219 without decomposition, 286 with, for that circuit; observed, and not
investigated further here).

**Why this matters for the project.** Plain matching treats the components of a decomposed $Y$ error as independent edges, so it
does not "know" that the $X$ part and the $Z$ part tend to come together. That is exactly the information *correlated matching*
tries to use (Phase 10, Chapters 24–25). `stim_matching(circuit, correlated=True)` passes `enable_correlations=True`, so that
PyMatching remembers which edges came from the same mechanism.

### D.7 Reading `stim.Circuit.generated("surface_code:rotated_memory_z", ...)`

The repository never writes surface-code circuits by hand. `surface.memory_circuit(distance, rounds, basis, p)` calls

```python
stim.Circuit.generated(f"surface_code:rotated_memory_{basis}", distance=distance, rounds=rounds, **settings)
```

with Stim's four noise arguments all set to $p$ (or overridden; Chapter 20 explains each). Here is the start of the noiseless
distance-3 circuit (`without_noise()`; real output, abridged):

```
QUBIT_COORDS(1, 1) 1             # data qubits at odd (x, y); measure qubits at even (x, y)
...
QUBIT_COORDS(4, 6) 25
R 1 3 5 8 10 12 15 17 19 2 9 11 13 14 16 18 25        # reset all 17 qubits
TICK
H 2 11 16 25                                          # X-type measure qubits into |+>
TICK
CX 2 3 16 17 11 12 15 14 10 9 19 18                   # four CNOT layers (the order matters: Chapter 16)
...
H 2 11 16 25
TICK
MR 2 9 11 13 14 16 18 25                              # measure and reset all 8 measure qubits
DETECTOR(0, 4, 0) rec[-4]                             # round 1: only the 4 Z-type checks are deterministic
DETECTOR(2, 2, 0) rec[-7]
DETECTOR(4, 4, 0) rec[-2]
DETECTOR(6, 2, 0) rec[-5]
REPEAT 2 {                                            # rounds 2 and 3
    ... the same seven steps ...
    MR 2 9 11 13 14 16 18 25
    SHIFT_COORDS(0, 0, 1)                             # next time slice
    DETECTOR(2, 0, 0) rec[-8] rec[-16]                # every check: this round XOR last round
    ...
}
M 1 3 5 8 10 12 15 17 19                             # final data readout in the Z basis
DETECTOR(...) ...                                     # Z-type checks recomputed from the data, XOR last round
OBSERVABLE_INCLUDE(0) ...                             # logical Z: the data qubits of one row
```

Line by line, every element of D.1–D.6 appears:
- **Qubits.** 17 qubits are used: 9 data and 8 measure. Stim's `num_qubits` is 26 because the indices are not contiguous (they are
  derived from the coordinates); the repository's `circuit_counts` therefore counts qubits that are actually used (verified).
- **First round.** The data start in $|0\cdots0\rangle$, which is a $+1$ eigenstate of every $Z$-type check but *not* of the $X$-type
  checks: their first results are coin flips (Chapter 14 §D.5). So round 1 has detectors only for the 4 $Z$-type checks.
- **Later rounds.** Each check is compared with its previous result (`rec[-k] rec[-k-8]`): 8 detectors per round.
- **Final readout.** Measuring the data in the $Z$ basis lets the 4 $Z$-type checks be recomputed and compared with the last round;
  the $X$-type checks cannot be recomputed from $Z$-basis data. 4 more detectors.
- **Observable.** Logical $Z$ (a row of data qubits, Chapter 16) read from the final data measurements.

**Counting (DERIVED, then verified).** For distance $d$ and $r$ rounds, with $(d^2-1)/2$ checks of each type:

$$
\#\text{detectors} = \frac{d^2-1}{2} + (r-1)(d^2-1) + \frac{d^2-1}{2} = r(d^2-1), \qquad
\#\text{measurements} = r(d^2-1) + d^2 . \tag{15.3}
$$

For $d = 3$, $r = 3$: 24 detectors in time slices of 4, 8, 8, 4, and 33 measurements; $2d^2-1 = 17$ qubits; one observable (all
from `surface.circuit_counts`). Also checked for $(d, r) = (5, 5), (7, 7), (3, 1), (5, 2)$, and the $X$-basis circuit has 24 detectors
too (there, the roles of the two check types are swapped). `surface.detector_table` gives each detector's $(x, y, t)$: the
position of its measure qubit and its time slice $t = 0,\dots,r$.

**What we have not checked here.** That Stim's generated circuit implements the surface code correctly (checks, CNOT order,
observable) is tested by the repository (`tests/test_surface.py`) and is the subject of Chapter 16; that its CNOT order keeps the
circuit's fault distance at $d$ was checked in companion session 3 (open question A10).

## E. Worked examples

### Example 15.1 (introductory): `rec` indices

*Question.* In the running example, which measurements does `DETECTOR rec[-1] rec[-3]` (after the second `MR 3 4`) compare?

*Answer.* After the second `MR` the record ends $m_0, m_1, m_2, m_3$, so `rec[-1]` $= m_3$ and `rec[-3]` $= m_1$: the $Z_1Z_2$ check in
round 2 and in round 1. That is $D_3$.

### Example 15.2 (introductory): one DEM line from scratch

*Question.* Derive the DEM line for an $X$ error on data 1 before round 2.

*Answer.* The CNOTs of round 2 copy it onto both ancillas: $m_2$ and $m_3$ flip. The final readout $m_5$ also flips. Detectors:
$D_2 = m_2\oplus m_0$: fires. $D_3 = m_3\oplus m_1$: fires. $D_4 = m_4\oplus m_5\oplus m_2$: $m_5$ and $m_2$ both flip, cancels. $D_5 = m_5\oplus
m_6\oplus m_3$: cancels. Observable $m_4$: unchanged. So `error(p) D2 D3`, as Stim prints. The error persists into the final readout,
but the final detectors compare with round 2, which already saw it.

### Example 15.3 (project-related): reading a detection-event shot

*Question.* A shot of the running example has detection events at $D_0$ and $D_2$ only. Which single mechanisms explain it? Which
two-mechanism explanations exist?

*Answer.* From the DEM: the single mechanism `D0 D2` (measurement error on ancilla 3 in round 1, probability $q$). With two
mechanisms, the effects must XOR to exactly $\{D_0, D_2\}$: the only pair is `D0 L0` + `D2 L0` (data 0 flipped before round 1 *and*
before round 2), whose observable flips cancel. (A pair such as `D0 D1` + something would need a partner `D1 D2`, which does not
exist.) Listing all subsets of at most two mechanisms confirms these are the only explanations (verified). A decoder compares
likelihoods: about $q = 0.02$ for the single mechanism against about $p^2 = 10^{-4}$ for the pair. Both explanations predict
"observable not flipped", so here any sensible decoder answers the same. (Chapter 19 makes this systematic.)

### Example 15.4 (project-related): the surface code's detector count

*Question.* Phase 9 uses $d = 11$ with $r = d$ rounds. How many detectors and measurements does each shot have?

*Answer.* By (15.3): $r(d^2-1) = 11\times120 = 1320$ detectors and $1320 + 121 = 1441$ measurements per shot. A decoder sees 1320 bits
per shot; this is why fast decoders matter (Chapters 18–19).

## F. Visual summary

```
  CIRCUIT   R / gates / X_ERROR, DEPOLARIZE1, DEPOLARIZE2 / M, MR, MPP / TICK / REPEAT
  RECORD    every result appended in order;  rec[-k] = k-th most recent at that line
  DETECTOR  XOR of measurements that is fixed without noise;  reported RELATIVE to the noiseless value
  OBSERVABLE XOR giving the logical value;  reported as a FLIP

  repetition code, 2 rounds:      D0=m0  D1=m1 | D2=m2⊕m0  D3=m3⊕m1 | D4=m4⊕m5⊕m2  D5=m5⊕m6⊕m3 | L0=m4
     data error     → pair in SPACE (same round), or one detector at the end of the chain
     measurement error → pair in TIME (same check, consecutive rounds)
  P(detector fires) = ½(1 − Π(1 − 2q_i))                       (15.1)
  DEM: "error(P) D.. L.."  independent mechanisms; equal symptoms merge: p1(1−p2)+p2(1−p1)   (15.2)
       graph-like = ≤ 2 detectors (an edge);  Y errors in the surface code fire 4 → decompose_errors: "D a D b ^ D c D d"
  SURFACE CODE (memory_z):  round 1: Z-type detectors only;  rounds 2..r: all d²−1;  final: Z-type
       detectors r(d²−1), measurements r(d²−1)+d²                                   (15.3)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Phase 6 circuits with `MPP` | `stim_tools.memory_circuit`, `stim_tools.failed_shots` in `src/qec/stim_tools.py` | no detectors; raw results interpreted by the repository |
| Generated surface-code circuits | `surface.memory_circuit`, `surface.NOISE_ARGUMENTS`, `surface.noise_model_circuit`, `surface.uncorrelated_twin` in `src/qec/surface.py` | Chapters 16, 20 |
| Inspecting a circuit | `surface.circuit_counts`, `surface.detector_table`, `surface.qubit_coordinates`, `surface.checks_from_circuit` | (15.3) |
| Sampling | `surface.sample_detectors`, `surface.count_detection_events` | D.4 |
| Single faults and exact firing probabilities | `surface.noise_locations`, `surface.fault_paulis`, `surface.with_fault`, `surface.run_once`, `surface.detection_probabilities` | (15.1); E7.1 |
| Detector error model | `decoders.fault_list` (E9.1), `decoders.stim_matching` (`decompose_errors=True`) in `src/qec/decoders.py` | Chapters 19, 21 |
| Tests | `tests/test_surface.py`, `tests/test_stim_tools.py` (`test_memory_circuit_layout`, `test_inserted_errors_give_our_syndromes_and_our_failure_verdicts`) | |
| Study notes | `docs/study/phase6.md`, `docs/study/phase7.md` | |

**`with_fault` and why it writes `X_ERROR(1)`.** To find a fault's symptoms, the repository removes all noise and inserts the fault
as an error *with probability 1*, not as an `X` gate. The reason is D.3: detectors are reported relative to the noiseless circuit
*as written*, so an `X` gate would become part of the "noiseless" reference and change nothing in the report. An `X_ERROR(1)` is
noise, so its effect shows up (the docstring of `with_fault` says the same; this chapter's verification inserts faults the same way).

## H. Common misconceptions

1. **"Stim tells you which errors happened."** It reports detection events and observable flips; the errors stay hidden, as on
   hardware (C, D.3).
2. **"A detection event means a check gave $-1$."** It means a *comparison* changed: the check differs from its previous value (or from
   its known start, or from the final data) (D.3).
3. **"`rec[-1]` is always the same measurement."** It is relative to the line where it appears (D.2).
4. **"A detector can be any measurement."** Only parities that are deterministic without noise; the first-round $X$-type checks of a
   $Z$-basis memory are not (D.7).
5. **"Measurement errors look like data errors."** They fire a pair *in time*, data errors a pair *in space* (D.3).
6. **"The DEM is the noise model."** It is the noise model's *consequences*: places and Pauli types are forgotten, equal symptoms
   merged (D.5).
7. **"Every error is an edge."** In the surface code, $Y$ errors and many circuit faults fire more than two detectors; matching needs
   them decomposed, and that throws away their correlations (D.6).
8. **"`num_qubits` is the number of qubits used."** For generated circuits it is the largest index plus one (D.7).

## I. Exercises

Solutions: [solutions/ch15_solutions.md](solutions/ch15_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**15.1** In your own words, why does Stim report detectors and observables relative to the noiseless circuit? Give the $|111\rangle$
example.

**15.2** Why does a $Z$-basis surface-code memory have no detectors for the $X$-type checks in round 1, and no detectors for them
in the final readout?

**15.3** Explain the difference between a "pair in space" and a "pair in time", with one example of each from D.3.

### Mathematical and computational

**15.4** In the running example, write the measurements and detectors flipped by an $X$ error on data 2 before round 2, and the DEM
line. Then do the same for a measurement error on ancilla 4 in round 1.

**15.5** Derive (15.1) carefully for three mechanisms, and evaluate $P(D_1)$ and $P(D_3)$ for the running example with $p = 0.01$,
$q = 0.02$. Explain why they equal $P(D_0)$ and $P(D_2)$.

**15.6** Prove (15.2), and show that merging is associative: merging three equal mechanisms $p$ gives $\frac12(1-(1-2p)^3)$.

**15.7** Derive (15.3). Then compute the number of detectors and measurements for $d = 5$, $r = 5$ and for $d = 7$, $r = 7$.

**15.8** `DEPOLARIZE1(r)` on a data qubit of the surface code (not the repetition code) produces up to three mechanisms. What are their
probabilities, and why are they not merged?

### Project-related

**15.9** Run `print(surface.memory_circuit(3, 1, "z").without_noise())`. Identify the reset, the first-round detectors, the final
readout, the final detectors and the observable. Which data qubits form the observable, and is that a row or a column of the
layout of Chapter 16?

**15.10** Use `surface.with_fault` and `surface.run_once` on `surface.memory_circuit(3, 3, "z", p=0.001)` to find the detectors fired by
an $X$ error on one data qubit at the first noise location. Compare with `circuit.detector_error_model()`: can you find the matching
line?

**15.11** Using `decoders.fault_list`, count the mechanisms of the distance-3, three-round circuit at $p = 0.001$ and the number that
fire more than two detectors (expected: 219 and 113). Which kinds of fault produce the large ones?

### Substantial independent exercise

**15.12** *Your own detector circuit.* Write, by hand, a Stim circuit for a distance-5 repetition code (bit flips) with $r$ rounds,
using `REPEAT` and relative `rec` indices for the middle rounds, data noise `X_ERROR(p)` before every round and measurement noise
`X_ERROR(q)` before every `MR`. *Acceptance criteria*, fixed before running: (a) the noiseless circuit gives no detection events;
(b) the detector count is $4r + 4$ (explain why); (c) every DEM line has at most two detectors, and its count matches your own count of
mechanisms; (d) the sampled firing rate of every detector agrees with (15.1) at a Bonferroni-corrected level you state in advance
($10^6$ shots). Optional: compare your circuit with `stim.Circuit.generated("repetition_code:memory", ...)` and explain the
differences.

### Hints

- 15.1: what does a decoder need: the stored value, or what the noise did?
- 15.2: is $|0\cdots0\rangle$ an eigenstate of an $X$-type check? Can $Z$-basis readout reveal an $X$-type check?
- 15.3: compare the table rows "data 0 before round 1" and "measurement error, ancilla 3, round 1".
- 15.4: data 2 touches only ancilla 4.
- 15.5: by symmetry ($0\leftrightarrow2$, $3\leftrightarrow4$) the detectors pair up.
- 15.6: $1 - 2p_{12} = (1-2p_1)(1-2p_2)$.
- 15.7: count first round, middle rounds and final readout separately.
- 15.8: on the surface code, do $X$, $Y$, $Z$ fire the same detectors?
- 15.9: `OBSERVABLE_INCLUDE` lists `rec` indices of the final `M`.
- 15.10: `surface.noise_locations` lists the positions.
- 15.11: think about `DEPOLARIZE2` after a CNOT, and $Y$ errors.
- 15.12: $4$ checks per round; first round deterministic for all of them (why?), plus final readout.

## J. Chapter summary

**Main concepts.**
- A Stim circuit is a list of resets, Clifford gates, Pauli-noise channels and measurements, with a global measurement record
  addressed relatively (`rec[-k]`).
- A detector is a noiselessly deterministic parity of measurements, reported relative to its noiseless value; an observable is
  reported as a flip.
- Data errors fire pairs in space, measurement errors pairs in time; detector probabilities follow (15.1).
- The detector error model lists independent mechanisms with probabilities and symptoms; equal symptoms merge by (15.2).
- Matching needs graph-like mechanisms; `decompose_errors=True` splits larger ones, at the price of forgetting their correlations.
- The generated surface-code circuit has $r(d^2-1)$ detectors and $r(d^2-1)+d^2$ measurements per shot.

**Important formulas.** (15.1) detector probability · (15.2) merging · (15.3) detector and measurement counts.

**Key conclusions.** Every sample the project's decoders see is a list of detection events plus observable flips; every decoder is a
rule that maps the first to a guess of the second; and the detector error model is the precise statement of the noise model that
those decoders use.

**Connections.** Chapter 16 explains the surface-code layout and CNOT order inside the generated circuit; Chapter 17 the space-time
picture of detection events and experiment E7.1; Chapters 18–19 decoding graphs and matching; Chapter 20 Stim's four noise arguments;
Chapter 21 the exact bounds of E9.1 computed from the DEM.

**Readiness checklist.**
- [ ] I can read a Stim circuit and say what each line does.
- [ ] I can resolve `rec[-k]` at any line.
- [ ] I can write the detectors and observable of a repetition-code memory by hand.
- [ ] I can derive a fault's DEM line and a detector's firing probability.
- [ ] I can explain merging, graph-like errors and `decompose_errors`.
- [ ] I can count the detectors and measurements of the project's surface-code circuits.

**Next:** Chapter 16, the rotated surface code itself: its layout, checks, logical operators, distance and the syndrome-extraction circuit.

## K. References

- C. Gidney, "Stim: a fast stabilizer circuit simulator", *Quantum* 5, 497 (2021), arXiv:2103.02202 (citation verified in session 3).
  Detectors, observables and detector error models as Stim defines them.
- Stim 1.16.0 documentation (official docs; the built-in help of `stim.Circuit`, `stim.DetectorErrorModel`, and the gate reference).
  Every instruction semantic stated in D.1–D.6 was checked here by running Stim, except the statement that decomposition can fail with
  an error (recalled from the documentation, not triggered).
- O. Higgott, "PyMatching: A Python package for decoding quantum codes with minimum-weight perfect matching", arXiv:2105.13082
  (2021; sole author; arXiv record verified in session 4, journal version not found) and O. Higgott and C. Gidney, "Sparse Blossom",
  arXiv:2303.15933 (ID-checked in the bibliography): PyMatching, which builds decoders from detector error models. Used properly in
  Chapter 19.
- Repository: `src/qec/stim_tools.py`, `src/qec/surface.py`, `src/qec/decoders.py`, `docs/study/phase6.md`, `docs/study/phase7.md`.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch15.py` (49 checks, all PASS on 2026-11-25; deterministic; output saved next
to the script). The script was written before the text. Hand predictions that held: the running example's sizes, all 8 single-fault
rows of D.3, the 10-line DEM, merging (15.2), the depolarizing $2r/3$, the surface-code counts (15.3) for five $(d,r)$ pairs, Stim's
`num_qubits` = 26. Wrong at first, corrected after re-deriving: (1) the decimal values of $P(D_0)$ and $P(D_2)$ (the formulas were right,
the arithmetic was not: 0.039008 and 0.057448); (2) the expectation that `SHIFT_COORDS` appears in `flattened()` (it is applied and
removed there; it is in the circuit text); (3) the expectation that `decompose_errors` keeps the number of DEM entries (219 → 286);
(4) the place where a $Y$ error fires four detectors (before round 1 it fires two; between rounds 1 and 2 it fires four).

| Item | How checked | Result |
|---|---|---|
| Running example: sizes, noiseless zeros, the $\lvert111\rangle$ case | Stim | PASS |
| D.3 table: 8 single faults | inserted `X_ERROR(1)`/`Z_ERROR(1)`, sampled | PASS |
| D.5 DEM lines; graph-like; `decoders.fault_list`; merging; depolarizing $2r/3$ | Stim DEM | PASS |
| (15.1): $P(D_0)$, $P(D_2)$, $P(D_4)$ by hand vs `surface.detection_probabilities`; $10^6$ sampled shots vs exact | Stim, `stats` | PASS |
| D.7: counts for $d = 3$, $r = 3$ (and four more pairs), time slices, instruction names, `REPEAT`, `SHIFT_COORDS`, $X$ basis | `surface` functions | PASS |
| D.6: mechanisms with > 2 detectors (113 of 219), decomposition to ≤ 2, the $Y$ and $Z$ error examples and timing | Stim | PASS |
| Examples 15.3 (all explanations with ≤ 2 mechanisms), 15.4 ($d = r = 11$); Exercises 15.5–15.9, 15.11 (including `DEPOLARIZE1` as three mechanisms of $q$ with $q(1-q) = r/3$, and the observable's row; Exercise 15.10: the merged DEM probability 0.00412 > 0.001) | enumeration, Stim | PASS |
| Derivations of (15.1)–(15.3) and of the detector table | by hand | DERIVED |
