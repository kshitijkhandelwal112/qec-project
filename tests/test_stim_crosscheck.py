"""Phase 5: first cross-checks of this project's own code against Stim.

Stim is an independent, widely used stabilizer simulator. From here on it is the
reference for anything made of Clifford gates and Pauli measurements.

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Pauli algebra: products (with phase), commutation and the binary (x, z) form
   of random Pauli strings, ours against stim.PauliString.
2. States: the same circuit run on our statevector simulator and on Stim's
   tableau simulator gives the same state vector (up to a global phase), for
   Bell and GHZ states and for the encoding circuits of the three codes.
3. Expectation values of stabilizers, logical operators and random Paulis.
4. Syndromes: for every single-qubit Pauli error on every code, Stim's
   measurement of the stabilizers (MPP) equals the syndrome from our algebra.
5. Stim's own list of stabilizers for |0_L> generates the same group as ours.
6. A first sampled result: Stim's bit-flip noise on the 3-qubit code, decoded by
   majority vote, against 3p^2 - 2p^3 (exact binomial test, fixed seed).
"""

import numpy as np
import pytest
import stim

from qec import classical, codes, pauli, stabilizer, stats
from qec import statevector as sv

GATES = {"H": sv.H, "S": sv.S, "X": sv.X, "Y": sv.Y, "Z": sv.Z, "CNOT": sv.CNOT}
INPUTS = {"0": [], "1": ["X"], "+": ["H"], "+i": ["H", "S"]}   # Clifford preparations of the stored qubit


def name_of(gate):
    for name, matrix in GATES.items():
        if gate is matrix:
            return name
    raise ValueError("gate is not one of the named Clifford gates")


def run_both(circuit, n):
    """Run a list of (gate name, targets) on our simulator and on Stim. Returns (our state, stim simulator)."""
    ours = sv.zero_state(n)
    theirs = stim.Circuit()
    for name, targets in circuit:
        targets = [targets] if isinstance(targets, int) else list(targets)
        ours = sv.apply_gate(ours, GATES[name], targets)
        theirs.append(name, targets)
    simulator = stim.TableauSimulator()
    simulator.set_num_qubits(n)
    simulator.do(theirs)
    return ours, simulator


def encoding_circuit(code, prepare):
    circuit = [(name, code.data_qubit) for name in INPUTS[prepare]]
    return circuit + [(name_of(gate), targets) for gate, targets in code.encoding_circuit]


def all_codes():
    return [codes.three_qubit_code(), codes.shor_code(), codes.steane_code()]


def to_stim(label):
    return stim.PauliString(label.replace("I", "_"))


def random_label(n, rng):
    return "".join(rng.choice(list("IXYZ"), size=n))


# ---------------------------------------------------------------------------
# 1. Pauli algebra
# ---------------------------------------------------------------------------

def test_pauli_products_commutation_and_binary_form_match_stim():
    rng = np.random.default_rng(1)
    for _ in range(200):
        n = int(rng.integers(1, 8))
        a, b = random_label(n, rng), random_label(n, rng)
        product = to_stim(a) * to_stim(b)
        phase, label = pauli.pauli_multiply(a, b)
        assert product.sign == phase, (a, b)
        assert str(product)[-n:].replace("_", "I") == label, (a, b)
        assert to_stim(a).commutes(to_stim(b)) == pauli.paulis_commute(a, b), (a, b)
        xs, zs = to_stim(a).to_numpy()
        ours_x, ours_z = pauli.label_to_xz(a)
        assert np.array_equal(xs, ours_x) and np.array_equal(zs, ours_z)
        assert to_stim(a).weight == pauli.weight(a)


# ---------------------------------------------------------------------------
# 2 and 3. States and expectation values
# ---------------------------------------------------------------------------

def test_bell_and_ghz_states_match_stim():
    bell = [("H", 0), ("CNOT", [0, 1])]
    ghz = [("H", 0), ("CNOT", [0, 1]), ("CNOT", [1, 2]), ("S", 2), ("Y", 1)]
    for circuit, n in ((bell, 2), (ghz, 3)):
        ours, simulator = run_both(circuit, n)
        assert sv.equal_up_to_global_phase(simulator.state_vector(endian="big"), ours, atol=1e-5)


