"""Noise channels on qubits (Phase 3).

Every channel here is a "Pauli channel": with some probability nothing happens,
otherwise a Pauli operator is applied. A channel is stored as a plain dictionary
from Pauli label to probability, always in the order I, X, Y, Z:

    bit_flip(0.1)      -> {"I": 0.9, "X": 0.1, "Y": 0.0, "Z": 0.0}
    depolarizing(0.3)  -> {"I": 0.7, "X": 0.1, "Y": 0.1, "Z": 0.1}

CONVENTION for depolarizing(p): p is the probability that SOME error happens,
and X, Y, Z are then equally likely (p/3 each). The state is completely
scrambled at p = 3/4, not at p = 1. This is the convention Stim documents for
DEPOLARIZE1 and DEPOLARIZE2, which later phases rely on.

Two ways to use a channel, shown to be equivalent in the tests:
  exact     apply_channel() on a density matrix (averages over all outcomes)
  sampled   sample_codes() draws one random Pauli per shot and per qubit
"""

import itertools

import numpy as np

from qec import pauli
from qec import statevector as sv

LETTERS = "IXYZ"  # a sampled "code" is an index into this string: 0=I, 1=X, 2=Y, 3=Z


def _check_probability(p):
    if not 0.0 <= p <= 1.0:
        raise ValueError(f"a probability must be between 0 and 1, got {p}")


# ---------------------------------------------------------------------------
# Channel definitions
# ---------------------------------------------------------------------------

def pauli_channel(p_x=0.0, p_y=0.0, p_z=0.0):
    """General single-qubit Pauli channel: apply X, Y or Z with the given probabilities."""
    for p in (p_x, p_y, p_z):
        _check_probability(p)
    total = p_x + p_y + p_z
    if total > 1.0 + 1e-12:
        raise ValueError(f"the error probabilities add up to {total}, which is more than 1")
    return {"I": max(0.0, 1.0 - total), "X": p_x, "Y": p_y, "Z": p_z}


def bit_flip(p):
    """Apply X with probability p."""
    return pauli_channel(p_x=p)


def phase_flip(p):
    """Apply Z with probability p."""
    return pauli_channel(p_z=p)


def depolarizing(p):
    """With probability p apply one of X, Y, Z, chosen uniformly (p/3 each)."""
    _check_probability(p)
    return pauli_channel(p / 3, p / 3, p / 3)


def two_qubit_depolarizing(p):
    """With probability p apply one of the 15 non-identity Pauli pairs (p/15 each).

    The two qubits' errors are correlated: this is NOT two independent
    single-qubit depolarizing channels.
    """
    _check_probability(p)
    labels = ["".join(pair) for pair in itertools.product(LETTERS, repeat=2)]
    return {label: (1.0 - p if label == "II" else p / 15) for label in labels}


def tensor(first, second):
    """Channel that applies `first` and `second` independently on separate qubits."""
    return {a + b: pa * pb for a, pa in first.items() for b, pb in second.items()}


def marginal(channel, qubit):
    """What a multi-qubit channel does to one of its qubits, ignoring the others."""
    result = dict.fromkeys(LETTERS, 0.0)
    for label, probability in channel.items():
        result[label[qubit]] += probability
    return result


def kraus_operators(channel):
    """Kraus operators sqrt(probability) * Pauli, for the entries with non-zero probability."""
    return [np.sqrt(probability) * pauli.pauli_matrix(label)
            for label, probability in channel.items() if probability > 0]


# ---------------------------------------------------------------------------
# Exact action on density matrices
# ---------------------------------------------------------------------------

def density_matrix(state):
    """|state><state| : the density matrix of a pure state."""
    state = np.asarray(state, dtype=complex)
    return np.outer(state, state.conj())


def apply_channel(rho, channel, qubits):
    """Exact result of the channel acting on `qubits` of the density matrix rho:

        rho  ->  sum over Paulis P of  probability(P) * P rho P^dagger

    `qubits` is one index, or a list with one index per letter of the channel's labels.
    """
    rho = np.asarray(rho, dtype=complex)
    n = sv.num_qubits(rho[0])
    result = np.zeros_like(rho)
    for label, probability in channel.items():
        if probability > 0:
            full = sv.operator_on(pauli.pauli_matrix(label), qubits, n)
            result += probability * full @ rho @ full.conj().T
    return result


def bloch_vector(rho):
    """(<X>, <Y>, <Z>) of a single-qubit density matrix."""
    return np.array([np.trace(rho @ matrix).real for matrix in (sv.X, sv.Y, sv.Z)])


# ---------------------------------------------------------------------------
# Sampling
# ---------------------------------------------------------------------------

def sample_codes(channel, shape, rng):
    """Draw random errors from a channel.

    Returns an integer array of the given shape. Each entry is the position of
    the drawn label in the channel's table. For single-qubit channels that
    means 0=I, 1=X, 2=Y, 3=Z, and shape (shots, n) gives independent errors on
    n qubits for each shot.
    """
    probabilities = np.array(list(channel.values()), dtype=float)
    codes = rng.choice(probabilities.size, size=shape, p=probabilities / probabilities.sum())
    return codes.astype(np.uint8)


def has_x(codes):
    """1 where a single-qubit code contains a bit flip (X or Y). These flip a 0/1 measurement."""
    codes = np.asarray(codes)
    return ((codes == 1) | (codes == 2)).astype(np.uint8)


def has_z(codes):
    """1 where a single-qubit code contains a phase flip (Z or Y). These flip a +/- measurement."""
    codes = np.asarray(codes)
    return ((codes == 2) | (codes == 3)).astype(np.uint8)


def codes_to_label(codes):
    """Turn single-qubit codes such as [0, 1, 3] into a Pauli label such as "IXZ"."""
    return "".join(LETTERS[int(code)] for code in codes)
