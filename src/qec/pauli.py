"""Pauli strings such as "XIZ" (Phase 2).

A label has one letter per qubit: letter number q acts on qubit q. "XIZ" means
X on qubit 0, nothing on qubit 1, Z on qubit 2.

The point of this module: products and commutation of Pauli operators can be
worked out from the letters alone, without touching 2^n x 2^n matrices. The
tests check every rule against the real matrices.
"""

import numpy as np

from qec import statevector as sv

_MATRICES = {"I": sv.I2, "X": sv.X, "Y": sv.Y, "Z": sv.Z}

# Products of two different non-identity Paulis: XY = iZ, YZ = iX, ZX = iY,
# and the opposite order gives -i. Stored as (power of i, letter): i^1 = i, i^3 = -i.
_PRODUCTS = {
    ("X", "Y"): (1, "Z"), ("Y", "Z"): (1, "X"), ("Z", "X"): (1, "Y"),
    ("Y", "X"): (3, "Z"), ("Z", "Y"): (3, "X"), ("X", "Z"): (3, "Y"),
}
_PHASES = (1, 1j, -1, -1j)  # i^0, i^1, i^2, i^3


def _check(label):
    if not isinstance(label, str) or not label or any(letter not in _MATRICES for letter in label):
        raise ValueError(f"a Pauli label is a non-empty string of I, X, Y, Z; got {label!r}")


def _check_pair(a, b):
    _check(a)
    _check(b)
    if len(a) != len(b):
        raise ValueError(f"labels must have the same length, got {a!r} and {b!r}")


def pauli_matrix(label):
    """The 2^n x 2^n matrix of a Pauli label (small n only)."""
    _check(label)
    return sv.kron(*[_MATRICES[letter] for letter in label])


def weight(label):
    """Number of qubits the Pauli acts on (letters that are not I)."""
    _check(label)
    return sum(letter != "I" for letter in label)


def pauli_multiply(a, b):
    """Product of two Pauli labels: returns (phase, label) with a * b = phase * label.

    The phase is one of 1, -1, 1j, -1j. Each qubit is handled on its own; the
    phases multiply, which means their powers of i add up (mod 4).
    """
    _check_pair(a, b)
    power_of_i = 0
    letters = []
    for x, y in zip(a, b):
        if x == "I":
            letters.append(y)
        elif y == "I":
            letters.append(x)
        elif x == y:
            letters.append("I")          # every Pauli squares to the identity
        else:
            power, letter = _PRODUCTS[(x, y)]
            power_of_i += power
            letters.append(letter)
    return _PHASES[power_of_i % 4], "".join(letters)


def paulis_commute(a, b):
    """True if the two Pauli strings commute, False if they anticommute.

    On one qubit, two different non-identity Paulis anticommute. Swapping the
    order of two strings picks up one factor of -1 for every such position, so
    the strings commute exactly when the number of those positions is even.
    """
    _check_pair(a, b)
    clashes = sum(x != "I" and y != "I" and x != y for x, y in zip(a, b))
    return clashes % 2 == 0


def apply_pauli(state, label):
    """Apply a Pauli string to a state, one qubit at a time."""
    _check(label)
    if len(label) != sv.num_qubits(state):
        raise ValueError(f"label {label!r} does not match a state of {sv.num_qubits(state)} qubit(s)")
    for qubit, letter in enumerate(label):
        if letter != "I":
            state = sv.apply_gate(state, _MATRICES[letter], qubit)
    return np.asarray(state, dtype=complex)


def pauli_expectation(state, label):
    """Expectation value <state| P |state>, a real number between -1 and 1."""
    return float(np.vdot(state, apply_pauli(state, label)).real)


# ---------------------------------------------------------------------------
# Added in Phase 4
# ---------------------------------------------------------------------------

def label_to_xz(label):
    """Binary form of a Pauli label: two 0/1 arrays (x, z), one entry per qubit.

    x marks a bit-flip part and z a phase-flip part: X -> (1, 0), Z -> (0, 1),
    Y -> (1, 1), I -> (0, 0). Two Paulis anticommute exactly when
    x1 . z2 + z1 . x2 is odd. Phase 5 builds on this form.
    """
    _check(label)
    x = np.array([letter in "XY" for letter in label], dtype=np.uint8)
    z = np.array([letter in "ZY" for letter in label], dtype=np.uint8)
    return x, z


def xz_to_label(x, z):
    """Inverse of label_to_xz."""
    return "".join("IXZY"[int(a) + 2 * int(b)] for a, b in zip(x, z))


def project_pauli(state, label, outcome):
    """State after measuring the Pauli `label` and getting `outcome` (+1 or -1).

    A Pauli P has eigenvalues +1 and -1, and (I + outcome * P) / 2 projects onto
    the matching eigenspace. Returns (probability of that outcome, normalised state).
    """
    if outcome not in (+1, -1):
        raise ValueError(f"the outcome of measuring a Pauli is +1 or -1, got {outcome}")
    state = np.asarray(state, dtype=complex)
    projected = (state + outcome * apply_pauli(state, label)) / 2
    probability = float(np.vdot(projected, projected).real)
    if probability < 1e-12:
        raise ValueError(f"outcome {outcome:+d} of {label} has probability zero")
    return probability, projected / np.sqrt(probability)


def measure_pauli(state, label, rng):
    """Measure the Pauli `label`: returns (random outcome +1 or -1, collapsed state).

    P(+1) = (1 + <P>) / 2. If the state is already an eigenstate the outcome is
    certain and the state does not change.
    """
    state = np.asarray(state, dtype=complex)
    flipped = apply_pauli(state, label)
    p_plus = (1 + float(np.vdot(state, flipped).real)) / 2
    if p_plus > 1 - 1e-12:
        outcome = +1
    elif p_plus < 1e-12:
        outcome = -1
    else:
        outcome = +1 if rng.random() < p_plus else -1
    projected = (state + outcome * flipped) / 2
    return outcome, projected / np.linalg.norm(projected)
