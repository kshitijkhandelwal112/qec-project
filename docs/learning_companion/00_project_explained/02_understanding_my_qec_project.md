# Understanding My QEC Research Project — From Zero to the Actual Experiments

*Learning companion, Stage 2. First version, written 2026-11-25 by Claude (Opus 5.5) after
reading the repository (see [01_repository_audit.md](01_repository_audit.md)). Every number
below is copied from `REPORT.md` or a file in `results/`, or recomputed by
`verification/verify_session1.py` (run today, all checks passed). Evidence labels:*

*Integration note (2026-11-26, session 14): the three-qubit code's checks are now written with qubits numbered from 0
($Z_0Z_1$, $Z_1Z_2$), as in the repository and in Chapters 6–8 (they were written 1-based in v1); §5's "~1%" now carries
its UNVERIFIED label, as §4.3 already did; §4.2 Level 1 now limits "every code of size 5 or bigger" to the simulated
sizes 5–11; §7.4 item 7 and §7.5 now separate the exact $d = 3$ failure count (DERIVED) from the HYPOTHESIS about why
PyMatching is fooled (approved by the student, session 15). No number or conclusion changed. Cross-volume status:
[../CROSS_VOLUME_INTEGRATION_REPORT.md](../CROSS_VOLUME_INTEGRATION_REPORT.md).*

| Label | Meaning |
|---|---|
| **ESTABLISHED** | Standard result in textbooks or papers. Where I name a source, the bibliographic details are UNVERIFIED unless I say otherwise. |
| **DERIVED** | Worked out from stated assumptions; the steps are shown or referenced. |
| **SIMULATED** | Produced by running this repository's code; the experiment ID (E…) says which run. |
| **HYPOTHESIS** | Plausible, not tested. |
| **UNVERIFIED** | Recalled, not checked. Do not rely on it until you have checked it. |

**How to read this document.** Section 1 assumes almost nothing. Each later section uses more
vocabulary, and every term is defined the first time it appears (also in the glossary at the
end). If a section gets hard, skip to section 7 (presentation summaries) and come back after
the relevant textbook chapter. The textbook chapter that teaches each idea properly is given in
brackets, e.g. **[Ch 8]**; the full list is in [../SYLLABUS.md](../SYLLABUS.md).

**Honesty statement.** The code, tests, experiments and report in this repository were produced
by an AI coding assistant (Claude Code) under your direction over about four to five days. They
are classical computer simulations of mathematical models of noise, not experiments on quantum
hardware. Nobody has independently reviewed them. This document explains them; it does not
turn them into your own research. Part C of the companion (the contribution roadmap) is about
building work that is genuinely yours.

---

## Contents

