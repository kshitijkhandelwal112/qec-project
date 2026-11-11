"""Stabilizer codes as binary matrices (Phase 5).

A Pauli string on n qubits is written as 2n bits, [ x part | z part ]:
    X -> x = 1, z = 0        Z -> x = 0, z = 1        Y -> x = 1, z = 1
A list of Pauli strings becomes a "check matrix" with one row per string. The
phase (+1, -1, i, -i) is dropped: it does not matter for the questions below.

With this form, questions about Pauli operators become GF(2) linear algebra
(Phase 0):

  do two strings commute?         x1 . z2 + z1 . x2  is even
  product of two strings          XOR of the two rows
  are the generators independent? the rows have full rank
  is a string in the group?       it is a combination of the rows
  number of stored qubits         k = n - rank

For a CSS code the checks are either all-X or all-Z, so the check matrix splits
into two classical parity-check matrices: [ Hx | 0 ] on top of [ 0 | Hz ].
"""

import itertools

import numpy as np

from qec import gf2, pauli


def check_matrix(labels):
    """Check matrix of a list of Pauli labels: shape (number of labels, 2n)."""
    labels = list(labels)
    if len({len(label) for label in labels}) > 1:
        raise ValueError("all Pauli labels must act on the same number of qubits")
    rows = [np.concatenate(pauli.label_to_xz(label)) for label in labels]
    return np.array(rows, dtype=np.uint8)


def labels_of(matrix):
    """Inverse of check_matrix: the Pauli label of every row."""
    matrix = gf2.as_gf2(matrix)
    n = matrix.shape[1] // 2
    return [pauli.xz_to_label(row[:n], row[n:]) for row in matrix]


def _swap_halves(matrix):
    """[ x | z ] -> [ z | x ]."""
    n = matrix.shape[1] // 2
    return np.concatenate([matrix[:, n:], matrix[:, :n]], axis=1)


def commutation_matrix(a, b=None):
    """Entry (i, j) is 1 if row i of `a` anticommutes with row j of `b`, else 0.

    This is the "symplectic product" x_a . z_b + z_a . x_b over GF(2). With one
    argument, the rows of `a` are compared with each other.
    """
    a = gf2.as_gf2(a)
    b = a if b is None else gf2.as_gf2(b)
    return gf2.matmul(a, _swap_halves(b).T)


def all_commute(matrix):
    """True if every row commutes with every other row."""
    return not commutation_matrix(matrix).any()


def is_independent(matrix):
    """True if no row is a product of the others."""
    matrix = gf2.as_gf2(matrix)
    return gf2.rank(matrix) == matrix.shape[0]


def num_logical_qubits(matrix):
    """k = n - rank: how many qubits a code with these stabilizers stores."""
    matrix = gf2.as_gf2(matrix)
    return matrix.shape[1] // 2 - gf2.rank(matrix)


def in_group(matrix, label):
    """True if the Pauli `label` is a product of rows of the check matrix (ignoring phase)."""
    matrix = gf2.as_gf2(matrix)
    extended = np.vstack([matrix, check_matrix([label])])
    return gf2.rank(extended) == gf2.rank(matrix)


def normalizer(matrix):
    """Basis (as rows) of all Pauli strings that commute with every row of the check matrix.

    It contains the stabilizers themselves and the logical operators.
    """
    return gf2.nullspace(_swap_halves(gf2.as_gf2(matrix)))


def logical_operators(matrix):
    """One (X-like, Z-like) pair of logical operators for each stored qubit.

    Method: take the strings that commute with all stabilizers and sort them
    into pairs. A string with an anticommuting partner forms a logical pair with
    it; every other string is then adjusted so that it commutes with that pair.
    A string with no partner left is a stabilizer and is dropped.

    The pairs are valid but not unique, and not the lightest possible.
    """
    matrix = gf2.as_gf2(matrix)
    n = matrix.shape[1] // 2

    def anticommute(u, v):
        return int(commutation_matrix(u[None, :], v[None, :])[0, 0])

    candidates = [row.copy() for row in normalizer(matrix)]
    pairs = []
    while candidates:
        first = candidates.pop(0)
        partner = next((i for i, other in enumerate(candidates) if anticommute(first, other)), None)
        if partner is None:
            continue
        second = candidates.pop(partner)
        for i, other in enumerate(candidates):
            fix = np.zeros_like(other)
            if anticommute(other, second):
                fix ^= first
            if anticommute(other, first):
                fix ^= second
            candidates[i] = other ^ fix
        if first[:n].sum() < second[:n].sum():   # call the one with more X content "logical X"
            first, second = second, first
        pairs.append((pauli.xz_to_label(first[:n], first[n:]), pauli.xz_to_label(second[:n], second[n:])))
    return pairs


def distance(matrix):
    """Code distance: the weight of the lightest logical operator.

    Brute force over Pauli strings in order of weight: the first one that commutes
    with every stabilizer without being a stabilizer. Small codes only.
    """
    matrix = gf2.as_gf2(matrix)
    n = matrix.shape[1] // 2
    rank = gf2.rank(matrix)
    if n - rank == 0:
        raise ValueError("these stabilizers fix a single state: there are no logical operators")
    for weight in range(1, n + 1):
        for positions in itertools.combinations(range(n), weight):
            for letters in itertools.product("XYZ", repeat=weight):
                label = ["I"] * n
                for position, letter in zip(positions, letters):
                    label[position] = letter
                row = check_matrix(["".join(label)])
                if not commutation_matrix(row, matrix).any() and gf2.rank(np.vstack([matrix, row])) > rank:
                    return weight
    raise AssertionError("unreachable: a code with k > 0 always has a logical operator")


def css_check_matrix(hx, hz):
    """Check matrix [ Hx | 0 ] over [ 0 | Hz ] of a CSS code.

    Rows of hx are X-type checks, rows of hz are Z-type checks. An X check and a
    Z check commute exactly when they overlap on an even number of qubits, so
    the two matrices must satisfy hx @ hz.T = 0 over GF(2).
    """
    hx, hz = gf2.as_gf2(hx), gf2.as_gf2(hz)
    if hx.ndim != 2 or hz.ndim != 2 or hx.shape[1] != hz.shape[1]:
        raise ValueError("hx and hz must be matrices with the same number of columns (qubits)")
    if gf2.matmul(hx, hz.T).any():
        raise ValueError("some X check anticommutes with some Z check: hx @ hz.T is not zero")
    return np.vstack([np.hstack([hx, np.zeros_like(hx)]), np.hstack([np.zeros_like(hz), hz])])


def css_stabilizers(hx, hz):
    """Stabilizer labels of a CSS code: the X-type checks first, then the Z-type checks."""
    return labels_of(css_check_matrix(hx, hz))
