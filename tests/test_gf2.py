"""Phase 0 tests: linear algebra over GF(2)  (library: src/qec/gf2.py).

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Hand-computed cases: small matrices reduced on paper (worked through in
   docs/study/phase0.md).
2. Brute-force cross-checks: for small sizes, enumerate *every* binary vector and
   use ordinary NumPy integer arithmetic followed by "% 2". This shares no code
   with the Gaussian elimination in qec.gf2, so agreement is real evidence.
3. Theorems that must hold for any matrix: rank-nullity, rank(A) = rank(A^T),
   RREF is idempotent and preserves the row space.
"""

import itertools

import numpy as np
import pytest

from qec import gf2

# Rank 3 over the real numbers (determinant 2) but rank 2 over GF(2),
# because row0 + row1 = row2 (mod 2).
A_TRIANGLE = np.array([[1, 1, 0],
                       [0, 1, 1],
                       [1, 0, 1]])

# First column is all zero and the pivots are in columns 1 and 3.
A_SKIP = np.array([[0, 1, 1, 0],
                   [0, 1, 1, 1],
                   [0, 0, 0, 1]])

# Parity-check matrix of the Hamming(7,4) code: column j (counting from 1) is j in binary.
H_HAMMING = np.array([[0, 0, 0, 1, 1, 1, 1],
                      [0, 1, 1, 0, 0, 1, 1],
                      [1, 0, 1, 0, 1, 0, 1]])


# ---------------------------------------------------------------------------
# Independent brute-force helpers (plain integer NumPy, then "% 2")
# ---------------------------------------------------------------------------

def all_binary_vectors(n):
    """All 2**n binary vectors of length n, as the rows of an integer array."""
    return np.array(list(itertools.product([0, 1], repeat=n)), dtype=np.int64)


def row_space(a):
    """The set of every vector you can make by adding rows of `a` together (mod 2)."""
    a = np.asarray(a, dtype=np.int64)
    coefficients = all_binary_vectors(a.shape[0])
    return set(map(tuple, ((coefficients @ a) % 2).tolist()))


def brute_force_rank(a):
    """A space of dimension r over GF(2) has exactly 2**r vectors, so count them."""
    size = len(row_space(a))
    assert size & (size - 1) == 0, "row space size must be a power of two"
    return size.bit_length() - 1


def brute_force_kernel(a):
    """The set of every x with a @ x = 0 (mod 2), found by trying all x."""
    a = np.asarray(a, dtype=np.int64)
    xs = all_binary_vectors(a.shape[1])
    is_solution = np.all((xs @ a.T) % 2 == 0, axis=1)
    return set(map(tuple, xs[is_solution].tolist()))


