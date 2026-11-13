# Phase 10 experiment plan: does correlated matching help, and why?

Written by Claude Code for Kshitij on 2026-11-13, **before any Phase 10 code was written
or run**. This file is committed on its own first; later changes to it are separate
commits, so `git log docs/experiment_plan.md` shows what was fixed when.

Claim labels as in the README (ESTABLISHED / DERIVED / SIMULATED / HYPOTHESIS /
UNVERIFIED). Everything here is a plan for classical simulations of a mathematical
model. Nothing here is a hardware result, and nothing here is claimed to be new to the
field.

## 1. The question in plain words

Depolarizing noise puts an X, a Y or a Z error on a qubit, each with the same chance.
A Y error is an X error and a Z error on the same qubit at the same time, so it fires
**both** kinds of checks. The decoder of Phase 9 (plain MWPM) pairs up the fired Z-type
checks and the fired X-type checks as two separate problems. It never asks: "an X-type
check next to this qubit fired too, so was it a Y?"

PyMatching has a second mode, **correlated matching**, which matches once, looks at
which errors that first answer implies, makes the "other half" of each implied Y error
cheaper, and matches again.

Questions:

1. On the same shots, how much less often does correlated matching fail than plain
   MWPM, under the circuit-level noise of Phase 9?
2. Does the gain grow with the code distance?
3. Is the gain really caused by the link between X and Z errors? (A control experiment
   removes the link and keeps every error rate the same.)
4. Secondary: do the crossings of Phase 9 move?

## 2. What is known already, and what would be ours

- ESTABLISHED idea: a Y error links the two decoding problems, and a decoder that uses
  the link can do better than one that does not. (Phase 8 showed a small case of this
  at code capacity: the full lookup table, which counts Y once, made 9% fewer logical
  errors at distance 3 than decoding X and Z apart.)
- From the installed library, not checked by me: PyMatching's documentation calls
  correlated matching "a more accurate variant of matching" and points to
  arXiv:1310.0863 for the algorithm. **UNVERIFIED** reference; for you to check.
- So the *direction* of the answer to question 1 is expected. If it comes out, that is
  "an expected effect seen in our setup", not a discovery.
- What would be ours (new to this repo, **not claimed new to the field**): the size of
  the gain for this noise model and these distances, with intervals; the exact counts
  at distance 3; the control experiment of question 3; whether the Phase 9 crossings
  move.
- "Reproduced" will be used for one thing only: counts of this run that must equal
  counts of an earlier run in this repo (E9.1's exact bounds, E9.3's seeded counts).
- Negative results are results: "no measurable gain" or "the control also shows a gain"
  would be reported in the same place and at the same length.

**Seen before this plan was written:** the signatures and documentation text of
`pymatching.Matching.from_detector_error_model(..., enable_correlations=...)` and
`decode_batch(..., enable_correlations=...)`, and the list of Sinter's built-in decoders
(it contains `pymatching-correlated`). No circuit was sampled or decoded with correlated
matching. All plain-MWPM numbers of Phase 9 are known and are used below to choose
shots.

## 3. Noise models

All circuits are Stim's rotated surface-code memory circuits with rounds = distance
(`surface.memory_circuit`), as in Phase 9.

| Name | What is noisy | How it is built |
|---|---|---|
| CIRCUIT | everything: gates, resets, measurements, waiting; all with the same p | `memory_circuit(d, d, basis, p=p)`, the model of Phase 9 |
| DEP | data qubits get a depolarizing error (X, Y, Z with p/3 each) before every round; every measurement result is flipped with probability p; gates and resets are perfect | `memory_circuit(d, d, basis, p=0, before_round_data_depolarization=p, before_measure_flip_probability=p)` |
| TWIN | as DEP, but each data qubit gets an X error with probability 2p/3 and, **independently**, a Z error with probability 2p/3 | DEP with every `DEPOLARIZE1(p)` replaced by `X_ERROR(2p/3)` and `Z_ERROR(2p/3)` (new function, to be written and tested) |

