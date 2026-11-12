"""Phase 6 tests: random Clifford circuits on the NumPy simulator against Stim
(library: src/qec/clifford.py, src/qec/stim_tools.py).

A circuit is a list of (name, targets) with names H, S, X, Y, Z, CNOT and M
(measure one qubit, appending one bit to the "record").

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Hand-computed record distributions: |+> measured twice, a Bell pair, X then M.
2. ESTABLISHED property of Clifford circuits: the possible records are all
   equally likely, with probability 1 / (a power of two).
3. Exact comparison with Stim: for measurement-free random circuits the state
   vectors agree up to a global phase.
4. Stim's sampled records against our exact distribution:
     - Stim never produces a record that our simulator says is impossible;
     - when the number of possible records is small, Stim produces all of them;
     - the frequency of one record, chosen before sampling, passes the exact
       binomial test (threshold 0.01 / number of circuits).
5. Our own shot-by-shot sampler against our exact distribution.
"""

import numpy as np
import pytest

from qec import clifford, stats, stim_tools
from qec import statevector as sv


def make_circuits(count, seed, measure_probability):
    rng = np.random.default_rng(seed)
    circuits = []
    for i in range(count):
        n = 2 + i % 4                      # 2, 3, 4, 5 qubits
        circuits.append((n, clifford.random_clifford_circuit(n, 6 * n, rng, measure_probability)))
    return circuits


# ---------------------------------------------------------------------------
# The circuit generator
# ---------------------------------------------------------------------------

def test_random_circuit_is_well_formed_and_reproducible():
    first = clifford.random_clifford_circuit(4, 30, np.random.default_rng(1), measure_probability=0.2)
    second = clifford.random_clifford_circuit(4, 30, np.random.default_rng(1), measure_probability=0.2)
    assert first == second
    assert len(first) == 30 + 4                              # 30 operations, then every qubit is measured
    assert first[-4:] == [("M", [0]), ("M", [1]), ("M", [2]), ("M", [3])]
    names = {name for name, _ in first}
    assert names <= {"H", "S", "X", "Y", "Z", "CNOT", "M"}
    assert "M" in {name for name, _ in first[:-4]}           # some measurements in the middle
    for name, targets in first:
        assert all(0 <= q < 4 for q in targets)
        assert len(targets) == (2 if name == "CNOT" else 1)
        assert len(set(targets)) == len(targets)
    no_measurement = clifford.random_clifford_circuit(3, 20, np.random.default_rng(2), measure_all=False)
    assert len(no_measurement) == 20 and all(name != "M" for name, _ in no_measurement)


# ---------------------------------------------------------------------------
# Exact record distributions
# ---------------------------------------------------------------------------

def test_record_distribution_hand_cases():
    # X then measure: certainly 1.
    assert clifford.record_distribution([("X", [0]), ("M", [0])], 1) == {(1,): pytest.approx(1.0)}
    # |+> measured twice: random the first time, and then the same again.
    twice = clifford.record_distribution([("H", [0]), ("M", [0]), ("M", [0])], 1)
    assert twice == {(0, 0): pytest.approx(0.5), (1, 1): pytest.approx(0.5)}
    # A Bell pair: the two bits agree.
    bell = clifford.record_distribution([("H", [0]), ("CNOT", [0, 1]), ("M", [0]), ("M", [1])], 2)
    assert bell == {(0, 0): pytest.approx(0.5), (1, 1): pytest.approx(0.5)}
    # Measure, then use the measured qubit as a control: three perfectly correlated bits.
    chained = clifford.record_distribution([("H", [0]), ("M", [0]), ("CNOT", [0, 1]), ("M", [0]), ("M", [1])], 2)
    assert chained == {(0, 0, 0): pytest.approx(0.5), (1, 1, 1): pytest.approx(0.5)}


def test_records_of_clifford_circuits_are_equally_likely():
    for n, circuit in make_circuits(24, seed=3, measure_probability=0.15):
        distribution = clifford.record_distribution(circuit, n)
        probabilities = np.array(list(distribution.values()))
        assert probabilities.sum() == pytest.approx(1.0)
        size = len(distribution)
        assert size & (size - 1) == 0, "the number of possible records must be a power of two"
        assert np.allclose(probabilities, 1 / size)
        assert all(len(record) == sum(name == "M" for name, _ in circuit) for record in distribution)


# ---------------------------------------------------------------------------
# Against Stim: exact
# ---------------------------------------------------------------------------

def test_stim_circuit_translation():
    circuit = [("H", [0]), ("CNOT", [0, 1]), ("S", [1]), ("M", [0]), ("Y", [1]), ("M", [1])]
    text = str(stim_tools.to_stim_circuit(circuit))
    assert text.split("\n") == ["H 0", "CX 0 1", "S 1", "M 0", "Y 1", "M 1"]


def test_state_vectors_match_stim_on_random_circuits():
    import stim
    rng = np.random.default_rng(4)
    for i in range(40):
        n = 1 + i % 6                       # 1 to 6 qubits
        circuit = clifford.random_clifford_circuit(n, 8 * n, rng, measure_all=False)
        ours = clifford.final_state(circuit, n)
        simulator = stim.TableauSimulator()
        simulator.set_num_qubits(n)
        simulator.do(stim_tools.to_stim_circuit(circuit))
        assert sv.equal_up_to_global_phase(simulator.state_vector(endian="big"), ours, atol=1e-5), (i, circuit)


def test_final_state_refuses_circuits_with_measurements():
    with pytest.raises(ValueError):
        clifford.final_state([("H", [0]), ("M", [0])], 1)


# ---------------------------------------------------------------------------
# Against Stim: sampled records
# ---------------------------------------------------------------------------

def test_stim_records_agree_with_our_exact_distribution():
    circuits = make_circuits(24, seed=5, measure_probability=0.15)
    chooser = np.random.default_rng(6)
    shots = 20_000
    threshold = 0.01 / len(circuits)
    for index, (n, circuit) in enumerate(circuits):
        distribution = clifford.record_distribution(circuit, n)
        records = sorted(distribution)
        chosen = records[int(chooser.integers(len(records)))]        # picked before sampling
        samples = stim_tools.to_stim_circuit(circuit).compile_sampler(seed=1000 + index).sample(shots)
        observed = {}
        for row in samples.astype(int).tolist():
            observed[tuple(row)] = observed.get(tuple(row), 0) + 1
        assert set(observed) <= set(distribution), (index, "Stim produced a record we call impossible")
        if len(distribution) <= 64:
            assert set(observed) == set(distribution), (index, "Stim never produced a possible record")
        p_value = stats.binomial_two_sided_p_value(observed.get(chosen, 0), shots, min(1.0, distribution[chosen]))
        assert p_value >= threshold, (index, chosen, observed.get(chosen, 0), distribution[chosen] * shots)


def test_our_shot_by_shot_sampler_agrees_with_our_distribution():
    rng = np.random.default_rng(7)
    circuit = [("H", [0]), ("M", [0]), ("CNOT", [0, 1]), ("H", [2]), ("S", [2]), ("CNOT", [2, 1]),
               ("M", [0]), ("M", [1]), ("M", [2])]
    distribution = clifford.record_distribution(circuit, 3)
    shots = 4000
    counts = {}
    for _ in range(shots):
        record = clifford.sample_record(circuit, 3, rng)
        counts[record] = counts.get(record, 0) + 1
    assert set(counts) == set(distribution)
    for record, probability in distribution.items():
        assert stats.binomial_two_sided_p_value(counts[record], shots, probability) >= 0.01 / len(distribution)
