import numpy as np

def test_hadamard_twice_is_identity():
    H = np.array([[1,1],
                 [1,-1]])*(1/np.sqrt(2))
    # Made hadamard: 2x2 matrix, entries +-1, all times 1/sqrt(2)
    I = np.eye(2) # NumPy has a function for the 2x2 identity
    result = H @ H # multiply H by H using the @ operator
    # Now, assert the result matches I using np.allclose
    assert np.allclose(result,I)


# ===========================================================================
# Added in Phase 2 by Claude Code. Kshitij's test above is unchanged.
#
# Verification plan (written before src/qec/statevector.py existed)
#   1. The library's gates equal matrices written out by hand here.
#   2. Standard identities (ESTABLISHED): every gate is unitary, the Paulis square
#      to the identity, H swaps X and Z, S^2 = Z, T^2 = S, Y = iXZ.
#   3. The CNOT truth table, and how CNOT moves X and Z errors between qubits.
# ===========================================================================

import pytest

from qec import statevector as sv

SINGLE_QUBIT_GATES = {"H": sv.H, "X": sv.X, "Y": sv.Y, "Z": sv.Z, "S": sv.S, "T": sv.T}


def test_library_hadamard_is_the_same_matrix_as_above():
    H = np.array([[1,1],
                 [1,-1]])*(1/np.sqrt(2))
    assert np.allclose(sv.H, H)
    assert np.allclose(sv.H @ sv.H, np.eye(2))


def test_gates_match_hand_written_matrices():
    assert np.allclose(sv.I2, [[1, 0], [0, 1]])
    assert np.allclose(sv.X, [[0, 1], [1, 0]])
    assert np.allclose(sv.Y, [[0, -1j], [1j, 0]])
    assert np.allclose(sv.Z, [[1, 0], [0, -1]])
    assert np.allclose(sv.S, [[1, 0], [0, 1j]])
    assert np.allclose(sv.T, [[1, 0], [0, (1 + 1j) / np.sqrt(2)]])  # e^(i pi/4)
    assert np.allclose(sv.CNOT, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])


def test_every_gate_is_unitary():
    for name, gate in {**SINGLE_QUBIT_GATES, "CNOT": sv.CNOT}.items():
        identity = np.eye(gate.shape[0])
        assert np.allclose(gate.conj().T @ gate, identity), name


def test_gate_constants_cannot_be_modified_by_accident():
    with pytest.raises(ValueError):
        sv.X[0, 0] = 5


def test_pauli_gates_square_to_identity():
    for gate in (sv.X, sv.Y, sv.Z):
        assert np.allclose(gate @ gate, np.eye(2))


def test_y_equals_i_times_x_times_z():
    assert np.allclose(sv.Y, 1j * sv.X @ sv.Z)


def test_hadamard_swaps_x_and_z():
    assert np.allclose(sv.H @ sv.X @ sv.H, sv.Z)
    assert np.allclose(sv.H @ sv.Z @ sv.H, sv.X)
    assert np.allclose(sv.H @ sv.Y @ sv.H, -sv.Y)


def test_s_and_t_are_roots_of_z():
    assert np.allclose(sv.S @ sv.S, sv.Z)
    assert np.allclose(sv.T @ sv.T, sv.S)
    assert np.allclose(np.linalg.matrix_power(sv.T, 4), sv.Z)
    assert np.allclose(np.linalg.matrix_power(sv.T, 8), np.eye(2))


def test_cnot_truth_table():
    # Basis order |00>, |01>, |10>, |11>; the first qubit is the control.
    expected = {"00": "00", "01": "01", "10": "11", "11": "10"}
    for before, after in expected.items():
        column = sv.CNOT @ sv.basis_state(before)
        assert np.allclose(column, sv.basis_state(after)), before
    assert np.allclose(sv.CNOT @ sv.CNOT, np.eye(4))


def test_cnot_copies_x_forward_and_z_backward():
    # ESTABLISHED: an X on the control spreads to the target, a Z on the target
    # spreads to the control. This is how errors travel through syndrome circuits.
    def conjugate(operator):
        return sv.CNOT @ operator @ sv.CNOT

    assert np.allclose(conjugate(np.kron(sv.X, sv.I2)), np.kron(sv.X, sv.X))
    assert np.allclose(conjugate(np.kron(sv.I2, sv.X)), np.kron(sv.I2, sv.X))
    assert np.allclose(conjugate(np.kron(sv.I2, sv.Z)), np.kron(sv.Z, sv.Z))
    assert np.allclose(conjugate(np.kron(sv.Z, sv.I2)), np.kron(sv.Z, sv.I2))
