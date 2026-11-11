"""Phase 5 tests: the check-matrix (binary) form of stabilizer codes (library: src/qec/stabilizer.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Hand-computed check matrices and commutation tables for one and two qubits.
2. The GF(2) commutation rule (symplectic product) against the letter rule of
   Phase 2, for all 256 pairs of two-qubit Paulis and for random longer strings.
   (Phase 2 tested the letter rule against the actual matrices.)
3. Known facts about known codes (ESTABLISHED): the stabilizers of the 3-qubit,
   Shor and Steane codes commute; their ranks give k = 1; the distances are 1, 3
   and 3; the [[4,2,2]] code has k = 2 and distance 2.
4. Logical operators found by the library, checked only through their defining
   properties: they commute with every stabilizer, are not stabilizers, pair up
   as anticommuting (X, Z) pairs, and generate the textbook logical operators.
5. Group membership against a brute-force list of all products of the generators.
"""

import itertools

import numpy as np
import pytest

from qec import gf2, pauli, stabilizer

THREE = ["ZZI", "IZZ"]
SHOR = ["ZZIIIIIII", "IZZIIIIII", "IIIZZIIII", "IIIIZZIII", "IIIIIIZZI", "IIIIIIIZZ",
        "XXXXXXIII", "IIIXXXXXX"]
STEANE = ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"]
FOUR_TWO_TWO = ["XXXX", "ZZZZ"]
FIVE = ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"]   # the five-qubit code: not a CSS code
HAMMING = [[0, 0, 0, 1, 1, 1, 1],
           [0, 1, 1, 0, 0, 1, 1],
           [1, 0, 1, 0, 1, 0, 1]]


def random_label(n, rng):
    return "".join(rng.choice(list("IXYZ"), size=n))


def all_products(labels):
    """Every product of the generators, ignoring phases (brute force over subsets)."""
    n = len(labels[0])
    products = set()
    for mask in itertools.product([0, 1], repeat=len(labels)):
        current = "I" * n
        for use, label in zip(mask, labels):
            if use:
                _, current = pauli.pauli_multiply(current, label)
        products.add(current)
    return products


# ---------------------------------------------------------------------------
# Check matrices
# ---------------------------------------------------------------------------

def test_check_matrix_by_hand():
    # One row per Pauli string: [ x part | z part ].
    assert np.array_equal(stabilizer.check_matrix(["XZ"]), [[1, 0, 0, 1]])
    assert np.array_equal(stabilizer.check_matrix(["YI"]), [[1, 0, 1, 0]])
    bell = stabilizer.check_matrix(["XX", "ZZ"])
    assert np.array_equal(bell, [[1, 1, 0, 0], [0, 0, 1, 1]])
    assert bell.dtype == np.uint8
    assert stabilizer.check_matrix(SHOR).shape == (8, 18)


def test_check_matrix_round_trip():
    rng = np.random.default_rng(1)
    labels = [random_label(5, rng) for _ in range(6)]
    assert stabilizer.labels_of(stabilizer.check_matrix(labels)) == labels


def test_check_matrix_rejects_mixed_lengths():
    with pytest.raises(ValueError):
        stabilizer.check_matrix(["XX", "ZZZ"])


# ---------------------------------------------------------------------------
# Commutation through GF(2)
# ---------------------------------------------------------------------------

def test_commutation_matrix_by_hand():
    # X and Z on the same qubit anticommute (1); everything commutes with itself (0).
    table = stabilizer.commutation_matrix(stabilizer.check_matrix(["X", "Y", "Z"]))
    assert np.array_equal(table, [[0, 1, 1], [1, 0, 1], [1, 1, 0]])
    # XX and ZZ clash on two qubits, which cancels.
    assert not stabilizer.commutation_matrix(stabilizer.check_matrix(["XX", "ZZ"])).any()
    assert np.array_equal(stabilizer.commutation_matrix(stabilizer.check_matrix(["XI", "ZI"])), [[0, 1], [1, 0]])


