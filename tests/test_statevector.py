"""Phase 2 tests: statevector simulator (library: src/qec/statevector.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Hand-computed states: H|0>, the Bell state, GHZ, single basis-state flips.
2. Qubit-order convention: qubit 0 is the LEFTMOST character of |q0 q1 ...>, so
   |10> is index 2. Tests pin this down for states, gates and samples.
3. Independent implementation: apply_gate uses tensor contraction; the tests
   rebuild the full 2^n x 2^n matrix straight from the definition (loops over
   bits) and compare on random states, gates and target qubits.
4. Norm preservation and reversibility under long random circuits.
5. Measurement: exact Born-rule probabilities by hand, collapse, repeatability,
   and sampled frequencies checked with the exact binomial test from Phase 1
   (a count disagrees if its p-value is below 0.01 / number of counts tested).
"""

import numpy as np
import pytest

from qec import statevector as sv
from qec import stats

SQRT2 = np.sqrt(2)
GATE_SET = [(sv.H, 1), (sv.X, 1), (sv.Y, 1), (sv.Z, 1), (sv.S, 1), (sv.T, 1), (sv.CNOT, 2)]


def random_state(n, rng):
    amplitudes = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
    return amplitudes / np.linalg.norm(amplitudes)


def random_unitary(dim, rng):
    """QR decomposition of a random complex matrix gives a unitary Q."""
    q, _ = np.linalg.qr(rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim)))
    return q


def full_matrix_from_definition(gate, targets, n):
    """<row| U |col> = gate[row bits on targets, col bits on targets] when all the
    other bits of row and col agree, and 0 otherwise. Slow and obvious on purpose."""
    def bits(index):
        return [(index >> (n - 1 - q)) & 1 for q in range(n)]

    def gate_index(all_bits):
        return int("".join(str(all_bits[q]) for q in targets), 2)

    full = np.zeros((2**n, 2**n), dtype=complex)
    for row in range(2**n):
        for col in range(2**n):
            row_bits, col_bits = bits(row), bits(col)
            if all(row_bits[q] == col_bits[q] for q in range(n) if q not in targets):
                full[row, col] = gate[gate_index(row_bits), gate_index(col_bits)]
    return full


# ---------------------------------------------------------------------------
# States and the qubit-order convention
# ---------------------------------------------------------------------------

def test_zero_state_and_basis_states():
    assert np.allclose(sv.zero_state(1), [1, 0])
    assert np.allclose(sv.zero_state(3), [1, 0, 0, 0, 0, 0, 0, 0])
    assert np.allclose(sv.basis_state("10"), [0, 0, 1, 0])  # qubit 0 is the left character
    assert np.allclose(sv.basis_state([0, 1, 1]), np.eye(8)[3])
    assert sv.zero_state(4).dtype == complex
    with pytest.raises(ValueError):
        sv.basis_state("012")


def test_num_qubits():
    assert sv.num_qubits(sv.zero_state(1)) == 1
    assert sv.num_qubits(sv.zero_state(5)) == 5
    with pytest.raises(ValueError):
        sv.num_qubits(np.ones(3))        # length is not a power of two
    with pytest.raises(ValueError):
        sv.num_qubits(np.ones((2, 2)))   # not a vector


def test_kron_puts_the_first_operator_on_qubit_0():
    assert np.allclose(sv.kron(sv.X, sv.I2) @ sv.basis_state("00"), sv.basis_state("10"))
    assert np.allclose(sv.kron(sv.I2, sv.X) @ sv.basis_state("00"), sv.basis_state("01"))
    assert sv.kron(sv.X, sv.Y, sv.Z).shape == (8, 8)
    assert np.allclose(sv.kron(sv.X), sv.X)


# ---------------------------------------------------------------------------
# Applying gates: hand-computed cases
# ---------------------------------------------------------------------------

def test_single_qubit_hand_cases():
    plus = np.array([1, 1]) / SQRT2
    minus = np.array([1, -1]) / SQRT2
    assert np.allclose(sv.apply_gate(sv.zero_state(1), sv.H, 0), plus)
    assert np.allclose(sv.apply_gate(sv.zero_state(1), sv.X, 0), [0, 1])
    assert np.allclose(sv.apply_gate(plus, sv.Z, 0), minus)
    assert np.allclose(sv.apply_gate(plus, sv.S, 0), np.array([1, 1j]) / SQRT2)
    assert np.allclose(sv.apply_gate(sv.basis_state("1"), sv.Y, 0), [-1j, 0])


def test_apply_gate_acts_on_the_requested_qubit():
    for qubit, expected in enumerate(["100", "010", "001"]):
        flipped = sv.apply_gate(sv.zero_state(3), sv.X, qubit)
        assert np.allclose(flipped, sv.basis_state(expected))


