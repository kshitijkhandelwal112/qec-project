# Phase 4 study note: the first quantum codes

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-11.

Code: `src/qec/codes.py`, plus `measure_pauli` in `src/qec/pauli.py`.
Tests: `tests/test_codes.py`, `tests/test_qiskit_crosscheck.py`, `tests/test_notebook.py`.
Demo: `notebooks/demo_mvp.ipynb`. Experiment: `logs/experiment_log.md`, entry E4.1.

## Prerequisites

- Phase 1: the repetition code, syndromes, 3p² - 2p³.
- Phase 2: states, gates, Pauli strings, commute or anticommute.
- Phase 3: X, Y, Z errors and what each one flips; code-capacity noise.

## The idea in plain language

**The problem.** A qubit cannot be copied, and measuring it destroys it. So "send
three copies and take a majority vote" cannot be done directly.

**The way out: measure checks, not data.** Store a|0> + b|1> as a|000> + b|111>
(two CNOT gates). That is not three copies; it is one entangled state. Now measure
only the *parities* Z0Z1 ("do qubits 0 and 1 agree?") and Z1Z2. On the encoded state
both answers are always "yes" (+1), whatever a and b are, so the measurement reveals
nothing about the data and does not disturb it. (DERIVED;
`test_encoded_states_are_plus_one_eigenstates_of_every_stabilizer`)

**Stabilizers.** These always-yes checks are called stabilizers. An error that
anticommutes with a stabilizer flips its answer to "no" (-1). The list of answers is
the syndrome. This is the Phase 2 rule about commuting Pauli strings put to work.

**Logical operators.** Some Pauli strings commute with every stabilizer and still
change the stored qubit. XXX turns a|000> + b|111> into a|111> + b|000>: it acts as X
on the stored qubit and no check can see it. Those are the logical operators, and a
*logical error* is the decoder accidentally completing one.

**Decoding.** For each syndrome, apply the lightest error that could have caused it
(a lookup table). After that, whatever is left of error-times-correction has no
syndrome. It is either harmless or a logical operator.

## The 3-qubit bit-flip code

Stabilizers ZZI and IZZ. Logical X = XXX, logical Z = ZII.

| Error | Z0Z1 | Z1Z2 | Syndrome | Decoder applies |
|---|---|---|---|---|
| none | +1 | +1 | (0, 0) | nothing |
| X on qubit 0 | -1 | +1 | (1, 0) | X on qubit 0 |
| X on qubit 1 | -1 | -1 | (1, 1) | X on qubit 1 |
| X on qubit 2 | +1 | -1 | (0, 1) | X on qubit 2 |

(DERIVED by hand; `test_three_qubit_syndrome_table_by_hand`. Measuring the checks with
two helper qubits and four CNOTs, the way hardware would, gives the same syndromes:
`test_ancilla_circuit_gives_the_same_syndrome_as_direct_measurement`. Qiskit gives the
same state vector for that circuit: `tests/test_qiskit_crosscheck.py`.)

**Worked example: two flips.** Error X on qubits 0 and 1. Z0Z1 sees two flips, so it
still says "agree" (0). Z1Z2 says "disagree" (1). Syndrome (0, 1) is the syndrome of
"X on qubit 2", so the decoder flips qubit 2. Now all three are flipped: XXX, a logical
X. (DERIVED; `test_three_qubit_code_corrects_one_bit_flip_and_fails_on_two`)

**Logical error rate under bit-flip noise.** Fails when 2 or 3 of the qubits flip:

    3 p² (1 - p) + p³ = 3p² - 2p³        (DERIVED)

the same formula as the classical 3-bit repetition code. It beats a bare qubit
(failure p) for every p below 1/2.

**The catch: phase flips.** Z on any one qubit commutes with both checks, so the
syndrome is (0, 0), and it changes a|000> + b|111> into a|000> - b|111>: a logical Z.
Under depolarizing noise, 6 of the 9 single-qubit errors (every Z and every Y) are
already logical errors, so the rate starts as 6 · p/3 = **2p**, twice as bad as no code
at all. (DERIVED; `test_three_qubit_code_under_depolarizing_noise_is_worse_than_no_code`)
As a quantum code its distance is 1.

