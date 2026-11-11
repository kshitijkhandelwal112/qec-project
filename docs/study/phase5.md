# Phase 5 study note: stabilizer codes as binary matrices, CSS codes, the Steane code

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-11.

Code: `src/qec/stabilizer.py`, `steane_code` in `src/qec/codes.py`.
Tests: `tests/test_stabilizer.py`, the Steane section of `tests/test_codes.py`,
`tests/test_stim_crosscheck.py`. Experiment: `logs/experiment_log.md`, entry E5.1.

## Prerequisites

- Phase 0: GF(2), rank, null space.
- Phase 1: the Hamming(7,4) code and its check matrix.
- Phase 2: when two Pauli strings commute.
- Phase 4: stabilizers, syndromes, logical operators.

## The idea in plain language

In Phase 4 a code was a list of Pauli strings and every question was answered by
looking at letters. Here each string is written as bits, and the same questions
become the linear algebra of Phase 0.

**Binary form.** A string on n qubits becomes 2n bits, x part then z part:

    X -> x = 1, z = 0      Z -> x = 0, z = 1      Y -> x = 1, z = 1      I -> 0, 0
    "XZ"  ->  [ 1 0 | 0 1 ]          "YI"  ->  [ 1 0 | 1 0 ]

A list of strings becomes a matrix with one row each: the **check matrix**. The
phase (+, -, i) is dropped.

**The commutation rule.** Two strings anticommute exactly when

    x1 . z2 + z1 . x2   is odd        (arithmetic mod 2)

This is the Phase 2 rule in bits: a qubit contributes 1 when one string has an X part
there and the other a Z part. (DERIVED; checked against the letter rule for all 256
pairs of two-qubit strings in `test_gf2_commutation_matches_the_letter_rule`.) Note
the cross: x with z. The plain dot product of two rows is the wrong formula.

**What linear algebra now answers:**

| Question | In bits |
|---|---|
| Do all the checks commute? | the commutation matrix is all zero |
| Product of two strings (ignoring phase) | XOR of the rows |
| Is a check redundant? | the rows do not have full rank |
| How many qubits does the code store? | k = n - rank |
| Is this string a product of checks? | adding its row does not raise the rank |
| Which strings commute with every check? | a null space |
| Logical operators | those strings, minus the products of checks |
| Distance | the weight of the lightest logical operator |

| Code | n | rank | k | distance |
|---|---|---|---|---|
| 3-qubit bit-flip | 3 | 2 | 1 | 1 |
| [[4,2,2]] (checks XXXX, ZZZZ) | 4 | 2 | 2 | 2 |
| five-qubit code (checks XZZXI and its shifts) | 5 | 4 | 1 | 3 |
| Steane | 7 | 6 | 1 | 3 |
| Shor | 9 | 8 | 1 | 3 |

(Computed by `stabilizer.num_logical_qubits` and `stabilizer.distance`; the values are
ESTABLISHED and the tests assert them.)

**CSS codes.** If every check is all-X or all-Z, the check matrix splits in two:

    [ Hx | 0  ]     X-type checks: they detect Z errors
    [ 0  | Hz ]     Z-type checks: they detect X errors

Hx and Hz are ordinary classical check matrices. The only condition is that X checks
commute with Z checks: every row of Hx must overlap every row of Hz on an even number
of qubits, **Hx · Hzᵀ = 0**. Bit flips and phase flips are then two classical decoding
problems. (ESTABLISHED: Calderbank, Shor and Steane.)

## Worked example 1: the 3-qubit code in bits

    ZZI  ->  [ 0 0 0 | 1 1 0 ]
    IZZ  ->  [ 0 0 0 | 0 1 1 ]            rank 2, so k = 3 - 2 = 1

Does XXX = [1 1 1 | 0 0 0] commute with ZZI? x1·z2 = (1,1,1)·(1,1,0) = 2, z1·x2 = 0.
Total 2, even: they commute. With ZII = [0 0 0 | 1 0 0]: (1,1,1)·(1,0,0) = 1, odd:
XXX and ZII anticommute, as logical X and logical Z must.

Is ZIZ a stabilizer? Its row [000 | 101] is the XOR of the two rows above, so yes.
Is ZII? No: adding its row raises the rank to 3. It commutes with both checks and is
not a product of them, so it is a logical operator of weight 1. Distance 1.

