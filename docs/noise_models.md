# Noise models used in this project

Written by Claude Code in Phase 3. Claim labels as in the README. This file defines
the three standard levels of noise model and says which phase uses which. Every
result in `logs/experiment_log.md` names one of them.

All noise in this project is simulated on a classical computer. None of it is a
measurement of real hardware.

## Building blocks: Pauli channels

A Pauli channel leaves a qubit alone with some probability and otherwise applies X,
Y or Z. (`src/qec/noise.py`)

| Channel | X | Y | Z | Flips a 0/1 measurement | Flips a +/- measurement |
|---|---|---|---|---|---|
| bit flip(p) | p | 0 | 0 | p | 0 |
| phase flip(p) | 0 | 0 | p | 0 | p |
| depolarizing(p) | p/3 | p/3 | p/3 | 2p/3 | 2p/3 |

The last two columns are DERIVED (X and Y flip a 0/1 measurement; Z and Y flip a +/-
measurement) and SIMULATED (experiment E3.1).

**Convention for depolarizing(p).** p is the probability that some error happens.
The state is completely scrambled at p = 3/4, not at p = 1. Another common convention
writes the channel as "replace the state by a random one with probability L"; the two
are related by L = 4p/3 (DERIVED, tested in `test_depolarizing_is_mixing_with_the_maximally_mixed_state`).
Our convention is the one Stim documents for `DEPOLARIZE1`: its built-in help says a
random non-identity Pauli is applied with the given probability and that "maximal
mixing occurs when the probability parameter is set to 75%" (read from Stim 1.16.0 on
2026-11-11; Stim is not used for any result before Phase 5).

**Two-qubit depolarizing(p).** With probability p, one of the 15 non-identity Pauli
pairs is applied (p/15 each). Each qubit on its own then sees depolarizing(4p/5)
(DERIVED, tested), but the two errors are correlated: it is not two independent
single-qubit channels. Stim's help for `DEPOLARIZE2` states maximal mixing at 93.75%
= 15/16, which matches (tested in
`test_two_qubit_depolarizing_at_fifteen_sixteenths_gives_the_maximally_mixed_state`).

## Level 1: code-capacity noise

- **What can fail:** the data qubits, once. Each data qubit independently gets an
  error from a single-qubit channel with parameter p.
- **What is assumed perfect:** encoding, every gate, and the syndrome measurement.
  Because the syndrome can be trusted, one round of measurement is enough.
- **In this repo:** `noise.sample_codes(noise.depolarizing(p), (shots, n), rng)`, or,
  through a Stim circuit, `surface.memory_circuit(d, 1, before_round_data_depolarization=p)`
  (one round; each basis then sees flips with probability 2p/3).