## The Shor code

Protect against phase flips the same way in the other basis, then nest the two:

    |0> -> (|000> + |111>)(|000> + |111>)(|000> + |111>) / 2√2
    |1> -> (|000> - |111>)(|000> - |111>)(|000> - |111>) / 2√2

Nine qubits in three blocks, eight stabilizers:

- six ZZ checks, two inside each block: they find a bit flip, as above;
- two X checks on six qubits each (blocks 1+2, blocks 2+3): they find which *block*
  has a phase flip.

Logical X = ZIIZIIZII, logical Z = XXXIIIIII. The lightest logical operator touches
three qubits, so the distance is 3: this is a [[9,1,3]] code.

**It corrects every single-qubit Pauli error** (27 of them): tested through the
simulator with random stored states
(`test_shor_code_corrects_every_single_qubit_pauli_error`).

**It corrects any single-qubit error at all.** A random rotation of one qubit is a
mixture of I, X, Y and Z on that qubit. Measuring the syndrome picks one of the four
at random, and the decoder then undoes that one
(`test_shor_code_corrects_an_arbitrary_single_qubit_error`). ESTABLISHED; this is why
correcting Pauli errors is enough.

**It is degenerate.** Z on qubit 0, 1 or 2 all give the same syndrome, and that is
fine: they differ by Z0Z1 or Z1Z2, which are stabilizers and do nothing to an encoded
state. The 27 single-qubit errors have only 21 different syndromes
(`test_shor_code_is_degenerate`).

### Worked example: which two-qubit errors defeat it?

There are 36 pairs of qubits and 9 choices of letters for each pair: 324 errors of
weight 2. Counting by hand before running the code:

| Where | Letters | How many | Fail | Why |
|---|---|---|---|---|
| same block | both have a bit-flip part (X or Y) | 36 | 36 | two flips out-vote the third qubit of the block |
| same block | both Z | 9 | 0 | Z·Z in one block is a stabilizer: nothing happened |
| same block | one Z, one X or Y | 36 | 0 | one flip and one block phase: both fixable |
| different blocks | both Z | 27 | 27 | two phase-flipped blocks look like the third one |
| different blocks | one Z, one X or Y | 108 | 54 | two different errors share each syndrome; the table can hold only one |
| different blocks | both have a bit-flip part | 108 | 0 | one flip per block, each fixed |
| total | | 324 | **117** | |

(DERIVED by hand, then confirmed by the enumeration, category by category;
`test_shor_failing_patterns_by_weight`.)

So for small p the logical error rate is 117 · (p/3)² = **13 p²**: quadratic, as a
distance-3 code should be. The exact rate uses the full list of failing patterns,

    P_fail(p) = sum over w of N_w (p/3)^w (1 - p)^(9 - w)
    N = 0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783

where only N_2 was derived by hand; the rest come from listing all 4⁹ = 262,144 Pauli
patterns.

| p | bare qubit | 3-qubit code, depolarizing | Shor code, depolarizing |
|---|---|---|---|
| 0.001 | 1.0e-03 | 2.0e-03 | 1.3e-05 |
| 0.01 | 1.0e-02 | 2.0e-02 | 1.3e-03 |
| 0.05 | 5.0e-02 | 9.5e-02 | 2.8e-02 |
| 0.1 | 1.0e-01 | 1.8e-01 | 9.7e-02 |
| 0.2 | 2.0e-01 | 3.3e-01 | 2.9e-01 |

(DERIVED: exact values from the enumeration.)

**Pseudo-threshold.** The Shor code beats a bare qubit only below **p = 0.1049**
(DERIVED: the root of P_fail(p) = p, found by bisection on the exact formula, not read
off a plot). That number belongs to this code, code-capacity depolarizing noise and
this lookup decoder. It is not a surface-code threshold and should not be compared
with the figures in `docs/noise_models.md`.