## Worked example 2: the Steane code

Take the Hamming(7,4) check matrix of Phase 1:

    H = [0 0 0 1 1 1 1]
        [0 1 1 0 0 1 1]
        [1 0 1 0 1 0 1]

Any two rows overlap on exactly 2 positions and every row has 4 ones, so H·Hᵀ = 0
over GF(2). (DERIVED; `test_hamming_check_matrix_is_orthogonal_to_itself`.) So the
same H can serve as both Hx and Hz:

    IIIXXXX   IXXIIXX   XIXIXIX        three X-type checks
    IIIZZZZ   IZZIIZZ   ZIZIZIZ        three Z-type checks

Six independent checks on seven qubits: k = 1. Logical X = XXXXXXX, logical Z =
ZZZZZZZ. Lighter versions exist (XXXIIII, found by `stabilizer.logical_operators`),
and none is lighter than 3: this is a [[7,1,3]] code.

**Decoding is Hamming decoding, twice.** An X error on qubit 4 (position 5 counting
from 1) flips the Z checks in the pattern 1 0 1: column 5 of H, the number 5 in
binary, exactly as in the Phase 1 worked example. A Z error does the same to the X
checks. A Y does both. All 21 single-qubit errors have different syndromes and all are
corrected (`test_steane_corrects_every_single_qubit_pauli_error`).

**The encoded states.** |0_L> is an equal mix of the 8 words spanned by the rows of H:

    0000000 0001111 0110011 0111100 1010101 1011010 1100110 1101001

and |1_L> is the same with every bit flipped (`test_steane_encoding_by_hand`). The
encoding circuit is checked against a second construction that only uses the
stabilizers (`test_steane_circuit_matches_the_projector_construction`) and against
Stim.

**A bonus property (ESTABLISHED).** A Hadamard on every one of the seven qubits acts
as a Hadamard on the stored qubit, because the X checks and Z checks are the same
pattern (`test_steane_hadamard_on_every_qubit_is_a_logical_hadamard`).

### Which two-qubit errors defeat it?

There are 21 pairs of qubits and 9 letter choices: 189 errors of weight 2. Counted by
hand before running the code:

| Letters | How many | Fail | Why |
|---|---|---|---|
| X and X | 21 | 21 | two bit flips look like one flip on a third qubit; "fixing" it completes a weight-3 logical X |
| Z and Z | 21 | 21 | the same for phase flips |
| Y and Y | 21 | 21 | both at once |
| mixed (X with Z, X with Y, Y with Z) | 126 | 84 | three different errors share each of the 42 remaining syndromes and differ by logical operators; the table can hold only one |
| total | 189 | **147** | |

(DERIVED by hand, then confirmed by the enumeration; `test_steane_failing_patterns_by_weight`.
Which 42 of the mixed errors are the lucky ones depends on the order in which the table
is filled. The count does not.)

So the logical error rate starts as 147 · (p/3)² = **16.3 p²**. The full formula uses
all the counts, N = 0, 0, 147, 693, 2226, 3822, 3675, 1725 for weights 0 to 7.

| p | bare qubit | Steane (7 qubits) | Shor (9 qubits) |
|---|---|---|---|
| 0.001 | 1.0e-03 | 1.6e-05 | 1.3e-05 |
| 0.01 | 1.0e-02 | 1.6e-03 | 1.3e-03 |
| 0.05 | 5.0e-02 | 3.4e-02 | 2.8e-02 |
| 0.1 | 1.0e-01 | 1.2e-01 | 9.7e-02 |

(DERIVED: exact values, code-capacity depolarizing noise, minimum-weight lookup decoder.)

The Steane code beats a bare qubit below p = 0.0811, the Shor code below p = 0.1049
(roots of the exact formulas). **This is not a ranking of the two codes.** The Shor
code spends nine qubits and the Steane code seven; the noise model has perfect checks;
and the answer can change with a different decoder or noise model.

A side remark, DERIVED by hand only: for the Steane code a decoder that treats bit
flips and phase flips separately also fails on exactly 147 weight-2 errors (it fails
whenever two X parts or two Z parts are present, which is 7 of the 9 letter pairs).
For the Shor code the two decoders differed (144 against 117).

