# Chapter 20. Noise Models Revisited: Code Capacity, Phenomenological, Circuit Level; DEP and TWIN

*Volume III, Chapter 20. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 3–5 hours.
Target levels: L1 (say what each noise model assumes and leaves out) and L2 (count a circuit's fault locations, derive how Stim represents
a depolarizing channel, and derive why plain matching cannot tell DEP from TWIN).*

*Section numbering.* The syllabus outline numbers this chapter's topics 20.1–20.6; here they are D.1–D.6 in the same order. Chapters 1–19
are in Volumes I–II; this chapter leans on Chapter 7 §D.6–D.7 (correlated errors, the three levels), Chapter 15 §D.5–D.6 (detector error
models) and Chapters 16–17 (the surface-code circuit and its detection events).

---

## A. Learning objectives

After this chapter you should be able to:

1. **State** what each of the three noise levels lets fail and what it assumes perfect, and count the noise locations of the repository's
   circuits at each level.
2. **Explain** what each of Stim's four noise arguments adds to a generated circuit, and why the repository's one-parameter model is a choice.
3. **Trace** a single fault inside the syndrome circuit to the detection events it causes, including "diagonal" space-time events and hook faults.
4. **Derive** how Stim turns `DEPOLARIZE1(p)` and `DEPOLARIZE2(p)` into independent error mechanisms, and check the probabilities against
   Stim's detector error model.
5. **Derive** why DEP and TWIN have the same marginal rates but different correlations, and why plain matching fails exactly as often in both,
   while correlated matching can gain only in DEP.
6. **List** what none of the project's noise models include, and say why that limits every conclusion of Phases 7–10.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Pauli channels, depolarizing $p/3$, flips $2p/3$ | Chapter 7 §D.2–D.3 (Vol. I) | D.1, D.4, D.5 |
| Two-qubit depolarizing: marginals $4p/5$; the X/Z link inside $Y$ | Chapter 7 §D.6 (Vol. I) | D.3–D.5 |
| The three levels of noise model | Chapter 7 §D.7 (Vol. I) | D.1 |
| Errors spread through CNOT (X forward, Z backward) | Chapter 6 §D.7 (Vol. I) | D.3 |
| Detector error models, merging, decomposition | Chapter 15 §D.5–D.6 | D.4, D.5 |
| The CNOT schedule and hook faults | Chapter 16 §D.6 | D.3 |
| Detection events in space and time; Stim's four settings in E7.1 | Chapter 17 §D.4, §D.6 | D.2, D.3 |
| Plain and correlated matching | Chapter 19 §D.2, §D.4 | D.5 |
| Fisher's two-sample test | Chapter 21 §D.4 (next chapter; one use here) | D.5 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch20.py` (Stim 1.16.0, PyMatching 2.4.0, project
environment). E10.3's numbers were re-derived from `results/phase10_compare.csv`.

## C. Motivation and intuition

Every logical error rate in this project is "the rate *under a noise model*". Phase 4's Shor code, Phase 8's decoders, Phase 9's crossings
and Phase 10's gain from correlated matching are all statements about simulated Pauli errors placed in particular spots. Change where errors
may happen, and every number changes. Change which errors are linked to which, and a decoder that exploits the link may suddenly look
brilliant or useless.

So before reading Phases 9 and 10 critically (Chapters 22–25), you need to know *exactly* which noise the repository simulates. Where
can an error strike? How does one fault spread into several detection events? How does Stim hand all this to a decoder? And what do the two
special models of Phase 10, DEP and TWIN, keep the same and what do they change? This chapter answers these questions with counts you can check.

## D. Formal theory

### D.1 Three levels, as circuits