A side remark, DERIVED by hand only and not implemented: a decoder that handles bit
flips and phase flips separately would fail on 144 of the weight-2 errors instead of
117, because it cannot use the fact that a Y is one error and not two. That matters
in Phase 8, where the matching decoder works that way.

## What the simulations showed (SIMULATED)

Details, tables and caveats: `logs/experiment_log.md`, entries E4.1 and E4.2.

- **E4.1**, 29 points and 2.6e7 shots, passed the rule fixed before the run: no point
  disagrees with its prediction, and 2 of 29 95% intervals miss (about 1.5 expected).
- Two of its five arms ran **every shot on the statevector simulator**: the 3-qubit
  code under bit flips (150,000 shots per point; this is the plan's "DERIVED, then
  SIMULATED" check of 3p² - 2p³) and the Shor code under depolarizing noise (40,000
  shots per point).
- The other three arms sample error patterns and apply the algebraic failure rule.
  That rule also produced the Shor prediction, so those arms check the sampling, not
  the decoder. The decoder is checked by the simulated arms and by the tests.
- One point (Shor code, p = 0.005) was 3.2 standard errors high. The rules did not
  ask for a rerun; **E4.2** reran it anyway with 60,000,000 shots, decision rule
  written first: 19,169 failures against 19,218.5 expected. Chance.

## Check your understanding

1. On the 3-qubit code, which errors give syndrome (1, 1)? List every Pauli pattern
   of weight 1, and one of weight 2. What does the decoder do in each case, and which
   end in a logical error?
2. Why does the Shor code's decoder not need to tell Z on qubit 0 from Z on qubit 1?
3. The 3-qubit code beats a bare qubit under bit-flip noise but loses under
   depolarizing noise. Using only the counts "errors that fail", explain both.

Answers are at the bottom.

## Common pitfalls

- **Encoding is not copying.** a|000> + b|111> is not (a|0> + b|1>) three times.
- **A wrong correction looks like a success.** After decoding, every check passes
  again. A logical error is silent, exactly as in Phase 1.
- **A logical X is invisible on |+>.** X does nothing to |+>, so "compare with the
  original" would miss it on that input. The tests use random stored states.
- **"Corrects one error" means one error of any kind**, which needs both kinds of
  check. The 3-qubit code corrects one bit flip and zero phase flips.
- **Distance depends on what you count.** 3 against bit flips, 1 as a quantum code.
- **The fair baseline is a bare qubit under the same noise**, not a different noise
  model. The 3-qubit code looks good against bit flips and is worse than nothing
  under depolarizing noise.
- **A pseudo-threshold is not a threshold.** It compares one code with no code. A
  threshold (Phase 9) is about a family of codes getting better as they grow.
- **Code-capacity noise is generous.** The checks here are perfect. With noisy checks
  the Shor code does much worse than these numbers.
- **Qiskit orders bits the other way.** Checked in this phase: X on qubit 0 of two
  qubits is index 1 in Qiskit and index 2 here. (ESTABLISHED;
  `test_qiskit_numbers_bits_from_the_right`)

## Answers

1. Weight 1: X on qubit 1 and Y on qubit 1 (Z parts do not affect these checks).
   Weight 2, for example: X on qubits 0 and 2. The decoder always applies X on qubit 1.
   - X on qubit 1: fixed.
   - Y on qubit 1: the X part is fixed and a Z is left, which is a logical Z. Failure.
   - X on qubits 0 and 2: the decoder completes XXX, a logical X. Failure.
   (Checked against the code.)
2. Because Z0 and Z1 differ by Z0Z1, a stabilizer, which does nothing to an encoded
   state. Applying Z to either qubit undoes either error.
3. Bit-flip noise only produces X errors: none of the 3 single errors fail, so the
   rate starts at order p² (3 failing patterns of weight 2). Depolarizing noise also
   produces Z and Y: 6 of the 9 single errors fail, so the rate starts at order p,
   as 2p, which is above the bare qubit's p.