## First contact with Stim

Stim is a fast simulator for circuits made of Clifford gates, Pauli noise and
measurements. From Phase 6 on it replaces the statevector simulator for anything
large. Reference to verify (recalled): C. Gidney, "Stim: a fast stabilizer circuit
simulator", Quantum 5, 497 (2021), arXiv:2103.02202.

In this phase Stim is only a second opinion. `tests/test_stim_crosscheck.py` compares:

| What | Ours | Stim |
|---|---|---|
| products, commutation, binary form of 200 random pairs of Pauli strings | `pauli.py` | `stim.PauliString` |
| state vectors of Bell, GHZ and 12 encoded states | `statevector.py` | `TableauSimulator.state_vector` |
| expectation values of stabilizers, logicals and random Paulis | `pauli_expectation` | `peek_observable_expectation` |
| syndromes of all 57 single-qubit errors on the three codes | `syndrome_of` | measuring the checks with `MPP` |
| the stabilizer group of each \|0_L> | our checks plus logical Z | `canonical_stabilizers` |
| one sampled result: bit-flip noise on the 3-qubit code | 3p² - 2p³ | `X_ERROR`, 200,000 shots |

All agree. Conventions confirmed by running Stim 1.16.0:

- Stim writes the identity as `_`: our "XIZ" is its `X_Z`.
- `state_vector(endian="big")` uses our qubit order; Stim's default is the opposite.
- A measurement result of 1 means the check gave -1.

## What the simulation showed (SIMULATED)

Details and caveats: `logs/experiment_log.md`, entry E5.1.

- 11 points, 8.8e6 shots, passed the rule fixed before the run: no point disagrees
  with the prediction (smallest p-value 0.23) and every point has at least 1000 failures.
- Four points ran every shot on the statevector simulator, down to p = 0.02. They are
  the independent check of the decoder. The seven "fast" points share the failure rule
  with the prediction and check the sampling.
- No follow-up was needed or run.

## Check your understanding

1. Write the check-matrix rows of XYZI and ZZXI. Use the commutation rule to decide
   whether they commute, then confirm by counting letters.
2. A code on 5 qubits has 4 independent, commuting checks. How many qubits does it
   store? Someone adds a fifth check that is the product of two of the others. What
   changes?
3. On the Steane code the error is Y on the third qubit (qubit 2). What do the three
   Z checks report, and the three X checks? What does the decoder apply?

Answers are at the bottom.

## Common pitfalls

- **The rule crosses x with z.** x1·x2 + z1·z2 is not the commutation rule.
- **Phases are dropped.** The check matrix cannot tell ZZ from -ZZ, but they fix
  different states. When signs matter they are tracked separately (Stim does this).
- **Commuting and independent are separate requirements.** A valid set of generators
  needs both.
- **k = n - rank, not n minus the number of checks.** A redundant check stores nothing
  less.
- **Logical operators are not unique.** Multiplying by a check gives another one that
  acts the same way. The distance is the lightest of them all.
- **The CSS condition is Hx · Hzᵀ = 0**, not Hx = Hz. The Steane code is the special
  case where the two happen to be equal.
- **A Y error trips both kinds of check.** Decoding bit flips and phase flips
  separately throws that link away.
- **Finding the distance by brute force is exponential.** Fine for 9 qubits, hopeless
  for a large surface code.
- **Stim only does Clifford circuits.** No T gate.

## Answers

1. XYZI -> [1 1 0 0 | 0 1 1 0], ZZXI -> [0 0 1 0 | 1 1 0 0].
   x1·z2 = (1,1,0,0)·(1,1,0,0) = 2 and z1·x2 = (0,1,1,0)·(0,0,1,0) = 1. Total 3, odd:
   they anticommute. By letters: X/Z, Y/Z and Z/X clash, three positions, odd.
   (Checked against the code.)
2. k = 5 - 4 = 1. Nothing changes: the rank is still 4.
3. The X part of the Y makes the Z checks report 0 1 1, which is 3 in binary: position
   3. The Z part makes the X checks report 0 1 1 as well. The decoder applies Y on
   qubit 2. (Checked against the code: syndrome (0,1,1,0,1,1), X checks listed first.)
