"""Phase 6 tests: our own stabilizer (tableau) simulator (library: src/qec/tableau.py).

This part of Phase 6 is optional in PLAN.md. The simulator tracks the stabilizers of
the state (n signed Pauli strings) instead of its 2^n amplitudes.

Verification plan (written before the implementation existed)
-------------------------------------------------------------
1. Hand-computed stabilizers: |00>, |+>, |1>, the Bell state, S|+>; and the
   textbook rules for how H, S and CNOT change X, Y and Z (signs included).
2. Against the statevector simulator, exactly: after a random circuit every
   signed stabilizer reported by the tableau has expectation value +1 on the
   state vector.
3. Measurements, exactly: for every record our statevector simulator says is
   possible, the tableau can be driven along that record, the number of random
   outcomes r it reports gives the same probability 2^-r, and the stabilizers at
   the end have expectation +1 on the collapsed state vector. A record the
   statevector simulator says is impossible must be refused.
4. Against Stim: every signed stabilizer from our tableau has expectation +1 in
   Stim's simulator after the same circuit.
5. Sampling with a fixed seed against the exact record distribution.

Added after the first green run, because scripts/mutation_check.py showed a gap:
a planted bug in the sign rule for products that start with Y passed every test
above. A survey showed that only about 1 random circuit in 300 (with the settings
of item 3) exercises that rule. Three tests now cover it:
6. The sign rule itself against the Pauli products of Phase 2, all 16 pairs.
7. A 9-gate circuit found by search that does exercise the rule, checked against
   the statevector simulator, with a negative control showing that the wrong
   rule fails on it.
8. More and longer random circuits in item 3 (150 circuits instead of 30).
"""

import numpy as np
import pytest
import stim

from qec import clifford, pauli, stats, stim_tools, tableau
from qec import statevector as sv


def signed_expectation_is_plus_one(state, signed_label):
    sign = +1 if signed_label[0] == "+" else -1
    return pauli.pauli_expectation(state, signed_label[1:]) == pytest.approx(sign)


def collapsed_state(circuit, n, record):
    """Statevector after the circuit, forcing the measurements to give `record`."""
    state = sv.zero_state(n)
    outcomes = iter(record)
    for name, targets in circuit:
        if name == "M":
            _, state = sv.project(state, targets[0], next(outcomes))
        else:
            state = sv.apply_gate(state, clifford.GATES[name], targets)
    return state


# ---------------------------------------------------------------------------
# The sign rule used when two rows are multiplied
# ---------------------------------------------------------------------------

def test_phase_rule_matches_pauli_products_for_all_sixteen_pairs():
    power_of_i = {1: 0, 1j: 1, -1: 2, -1j: 3}
    for a in "IXYZ":
        for b in "IXYZ":
            phase, _ = pauli.pauli_multiply(a, b)                 # Phase 2: a * b = phase * (some Pauli)
            x1, z1 = (bits.astype(np.int64) for bits in pauli.label_to_xz(a))   # signed integers: the rule subtracts
            x2, z2 = (bits.astype(np.int64) for bits in pauli.label_to_xz(b))
            exponent = int(tableau._phase_exponent(x1, z1, x2, z2)[0])
            assert exponent % 4 == power_of_i[phase], (a, b)


# A circuit found by search in which a row containing Y is multiplied into another
# row an odd number of times. Most random circuits never do this.
Y_PRODUCT_CIRCUIT = [("CNOT", [1, 0]), ("X", [1]), ("S", [1]), ("CNOT", [0, 1]), ("H", [1]), ("CNOT", [1, 0]),
                     ("S", [1]), ("M", [0]), ("M", [1])]