def make_cases():
    """Random, low-rank and all-zero matrices of several shapes (fixed seed)."""
    rng = np.random.default_rng(20261111)
    shapes = [(1, 1), (1, 5), (5, 1), (3, 3), (4, 7), (7, 4), (6, 6), (8, 8), (5, 8), (8, 5)]
    cases = []
    for m, n in shapes:
        for _ in range(6):
            cases.append(rng.integers(0, 2, size=(m, n)))
        r = max(1, min(m, n) // 2)
        low_rank = (rng.integers(0, 2, size=(m, r)) @ rng.integers(0, 2, size=(r, n))) % 2
        cases.append(low_rank)
        cases.append(np.zeros((m, n), dtype=np.int64))
    return cases


CASES = make_cases()


def assert_is_reduced(r, pivots):
    """Check the defining properties of reduced row echelon form."""
    pivots = list(pivots)
    assert pivots == sorted(set(pivots)), "pivot columns must strictly increase"
    for i, col in enumerate(pivots):
        unit = np.zeros(r.shape[0], dtype=np.uint8)
        unit[i] = 1
        assert np.array_equal(r[:, col], unit), "a pivot column must be a unit vector"
        assert not r[i, :col].any(), "entries left of a pivot must be zero"
    assert not r[len(pivots):].any(), "rows below the last pivot row must be zero"


# ---------------------------------------------------------------------------
# as_gf2, add, matmul
# ---------------------------------------------------------------------------

def test_as_gf2_reduces_integers_mod_2():
    out = gf2.as_gf2([[2, 3], [-1, 4]])
    assert out.dtype == np.uint8
    assert np.array_equal(out, [[0, 1], [1, 0]])


def test_as_gf2_accepts_booleans():
    out = gf2.as_gf2(np.array([True, False, True]))
    assert out.dtype == np.uint8
    assert np.array_equal(out, [1, 0, 1])


def test_as_gf2_rejects_floats():
    with pytest.raises(TypeError):
        gf2.as_gf2(np.array([0.5, 1.0]))
    with pytest.raises(TypeError):
        gf2.as_gf2(np.eye(2))  # np.eye is float by default: must be converted on purpose


def test_add_is_xor():
    x = [1, 1, 0, 0]
    y = [1, 0, 1, 0]
    assert np.array_equal(gf2.add(x, y), [0, 1, 1, 0])
    assert np.array_equal(gf2.add(x, x), [0, 0, 0, 0])  # every vector is its own negative


def test_matmul_hand_case():
    # Over the integers the product is [[2, 1], [1, 0]]; mod 2 the 2 becomes 0.
    a = [[1, 1], [0, 1]]
    b = [[1, 1], [1, 0]]
    assert np.array_equal(gf2.matmul(a, b), [[0, 1], [1, 0]])


def test_matmul_matches_numpy_integers_mod_2():
    rng = np.random.default_rng(7)
    for m, k, n in [(1, 1, 1), (3, 4, 5), (6, 2, 6), (8, 8, 8)]:
        a = rng.integers(0, 2, size=(m, k))
        b = rng.integers(0, 2, size=(k, n))
        v = rng.integers(0, 2, size=k)
        assert np.array_equal(gf2.matmul(a, b), (a @ b) % 2)
        assert np.array_equal(gf2.matmul(a, v), (a @ v) % 2)   # matrix times vector
        assert np.array_equal(gf2.matmul(v, b), (v @ b) % 2)   # vector times matrix
        assert gf2.matmul(v, v) == (v @ v) % 2                 # inner product


def test_matmul_long_sums():
    # 301 ones dotted with 301 ones is 301, which is odd.
    ones = np.ones(301, dtype=np.uint8)
    assert gf2.matmul(ones, ones) == 1
    assert gf2.matmul(ones[:300], ones[:300]) == 0


# ---------------------------------------------------------------------------
# rref
# ---------------------------------------------------------------------------

def test_rref_hand_cases():
    r, pivots = gf2.rref(A_TRIANGLE)
    assert np.array_equal(r, [[1, 0, 1], [0, 1, 1], [0, 0, 0]])
    assert list(pivots) == [0, 1]

    r, pivots = gf2.rref(A_SKIP)
    assert np.array_equal(r, [[0, 1, 1, 0], [0, 0, 0, 1], [0, 0, 0, 0]])
    assert list(pivots) == [1, 3]


def test_rref_does_not_modify_its_input():
    a = A_TRIANGLE.copy()
    gf2.rref(a)
    assert np.array_equal(a, A_TRIANGLE)


def test_rref_properties_on_many_matrices():
    for a in CASES:
        r, pivots = gf2.rref(a)
        assert r.shape == a.shape
        assert_is_reduced(r, pivots)
        assert row_space(r) == row_space(a), "row operations must not change the row space"
        r_again, pivots_again = gf2.rref(r)
        assert np.array_equal(r_again, r) and list(pivots_again) == list(pivots)


def test_rref_requires_a_matrix():
    with pytest.raises(ValueError):
        gf2.rref([1, 0, 1])


# ---------------------------------------------------------------------------
# rank
# ---------------------------------------------------------------------------

def test_rank_hand_cases():
    assert gf2.rank(A_TRIANGLE) == 2
    assert np.linalg.matrix_rank(A_TRIANGLE) == 3  # the same matrix over the reals
    assert gf2.rank(A_SKIP) == 2
    assert gf2.rank(H_HAMMING) == 3
    assert gf2.rank(np.zeros((3, 4), dtype=int)) == 0
    assert gf2.rank(np.eye(5, dtype=int)) == 5


def test_rank_matches_brute_force():
    for a in CASES:
        assert gf2.rank(a) == brute_force_rank(a)


def test_rank_of_transpose_is_the_same():
    for a in CASES:
        assert gf2.rank(a) == gf2.rank(a.T)


# ---------------------------------------------------------------------------
# nullspace
# ---------------------------------------------------------------------------

def test_nullspace_hand_cases():
    assert np.array_equal(gf2.nullspace(A_TRIANGLE), [[1, 1, 1]])
    # Free columns 0 and 2 -> one basis vector each (documented convention).
    assert np.array_equal(gf2.nullspace(A_SKIP), [[1, 0, 0, 0], [0, 1, 1, 0]])
    assert gf2.nullspace(np.eye(3, dtype=int)).shape == (0, 3)


def test_nullspace_of_hamming_check_matrix_is_the_hamming_code():
    basis = gf2.nullspace(H_HAMMING)
    assert basis.shape == (4, 7)
    assert not ((H_HAMMING @ basis.T) % 2).any()
    codewords = row_space(basis)
    assert len(codewords) == 16
    # ESTABLISHED: the Hamming(7,4) code has minimum distance 3.
    assert min(sum(c) for c in codewords if any(c)) == 3


def test_nullspace_matches_brute_force():
    for a in CASES:
        basis = gf2.nullspace(a)
        n = a.shape[1]
        assert basis.shape == (n - gf2.rank(a), n), "rank-nullity theorem"
        assert not ((np.asarray(a, dtype=np.int64) @ basis.T) % 2).any()
        # The span of the basis is exactly the set of all solutions of a @ x = 0.
        assert row_space(basis) == brute_force_kernel(a)
        assert brute_force_rank(basis) == basis.shape[0], "basis vectors must be independent"


# ---------------------------------------------------------------------------
# solve
# ---------------------------------------------------------------------------

def test_solve_hand_cases():
    # x0 + x1 = 1, x1 + x2 = 1, x0 + x2 = 0  ->  x0 = x2, x1 = 1 + x2.
    x = gf2.solve(A_TRIANGLE, [1, 1, 0])
    assert np.array_equal(x, [0, 1, 0])  # the free variable x2 is set to 0
    # Adding the first two equations gives x0 + x2 = 0, which contradicts x0 + x2 = 1.
    assert gf2.solve(A_TRIANGLE, [1, 1, 1]) is None
    # Invertible system with a unique solution: x1 = 1, x0 + x1 = 1 -> x0 = 0.
    assert np.array_equal(gf2.solve([[1, 1], [0, 1]], [1, 1]), [0, 1])


def test_solve_zero_matrix():
    zero = np.zeros((2, 3), dtype=int)
    assert np.array_equal(gf2.solve(zero, [0, 0]), [0, 0, 0])
    assert gf2.solve(zero, [0, 1]) is None


def test_solve_matches_brute_force():
    for a in CASES:
        m, n = a.shape
        if m > 6:
            continue
        a_int = np.asarray(a, dtype=np.int64)
        reachable = set(map(tuple, ((all_binary_vectors(n) @ a_int.T) % 2).tolist()))
        for b in all_binary_vectors(m):
            x = gf2.solve(a, b)
            if tuple(b.tolist()) in reachable:
                assert x is not None, "a solution exists but solve() missed it"
                assert x.shape == (n,)
                assert np.array_equal((a_int @ x) % 2, b)
            else:
                assert x is None, "no solution exists but solve() returned one"


def test_solve_checks_shapes():
    with pytest.raises(ValueError):
        gf2.solve(A_TRIANGLE, [1, 0])
    with pytest.raises(ValueError):
        gf2.solve([1, 0, 1], [1])