def test_bell_state():
    state = sv.zero_state(2)
    state = sv.apply_gate(state, sv.H, 0)
    assert np.allclose(state, np.array([1, 0, 1, 0]) / SQRT2)       # (|00> + |10>) / sqrt(2)
    state = sv.apply_gate(state, sv.CNOT, [0, 1])
    assert np.allclose(state, np.array([1, 0, 0, 1]) / SQRT2)       # (|00> + |11>) / sqrt(2)


def test_cnot_control_and_target_order():
    # targets = [control, target]
    assert np.allclose(sv.apply_gate(sv.basis_state("10"), sv.CNOT, [0, 1]), sv.basis_state("11"))
    assert np.allclose(sv.apply_gate(sv.basis_state("01"), sv.CNOT, [0, 1]), sv.basis_state("01"))
    assert np.allclose(sv.apply_gate(sv.basis_state("01"), sv.CNOT, [1, 0]), sv.basis_state("11"))
    assert np.allclose(sv.apply_gate(sv.basis_state("10"), sv.CNOT, [1, 0]), sv.basis_state("10"))
    # Non-neighbouring qubits: control 2, target 0.
    assert np.allclose(sv.apply_gate(sv.basis_state("001"), sv.CNOT, [2, 0]), sv.basis_state("101"))


def test_ghz_state_with_apply_circuit():
    circuit = [(sv.H, 0), (sv.CNOT, [0, 1]), (sv.CNOT, [1, 2])]
    state = sv.apply_circuit(sv.zero_state(3), circuit)
    expected = np.zeros(8)
    expected[0] = expected[7] = 1 / SQRT2
    assert np.allclose(state, expected)


# ---------------------------------------------------------------------------
# Applying gates: against an independent full-matrix construction
# ---------------------------------------------------------------------------

def test_apply_gate_matches_the_matrix_built_from_the_definition():
    rng = np.random.default_rng(20261111)
    cases = [(1, [0]), (2, [0]), (2, [1]), (2, [0, 1]), (2, [1, 0]), (3, [1]), (3, [0, 2]),
             (3, [2, 0]), (3, [1, 2]), (4, [3, 1]), (4, [0, 3]), (4, [2, 0, 3]), (3, [0, 1, 2])]
    for n, targets in cases:
        gate = random_unitary(2 ** len(targets), rng)
        state = random_state(n, rng)
        expected = full_matrix_from_definition(gate, targets, n) @ state
        assert np.allclose(sv.apply_gate(state, gate, targets), expected, atol=1e-12), (n, targets)


def test_operator_on_matches_kron_and_the_definition():
    assert np.allclose(sv.operator_on(sv.X, 1, 3), sv.kron(sv.I2, sv.X, sv.I2))
    assert np.allclose(sv.operator_on(sv.CNOT, [0, 1], 3), sv.kron(sv.CNOT, sv.I2))
    assert np.allclose(sv.operator_on(sv.CNOT, [1, 2], 3), sv.kron(sv.I2, sv.CNOT))
    rng = np.random.default_rng(5)
    gate = random_unitary(4, rng)
    assert np.allclose(sv.operator_on(gate, [2, 0], 3), full_matrix_from_definition(gate, [2, 0], 3))


def test_apply_gate_does_not_modify_its_input():
    state = sv.zero_state(2)
    sv.apply_gate(state, sv.H, 0)
    assert np.allclose(state, [1, 0, 0, 0])


def test_apply_gate_validates_arguments():
    state = sv.zero_state(2)
    with pytest.raises(ValueError):
        sv.apply_gate(state, sv.X, 2)             # no such qubit
    with pytest.raises(ValueError):
        sv.apply_gate(state, sv.CNOT, [0, 0])     # the same qubit twice
    with pytest.raises(ValueError):
        sv.apply_gate(state, sv.CNOT, 0)          # a two-qubit gate needs two targets
    with pytest.raises(ValueError):
        sv.apply_gate(np.ones(3), sv.X, 0)        # not a valid state length


# ---------------------------------------------------------------------------
# Norm preservation and reversibility
# ---------------------------------------------------------------------------

def random_circuit(n, length, rng):
    circuit = []
    for _ in range(length):
        gate, size = GATE_SET[rng.integers(len(GATE_SET))]
        targets = rng.choice(n, size=size, replace=False).tolist()
        circuit.append((gate, targets))
    return circuit


def test_norm_is_preserved_by_long_random_circuits():
    rng = np.random.default_rng(11)
    for n in (1, 2, 3, 5):
        if n == 1:
            circuit = [(gate, [0]) for gate, size in GATE_SET if size == 1] * 30
        else:
            circuit = random_circuit(n, 300, rng)
        state = sv.apply_circuit(random_state(n, rng), circuit)
        assert abs(np.linalg.norm(state) - 1) < 1e-12


