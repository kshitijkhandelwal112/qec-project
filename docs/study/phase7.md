# Phase 7 study note: the surface code and Stim's memory circuits

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-12.

Code: `src/qec/surface.py`. Tests: `tests/test_surface.py`.
Experiment: `logs/experiment_log.md`, entry E7.1.
Figures: `figures/phase7_layout.png`, `figures/phase7_detection_rates.png`.

## Prerequisites

- Phases 4 and 5: checks (stabilizers), syndromes, logical operators, distance, and
  CSS codes, where every check is all-X or all-Z.
- Phase 3: depolarizing(p) applies X, Y, Z with probability p/3 each, so it flips a
  0/1 measurement with probability 2p/3.
- Phase 6: Stim, and the fact that a measurement in a Clifford circuit is either
  certain or a fair coin flip.

## The idea in plain language

**Why another code.** The Shor and Steane codes have distance 3 and stop there. The
surface code is a family: pick any odd d and you get a code of distance d, and every
check touches only neighbouring qubits on a flat grid. (ESTABLISHED; sources recalled
and to be verified: Dennis et al., arXiv:quant-ph/0110143; Fowler et al.,
arXiv:1208.0928.) "Rotated" is the variant that needs only d² data qubits.

**The layout.** ("o" = data qubit, "X"/"Z" = measure qubit of that type; distance 3.)

        x =  0   1   2   3   4   5   6
    y = 0            X
    y = 1        o       o       o
    y = 2            Z       X       Z
    y = 3        o       o       o
    y = 4    Z       X       Z
    y = 5        o       o       o
    y = 6                    X

![layout](../../figures/phase7_layout.png)

- Data qubits form a d × d grid.
- Every square of four neighbouring data qubits has one check on its four corners.
  The squares alternate between X-type and Z-type like a chessboard.
- On the sides, every second pair of data qubits has a two-qubit check: X-type on the
  top and bottom, Z-type on the left and right.
- Each check has its own helper qubit, the **measure qubit**, used to read it out.

**Counting (DERIVED before any circuit was generated).** Squares: (d-1)². Side
checks: (d-1)/2 on each of four sides, 2(d-1). Together (d-1)² + 2(d-1) = d² - 1
checks, half of each type. The d² data qubits with d² - 1 independent checks store
d² - (d² - 1) = 1 qubit.

| d | data qubits | measure qubits | all qubits (2d² - 1) |
|---|---|---|---|
| 3 | 9 | 8 | 17 |
| 5 | 25 | 24 | 49 |
| 7 | 49 | 48 | 97 |

**Why the checks commute.** An X check and a Z check anticommute once for every data
qubit they share. A square shares 2 qubits with each neighbouring square and with a
neighbouring triangle, never 1. (Tested for d = 3, 5, 7.)

**Logical operators.** Logical Z is Z on the whole top row: every X check touches a
row in 0 or 2 qubits, so the row passes all checks, yet it is not a product of
checks. Logical X is X on the left column. They share one qubit, so they anticommute,
as X and Z of one qubit must. Any other row (or column) is the same logical operator:
it differs from the top row by a product of Z checks. A Z *column* would not work: the
X triangle on the top touches it in 1 qubit. (All tested.)

**Distance d.** The lightest logical operator has weight d. Checked by exhaustive
search for d = 3 (all Pauli strings) and d = 5 (X-only and Z-only strings, which is
enough for a CSS code: the X part and the Z part of a logical operator each pass all
checks, and one of them is not a stabilizer). For d = 7 our own search was not run.

**One round of checking.** A Z-type check: reset its measure qubit to |0>, apply a
CNOT from each of its data qubits onto it (the measure qubit collects the parity),
measure it. An X-type check: H on the measure qubit, a CNOT from it onto each data
qubit, H again, measure. Stim runs all checks at once, in 7 steps per round:

    H on X-type measure qubits | CNOT | CNOT | CNOT | CNOT | H | measure and reset

