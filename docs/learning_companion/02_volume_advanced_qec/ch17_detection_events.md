# Chapter 17. Repeated Syndrome Extraction and Detection Events (Experiment E7.1)

*Volume II, Chapter 17. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 5–7 hours.
Target levels: L1 (explain why checks are measured repeatedly and what a detection event is) and L2 (derive which detection events a fault
causes and how often a detector fires; recompute E7.1's predictions).*

*Section numbering.* The syllabus outline numbers this chapter's topics 17.1–17.6; here they are D.1–D.6 in the same order.

*Round numbering.* In formulas, rounds are numbered from 0: round $t$ gives the results $s_t(c)$, $t = 0,\dots,r-1$, and the detectors of
round $t$ sit in **time slice $t$**. In words, as in `docs/study/phase7.md` and Stim's printouts, "round 1" is the first round. So "an error before
round 2" fires detectors in time slice 1.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** why a single round of syndrome measurement cannot be trusted when measurements are noisy, and what repeating it buys.
2. **Write** every detector of a surface-code memory experiment as an XOR of measurement results (first round, middle rounds, final data
   readout), and say why the $X$-type checks have no detectors in the first and last slices of a $Z$-basis memory.
3. **Convert** between a syndrome history and detection events, in both directions.
4. **Predict** by hand the detection events of any single data error, measurement error or reset error: pairs in space, pairs in time, single events
   at boundaries, and the observable flip.
5. **Draw** the decoding graphs of the phenomenological model for $d = 3$ and count their edges.
6. **Derive** E7.1's firing-probability formulas for three of Stim's four noise settings, and recompute E7.1's table from the raw CSV.
7. **Explain** why $X$-type square detectors fire more often than $Z$-type ones under gate noise, and which part of the gap in the Phase 7 study note is a
   position effect (a companion finding).

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| The rotated surface code: layout, supports, $\bar Z$ on the top row, one round of CNOTs | Chapter 16 | all |
| Detectors, observables, the measurement record, detector error models | Chapter 15 §D.2–D.6 | D.2–D.5 |
| Odd-number rule $\frac12(1-\prod(1-2q_i))$ (15.1); merging (15.2); counts (15.3) | Chapter 15 §D.4–D.5, §D.7 | D.3, D.6 |
| Pauli frames: a fault's effect is its propagated Pauli; effects add by XOR | Chapter 14 §D.6 | D.4 |
| Measurements in Clifford circuits are certain or 50/50 | Chapter 14 §D.5 | D.2 |
| Wilson intervals, exact binomial p-values, Bonferroni, the follow-up rule | Chapter 1 §D.7; Chapter 10 §D.3–D.4 | D.6 |
| Noise levels: code capacity, phenomenological, circuit level | Chapter 7 §D.7 | D.1, D.4 |

Every number in this chapter was recomputed by `docs/learning_companion/verification/verify_ch17.py` (Stim 1.16.0, SciPy 1.18.1, project
environment); E7.1's numbers were re-derived from `results/phase7_detection_rates.csv` and `results/phase7_detection_rates.json`.

## C. Motivation and intuition

In Chapters 8–13 the syndrome was always measured **perfectly**: noise hit the data once, the checks reported the truth, the decoder corrected.
On hardware, and in Stim's circuits, the check measurements are made by the same kind of noisy gates and noisy measurements as everything else.

So a check result can be wrong. What does a decoder do with a syndrome that lies? If it trusts the result, it "corrects" an error that is not there
and so *creates* one. The way out is the same as for any unreliable measurement: **measure again**. If the data really have an error, the check keeps
reporting it round after round. If the measurement lied, the next round disagrees.

That turns the decoder's input from "which checks are $-1$" into "**which checks changed, and when**". Each change is a **detection event**. Errors
then leave simple patterns in space and time:
- a data error that happens between two rounds makes its neighbouring checks change **at the same time**, a pair in space;
- a measurement error makes one check change and change back, **in two consecutive rounds**, a pair in time.

Phase 7 of the repository counted such events. It did not decode anything; it checked that the events appear exactly as often as the noise model
predicts. That experiment, E7.1, closes this chapter.

## D. Formal theory

### D.1 Noisy measurements force repetition

**One round, trusted (DERIVED, verified).** Suppose only the measurements are noisy: each check result is flipped with probability $q$. For $d = 3$ the
chance that at least one of the four $Z$-type results is wrong is $1-(1-q)^4 = 0.0394$ at $q = 0.01$. Say $Z(0,4)$ alone reads $-1$ although the data are fine. The
lightest $X$ error with that syndrome is $X_{(1,5)}$ (Chapter 16, Example 16.2), so a decoder that trusts this one round applies $X_{(1,5)}$ and **creates** a data
error. With perfect data, a lying measurement is now as harmful as a real data error.

**Repetition.** Measure all checks in $r$ rounds, then read out the data qubits. The decoder sees the whole **syndrome history** $s_t(c)$ for every check $c$ and
round $t$. A real data error shows up in *every* round after it happens; a measurement error shows up once. The decoder can tell them apart, up to the
probabilities involved. This is the "repeated syndrome measurement" idea in Dennis et al. (§K). Two facts frame the rest of the chapter:

- **Measurement errors never flip the observable directly.** The observable is computed from the final data readout (D.5). A wrong check result changes
  no data qubit, so it can only mislead the decoder (verified: every measurement-error row of the table in D.4 has observable 0).
- **The final readout is itself a measurement.** A flip on a data qubit's final readout behaves like a data error after the last round (D.4).

How many rounds? The repository's Phase 7 used $r = 3$, and Phase 9 uses $r = d$. This chapter's results hold for any $r \ge 1$; whether the Phase 9
conclusions depend on $r$ is open question B4.

### D.2 From measurements to detectors

Write $s_t(c)\in\{0,1\}$ for the result of check $c$ in round $t$ (1 means $-1$) and $m_q$ for the final readout of data qubit $q$. For the $Z$-basis memory
(`memory_circuit(d, r, "z")`):

| Time slice | Detector | Which checks | Why it is deterministic without noise |
|---|---|---|---|
| $t = 0$ | $D_0(c) = s_0(c)$ | $Z$-type only | $\lvert0\cdots0\rangle$ is a $+1$ state of every $Z$-type check |
| $1\le t\le r-1$ | $D_t(c) = s_t(c)\oplus s_{t-1}(c)$ | all | after round 0 the state is in the code space (Chapter 16 §D.6): every check repeats its value |
| $t = r$ | $D_r(c) = \bigoplus_{q\in c} m_q \oplus s_{r-1}(c)$ | $Z$-type only | measuring the data in the $Z$ basis gives the $Z$-type check's value as a parity |

The $X$-type checks have no detector at $t = 0$, because their first results are fair coins (Chapter 16 §D.6; in a noiseless run the four first-round $X$-type
means were 0.510, 0.496, 0.500, 0.505 in 4,000 shots of $d = 3$). They have none at $t = r$ either, because $Z$-basis readout cannot reveal an $X$-type check. The
noiseless value of every detector is 0, so Stim's reported detection event is exactly the XOR in the table.

*Check (SIMULATED).* I computed these XORs from raw sampled measurements (`compile_sampler`) and compared them with Stim's own conversion of the same shots
(`compile_m2d_converter`): identical on every detector and the observable, in 2,000 noisy shots ($p = 0.01$) each of $(d, r)$ = $(3,3)$ and $(5,5)$ in the $Z$ basis and
$(3,4)$ and $(5,3)$ in the $X$ basis (where the types swap roles and the observable is the left column).

**Syndrome history ⇄ detection events (DERIVED, verified).** The map is invertible where it matters:
- for a $Z$-type check, $s_t(c) = D_0(c)\oplus D_1(c)\oplus\dots\oplus D_t(c)$, a running XOR;
- for an $X$-type check, $s_t(c)\oplus s_0(c) = D_1(c)\oplus\dots\oplus D_t(c)$: the history is known up to its random first value, which carries no information about
  the noise.

So nothing is lost by switching to detection events, and much is gained: without noise every detection event is 0, and each fault produces only a *few* events
near where and when it happened, as the next sections show. A raw syndrome, by contrast, keeps reporting a data error in every later round.

### D.3 Detector counts and the time-slice table

Adding up the table of D.2 (Chapter 15's (15.3), derived there):

$$
\#\text{detectors} = \underbrace{\tfrac{d^2-1}{2}}_{t=0} + \underbrace{(r-1)(d^2-1)}_{t=1..r-1} + \underbrace{\tfrac{d^2-1}{2}}_{t=r} = r(d^2-1),\qquad
\#\text{measurements} = r(d^2-1) + d^2 . \tag{17.1}
$$

`surface.expected_counts(d, r)` computes these from the formula, `surface.circuit_counts(circuit)` counts them in Stim's circuit, and the two agree for
$(d, r) = (3,1), (3,3), (5,5), (7,3), (9,9)$ in both bases. In every case slices 0 and $r$ contain only the checks of the memory's basis (verified). Examples: $d = 3$, $r = 3$:
slices of 4, 8, 8, 4 = 24 detectors; $d = 7$, $r = 3$: 24, 48, 48, 24 = 144; $d = 9$, $r = 9$: 720 detectors and 801 measurements.

Each detector carries coordinates $(x, y, t)$: the position of its measure qubit and its time slice (`surface.detector_table`). From now on a detector is named
by these coordinates, e.g. $(2,2,1)$ is the $Z$-type check $(2,2)$ comparing rounds 1 and 2 (rounds counted from 1).

### D.4 The space-time picture

Chapter 14 §D.6's rule does all the work: follow a fault's Pauli through the circuit; a measurement result flips iff the propagated Pauli anticommutes with what
is measured; a detector fires iff an odd number of its measurements flipped. Applied to the four kinds of fault in a $d = 3$, $r = 3$, $Z$-basis memory (each fault put
into the noiseless circuit by hand as an error with probability 1; every row verified with Stim, and one row also with the repository's `surface.with_fault`):

| Fault | Detection events $(x, y, t)$ | Observable |
|---|---|---|
| $X$ on data $(3,3)$ before round 2 | $(2,2,1)$, $(4,4,1)$ | — |
| $Z$ on data $(3,3)$ before round 2 | $(2,4,1)$, $(4,2,1)$ | — |
| $Y$ on data $(3,3)$ before round 2 | all four of the above | — |
| $X$ on data $(3,3)$ before round 1 | $(2,2,0)$, $(4,4,0)$ | — |
| $Z$ on data $(3,3)$ before round 1 | none | — |
| $X$ on corner $(1,1)$ before round 2 | $(2,2,1)$ | flipped |
| $X$ on $(1,5)$ before round 2 | $(0,4,1)$ | — |
| $Z$-check $(2,2)$ result flipped in round 1 / 2 / 3 | $(2,2,0)+(2,2,1)$ / $(2,2,1)+(2,2,2)$ / $(2,2,2)+(2,2,3)$ | — |
| $X$-check $(4,2)$ result flipped in round 1 / 2 / 3 | $(4,2,1)$ / $(4,2,1)+(4,2,2)$ / $(4,2,2)$ | — |
| final readout of $(3,1)$ flipped | $(2,2,3)$ | flipped |
| final readout of $(3,3)$ flipped | $(2,2,3)$, $(4,4,3)$ | — |
| reset flip on data $(3,3)$ at the start | $(2,2,0)$, $(4,4,0)$ | — |
| reset flip on measure qubit $(2,2)$ at the start / after round 1 | $(2,2,0)+(2,2,1)$ / $(2,2,1)+(2,2,2)$ | — |

Read it as a picture in **space-time**: the detectors form a three-dimensional grid of points $(x, y, t)$, and every single fault lights up one or two nearby points.

```
   t=2   .   .   .   .          data error before round 2 (slice 1):  two events side by side in ONE slice
   t=1   o---o   .   .          measurement error of a check in round 2: the SAME check in slices 1 and 2
                                                        o  t=2
   t=0   .   .   .   .                                  |
                                                        o  t=1
         (pair in space)                               (pair in time)
```

Four rules, all DERIVED from the frame rule and all visible in the table:
1. **Data error between rounds** $t-1$ and $t$: fires the checks of the right type that contain the qubit, in slice $t$. Two such checks for most qubits; **one** for a
   qubit on the boundary where that type has no side check (e.g. $X$ on $(1,5)$ is seen only by $Z(0,4)$). That lone event is "paired with the boundary".
2. **Measurement error** on check $c$ in round $t$: $s_t(c)$ flips, so $D_t(c)$ and $D_{t+1}(c)$ both fire, provided both exist. For an $X$-type check in the first round
   there is no $D_0$, and in the last round there is no $D_r$: a **single** event at slice 1 or slice $r-1$, a pair with a time boundary.
3. **Reset flips** act like the error that follows them: on a data qubit at the start, like a data error before round 1; on a measure qubit after its reset, like a
   measurement error in the next round (two faults with identical symptoms, as `docs/study/phase7.md` notes).
4. **Final-readout flips** of a data qubit act like a data error after the last round: events in slice $r$ only.

And two remarks:
- A **$Z$ error before round 1** fires nothing in a $Z$-basis memory: the $X$-type checks have no slice-0 detectors, and every later slice compares with a round-1 result
  that already contains the error. It is absorbed into the random signs of Chapter 16 §D.6. This is harmless, because $Z$ errors cannot flip $\bar Z$ (D.5).
- A **$Y$ error** fires the events of its $X$ part *and* of its $Z$ part: four events, a "hyperedge" (Chapter 15 §D.6).

*Example 17.1 below* combines two faults; by the XOR rule their events simply add.

**The decoding graphs of the phenomenological model.** The repository's `"twin"` noise model (Phase 10; `surface.noise_model_circuit`) has exactly the faults of
rules 1, 2 and 4: independent $X$ and $Z$ errors on the data before every round, and a flip on every measurement. Its detector error model therefore splits into two
separate graphs, one for each check type: nodes = detectors (plus a boundary node), edges = error mechanisms. A hand count for $d = 3$, $r = 3$:

*$Z$-type graph* (sees $X$ errors; 16 nodes, 4 checks × 4 slices).
- *Data errors.* The nine data qubits have only **7 distinct symptom sets** per slice, because two pairs share one: $(1,1)$ and $(3,1)$ are both seen only by $Z(2,2)$ and both lie
  on the top row (so both also flip the observable); $(3,5)$ and $(5,5)$ are both seen only by $Z(4,4)$. Stim merges equal mechanisms (Chapter 15, (15.2)). Three slices: 21
  space-like edges.
- *Measurement errors* of the four $Z$-type checks in rounds 1–3: 12 time-like edges, $(c, t)$–$(c, t+1)$.
- *Final readout flips*: the same 7 symptom sets in slice 3: 7 more space-like edges.
- Total **40** = 28 space-like + 12 time-like.

*$X$-type graph* (sees $Z$ errors; 8 nodes, slices 1 and 2 only).
- *Data errors.* None before round 1 (absorbed); before rounds 2 and 3, 7 distinct sets per slice: 14.
- *Measurement errors* in round 2: 4 time-like edges. In rounds 1 and 3 each fires a single detector, and that symptom set already exists, because each $X$-type check has
  a data qubit seen by it alone ($(1,1)$ for $X(2,0)$, $(5,1)$ and $(5,3)$ for $X(4,2)$, $(1,3)$ and $(1,5)$ for $X(2,4)$, $(5,5)$ for $X(4,6)$). So they merge, adding no edges.
- Total **18** = 14 + 4.

Stim's error model of the twin circuit has exactly these 58 mechanisms (40 + 18), none touching both types, every one firing 1 or 2 detectors (verified; split as
28/12/14/4). In the linked `"dep"` model (`DEPOLARIZE1` on the data), $Y$ errors add **18** mixed mechanisms: one per data qubit and slice 1–2, firing 2 detectors (corner
qubits), 3 (side qubits) or 4 (the centre), 8 + 8 + 2 (verified: 76 in all). Those mixed mechanisms are what correlated matching tries to exploit (Chapters 24–25).
Chapters 18–19 decode on graphs like these.

### D.5 The observable

In the $Z$-basis memory the observable is $L = \bigoplus_{q\in\text{top row}} m_q$, the final value of $\bar Z$ (`OBSERVABLE_INCLUDE` on the top row's readouts; Chapter 16
§D.5). Stim reports $L$ as a **flip** relative to the noiseless circuit, so $L = 1$ means "an odd number of $X$ flips ended up on the top row".

*Why the top row is not an arbitrary choice that could mislead (DERIVED).* An $X$ error $E$ and $E\cdot S$, with $S$ an $X$-type stabilizer, are physically the same error on the
code space. They give the same $L$, because every $X$-type check meets the top row in 0 or 2 qubits (Chapter 16 §D.5), so $S$ does not change the top-row parity. Hence
$L$ depends only on the *class* of the net $X$ error, which is what a logical error is. The decoder's job (Chapters 18–19) is to predict $L$ from the detection events: if
its prediction differs from Stim's reported $L$, the shot is a logical failure.

*What can flip $L$:* $X$ or $Y$ errors on data qubits, reset flips of data qubits, final-readout flips of top-row qubits, and circuit faults that propagate to these. $Z$ errors
and measurement errors of measure qubits cannot. The $X$-basis memory is the mirror image: $L$ is the parity of the left column read in the $X$ basis, flipped by $Z$-type errors.

### D.6 Experiment E7.1: how often detectors fire under Stim's four noise settings

**The plan** (`scripts/phase7_detection_rates.py`, fixed before the run; `logs/experiment_log.md`, entry E7.1): Stim's `rotated_memory_z` circuits, $d = 3$ and 5, $r = 3$;
five **arms**, each with one of Stim's four noise settings at $p$ and the others 0 (`data`, `measure`, `reset`, `gates`), plus `all` with all four at $p$; $p = 0.001$ and $0.01$.
In each of the 20 circuits, 12 detectors are chosen (the first of each combination of time slice, check type and weight), so there are 240 points. Each point gets its own
sample and seed. The metric is the fraction of shots in which that detector fired. No decoder is used: this tests the noise, not error correction.

**The predictions, derived (DERIVED; equal to the repository's exact enumeration for every detector of $d = 3$ to $10^{-12}$, verified).** Write $\operatorname{odd}(q, n) =
\frac12(1-(1-2q)^n)$ (15.1) and $w$ for the check's weight.

| Arm (Stim setting) | $t = 0$ | $0 < t < r$ | $t = r$ |
|---|---|---|---|
| `data` (`before_round_data_depolarization`) | $\operatorname{odd}(2p/3, w)$ | $\operatorname{odd}(2p/3, w)$ | $0$ |
| `measure` (`before_measure_flip_probability`) | $p$ | $\operatorname{odd}(p, 2) = 2p(1-p)$ | $\operatorname{odd}(p, w+1)$ |
| `reset` (`after_reset_flip_probability`) | $\operatorname{odd}(p, w+1)$ | $\operatorname{odd}(p, 2)$ | $p$ |

Derivations, using D.4's rules:
- **`data`.** Depolarizing noise on each data qubit at the start of every round. A $Z$-type check is flipped by an $X$ or $Y$ on a data qubit it contains: probability $2p/3$
  each (Chapter 7 §D.3). The detector in slice $t < r$ sees the noise that struck between its two compared rounds: one location on each of its $w$ qubits, hence
  $\operatorname{odd}(2p/3, w)$. The same holds for an $X$-type check ($Z$ or $Y$, again $2p/3$). Slice $r$ compares the last round with the readout, and no data noise happens in
  between: 0.
- **`measure`.** A flip before every measurement: each round's results, and the data readout. $t = 0$: only $s_0$ can be wrong: $p$. Middle slices compare two independent
  results: exactly one wrong, $2p(1-p)$. $t = r$: the $w$ data readouts of the check plus $s_{r-1}$: $\operatorname{odd}(p, w+1)$.
- **`reset`.** A flip after every reset: all qubits at the start, the measure qubits after every `MR` (the circuit has 4 such locations on each measure qubit for $r = 3$; the
  last one, after the final round, affects nothing). $t = 0$: the $w$ data qubits' initial flips and the measure qubit's own: $\operatorname{odd}(p, w+1)$. Middle: one flip
  before each of the two compared rounds: $\operatorname{odd}(p, 2)$. $t = r$: the data's initial flips appear in both the last round and the readout and cancel; only the
  measure qubit's flip before the last round remains: $p$.
- **`gates`** and **`all`**: errors spread through the CNOTs, and there is no short formula. The prediction is the exact enumeration `surface.detection_probabilities`
  (Chapter 15 §D.4): put in every possible single fault, record which detectors it fires, and combine with the odd-number rule. That is exact for independent Pauli
  noise.

*Example values.* $d = 5$, `measure`, $p = 0.01$, final slice of a weight-4 check: $\operatorname{odd}(0.01, 5) = 0.04804$, the largest prediction of that arm (Example 17.3).
`data`, $p = 0.01$, weight 4: $\operatorname{odd}(0.02/3, 4) = 0.026138$.

**Agreement rule (fixed in advance).** Shots $= \lceil 1000/\text{prediction}\rceil$, clamped to $[10^5, 2\times10^6]$; a point *disagrees* if its exact two-sided binomial p-value is
below $0.01/240 = 4.2\times10^{-5}$ (Bonferroni, Chapter 10 §D.4). Points predicted to fire with probability 0 must fire 0 times.

**The result (SIMULATED by the repository; every number below re-derived by me from the raw CSV, decision L24).** Run at commit `6728390` (clean tree), Stim 1.16.0:
58,161,218 shots in 25 s; **no point disagrees**; smallest p-value 0.0090.

| Arm | $p$ | Points | Prediction range | Shots | Events | Largest $\lvert z\rvert$ | Smallest p-value | 95% intervals missing |
|---|---|---|---|---|---|---|---|---|
| data | 0.001 | 24 | 0 to 0.002661 | 11,662,520 | 20,213 | 2.09 | 0.040 | 1 of 20 |
| data | 0.01 | 24 | 0 to 0.02614 | 2,400,000 | 39,182 | 1.97 | 0.051 | 1 of 20 |
| measure | 0.001 | 24 | 0.001 to 0.00498 | 13,077,622 | 23,932 | 2.03 | 0.042 | 1 of 24 |
| measure | 0.01 | 24 | 0.01 to 0.04804 | 2,400,000 | 50,857 | 2.32 | 0.020 | 1 of 24 |
| reset | 0.001 | 24 | 0.001 to 0.00498 | 13,077,622 | 23,963 | 2.66 | 0.009 | 1 of 24 |
| reset | 0.01 | 24 | 0.01 to 0.04804 | 2,400,000 | 50,916 | 2.36 | 0.018 | 1 of 24 |
| gates | 0.001 | 24 | 0.001066 to 0.01264 | 5,738,849 | 24,826 | 1.94 | 0.053 | 0 of 24 |
| gates | 0.01 | 24 | 0.01061 to 0.1135 | 2,400,000 | 146,140 | 1.95 | 0.053 | 0 of 24 |
| all | 0.001 | 24 | 0.006365 to 0.01911 | 2,604,605 | 31,492 | 2.09 | 0.038 | 1 of 24 |
| all | 0.01 | 24 | 0.06056 to 0.1621 | 2,400,000 | 265,671 | 1.72 | 0.086 | 0 of 24 |

This is the log's table, and every cell matches the CSV. In addition:
- every formula prediction in the CSV equals the table above exactly, and all 240 predictions equal an independent route, Stim's own detector error model
  ($\frac12(1-\prod(1-2p_e))$ over its mechanisms), to a relative $4\times10^{-13}$;
- all 232 p-values were recomputed with SciPy and all Wilson intervals with my own formula; they match the CSV;
- the 8 points predicted never to fire (`data` arm, final slice) fired 0 times in $8\times10^5$ shots;
- **7 of 232** Wilson intervals miss their prediction, against $232\times0.05 = 11.6$ expected; the chance of 7 or more misses is $P(\mathrm{Bin}(232, 0.05)\ge7) = 0.947$, so the
  follow-up rule (replicate if below 1%) was not triggered. (There are 232 rather than 240, because the 8 zero-prediction points have no interval to miss. The tolerance issue
  of open question C7 does not arise here: the zero predictions are exactly 0.)

The JSON file also stores the exact probabilities with all four settings on: for $d = 5$, $r = 3$, the 72 detectors have mean 0.01401 at $p = 0.001$ and 0.12312 at $p = 0.01$
(re-derived from Stim's error model to $10^{-12}$). So a typical $d = 5$, 3-round shot has $72\times0.01401 \approx 1.01$ detection events at $p = 0.001$ and about 8.86 at $p = 0.01$.
At $p = 0.01$ the decoder must pair up about nine events per shot, many of them from overlapping faults: a first hint of why decoding gets harder as $p$ grows
(Chapters 22–23 treat the threshold; open question A1).

**What E7.1 shows, and what it does not.** It shows that Stim's generated circuits put noise exactly where the repository's model says, for each setting separately and
together, at $d = 3, 5$, $r = 3$, two values of $p$, $Z$ basis. It says nothing about logical error rates. For `gates` and `all` the prediction uses Stim to propagate each single
fault, so the independent part of the test is Stim's *random sampling*, not its circuit semantics (the log's caveat 2). Only 240 of the 960 detectors were sampled; detectors of
the same kind can differ by position under gate noise (next paragraph).

**Why do $X$-type squares fire more often? (companion finding; SIMULATED, first order).** `docs/study/phase7.md` reports, with all noise at $p = 0.001$ and $d = 5$, that the first
$X$-type square detector of slice 1, at $(4,2)$, fires with probability 0.0191, against 0.0155 for the first $Z$-type one, at $(2,2)$. With gate noise alone the gap is 0.0037.
The note offers a HYPOTHESIS: the $X$-type measure qubit passes two extra noisy $H$ gates per round, and a first-order count gives $4\times2p/3 \approx 0.0027$. That leaves about 0.001
"not explained here".

*The $H$ term (DERIVED).* After the first $H$ the ancilla is in $\lvert+\rangle$: a $Z$ or $Y$ flips the result; an $X$ is copied onto all four data qubits by the CNOTs, which is the check
itself and harmless. After the second $H$, an $X$ or $Y$ flips the result. That makes two locations per round at $2p/3$ each. A slice-1 detector compares two rounds: $4\times2p/3 = 8p/3 =
40\,p/15$.

*The rest (SIMULATED).* I split each detector's first-order firing probability (the sum, over single faults that fire it, of their probabilities) by source, using the
repository's `noise_locations`, `fault_paulis`, `with_fault` and `run_once`, gates-only noise, $p = 0.001$, $r = 3$. In units of $p/15$:

| Detector | $H$ gates | its own CNOTs | neighbouring checks' CNOTs | first-order total |
|---|---|---|---|---|
| $d = 3$: $X(4,2)$ | 40 | 64 | 72 | 176 |
| $d = 3$: $Z(2,2)$ | 0 | 64 | 72 | 136 |
| $d = 5$: $X(4,2)$ | 40 | 64 | **88** | 192 |
| $d = 5$: $Z(2,2)$ | 0 | 64 | **72** | 136 |
| $d = 7$ interior: $X(6,4)$ | 40 | 64 | 112 | 216 |
| $d = 7$ interior: $Z(6,6)$ | 0 | 64 | 112 | 176 |

The contribution of a detector's **own** CNOTs is the same for both types (64), and for two checks in equivalent positions (the interior of $d = 7$, or the pair at $d = 3$) so is the
contribution of the neighbours' CNOTs. There the whole gap is the $H$ term. The pair the study note compares at $d = 5$ is not in equivalent positions: $X(4,2)$ has four diagonal
neighbours of its own type, $Z(2,2)$ only two (its upper-left neighbour position is a corner and its upper-right lies on the top side, where $Z$-type checks are not allowed). That adds
$16\,p/15 = 0.00107$, the "unexplained" part. Exact values for comparison: gap 0.0026 at $d = 3$ and 0.0037 at $d = 5$ (first order: 0.00267 and 0.00373). So the gap is an $H$
effect plus a **position effect**. "Diagonal neighbours" is my reading of why the neighbour term differs; the numbers themselves are enumerated. Recorded as a proposal for the
study note (open questions, C8); `docs/study/phase7.md` is not changed.

## E. Worked examples

### Example 17.1 (introductory): a syndrome history with two faults

*Question.* $d = 3$, $r = 3$, $Z$ basis. An $X$ error hits data qubit $(3,3)$ before round 2, and the result of $Z(0,4)$ is flipped in round 3. Write the $Z$-type syndrome history
and the detection events.

*Answer.* $(3,3)$ is in $Z(2,2)$ and $Z(4,4)$. Rows of the history: $Z(2,2), Z(6,2), Z(0,4), Z(4,4)$; the last line is the parity recomputed from the final readout.

| | $Z(2,2)$ | $Z(6,2)$ | $Z(0,4)$ | $Z(4,4)$ |
|---|---|---|---|---|
| round 1, $s_0$ | 0 | 0 | 0 | 0 |
| round 2, $s_1$ | 1 | 0 | 0 | 1 |
| round 3, $s_2$ | 1 | 0 | **1** (flipped) | 1 |
| readout parity | 1 | 0 | 0 | 1 |

Detection events = changes down each column: $(2,2,1)$ and $(4,4,1)$ (the data error appears); $(0,4,2)$ (the wrong result appears) and $(0,4,3)$ (the readout disagrees with it).
Observable: $(3,3)$ is not on the top row, so no flip. Stim gives exactly these four events and no flip (verified). The data error left a pair **in space**, the measurement
error a pair **in time**.

### Example 17.2 (introductory): reading events backwards

*Question.* (a) Only $(4,4,1)$ and $(4,4,2)$ fire. (b) Only $(0,4,1)$ fires. Give a single fault that explains each.

*Answer.* (a) A pair in time on one check: the result of $Z(4,4)$ was wrong in round 2, or equivalently its measure qubit was flipped by its reset after round 1 (D.4 rule 3).
(b) A single event in slice 1: an $X$ error before round 2 on a data qubit seen by $Z(0,4)$ alone. $Z(0,4)$ covers $(1,3)$ and $(1,5)$, and $(1,3)$ is also in $Z(2,2)$, so the qubit is
$(1,5)$ (verified; this is question 2 of the Phase 7 study note). The observable is not flipped.

### Example 17.3 (project-related): one E7.1 prediction

*Question.* E7.1, `measure` arm, $p = 0.01$, the final-slice detector of a weight-4 $Z$-type check. Predict its firing probability and the number of shots the script used.

*Answer.* The detector XORs the 4 readouts of the check's data qubits with its last measured result: 5 independent flips of probability 0.01, $\operatorname{odd}(0.01, 5) =
\frac12(1-0.98^5) = 0.04804$. Shots $= \lceil1000/0.0480396\rceil = 20{,}817$, raised to the minimum $10^5$; the CSV row ($d = 5$, detector $(2,2,3)$) has 100,000 shots, 4,732 events and this prediction to full precision (verified).

### Example 17.4 (project-related): events per shot, and the decoder's workload

*Question.* With all four settings at $p$, how many detection events does a $d = 5$, 3-round shot have on average?

*Answer.* The mean is the sum of the 72 firing probabilities (linearity of expectation; the detectors are *not* independent, but that does not matter for a mean): $72\times0.01401 =
1.01$ at $p = 0.001$ and $8.86$ at $p = 0.01$ (verified from Stim's error model).

## F. Visual summary

```
   rounds:   s_0  s_1  ...  s_{r-1}  | final data readout m
   DETECTORS (Z basis):  t=0: s_0 (Z-type)   0<t<r: s_t ⊕ s_{t-1} (all)   t=r: ⊕_c m ⊕ s_{r-1} (Z-type)     total r(d²−1)  (17.1)
   history ⇄ events:  Z-type s_t = D_0 ⊕ … ⊕ D_t ;  X-type known up to its random s_0

        t ↑   o           measurement error  -> same check, slices t and t+1   (pair in TIME; single at a time boundary)
          |   o
          |   o — o       data error         -> neighbouring checks, one slice (pair in SPACE; single at a space boundary)
          +——————→ x,y    Y error            -> X part + Z part (4 events); readout flip -> slice r only
   observable  L = ⊕ top-row readouts (flip);  depends only on the class of the net X error; never flipped by measurement errors
   phenomenological graphs, d=3, r=3:  Z-type 40 edges (28 space + 12 time),  X-type 18 (14 + 4);  +18 mixed with linked depolarizing
   E7.1:  data odd(2p/3,w) | measure p, 2p(1−p), odd(p,w+1) | reset odd(p,w+1), 2p(1−p), p | gates/all: exact enumeration
          240 points, 58,161,218 shots, 0 disagree, 7/232 interval misses (11.6 expected)
   X squares fire more (gates):  +8p/3 from H gates  [+ a position effect for the d = 5 pair of the study note]
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Memory circuit with $r$ rounds | `surface.memory_circuit(distance, rounds, basis, p, **noise)` in `src/qec/surface.py` | Stim's generator; `NOISE_ARGUMENTS` names the four settings |
| Counts and slices | `surface.expected_counts`, `surface.circuit_counts`, `surface.detector_table` | (17.1) |
| Sampling | `surface.sample_detectors`, `surface.count_detection_events` (batches of 250,000) | |
| Single faults by hand | `surface.noise_locations`, `surface.fault_paulis`, `surface.with_fault`, `surface.run_once` | D.4 |
| Exact firing probabilities | `surface.detection_probabilities` | (15.1); E7.1 predictions for `gates`/`all` |
| Phenomenological models | `surface.noise_model_circuit("dep" / "twin", ...)`, `surface.uncorrelated_twin` | D.4; Phase 10 |
| Experiment E7.1 | `scripts/phase7_detection_rates.py`; `results/phase7_detection_rates.csv`, `results/phase7_detection_rates.json`; `figures/phase7_detection_rates.png` | D.6 |
| Statistics | `stats.binomial_two_sided_p_value`, `stats.wilson_interval`, `stats.binomial_tail`; `experiment.evaluate_point`, `experiment.summarise` | Chapter 10 |
| Tests | `tests/test_surface.py` parts D–G, e.g. `test_data_errors_fire_the_neighbouring_checks`, `test_wrong_measurement_results_fire_two_detectors_in_time`, `test_wrong_resets`, `test_enumeration_equals_the_hand_formulas`, `test_enumeration_equals_stims_error_analysis`, `test_sampled_detection_counts_agree_with_the_exact_probabilities` | |
| Study note, log | `docs/study/phase7.md`, `logs/experiment_log.md` (E7.1) | |

**Annotated excerpt** (`surface.detection_probabilities`, the heart of the `gates`/`all` predictions):

```python
keep = np.ones(circuit.num_detectors)
for position, name, qubits, p in noise_locations(circuit):          # every independent place noise can strike
    flip_chance = np.zeros(circuit.num_detectors)
    for letters, chance in fault_paulis(name, p).items():            # every Pauli it can produce, with its probability
        detectors, _ = run_once(with_fault(circuit, position, qubits, letters))   # D.4: its symptoms, exactly
        flip_chance += chance * detectors                            # q = chance this location flips each detector
    keep *= 1 - 2 * flip_chance                                      # (15.1), one factor per location
return (1 - keep) / 2
```

Algorithmic purpose: exact probabilities without sampling. Scientific purpose: E7.1's predictions for gate noise, which the tests show equal both the hand formulas
(where these exist) and Stim's own error analysis. *A subtle point:* one location's Paulis are mutually exclusive, so their chances add into one $q$ per location before the
odd-number rule is applied. That is right because a location produces at most one Pauli. (The same function, split by source, gave the table at the end of D.6.)

## H. Common misconceptions

1. **"A detection event means the check is $-1$."** It means the check *changed* (or disagrees with the known start, or with the readout) (D.2).
2. **"Repeating the measurement is for averaging."** It is for telling measurement errors (one change, then back) from data errors (a lasting change) (D.1, D.4).
3. **"Every fault fires two detectors."** Boundary faults fire one, $Y$ errors four, $Z$ errors before round 1 none, and circuit faults can fire more (D.4).
4. **"A measurement error can cause a logical error by itself."** It cannot flip the observable; it can only mislead the decoder (D.1, D.5).
5. **"The $X$-type checks are not measured in round 1."** They are measured, and the results are fair coins, so they get no detector (D.2).
6. **"E7.1 measured a logical error rate."** No decoder was involved; it tested firing rates (D.6).
7. **"All detectors of one kind have the same firing probability."** Under gate noise they depend on position, as the $d = 5$ comparison in D.6 shows.
8. **"Detection events of one shot are independent."** Faults fire several detectors at once, so they are correlated; means still add (Example 17.4).

## I. Exercises

Solutions: [solutions/ch17_solutions.md](solutions/ch17_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**17.1** Explain, with the $Z(0,4)$ example of D.1, why trusting one noisy round is harmful, and how a second round helps.

**17.2** What is the difference between a syndrome history and a list of detection events? Can you recover one from the other?

**17.3** Why does a measurement error of an $X$-type check in round 1 of a $Z$-basis memory fire only one detector?

### Mathematical and computational

**17.4** Only measurement flips, $p = 0.01$. Compute the firing probability of a middle-slice detector, and explain why it is not $p$.

**17.5** Only reset flips, $p = 0.001$. Compute the slice-0 firing probability of a weight-2 and of a weight-4 $Z$-type check.

**17.6** Derive the 18 mechanisms of the $X$-type graph of the twin model ($d = 3$, $r = 3$) yourself, including the merges.

**17.7** In the linked `"dep"` model, why do $Y$ errors before round 1 add no new mechanism, while $Y$ errors before rounds 2 and 3 add 9 each? Which of the 18 fire exactly 2 detectors?

**17.8** Prove that the observable $L$ of D.5 is unchanged when the net $X$ error is multiplied by an $X$-type stabilizer.

**17.9** Derive the `data` row of the E7.1 formula table for an $X$-type check at $t = 1$, and explain why the `data` arm's final-slice detectors never fire.

### Project-related

**17.10** Pick one row of `results/phase7_detection_rates.csv`. Recompute its prediction (formula or Stim's error model), its Wilson interval and its exact two-sided p-value, and check the
`disagrees` column against the rule.

**17.11** Using `surface.noise_locations` and `surface.with_fault`, reproduce three rows of the table in D.4 for $d = 5$ instead of $d = 3$ (choose your own qubits). Predict the events first.

### Substantial independent exercise

**17.12** *The $X$/$Z$ gap, independently.* Reproduce the first-order breakdown at the end of D.6 with your own code (you may use `noise_locations` and `run_once`). *Acceptance criteria*, fixed
before running: (a) your first-order totals for the six detectors equal the table to 3 significant figures; (b) for two detectors of your choice in equivalent positions of $d = 7$
(one of each type) the non-$H$ terms agree; (c) you give, for $X(4,2)$ and $Z(2,2)$ at $d = 5$, a list of the neighbouring CNOT faults responsible for the 16 $p/15$ difference, and
check that the "diagonal neighbours" reading of D.6 is right or say why not. Report what you find either way.

### Hints

- 17.1: what correction does the lightest-error rule give for that syndrome?
- 17.2: running XOR; what is unknown about an $X$-type check?
- 17.3: which detectors contain $s_0$ of an $X$-type check?
- 17.4: two results, each wrong with probability $p$.
- 17.5: count the flips that touch $s_0$: data qubits and the measure qubit.
- 17.6: list each data qubit's $X$-type checks; look for equal lists.
- 17.7: what does the $Z$ part of a $Y$ do before round 1?
- 17.8: how many qubits does an $X$-type check share with the top row?
- 17.9: $Z$ or $Y$ flip an $X$-type check; when does data noise happen?
- 17.10: `scipy.stats.binom` or `qec.stats`; the rule is $p < 0.01/240$.
- 17.11: `surface.detector_table` names the detectors.
- 17.12: classify each fault by whether its qubits include the detector's own measure qubit.

## J. Chapter summary

**Main concepts.**
- Noisy measurements make a single syndrome untrustworthy; repeated rounds separate lasting changes (data errors) from one-off ones (measurement errors).
- A detector compares a check with its previous value (or the known start, or the final readout); the $Z$-basis memory has $r(d^2-1)$ of them.
- Detection events and the syndrome history carry the same information about the noise.
- Single faults light up one or two neighbouring points of a space-time grid: data errors in space, measurement errors in time, single events at boundaries; $Y$ errors combine
  both types.
- The observable is the top row's readout parity, a function of the net error's class; measurement errors cannot flip it.
- E7.1 confirmed, at 240 points and 58 million shots, that detectors fire exactly as the noise model predicts.

**Important formulas.** D.2's detector table · (17.1) counts · E7.1's formula table · $8p/3$ for the $H$ gates of an $X$-type check.

**Key conclusions.** The decoders of Phases 8–10 work on detection events, not syndromes. Every number they see has been checked against an exact prediction for the noise
model used. The project's whole simulation pipeline rests on E7.1 together with the tests of Chapter 16.

**Connections.** Chapter 18 states the decoding problem on these graphs; Chapter 19 matches events; Chapter 20 treats the four noise settings as noise models; Chapters 24–25
use the mixed $Y$ mechanisms (correlations).

**Readiness checklist.**
- [ ] I can write every detector of a memory experiment as an XOR and say which slices contain which checks.
- [ ] I can convert a syndrome history to detection events and back.
- [ ] I can predict the events of any single data, measurement, reset or readout fault.
- [ ] I can derive E7.1's formulas and check one CSV row by hand.
- [ ] I can explain the $X$/$Z$ firing gap and its position part.

**Next:** Chapter 18, the decoding problem.

## K. References

- E. Dennis, A. Kitaev, A. Landahl, J. Preskill, "Topological quantum memory", *J. Math. Phys.* **43**, 4452–4505 (2002), doi:10.1063/1.1499754, arXiv:quant-ph/0110143
  (verified in session 5). Repeated syndrome measurement and the space-time picture of surface-code errors (that the paper contains these ideas in this form is recalled,
  UNVERIFIED; the companion's statements rest on its own checks).
- A. G. Fowler, M. Mariantoni, J. M. Martinis, A. N. Cleland, *Phys. Rev. A* **86**, 032324 (2012), arXiv:1208.0928 (verified in session 5). Detection events and syndrome
  rounds in practice.
- C. Gidney, "Stim: a fast stabilizer circuit simulator", *Quantum* **5**, 497 (2021), arXiv:2103.02202 (verified in session 3). Detectors, `compile_m2d_converter`, the generated
  circuits.
- Statistics of D.6: Wilson (1927) and Bonferroni, see Chapter 10's references and the bibliography.
- Repository: `src/qec/surface.py`, `tests/test_surface.py`, `scripts/phase7_detection_rates.py`, `results/phase7_detection_rates.csv`, `logs/experiment_log.md`,
  `docs/study/phase7.md`.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch17.py` (68 checks, all PASS on 2026-11-25; deterministic, about 10 s; output saved next to the script). The
script was written before the text. Hand predictions that held: the detector formula of D.2 against Stim in both bases; the history ⇄ events relations; the counts; all 19
single-fault rows (including Example 17.1); the decoding-graph counts 40/18 with their splits, the 18 mixed $Y$ mechanisms and their sizes; the three formula rows of E7.1
against the enumeration and the CSV; every cell of the log's table; the never-firing points; the miss count and its tail probability; the $H$ term $40\,p/15$. Wrong or
unknown at first: (1) the number of reset-noise locations on a measure qubit (I guessed 3; there are 4, one after the final `MR`, which affects nothing; printed, not
asserted); (2) the shot count of Example 17.3 (my hand arithmetic gave 20,816; $\lceil 1000/0.0480396\rceil = 20{,}817$); (3) a bug in my own check: an exact float comparison of $\frac12(1-(1-2p)^2)$ with $2p(1-p)$, which differ in the last bit; now compared with a tolerance. The
position effect in the $X$/$Z$ gap was found in a scratchpad exploration *before* the check that now pins it was written; it is therefore an observation, re-checked, not a
prediction.

| Item | How checked | Result |
|---|---|---|
| D.1 $1-(1-q)^4$ | arithmetic | PASS |
| D.2 detector XORs vs `compile_m2d_converter` (4 configurations, both bases); history ⇄ events; first-round $X$ coins | Stim sampling | PASS |
| D.3 (17.1), slices, boundary slices hold one type: 10 circuits | `expected_counts`, `circuit_counts` | PASS |
| D.4 19 single/double faults; `with_fault` cross-check; twin/dep error-model graphs | Stim, own inserter | PASS |
| D.6 formulas = enumeration (3 arms, all detectors, $d = 3$); CSV predictions = formulas and = Stim's error model; log table; zero points; misses and tail; p-values (SciPy) and Wilson (own); note example; JSON; note table; events per shot | CSV, JSON, Stim, SciPy | PASS |
| D.6 $X$/$Z$ gap: $H$ term, equal interior terms at $d = 7$, the $d = 3$ and $d = 5$ pairs, exact gaps | first-order enumeration with `surface` functions | PASS |
| Examples 17.1–17.4; Exercises 17.4, 17.5, 17.10 (one CSV row by hand), 17.11 ($d = 5$ fault) | as above | PASS |
| D.2 table, D.4 rules, D.5 class argument, E7.1 formula derivations, the $H$ term | by hand | DERIVED |
