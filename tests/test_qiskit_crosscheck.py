"""Phase 4 optional cross-check against Qiskit (skipped if Qiskit is not installed).

Why Qiskit here: PLAN.md allows it in Phase 4 only, as an independent simulator for
the 3-qubit code circuit. It also settles a recollection left UNVERIFIED in Phase 2:
that Qiskit numbers the bits of a state from the right.

Verification plan (written before the implementation existed)
  - X on qubit 0 of two qubits: Qiskit puts the amplitude at index 1, ours at index 2.
  - The full 5-qubit circuit (prepare a state, encode, one X error, copy the two
    parities onto two helper qubits) gives the same state vector in both
    simulators once Qiskit's bit order is reversed.
"""

import numpy as np
import pytest

qiskit = pytest.importorskip("qiskit")
from qiskit import QuantumCircuit  # noqa: E402
from qiskit.quantum_info import Statevector  # noqa: E402

from qec import statevector as sv  # noqa: E402


def to_our_bit_order(amplitudes, n):
    """Qiskit: qubit 0 is the rightmost bit. Ours: qubit 0 is the leftmost bit."""
    return np.asarray(amplitudes).reshape((2,) * n).transpose(*reversed(range(n))).reshape(-1)


def test_qiskit_numbers_bits_from_the_right():
    circuit = QuantumCircuit(2)
    circuit.x(0)
    amplitudes = Statevector.from_instruction(circuit).data
    assert abs(amplitudes[1]) == pytest.approx(1.0)                      # Qiskit: |q1 q0> = |01> is index 1
    ours = sv.apply_gate(sv.zero_state(2), sv.X, 0)
    assert abs(ours[2]) == pytest.approx(1.0)                            # ours:   |q0 q1> = |10> is index 2
    assert np.allclose(to_our_bit_order(amplitudes, 2), ours)


@pytest.mark.parametrize("error_qubit, expected_syndrome", [(None, (0, 0)), (0, (1, 0)), (1, (1, 1)), (2, (0, 1))])
def test_three_qubit_code_circuit_matches_qiskit(error_qubit, expected_syndrome):
    # Qubits 0-2 hold the data, qubits 3 and 4 receive the parities Z0Z1 and Z1Z2.
    ours = sv.zero_state(5)
    theirs = QuantumCircuit(5)

    def both(name, *qubits):
        nonlocal ours
        gate = {"h": sv.H, "t": sv.T, "x": sv.X, "cx": sv.CNOT}[name]
        ours = sv.apply_gate(ours, gate, list(qubits))
        getattr(theirs, name)(*qubits)

    both("h", 0)
    both("t", 0)                      # data qubit is now (|0> + e^(i pi/4)|1>)/sqrt(2)
    both("cx", 0, 1)
    both("cx", 0, 2)                  # encoded
    if error_qubit is not None:
        both("x", error_qubit)        # one bit flip
    both("cx", 0, 3)
    both("cx", 1, 3)                  # helper 3 = parity of qubits 0 and 1
    both("cx", 1, 4)
    both("cx", 2, 4)                  # helper 4 = parity of qubits 1 and 2

    qiskit_state = to_our_bit_order(Statevector.from_instruction(theirs).data, 5)
    assert sv.equal_up_to_global_phase(qiskit_state, ours)
    assert np.allclose(qiskit_state, ours)                               # same gate conventions: no phase difference
    syndrome = (round(sv.probability_of_one(ours, 3)), round(sv.probability_of_one(ours, 4)))
    assert syndrome == expected_syndrome
