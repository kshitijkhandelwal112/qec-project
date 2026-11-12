"""Phase 7 tests: the rotated surface code and Stim's memory circuits (library: src/qec/surface.py).

Verification plan (written before the implementation existed, and before any
surface-code circuit had been generated in this project)
----------------------------------------------------------------------------
A. Counts, derived by hand for odd distance d and r rounds.
   Data qubits sit on a d x d grid: d^2 of them. Checks: one per inner square,
   (d-1)^2, plus (d-1)/2 two-qubit checks on each of the four sides, 2(d-1):
       (d-1)^2 + 2(d-1) = (d-1)(d+1) = d^2 - 1   checks, half X-type, half Z-type.
   One measure qubit per check, so 2 d^2 - 1 qubits. Stored qubits: d^2 - (d^2 - 1) = 1.
   Measurements: every check once per round, then every data qubit: r (d^2 - 1) + d^2.
   Detectors (a detector is a set of measurements whose parity is known in advance):
       round 1          only the checks of the starting basis, (d^2 - 1)/2
                        (the other checks give a random first result)
       rounds 2 .. r    every check against its previous result, d^2 - 1 each
       final data read  the checks of the starting basis once more, (d^2 - 1)/2
       total            r (d^2 - 1)
       d   data  measure  qubits  measurements (r = d)  detectors (r = d)
       3     9      8       17            33                  24
       5    25     24       49           145                 120
       7    49     48       97           385                 336
B. Our own layout (rotated_layout) is a valid code: checks commute, are independent,
   store one qubit, and the lightest logical operator has weight d (all Pauli
   strings for d = 3; X-only and Z-only strings for d = 3 and 5, which is enough
   for a CSS code).
C. Stim's circuit measures exactly our checks. Conventions (coordinates, which
   type sits on which side, which row is the observable) were RECALLED, not
   derived, so these tests are the check of that recollection:
     C1 the CNOTs of the circuit, read as checks, equal our layout;
     C2 after one noiseless round, the measured bit of every check equals the
        value of our check operator on the simulated state.
D. Without noise there are no detection events and no observable flips.
E. One error put in by hand fires exactly the detectors our layout predicts:
   data errors (X, Y, Z) at the start of a round, a wrong measurement result,
   a wrong reset.
F. Detection probabilities. For three of Stim's four noise arguments, used one
   at a time, hand formulas (below); they must equal an exact enumeration of
   all single errors, and that enumeration must equal Stim's own error analysis.
     odd(q, n) = (1 - (1 - 2q)^n) / 2   chance that an odd number of n events happen
     check of weight w, time slice t = 0 .. r (memory in the Z basis):
                              t = 0            0 < t < r     t = r
       data depolarizing p    odd(2p/3, w)     odd(2p/3, w)  0
       measurement flip p     p                odd(p, 2)     odd(p, w + 1)
       reset flip p           odd(p, w + 1)    odd(p, 2)     p
G. Sampled detection counts agree with the exact probabilities (plus a negative control).
"""

import itertools

import numpy as np
import pytest
import stim

from qec import pauli, stabilizer, stats, surface

DISTANCES = (3, 5, 7)
HAND_COUNTS = {  # distance: (data, measure, qubits, measurements for r = d, detectors for r = d)
    3: (9, 8, 17, 33, 24),
    5: (25, 24, 49, 145, 120),
    7: (49, 48, 97, 385, 336),
}


def odd(q, n):
    return (1 - (1 - 2 * q) ** n) / 2


# ---------------------------------------------------------------- A. counts