Why TWIN is the right control (DERIVED, by hand; to be tested before use):

- In DEP a qubit gets "an X part" (X or Y) with probability p/3 + p/3 = 2p/3, and "a Z
  part" (Z or Y) with probability 2p/3. In TWIN the same. Only the chance of both at
  once differs: p/3 in DEP, (2p/3)² in TWIN.
- The Z-basis experiment's outcome and its Z-type checks see only the X parts. So the
  fired Z-type checks together with the logical outcome have exactly the same
  probabilities in DEP and TWIN.
- Plain MWPM decides the logical outcome from the Z-type checks alone. So plain MWPM
  must have **exactly the same** failure probability in DEP and TWIN.
- In TWIN the X-type checks carry no information about the X parts. A decoder that
  gains in DEP by using the link has nothing to gain in TWIN.

## 4. Decoders

| Name | Definition |
|---|---|
| plain (baseline) | `decoders.stim_matching(circuit)`: PyMatching from `circuit.detector_error_model(decompose_errors=True)`. The decoder of Phase 9, checked against exact bounds in E9.1. |
| correlated | PyMatching from the same error list with `enable_correlations=True`, decoding with `enable_correlations=True`. |

Fairness: both decoders get the same error list and **the same sampled shots**
(detection events are sampled once and handed to both). No tuning of either.

## 5. Variables

- Changed on purpose: decoder (plain, correlated); noise model (CIRCUIT, DEP, TWIN);
  distance; p; basis (Z and X for CIRCUIT, Z only for DEP and TWIN).
- Measured: for every point the four counts of a paired comparison (both fail, only
  plain fails, only correlated fails, neither fails).
- Held fixed: circuits from Stim's generator, rounds = distance, error list with
  `decompose_errors=True`, library versions, batch sizes.

## 6. Metric and uncertainty

- **Logical error rate per shot** (a shot has d rounds) of each decoder, with 95% Wilson
  intervals. One kind of logical error per basis, as in Phase 9. Per round is used only
  in part C, where Phase 9 used it too.
- **Main number: the ratio R = (failures of plain) / (failures of correlated) on the
  same shots.** R = 1 means no gain, R = 2 means half as many failures.
- Is a difference real? Exact paired test (McNemar): among the shots where exactly one
  decoder fails, each decoder should be the failing one half of the time if they are
  equally good. Two-sided exact binomial test of "only plain fails" out of "exactly one
  fails" against 1/2. Uses `stats.binomial_two_sided_p_value`, which exists and is tested.
- Interval for R (DERIVED with the delta method, to be tested on synthetic data with a
  known ratio before it is used): with a = both fail, b = only plain fails, c = only
  correlated fails, R = (a + b) / (a + c) and the standard error of log R is
  sqrt((b + c) / ((a + b)(a + c))). 95% interval: R times exp(±1.96 × that).
- Several points are tested at once, so the limit for a single p-value is 0.01 divided
  by the number of points of that hypothesis (Bonferroni), as in earlier phases.
- All intervals are statistical only.

## 7. Hypotheses and how each is decided

| | Statement | Status before the run | Decided by |
|---|---|---|---|
| H0 | Plain MWPM has the same failure probability in DEP and TWIN. | DERIVED (section 3) | Part A: Fisher's exact test of the plain counts, DEP against TWIN, at every point. Holds if no p-value is below 0.01 / points. Also checked exactly in the tests (same matching graph) and in E10.1 (bounds overlap). |
| H1 | In TWIN, correlated matching gives the same prediction as plain MWPM on every shot. | HYPOTHESIS about the implementation | Part A: the number of TWIN shots on which the two predictions differ. Predicted: 0. |
| H2 | In DEP, correlated matching fails less often than plain MWPM. | HYPOTHESIS (expected direction) | Part A: at each DEP point, "supported" if the paired p-value is below 0.01 / points and correlated has fewer failures; "contradicted" if below and it has more; else "undecided". |
| H3 | In CIRCUIT, correlated matching fails less often than plain MWPM at every point. | HYPOTHESIS (expected direction) | Part B: same rule as H2. |
| H4 | In CIRCUIT, the gain R grows with the distance at fixed p. | HYPOTHESIS; I have no derivation | Part B: for each basis and p, compare R at distance 3 with R at the largest distance run. "Supported" if the two 95% intervals do not overlap and the larger distance has the larger R; "contradicted" if they do not overlap the other way; else "undecided". |
| H5 | With correlated matching the per-shot crossings of neighbouring distances lie at higher p than with plain MWPM. | HYPOTHESIS, secondary | Part C: for each pair, "supported" if the two 95% bootstrap intervals do not overlap and the correlated one is higher. |

