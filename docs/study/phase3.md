# Phase 3 study note: noise models

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-11.

Code: `src/qec/noise.py`, `src/qec/experiment.py`. Tests: `tests/test_noise.py`,
`tests/test_experiment.py`. Definitions of the three noise levels: `docs/noise_models.md`.
Experiments: `logs/experiment_log.md`, entries E3.1 and E3.2.

## Prerequisites

- Phase 2: states, gates, the Pauli matrices, measurement.
- Phase 0 and 1: binomial counts, Wilson intervals, the exact binomial test.

## The idea in plain language

**A noise channel is a random gate.** With some probability nothing happens;
otherwise an unwanted Pauli is applied. A channel is a table of probabilities:

    bit_flip(0.1)      I: 0.9   X: 0.1
    phase_flip(0.1)    I: 0.9   Z: 0.1
    depolarizing(0.3)  I: 0.7   X: 0.1   Y: 0.1   Z: 0.1

**What each Pauli does to a measurement** (DERIVED; `test_which_paulis_flip_which_measurement`):

| Error | Measuring 0 or 1 | Measuring + or - |
|---|---|---|
| X | flips | no effect |
| Z | no effect | flips |
| Y | flips | flips |

So a quantum code has to handle two kinds of error, bit flips and phase flips, and Y
counts as both. That is the reason the Shor code (Phase 4) nests two repetition codes.

**Two ways to compute with a channel**, shown equal in
`test_averaging_over_random_paulis_is_the_channel`:

- *Sampled:* for each shot draw one Pauli from the table and apply it. This is what
  every simulation in the project does.
- *Exact:* keep track of the average over all possible draws. That average is a
  "density matrix"; the channel acts on it as rho -> sum of probability · P rho P†.
  Used only in tests, as the reference answer.

**Three levels of noise model** (full definitions in `docs/noise_models.md`):

| Level | What can fail | Used in |
|---|---|---|
| code capacity | data qubits, once; measurements perfect | Phases 1, 4, 5, 8 |
| phenomenological | data qubits every round, and measurement results | not required; candidate for Phase 10 |
| circuit level | every gate, reset and measurement | Phases 7, 9, 10 |

## Worked example: depolarizing noise on |0>

Take depolarizing(0.3) and the state |0>.

| Drawn | Probability | Result | Measure |
|---|---|---|---|
| I | 0.7 | \|0> | 0 |
| X | 0.1 | \|1> | 1 |
| Y | 0.1 | i\|1> | 1 |
| Z | 0.1 | \|0> | 0 |

P(measure 1) = 0.1 + 0.1 = **0.2 = 2p/3**, not 0.3. (DERIVED;
`test_depolarizing_on_zero_flips_with_probability_two_thirds_p`.)

Simulated check (SIMULATED, E3.1): 199,679 flips in 1,000,000 shots, rate 0.19968,
95% Wilson interval [0.19890, 0.20046], theory 0.20000.

The same table on |+>, measuring + or -: X leaves |+> alone, Z and Y turn it into
|->, so P(-) = 0.2 again. Simulated: 199,786 in 1,000,000.

**When is the state completely scrambled?** When I, X, Y, Z are equally likely, each
1/4. That is p = 3/4. At p = 1 the identity never happens and |0> ends up as |1> two
times out of three.

**Two qubits.** two_qubit_depolarizing(0.15) applies one of the 15 non-identity pairs
with probability 0.01 each. Qubit 0 gets an error in 12 of the 15 pairs: probability
0.12. Both get an error in 9 of the 15: probability 0.09. If the two qubits had
independent errors of probability 0.12, "both" would be 0.0144. The errors are
correlated. (DERIVED; `test_two_qubit_depolarizing_is_not_two_independent_channels`.)

## What the simulations showed (SIMULATED)

- **E3.1.** 42 counts of 1,000,000 shots: three channels, seven values of p, two
  measurements. It passed the rule fixed before the run (no count disagrees; smallest
  p-value 0.0088 against a threshold of 0.00024). The 14 counts that theory says must
  be zero were exactly zero.
- 4 of its 28 random-outcome intervals missed the theory (1.4 expected, 4.9% chance).
  On its own that did not trigger the follow-up rule (set at 1% in advance).
- **Across all runs so far** 12 of 106 intervals had missed (5.3 expected, 0.7%
  chance). That pattern, not any single run, prompted **E3.2**: 2,000 independent
  repeats of each of three samplers, 6,000 counts in all, with the pass rule written
  first. Result: mean z² of 1.011, 1.004 and 1.025 (1 expected) and 300 of 6,000
  intervals missing (5.0%). The samplers scatter exactly as a binomial should.
- Conclusion: the earlier excess of misses was chance. The calibration covers three
  samplers at one setting each; it is strong evidence, not a proof for every setting.

## Check your understanding

1. A channel applies X with probability 0.1 and Z with probability 0.2, never Y.
   How often does it flip a 0/1 measurement? A +/- measurement?
2. Why is depolarizing(p) "fully random" at p = 3/4 and not at p = 1? What does p = 1
   do to |0>?
3. For two_qubit_depolarizing(0.15), what is the probability that qubit 0 has an
   error? That both qubits have one? Why does that show the errors are correlated?

Answers are at the bottom.

## Common pitfalls

- **"Depolarizing p" is not "flip probability p".** It is 2p/3. The test suite has a
  negative control that rejects p.
- **Two conventions for depolarizing differ by a factor 4/3.** Always say which one.
  Ours matches Stim's.
- **Y is two errors in one.** It is both a bit flip and a phase flip.
- **State the noise level with every result.** A code-capacity threshold and a
  circuit-level threshold are not comparable.
- **Two-qubit depolarizing is correlated**, not two single-qubit channels.
- **Random Paulis are a model.** Real hardware has errors that are not random Paulis.
  Everything here is a simulation of the model.
- **A tolerance can make a test meaningless.** `pytest.approx(x, rel=1e-9)` also
  accepts anything within 1e-12 of x, so for tiny x it accepts 0. This phase found
  two such comparisons; they now use `abs=0`.
- **Look at the pattern across runs, not just each run.** Two runs each inside their
  own rule added up to something unusual. The right response was a planned test with
  enough data to decide, not shrugging and not rerunning until it looked nice.

## Answers

1. 0.1 for the 0/1 measurement (only X flips it) and 0.2 for +/- (only Z flips it).
   (Checked against the code.)
2. Fully random means I, X, Y, Z each with probability 1/4, which is p = 3/4. At
   p = 1 the identity never happens: |0> becomes |1> with probability 2/3 and stays
   |0> with probability 1/3. (Checked against the code.)
3. 12/15 × 0.15 = 0.12 and 9/15 × 0.15 = 0.09. Independent errors of probability 0.12
   would both occur with probability 0.12² = 0.0144, about six times less often.
   (Checked against the code.)
