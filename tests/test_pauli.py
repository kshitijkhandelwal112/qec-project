"""Phase 2 tests: Pauli strings (library: src/qec/pauli.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
The library works on labels such as "XIZ" using lookup rules. Every rule is
checked against the actual matrices:
  1. Hand-known products: XY = iZ, YZ = iX, ZX = iY, and the reverse order with -i.
  2. All 16 single-qubit products and all 256 pairs of two-qubit labels, plus
     random longer labels: label arithmetic == matrix arithmetic.
  3. Anticommutation: two different non-identity Paulis on one qubit anticommute.
     For strings: commute exactly when they differ (both non-identity) on an
     even number of positions.
  4. Expectation values on states with known answers (the Bell state has
     <XX> = <ZZ> = +1 and <YY> = -1).
"""

import itertools

import numpy as np
import pytest

from qec import pauli
from qec import statevector as sv

LETTERS = "IXYZ"
SINGLE = {"I": sv.I2, "X": sv.X, "Y": sv.Y, "Z": sv.Z}


def random_label(n, rng):
    return "".join(rng.choice(list(LETTERS), size=n))


def random_state(n, rng):
    amplitudes = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
    return amplitudes / np.linalg.norm(amplitudes)


# ---------------------------------------------------------------------------
# Labels to matrices
# ---------------------------------------------------------------------------

def test_pauli_matrix_hand_cases():
    for letter, matrix in SINGLE.items():
        assert np.allclose(pauli.pauli_matrix(letter), matrix)
    assert np.allclose(pauli.pauli_matrix("XZ"), np.kron(sv.X, sv.Z))
    assert np.allclose(pauli.pauli_matrix("IYI"), np.kron(np.kron(sv.I2, sv.Y), sv.I2))


def test_invalid_labels_are_rejected():
    for bad in ("", "A", "xz", "X1"):
        with pytest.raises(ValueError):
            pauli.pauli_matrix(bad)
    with pytest.raises(ValueError):
        pauli.pauli_multiply("XX", "X")      # different lengths
    with pytest.raises(ValueError):
        pauli.paulis_commute("XX", "X")


def test_pauli_matrices_are_hermitian_unitary_and_traceless():
    rng = np.random.default_rng(1)
    for label in ["X", "Y", "Z", "XY", "ZZI"] + [random_label(4, rng) for _ in range(10)]:
        matrix = pauli.pauli_matrix(label)
        identity = np.eye(matrix.shape[0])
        assert np.allclose(matrix, matrix.conj().T)
        assert np.allclose(matrix @ matrix, identity)
        if set(label) != {"I"}:
            assert abs(np.trace(matrix)) < 1e-12


def test_weight():
    assert pauli.weight("IIII") == 0
    assert pauli.weight("XIZY") == 3


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

def test_cyclic_products_hand_cases():
    assert pauli.pauli_multiply("X", "Y") == (1j, "Z")
    assert pauli.pauli_multiply("Y", "Z") == (1j, "X")
    assert pauli.pauli_multiply("Z", "X") == (1j, "Y")
    assert pauli.pauli_multiply("Y", "X") == (-1j, "Z")
    assert pauli.pauli_multiply("Z", "Y") == (-1j, "X")
    assert pauli.pauli_multiply("X", "Z") == (-1j, "Y")
    assert pauli.pauli_multiply("X", "X") == (1, "I")
    assert pauli.pauli_multiply("I", "Z") == (1, "Z")


def test_all_single_qubit_products_match_the_matrices():
    for a, b in itertools.product(LETTERS, repeat=2):
        phase, c = pauli.pauli_multiply(a, b)
        assert phase in (1, -1, 1j, -1j)
        assert np.allclose(SINGLE[a] @ SINGLE[b], phase * SINGLE[c]), (a, b)


def test_multi_qubit_products_match_the_matrices():
    # Hand case: (X.X)(Z.Z) = (XZ).(XZ) = (-iY).(-iY) = -(Y.Y)
    assert pauli.pauli_multiply("XX", "ZZ") == (-1, "YY")
    rng = np.random.default_rng(2)
    for n in (1, 2, 3, 4):
        for _ in range(25):
            a, b = random_label(n, rng), random_label(n, rng)
            phase, c = pauli.pauli_multiply(a, b)
            product = pauli.pauli_matrix(a) @ pauli.pauli_matrix(b)
            assert np.allclose(product, phase * pauli.pauli_matrix(c)), (a, b)


