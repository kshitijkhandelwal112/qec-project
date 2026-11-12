# Phase 6 study note: stabilizer simulation, and Stim as the reference

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-12.

Code: `src/qec/clifford.py`, `src/qec/stim_tools.py`, `src/qec/tableau.py` (optional part).
Tests: `tests/test_clifford.py`, `tests/test_stim_tools.py`, `tests/test_tableau.py`.
Experiments: `logs/experiment_log.md`, entries E6.1 and E6.2.

## Prerequisites

- Phase 2: the statevector simulator and measurement.
- Phase 4: stabilizers, syndromes, logical operators, the lookup decoder.
- Phase 5: Pauli strings as bits; first contact with Stim.

## The idea in plain language

**The statevector simulator does not scale.** It stores 2^n amplitudes: 30 qubits
already need 17 GB (Phase 2). A distance-7 surface code has about a hundred qubits.

**For Clifford circuits there is a shortcut.** A state reached from |00...0> with H, S,
CNOT and measurements is fixed completely by n signed Pauli strings, its stabilizers:

    |00>          +ZI, +IZ
    Bell state    +XX, +ZZ

A Clifford gate turns every Pauli string into another Pauli string, so applying a gate
only rewrites that list. Memory is about n² bits. (ESTABLISHED: the Gottesman-Knill
theorem; the method used here is from Aaronson and Gottesman, "Improved simulation of
stabilizer circuits", 2004, arXiv:quant-ph/0406196, recalled and to be verified.)

| Gate | X becomes | Y becomes | Z becomes |
|---|---|---|---|
| H | Z | -Y | X |
| S | Y | -X | Z |
| CNOT (control, target) | XI -> XX, IX -> IX | | ZI -> ZI, IZ -> ZZ |

(ESTABLISHED; `test_single_qubit_gate_rules_by_hand`, `test_cnot_rules_by_hand`.)

**Measuring qubit a** asks about the operator Z on that qubit:

- If some stabilizer anticommutes with it, the outcome is a fair coin flip. That
  stabilizer is replaced by +Z or -Z on qubit a, according to the outcome.
- Otherwise Z on that qubit is already a product of stabilizers, with a definite
  sign, and the outcome is certain.

So every measurement in a Clifford circuit is either certain or exactly 50/50, and a
whole record of outcomes has probability 2^-r, where r is the number of coin flips.
All possible records are equally likely. (ESTABLISHED;
`test_records_of_clifford_circuits_are_equally_likely`.)

**Unlike Phase 5, signs matter here.** +ZZ and -ZZ are different states.

## Worked example 1: a Bell pair in the tableau

    start            +ZI   +IZ
    H on qubit 0     +XI   +IZ          (Z becomes X)
    CNOT 0 -> 1      +XX   +ZZ          (X spreads to the target, Z to the control)

Measure qubit 0. Z on qubit 0 anticommutes with XX, so the outcome is random. Say it
is 1: XX is replaced by -ZI. The list is now -ZI, +ZZ.

Measure qubit 1. Z on qubit 1 is the product (ZI)(ZZ), both in the list, with sign
(-1)(+1) = -1. The outcome is certain: 1, the same as qubit 0.
(DERIVED by hand; `test_measurement_hand_cases`, and checked again while writing this note.)

## Worked example 2: seeing any logical error in one Stim shot

Stim returns measurement results, not the errors it sampled. Preparing |0_L> and
measuring logical Z at the end would show a logical X error but miss a logical Z,
which leaves |0_L> unchanged.

The fix (`stim_tools.memory_circuit`): store half of an entangled pair in the code.
The other half is a bare reference qubit that never sees noise. For the 3-qubit code
the state is (|0>|000> + |1>|111>)/√2, and

    X_ref · (logical X) = +1        Z_ref · (logical Z) = +1.

A logical X error flips the second check, a logical Z error the first, a logical Y
both. Take an X error on code qubit 0. The syndrome is (1, 0). The error anticommutes
with logical Z = ZII, so the Z check reads -1. The decoder says "X on qubit 0", which
also anticommutes with ZII, so after accounting for the correction the check is back
to +1: no failure. With two X errors the decoder's guess differs, the check stays
wrong, and the shot counts as a failure.
(`test_inserted_errors_give_our_syndromes_and_our_failure_verdicts` checks this
bookkeeping against the algebra of Phase 4 for every error of weight 1 and 2 on all
three codes.)

## What was compared, and what came out

**Stim against the statevector simulator on random circuits (E6.2).** 300 random
circuits on 2 to 6 qubits with measurements in the middle.

| Check | Kind | Result |
|---|---|---|
| state vector before the first measurement | exact | 0 mismatches |
| Stim never produces a record we call impossible | exact | 0 in 6,000,000 records |
| Stim produces every possible record (when there are at most 64) | exact | none missing |
| frequency of one record chosen in advance | sampled | no disagreement; 14 of 293 intervals miss, 14.7 expected |

**The three codes with Stim as the sampler (E6.1).** 36 points, 4.05e8 shots: every
point agrees with the exact formulas of Phases 4 and 5. The Shor and Steane codes are
now checked down to p = 0.001 with about 1000 failures per point. Stim sampled a
million shots of these circuits in about 0.03 s.

**Our own tableau simulator (optional part).** It agrees exactly with the statevector
simulator and with Stim: stabilizers and signs after random circuits, every possible
measurement record with its probability, and refusal of impossible records.

**A gap the planted-bug check found.** One deliberate bug in the tableau simulator,
a wrong sign when a row containing Y is multiplied into another, passed all the tests.
A survey showed why: only about 1 random circuit in 300 ever uses that rule in a way
that matters. Three tests were added: the rule against the Pauli products of Phase 2
(all 16 pairs), a 9-gate circuit found by search that does use it (with a control
showing the wrong rule fails there), and more and longer random circuits. The
simulator itself was correct; the tests could not have shown it.

## Check your understanding

1. A two-qubit state has stabilizers +XX and -ZZ. Which state is it? You measure
   qubit 0 and get 0. What will qubit 1 give, and is it certain?
2. A Clifford circuit contains 5 measurements, and exactly 8 different records are
   possible. What is the probability of each record? How many of the 5 outcomes were
   coin flips?
3. Why does the Stim experiment entangle the stored qubit with a reference qubit
   instead of preparing |0_L> and measuring logical Z at the end?

Answers are at the bottom.

## Common pitfalls

- **Signs are part of the state.** Dropping them (as the check matrices of Phase 5
  do) loses which state you have.
- **A measurement changes the list of stabilizers.** Later "certain" outcomes depend
  on earlier random ones.
- **Stim gives measurement records.** A 1 means the measured operator was -1. The
  sampled errors themselves are not returned.
- **Agreement on small circuits is not a proof for large ones.** Our side of the
  comparison stops at 6 qubits.
- **A shared ingredient is not an independent check.** In E6.1 the decoder table is
  ours on both sides of the comparison; only the sampling and the measurements are Stim's.
- **Random tests can miss a rarely used rule.** Passing 276 tests said nothing about a
  branch that 1 circuit in 300 reaches. Planting bugs is how that was noticed.
- **Clifford only.** No T gate, in Stim or in the tableau simulator.

## Answers

1. -ZZ says the two bits differ and +XX fixes the relative sign: (|01> + |10>)/√2.
   After qubit 0 gives 0 the list is +ZI, -ZZ, and Z on qubit 1 = (ZI)(ZZ) has sign
   (+1)(-1) = -1: qubit 1 gives 1, with certainty. (Checked against the code.)
2. All records are equally likely, so each has probability 1/8 = 2^-3. Three outcomes
   were coin flips; the other two were determined by them.
3. Logical Z leaves |0_L> unchanged, so that experiment cannot see logical Z errors.
   With the entangled pair, a logical X, Y or Z error each flips at least one of the
   two final checks.
