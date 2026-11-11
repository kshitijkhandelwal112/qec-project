"""Linear algebra over GF(2), the field with two elements {0, 1}.

In GF(2), addition is XOR (1 + 1 = 0) and multiplication is AND. Every vector is
its own negative, so "subtract a row" and "add a row" are the same operation.

Conventions used by every function here:
  * Inputs may be lists or NumPy arrays of integers or booleans. Integers are
    reduced mod 2 (so 2 -> 0, 3 -> 1, -1 -> 1). Floats are rejected.
  * Outputs are NumPy arrays of dtype uint8 containing only 0 and 1.
  * Inputs are never modified.

Matrices are stored densely (one byte per entry). That is slow for huge matrices
but easy to read, and the matrices in this project are small.
"""

import numpy as np


def as_gf2(a):
    """Return `a` as a new uint8 array of 0s and 1s (integers reduced mod 2)."""
    arr = np.asarray(a)
    if arr.dtype == np.bool_:
        return arr.astype(np.uint8)
    if not np.issubdtype(arr.dtype, np.integer):
        raise TypeError(
            f"GF(2) arrays must have an integer or boolean dtype, got {arr.dtype}. "
            "Convert on purpose, e.g. np.eye(3, dtype=int)."
        )
    return (arr % 2).astype(np.uint8)


def add(a, b):
    """Element-wise sum over GF(2), which is XOR."""
    return as_gf2(a) ^ as_gf2(b)


def matmul(a, b):
    """Matrix product over GF(2). Follows the shape rules of NumPy's `@`.

    Works for matrix @ matrix, matrix @ vector, vector @ matrix, and
    vector @ vector (the inner product, returned as a single 0 or 1).
    """
    # Multiply as ordinary 64-bit integers, then reduce: (a @ b) mod 2.
    product = as_gf2(a).astype(np.int64) @ as_gf2(b).astype(np.int64)
    return (product % 2).astype(np.uint8)


def rref(a):
    """Reduced row echelon form of a matrix over GF(2).

    Returns (r, pivots): `r` is the reduced matrix and `pivots` is the list of
    pivot column indices, in increasing order. Row i of `r` has its leading 1 in
    column pivots[i]; that column is zero everywhere else; rows after the last
    pivot row are all zero. len(pivots) is the rank.
    """
    r = as_gf2(a)
    if r.ndim != 2:
        raise ValueError(f"rref needs a 2-D matrix, got an array with {r.ndim} dimension(s)")
    n_rows, n_cols = r.shape
    pivots = []
    row = 0  # the row where the next pivot will be placed
    for col in range(n_cols):
        if row == n_rows:
            break
        candidates = np.nonzero(r[row:, col])[0]
        if candidates.size == 0:
            continue  # no 1 available in this column: it is a "free" column
        pivot_row = row + int(candidates[0])
        if pivot_row != row:
            r[[row, pivot_row]] = r[[pivot_row, row]]  # swap the two rows
        # Clear every other 1 in this column, above and below, by adding the pivot row.
        others = np.nonzero(r[:, col])[0]
        others = others[others != row]
        r[others] ^= r[row]
        pivots.append(col)
        row += 1
    return r, pivots


def rank(a):
    """Rank of a matrix over GF(2): the number of linearly independent rows."""
    return len(rref(a)[1])


def nullspace(a):
    """Basis of the null space {x : a @ x = 0 over GF(2)}, as the ROWS of the result.

    The result has shape (n_cols - rank, n_cols). There is one basis vector per
    free (non-pivot) column, in increasing column order: that free variable is
    set to 1, the other free variables to 0, and the pivot variables are then
    forced by the equations.
    """
    r, pivots = rref(a)
    n_cols = r.shape[1]
    free_columns = [c for c in range(n_cols) if c not in pivots]
    basis = np.zeros((len(free_columns), n_cols), dtype=np.uint8)
    for i, free in enumerate(free_columns):
        basis[i, free] = 1
        # Row j of r says: x[pivots[j]] + (sum of r[j, f] * x[f] over free f) = 0,
        # so with only this free variable switched on, x[pivots[j]] = r[j, free].
        basis[i, pivots] = r[: len(pivots), free]
    return basis


def solve(a, b):
    """One solution x of a @ x = b over GF(2), or None if there is no solution.

    `a` is a matrix with shape (m, n) and `b` a vector of length m. If there are
    many solutions, the one with every free variable set to 0 is returned; all
    the others are this x plus a combination of the rows of nullspace(a).
    """
    a = as_gf2(a)
    b = as_gf2(b)
    if a.ndim != 2 or b.ndim != 1 or b.shape[0] != a.shape[0]:
        raise ValueError(
            f"solve needs a matrix of shape (m, n) and a vector of length m, "
            f"got shapes {a.shape} and {b.shape}"
        )
    n_cols = a.shape[1]
    augmented = np.concatenate([a, b[:, None]], axis=1)  # the matrix [a | b]
    r, pivots = rref(augmented)
    if n_cols in pivots:
        return None  # a row reads 0 = 1: the equations contradict each other
    x = np.zeros(n_cols, dtype=np.uint8)
    x[pivots] = r[: len(pivots), n_cols]
    return x