# ---------------------------------------------------------------------------
# Commutation
# ---------------------------------------------------------------------------

def test_different_single_qubit_paulis_anticommute():
    for a, b in itertools.permutations("XYZ", 2):
        A, B = SINGLE[a], SINGLE[b]
        assert np.allclose(A @ B, -B @ A)              # the matrices anticommute
        assert pauli.paulis_commute(a, b) is False     # and the label rule agrees
    for a in LETTERS:
        assert pauli.paulis_commute(a, a) is True
        assert pauli.paulis_commute(a, "I") is True


def test_commutation_hand_cases():
    assert pauli.paulis_commute("XX", "ZZ") is True    # two anticommuting positions cancel
    assert pauli.paulis_commute("XI", "ZI") is False
    assert pauli.paulis_commute("XZ", "ZX") is True
    assert pauli.paulis_commute("XYZ", "ZYX") is True
    assert pauli.paulis_commute("XII", "YZZ") is False


def test_commutation_rule_matches_matrices_for_all_two_qubit_pairs():
    labels = ["".join(pair) for pair in itertools.product(LETTERS, repeat=2)]
    for a, b in itertools.product(labels, repeat=2):  # 256 pairs
        A, B = pauli.pauli_matrix(a), pauli.pauli_matrix(b)
        commute = np.allclose(A @ B, B @ A)
        anticommute = np.allclose(A @ B, -B @ A)
        assert commute != anticommute, "two Pauli strings always either commute or anticommute"
        assert pauli.paulis_commute(a, b) == commute, (a, b)


def test_commutation_rule_matches_matrices_for_random_longer_labels():
    rng = np.random.default_rng(3)
    for _ in range(60):
        a, b = random_label(4, rng), random_label(4, rng)
        A, B = pauli.pauli_matrix(a), pauli.pauli_matrix(b)
        assert pauli.paulis_commute(a, b) == np.allclose(A @ B, B @ A), (a, b)


# ---------------------------------------------------------------------------
# Acting on states
# ---------------------------------------------------------------------------

def test_apply_pauli_matches_the_matrix():
    rng = np.random.default_rng(4)
    for n in (1, 2, 3, 4):
        for _ in range(5):
            label, state = random_label(n, rng), random_state(n, rng)
            assert np.allclose(pauli.apply_pauli(state, label), pauli.pauli_matrix(label) @ state)
    with pytest.raises(ValueError):
        pauli.apply_pauli(sv.zero_state(2), "XXX")  # label length must equal the number of qubits


def test_expectation_hand_cases():
    zero, one = sv.basis_state("0"), sv.basis_state("1")
    plus = np.array([1, 1]) / np.sqrt(2)
    assert pauli.pauli_expectation(zero, "Z") == pytest.approx(1.0)
    assert pauli.pauli_expectation(one, "Z") == pytest.approx(-1.0)
    assert pauli.pauli_expectation(zero, "X") == pytest.approx(0.0)
    assert pauli.pauli_expectation(plus, "X") == pytest.approx(1.0)
    assert pauli.pauli_expectation(plus, "Z") == pytest.approx(0.0)


def test_bell_state_expectations():
    # ESTABLISHED: (|00> + |11>)/sqrt(2) is a +1 eigenstate of XX and ZZ and a -1 eigenstate of YY.
    bell = np.array([1, 0, 0, 1]) / np.sqrt(2)
    assert pauli.pauli_expectation(bell, "XX") == pytest.approx(1.0)
    assert pauli.pauli_expectation(bell, "ZZ") == pytest.approx(1.0)
    assert pauli.pauli_expectation(bell, "YY") == pytest.approx(-1.0)
    for label in ("ZI", "IZ", "XI", "IX", "XZ", "ZX"):
        assert pauli.pauli_expectation(bell, label) == pytest.approx(0.0)


def test_expectation_matches_the_matrix_formula():
    rng = np.random.default_rng(5)
    for _ in range(10):
        label, state = random_label(3, rng), random_state(3, rng)
        expected = np.vdot(state, pauli.pauli_matrix(label) @ state).real
        value = pauli.pauli_expectation(state, label)
        assert isinstance(value, float)
        assert value == pytest.approx(expected, abs=1e-12)
        assert -1 - 1e-12 <= value <= 1 + 1e-12


