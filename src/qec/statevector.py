"""A small statevector simulator in NumPy (Phase 2).

A state of n qubits is a 1-D complex array of 2^n amplitudes. Entry number i is
the amplitude of the basis state whose bits spell i in binary.

QUBIT ORDER (used everywhere in this project): qubit 0 is the LEFTMOST bit.
    |q0 q1 q2>  ->  index 4*q0 + 2*q1 + q2          so |10> is index 2.
This matches how kets are written in textbooks and how np.kron combines
matrices: np.kron(A, B) puts A on qubit 0 and B on qubit 1.

A gate on k qubits is a 2^k x 2^k unitary matrix. All functions return new
arrays and never modify their inputs.
"""

import numpy as np

# ---------------------------------------------------------------------------
# Gates
# ---------------------------------------------------------------------------

I2 = np.array([[1, 0], [0, 1]], dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)        # bit flip
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)     # Y = i X Z
Z = np.array([[1, 0], [0, -1]], dtype=complex)       # phase flip
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
S = np.array([[1, 0], [0, 1j]], dtype=complex)                       # S @ S = Z
T = np.array([[1, 0], [0, np.exp(1j * np.pi / 4)]], dtype=complex)   # T @ T = S
# First qubit = control, second = target: flips the target when the control is 1.
CNOT = np.array([[1, 0, 0, 0],
                 [0, 1, 0, 0],
                 [0, 0, 0, 1],
                 [0, 0, 1, 0]], dtype=complex)

for _gate in (I2, X, Y, Z, H, S, T, CNOT):
    _gate.setflags(write=False)  # protect the shared constants from accidental edits


def kron(*operators):
    """Tensor product of several matrices: the first one acts on qubit 0."""
    result = np.array([[1]], dtype=complex)
    for operator in operators:
        result = np.kron(result, operator)
    return result


# ---------------------------------------------------------------------------
# States
# ---------------------------------------------------------------------------

def num_qubits(state):
    """Number of qubits of a state vector (its length must be a power of two)."""
    state = np.asarray(state)
    n = state.size.bit_length() - 1
    if state.ndim != 1 or state.size != 2**n or n < 1:
        raise ValueError(f"a state must be a vector of length 2^n, got shape {state.shape}")
    return n


def basis_state(bits):
    """The state |bits>, e.g. basis_state("10") or basis_state([1, 0])."""
    bits = [int(b) for b in bits]
    if not bits or any(b not in (0, 1) for b in bits):
        raise ValueError(f"basis_state needs a non-empty sequence of 0s and 1s, got {bits}")
    index = int("".join(str(b) for b in bits), 2)
    state = np.zeros(2 ** len(bits), dtype=complex)
    state[index] = 1
    return state


def zero_state(n):
    """The state |00...0> of n qubits."""
    return basis_state([0] * n)


def equal_up_to_global_phase(a, b, atol=1e-9):
    """True if b = e^(i theta) * a for some angle theta (physically the same state)."""
    a, b = np.asarray(a), np.asarray(b)
    overlap = np.vdot(a, b)  # <a|b>
    if abs(overlap) < atol:
        return False
    return bool(np.allclose(a * (overlap / abs(overlap)), b, atol=atol))


# ---------------------------------------------------------------------------
# Applying gates
# ---------------------------------------------------------------------------

def _as_targets(targets, n):
    targets = [targets] if np.isscalar(targets) else list(targets)
    targets = [int(q) for q in targets]
    if len(set(targets)) != len(targets):
        raise ValueError(f"target qubits must be different, got {targets}")
    if any(not 0 <= q < n for q in targets):
        raise ValueError(f"target qubits {targets} are out of range for {n} qubit(s)")
    return targets


def apply_gate(state, gate, targets):
    """Apply a k-qubit gate to the listed qubits of a state.

    `targets` is one qubit index or a list of k indices. The first listed qubit
    plays the role of the gate's first qubit (for CNOT: [control, target]).

    How it works: view the state as an n-dimensional array with one axis of
    length 2 per qubit, multiply the gate into the target axes, and flatten
    again. This never builds a 2^n x 2^n matrix.
    """
    state = np.asarray(state, dtype=complex)
    n = num_qubits(state)
    targets = _as_targets(targets, n)
    k = len(targets)
    gate = np.asarray(gate, dtype=complex)
    if gate.shape != (2**k, 2**k):
        raise ValueError(f"a gate on {k} qubit(s) must have shape {(2**k, 2**k)}, got {gate.shape}")
    gate_tensor = gate.reshape((2,) * (2 * k))   # k output axes, then k input axes
    psi = state.reshape((2,) * n)
    # Sum over the gate's input axes and the state's target axes.
    psi = np.tensordot(gate_tensor, psi, axes=(list(range(k, 2 * k)), targets))
    # tensordot leaves the gate's output axes in front: move them back into place.
    psi = np.moveaxis(psi, list(range(k)), targets)
    return psi.reshape(-1)


def apply_circuit(state, circuit):
    """Apply a list of (gate, targets) pairs in order."""
    for gate, targets in circuit:
        state = apply_gate(state, gate, targets)
    return state


def operator_on(gate, targets, n):
    """The full 2^n x 2^n matrix of a gate acting on `targets` (small n only)."""
    columns = [apply_gate(basis, gate, targets) for basis in np.eye(2**n, dtype=complex)]
    return np.stack(columns, axis=1)


# ---------------------------------------------------------------------------
# Measurement (in the computational basis)
# ---------------------------------------------------------------------------

def probabilities(state):
    """Born rule: the probability of each basis state is |amplitude|^2."""
    return np.abs(np.asarray(state)) ** 2


def probability_of_one(state, qubit):
    """Probability that measuring `qubit` gives 1."""
    n = num_qubits(state)
    (qubit,) = _as_targets(qubit, n)
    per_qubit = probabilities(state).reshape((2,) * n)
    return float(np.take(per_qubit, 1, axis=qubit).sum())


def project(state, qubit, outcome):
    """State after `qubit` was measured and gave `outcome` (0 or 1).

    Returns (probability of that outcome, normalised state). The amplitudes
    that disagree with the outcome are set to zero and the rest are rescaled.
    """
    state = np.asarray(state, dtype=complex)
    n = num_qubits(state)
    (qubit,) = _as_targets(qubit, n)
    if outcome not in (0, 1):
        raise ValueError(f"a measurement outcome is 0 or 1, got {outcome}")
    psi = state.reshape((2,) * n).copy()
    discard = [slice(None)] * n
    discard[qubit] = 1 - outcome
    psi[tuple(discard)] = 0
    probability = float(np.sum(np.abs(psi) ** 2))
    if probability < 1e-15:
        raise ValueError(f"outcome {outcome} on qubit {qubit} has probability zero")
    return probability, psi.reshape(-1) / np.sqrt(probability)


def measure(state, qubit, rng):
    """Measure one qubit: returns (random outcome, collapsed state)."""
    outcome = int(rng.random() < probability_of_one(state, qubit))
    _, collapsed = project(state, qubit, outcome)
    return outcome, collapsed


def sample_bitstrings(state, shots, rng):
    """Measure every qubit of fresh copies of `state`, `shots` times.

    Returns a (shots, n) array of 0/1; column q is the result for qubit q.
    """
    n = num_qubits(state)
    probs = probabilities(state)
    indices = rng.choice(probs.size, size=shots, p=probs / probs.sum())
    shifts = np.arange(n - 1, -1, -1)  # qubit 0 is the most significant bit
    return ((indices[:, None] >> shifts) & 1).astype(np.uint8)
