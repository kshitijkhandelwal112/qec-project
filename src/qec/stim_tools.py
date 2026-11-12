"""Bridges between this project's objects and Stim (Phase 6).

Stim is the reference stabilizer simulator. This module turns our circuits and
codes into Stim circuits and turns Stim's samples back into "did this shot
fail?", using our own lookup decoder.

How a logical error is detected with Stim (memory_circuit):
  Store half of an entangled pair in the code; the other half is a bare
  "reference" qubit that never sees noise. For that state
      X_ref * (logical X) = +1    and    Z_ref * (logical Z) = +1.
  A logical X error flips the second, a logical Z error flips the first, and a
  logical Y flips both. So measuring the two products at the end shows any kind
  of logical error in a single shot. The syndrome is measured before them, the
  lookup decoder picks a correction, and instead of applying the correction we
  account for the sign changes it would cause.
"""

import numpy as np
import stim

from qec import statevector as sv

_STIM_NAME = {"H": "H", "S": "S", "X": "X", "Y": "Y", "Z": "Z", "CNOT": "CX", "M": "M"}
_GATE_NAMES = [("H", sv.H), ("S", sv.S), ("X", sv.X), ("Y", sv.Y), ("Z", sv.Z), ("CNOT", sv.CNOT)]


def gate_name(gate):
    """Name of one of the project's Clifford gate matrices."""
    for name, matrix in _GATE_NAMES:
        if gate is matrix:
            return name
    raise ValueError("not one of the named Clifford gates (H, S, X, Y, Z, CNOT)")


def to_stim_circuit(circuit):
    """Stim circuit for a list of (name or gate matrix, targets)."""
    result = stim.Circuit()
    for name, targets in circuit:
        if not isinstance(name, str):
            name = gate_name(name)
        targets = [targets] if np.isscalar(targets) else list(targets)
        result.append(_STIM_NAME[name], targets)
    return result


def _product(label):
    """Pauli label -> Stim's notation for a product measurement, e.g. "XIZ" -> "X0*Z2"."""
    return "*".join(f"{letter}{qubit}" for qubit, letter in enumerate(label) if letter != "I")


def memory_circuit(code, noise=None, error=None):
    """Stim circuit that stores half of an entangled pair in `code` and checks it.

    Qubits 0 .. n-1 are the code; qubit n is the reference.
      noise  (name, p), e.g. ("DEPOLARIZE1", 0.01) or ("X_ERROR", 0.01): Stim's
             noise channel applied once to every code qubit (code-capacity noise).
      error  a Pauli label applied to the code qubits instead of noise (for tests).
    Measurements, in order: every stabilizer, then X_ref * logical X, then
    Z_ref * logical Z. All measurements are noiseless.
    """
    if noise is not None and error is not None:
        raise ValueError("give either noise or one fixed error, not both")
    reference = code.n
    circuit = stim.Circuit()
    circuit.append("H", [reference])
    circuit.append("CX", [reference, code.data_qubit])
    circuit += to_stim_circuit(code.encoding_circuit)
    if noise is not None:
        name, p = noise
        circuit.append(name, list(range(code.n)), p)
    if error is not None:
        for qubit, letter in enumerate(error):
            if letter != "I":
                circuit.append(letter, [qubit])
    products = [_product(label) for label in code.stabilizers]
    products.append(_product(code.logical_x) + f"*X{reference}")
    products.append(_product(code.logical_z) + f"*Z{reference}")
    circuit += stim.Circuit("MPP " + " ".join(products))
    return circuit


def failed_shots(code, records):
    """Which shots of memory_circuit end in a logical error after decoding.

    `records` has one row per shot: the syndrome bits, then the two logical
    checks. The decoder's correction for the syndrome would flip a logical check
    exactly when it anticommutes with that logical operator.
    """
    records = np.asarray(records, dtype=np.uint8)
    n_checks = len(code.stabilizers)
    index = code.syndrome_index(records[:, :n_checks])
    flips_x_check, flips_z_check = code.table_logical_flips()
    x_check = records[:, n_checks] ^ flips_x_check[index]
    z_check = records[:, n_checks + 1] ^ flips_z_check[index]
    return (x_check | z_check).astype(bool)


def sample_logical_failures(code, stim_noise, p, shots, seed, batch_size=1_000_000):
    """Monte Carlo with Stim as the sampler: number of shots that end in a logical error."""
    sampler = memory_circuit(code, noise=(stim_noise, p)).compile_sampler(seed=seed)
    failures = 0
    remaining = shots
    while remaining > 0:
        batch = min(batch_size, remaining)
        failures += int(failed_shots(code, sampler.sample(batch)).sum())
        remaining -= batch
    return failures