def test_a_circuit_followed_by_its_inverse_returns_the_original_state():
    rng = np.random.default_rng(12)
    circuit = random_circuit(4, 200, rng)
    inverse = [(gate.conj().T, targets) for gate, targets in reversed(circuit)]
    start = random_state(4, rng)
    end = sv.apply_circuit(sv.apply_circuit(start, circuit), inverse)
    assert np.allclose(end, start, atol=1e-10)


def test_equal_up_to_global_phase():
    rng = np.random.default_rng(13)
    state = random_state(3, rng)
    assert sv.equal_up_to_global_phase(state, np.exp(0.7j) * state)
    assert sv.equal_up_to_global_phase(state, -state)
    assert not sv.equal_up_to_global_phase(sv.basis_state("0"), sv.basis_state("1"))
    plus = np.array([1, 1]) / SQRT2
    minus = np.array([1, -1]) / SQRT2
    assert not sv.equal_up_to_global_phase(plus, minus)  # a RELATIVE phase is physical


# ---------------------------------------------------------------------------
# Measurement
# ---------------------------------------------------------------------------

def test_probabilities_follow_the_born_rule():
    state = np.array([np.sqrt(0.2), 1j * np.sqrt(0.8)])
    assert np.allclose(sv.probabilities(state), [0.2, 0.8])
    assert sv.probability_of_one(state, 0) == pytest.approx(0.8)
    rng = np.random.default_rng(14)
    assert sv.probabilities(random_state(4, rng)).sum() == pytest.approx(1.0)


def test_probability_of_one_looks_at_the_right_qubit():
    state = sv.basis_state("01")
    assert sv.probability_of_one(state, 0) == pytest.approx(0.0)
    assert sv.probability_of_one(state, 1) == pytest.approx(1.0)
    bell = np.array([1, 0, 0, 1]) / SQRT2
    assert sv.probability_of_one(bell, 0) == pytest.approx(0.5)
    assert sv.probability_of_one(bell, 1) == pytest.approx(0.5)


def test_project_collapses_the_bell_state():
    bell = np.array([1, 0, 0, 1]) / SQRT2
    probability, state = sv.project(bell, 0, 1)
    assert probability == pytest.approx(0.5)
    assert np.allclose(state, sv.basis_state("11"))
    probability, state = sv.project(bell, 1, 0)
    assert probability == pytest.approx(0.5)
    assert np.allclose(state, sv.basis_state("00"))


def test_project_onto_an_impossible_outcome_raises():
    with pytest.raises(ValueError):
        sv.project(sv.basis_state("0"), 0, 1)


def test_measure_collapses_and_repeating_gives_the_same_answer():
    rng = np.random.default_rng(15)
    bell = np.array([1, 0, 0, 1]) / SQRT2
    seen = set()
    for _ in range(40):
        outcome, state = sv.measure(bell, 0, rng)
        seen.add(outcome)
        assert abs(np.linalg.norm(state) - 1) < 1e-12
        assert sv.probability_of_one(state, 1) == pytest.approx(outcome)  # the partner qubit agrees
        again, state_again = sv.measure(state, 0, rng)
        assert again == outcome and np.allclose(state_again, state)
    assert seen == {0, 1}


def test_measure_frequencies_match_the_born_rule():
    rng = np.random.default_rng(16)
    state = np.array([np.sqrt(0.2), np.sqrt(0.8)])
    shots = 20_000
    ones = sum(sv.measure(state, 0, rng)[0] for _ in range(shots))
    assert stats.binomial_two_sided_p_value(ones, shots, 0.8) >= 0.01


def test_sample_bitstrings_shape_order_and_correlations():
    rng = np.random.default_rng(17)
    samples = sv.sample_bitstrings(sv.basis_state("011"), 50, rng)
    assert samples.shape == (50, 3)
    assert (samples == [0, 1, 1]).all()                 # column q is qubit q
    bell = np.array([1, 0, 0, 1]) / SQRT2
    samples = sv.sample_bitstrings(bell, 2000, rng)
    assert (samples[:, 0] == samples[:, 1]).all()       # perfectly correlated
    assert 0 < samples[:, 0].sum() < 2000               # but individually random


def test_sample_frequencies_match_the_born_rule():
    rng = np.random.default_rng(18)
    state = sv.apply_circuit(sv.zero_state(3), [(sv.H, 0), (sv.T, 0), (sv.H, 0), (sv.CNOT, [0, 1]),
                                                (sv.H, 2), (sv.S, 2), (sv.H, 2), (sv.CNOT, [2, 1])])
    expected = sv.probabilities(state)
    shots = 200_000
    samples = sv.sample_bitstrings(state, shots, rng)
    indices = samples @ np.array([4, 2, 1])
    counts = np.bincount(indices, minlength=8)
    for outcome in range(8):
        p_value = stats.binomial_two_sided_p_value(int(counts[outcome]), shots, float(expected[outcome]))
        assert p_value >= 0.01 / 8, (outcome, counts[outcome], expected[outcome] * shots)