def test_gf2_commutation_matches_the_letter_rule():
    labels = ["".join(pair) for pair in itertools.product("IXYZ", repeat=2)]
    table = stabilizer.commutation_matrix(stabilizer.check_matrix(labels))
    for i, a in enumerate(labels):
        for j, b in enumerate(labels):   # 256 pairs
            assert bool(table[i, j]) == (not pauli.paulis_commute(a, b)), (a, b)
    rng = np.random.default_rng(2)
    first = [random_label(7, rng) for _ in range(20)]
    second = [random_label(7, rng) for _ in range(15)]
    table = stabilizer.commutation_matrix(stabilizer.check_matrix(first), stabilizer.check_matrix(second))
    assert table.shape == (20, 15)
    for i, a in enumerate(first):
        for j, b in enumerate(second):
            assert bool(table[i, j]) == (not pauli.paulis_commute(a, b)), (a, b)


def test_stabilizers_of_the_known_codes_commute():
    for labels in (THREE, SHOR, STEANE, FOUR_TWO_TWO, FIVE):
        assert stabilizer.all_commute(stabilizer.check_matrix(labels))
    assert not stabilizer.all_commute(stabilizer.check_matrix(["XI", "ZI"]))
    assert not stabilizer.all_commute(stabilizer.check_matrix(SHOR + ["XIIIIIIII"]))


def test_textbook_logical_operators_commute_with_the_stabilizers():
    cases = [(THREE, "XXX", "ZII"), (SHOR, "ZIIZIIZII", "XXXIIIIII"), (STEANE, "XXXXXXX", "ZZZZZZZ")]
    for labels, logical_x, logical_z in cases:
        checks = stabilizer.check_matrix(labels)
        logicals = stabilizer.check_matrix([logical_x, logical_z])
        assert not stabilizer.commutation_matrix(checks, logicals).any()
        assert np.array_equal(stabilizer.commutation_matrix(logicals), [[0, 1], [1, 0]])


# ---------------------------------------------------------------------------
# Independence, number of logical qubits, group membership
# ---------------------------------------------------------------------------

def test_rank_gives_the_number_of_logical_qubits():
    for labels, n, k in [(THREE, 3, 1), (SHOR, 9, 1), (STEANE, 7, 1), (FOUR_TWO_TWO, 4, 2), (FIVE, 5, 1),
                         (["XX", "ZZ"], 2, 0)]:
        checks = stabilizer.check_matrix(labels)
        assert stabilizer.is_independent(checks)
        assert stabilizer.num_logical_qubits(checks) == k
        assert gf2.rank(checks) == n - k
    # ZIZ is the product of the other two: three generators, but only rank 2.
    redundant = stabilizer.check_matrix(["ZZI", "IZZ", "ZIZ"])
    assert not stabilizer.is_independent(redundant)
    assert stabilizer.num_logical_qubits(redundant) == 1


def test_group_membership_hand_cases():
    three = stabilizer.check_matrix(THREE)
    assert stabilizer.in_group(three, "ZIZ")        # ZZI times IZZ
    assert stabilizer.in_group(three, "III")
    assert not stabilizer.in_group(three, "ZII")    # this one is a logical operator
    assert not stabilizer.in_group(three, "XXX")
    shor = stabilizer.check_matrix(SHOR)
    assert stabilizer.in_group(shor, "ZIZIIIIII")
    assert stabilizer.in_group(shor, "XXXIIIXXX")   # product of the two X checks
    assert not stabilizer.in_group(shor, "XXXIIIIII")


def test_group_membership_matches_brute_force():
    rng = np.random.default_rng(3)
    for labels in (THREE, STEANE, FOUR_TWO_TWO):
        checks = stabilizer.check_matrix(labels)
        products = all_products(labels)
        assert len(products) == 2 ** len(labels)
        n = len(labels[0])
        candidates = list(products)[:20] + [random_label(n, rng) for _ in range(40)]
        for label in candidates:
            assert stabilizer.in_group(checks, label) == (label in products), label


# ---------------------------------------------------------------------------
# Normalizer and logical operators
# ---------------------------------------------------------------------------