Read from the circuits for d = 3, 5, 7 (OBSERVED; `test_order_of_the_cnots_as_read_from_stim`):
an X-type measure qubit visits its data qubits in the order lower right, lower left,
upper right, upper left; a Z-type one in the order lower right, upper right, lower
left, upper left. The order matters because an error on a measure qubit halfway
through spreads to the data qubits it still has to visit (the last two). With this
order those two lie side by side for an X-type check and one above the other for a
Z-type check, which is across the direction of the logical operator they could help
to build. (The reasoning is recalled from the literature, UNVERIFIED by us. What we
have: Stim's own search finds that d single errors are needed for an undetected
logical error, for d = 3, 5, 7, among errors that fire at most two detectors.)

**The memory experiment.** Start all data qubits in |0>, run r rounds of checks, then
read every data qubit. The parity of the top row of that final read-out is the value
of logical Z; it should be 0. Stim calls it the **observable**. (There is an X-basis
version: start in |+>, read in the X basis, observable = left column.)

**Detectors.** A single measurement can be random, so Stim compares measurements. A
**detector** is a set of measurements whose combined parity is certain when nothing
goes wrong. A **detection event** is a detector that came out with the other parity.
Each detector has coordinates (x, y, t): the measure qubit and a time slice.

| Time slice | What is compared | Which checks | How many |
|---|---|---|---|
| t = 0 | the first result with the known start | Z-type only | (d² - 1)/2 |
| t = 1 .. r-1 | a result with the same check's previous result | all | d² - 1 each |
| t = r | the check recomputed from the final data read-out, with its last result | Z-type only | (d² - 1)/2 |

In round 1 the X checks give a fair coin flip, because |00...0> is not an X-check
state; from round 2 on they must repeat themselves. Total: r(d² - 1) detectors and
r(d² - 1) + d² measurements (DERIVED first, then confirmed on Stim's circuits for
d = 3, 5, 7 and several r, in both bases).