def follows_every_possible_record(circuit, n):
    """True if the tableau reproduces the statevector simulator on every possible record."""
    distribution = clifford.record_distribution(circuit, n)
    for record, probability in distribution.items():
        try:
            _, t, n_random = tableau.run(circuit, n, forced_record=record)
        except ValueError:
            return False
        if abs(2.0**-n_random - probability) > 1e-9:
            return False
        state = collapsed_state(circuit, n, record)
        if not all(signed_expectation_is_plus_one(state, signed) for signed in t.stabilizers()):
            return False
    return True


def test_circuit_that_multiplies_rows_containing_y():
    assert follows_every_possible_record(Y_PRODUCT_CIRCUIT, 2)


def test_negative_control_wrong_phase_rule_fails_on_that_circuit(monkeypatch):
    def wrong_rule(x1, z1, x2, z2):   # the sign for "Y times something" reversed
        return np.where((x1 == 0) & (z1 == 0), 0,
                        np.where((x1 == 1) & (z1 == 1), x2 - z2,
                                 np.where((x1 == 1) & (z1 == 0), z2 * (2 * x2 - 1), x2 * (1 - 2 * z2))))

    monkeypatch.setattr(tableau, "_phase_exponent", wrong_rule)
    assert not follows_every_possible_record(Y_PRODUCT_CIRCUIT, 2)


# ---------------------------------------------------------------------------
# Hand cases
# ---------------------------------------------------------------------------

def test_initial_state_and_simple_gates_by_hand():
    assert tableau.Tableau(2).stabilizers() == ["+ZI", "+IZ"]          # |00>
    t = tableau.Tableau(1)
    t.apply("H", [0])
    assert t.stabilizers() == ["+X"]                                    # |+>
    t.apply("S", [0])
    assert t.stabilizers() == ["+Y"]                                    # S|+> = (|0> + i|1>)/sqrt(2)
    t = tableau.Tableau(1)
    t.apply("X", [0])
    assert t.stabilizers() == ["-Z"]                                    # |1>


def test_bell_state_stabilizers_by_hand():
    t = tableau.Tableau(2)
    t.apply("H", [0])
    t.apply("CNOT", [0, 1])
    assert sorted(t.stabilizers()) == ["+XX", "+ZZ"]


@pytest.mark.parametrize("gate, before, after", [
    ("H", "+X", "+Z"), ("H", "+Z", "+X"), ("H", "+Y", "-Y"),
    ("S", "+X", "+Y"), ("S", "+Y", "-X"), ("S", "+Z", "+Z"),
    ("X", "+Z", "-Z"), ("X", "+Y", "-Y"), ("Z", "+X", "-X"), ("Y", "+X", "-X"), ("Y", "+Z", "-Z"),
])
def test_single_qubit_gate_rules_by_hand(gate, before, after):
    # Prepare the +1 eigenstate of `before`, apply the gate, read off the stabilizer.
    prepare = {"+Z": [], "+X": ["H"], "+Y": ["H", "S"]}[before]
    t = tableau.Tableau(1)
    for name in prepare + [gate]:
        t.apply(name, [0])
    assert t.stabilizers() == [after]


def test_cnot_rules_by_hand():
    # X on the control spreads to the target; Z on the target spreads to the control.
    t = tableau.Tableau(2)
    t.apply("H", [0])                       # stabilizers +XI, +IZ
    t.apply("CNOT", [0, 1])
    assert sorted(t.stabilizers()) == ["+XX", "+ZZ"]
    t = tableau.Tableau(2)
    t.apply("H", [1])                       # stabilizers +ZI, +IX: neither spreads
    t.apply("CNOT", [0, 1])
    assert sorted(t.stabilizers()) == ["+IX", "+ZI"]


def test_measurement_hand_cases():
    rng = np.random.default_rng(1)
    t = tableau.Tableau(1)
    assert t.measure(0, rng) == (0, False)                 # |0>: certainly 0
    t.apply("X", [0])
    assert t.measure(0, rng) == (1, False)                 # |1>: certainly 1
    t = tableau.Tableau(2)
    t.apply("H", [0])
    t.apply("CNOT", [0, 1])
    first, was_random = t.measure(0, rng)
    assert was_random
    assert t.measure(1, rng) == (first, False)             # the partner is now certain, and equal
    assert t.measure(0, rng) == (first, False)             # repeating gives the same answer
    with pytest.raises(ValueError):
        t.measure(0, rng, forced=1 - first)                # that outcome can no longer happen