# ===========================================================================
# Added in Phase 4: binary form of a label, and measuring a Pauli on a state.
#
# Verification plan (written before the implementation existed)
#   - label_to_xz by hand: X -> (1,0), Z -> (0,1), Y -> (1,1).
#   - The binary commutation formula x1.z2 + z1.x2 (mod 2) must agree with the
#     letter rule paulis_commute for every pair of two-qubit labels.
#   - Measuring a Pauli: hand cases on |0>, |+> and the Bell state; outcome
#     frequencies against the Born rule; the collapsed state is an eigenstate;
#     an impossible outcome raises.
# ===========================================================================

def test_label_to_xz_by_hand_and_round_trip():
    x, z = pauli.label_to_xz("IXYZ")
    assert np.array_equal(x, [0, 1, 1, 0])
    assert np.array_equal(z, [0, 0, 1, 1])
    assert x.dtype == np.uint8 and z.dtype == np.uint8
    rng = np.random.default_rng(6)
    for _ in range(10):
        label = random_label(6, rng)
        assert pauli.xz_to_label(*pauli.label_to_xz(label)) == label


def test_binary_commutation_formula_matches_the_letter_rule():
    labels = ["".join(pair) for pair in itertools.product(LETTERS, repeat=2)]
    for a, b in itertools.product(labels, repeat=2):
        xa, za = pauli.label_to_xz(a)
        xb, zb = pauli.label_to_xz(b)
        anticommute = (int(xa @ zb) + int(za @ xb)) % 2 == 1
        assert anticommute == (not pauli.paulis_commute(a, b)), (a, b)


def test_project_pauli_hand_cases():
    zero = sv.basis_state("0")
    plus = np.array([1, 1]) / np.sqrt(2)
    probability, state = pauli.project_pauli(zero, "Z", +1)
    assert probability == pytest.approx(1.0) and np.allclose(state, zero)
    with pytest.raises(ValueError):
        pauli.project_pauli(zero, "Z", -1)             # |0> never gives Z = -1
    probability, state = pauli.project_pauli(zero, "X", -1)
    assert probability == pytest.approx(0.5)
    assert sv.equal_up_to_global_phase(state, np.array([1, -1]) / np.sqrt(2))
    probability, state = pauli.project_pauli(plus, "Z", -1)
    assert probability == pytest.approx(0.5) and sv.equal_up_to_global_phase(state, sv.basis_state("1"))
    with pytest.raises(ValueError):
        pauli.project_pauli(zero, "Z", 0)              # outcomes are +1 or -1


def test_measure_pauli_on_eigenstates_is_certain():
    rng = np.random.default_rng(7)
    bell = np.array([1, 0, 0, 1]) / np.sqrt(2)
    for label, expected in (("ZZ", +1), ("XX", +1), ("YY", -1)):
        for _ in range(20):
            outcome, state = pauli.measure_pauli(bell, label, rng)
            assert outcome == expected
            assert np.allclose(state, bell)


def test_measure_pauli_collapses_onto_an_eigenstate():
    rng = np.random.default_rng(8)
    seen = set()
    for _ in range(40):
        state = random_state(3, rng)
        label = "XZY"
        outcome, collapsed = pauli.measure_pauli(state, label, rng)
        seen.add(outcome)
        assert outcome in (+1, -1)
        assert abs(np.linalg.norm(collapsed) - 1) < 1e-12
        assert pauli.pauli_expectation(collapsed, label) == pytest.approx(outcome)
        again, _ = pauli.measure_pauli(collapsed, label, rng)
        assert again == outcome                         # repeating gives the same answer
    assert seen == {+1, -1}


def test_measure_pauli_frequencies_follow_the_born_rule():
    from qec import stats
    rng = np.random.default_rng(9)
    state = np.array([np.sqrt(0.2), np.sqrt(0.8)])     # <Z> = 0.2 - 0.8, so P(Z = -1) = 0.8
    shots = 20_000
    minus = sum(pauli.measure_pauli(state, "Z", rng)[0] == -1 for _ in range(shots))
    assert stats.binomial_two_sided_p_value(minus, shots, 0.8) >= 0.01