def test_stim_uses_the_same_qubit_order_when_asked_for_big_endian():
    ours, simulator = run_both([("X", 0)], 2)
    assert np.allclose(np.abs(simulator.state_vector(endian="big")), np.abs(ours))      # |10> = index 2
    assert abs(simulator.state_vector(endian="little")[1]) == pytest.approx(1.0)         # Stim's default order


def test_encoded_states_match_stim():
    for code in all_codes():
        for prepare in INPUTS:
            ours, simulator = run_both(encoding_circuit(code, prepare), code.n)
            theirs = simulator.state_vector(endian="big")
            assert sv.equal_up_to_global_phase(theirs, ours, atol=1e-5), (code.name, prepare)


def test_expectation_values_match_stim():
    rng = np.random.default_rng(2)
    for code in all_codes():
        for prepare in INPUTS:
            ours, simulator = run_both(encoding_circuit(code, prepare), code.n)
            labels = code.stabilizers + [code.logical_x, code.logical_z]
            labels += [random_label(code.n, rng) for _ in range(20)]
            for label in labels:
                theirs = simulator.peek_observable_expectation(to_stim(label))
                assert theirs in (-1, 0, 1)
                assert pauli.pauli_expectation(ours, label) == pytest.approx(theirs, abs=1e-9), (code.name, prepare, label)
            for label in code.stabilizers:     # every encoded state satisfies every check
                assert simulator.peek_observable_expectation(to_stim(label)) == 1


# ---------------------------------------------------------------------------
# 4 and 5. Syndromes and stabilizer groups
# ---------------------------------------------------------------------------

def mpp_targets(label):
    return "*".join(f"{letter}{qubit}" for qubit, letter in enumerate(label) if letter != "I")


def test_syndromes_match_stim_measurements():
    for code in all_codes():
        encode = stim.Circuit()
        for name, targets in encoding_circuit(code, "0"):
            encode.append(name, [targets] if isinstance(targets, int) else list(targets))
        measure = stim.Circuit("MPP " + " ".join(mpp_targets(s) for s in code.stabilizers))
        for qubit in range(code.n):
            for letter in "XYZ":
                error = "I" * qubit + letter + "I" * (code.n - qubit - 1)
                circuit = encode + stim.Circuit(f"{letter} {qubit}") + measure
                measured = circuit.compile_sampler(seed=1).sample(1)[0]
                assert tuple(int(bit) for bit in measured) == code.syndrome_of(error), (code.name, error)


def test_stim_stabilizers_generate_the_same_group_as_ours():
    for code in all_codes():
        _, simulator = run_both(encoding_circuit(code, "0"), code.n)
        from_stim = [str(s)[-code.n:].replace("_", "I") for s in simulator.canonical_stabilizers()]
        assert len(from_stim) == code.n                 # a state on n qubits has n independent stabilizers
        theirs = stabilizer.check_matrix(from_stim)
        assert stabilizer.all_commute(theirs) and stabilizer.is_independent(theirs)
        for label in code.stabilizers + [code.logical_z]:   # |0_L> is also fixed by the logical Z
            assert stabilizer.in_group(theirs, label), (code.name, label)
        ours = stabilizer.check_matrix(code.stabilizers + [code.logical_z])
        for label in from_stim:
            assert stabilizer.in_group(ours, label), (code.name, label)


# ---------------------------------------------------------------------------
# 6. A first sampled result from Stim
# ---------------------------------------------------------------------------

def test_stim_bit_flip_sampling_on_the_three_qubit_code():
    p, shots = 0.2, 200_000
    circuit = stim.Circuit(f"X_ERROR({p}) 0 1 2\nM 0 1 2")      # |000> with bit-flip noise, then read out
    samples = circuit.compile_sampler(seed=20261111).sample(shots).astype(np.uint8)
    failures = int(classical.majority_vote(samples).sum())      # the stored bit was 0
    assert stats.binomial_two_sided_p_value(failures, shots, 3 * p**2 - 2 * p**3) >= 0.01
    assert stats.binomial_two_sided_p_value(failures, shots, 3 * p**2) < 0.001   # negative control