def test_normalizer_has_the_right_size_and_commutes_with_everything():
    for labels in (THREE, SHOR, STEANE, FOUR_TWO_TWO):
        checks = stabilizer.check_matrix(labels)
        n = checks.shape[1] // 2
        normal = stabilizer.normalizer(checks)
        assert normal.shape == (2 * n - gf2.rank(checks), 2 * n)
        assert gf2.rank(normal) == normal.shape[0]
        assert not stabilizer.commutation_matrix(normal, checks).any()
        for label in labels:   # the stabilizers themselves are inside it
            assert gf2.rank(np.vstack([normal, stabilizer.check_matrix([label])])) == normal.shape[0]


def test_found_logical_operators_have_the_defining_properties():
    cases = [(THREE, ["XXX", "ZII"]), (SHOR, ["ZIIZIIZII", "XXXIIIIII"]), (STEANE, ["XXXXXXX", "ZZZZZZZ"]),
             (FOUR_TWO_TWO, ["XXII", "ZIZI", "XIXI", "ZZII"]), (FIVE, ["XXXXX", "ZZZZZ"])]
    for labels, textbook in cases:
        checks = stabilizer.check_matrix(labels)
        pairs = stabilizer.logical_operators(checks)
        k = stabilizer.num_logical_qubits(checks)
        assert len(pairs) == k
        flat = [label for pair in pairs for label in pair]
        logicals = stabilizer.check_matrix(flat)
        assert not stabilizer.commutation_matrix(logicals, checks).any()      # commute with every stabilizer
        for label in flat:
            assert not stabilizer.in_group(checks, label)                      # but are not stabilizers
        # Pair i anticommutes inside itself and commutes with every other pair.
        expected = np.zeros((2 * k, 2 * k), dtype=np.uint8)
        for i in range(k):
            expected[2 * i, 2 * i + 1] = expected[2 * i + 1, 2 * i] = 1
        assert np.array_equal(stabilizer.commutation_matrix(logicals), expected)
        # Together with the stabilizers they generate the textbook logical operators.
        everything = stabilizer.check_matrix(labels + flat)
        for label in textbook:
            assert stabilizer.in_group(everything, label), label


def test_a_stabilizer_state_has_no_logical_operators():
    bell = stabilizer.check_matrix(["XX", "ZZ"])
    assert stabilizer.logical_operators(bell) == []
    with pytest.raises(ValueError):
        stabilizer.distance(bell)


# ---------------------------------------------------------------------------
# Distance
# ---------------------------------------------------------------------------

def test_distances_of_the_known_codes():
    assert stabilizer.distance(stabilizer.check_matrix(THREE)) == 1          # a single Z is a logical operator
    assert stabilizer.distance(stabilizer.check_matrix(FOUR_TWO_TWO)) == 2
    assert stabilizer.distance(stabilizer.check_matrix(STEANE)) == 3
    assert stabilizer.distance(stabilizer.check_matrix(FIVE)) == 3           # ESTABLISHED: [[5,1,3]]
    assert stabilizer.distance(stabilizer.check_matrix(SHOR)) == 3


# ---------------------------------------------------------------------------
# CSS construction
# ---------------------------------------------------------------------------

def test_hamming_check_matrix_is_orthogonal_to_itself():
    # Every pair of rows overlaps in an even number of positions: H H^T = 0 over GF(2).
    assert not gf2.matmul(HAMMING, np.array(HAMMING).T).any()


def test_css_construction_gives_the_steane_code():
    assert stabilizer.css_stabilizers(HAMMING, HAMMING) == STEANE
    checks = stabilizer.css_check_matrix(HAMMING, HAMMING)
    assert checks.shape == (6, 14)
    assert np.array_equal(checks, stabilizer.check_matrix(STEANE))
    assert stabilizer.all_commute(checks)
    assert all(pauli.weight(label) == 4 for label in STEANE)


def test_css_construction_rejects_checks_that_do_not_commute():
    with pytest.raises(ValueError):
        stabilizer.css_check_matrix([[1, 1, 0]], [[1, 0, 0]])   # XXI and ZII overlap on one qubit
    with pytest.raises(ValueError):
        stabilizer.css_check_matrix([[1, 1, 0]], [[1, 1]])      # different numbers of qubits