**What Stim's generator adds (OBSERVED).** It numbers qubits along the grid, with
gaps: number = x + (2d + 1)·(y // 2). For d = 3 the 17 qubits carry numbers between 1
and 25, and `circuit.num_qubits` says 26. Count the qubits that are used, not
`num_qubits`.

## Worked example: distance 3, three rounds

Sizes: 9 + 8 = 17 qubits, 3·8 + 9 = 33 measurements, 4 + 8 + 8 + 4 = 24 detectors.
Without noise, 2000 shots gave no detection event and no observable flip.

One error put in by hand (exact, no randomness; from the tests):

| Error | Detectors that fire (x, y, t) | Observable |
|---|---|---|
| X on the centre data qubit (3,3), start of round 2 | (2,2,1) and (4,4,1) | not flipped |
| Z on the same qubit, start of round 2 | (4,2,1) and (2,4,1) | not flipped |
| X on the corner data qubit (1,1), start of round 2 | (2,2,1) only | flipped |
| Z on any data qubit, start of round 1 | none (Z does nothing to \|0>) | not flipped |
| Z check (2,2) reports the wrong bit in round 2 | (2,2,1) and (2,2,2) | not flipped |
| measure qubit of (2,2) wrongly reset after round 1 | (2,2,1) and (2,2,2) | not flipped |

A data error gives a pair of events side by side in space. A wrong measurement gives
a pair one after the other in time. An error at the edge gives a single event. Two
different errors can give the same events (last two rows). Pairing up events is the
job of the decoders in Phase 8.

**How often does a detector fire?** Take only data depolarizing noise, p = 0.01. A Z
check sees X and Y: each of its 4 data qubits flips it with q = 2p/3 = 0.006667. It
fires when an odd number of them flip:

    odd(q, 4) = (1 - (1 - 2q)^4) / 2 = (1 - 0.986667^4) / 2 = (1 - 0.947724) / 2 = 0.026138

Stim's samples: 2607 of 100,000 shots = 0.02607, 95% interval 0.02510 to 0.02708
(SIMULATED, E7.1, distance 5, detector (2,2,1)).

## Stim's four noise settings

Where each one puts noise (OBSERVED in the printed circuit; the effect of every
single error is tested):

| Setting | What is added |
|---|---|
| `before_round_data_depolarization` | depolarizing on every data qubit at the start of each round |
| `before_measure_flip_probability` | a flip before every measurement: measure qubits each round, data qubits at the end |
| `after_reset_flip_probability` | a flip after every reset: all qubits at the start, measure qubits after each round |
| `after_clifford_depolarization` | depolarizing after every H; two-qubit depolarizing after every CNOT |

A qubit that waits while others are operated on gets no error of its own.

Firing probability of a detector on a check of weight w (DERIVED by hand; equal to an
exact enumeration of all single errors to 14 digits; SIMULATED in E7.1):

| Only this noise | t = 0 | 0 < t < r | t = r |
|---|---|---|---|
| data depolarizing p | odd(2p/3, w) | odd(2p/3, w) | 0 |
| measurement flip p | p | odd(p, 2) = 2p(1-p) | odd(p, w+1) |
| reset flip p | odd(p, w+1) | odd(p, 2) | p |

For gate noise there is no short formula, because errors spread through the CNOTs.
`surface.detection_probabilities` lists every possible single error, records which
detectors it fires, and combines them with the same odd-number rule. It agrees with
Stim's own error analysis to 13 digits and with Stim's samples (E7.1).

With all four settings at p (the model planned for Phase 9), exact values:

| d, 3 rounds | p | average detector | X-type square, t = 1 | Z-type square, t = 1 |
|---|---|---|---|---|
| 3 | 0.001 | 0.0123 | 0.0181 | 0.0155 |
| 5 | 0.001 | 0.0140 | 0.0191 | 0.0155 |
| 5 | 0.01 | 0.1231 | 0.1621 | 0.1358 |

So at p = 0.001 a distance-5, 3-round shot has on average 72 × 0.0140 ≈ 1.0 detection
events; at p = 0.01 about 8.9. X-type squares fire more often than Z-type ones.
HYPOTHESIS for part of the gap: their measure qubits pass two extra noisy H gates per
round; a first-order count gives 4 × 2p/3 ≈ 0.0027 of the 0.0037 gap seen with gate
noise alone at p = 0.001. The rest is not explained here.

## Three questions

1. A distance-9 memory experiment runs 9 rounds. How many data qubits, measure qubits,
   measurements and detectors does it have?
2. In a 3-round, distance-3 experiment exactly two detectors fire: (4,4,1) and
   (4,4,2). Name a single error that explains it. What if (0,4,1) fires alone?
3. Only measurement flips are switched on, with p = 0.01. How often does a detector
   in a middle time slice fire, and why is it not 0.01?

Answers are at the bottom.

## Common pitfalls

- **A detector is not a measurement.** It is a parity of 1, 2 or up to 5 measurements.
- **Zero events without noise** shows that the detectors are certain. It does not
  show that the circuit measures the right checks; that needed its own tests.
- **A detection fraction is not a logical error rate.** No decoder was used in this
  phase and no logical error rate is reported.
- **`num_qubits` is 26 for 17 qubits.** Stim's numbers have gaps.
- **Stim reports events relative to the circuit as written.** An X gate you add is
  part of the circuit and fires nothing. To put in an error by hand, use an error
  with probability 1 (`X_ERROR(1)`).
- **p is not the firing probability.** Depolarizing p flips a check's view of one
  qubit with 2p/3, and several qubits and rounds add up by the odd-number rule.
- **In round 1 only half the checks have detectors**, and which half depends on the
  starting basis.
- **Distance 7 was not searched by our own code.** The statement for d = 7 rests on
  Stim's search, which covers one class of errors.
- **This is one fixed noise model** from Stim's generator, with no errors on waiting
  qubits. Other models give other numbers.

## Answers

1. 81 data qubits, 80 measure qubits (161 in all), 9·80 + 81 = 801 measurements and
   9·80 = 720 detectors.
2. The Z check at (4,4) reported the wrong bit in round 2 (or its measure qubit was
   wrongly reset just before round 2). For (0,4,1) alone: an X (bit-flip) error at
   the start of round 2 on a data qubit that only this Z check looks at. The check at
   (0,4) covers (1,3) and (1,5); (1,3) is also covered by (2,2), which would fire
   too, so the qubit is (1,5).
3. odd(p, 2) = 2p(1-p) = 0.0198. The detector compares two results; it fires when
   exactly one of the two is wrong.