# ---------------------------------------------------------------------------
# Against the statevector simulator and Stim, without measurements
# ---------------------------------------------------------------------------

def test_stabilizers_match_the_state_vector_and_stim_on_random_circuits():
    rng = np.random.default_rng(2)
    for i in range(60):
        n = 1 + i % 6
        circuit = clifford.random_clifford_circuit(n, 8 * n, rng, measure_all=False)
        _, t, _ = tableau.run(circuit, n)
        stabilizers = t.stabilizers()
        assert len(stabilizers) == n
        state = clifford.final_state(circuit, n)
        simulator = stim.TableauSimulator()
        simulator.set_num_qubits(n)
        simulator.do(stim_tools.to_stim_circuit(circuit))
        for signed in stabilizers:
            assert signed_expectation_is_plus_one(state, signed), (i, signed)
            theirs = simulator.peek_observable_expectation(stim.PauliString(signed.replace("I", "_")))
            assert theirs == 1, (i, signed)


# ---------------------------------------------------------------------------
# With measurements
# ---------------------------------------------------------------------------

def test_every_possible_record_can_be_followed_with_the_right_probability():
    rng = np.random.default_rng(3)
    for i in range(150):
        n = 2 + i % 4
        circuit = clifford.random_clifford_circuit(n, 12 * n, rng, measure_probability=0.2)
        distribution = clifford.record_distribution(circuit, n)
        records = sorted(distribution)
        chosen = [records[int(k)] for k in rng.choice(len(records), size=min(6, len(records)), replace=False)]
        for record in chosen:
            followed, t, n_random = tableau.run(circuit, n, forced_record=record)
            assert followed == record
            assert 2.0**-n_random == pytest.approx(distribution[record]), (i, record)
            state = collapsed_state(circuit, n, record)
            for signed in t.stabilizers():
                assert signed_expectation_is_plus_one(state, signed), (i, record, signed)


def test_impossible_records_are_refused():
    rng = np.random.default_rng(4)
    refused = 0
    for i in range(30):
        n = 2 + i % 4
        circuit = clifford.random_clifford_circuit(n, 6 * n, rng, measure_probability=0.15)
        distribution = clifford.record_distribution(circuit, n)
        length = len(next(iter(distribution)))
        for _ in range(4):
            candidate = tuple(int(b) for b in rng.integers(0, 2, size=length))
            if candidate in distribution:
                continue
            with pytest.raises(ValueError):
                tableau.run(circuit, n, forced_record=candidate)
            refused += 1
    assert refused > 20                                     # the test really exercised the refusal


def test_sampled_records_follow_the_exact_distribution():
    circuit = [("H", [0]), ("M", [0]), ("CNOT", [0, 1]), ("H", [2]), ("S", [2]), ("CNOT", [2, 1]),
               ("M", [0]), ("M", [1]), ("M", [2])]
    distribution = clifford.record_distribution(circuit, 3)
    rng = np.random.default_rng(5)
    shots = 4000
    counts = {}
    for _ in range(shots):
        record, _, _ = tableau.run(circuit, 3, rng=rng)
        counts[record] = counts.get(record, 0) + 1
    assert set(counts) == set(distribution)
    for record, probability in distribution.items():
        assert stats.binomial_two_sided_p_value(counts[record], shots, probability) >= 0.01 / len(distribution)


def test_run_needs_a_source_of_outcomes():
    with pytest.raises(ValueError):
        tableau.run([("H", [0]), ("M", [0])], 1)            # a random outcome, but no rng and no forced record
