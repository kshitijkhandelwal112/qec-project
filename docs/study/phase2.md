# Phase 2 study note: qubits, gates and measurement in NumPy

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below
was worked by hand or printed by the code in this repo on 2026-11-11.

Code: `src/qec/statevector.py`, `src/qec/pauli.py`.
Tests: `tests/test_gates.py` (your Hadamard test plus new ones), `tests/test_statevector.py`,
`tests/test_pauli.py`.

## Prerequisites

- Complex numbers: i² = -1, the size |a + bi|² = a² + b², the conjugate.
- Vectors, matrix times vector, `np.kron`.
- Your own H·H = I test.

## The idea in plain language

**A qubit state is a vector of two complex numbers** (amplitudes), one for 0 and one
for 1. |0> = (1, 0) and |1> = (0, 1). The squared sizes of the amplitudes are the
probabilities of measuring 0 or 1, so they must add up to 1. (ESTABLISHED)

**n qubits need 2^n amplitudes**, one per bit string. Two qubits: amplitudes for 00,
01, 10, 11 in that order.

**A gate is a matrix that keeps the total probability at 1** (a unitary matrix:
U†U = I). Applying a gate is matrix times vector.

| Gate | What it does | Fact tested |
|---|---|---|
| X | flips 0 and 1 | X² = I |
| Z | flips the sign of the 1 amplitude | Z² = I |
| Y | both at once | Y = iXZ |
| H | turns 0 into an equal mix of 0 and 1 | H² = I, HXH = Z |
| S | multiplies the 1 amplitude by i | S² = Z |
| T | multiplies the 1 amplitude by e^(iπ/4) | T² = S |
| CNOT | flips the target qubit when the control is 1 | CNOT² = I |

**Tensor product.** To act on one qubit out of several, combine the gate with
identities: X on qubit 0 of two qubits is `np.kron(X, I)`. The code avoids building
these big matrices (see `apply_gate`), but the tests build them to check it.

**Measurement** is random. Outcome probabilities come from the squared amplitudes
(the Born rule). Afterwards the state *collapses*: amplitudes that disagree with the
outcome are deleted and the rest are rescaled. (ESTABLISHED)

**Pauli strings.** X, Y, Z and I on several qubits, written as text: "XIZ" is X on
qubit 0 and Z on qubit 2. Errors and parity checks in quantum codes are all Pauli
strings, so two rules matter (both tested against the real matrices):

- *Product:* multiply letter by letter using XY = iZ, YZ = iX, ZX = iY (reverse order
  gives -i), and multiply the phases.
- *Commutation:* two different non-identity letters on the same qubit anticommute.
  Two strings commute exactly when that happens on an even number of qubits.

## Qubit order used in this project

Qubit 0 is the **leftmost** bit: |q0 q1 q2> has index 4·q0 + 2·q1 + q2, so |10> is
index 2. This matches textbook kets and `np.kron(A, B)` (A on qubit 0). For CNOT the
targets are `[control, target]`.

## Worked example: making a Bell state

Start with |00> = (1, 0, 0, 0).

**Step 1, H on qubit 0.** H turns |0> into (|0> + |1>)/√2 and leaves qubit 1 alone:

    (|00> + |10>) / √2  =  (1, 0, 1, 0) / √2

**Step 2, CNOT with control 0 and target 1.** It swaps the amplitudes of |10> and |11>:

    (|00> + |11>) / √2  =  (1, 0, 0, 1) / √2

(DERIVED by hand; `test_bell_state` checks both steps.)

**Measure.** P(00) = P(11) = 1/2 and P(01) = P(10) = 0. Each qubit alone looks like a
coin flip, yet the two always agree. If qubit 0 gives 1, the state collapses to |11>
and qubit 1 is then certain to give 1 (`test_project_collapses_the_bell_state`,
`test_measure_collapses_and_repeating_gives_the_same_answer`).