- **Used in:**
  - Phase 1, in its classical form (bit flips on a classical codeword).
  - Phase 4: the 3-qubit bit-flip code and the Shor code.
  - Phase 5: the Steane code. Its "corrects every single-qubit error" test is
    exhaustive, so it uses the error set of this model without sampling.
  - Phase 8: lookup, MWPM and union-find decoders on the surface code, distance 3
    and 5 (E8.1 with the NumPy sampler, E8.2 through Stim's circuit).

## Level 2: phenomenological noise

- **What can fail:** the data qubits before every round of syndrome measurement, and
  the measurement results themselves: each reported syndrome bit is wrong with some
  probability q (often q = p).
- **What is still assumed perfect:** the measurement circuit. Errors do not spread
  through gates.
- **Consequence:** one syndrome reading cannot be trusted, so the checks are repeated
  for several rounds and the decoder works on the whole history. This is why Phase 9
  uses rounds = d.
- **Used in:** no phase of PLAN.md requires it. It is a candidate for the "changed
  noise model" of Phase 10. It is defined here because it sits between the other two.
- **In Stim's generated circuits** (inspected in Phase 7, Stim 1.16.0): setting only
  `before_round_data_depolarization` and `before_measure_flip_probability` gives
  depolarizing noise on every data qubit at the start of each round and a flip before
  every measurement, with no gate errors, so nothing spreads. Two details differ from
  the description above: the final read-out of the data qubits is flipped with the
  same probability, and there is no data noise between the last round and that
  read-out. (OBSERVED in the printed circuit; the effect of every such single error
  is tested in `tests/test_surface.py`, and the firing rates are SIMULATED in E7.1.)
- With only `before_round_data_depolarization` and one round, the same circuit is
  code-capacity noise: one error per data qubit, then perfect checks. (DERIVED from
  the same inspection; used and SIMULATED in E8.2.)

## Level 3: circuit-level noise

- **What can fail:** every operation in the circuit that measures the checks.
  - after a one-qubit gate: single-qubit depolarizing
  - after a two-qubit gate: two-qubit depolarizing
  - after a reset: the qubit is prepared in the wrong state with probability p
  - before a measurement: the result is flipped with probability p
- **New effect:** errors spread. A single fault on a helper qubit in the middle of
  the circuit can reach several data qubits through CNOT gates. The rule behind this
  (X travels from control to target, Z from target to control) is tested in
  `tests/test_gates.py::test_cnot_copies_x_forward_and_z_backward`. (ESTABLISHED)
- **Used in:** Phase 7 (surface-code circuits generated by Stim), Phase 9 (threshold
  sweep, one p for all four mechanisms) and Phase 10.
- **In Stim:** `stim.Circuit.generated` takes `after_clifford_depolarization`,
  `before_round_data_depolarization`, `before_measure_flip_probability` and
  `after_reset_flip_probability`. What they add, as read from the circuits of Stim
  1.16.0 in Phase 7 and confirmed by tests and by E7.1:

  | Argument | Added to the circuit |
  |---|---|
  | `after_clifford_depolarization` | `DEPOLARIZE1` after every H, `DEPOLARIZE2` after every CNOT |
  | `before_round_data_depolarization` | `DEPOLARIZE1` on every data qubit at the start of each round |
  | `before_measure_flip_probability` | a flip before every measurement (measure qubits each round, data qubits at the end) |
  | `after_reset_flip_probability` | a flip after every reset (all qubits at the start, measure qubits after each round) |

  A qubit that waits while other qubits are operated on gets no error of its own; the
  once-per-round data depolarization is the only stand-in for that. The flips are X
  errors for 0/1 resets and measurements, Z errors for the +/- ones of the X-basis
  experiment.

## Which phase uses which

| Phase | Topic | Noise model |
|---|---|---|
| 1 | classical codes | bit flips on a classical codeword (classical code capacity) |
| 3 | this phase | single-qubit channels on one qubit, no code |
| 4 | 3-qubit code, Shor code | code capacity |
| 5 | Steane code | code capacity (exhaustive single errors) |
| 6 | Stim vs NumPy on small circuits | mostly noiseless; any noise is stated per experiment |
| 7 | surface-code circuits | circuit level (checked noiseless first) |
| 8 | lookup decoder vs MWPM | code capacity |
| 9 | thresholds | circuit level |
| 10 | plain against correlated matching | circuit level, and the two reduced models DEP and TWIN defined below |

## Two reduced models used only in Phase 10

Both use Stim's memory circuits with perfect gates and resets
(`surface.noise_model_circuit`). They sit between code capacity and circuit level and
are close to what the literature calls phenomenological noise (data errors plus
measurement errors), with one difference in each.

- **DEP:** before every round each data qubit gets a depolarizing error (X, Y, Z with
  p/3 each), and every measurement result is flipped with probability p.
  `memory_circuit(d, r, basis, p=0, before_round_data_depolarization=p, before_measure_flip_probability=p)`.
  A Y error fires checks of both kinds, so X and Z errors are linked.
- **TWIN:** the same, but each data qubit gets an X error with probability 2p/3 and,
  independently, a Z error with probability 2p/3 (`surface.uncorrelated_twin`). Each
  kind of error is exactly as likely as in DEP (X or Y: p/3 + p/3 = 2p/3), but one
  kind says nothing about the other. (DERIVED and tested: the fired Z-type detectors
  together with the logical outcome have the same probabilities in both models.)

TWIN is the control experiment of Phase 10: a decoder that gains in DEP by using the
link between X and Z errors must gain nothing in TWIN. Neither model describes a
device. Their job is to separate one effect.

What came out (SIMULATED, E10.3; Z basis, distances 3, 5, 7, p = 0.012 to 0.031,
5,000,000 shots per point and model): in DEP correlated matching failed less often
than plain MWPM at 18 of 18 points (plain failures / correlated failures from 1.07 to
2.02). In TWIN plain MWPM failed as often as in DEP, and the two decoders gave the same
prediction on all 90,000,000 shots.

## Why the level matters

Threshold numbers are only comparable within one level. A more detailed model has
more ways to fail, so its threshold is lower. My recollection of the usual figures
for the surface code with a matching decoder, all **UNVERIFIED** and for you to check:

| Level | Recalled threshold |
|---|---|
| code capacity (bit-flip noise) | about 10% |
| phenomenological | about 3% |
| circuit level | about 0.5% to 1% |

What this repo measured itself, next to those recollections (nothing more than "next
to": the recollected figures are for whatever model and decoder their sources used):

| Level | Measured here | Status |
|---|---|---|
| code capacity (bit-flip noise, minimum-weight decoding) | the exact curves of d = 3 and d = 5 cross at p = 0.0925 (Phase 8) | DERIVED; two distances, no fit, not a threshold estimate |
| phenomenological | not simulated | |
| circuit level (Stim's four settings all equal p, rounds = d, MWPM) | neighbouring distances from 3 to 11 cross at p = 0.0062 to 0.0078 per shot and 0.0123 to 0.0103 per round (Z basis; E9.3) | SIMULATED; the crossing still moves with d, so no threshold estimate is claimed |
| the same with PyMatching's correlated matching instead of plain MWPM | per round, neighbouring distances from 3 to 9 cross 0.0011 to 0.0018 higher at the 5 of 6 pairs that have an estimate; per shot only 1 of 6 pairs has one (E10.3) | SIMULATED; the windows had been fixed for plain MWPM; the crossings still move with d; no threshold estimate |

The two columns "per shot" and "per round" differ because a shot of distance d has d
rounds (`docs/study/phase9.md`).

Sources to verify (recalled from memory): Dennis, Kitaev, Landahl and Preskill,
"Topological quantum memory" (2002), arXiv:quant-ph/0110143; Fowler, Mariantoni,
Martinis and Cleland, "Surface codes: Towards practical large-scale quantum
computation" (2012), arXiv:1208.0928. I am fairly confident of these two arXiv IDs,
but check them before citing.

## Limits of this noise description

- Only Pauli noise is modelled. Real devices also have errors that are not random
  Paulis (for example slow drifts and small over-rotations). Sampling "one random
  Pauli per shot" is exact for Pauli channels only. (ESTABLISHED)
- Every error is independent of the others except inside a two-qubit depolarizing
  event. Real noise can be correlated across qubits and across time.
- No leakage out of the qubit's two levels, and no idle errors unless stated.