@pytest.mark.parametrize("d", DISTANCES)
def test_expected_counts_are_the_hand_derived_numbers(d):
    data, measure, qubits, measurements, detectors = HAND_COUNTS[d]
    counts = surface.expected_counts(d, rounds=d)
    assert counts["data_qubits"] == data
    assert counts["measure_qubits"] == measure
    assert counts["qubits"] == qubits
    assert counts["measurements"] == measurements
    assert counts["detectors"] == detectors
    assert counts["observables"] == 1
    assert counts["detectors_per_slice"] == [measure // 2] + [measure] * (d - 1) + [measure // 2]


@pytest.mark.parametrize("basis", ["z", "x"])
@pytest.mark.parametrize("rounds", [1, 2, 3, "d"])
@pytest.mark.parametrize("d", DISTANCES)
def test_stim_circuit_has_the_derived_counts(d, rounds, basis):
    rounds = d if rounds == "d" else rounds
    measured = surface.circuit_counts(surface.memory_circuit(d, rounds, basis=basis))
    expected = surface.expected_counts(d, rounds)
    for key, value in expected.items():
        assert measured[key] == value, key


@pytest.mark.parametrize("d", DISTANCES)
def test_stim_circuit_matches_the_hand_table_directly(d):
    data, measure, qubits, measurements, detectors = HAND_COUNTS[d]
    circuit = surface.memory_circuit(d, rounds=d)
    assert circuit.num_measurements == measurements
    assert circuit.num_detectors == detectors
    assert circuit.num_observables == 1
    used = set()
    for instruction in circuit.flattened():
        if instruction.name in ("R", "H", "CX", "M", "MR"):
            used.update(target.value for target in instruction.targets_copy())
    assert len(used) == qubits


@pytest.mark.parametrize("d", DISTANCES)
def test_stim_numbers_qubits_on_a_grid_with_gaps(d):
    # HYPOTHESIS recalled from memory: index = x + (2d + 1) * (y // 2), so the
    # largest index is 2d^2 + 3d - 2 and stim's num_qubits is larger than 2d^2 - 1.
    circuit = surface.memory_circuit(d, rounds=2)
    coordinates = surface.qubit_coordinates(circuit)
    assert all(index == x + (2 * d + 1) * (y // 2) for index, (x, y) in coordinates.items())
    assert surface.circuit_counts(circuit)["stim_num_qubits"] == circuit.num_qubits == 2 * d * d + 3 * d - 1
    assert circuit.num_qubits > surface.expected_counts(d, 2)["qubits"]


def test_noise_does_not_change_the_counts():
    quiet = surface.circuit_counts(surface.memory_circuit(5, 4))
    noisy = surface.circuit_counts(surface.memory_circuit(5, 4, p=0.01))
    assert quiet == noisy


def test_expected_counts_reject_bad_input():
    with pytest.raises(ValueError):
        surface.expected_counts(4, 3)
    with pytest.raises(ValueError):
        surface.expected_counts(1, 3)
    with pytest.raises(ValueError):
        surface.expected_counts(3, 0)


# ---------------------------------------------------------------- B. our layout is a valid code

@pytest.mark.parametrize("d", DISTANCES)
def test_layout_has_the_derived_numbers_of_checks(d):
    layout = surface.rotated_layout(d)
    assert len(layout.data) == len(set(layout.data)) == d * d
    for checks in (layout.x_checks, layout.z_checks):
        weights = sorted(len(support) for support in checks.values())
        assert weights == [2] * (d - 1) + [4] * ((d - 1) ** 2 // 2)
        assert all(set(support) <= set(layout.data) for support in checks.values())
    assert not set(layout.x_checks) & set(layout.z_checks)


def test_layout_d3_by_hand():
    # Drawn on paper: data qubits at odd coordinates, measure qubits at even ones.
    layout = surface.rotated_layout(3)
    assert layout.data == ((1, 1), (3, 1), (5, 1), (1, 3), (3, 3), (5, 3), (1, 5), (3, 5), (5, 5))
    assert {c: set(s) for c, s in layout.x_checks.items()} == {
        (2, 0): {(1, 1), (3, 1)},
        (4, 2): {(3, 1), (5, 1), (3, 3), (5, 3)},
        (2, 4): {(1, 3), (3, 3), (1, 5), (3, 5)},
        (4, 6): {(3, 5), (5, 5)},
    }
    assert {c: set(s) for c, s in layout.z_checks.items()} == {
        (2, 2): {(1, 1), (3, 1), (1, 3), (3, 3)},
        (6, 2): {(5, 1), (5, 3)},
        (0, 4): {(1, 3), (1, 5)},
        (4, 4): {(3, 3), (5, 3), (3, 5), (5, 5)},
    }
    hx, hz = surface.parity_matrices(layout)
    assert stabilizer.css_stabilizers(hx, hz) == [
        "XXIIIIIII", "IXXIXXIII", "IIIXXIXXI", "IIIIIIIXX",
        "ZZIZZIIII", "IIZIIZIII", "IIIZIIZII", "IIIIZZIZZ"]
    assert surface.logical_labels(layout) == ("XIIXIIXII", "ZZZIIIIII")


@pytest.mark.parametrize("d", DISTANCES)
def test_layout_checks_commute_are_independent_and_store_one_qubit(d):
    layout = surface.rotated_layout(d)
    hx, hz = surface.parity_matrices(layout)
    matrix = stabilizer.css_check_matrix(hx, hz)      # raises if an X check anticommutes with a Z check
    assert matrix.shape == (d * d - 1, 2 * d * d)
    assert stabilizer.all_commute(matrix)
    assert stabilizer.is_independent(matrix)
    assert stabilizer.num_logical_qubits(matrix) == 1


@pytest.mark.parametrize("d", DISTANCES)
def test_logical_operators_are_valid(d):
    layout = surface.rotated_layout(d)
    matrix = stabilizer.css_check_matrix(*surface.parity_matrices(layout))
    logical_x, logical_z = surface.logical_labels(layout)
    assert logical_x.count("X") == d and set(logical_x) == {"X", "I"}
    assert logical_z.count("Z") == d and set(logical_z) == {"Z", "I"}
    for label in (logical_x, logical_z):
        assert not stabilizer.commutation_matrix(stabilizer.check_matrix([label]), matrix).any()
        assert not stabilizer.in_group(matrix, label)
    assert not pauli.paulis_commute(logical_x, logical_z)


@pytest.mark.parametrize("d", [3, 5])
def test_every_row_is_the_same_logical_z_and_every_column_the_same_logical_x(d):
    # Two operators act the same way on the stored qubit if their product is a product of checks.
    layout = surface.rotated_layout(d)
    matrix = stabilizer.css_check_matrix(*surface.parity_matrices(layout))
    logical_x, logical_z = surface.logical_labels(layout)
    for line in range(1, 2 * d, 2):
        row = "".join("Z" if y == line else "I" for _, y in layout.data)
        column = "".join("X" if x == line else "I" for x, _ in layout.data)
        assert stabilizer.in_group(matrix, pauli.pauli_multiply(logical_z, row)[1])
        assert stabilizer.in_group(matrix, pauli.pauli_multiply(logical_x, column)[1])
    assert not stabilizer.in_group(matrix, logical_z) and not stabilizer.in_group(matrix, logical_x)


def lightest_logical(h_other, partner, up_to):
    """Smallest set of qubits (size <= up_to) on which one Pauli letter passes every
    check of the other type and still anticommutes with the partner logical operator."""
    n = h_other.shape[1]
    for weight in range(1, up_to + 1):
        for subset in itertools.combinations(range(n), weight):
            columns = list(subset)
            if partner[columns].sum() % 2 == 1 and not (h_other[:, columns].sum(axis=1) % 2).any():
                return weight
    return None


@pytest.mark.parametrize("d", [3, 5])
def test_distance_is_d_for_one_letter_operators(d):
    # For a CSS code the lightest logical operator can be taken all-X or all-Z:
    # the X part and the Z part of any logical operator each pass all checks, and
    # at least one of them is not a stabilizer.
    layout = surface.rotated_layout(d)
    hx, hz = surface.parity_matrices(layout)
    logical_x, logical_z = surface.logical_labels(layout)
    x_support = np.array([letter == "X" for letter in logical_x])
    z_support = np.array([letter == "Z" for letter in logical_z])
    assert lightest_logical(hx, x_support, up_to=d) == d      # lightest Z-type logical
    assert lightest_logical(hz, z_support, up_to=d) == d      # lightest X-type logical


def test_distance_three_over_all_pauli_strings():
    layout = surface.rotated_layout(3)
    assert stabilizer.distance(stabilizer.css_check_matrix(*surface.parity_matrices(layout))) == 3


def test_layout_rejects_bad_distance():
    for bad in (2, 4, 1, 0):
        with pytest.raises(ValueError):
            surface.rotated_layout(bad)


# ---------------------------------------------------------------- C. Stim's circuit measures our checks

@pytest.mark.parametrize("basis", ["z", "x"])
@pytest.mark.parametrize("d", DISTANCES)
def test_checks_read_from_stim_equal_our_layout(d, basis):
    layout = surface.rotated_layout(d)
    circuit = surface.memory_circuit(d, rounds=2, basis=basis)
    x_checks, z_checks = surface.checks_from_circuit(circuit)
    assert {c: set(s) for c, s in x_checks.items()} == {c: set(s) for c, s in layout.x_checks.items()}
    assert {c: set(s) for c, s in z_checks.items()} == {c: set(s) for c, s in layout.z_checks.items()}
    used = set(layout.data) | set(layout.x_checks) | set(layout.z_checks)
    assert set(surface.qubit_coordinates(circuit).values()) == used


@pytest.mark.parametrize("d", DISTANCES)
def test_order_of_the_cnots_as_read_from_stim(d):
    # OBSERVED, not predicted: this test was written after printing the distance-3 circuit.
    # Offsets (dx, dy) from the measure qubit to the data qubit, y growing downwards.
    # X-type: the last two data qubits are side by side in a row; Z-type: in a column.
    order = {"X": [(1, 1), (-1, 1), (1, -1), (-1, -1)], "Z": [(1, 1), (1, -1), (-1, 1), (-1, -1)]}
    layout = surface.rotated_layout(d)
    x_checks, z_checks = surface.checks_from_circuit(surface.memory_circuit(d, rounds=1))
    for letter, checks, ours in (("X", x_checks, layout.x_checks), ("Z", z_checks, layout.z_checks)):
        for (cx, cy), support in checks.items():
            expected = [(cx + dx, cy + dy) for dx, dy in order[letter] if (cx + dx, cy + dy) in ours[(cx, cy)]]
            assert list(support) == expected


@pytest.mark.parametrize("d", [3, 5])
def test_measured_bits_equal_the_check_operators_on_the_simulated_state(d):
    # One noiseless round, stopped before the data qubits are read. Z checks must give 0
    # (the data starts in |00..0>); X checks give a random bit. In both cases the bit
    # must be the value of our check operator on the state: +1 for bit 0, -1 for bit 1.
    layout = surface.rotated_layout(d)
    circuit = surface.memory_circuit(d, rounds=1).flattened()
    names = [instruction.name for instruction in circuit]
    round_only = circuit[:names.index("MR") + 1]
    index_of = {coordinate: index for index, coordinate in surface.qubit_coordinates(circuit).items()}
    measured_qubits = [target.value for target in circuit[names.index("MR")].targets_copy()]
    seen_x_bits = set()
    for seed in range(8):
        simulator = stim.TableauSimulator(seed=seed)
        simulator.do(round_only)
        bit_of = dict(zip(measured_qubits, simulator.current_measurement_record()))
        for letter, checks in (("X", layout.x_checks), ("Z", layout.z_checks)):
            for coordinate, support in checks.items():
                operator = stim.PauliString(circuit.num_qubits)
                for data in support:
                    operator[index_of[data]] = letter
                bit = bit_of[index_of[coordinate]]
                assert simulator.peek_observable_expectation(operator) == (-1 if bit else 1)
                if letter == "Z":
                    assert bit == 0
                else:
                    seen_x_bits.add(bit)
    assert seen_x_bits == {0, 1}


# ---------------------------------------------------------------- D. no noise, no detection events

@pytest.mark.parametrize("basis", ["z", "x"])
@pytest.mark.parametrize("rounds", [1, 2, "d"])
@pytest.mark.parametrize("d", DISTANCES)
def test_noiseless_run_has_no_detection_events(d, rounds, basis):
    rounds = d if rounds == "d" else rounds
    circuit = surface.memory_circuit(d, rounds, basis=basis)
    detectors, observables = surface.sample_detectors(circuit, shots=2000, seed=7)
    assert detectors.shape == (2000, rounds * (d * d - 1))
    assert observables.shape == (2000, 1)
    assert not detectors.any()
    assert not observables.any()


def test_noisy_run_does_have_detection_events():
    # Negative control for the test above.
    detectors, _ = surface.sample_detectors(surface.memory_circuit(3, 3, p=0.01), shots=2000, seed=7)
    assert detectors.any()


def test_sampling_is_reproducible_from_the_seed():
    circuit = surface.memory_circuit(3, 3, p=0.02)
    first = surface.sample_detectors(circuit, shots=500, seed=11)
    again = surface.sample_detectors(circuit, shots=500, seed=11)
    other = surface.sample_detectors(circuit, shots=500, seed=12)
    assert (first[0] == again[0]).all() and (first[1] == again[1]).all()
    assert (first[0] != other[0]).any()


def test_count_detection_events():
    circuit = surface.memory_circuit(3, 3, p=0.02)
    detectors, _ = surface.sample_detectors(circuit, shots=3000, seed=5)
    assert (surface.count_detection_events(circuit, shots=3000, seed=5) == detectors.sum(axis=0)).all()
    # Batching: an error that always happens fires its detectors in every shot of every batch.
    position, _, qubits, _ = surface.noise_locations(circuit)[0]
    certain = surface.with_fault(circuit, position, qubits, "X")
    fired_detectors, _ = surface.run_once(certain)
    assert fired_detectors.any()
    counts = surface.count_detection_events(certain, shots=1050, seed=5, batch_size=100)
    assert (counts == 1050 * fired_detectors.astype(int)).all()


@pytest.mark.parametrize("basis", ["z", "x"])
@pytest.mark.parametrize("d", DISTANCES)
def test_stim_finds_no_undetected_logical_error_from_fewer_than_d_errors(d, basis):
    # Stim's own search, not ours. It only considers single errors that fire at most
    # two detectors ("graphlike"), and it was run after the circuits had been printed.
    circuit = surface.memory_circuit(d, rounds=d, basis=basis, p=0.001)
    assert len(circuit.shortest_graphlike_error()) == d


def test_memory_circuit_arguments():
    all_four = surface.memory_circuit(3, 2, p=0.01)
    explicit = stim.Circuit.generated(
        "surface_code:rotated_memory_z", distance=3, rounds=2,
        after_clifford_depolarization=0.01, before_round_data_depolarization=0.01,
        before_measure_flip_probability=0.01, after_reset_flip_probability=0.01)
    assert all_four == explicit
    one = surface.memory_circuit(3, 2, before_measure_flip_probability=0.03)
    assert one == stim.Circuit.generated("surface_code:rotated_memory_z", distance=3, rounds=2,
                                         before_measure_flip_probability=0.03)
    mixed = surface.memory_circuit(3, 2, p=0.01, after_reset_flip_probability=0.0)
    assert {name for _, name, _, _ in surface.noise_locations(mixed)} == {"DEPOLARIZE1", "DEPOLARIZE2", "X_ERROR"}
    assert len(surface.noise_locations(mixed)) < len(surface.noise_locations(all_four))
    assert surface.memory_circuit(3, 2, basis="x") == stim.Circuit.generated(
        "surface_code:rotated_memory_x", distance=3, rounds=2)
    with pytest.raises(ValueError):
        surface.memory_circuit(3, 2, basis="y")
    with pytest.raises(ValueError):
        surface.memory_circuit(3, 2, after_gate_noise=0.1)


# ---------------------------------------------------------------- E. single errors put in by hand

ROUNDS = 3


def locations_on(circuit, qubit):
    """All places, in circuit order, where the circuit's noise can hit `qubit`."""
    return [location for location in surface.noise_locations(circuit) if qubit in location[2]]


def fired(circuit, location, letters):
    """Detectors (as a set of (x, y, t)) and observable flip caused by one error at a noise location."""
    position, _, qubits, _ = location
    detectors, observables = surface.run_once(surface.with_fault(circuit, position, qubits, letters))
    table = surface.detector_table(circuit)
    return {table[i] for i in np.flatnonzero(detectors)}, bool(observables[0])


def checks_containing(checks, data):
    return {coordinate for coordinate, support in checks.items() if data in support}


@pytest.mark.parametrize("d", [3, 5])
def test_data_errors_fire_the_neighbouring_checks(d):
    layout = surface.rotated_layout(d)
    circuit = surface.memory_circuit(d, ROUNDS, before_round_data_depolarization=0.125)
    index_of = {coordinate: index for index, coordinate in surface.qubit_coordinates(circuit).items()}
    top_row = {coordinate for coordinate in layout.data if coordinate[1] == 1}
    for data in layout.data:
        places = locations_on(circuit, index_of[data])
        assert len(places) == ROUNDS                              # once per round
        z_neighbours = checks_containing(layout.z_checks, data)
        x_neighbours = checks_containing(layout.x_checks, data)
        assert 1 <= len(z_neighbours) <= 2 and 1 <= len(x_neighbours) <= 2
        for k, place in enumerate(places):
            from_x = {(x, y, k) for x, y in z_neighbours}         # an X error is seen by Z checks
            from_z = {(x, y, k) for x, y in x_neighbours} if k > 0 else set()   # Z does nothing to |0>
            assert fired(circuit, place, "X") == (from_x, data in top_row)
            assert fired(circuit, place, "Z") == (from_z, False)
            assert fired(circuit, place, "Y") == (from_x | from_z, data in top_row)


@pytest.mark.parametrize("d", [3, 5])
def test_wrong_measurement_results_fire_two_detectors_in_time(d):
    layout = surface.rotated_layout(d)
    circuit = surface.memory_circuit(d, ROUNDS, before_measure_flip_probability=0.125)
    index_of = {coordinate: index for index, coordinate in surface.qubit_coordinates(circuit).items()}
    for coordinate in layout.z_checks:
        places = locations_on(circuit, index_of[coordinate])
        assert len(places) == ROUNDS
        for k, place in enumerate(places):                       # Z checks have detectors in slices 0 .. r
            assert fired(circuit, place, "X") == ({(*coordinate, k), (*coordinate, k + 1)}, False)
    for coordinate in layout.x_checks:
        places = locations_on(circuit, index_of[coordinate])
        assert len(places) == ROUNDS
        for k, place in enumerate(places):                       # X checks only in slices 1 .. r - 1
            expected = {(*coordinate, t) for t in (k, k + 1) if 1 <= t <= ROUNDS - 1}
            assert fired(circuit, place, "X") == (expected, False)
    top_row = {c for c in layout.data if c[1] == 1}
    for data in layout.data:                                     # the final read of the data qubits
        places = locations_on(circuit, index_of[data])
        assert len(places) == 1
        expected = {(x, y, ROUNDS) for x, y in checks_containing(layout.z_checks, data)}
        assert fired(circuit, places[0], "X") == (expected, data in top_row)


@pytest.mark.parametrize("d", [3, 5])
def test_wrong_resets(d):
    layout = surface.rotated_layout(d)
    circuit = surface.memory_circuit(d, ROUNDS, after_reset_flip_probability=0.125)
    index_of = {coordinate: index for index, coordinate in surface.qubit_coordinates(circuit).items()}
    top_row = {c for c in layout.data if c[1] == 1}
    for data in layout.data:                                     # data qubits are reset once, at the start
        places = locations_on(circuit, index_of[data])
        assert len(places) == 1
        expected = {(x, y, 0) for x, y in checks_containing(layout.z_checks, data)}
        assert fired(circuit, places[0], "X") == (expected, data in top_row)
    for letter_checks, first_slice, last_slice in ((layout.z_checks, 0, ROUNDS), (layout.x_checks, 1, ROUNDS - 1)):
        for coordinate in letter_checks:
            places = locations_on(circuit, index_of[coordinate])
            assert len(places) >= ROUNDS
            for k, place in enumerate(places[:ROUNDS]):          # a wrong reset spoils the next result
                expected = {(*coordinate, t) for t in (k, k + 1) if first_slice <= t <= last_slice}
                assert fired(circuit, place, "X") == (expected, False)
            for place in places[ROUNDS:]:                        # after the last use: no effect
                assert fired(circuit, place, "X") == (set(), False)


def test_with_fault_removes_all_noise_and_run_once_refuses_random_detectors():
    noisy = surface.memory_circuit(3, 2, p=0.125)
    position, _, qubits, _ = surface.noise_locations(noisy)[0]
    clean = surface.with_fault(noisy, position, qubits, "I" * len(qubits))
    assert surface.noise_locations(clean) == []
    detectors, observables = surface.run_once(clean)
    assert not detectors.any() and not observables.any()
    with pytest.raises(ValueError):
        surface.run_once(noisy)


def test_fault_paulis():
    assert surface.fault_paulis("X_ERROR", 0.2) == {"X": 0.2}
    assert surface.fault_paulis("Z_ERROR", 0.2) == {"Z": 0.2}
    assert surface.fault_paulis("DEPOLARIZE1", 0.3) == pytest.approx({"X": 0.1, "Y": 0.1, "Z": 0.1})
    two = surface.fault_paulis("DEPOLARIZE2", 0.3)
    assert len(two) == 15 and "II" not in two
    assert set(two) == {a + b for a in "IXYZ" for b in "IXYZ"} - {"II"}
    assert all(value == pytest.approx(0.02) for value in two.values())
    with pytest.raises(ValueError):
        surface.fault_paulis("H", 0.1)


def test_noise_locations_of_a_small_circuit_by_hand():
    circuit = stim.Circuit("""
        R 0 1 2
        X_ERROR(0.25) 0 2
        CX 0 1
        DEPOLARIZE2(0.5) 0 1 1 2
        DEPOLARIZE1(0.125) 1
        M 0 1 2
    """)
    assert surface.noise_locations(circuit) == [
        (1, "X_ERROR", (0,), 0.25), (1, "X_ERROR", (2,), 0.25),
        (3, "DEPOLARIZE2", (0, 1), 0.5), (3, "DEPOLARIZE2", (1, 2), 0.5),
        (4, "DEPOLARIZE1", (1,), 0.125)]


def test_detection_probabilities_of_a_small_circuit_by_hand():
    # Two bits, each flipped with probability 0.1; a third flip (0.2) hits the first again.
    # Detector 0 looks at bit 0: odd number of two flips, 0.1 * 0.8 + 0.9 * 0.2 = 0.26.
    # Detector 1 looks at both bits: X on bit 0 (0.1), X on bit 1 (0.1), X on bit 0 again (0.2):
    #   odd number of three flips = (1 - 0.8 * 0.8 * 0.6) / 2 = 0.308.
    # Detector 2 looks at bit 2 after DEPOLARIZE1(0.3): X or Y flip it, 0.2.
    circuit = stim.Circuit("""
        R 0 1 2
        X_ERROR(0.1) 0 1
        X_ERROR(0.2) 0
        DEPOLARIZE1(0.3) 2
        M 0 1 2
        DETECTOR rec[-3]
        DETECTOR rec[-3] rec[-2]
        DETECTOR rec[-1]
    """)
    assert surface.detection_probabilities(circuit) == pytest.approx([0.26, 0.308, 0.2], abs=1e-15)


# ---------------------------------------------------------------- F. exact detection probabilities

def hand_probability(arm, p, weight, t, rounds):
    """The table in the docstring (memory in the Z basis)."""
    if arm == "before_round_data_depolarization":
        return 0.0 if t == rounds else odd(2 * p / 3, weight)
    first, last = (p, odd(p, weight + 1))
    if arm == "after_reset_flip_probability":
        first, last = last, first
    return first if t == 0 else last if t == rounds else odd(p, 2)


@pytest.mark.parametrize("p", [0.01, 0.2])
@pytest.mark.parametrize("d", [3, 5])
@pytest.mark.parametrize("arm", ["before_round_data_depolarization", "before_measure_flip_probability",
                                 "after_reset_flip_probability"])
def test_enumeration_equals_the_hand_formulas(arm, d, p):
    layout = surface.rotated_layout(d)
    weight_of = {c: len(s) for checks in (layout.x_checks, layout.z_checks) for c, s in checks.items()}
    circuit = surface.memory_circuit(d, ROUNDS, **{arm: p})
    exact = surface.detection_probabilities(circuit)
    table = surface.detector_table(circuit)
    assert len(table) == len(exact) == ROUNDS * (d * d - 1)
    for (x, y, t), value in zip(table, exact):
        assert value == pytest.approx(hand_probability(arm, p, weight_of[(x, y)], t, ROUNDS), abs=1e-14)


def stim_analysis_probabilities(circuit):
    """Detection probabilities from Stim's own list of error mechanisms (its
    "detector error model"): independent mechanisms, each flipping some detectors."""
    keep = np.ones(circuit.num_detectors)
    for instruction in circuit.detector_error_model().flattened():
        if instruction.type == "error":
            chance = instruction.args_copy()[0]
            for target in instruction.targets_copy():
                if target.is_relative_detector_id():
                    keep[target.val] *= 1 - 2 * chance
    return (1 - keep) / 2


@pytest.mark.parametrize("basis", ["z", "x"])
@pytest.mark.parametrize("noise", [{"after_clifford_depolarization": 0.01}, {"p": 0.01}, {"p": 0.1}])
def test_enumeration_equals_stims_error_analysis(noise, basis):
    circuit = surface.memory_circuit(3, ROUNDS, basis=basis, **noise)
    ours = surface.detection_probabilities(circuit)
    assert ours.min() > 0
    assert ours == pytest.approx(stim_analysis_probabilities(circuit), abs=1e-13)


def test_enumeration_equals_stims_error_analysis_distance_five():
    circuit = surface.memory_circuit(5, 2, p=0.003)
    assert surface.detection_probabilities(circuit) == pytest.approx(stim_analysis_probabilities(circuit), abs=1e-13)


# ---------------------------------------------------------------- G. sampled counts

def test_sampled_detection_counts_agree_with_the_exact_probabilities():
    shots = 200_000
    circuit = surface.memory_circuit(3, ROUNDS, p=0.01)
    exact = surface.detection_probabilities(circuit)
    detectors, _ = surface.sample_detectors(circuit, shots=shots, seed=20261112)
    counts = detectors.sum(axis=0)
    p_values = [stats.binomial_two_sided_p_value(int(count), shots, float(expected))
                for count, expected in zip(counts, exact)]
    assert min(p_values) > 0.01 / len(p_values)
    # Negative control: the probabilities of a slightly different noise strength are rejected.
    other = surface.detection_probabilities(surface.memory_circuit(3, ROUNDS, p=0.012))
    rejected = [stats.binomial_two_sided_p_value(int(count), shots, float(expected)) < 0.01 / len(p_values)
                for count, expected in zip(counts, other)]
    assert all(rejected)