**Pauli view.** For this state <ZZ> = +1, <XX> = +1 and <YY> = -1, while <ZI> = 0
(`test_bell_state_expectations`). "ZZ = +1" says the two bits agree without saying
what they are. Checks of this kind are what a quantum code measures (Phase 5).

**Commutation check by counting.** XX and ZZ differ on 2 qubits, so they commute. XI
and ZI differ on 1 qubit, so they anticommute. Product: (XX)(ZZ) = (XZ)(XZ) =
(-iY)(-iY) = -YY. (`test_commutation_hand_cases`, `test_multi_qubit_products_match_the_matrices`)

## How it was checked

- Hand-computed states and identities, as above.
- `apply_gate` works by tensor contraction. The tests rebuild the full matrix from
  the definition with plain loops and compare on random states, gates and qubit choices.
- Random circuits of 300 gates keep the norm at 1 to within 1e-12, and a circuit
  followed by its inverse returns the starting state.
- Sampled measurement counts are compared with the Born rule using the exact binomial
  test from Phase 1 (fixed seeds).
- All 16 single-qubit and all 256 two-qubit Pauli pairs are compared with matrices.
- `python scripts/mutation_check.py` plants six deliberate bugs, one at a time, in a
  temporary copy; the tests caught all six. That is a spot check, not a proof.

## Check your understanding

1. Start in |00>. Apply X to qubit 1, then H to qubit 0. Write the four amplitudes.
2. Do "XZZ" and "ZZX" commute? What is their product, including the phase?
3. Let a = (|0> + i|1>)/√2. What are its measurement probabilities? Is
   b = (|0> - i|1>)/√2 the same physical state as a? Is i·a?

Answers are at the bottom.

## Common pitfalls

- **Qubit order.** Ours: qubit 0 is the leftmost bit. UNVERIFIED recollection, to be
  checked in the optional Phase 4 cross-check: Qiskit numbers bits from the right.
- **Order of operations.** "Apply A, then B" is the matrix product B·A, read right to left.
- **CNOT direction.** `[control, target]`; swapping them is a different gate.
- **Global phase vs relative phase.** Multiplying the whole state by e^(iθ) changes
  nothing measurable. Changing the phase of one amplitude relative to another does.
  Compare states with `equal_up_to_global_phase`, not `np.allclose`, when a global
  phase may differ.
- **Measurement destroys the state.** `measure` returns the collapsed state. To get
  statistics you must prepare the state again for every shot (`sample_bitstrings`
  does that for you).
- **Floats again.** 1/√2 is 0.7071067811865475..., so compare with `np.allclose`.
- **Memory doubles per qubit.** 20 qubits need 16.8 MB, 30 qubits need 17.2 GB
  (2^n amplitudes of 16 bytes). (DERIVED) This simulator is for small systems only.
- **T is different from the rest.** H, S, CNOT and the Paulis are "Clifford" gates;
  T is not. ESTABLISHED (Gottesman-Knill theorem): circuits of Clifford gates can be
  simulated efficiently, which is what Stim does from Phase 5 on. T is here for
  completeness.
- **The gate constants are read-only.** `sv.X[0, 0] = 5` raises an error on purpose.

## Answers

1. X on qubit 1 gives |01> = (0, 1, 0, 0). H on qubit 0 gives (|01> + |11>)/√2 =
   (0, 1, 0, 1)/√2. (Checked against the code.)
2. They differ on qubit 0 (X vs Z) and qubit 2 (Z vs X): two positions, so they
   commute. Product letter by letter: XZ = -iY, ZZ = I, ZX = iY, phases (-i)(i) = 1.
   Result: +YIY. (Checked against the code.)
3. P(0) = P(1) = 1/2. b is a different state: <a|b> = (1 + (-i)(-i))/2 = 0, so they
   are orthogonal, and they are told apart by <Y> = +1 for a and -1 for b. i·a is the
   same physical state as a (global phase). (Checked against the code.)