No size of the gain is predicted: I have no derivation for one. The exact counts at
distance 3 (E10.1) will be computed before the sampled runs and then act as the
prediction for the distance-3, small-p points.

How question 3 is answered: the gain is attributed to the X-Z link if H0, H1 and H2
all hold. If H1 fails (the two decoders differ in TWIN), the paired test decides
whether correlated is better, worse or equal there, and the attribution is weakened
accordingly and said so.

## 8. The experiments

Each has its own script with these rules in its docstring. Code is committed before a
run; runs happen on a clean tree; every run is kept in `logs/experiment_log.md`.

**E10.1 Exact counts at distance 3 (no sampling needed for the main statement).**
Distance 3, 3 rounds. For both decoders, try every set of at most three faults
(`decoders.fault_set_terms`, extended to take the decoder). Models and p: CIRCUIT in
both bases at p = 0.0002, 0.0005, 0.001 (the points of E9.1); DEP and TWIN in the Z
basis at p = 0.0005, 0.001, 0.002.
- Reproduced check: the plain bounds for CIRCUIT must equal E9.1's numbers.
- Result: for each decoder the number of failing pairs and triples, and lower and
  upper bounds on its failure probability; from these, bounds on R.
- Sampled check (as E9.1): one seeded paired sample per point; shots = 10,000 / (plain
  lower bound), rounded up to a million, at most 4×10⁸. PASS if every count of either
  decoder is consistent with its bounds (`experiment.evaluate_bounds`, limit 0.01 /
  number of samples). This is the check of the new correlated pipeline.

**E10.2 Pilot: cost, and where the baseline works in DEP. No correlated failure count
is recorded.**
- Cost: seconds for sampling, plain decoding and correlated decoding, CIRCUIT, Z basis,
  distances 3 to 11, p = 0.004 and 0.008, 100,000 shots each.
- Baseline in DEP: plain MWPM only, Z basis, distances 3, 5, 7, p = 0.005, 0.0075,
  0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.05, 100,000 shots each (Sinter).
- Rule 1 (p values of part A): let c be the rough per-shot crossing of distances 3 and
  5 (`threshold.grid_crossings`), if there is exactly one; otherwise that of 5 and 7;
  if neither exists the plan is revised in a logged commit before going on. Part A
  uses p = c × 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, each rounded to two significant digits.
- Rule 2 (budget): estimated time of the main run = shots × measured cost, on 10
  workers, plus 10%. If it is above 120 minutes, apply these cuts in this order until
  it is not: (1) part C without distance 11; (2) part C without the X basis; (3) part
  B without p = 0.001; (4) no part C. Whatever is cut is reported as cut.

**E10.3 Main run** (one script, seeded, with a checkpoint file; seed 20261113).

*Part A, the control.* DEP and TWIN, Z basis, distances 3, 5, 7, the six p values of
rule 1, 5,000,000 shots per point and model, both decoders on the same shots. Decides
H0, H1, H2.

*Part B, the main question.* CIRCUIT, Z and X basis, both decoders on the same shots.
Shots chosen now from the plain failure rates measured in E9.3, to expect at least
about 1,700 plain failures everywhere:

| p | d = 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|
| 0.001 | 5,000,000 | 30,000,000 | 100,000,000 | not run | not run |
| 0.002 | 2,000,000 | 5,000,000 | 10,000,000 | 30,000,000 | not run |
| 0.003 | 1,000,000 | 2,000,000 | 3,000,000 | 5,000,000 | 10,000,000 |
| 0.004 | 1,000,000 | 1,000,000 | 1,000,000 | 2,000,000 | 3,000,000 |

"Not run": 1000 failures would need more than 10⁸ shots (E9.3: 24 failures in 10⁷
shots at d = 9, p = 0.001). Decides H3 and H4. Points with fewer than 1000 plain
failures are reported and marked.

*Part C, the crossings (secondary).* The 440 fit points of E9.3 (p = 0.0050 to 0.0136,
1,000,000 shots, distances 3 to 11, both bases) sampled again **with E9.3's seeds**, so
the shots are the same, and decoded by both decoders.
- Reproduced check: the plain counts must equal E9.3's seeded counts at every point.
- Pair crossings per shot and per round for the correlated decoder with Phase 9's
  estimator, Phase 9's windows and 2000 bootstrap redraws. An estimate is reported
  only if fewer than 5% of its redraws fail to give exactly one crossing in the window;
  otherwise "no estimate in the pre-set window", plus the rough grid crossing as a
  description. Any estimate with a window chosen after seeing these counts would be
  labelled exploratory.
- No scaling fit and no threshold estimate: Phase 9 showed that the formula does not
  fit and that the crossings have not settled. Decides H5.

**Check of the correlated pipeline at larger distances** (inside E10.3): Sinter's own
`pymatching-correlated` decoder on fresh samples at CIRCUIT, distances 5 and 7,
p = 0.004, both bases, 1,000,000 shots, against our correlated counts of part B at the
same four points (Fisher's exact test, limit 0.01 / 4).

**Follow-up rule** (as in earlier phases): if the number of 95% misses or of p-values
below 0.05 in a check is itself improbable (chance below 1%), one replication with
seed + 1 is run and both are reported.

## 9. What will be reported whatever happens

- Every point: distance, rounds, noise model, basis, decoder, shots, the four paired
  counts, both rates with Wilson intervals, R with its interval, the paired p-value,
  per shot, seed, versions, git commit.
- For every hypothesis: the numbers of points supported, contradicted and undecided.
- Every cut made by the budget rule, every point with too few failures, every
  estimate that could not be made.
- The answer to each of the four questions in one sentence each, with its label.

## 10. Known limits before starting

- Distances up to 11 at most, rounds = distance, one family of noise models.
- R at small p and large distance rests on few failures; the shots table says where.
- TWIN exists for DEP only. For CIRCUIT there is no simple "same rates, no link"
  version (two-qubit gate errors link more than two things), so question 3 is answered
  for data-qubit noise and only suggested for gate noise.
- The Z-type and X-type checks in Stim's circuits are not built alike (Phase 7: X-type
  squares fire more often), so Z and X basis are reported separately.
- Correlated matching is PyMatching's two-pass method, used as a black box. Other
  correlation-aware decoders exist and are not tried.
- Speed is measured only roughly, in the pilot, on one machine.
- A simulation of a mathematical model, not a hardware measurement.

## 11. Order of work

1. This plan, committed alone.
2. Tests first, then code: the decoder option, paired counting on the same shots, the
   TWIN circuit, the paired test and the interval for R; planted bugs for each.
3. E10.1, then E10.2, then E10.3; each: commit code, run on a clean tree, commit results.
4. Study note, logs, README, project state.

## 12. Amendments

Each amendment is its own commit, made after the plan above was first committed. The
text above is not edited.

### Amendment 1 (2026-11-13): after the unit tests ran, before E10.1

**What the unit tests showed** (`tests/test_correlated.py`; all exact, nothing sampled
except where the test says so):

1. The basis of H0 holds exactly at distances 3 and 5: the fired Z-type detectors
   together with the observable have the same probabilities in DEP and TWIN, and the
   plain decoder's matching graph is the same.