1. [The underlying scientific problem](#1-the-underlying-scientific-problem)
2. [What the repository was created to investigate](#2-what-the-repository-was-created-to-investigate)
3. [Research methodology](#3-research-methodology)
4. [The findings of Phases 9 and 10, at three levels](#4-the-findings-of-phases-9-and-10-at-three-levels)
5. [What makes this a research-oriented project, and what does not](#5-what-makes-this-a-research-oriented-project-and-what-does-not)
6. [Limitations and scientific credibility](#6-limitations-and-scientific-credibility)
7. [Presentation-ready explanations](#7-presentation-ready-explanations)
8. [Glossary for this document](#8-glossary-for-this-document)

---

## 1. The underlying scientific problem

### 1.1 Computers make mistakes; quantum computers make many more

A classical computer stores a bit as a large physical quantity: billions of electrons on a
capacitor, or a magnetised region. A stray disturbance rarely flips it, so a modern processor
can run for a very long time without a hardware bit error. (ESTABLISHED in broad terms; I will not
quote specific failure rates.)

A **qubit** is stored in a single tiny quantum system: one ion, one superconducting circuit
behaving as an artificial atom, one photon. Small disturbances from heat, stray fields or
imperfect control pulses change its state. Every **gate** (operation) on today's qubits has a
noticeable chance of going wrong. Your QFF notes (Part 2, §5.1) give the arithmetic: if each
two-qubit gate succeeds with probability 0.97 and failures are independent, a circuit with 100
such gates runs without any failure with probability $0.97^{100} \approx 0.048$, under 5%
(DERIVED, recomputed today). Useful quantum algorithms need millions to billions of operations
(ESTABLISHED as an order of magnitude; the QFF Part 2 guest-lecture slide quotes "≈ 100M gates" for
the error-correction regime). Without a way to remove errors during the computation, the
answer would almost surely be wrong.

**Quantum error correction (QEC)** is the set of methods that store information redundantly
across many physical qubits so that errors can be detected and undone *while the computation
runs*. (QFF Part 2, §5.3 contrasts it with *error mitigation*, which instead post-processes
noisy results.)

### 1.2 Classical error correction, and why it cannot simply be copied

The classical idea is **redundancy**. To protect one bit, send three copies: `0 → 000`,
`1 → 111`. If at most one copy flips, a **majority vote** recovers the bit. If each copy flips
independently with probability $p$, the vote fails only when two or three copies flip:

$$
P_{\text{fail}} = 3p^2(1-p) + p^3 = 3p^2 - 2p^3 .
$$

(DERIVED in **[Ch 2]**; confirmed today by enumerating all 8 patterns.) For $p = 0.01$ this is
$0.000298$, about 34 times smaller than $p$ itself. Redundancy works when errors are rare and
independent.

Three facts of quantum mechanics seem to forbid doing the same thing with qubits
(all ESTABLISHED; QFF references in brackets):

1. **You cannot copy an unknown quantum state** (the no-cloning theorem; QFF Part 3, §1.5). So
   "send three copies" is impossible for a general qubit state
   $\alpha|0\rangle + \beta|1\rangle$.
2. **Looking destroys information.** Measuring a qubit in state $\alpha|0\rangle + \beta|1\rangle$
   gives 0 or 1 at random (with probabilities $|\alpha|^2$ and $|\beta|^2$) and leaves the qubit in
   $|0\rangle$ or $|1\rangle$; the amplitudes $\alpha,\beta$ are gone (QFF Part 1, §2.7 Born rule;
   Part 2, §6.8). A majority vote needs you to *read* the copies.
3. **Errors are continuous.** A classical bit can only flip. A qubit can be rotated by any small
   angle, or have its relative phase changed (a "phase flip", which has no classical analogue).
   There seem to be infinitely many different errors to correct.

### 1.3 How QEC gets around all three (the key idea)

QEC uses three tricks, each taught in Volume I:

1. **Redundancy through entanglement, not copying.** The three-qubit code stores
   $\alpha|0\rangle + \beta|1\rangle$ as $\alpha|000\rangle + \beta|111\rangle$ **[Ch 8]**. This is
   not three copies of the state (that would be
   $(\alpha|0\rangle + \beta|1\rangle)^{\otimes 3}$, which no-cloning forbids). It is one
   entangled state of three qubits, made with two CNOT gates, which no-cloning allows.
2. **Measure only questions whose answers carry no information about the data.** Instead of
   reading each qubit, the code asks "do qubits 0 and 1 agree?" and "do qubits 1 and 2 agree?"
   (qubits numbered from 0, as in the repository and the book from Chapter 6 on).
   These are **parity checks**. For *both* $|000\rangle$ and $|111\rangle$ the answer is "yes,
   they agree", so the answer reveals nothing about $\alpha$ and $\beta$, and measuring it does not
   disturb the superposition. If one qubit has flipped, the pattern of answers (the **syndrome**)
   says which one, again without revealing $\alpha,\beta$. In the language of operators, the
   checks are measurements of $Z_0Z_1$ and $Z_1Z_2$ (`ZZI` and `IZZ`) **[Ch 6, Ch 8]**.
3. **Measuring the syndrome discretises the error.** A small continuous error is a
   superposition of "no error" and "a full Pauli error" (X, Y or Z). Measuring the syndrome forces
   the state to choose one branch: either nothing happened, or a definite Pauli error happened,
   which the code then undoes. So it is enough to correct the four Pauli errors I, X, Y, Z on
   each qubit (ESTABLISHED; derived in **[Ch 9]**). This is why the whole repository models
   noise as random Pauli errors.

### 1.4 Physical and logical qubits, codes and decoders

- A **physical qubit** is an actual hardware qubit (here: a simulated one).
- A **logical qubit** is the protected qubit of information stored across many physical
  qubits by a code. The three-qubit code uses 3 physical qubits for 1 logical qubit; the
  surface code of distance $d$ in this repository uses $2d^2 - 1$ physical qubits ($d^2$ "data"
  qubits plus $d^2 - 1$ "measure" helpers) for 1 logical qubit (DERIVED and checked against
  Stim, Phase 7).
- A **stabilizer** is a check operator (like $Z_1Z_2$) that gives the answer $+1$ on every
  valid encoded state. The **syndrome** is the list of check answers, written as bits:
  0 for $+1$ ("fine"), 1 for $-1$ ("this check is unhappy"). **[Ch 11]**
- A **decoder** is a classical algorithm that takes the syndrome and guesses which error
  happened, so that it can be undone. If the guess is wrong in a way that changes the stored
  logical information, we call it a **logical error** (or **decoder failure**).
- **Redundancy in a quantum code** therefore means: many physical qubits, entangled so that
  certain parity checks are constant on all valid states; errors break the checks; the
  pattern of broken checks points to the error.

### 1.5 Why different codes and decoders are studied

Codes differ in how many physical qubits they need, how many errors they can correct (their
**distance**), and whether their checks can be measured using only neighbouring qubits on a
chip. The **surface code** (Phases 7–10) is widely studied because all its checks involve at most
four neighbouring qubits on a flat grid, and its distance can be increased simply by making the
grid bigger (ESTABLISHED; sources in `REPORT.md` §8, not read by me, UNVERIFIED).

Decoders differ in accuracy and speed. The best possible decoder (find the *most likely*
logical outcome given the syndrome) is too slow for large codes, so practical decoders
approximate it. **Minimum-weight perfect matching (MWPM)** pairs up "unhappy" checks along the
cheapest paths **[Ch 19]**. **Union-find** is faster and usually somewhat less accurate.
**Correlated matching** is a variant of MWPM that exploits a link between two kinds of error
(Phase 10). Comparing decoders under the same conditions is a standard kind of QEC study.

### 1.6 Why realistic noise models matter

A noise model is the set of assumptions about what can go wrong. The repository uses three
levels **[Ch 7, Ch 20]** (`docs/noise_models.md`):

| Level | What can fail | Used in |
|---|---|---|
| **Code capacity** | Only the stored data qubits, once; checks are perfect | Phases 1, 4, 5, 6, 8 |
| **Phenomenological** (here: DEP/TWIN variants) | Data qubits before every round, and measurement results | Phase 10 control only |
| **Circuit level** | Every gate, reset, measurement and idle step, all with the same probability $p$ | Phases 7, 9, 10 |

A code that looks excellent at code capacity can be much worse at circuit level, because the
check measurements themselves are noisy and a single faulty gate can spread an error to several
qubits. Numbers like "the threshold" are only comparable within one level (ESTABLISHED as a
principle; the specific recalled values in `docs/noise_models.md` are UNVERIFIED).

---

## 2. What the repository was created to investigate

`PLAN.md` gives the project title: *"QEC: From Basic Codes to Surface-Code Simulation and Decoder
Comparison"*. Read against the code and logs, the repository asks three kinds of question.

### 2.1 Verification questions (Phases 0–8): "does the software reproduce known theory?"

Each has a known answer from theory; the point is to check the implementation and to learn.

| Question | Where | Answer (label) |
|---|---|---|
| Does a simulated majority-vote / Hamming(7,4) decoder fail at the rate the exact formula predicts? | E1.1–E1.3 | Yes, 0 of 36 points disagree (SIMULATED) |
| Does the three-qubit code's logical error rate under bit-flip noise equal $3p^2 - 2p^3$? | E4.1 | Yes (DERIVED, then SIMULATED) |
| Does the Shor code correct every single-qubit Pauli error, and below what $p$ does it beat an unprotected qubit? | E4.1, E4.2 | Yes; below $p = 0.1049$ for code-capacity depolarizing noise with a minimum-weight lookup decoder (DERIVED; recomputed today) |
| Same for the Steane code | E5.1 | Below $p = 0.0811$ (DERIVED, SIMULATED) |
| Do Stim and the project's own simulators agree? | E6.1, E6.2 | 0 mismatches on 300 random Clifford circuits (SIMULATED) |
| Does the project's surface-code layout match Stim's circuits, with the derived qubit and detector counts? | E7.1 | Yes for d = 3, 5, 7 (DERIVED, checked) |
| Do lookup, MWPM and union-find decoders behave as expected, and how do they compare at code capacity? | E8.1, E8.2 | MWPM equals a minimum-weight lookup on every syndrome tested (d = 3, 5); the project's union-find fails more often (DERIVED exact ratios, SIMULATED) |

### 2.2 The measurement question (Phase 9)

> **Under circuit-level depolarizing noise, with rounds = distance and an MWPM decoder, where do
> the logical-error-rate curves of rotated surface codes of distance 3, 5, 7, 9, 11 cross, and
> does that crossing meet a rule (fixed before the run) for being called a threshold estimate?**

The threshold of the surface code is a known phenomenon, so this is a careful *attempt to
measure a known quantity in a specific setup*. The answer was: the curves cross, but the
crossing point keeps moving as the distance grows, so by the project's own rule **no
threshold value is claimed** (SIMULATED, E9.3; section 4.1 below).

### 2.3 The comparative question (Phase 10)

From `docs/experiment_plan.md` (committed before any Phase 10 code, commit `ee28ed2`):

1. On the same shots, how much less often does PyMatching's **correlated matching** fail than plain
   MWPM under the circuit-level noise of Phase 9?
2. Does the gain grow with the code distance?
3. Is the gain really caused by the link between X and Z errors? (Tested with a control noise
   model, TWIN, that removes the link but keeps every error rate the same.)
4. Secondary: do the Phase 9 crossings move?

The *direction* of the answer to question 1 was expected (PyMatching's documentation calls
correlated matching "a more accurate variant", as quoted in the plan). The *sizes*, the control
experiment, and the distance-3 exception are what this repository measured. The repository
explicitly **does not claim them new to the field** and did not search the literature for them.

### 2.4 Reproduction versus project-specific questions

| Kind | Phases |
|---|---|
| Reproduces established theory (answers known in advance) | 1, 3, 4, 5, 7, 8; the existence of a crossing region in 9 |
| Validates software against independent tools | 0, 2, 6, and parts of 7–10 (Stim, PyMatching, Sinter as references) |
| Project-specific experimental questions (answers not known to the project in advance) | 9 (whether the crossing settles at distances ≤ 11 in this setup), 10 (all four questions) |
| Engineering for trustworthiness | 11 (report built from data, reproduction script) |

---

## 3. Research methodology

This section follows the ten items of the master prompt, for the two investigations that
matter most (Phases 9 and 10). The same pattern was used in every phase.

### 3.1 Terms you need first

| Term | Meaning in this repository |
|---|---|
| **Physical error probability $p$** | The single knob of the noise model: the probability that one elementary operation (a gate, reset, measurement or idle step) suffers a random Pauli error. One $p$ for all of them in Phase 9. |
| **Code distance $d$** | The smallest number of single-qubit errors that can change the logical information without being detected. A code of distance $d$ can correct any $\lfloor (d-1)/2 \rfloor$ errors (ESTABLISHED, **[Ch 4, Ch 11]**). The surface codes here have $d = 3, 5, 7, 9, 11$. |
| **Round** | One measurement of every check of the code. |
| **Shot** | One complete simulated experiment: prepare the logical qubit, run $d$ rounds of checks, read out, decode, compare. A shot either succeeds or fails. |
| **Memory experiment** | The kind of shot used here: store a known logical state (logical 0 for the "Z basis", logical $+$ for the "X basis"), do nothing but error correction, and check whether it is still there at the end. No logical gates. |
| **Detector / detection event** | A detector is a combination of measurement results whose parity is fixed when nothing goes wrong (usually "this check gave the same answer as last round"). A detection event is a detector that came out the other way. Decoders work on detection events **[Ch 17]**. |
| **Decoder failure / logical error** | The decoder's correction, combined with the actual errors, flips the stored logical value. |
| **Logical error rate per shot** | (number of failed shots) / (number of shots). |
| **Logical error rate per round** | The per-round rate $e$ that would give the observed per-shot rate $s$ if every round flipped the logical bit independently with probability $e$: $s = \tfrac{1}{2}\left(1 - (1-2e)^d\right)$ (DERIVED; **[Ch 22]**). |
| **Threshold** | The physical error rate below which making the code bigger makes the logical error rate go to zero, and above which it makes things worse. It is a statement about $d \to \infty$ (ESTABLISHED concept). |

**Why $s = \tfrac12(1-(1-2e)^d)$.** The logical bit is wrong at the end if it was flipped an
*odd* number of times in $d$ rounds. With independent flips of probability $e$ per round, the
probability of an odd number of flips is $\tfrac12\left(1-(1-2e)^d\right)$. (DERIVED: expand
$\left((1-e) + e\right)^d$ and $\left((1-e) - e\right)^d$ with the binomial theorem; adding them
keeps the even terms twice, subtracting keeps the odd terms twice, so
$P(\text{odd}) = \tfrac12\left[1 - (1-2e)^d\right]$. Checked today by enumeration for $d = 3, 5$.)
For small $e$ this is about $d\,e$, so a per-shot rate grows roughly in proportion to the number
of rounds.

### 3.2 Phase 9: the ten items

1. **Question / hypothesis.** Where do curves of neighbouring distances cross, and is that crossing
   stable enough (under a pre-set rule) to be called a threshold estimate? Recollection to compare
   with: "circuit-level surface-code thresholds are around 1%" (UNVERIFIED, from `PLAN.md`).
2. **Assumptions and noise model.** Circuit-level depolarizing noise as built into Stim's generated
   surface-code circuits: a single-qubit depolarizing error after every single-qubit gate, a
   two-qubit depolarizing error after every CNOT, a depolarizing error on every data qubit at the
   start of each round, a flip after every reset and before every measurement; all with the same
   $p$ (`docs/noise_models.md`, table under "Level 3"). Errors are independent Pauli errors; no
   leakage, no coherent errors, no correlated noise across qubits beyond what a two-qubit gate error
   produces.
3. **Simulator.** **Stim** (a fast simulator for "stabilizer circuits", the class of circuits used for
   error correction; ESTABLISHED, Gidney 2021, arXiv:2103.02202, identifier checked by the AI builder
   but the paper not read). Stim samples detection events and also lists every possible single fault
   with its probability (the *detector error model*). **Sinter** runs many Stim samples in parallel.
   Purpose: simulate $10^9$ shots in about 1.5 hours, which a general quantum simulator could not
   do for 241 qubits (the size of distance 11). Why this is legitimate: circuits made only of
   Clifford gates with Pauli noise can be simulated efficiently on a classical computer
   (Gottesman–Knill theorem, ESTABLISHED **[Ch 14]**).
4. **Experimental variables.** Changed: distance $d \in \{3,5,7,9,11\}$, physical error rate $p$
   (50 values from 0.001 to about 0.02, densely between 0.005 and 0.0136), basis (Z and X, analysed
   separately). Fixed: rounds $= d$, the circuit generator, the decoder.
5. **Quantities measured.** Number of failed shots out of $n$ shots at each point; from these, the
   per-shot and per-round logical error rates; from the curves, the crossing points.
6. **How simulations were run.** Experiment E9.3: 1.28×10⁹ shots in 93 minutes. Every *fit point*
   was sampled **twice**: once with Sinter (which takes no random seed and cannot be repeated shot
   for shot) and once with the project's own seeded pipeline. The two samples were compared point by
   point with Fisher's exact test (0 of 440 disagree). A **pilot** run with separate shots (E9.2) chose
   the $p$ values and fit windows by a written rule; its counts enter no estimate. Before any
   sampled run at distance 3, the whole pipeline was checked against **exact bounds** computed by
   trying every set of up to three faults (E9.1: 2.16×10⁹ shots, all within the bounds).
7. **How predictions were obtained.** There is no formula for circuit-level surface-code failure
   rates. The only exact predictions are the distance-3 bounds (E9.1). For the crossings, two
   estimators were written and tested on synthetic curves *before* seeing data: a *pair crossing*
   (fit each curve near the crossing, solve for equality) and a *scaling fit* (one formula for all
   distances, recalled from Wang, Harrington and Preskill 2003, UNVERIFIED).
8. **Uncertainty.** Each rate has a 95% Wilson interval **[Ch 1, Ch 21]**. Each crossing has a 95%
   **bootstrap** interval (redraw every count from a binomial distribution 2000 times and repeat the
   whole estimate). The bootstrap procedure itself was checked on synthetic data with a known
   answer (E9.4: 382 of 399 and 191 of 200 intervals contained the truth, close to the nominal
   95%). All intervals are statistical only: they do not include the choice of fit window or model.
9. **Interpretation.** A headline rule fixed before the run (decision D9.16 in `logs/decisions.md`)
   said when a number may be called a threshold estimate. Its conditions (crossings that stop moving,
   a scaling fit that actually fits) were not met.
10. **Justified conclusions.** Justified: "in this simulated setup, neighbouring distances up to 11
    cross between $p \approx 0.0062$ and $0.0078$ per shot (Z basis), and the crossing still moves".
    Not justified: any threshold value; any statement about real hardware; any claim that the
    "around 1%" recollection is confirmed.

### 3.3 Phase 10: the ten items

1. **Question / hypotheses.** Five hypotheses, written before the run (`docs/experiment_plan.md` §7):
   H0 plain MWPM fails equally often in DEP and TWIN; H1 in TWIN the two decoders agree on every
   shot; H2 correlated is better in DEP; H3 correlated is better at every circuit-level point; H4 its
   gain grows with $d$; H5 its per-shot crossings lie at higher $p$.
2. **Noise models.** CIRCUIT (Phase 9's model); **DEP** (depolarizing errors on data qubits before
   each round plus flipped measurements; perfect gates); **TWIN** (like DEP, but X and Z errors are
   drawn *independently*, each with probability $2p/3$). A Y error is an X and a Z on the same qubit;
   in DEP an X part and a Z part come together with probability $p/3$, in TWIN with probability
   $(2p/3)^2$. Each kind of error alone is equally likely in both (DERIVED in the plan, tested).
3. **Simulator.** Stim, as in Phase 9. Decoders from PyMatching: plain, and with
   `enable_correlations=True` (used as a black box; PyMatching's documentation cites Fowler 2013,
   arXiv:1310.0863, UNVERIFIED whether it implements exactly that paper).
4. **Variables.** Decoder (plain, correlated), noise model, $d$ (3 to 11), $p$, basis.
5. **Measured.** For each point, four paired counts: both fail, only plain fails, only correlated
   fails, neither fails. Main number: $R = \dfrac{\text{failures of plain}}{\text{failures of correlated}}$.
   $R > 1$ means correlated is better.
6. **How run.** E10.3: 9.54×10⁸ shots in 80 minutes; detection events sampled **once** and given to
   both decoders (a *paired* design, which removes sampling noise from the comparison). Plain counts
   were checked to equal Phase 9's seeded counts exactly at 352 of 352 points (same seeds).
7. **Predictions.** Exact enumeration at distance 3 (E10.1) of every set of up to three faults for
   both decoders. This predicted the distance-3 exception before the main run.
8. **Uncertainty.** McNemar's exact test for "is the difference real?" (among shots where exactly one
   decoder fails, each should be the failing one half the time if they are equally good), and a
   delta-method interval for $R$ **[Ch 24]**. Bonferroni correction for many points.
9. **Interpretation.** Each hypothesis has a decision rule in the plan; verdicts are reported even
   when negative (H3 was found **false**).
10. **Justified conclusions.** See section 4.2. Not justified: any statement about thresholds
    ("threshold gain"), about real devices, or about novelty.

### 3.4 The workflow as a picture

```mermaid
flowchart LR
    A["Plan + pass rule<br/>written and committed first"] --> B["Code + tests<br/>(tests before code)"]
    B --> C["Exact predictions<br/>(formulas, fault enumeration)"]
    C --> D["Pilot run<br/>(chooses p values, windows)"]
    D --> E["Main run on a clean commit<br/>seed + versions recorded"]
    E --> F["Compare with predictions<br/>and with a second sampler"]
    F --> G["Verdict by the pre-set rule<br/>(PASS / no threshold / H3 false)"]
    G --> H["Logs + report built from data"]
```

What this protects against: choosing the analysis after seeing the data ("p-hacking"), silent
bugs (exact checks and independent samplers), and numbers drifting between data and prose
(report generated from data).

---

## 4. The findings of Phases 9 and 10, at three levels

### 4.1 Phase 9: "where do the curves cross?"

#### Level 1 — for a first-year student

A bigger surface code has more qubits, so more things go wrong in every run. But it also needs
more things to go wrong at once before it fails. When the hardware is good (small $p$), the second
effect wins and bigger codes are better. When the hardware is bad, the first effect wins and bigger
codes are worse. The value of $p$ where the two effects balance, for codes growing without end,
is called the **threshold**. The project simulated codes of five sizes and found the point where
their curves cross, but that point kept shifting as the codes grew, so it did **not** announce a
threshold value. It did not have enough evidence to name one number, and it said so.

#### Level 2 — for another CS undergraduate

The experiment is a surface-code memory: store logical 0, run $d$ rounds of noisy syndrome
extraction (every gate, reset and measurement fails with probability $p$), decode with MWPM,
check the logical value. For each $(d, p)$, about $10^6$–$10^7$ shots give a failure rate with a
confidence interval. Plotting failure rate vs $p$ gives one curve per distance.

- At small $p$, the curves fan out: at $p = 0.001$ (Z basis, per shot, Sinter sample, E9.3,
  $10^7$ shots each) the failure rates are $7.7\times10^{-4}$, $1.3\times10^{-4}$, $1.7\times10^{-5}$,
  $2.4\times10^{-6}$ and $3\times10^{-7}$ for $d = 3, 5, 7, 9, 11$ (7730, 1322, 170, 24 and 3 failures).
  Each step up in distance divides the failure rate by roughly 6–8 at this $p$.
- Near $p \approx 0.006$–$0.008$ (per shot) the curves cross.
- The crossing of $d=3$ and $d=5$ is at $p = 0.00624$, of 5 and 7 at $0.00740$, of 7 and 9 at
  $0.00759$, of 9 and 11 at $0.00777$ (Z basis, per shot, 95% bootstrap intervals about
  $\pm 0.00005$). They move up with distance. Per round they move *down*: 0.01228, 0.01168,
  0.01089, 0.01029.
- A threshold is the limit as $d \to \infty$. If the crossings were still moving at the largest
  distances simulated, the limit is not yet visible. The project's rule required the crossings to
  stabilise (and a scaling formula to fit); neither happened (the fit's $\chi^2$ per degree of
  freedom is 86, where about 1 indicates a good fit). So: **no threshold claimed**.

#### Level 3 — rigorous account

**Setup (E9.3).** Rotated surface code, $d \in \{3,5,7,9,11\}$, rounds $= d$; Stim 1.16.0
circuits `surface_code:rotated_memory_z` / `_x` with all four noise arguments equal to $p$; plain
MWPM (PyMatching 2.4.0) built from Stim's detector error model with `decompose_errors=True`; Z and
X bases analysed separately; 1,000,000 shots per fit point per sampler (Sinter and seeded, seed
20261112); 1.28×10⁹ shots in total.

**Why curves fan out at small $p$ (ESTABLISHED idea, SIMULATED check today).** A distance-$d$ code
fails only if at least about $(d+1)/2$ faults conspire, so at small $p$ the failure rate behaves
like $A_d\,p^{(d+1)/2}$, a straight line of slope $(d+1)/2$ on a log-log plot. From the saved E9.3
counts (Z, Sinter), the slope between $p = 0.001$ and $0.002$ is 1.96, 2.95, 4.03, 4.87, 5.96 for
$d = 3, 5, 7, 9, 11$, against the predicted 2, 3, 4, 5, 6 (computed today by
`verify_session1.py`). The constant $A_d$ grows with $d$ (more ways to place the faults), which is
why the curves eventually cross. Caveat: the exponent $(d+1)/2$ is expected only for this kind of noise model
(independent faults, each with probability proportional to $p$), with a circuit whose fault distance equals $d$,
and with a decoder that corrects every combination of up to $(d-1)/2$ faults. The agreement above is an
observation for this setup, not a general law (Chapter 2, §D.5).

**Why the crossing need not be the threshold (ESTABLISHED idea).** For finite $d$, the curves are
not exactly of the scaling form, and boundary effects (first and last rounds, the code's edges) are
relatively larger for small $d$. So the crossing of $d$ and $d+2$ drifts towards the threshold as
$d$ grows. Per-shot and per-round rates are different functions of $p$ (they differ by the factor
of about $d$ from section 3.1), so they give different crossings; if both converge, they must
converge to the same limit. In E9.3 they approach each other (per shot rising: 0.00624 → 0.00777;
per round falling: 0.01228 → 0.01029, Z basis) but are still 0.0025 apart for the largest pair. The
report's HYPOTHESIS: a common limit, if there is one, lies between about 0.0078 and 0.0103 (Z basis).
The run does not show that there is one.

**The full crossing table (SIMULATED, E9.3, Sinter sample, 95% bootstrap intervals, statistical only):**

| Pair | Z, per shot | Z, per round | X, per shot | X, per round |
|---|---|---|---|---|
| 3, 5 | 0.00624 [0.00619, 0.00629] | 0.01228 [0.01222, 0.01233] | 0.00613 [0.00608, 0.00618] | 0.01152 [0.01147, 0.01158] |
| 5, 7 | 0.00740 [0.00735, 0.00745] | 0.01168 [0.01163, 0.01173] | 0.00677 [0.00672, 0.00682] | 0.01068 [0.01064, 0.01073] |
| 7, 9 | 0.00759 [0.00754, 0.00765] | 0.01089 [0.01083, 0.01094] | 0.00700 [0.00696, 0.00705] | 0.00983 [0.00979, 0.00987] |
| 9, 11 | 0.00777 [0.00773, 0.00782] | 0.01029 [0.01024, 0.01033] | 0.00705 [0.00701, 0.00709] | 0.00932 [0.00927, 0.00936] |

**Scaling fit.** One formula for all five curves, rate $= a + b x + c x^2$ with
$x = (p - p_{\text{th}})\,d^{1/\nu}$ (form recalled from Wang, Harrington and Preskill 2003,
UNVERIFIED). Its $\chi^2/\text{dof}$ is 86.4 (per shot) and 91.7 (per round), so the model does not
describe the data; its fitted $p_{\text{th}}$ values (0.00717 per shot, 0.01121 per round) are the
crossings of a wrong model and are **not** estimates.

**Checks behind the numbers.** At $d = 3$, 3 rounds, $p = 0.0002$: 219 possible single faults; no
single fault fools the decoder; 3,483 of 23,871 pairs do; exact bounds $3.1470\times10^{-5}$ to
$3.1521\times10^{-5}$; sampled 12,624 (Sinter) and 12,617 (seeded) failures in $4\times10^8$ shots,
against a predicted 12,588–12,608 (E9.1, `docs/study/phase9.md`). Sinter vs seeded at all 440 fit
points: 0 disagree.

**Things the data show that are not explained (HYPOTHESIS level only).** The X-basis experiment
fails more often and crosses at lower $p$ than the Z basis (13% more failures at $d=3$, E9.1). A
recorded hypothesis is the two extra Hadamard gates in X-type checks. Untested.

#### Reading the Phase 9 figure (`figures/phase9_threshold.png`)

![Phase 9 figure](../../../figures/phase9_threshold.png)

- **Top left.** Horizontal axis: physical error rate $p$, logarithmic, 0.001 to 0.02. Vertical axis:
  logical error rate per shot (a shot lasts $d$ rounds), logarithmic, $10^{-7}$ to 1. One curve per
  distance (blue 3, red-orange 5, green 7, yellow 9, pink 11). Left of the grey band, bigger codes
  are lower (better) and the lines are steeper for bigger $d$ (slope $(d+1)/2$, above). Inside the
  grey band (the fit window) the curves cross. Right of it the order reverses. The vertical bars at
  $p = 0.001$ for $d = 11$ are long because that point rests on 3 failures.
- **Top right.** The same data converted to per-round rates. The crossing region sits further right
  (near 0.01).
- **Middle row.** Zoom into the fit windows on linear axes. Dots are data; lines are the scaling fit;
  the dashed line is its fitted crossing. Look at how the dots miss the lines systematically (e.g.
  the blue $d=3$ dots lie above the line on the left and below it on the right): that is what
  $\chi^2/\text{dof} \approx 86$ means.
- **Bottom left.** The crossing of each neighbouring pair, with intervals. Blue = per shot, orange =
  per round, circles = Z basis, squares = X basis, open symbols = seeded sample. The key visual fact:
  the blue points climb and the orange points fall as you move right to larger pairs. They have not
  met.
- **Bottom right.** For every fit point, (Sinter rate − seeded rate) in standard errors. If the two
  samplers agree, about 95% of points fall in the grey band from −2 to +2, as they do. This is a
  check on the software, not a result about codes.

### 4.2 Phase 10: "does correlated matching help?"

#### Level 1

A **Y** error is a bit flip and a phase flip at the same time, so it disturbs both families of
checks. The standard decoder solves the "bit-flip puzzle" and the "phase-flip puzzle" separately
and never notices that a clue in one puzzle explains a clue in the other. **Correlated matching**
looks for such shared clues. In the simulations it made **fewer** mistakes than the standard
decoder for every simulated code from size 5 to size 11 (the largest simulated; larger codes were not tested), and
the bigger the code, the bigger the advantage (up
to about 4–5 times fewer failures at size 11). For the smallest code (size 3) at low noise it was
actually **worse**, because certain single faults fool it. A control experiment, where bit flips
and phase flips were made unrelated on purpose, showed that the advantage disappears when there is
no link to exploit.

#### Level 2

On the same simulated shots (paired design), the main number is
$R = \text{failures(plain)} / \text{failures(correlated)}$.

| Basis | $p$ | $d=3$ | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|---|
| Z | 0.001 | 0.67 | 1.25 | 2.18 | not run | not run |
| Z | 0.002 | 0.88 | 1.39 | 2.18 | 3.19 | not run |
| Z | 0.003 | 0.93 | 1.36 | 1.95 | 2.94 | 4.09 |
| Z | 0.004 | 1.03 | 1.33 | 1.86 | 2.49 | 3.63 |
| X | 0.001 | 0.87 | 1.29 | 1.99 | not run | not run |
| X | 0.002 | 0.98 | 1.44 | 2.17 | 3.57 | not run |
| X | 0.003 | 1.04 | 1.43 | 2.10 | 3.14 | 4.89 |
| X | 0.004 | 1.05 | 1.42 | 2.01 | 2.78 | 3.92 |

(SIMULATED, E10.3, circuit-level noise, rounds $= d$, from `REPORT.md` §4.4.) "Not run" means 1000
failures would have needed more than $10^8$ shots.

- From $d = 5$ on: correlated better at all 26 points; $R$ from 1.25 to 4.89; $R$ grows with $d$ at
  8 of 8 (basis, $p$) combinations.
- At $d = 3$: worse at 4 points, undecided at 1, better at the rest. Hypothesis H3 ("better at every
  point") is **false**.
- Control: in DEP noise correlated is better at 18 of 18 points ($R$ 1.07–2.02); in TWIN noise the
  two decoders gave **identical predictions on all 90,000,000 shots**.

#### Level 3

**A worked example from the raw data** (`results/phase10_compare.csv`, part B, CIRCUIT, Z basis,
$d = 11$, $p = 0.003$, $10^7$ shots; recomputed today):

| Both fail ($a$) | Only plain fails ($b$) | Only correlated fails ($c$) | Plain total $a+b$ | Correlated total $a+c$ |
|---|---|---|---|---|
| 271 | 1738 | 220 | 2009 | 491 |

$$
R = \frac{a+b}{a+c} = \frac{2009}{491} = 4.09, \qquad
\mathrm{SE}(\ln R) \approx \sqrt{\frac{b+c}{(a+b)(a+c)}} = \sqrt{\frac{1958}{2009 \times 491}} = 0.0445,
$$

so the 95% interval is $R\,e^{\pm 1.96 \times 0.0445} = [3.75, 4.47]$ (DERIVED in the plan with the
delta method; matches the CSV). McNemar's test asks: among the $b + c = 1958$ shots where exactly
one decoder failed, is "plain was the one" consistent with probability 1/2? 1738 of 1958 is not
(the CSV's p-value is about $10^{-292}$). The paired design matters: the two decoders saw the same
errors, so sampling noise that is common to both cancels.

**The distance-3 exception, exactly (DERIVED, E10.1).** Under CIRCUIT noise at $d = 3$, 3 rounds,
there are 219 possible single faults (Z basis). **6 of them** make the correlated decoder fail at
$p = 0.001$ (4 of 221 in the X basis); **none** makes plain MWPM fail. A failure caused by one
fault has probability proportional to $p$, while plain MWPM's failures need two faults
(proportional to $p^2$). So as $p \to 0$, $R \to 0$: the exact value is about 0.285 at
$p = 0.0002$ and 0.67–0.71 at $p = 0.001$. Sampled counts (1.79×10⁹ shots) agreed with these exact
bounds, and Sinter's own correlated decoder fails on the same faults, so this is not a wiring bug
in the project. *Why* PyMatching's second pass is fooled by these faults is a HYPOTHESIS (the
project read it from PyMatching's outputs, not its source).

**Why the gain grows with $d$ — HYPOTHESIS, not derived by the project.** One plausible reading: a
logical failure at large $d$ requires many faults, and some fraction of them are depolarizing faults
whose X and Z parts are linked; if correlated matching effectively counts such a linked pair as one
event instead of two, the "cost" of many failure paths drops, and the advantage compounds with the
number of faults needed (which grows like $d/2$). This would predict $\ln R$ growing roughly linearly
in $d$ at fixed $p$. The table is at least not inconsistent with that (e.g. Z, $p=0.003$:
$\ln R$ = −0.07, 0.31, 0.67, 1.08, 1.41 for $d$ = 3 to 11), but this is my interpretation, it has not
been tested, and the report explicitly says "I have no derivation for how fast". A good candidate for
your own investigation (contribution roadmap).

**Control logic (DERIVED in the plan, SIMULATED in E10.3).** In the Z-basis experiment, plain MWPM
uses only the Z-type checks, which see only X parts of errors. DEP and TWIN have identical X-part
statistics, so plain MWPM must fail equally often in both (H0, confirmed: 0 of 18 points disagree).
In TWIN, X-type checks carry no information about X parts, so a decoder that gains only through
the X–Z link must gain nothing (H1: 0 differing predictions in 9×10⁷ shots). In DEP it gains
(H2: 18 of 18). Conclusion: for this data-qubit noise, the gain comes from the link. For
circuit-level noise, no TWIN version exists (a two-qubit gate error cannot be split this way while
keeping every rate), so there the attribution is only *suggested*.

**Crossings (H5).** Phase 9's fit windows were reused; the correlated decoder's per-shot crossings
mostly fell **outside** those windows (rough values 0.0076–0.0088), so only 1 of 6 per-shot
crossings could be estimated by the pre-set rule. Per round, 5 of 6 pairs have estimates, higher by
0.0011–0.0018 than plain. The crossings still move with $d$; **no threshold and no "threshold gain"
is claimed.** Re-estimating with new windows was deliberately not done (decision D10.13), because
windows chosen after seeing the data would make it exploratory.

#### Reading the Phase 10 figure (`figures/phase10_compare.png`)

![Phase 10 figure](../../../figures/phase10_compare.png)

- **Top left.** Horizontal: code distance (rounds = distance). Vertical: $R$, logarithmic; the grey
  line at 1 means "no difference"; above 1, correlated is better. Colours are $p$ values; solid =
  Z basis, dashed/open = X basis. All lines rise to the right. At $d = 3$ several points lie below 1.
  The short black bars near $d = 3$ mark the exact range from E10.1 at $p = 0.001$.
- **Top right.** DEP (filled) vs TWIN (open) for $d = 3, 5, 7$ against $p$. DEP: $R > 1$,
  largest for $d = 7$, decreasing with $p$. TWIN: exactly 1 everywhere (identical decoders).
- **Bottom left.** $R$ near Phase 9's crossing region (Z basis) with 95% bands. At high $p$ the
  advantage shrinks towards 1; at $d = 3$ it is close to 1 throughout this range.
- **Bottom right.** Crossing points for both decoders (open = correlated). The per-round crossings of
  the correlated decoder (open orange) sit above the plain ones (filled orange). Only one per-shot
  correlated crossing (open blue square) could be estimated inside the window.

### 4.3 What is observation and what is interpretation

| Statement | Status |
|---|---|
| Curves of neighbouring distances cross at the tabulated $p$ values | SIMULATED (E9.3) |
| The crossings still move with $d$ | SIMULATED |
| There is a threshold between about 0.0078 and 0.0103 (Z basis) | HYPOTHESIS (not shown) |
| "Circuit-level thresholds are around 1%" | UNVERIFIED (recalled) |
| X basis crosses lower because of extra H gates | HYPOTHESIS |
| Correlated matching better from $d=5$, gain grows with $d$ (to 11) | SIMULATED (E10.3) |
| Correlated matching worse at $d=3$, small $p$, because single faults fool it | DERIVED (E10.1) + SIMULATED |
| The mechanism inside PyMatching that is fooled | HYPOTHESIS |
| The gain comes from the X–Z link | SIMULATED for DEP/TWIN; only suggested for CIRCUIT |
| How fast $R$ grows with $d$ | HYPOTHESIS (no derivation) |

---

## 5. What makes this a research-oriented project, and what does not

| Activity | Achieved by the repository? | Comment |
|---|---|---|
| Learning existing QEC theory | Partly: the *AI* applied it; the study notes summarise it. You have not yet studied it (this companion's purpose). | |
| Implementing known algorithms | Yes: GF(2) algebra, statevector and tableau simulators, lookup and union-find decoders, statistics. Stim and PyMatching provide the heavy tools. | Implementations of textbook algorithms, by AI. |
| Building and validating simulation software | Yes, carefully: tests first, exact predictions, two independent samplers, planted-bug check (140 of 140 caught on 2026-11-13). | The strongest part of the project. |
| Reproducing established results | Yes: small-code formulas, break-even points, MWPM = lookup, a crossing region near the recalled ~1% (the ~1% itself is UNVERIFIED, A1; see §4.3). | Reproduction, not discovery. |
| Investigating a specific hypothesis | Yes: Phase 10 had five pre-registered hypotheses with decision rules; Phase 9 had a pre-registered rule. | Genuinely research-style method. |
| Obtaining an observation | Yes: the size of $R$ by distance; the $d = 3$ exception with its exact cause; the DEP/TWIN control; the drifting crossings. | New *to this repository*. |
| Demonstrating scientific novelty | **No.** No literature search was done; the report claims nothing new to the field. Several of these effects are plausibly known to specialists (UNVERIFIED either way). | Do not claim novelty. |

A fair one-line summary: **a carefully verified simulation study that reproduces known
surface-code behaviour and runs one well-designed comparative experiment, built by AI, not yet
reviewed by a human expert.** That is valuable as a learning platform and as a foundation for
your own contributions; it is not a research publication.

---

## 6. Limitations and scientific credibility

### 6.1 Which claims rest on what

| Claim type | Examples | Support |
|---|---|---|
| Derivations | $3p^2 - 2p^3$; Hamming failure formula; per-shot/per-round formula; detector counts $r(d^2-1)$; DEP/TWIN equivalence for plain MWPM | Shown in study notes and tests; the first three re-derived today |
| Exhaustive enumeration | Failing-pattern counts of the 3-qubit, Shor, Steane and $d=3$ surface codes; fault-set bounds at $d=3$ | Exact computations in code; independent of sampling |
| Simulation | Every SIMULATED number in section 4 | Seeded, recorded, mostly with a second sampler |
| External cross-checks | Stim vs own simulators; Sinter vs own seeded pipeline; Sinter's correlated decoder vs the project's | Strong for software, but all tools come from the same ecosystem (Stim/PyMatching are by overlapping authors, UNVERIFIED) |

### 6.2 Which tests independently support the implementation

- Hand-derived small cases (e.g. Hamming syndromes, 18 failing weight-2 X errors at $d=3$ surface
  code, Shor's 117 failing weight-2 errors).
- Cross-checks against Stim (states, measurement records, detector counts) and PyMatching.
- The exact-bound check at $d = 3$ (E9.1, E10.1), which tests the whole decode pipeline, not just a
  part.
- The planted-bug check: 140 deliberate bugs, all caught. This shows the tests are sensitive to
  *those* bugs, not that the code has no bugs.

**Important gap:** for $d \ge 5$ under circuit-level noise there is no exact check. The evidence is
"two samplers agree with the same decoder", which would not catch a bug shared by both (for example
in how the detector error model is built).

### 6.3 Assumptions that limit generality

- Pauli noise only (no leakage, no coherent over-rotations, no crosstalk, no time-correlated noise).
- One-parameter noise: all four of Stim's noise settings equal $p$. Real devices have very different
  rates for different operations (UNVERIFIED as to specific values).
- Memory experiments only; no logical gates.
- Rounds $= d$ (a choice; the crossings may depend on it).
- Distances only up to 11.
- One decoder family (PyMatching), plus the project's simple union-find at code capacity.

### 6.4 Statistical limitations

- **One seed per main run**; E9.3 and E10.3 were not replicated with a different seed.
- Intervals are statistical only; they do not include the choice of fit window, fit model or set of
  distances.
- Some low-$p$ points have very few failures (e.g. 3 failures at $d=11$, $p=0.001$, Z basis), so
  their relative uncertainty is large. (The Phase 10 main grid avoided this by requiring about 1000
  failures, which is why some points are "not run".)
- Phase 10's crossing windows were fixed for plain MWPM, so most correlated crossings were not
  measured.
- Post hoc checks (E10.4, E10.5) are labelled as such; one low sample was kept in the data and noted.

### 6.5 Literature comparisons needing verification

All UNVERIFIED until you check them: the "around 1%" circuit-level threshold; the recalled
code-capacity (~10%) and phenomenological (~3%) thresholds; the scaling-fit formula; what
arXiv:1310.0863 (Fowler 2013) actually describes; whether the Phase 10 effects are published.
The nine arXiv identifiers in `REPORT.md` §8 were checked for title/authors/year by the AI builder on
2026-11-13, but the papers were not read.

### 6.6 What would strengthen the work

1. A second seed for E9.3/E10.3 (replication).
2. Independent re-derivation of the key formulas by you (contribution roadmap, item A-class).
3. An exact or independent check at $d = 5$ (e.g. bounds from low-weight fault sets, if affordable).
4. A literature check of every UNVERIFIED item.
5. Human expert review (e.g. a faculty member in physics or CS at BITS).
6. Varying rounds, and separate rates for different operations, to test robustness.

---

## 7. Presentation-ready explanations

All versions are honest about AI involvement, simulation-only results and the absence of human
review. Adapt the wording to your own voice, but do not remove the qualifications.

### 7.1 One sentence

> "My project is an AI-built, carefully tested simulation study of quantum error correction that
> I am now studying: it simulates surface codes under realistic noise, checks where error rates
> stop improving with code size, and compares two decoding algorithms on identical simulated data."

### 7.2 Thirty seconds

> "Quantum computers are so error-prone that useful algorithms need error correction: spreading one
> qubit of information across many physical qubits and repeatedly checking parities to find errors.
> My repository, which I built by directing an AI coding assistant, simulates this on a classical
> computer, from simple codes up to the surface code, with over 700 automated tests. Its two
> experiments ask where bigger codes stop helping, which is the threshold, and whether a decoder
> that exploits correlated errors does better. It's simulation only and not yet independently
> reviewed. My current work is understanding it fully and adding my own verified contributions."

### 7.3 Two minutes

> "The problem: qubits are fragile, and you can't protect them the classical way, by copying and
> majority-voting, because quantum states can't be copied and measuring them destroys them. Quantum
> error correction stores one logical qubit in an entangled state of many physical qubits and only
> measures parity checks, which reveal where an error happened but nothing about the stored
> data. A decoder, a classical algorithm, turns those check results into a correction.
>
> My repository was built in about five days by Claude Code following a plan I wrote. It is
> explicitly labelled as an AI-built prototype. It builds up step by step: classical codes,
> a small quantum simulator, the 3-qubit and Shor codes, stabilizer codes, then the surface code
> using Google's Stim simulator and the PyMatching decoder. Every step was checked against exact
> predictions before any experiment, with pass rules written down in advance.
>
> The two main experiments: first, simulating surface codes of distance 3 to 11, with noise on every
> operation, to locate the threshold. The curves cross around 0.6–0.8% per shot, but the crossing
> keeps moving with code size, so the project deliberately does not claim a threshold value.
> Second, comparing standard matching with correlated matching on exactly the same 950 million
> simulated runs: correlated matching fails up to about five times less often at distance 11, but at
> distance 3 it is actually worse at low noise, and an exact enumeration shows why: six specific
> single faults fool it. None of this is claimed new to the field, and it's simulation only.
> What I'm doing now is working through the theory so I can verify and extend it myself."

*(On "Google's Stim": the Stim paper (C. Gidney, "Stim: a fast stabilizer circuit simulator", Quantum 5, 497 (2021);
arXiv:2103.02202) has a single author whose affiliation is given as Google Inc., Santa Barbara. Checked in session 3
(2026-11-25) against the arXiv record. Stim is open-source software; "the Stim simulator (developed at Google)" is
accurate, and "the Stim simulator" alone is always safe.)*

### 7.4 Five minutes (technical outline, for slides)

1. **Motivation (1 slide).** Error rates per gate; $0.97^{100} \approx 5\%$ example; the need for
   QEC vs mitigation (QFF Part 2, §5.3).
2. **Why QEC is hard (1 slide).** No-cloning, measurement collapse, continuous errors; the three
   tricks (entangled redundancy, parity checks, discretisation by syndrome measurement).
3. **3-qubit code demo (1 slide).** $\alpha|000\rangle + \beta|111\rangle$; checks $Z_0Z_1, Z_1Z_2$;
   syndrome table; logical error $3p^2 - 2p^3$ vs $p$; plot `figures/phase4_logical_error.png`
   (simulated points on the exact curve, E4.1).
4. **Surface code (1 slide).** $d \times d$ data grid, X and Z checks on alternating squares,
   $2d^2 - 1$ qubits, logical operators along rows/columns, distance $d$; layout figure
   `figures/phase7_layout.png`.
5. **Method (1 slide).** Stim circuits with circuit-level noise, rounds $= d$; detection events; MWPM;
   pre-registered pass rules; two independent samplers; exact bounds at $d=3$.
6. **Result 1 (1 slide).** Phase 9 figure; crossings 0.0062 → 0.0078 per shot, 0.0123 → 0.0103 per
   round; scaling fit rejected; no threshold claimed, and why that is the honest conclusion.
7. **Result 2 (1 slide).** Phase 10 table/figure; $R$ grows with $d$ to 4–5; the $d=3$ exception, whose
   failure count is accounted for exactly by 6 single faults (DERIVED, E10.1), while *why* PyMatching is fooled by
   them is a HYPOTHESIS; DEP/TWIN control.
8. **Limitations and ownership (1 slide).** AI-built; simulation only; Pauli noise; one seed; $d \le 11$;
   literature comparisons unverified; **what I have personally verified so far** (keep this list
   honest and current).
9. **Next steps (1 slide).** Your chosen contribution from the roadmap.

### 7.5 Detailed research summary (for a written review)

**Title.** QEC: from basic codes to surface-code simulation and decoder comparison (AI-built
prototype).

**Provenance.** Implemented by Claude Code (an AI coding assistant) under the student's direction,
following a written plan (`PLAN.md`), 11–13 November 2026. 53 commits on `main`; 716 automated tests
(all passing on 2026-11-25); 140 of 140 planted bugs detected on 2026-11-13. No human or peer review
yet. Classical simulation only.

**Aims.** (i) Build and validate, step by step, a simulation stack for quantum error correction from
classical codes to the rotated surface code. (ii) Measure where logical-error-rate curves of
surface codes of distance 3–11 cross under circuit-level depolarizing noise, and decide by a
pre-registered rule whether that crossing may be called a threshold estimate. (iii) Compare, on
identical samples, PyMatching's correlated matching with plain MWPM, and test with a control noise
model whether any gain comes from the correlation between X and Z errors.

**Methods.** Python/NumPy library (GF(2) algebra, statevector and tableau simulators, Pauli
algebra, noise channels, stabilizer codes, decoders, statistics); Stim 1.16.0 for circuit-level
sampling and detector error models; PyMatching 2.4.0; Sinter 1.16.0. Pre-registered pass rules
(exact binomial tests, Bonferroni correction); Wilson intervals; Fisher's exact and McNemar's exact
tests; bootstrap intervals for crossings (calibrated on synthetic data); exact fault-set bounds at
distance 3; report generated from saved results.

**Results.** All verification experiments (Phases 1–8) agreed with exact predictions under their
pass rules. Phase 9 (1.28×10⁹ shots): neighbouring-distance crossings at $p$ = 0.0062–0.0078 per
shot and 0.0123–0.0103 per round (Z basis), still drifting with distance; a single scaling fit is
rejected ($\chi^2/\text{dof} \approx 86$); no threshold value is claimed. Phase 10 (9.54×10⁸ shots):
correlated matching reduces failures by a factor $R$ of 1.25–4.89 at all 26 points with $d \ge 5$,
increasing with distance; at $d = 3$ and small $p$ it is worse ($R = 0.67$ at $p = 0.001$, Z basis).
That deficit is accounted for exactly by 6 of 219 single faults on which it fails (exact enumeration, E10.1; only one of
the six flips the logical observable, the other five are false alarms); *why* PyMatching's second pass is fooled by them
is a HYPOTHESIS, not derived. Under data-qubit noise the gain vanishes
when the X–Z correlation is removed (0 differing predictions in 9×10⁷ shots).

**Limitations.** Pauli noise, one-parameter circuit noise, memory experiments, $d \le 11$, rounds
$= d$, single seeds, statistical-only intervals, black-box decoder internals, recalled literature
values unverified, no novelty claimed, no human review.

**Student's role (fill in honestly as it changes).** Directed the build and wrote the plan; is now
studying the theory with a structured companion; independent contributions in progress (list them
here only once they exist).

---

## 8. Glossary for this document

(The full glossary, with chapter references, is in `05_reference_material/glossary.md`.)

| Term | Plain meaning |
|---|---|
| Ancilla / measure qubit | A helper qubit used to measure a check without measuring the data qubits directly. |
| Basis (Z basis, X basis) | Which pair of states is used: $\{\lvert0\rangle,\lvert1\rangle\}$ or $\{\lvert+\rangle,\lvert-\rangle\}$. A "Z-basis memory experiment" stores logical $\lvert 0\rangle$ and is sensitive to X-type errors. |
| Bit flip / phase flip | The X error ($\lvert0\rangle \leftrightarrow \lvert1\rangle$) / the Z error ($\lvert1\rangle \to -\lvert1\rangle$). |
| Bootstrap | Estimating uncertainty by recomputing an estimate on many resampled versions of the data. |
| Break-even (pseudo-threshold) | The $p$ below which one particular encoded qubit fails less often than a bare qubit. Not the same as a threshold. |
| Circuit-level noise | Every operation in the syndrome-measurement circuit can fail. |
| Code capacity | Only data qubits fail, once; checks are perfect. |
| Code distance $d$ | Smallest number of single-qubit errors that cause an undetectable logical error. |
| Correlated matching | A two-pass MWPM variant (PyMatching option) that uses the link between X and Z errors. |
| Crossing | The $p$ where the curves of two distances meet. |
| Decoder | Classical algorithm: syndrome (or detection events) → correction. |
| Detector / detection event | A parity of measurements that is fixed without errors / one that came out wrong. |
| Detector error model | Stim's list of all independent fault mechanisms: probability, which detectors they fire, whether they flip the logical observable. |
| Logical error | The stored logical information is changed after decoding. |
| Logical error rate per shot / per round | Failures per experiment of $d$ rounds / converted to one round with $s = \frac12(1-(1-2e)^d)$. |
| McNemar's test | A test for two decoders on the same samples, using only the shots where exactly one fails. |
| MWPM | Minimum-weight perfect matching: pair up detection events with the cheapest total path length. |
| Paired comparison | Both methods evaluated on exactly the same samples. |
| Pauli errors X, Y, Z | Bit flip, both, phase flip. |
| Pre-registration / pass rule | The analysis and success criterion are fixed before the data are seen. |
| Shot | One simulated run of the whole experiment. |
| Stabilizer | A check operator equal to $+1$ on every valid encoded state. |
| Stim / Sinter / PyMatching | Stabilizer-circuit simulator / parallel sampling tool / matching decoder library. |
| Surface code (rotated) | A code on a $d \times d$ grid of data qubits with local four-qubit checks. |
| Syndrome | The pattern of check results. |
| Threshold | The physical error rate below which bigger codes give arbitrarily small logical error rates. |
| Union-find decoder | A fast decoder that grows clusters around detection events and then peels out a correction. |
| Wilson interval | A confidence interval for a proportion that behaves well even with few or zero failures. |