Chapter 7 §D.7 defined the levels in words (`docs/noise_models.md` is the repository's source). Here they are as Stim circuits for the
distance-3 surface code with $r = 3$ rounds (Z basis). A **noise location** is one entry of `surface.noise_locations`: one qubit of a
single-qubit noise instruction, or one pair of a `DEPOLARIZE2`.

| Level | Circuit in the repository | Noise locations | Stim mechanisms (DEM entries) | Mechanisms by number of detectors |
|---|---|---|---|---|
| Code capacity | `memory_circuit(3, 1, before_round_data_depolarization=p)` | 9 | 7 | 1: 4, 2: 3 |
| Phenomenological-like (DEP) | `noise_model_circuit("dep", 3, 3, "z", p)` | 60 | 76 | 1: 24, 2: 42, 3: 8, 4: 2 |
| The same with independent X/Z (TWIN) | `noise_model_circuit("twin", 3, 3, "z", p)` | 87 | 58 | 1: 24, 2: 34 |
| Circuit level | `memory_circuit(3, 3, p=p)` | 197 | 219 | 1: 24, 2: 82, 3: 76, 4: 37 |

(All verified. The mechanism counts agree with Chapters 19, 17, 17 and 15.)

**Counting the circuit-level locations (DERIVED, verified for four circuits).** Per round:
- `DEPOLARIZE1` after each H: the $(d^2-1)/2$ X-type measure qubits get two H gates, so $d^2-1$ locations;
- `DEPOLARIZE2` after each CNOT: $4d(d-1)$ CNOTs (Chapter 16 §D.4);
- data depolarizing before the round: $d^2$;
- a flip before each measure-qubit readout: $d^2-1$;
- a reset flip after each measure-and-reset: $d^2-1$.

Once:
- reset flips on all $2d^2-1$ qubits at the start;
- flips before the $d^2$ final data readouts.

$$
L(d, r) = r\big[3(d^2-1) + 4d(d-1) + d^2\big] + 3d^2 - 1 , \tag{20.1}
$$

so $L(3,3) = 197$, $L(5,5) = 959$, $L(7,7) = 2673$. By instruction, the 197 are 51 `DEPOLARIZE1` (24 after H + 27 on data), 72 `DEPOLARIZE2` and 74
`X_ERROR` (33 measurement + 41 reset flips).

**Why the mechanism count is not the location count.** A `DEPOLARIZE2` location can produce 15 different Paulis, a `DEPOLARIZE1` three. The 197
locations therefore have $51\times3 + 72\times15 + 74 = 1307$ possible single-fault Paulis. Many fire no detector and flip nothing (they are dropped), and many
have identical symptoms (they are merged, Chapter 15 (15.2)). What remains are 219 mechanisms. The DEP circuit goes the other way, 60 locations but 76
mechanisms, because a depolarizing data error splits into X, Y and Z mechanisms with different symptoms.

### D.2 Stim's four noise arguments

The repository's circuit-level model sets all four of Stim's arguments to the same $p$ (`surface.memory_circuit(..., p=p)`; Chapter 17 §D.6 measured
each one's detector firing rates in E7.1). Alone, each adds these locations to the $d = 3$, $r = 3$ circuit (verified):

| Argument | What it adds | Locations |
|---|---|---|
| `after_clifford_depolarization` | `DEPOLARIZE1` after every H, `DEPOLARIZE2` after every CNOT | 24 + 72 = 96 |
| `before_round_data_depolarization` | `DEPOLARIZE1` on each data qubit at the start of each round | 27 |
| `before_measure_flip_probability` | a flip before every measurement (measure qubits each round; data at the end) | 33 |
| `after_reset_flip_probability` | a flip after every reset (all qubits at the start; measure qubits after each round) | 41 |

**What "$p = 0.001$" means here.** Every location has total fault probability $p$, so the expected number of *fault events* per shot is
$197p = 0.197$ (DERIVED). The sum of Stim's mechanism probabilities is smaller, 0.171 at $p = 0.001$, because harmless faults are dropped and merging
combines probabilities (computed). Either way, at $p = 0.001$ a typical shot has zero or one fault, and at $p = 0.01$ about two. That is why the
leading behaviour of the logical error rate is set by *pairs* of faults at $d = 3$ (Chapter 21 §D.8).

**One parameter is a modelling choice, not physics.**
- Real devices have different error rates for gates, measurements, resets and idling.
- Waiting qubits get no error of their own in Stim's generated circuits. The once-per-round data depolarizing is the only stand-in (`docs/noise_models.md`).
- Flips are $X$ errors for the $Z$-basis memory, and $Z$ errors for the $\pm$ resets and measurements of the $X$-basis memory.
- Because conventions differ (for example "$p$" vs "$4p/3$" for depolarizing, Chapter 7 §D.2 (Vol. I)), thresholds from different sources are
  comparable only within one convention (open questions A1–A2).

### D.3 How a single fault spreads

Chapter 17 §D.4 traced faults *between* rounds. Inside a round, the CNOT schedule (Chapter 16 §D.6) decides when each check "looks" at each data qubit. A
fault in the middle of a round can therefore be seen by some checks in this round and by others only in the next. Two hand derivations for the $d = 3$
circuit, both in the second round (its detectors are in slices 1 and 2), both verified by inserting the fault with `surface.with_fault`:

**(a) A data error halfway through the round: a diagonal edge.**
- *The fault.* After CNOT layer 2, the `DEPOLARIZE2` on the pair (measure qubit of $X(4,2)$, data $(3,3)$) produces $I\otimes X$: an $X$ on $(3,3)$.
- *Who sees it this round.* $Z(2,2)$ visited $(3,3)$ in layer 1, before the error, so it misses it. $Z(4,4)$ visits $(3,3)$ in layer 4, after the error,
  so it sees it.
- *Events.* $s_1(4,4)$ flips, giving event $(4,4,1)$. $s_2(2,2)$ flips, giving event $(2,2,2)$.
- *Reading.* One fault, two events in different slices **and** different places: a *diagonal* edge of the space-time graph. Phenomenological noise never
  makes one. The observable is not flipped.

**(b) A hook fault.**
- *The fault.* After layer 2, the `DEPOLARIZE2` on the pair (measure qubit of $X(2,4)$, data $(1,5)$) produces $X\otimes I$, an $X$ on the measure qubit.
  The remaining CNOTs copy it to $(3,3)$ (layer 3) and $(1,3)$ (layer 4).
- *This round.* $Z(4,4)$ sees $(3,3)$ in layer 4. $Z(2,2)$ visits $(3,3)$ in layer 1 and $(1,3)$ in layer 3, so it misses both. $Z(0,4)$ visits $(1,3)$ in
  layer 2, so it misses it.
- *Next round.* $Z(2,2)$ sees both errors (an even number: no change). $Z(0,4)$ sees $(1,3)$.
- *Events.* $(4,4,1)$ and $(0,4,2)$. The X-type check's own result is unchanged: the $X$ on its measure qubit becomes a $Z$ at the final $H$ and does not
  flip a $Z$-basis measurement.

**How many detectors can one fault fire?** Over all 1,307 single-fault Paulis of this circuit: 141 fire nothing, 392 one, 496 two, 208 three and
70 four. No single fault fires more than four detectors (observed). Mechanisms that fire more than two detectors are not edges of a matching graph, so
`decompose_errors=True` splits them (Chapter 15 §D.6). Despite all this spreading, Stim's search still finds no undetectable logical error with fewer than 3
graph-like faults (`shortest_graphlike_error` = 3; Chapter 16 §D.6, open question A10, closed).

### D.4 From channels to independent mechanisms

A detector error model is a list of **independent** mechanisms (Chapter 15 §D.5). But the three outcomes $X$, $Y$, $Z$ of one `DEPOLARIZE1` are mutually
*exclusive*: at most one happens. How does Stim represent a channel of exclusive outcomes by independent events?

**Derivation for `DEPOLARIZE1(p)` (DERIVED).** Replace the channel by three independent mechanisms, "apply $X$", "apply $Y$", "apply $Z$", each with probability
$q_1$. Several of them can now happen together, and their product is again a Pauli up to phase: $XY \propto Z$, $XYZ\propto I$, and so on. Count when the net
result is $I$: none happens, or all three happen:

$$
\Pr(\text{net } I) = (1-q_1)^3 + q_1^3 = 1 - 3q_1 + 3q_1^2 .
$$

Net $X$ happens when $X$ alone happens, or $Y$ and $Z$ together: $q_1(1-q_1)^2 + q_1^2(1-q_1) = q_1(1-q_1)$. The same holds for $Y$ and $Z$. To reproduce
depolarizing exactly we need $q_1(1-q_1) = p/3$, which also gives $\Pr(I) = 1-p$:

$$
3q_1(1-q_1) = p \quad\Longleftrightarrow\quad q_1 = \tfrac12\Big(1 - \sqrt{1 - 4p/3}\Big). \tag{20.2}
$$

At $p = 0.03$: $q_1 = 0.010102$, slightly more than $p/3 = 0.01$. Stim's error model of a one-qubit test circuit lists exactly three mechanisms of
probability 0.010102 (verified). At $p = 0.001$ the difference is tiny ($3.3344\times10^{-4}$ vs $3.3333\times10^{-4}$).

**⭑ `DEPOLARIZE2(p)` (DERIVED).** The same idea with 15 mechanisms, one per non-identity two-qubit Pauli, each with probability $q_2$. Think of two-qubit Paulis
(ignoring phase) as 4-bit vectors added by XOR. For a "parity test" $\chi$ that splits the 16 Paulis into two halves, exactly 8 non-identity Paulis flip it, so
$\mathbb E[(-1)^{\chi}] = (1-2q_2)^8$ for each of the 15 non-trivial tests. Averaging over all 16 tests gives

$$
\Pr(\text{net } I) = \tfrac{1}{16}\big(1 + 15(1-2q_2)^8\big) = 1 - p \quad\Longleftrightarrow\quad q_2 = \tfrac12\Big(1 - \big(1 - \tfrac{16p}{15}\big)^{1/8}\Big). \tag{20.3}
$$

At $p = 0.03$: $q_2 = 0.0020286$ (vs $p/15 = 0.002$). Stim lists 15 mechanisms of exactly that probability. An exact convolution of the 15 independent
mechanisms confirms that each non-identity Pauli then has probability exactly $p/15$ (verified).

**Why this matters.** (20.2) is the key to the next section. In a DEP circuit, the X part of a data error comes from two independent mechanisms, "$X$" and the
X component of "$Y$", each with probability $q_1$.

### D.5 DEP and TWIN: same marginals, different correlations

**The two models** (`surface.noise_model_circuit`, `surface.uncorrelated_twin`; `docs/noise_models.md`).
- **DEP:** each data qubit gets `DEPOLARIZE1(p)` before every round, and every measurement is flipped with probability $p$. Gates and resets are perfect.
- **TWIN:** the same, but each `DEPOLARIZE1(p)` is replaced by `X_ERROR(2p/3)` and, independently, `Z_ERROR(2p/3)`.

**Marginals and correlations (DERIVED; Chapter 7 §D.6 (Vol. I)).** For one data qubit in one round:

| | DEP | TWIN |
|---|---|---|
| X part (an $X$ or $Y$) | $2p/3$ | $2p/3$ |
| Z part (a $Z$ or $Y$) | $2p/3$ | $2p/3$ |
| both parts | $p/3$ | $(2p/3)^2 = 4p^2/9$ |
| no error | $1-p$ | $(1-2p/3)^2$ |

At $p = 0.03$: both parts 0.01 vs 0.0004. **Each kind of error is equally likely in both models; only the link between the kinds differs.** TWIN even has
slightly *more* errors in total (no-error probability $1 - 4p/3 + 4p^2/9 < 1-p$ for $p < 3/4$).

**Theorem 20.1 (plain matching cannot tell DEP from TWIN; DERIVED).** For the $Z$-basis memory, plain matching (`decoders.stim_matching`) has the same
logical failure probability in DEP and in TWIN.

*Proof.*
1. *What fails.* The observable ($\bar Z$) is flipped only by X parts, and only the Z-type detectors see X parts. Plain matching, built with
   `decompose_errors=True`, has no edges between Z-type and X-type detectors, so its prediction depends only on the Z-type detection events and on the
   Z-type part of its graph.
2. *The events have the same distribution.* In TWIN, each data qubit's X part is an independent `X_ERROR(2p/3)`. In DEP, by (20.2), it is the XOR of two
   independent mechanisms of probability $q_1$. That XOR has probability $2q_1(1-q_1) = 2p/3$, independently for each qubit and round. The measurement flips
   are the same in both models. So the Z-type detection events and the observable have exactly the same joint distribution.
3. *The graph is the same.* Stim and PyMatching combine the two $q_1$ mechanisms into one edge of probability $2p/3$, so the weights are equal too.

Same input distribution, same decoder: same failure probability. $\square$

*Checks.*
- PyMatching's graphs for DEP and TWIN ($d = 3$, $r = 3$, $p = 0.03$) have the same 40 Z-type edges with the same probabilities to $10^{-12}$.
- On 20,000 sampled shots the two plain matchers give identical predictions.
- In TWIN, correlated matching predicts exactly as plain matching on every shot, because there is no linked mechanism to use.

(All verified.) The repository's `docs/noise_models.md` states the event equality as "DERIVED and tested". The mechanism-level argument above explains why
it holds for Stim's representation.

**E10.3, read with Theorem 20.1** (SIMULATED by the repository; re-derived from `results/phase10_compare.csv`, part A). The run covered $d = 3, 5, 7$ and
$p = 0.012$–$0.031$, with 5,000,000 shots per point and model, 18 points per model.
- **DEP:** correlated matching failed less often than plain at **18 of 18** points; plain/correlated from 1.07 to 2.02.
- **TWIN:** plain and correlated gave the **same prediction on every one of 90,000,000 shots**, as the theorem's last check predicts.
- **Plain matching, DEP vs TWIN:** the failure counts agree at every point. The smallest Fisher p-value is 0.021 (1 of 18 below 0.05, where 0.9 are expected
  by chance), well above $0.01/18$. Theorem 20.1 says they should agree, because the two distributions are identical. (This comparison was computed for this
  chapter; it is not one of the repository's pre-registered tests.)

So the TWIN control isolates the X/Z link cleanly:
- it changes nothing that plain matching can see;
- it removes exactly what correlated matching uses.

Chapters 24–25 analyse the size of the DEP gain. Note the scope: this control exists for data-qubit noise only. There is no twin for `DEPOLARIZE2` gate noise
(`uncorrelated_twin` refuses it; contribution opportunity R12).

### D.6 What none of the models include

Every noise model in the repository is **independent Pauli noise at fixed locations**. Real hardware has more (ESTABLISHED in general terms; the list
below is recalled, not checked against a specific source):
- **Leakage:** a qubit leaves its two levels; it is no longer described by $X$, $Y$, $Z$ at all.
- **Coherent errors:** small systematic over-rotations whose amplitudes can add up from round to round, instead of probabilities adding.
- **Crosstalk and correlated noise:** errors on several qubits at once beyond a two-qubit gate's own depolarizing, or correlated over time (drift).
- **Idle errors:** a waiting qubit decoheres. In Stim's generated circuits only the once-per-round data depolarizing stands in for it; measure qubits waiting
  for others get nothing.
- **Non-uniform rates:** every location here has the same $p$.

Consequences for the project: every logical error rate, crossing and gain in Phases 7–10 is a statement about *this* model. A crossing near $p = 0.007$
(Phase 9) says nothing directly about a device with $p = 0.007$ two-qubit errors. The repository says so (`REPORT.md` §6), and so must you when you present it.

## E. Worked examples

### Example 20.1 (introductory): counting locations for $d = 5$, $r = 5$

By (20.1): per round, $3\cdot24 + 4\cdot5\cdot4 + 25 = 72 + 80 + 25 = 177$; times 5 rounds, 885; plus $3\cdot25 - 1 = 74$ once: **959** locations (verified).

### Example 20.2 (introductory): Stim's $q_1$ at $p = 0.001$

$q_1 = \frac12(1 - \sqrt{1 - 0.004/3}) = 3.3344\times10^{-4}$, against $p/3 = 3.3333\times10^{-4}$ (verified). The difference matters only at large $p$, e.g. 1% at
$p = 0.03$.

### Example 20.3 (project-related): reading one pair of E10.3 rows

$d = 3$, $p = 0.012$, DEP: plain 62,080 failures, correlated 57,227. Of the shots, 51,081 failed with both decoders, 10,999 only with plain and 6,146 only with
correlated. Ratio $62080/57227 = 1.085$. The TWIN row at the same point has `only_plain` = `only_correlated` = 0: the two decoders never disagree (verified for all
18 TWIN rows). Chapter 24 explains how the paired counts give the ratio's interval.

### Example 20.4 (project-related): a diagonal edge, predicted

Repeat derivation (a) of D.3 for an $X$ error on $(3,3)$ that appears after layer 3 instead of layer 2. $Z(2,2)$ (layer 1) still misses it, and $Z(4,4)$ (layer
4) still sees it, so the events are the same, $(4,4,1)$ and $(2,2,2)$. After layer 4 both checks have already visited $(3,3)$, so it behaves like an error
*between* rounds: $(2,2,2)$ and $(4,4,2)$, a space-like pair (all three cases verified).

## F. Visual summary

```
  LEVEL            where errors strike (d=3, r=3)                 locations  mechanisms  sizes (#detectors)
  code capacity    data, once, perfect checks                          9          7       1-2
  DEP              data each round + measurement flips                60         76       1-4 (Y links X and Z)
  TWIN             same, X and Z parts independent                    87         58       1-2
  circuit level    + H, CNOT, reset noise (all four settings = p)    197        219       1-4
                   L(d,r) = r[3(d²−1) + 4d(d−1) + d²] + 3d² − 1     (20.1)
  ONE FAULT INSIDE A ROUND   seen now by some checks, next round by others -> diagonal space-time edges; hooks
  CHANNEL -> INDEPENDENT MECHANISMS   DEPOLARIZE1: 3 x q1, 3q1(1−q1) = p          (20.2)
                                      DEPOLARIZE2: 15 x q2, (1−2q2)^8 = 1 − 16p/15 (20.3)
  DEP vs TWIN      same X-part and Z-part rates (2p/3); both parts p/3 vs 4p²/9
                   plain matching: identical failure probability (Thm 20.1); correlated: gains only in DEP (E10.3: 18/18 vs never differs)
  NOT MODELLED     leakage, coherent errors, crosstalk/drift, idle errors, non-uniform rates
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Channel definitions, the three levels | `docs/noise_models.md`; `src/qec/noise.py` | the repository's own reference for this chapter |
| Circuit-level memory circuit | `surface.memory_circuit`, `surface.NOISE_ARGUMENTS` | four settings, all $p$ by default |
| DEP, TWIN | `surface.noise_model_circuit`, `surface.uncorrelated_twin` | TWIN refuses `DEPOLARIZE2` and other linked noise |
| Noise locations and single faults | `surface.noise_locations`, `surface.fault_paulis`, `surface.with_fault`, `surface.run_once` | D.1, D.3 |
| Error mechanisms | `decoders.fault_list` (Stim's DEM as arrays) | D.4; Chapter 21 §D.8 |
| E10.3 | `scripts/phase10_compare.py`, `results/phase10_compare.csv` (part A), `docs/experiment_plan.md` | D.5; Chapter 25 |
| Tests | `tests/test_surface.py` (`test_memory_circuit_arguments`, the single-error tests), `tests/test_noise.py` | |
| Study notes | `docs/study/phase3.md`, `docs/study/phase7.md`, `docs/study/phase10.md` | |

**Annotated excerpt** (`surface.uncorrelated_twin`):

```python
elif instruction.name == "DEPOLARIZE1":
    p = instruction.gate_args_copy()[0]
    twin.append("X_ERROR", instruction.targets_copy(), 2 * p / 3)   # X part: same probability as in DEP
    twin.append("Z_ERROR", instruction.targets_copy(), 2 * p / 3)   # Z part: same probability, now independent
elif instruction.name in _LINKED_NOISE:                              # e.g. DEPOLARIZE2: no simple twin exists
    raise ValueError(f"no uncorrelated twin is defined for circuits with {instruction.name}")
```

Algorithmic purpose: build the control circuit. Scientific purpose: Theorem 20.1 makes TWIN invisible to plain matching, so any difference between the decoders in DEP
must come from the X/Z link.

## H. Common misconceptions

1. **"Circuit-level noise means more of the same errors."** It also means *new kinds* of events: diagonal edges, hooks, mechanisms with three or four detectors (D.3).
2. **"$p$ is the probability that a shot has an error."** At $p = 0.001$ the $d = 3$ circuit expects about 0.2 fault events per shot (D.2).
3. **"Stim uses $p/3$ per Pauli in its error model."** It uses independent mechanisms of probability $q_1$ from (20.2), which reproduce the channel exactly (D.4).
4. **"TWIN has fewer errors than DEP."** It has the same rate of each kind and slightly more errors in total; only the link is gone (D.5).
5. **"If correlated matching beats plain in DEP, it is just a better decoder."** In TWIN the two never disagree; the gain comes from the link, which TWIN removes (D.5).
6. **"These models describe real qubits."** They omit leakage, coherent errors, crosstalk, idling and uneven rates (D.6).

## I. Exercises

Solutions: [solutions/ch20_solutions.md](solutions/ch20_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**20.1** For each of the three levels, name one error that the model allows and one that it does not.

**20.2** Why are there 219 mechanisms for 197 locations, while the DEP circuit has 76 mechanisms for 60 locations?

**20.3** Explain in your own words why the TWIN control works for testing correlated matching.

### Mathematical and computational

**20.4** Derive (20.2), and evaluate $q_1$ at $p = 0.001$ and $p = 0.3$.

**20.5** Derive (20.1) and evaluate $L(7,7)$.

**20.6** The $X$-basis memory of $d = 3$, $r = 3$ has the same 197 locations but 221 mechanisms (E9.1's fault list). Give a reason why the count can differ.

**20.7** ⭑ Derive (20.3) using the parity-test (character) argument, and check that $q_2 \approx p/15$ for small $p$.

**20.8** Show that the TWIN data error has no-error probability $(1-2p/3)^2$, and compare it with DEP's $1-p$ at $p = 0.03$.

**20.9** Redo derivation (b) of D.3 for a $Z$ fault on the measure qubit of $Z(2,2)$ after layer 2 in the second round. Which data qubits does it reach, and which
detectors fire? (Use Chapter 16's schedule; predict first.)

### Project-related

**20.10** With `surface.noise_locations` and `surface.with_fault`, reproduce derivations (a) and (b) of D.3, then your answer to 20.9.

**20.11** Print `decoders.stim_matching(...).edges()` for DEP and TWIN at $d = 3$, $r = 3$, $p = 0.03$ and confirm the 40 Z-type edges agree. What happens to the
X-type part of the graph?

### Substantial independent exercise

**20.12** *DEP vs TWIN for plain matching, pre-registered.* Plan an experiment that tests Theorem 20.1 at $d = 3$ and $d = 5$, $r = d$, $p = 0.02$. *Acceptance criteria*,
fixed before running:
- (a) a written plan: shots, seeds, the test (Fisher, Chapter 21 §D.4) and the decision rule with a stated level;
- (b) the two models sampled with *different* seeds;
- (c) the verdict reported against the plan;
- (d) an explanation of why a significant difference would point to a bug (in your code or in an assumption) rather than to physics.

### Hints

- 20.1: D.1 table and Chapter 7 §D.7 (Vol. I).
- 20.2: count Paulis per location, then think about merging and about $Y$.
- 20.3: what does each decoder see, and what does TWIN change?
- 20.4: net $I$ = none or all three.
- 20.5: list per-round and one-time locations.
- 20.6: the $X$-basis circuit has different first and last rounds (Chapter 15 §D.7).
- 20.7: a non-trivial parity test is flipped by 8 of the 15 non-identity Paulis.
- 20.8: two independent "no" answers.
- 20.9: a $Z$ on the target of a CNOT is copied to the control.
- 20.10: find the `DEPOLARIZE2` position by its qubit pair, as the verification script does.
- 20.11: `pymatching.Matching.edges()`.
- 20.12: reuse `decoders.count_stim_failures`.

## J. Chapter summary

**Main concepts.**
- The three levels differ in where errors strike. The $d = 3$, $r = 3$ circuits have 9, 60 (DEP), 87 (TWIN) and 197 (circuit level) noise locations, and 7, 76, 58,
  219 mechanisms.
- Stim's four settings add gate, data, measurement and reset noise; the repository sets all four to one $p$, which is a modelling choice.
- One fault inside a round can cause diagonal space-time edges and hooks; a single fault fires at most four detectors here.
- Stim represents depolarizing channels by independent mechanisms with probabilities (20.2) and (20.3).
- DEP and TWIN share every marginal rate but not the X/Z link, so plain matching cannot tell them apart (Theorem 20.1), and correlated matching can gain only in DEP.
- No model includes leakage, coherent errors, crosstalk, idling or uneven rates.

**Important formulas.** (20.1) noise locations · (20.2) $q_1$ · (20.3) $q_2$ · Theorem 20.1.

**Key conclusions.** The repository's noise is well defined and countable. Its Phase 10 control is clean in the precise sense of Theorem 20.1. And all of its
conclusions are about independent Pauli noise.

**Connections.** Chapter 21: statistics of rare failures and exact bounds from the fault list. Chapter 22: thresholds. Chapters 24–25: the size and origin of the
correlated gain.

**Readiness checklist.**
- [ ] I can count the noise locations of a generated circuit.
- [ ] I can say what each of Stim's four settings adds.
- [ ] I can trace a mid-round fault to its detection events.
- [ ] I can derive $q_1$ and explain why Stim needs it.
- [ ] I can prove Theorem 20.1 and say what TWIN does and does not control.
- [ ] I can list what the models leave out.

**Next:** Chapter 21, statistics for rare failures.

## K. References

- C. Gidney, "Stim: a fast stabilizer circuit simulator", *Quantum* **5**, 497 (2021), arXiv:2103.02202 (verified in session 3). Noise instructions and detector error
  models; that `DEPOLARIZE1/2` are turned into independent mechanisms with the probabilities (20.2)–(20.3) is checked here against Stim's output, not read in the paper.
- Stim 1.16.0 built-in help for `DEPOLARIZE1`, `DEPOLARIZE2`, `stim.Circuit.generated` (read by the repository's builder, `docs/noise_models.md`).
- A. G. Fowler, M. Mariantoni, J. M. Martinis, A. N. Cleland, *Phys. Rev. A* **86**, 032324 (2012) (verified in session 5): circuit-level noise in surface-code
  simulations (content recalled).
- E. Dennis, A. Kitaev, A. Landahl, J. Preskill, *J. Math. Phys.* **43**, 4452 (2002) (verified in session 5): the phenomenological model with faulty syndrome
  measurement (content recalled).
- The list in D.6 (leakage, coherent errors, crosstalk) is standard but recalled; no specific source was checked (open question A15).
- Repository: `docs/noise_models.md`, `src/qec/surface.py`, `src/qec/noise.py`, `docs/experiment_plan.md`, `logs/experiment_log.md` (E10.3).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch20.py` (28 checks, all PASS on 2026-11-26; deterministic, a few seconds; output saved next to the
script). The script was written before the text. Hand predictions that held:
- the location counts 9/60/87/197, (20.1) for four circuits, the split by instruction, 1,307 Paulis;
- the mechanism counts; the counts of each setting alone;
- both mid-round fault derivations;
- $q_1$ (20.2) against Stim; the exact convolution for $q_2$;
- the DEP/TWIN marginals, Theorem 20.1's three checks;
- every E10.3 number re-derived from the CSV, including the Fisher comparison of plain DEP vs plain TWIN.

Wrong at first and corrected:
1. my hand rounding of $q_2$ (0.0020287; it is 0.0020286, and Stim lists exactly the formula's value);
2. a check in my own script that tested nothing (it expected a list where `noise.depolarizing` returns a dict).

Observed rather than predicted: the distribution of detectors per single fault (largest 4).

| Item | How checked | Result |
|---|---|---|
| D.1 locations, mechanisms, sizes, (20.1) | `noise_locations`, Stim DEM | PASS |
| D.2 settings alone; $197p$ vs DEM sum 0.171 | same | PASS |
| D.3 two single faults; per-fault detector counts; fault distance 3 | `with_fault`, `run_once`, Stim search | PASS |
| D.4 (20.2), (20.3) against Stim's DEM; exact algebra and convolution | Stim, own code | PASS |
| D.5 marginals; matching graphs; identical predictions; E10.3 (18 + 18 rows) and Fisher | PyMatching, CSV, SciPy | PASS |
| Examples 20.1–20.4; Exercises 20.4–20.6, 20.9 | as above | PASS |
| (20.1)–(20.3), Theorem 20.1, the mid-round traces | by hand | DERIVED |