2. H1 holds in miniature: on all 65,536 syndromes of TWIN at distance 3 with 2 rounds,
   correlated matching predicts what plain MWPM predicts. In DEP some syndromes differ.
3. **Not expected:** under CIRCUIT noise at distance 3 with 3 rounds, *one fault alone*
   can fool correlated matching. At p = 0.001: 6 of 219 single faults in the Z basis and
   4 of 221 in the X basis. At p = 0.01: 0 (Z) and 6 (X). Plain MWPM is fooled by none.
   The same faults fail with Sinter's own `pymatching-correlated` decoder, so this is
   not our wiring. Each is one part of the two-qubit noise after a CNOT (probability
   about p / 15). Under DEP and TWIN no single fault fools either decoder.
   My test had predicted 0 ("expected, not derived"). That expectation was wrong.

**What follows from 3** (DERIVED): when a single fault can cause a failure, the failure
probability has a part proportional to p. Plain MWPM at distance 3 fails only from two
faults on, so its failure probability goes like p². For small enough p the correlated
decoder must therefore be **worse** than plain at distance 3 under CIRCUIT noise.

**What does not change:** no hypothesis, rule, p value or shot number above. H3 ("fewer
failures at every point") is now expected to be contradicted at distance 3 and small p.
It stays as written and the rule decides. This amendment records that the expectation
changed before E10.1 and why.

**What is added** (exact enumeration only; no sampling is added):

- E10.1 also reports, per decoder, the number of single faults that fool it and their
  total probability.
- E10.1 gets a second exact part, "fewer faults than the distance should need":
  (a) CIRCUIT, distances 3, 5, 7, rounds = distance, both bases, p = 0.0002, 0.0005,
  0.001, 0.002, 0.003, 0.004, 0.006, 0.008, 0.01: how many single faults fool each
  decoder (the number depends on p, as seen above).
  (b) CIRCUIT, distance 5, 5 rounds, both bases, p = 0.001 and 0.004: how many pairs of
  faults fool each decoder (about 1.4 million pairs each).
  Expectation for plain MWPM (HYPOTHESIS; Stim's circuits are built to keep the full
  distance): none in (a) and none in (b). For correlated matching I state no
  expectation, having just been wrong.
- A fifth question, prompted by this finding and therefore **exploratory**: at distance
  3 under CIRCUIT noise, below which p is correlated matching worse than plain? It is
  answered from E10.1's exact bounds at its three p values, without new sampling.

### Amendment 2 (2026-11-13): written after E10.3, E10.4 and E10.5 had run

This amendment is a record, not a plan: the three runs it mentions were finished when it
was written. It is here so that a reader of the plan sees everything that was run.

**What does not change:** no hypothesis, rule, p value or shot number above. The
verdicts of E10.3 are those of the rules in sections 7 and 8.

**What was added after the results of E10.3 were seen** (post hoc, therefore
**exploratory**; each with its own script whose rules were committed before it ran):

- E10.4, part 1 (`scripts/phase10_followup.py`): the one comparison with Sinter's
  correlated decoder whose p-value was 0.0089 (the limit was 0.01 / 4, and the follow-up
  rule of section 8 did not ask for a replication) was repeated with 5,000,000 shots
  each way.
- E10.4, part 2: R at distance 3 under DEP noise has a step between p = 0.019 and
  0.023. Every set of at most 5 faults was tried on both decoders at the six p of part A.
- E10.5 (`scripts/phase10_crosscheck.py`, no new sampling): E10.4 showed that one sample
  of part B was low. The 34 plain counts of part B were compared with E9.3's Sinter
  samples of the same points. The plan above had no independent check of those counts;
  it should have had one.

**What was not done:** the crossings of the correlated decoder were not estimated
again with new windows (section 8 says such an estimate would be exploratory; it also
needs its own pilot). Part B was not replicated with another seed: no rule asked for it.

Results: `logs/experiment_log.md`, entries E10.3 to E10.5.
