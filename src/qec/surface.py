"""The rotated surface code and Stim's memory circuits for it (Phase 7).

Layout for distance d (odd). Data qubits sit on a d x d grid, at odd coordinates.
Every square of four neighbouring data qubits has a measure qubit in its centre
(even coordinates) that checks those four; the squares alternate between X-type
and Z-type like a chessboard. Along the sides, every second pair of data qubits
gets a two-qubit check: X-type on the top and bottom, Z-type on the left and
right. Distance 3 ("o" = data qubit, "X"/"Z" = measure qubit of that type):

        x =  0   1   2   3   4   5   6
    y = 0            X
    y = 1        o       o       o
    y = 2            Z       X       Z
    y = 3        o       o       o
    y = 4    Z       X       Z
    y = 5        o       o       o
    y = 6                    X

Logical Z is Z on the top row, logical X is X on the left column.

The coordinates and the choice of sides copy Stim's generated circuits
("surface_code:rotated_memory_z" and "..._x"); tests/test_surface.py checks that
Stim's circuit measures exactly these checks.

The second half of the module looks at the circuit: counts, detection events,
and what a single error does. A "detector" is a set of measurements whose
combined parity is known when nothing goes wrong; a "detection event" is a
detector that came out with the other parity.
"""

from dataclasses import dataclass

import numpy as np
import stim

from qec import codes, stabilizer

# Stim's four noise settings for generated circuits (see docs/noise_models.md).
NOISE_ARGUMENTS = (
    "after_clifford_depolarization",     # DEPOLARIZE1 after every H, DEPOLARIZE2 after every CNOT
    "before_round_data_depolarization",  # DEPOLARIZE1 on every data qubit at the start of a round
    "before_measure_flip_probability",   # a flip just before every measurement
    "after_reset_flip_probability",      # a flip just after every reset
)
# Noise instructions this module understands: name -> number of qubits one error acts on.
_NOISE_GROUP = {"X_ERROR": 1, "Y_ERROR": 1, "Z_ERROR": 1, "DEPOLARIZE1": 1, "DEPOLARIZE2": 2}
_ANNOTATIONS = ("QUBIT_COORDS", "DETECTOR", "OBSERVABLE_INCLUDE", "SHIFT_COORDS", "TICK")


@dataclass(frozen=True)
class Layout:
    """Where the qubits of a rotated surface code are and what each check looks at."""
    distance: int
    data: tuple      # (x, y) of every data qubit, row by row from the top
    x_checks: dict   # (x, y) of an X-type measure qubit -> the data qubits it checks
    z_checks: dict   # the same for Z-type checks


def _require_odd_distance(distance):
    if distance < 3 or distance % 2 == 0:
        raise ValueError("the distance must be an odd number, 3 or larger")


def rotated_layout(distance):
    """Layout of the rotated surface code of the given (odd) distance."""
    _require_odd_distance(distance)
    d = distance
    data = tuple((2 * column + 1, 2 * row + 1) for row in range(d) for column in range(d))
    is_data = set(data)
    x_checks, z_checks = {}, {}
    for j in range(d + 1):
        for i in range(d + 1):
            is_x = (i + j) % 2 == 1               # chessboard colouring
            if is_x and i in (0, d):              # left and right sides: Z checks only
                continue
            if not is_x and j in (0, d):          # top and bottom sides: X checks only
                continue
            corners = [(2 * i + dx, 2 * j + dy) for dy in (-1, 1) for dx in (-1, 1)]
            support = tuple(corner for corner in corners if corner in is_data)
            (x_checks if is_x else z_checks)[(2 * i, 2 * j)] = support
    return Layout(d, data, x_checks, z_checks)


def parity_matrices(layout):
    """(Hx, Hz): one row per check, one column per data qubit (in the order of layout.data)."""
    column = {coordinate: index for index, coordinate in enumerate(layout.data)}

    def matrix(checks):
        result = np.zeros((len(checks), len(layout.data)), dtype=np.uint8)
        for row, support in enumerate(checks.values()):
            result[row, [column[coordinate] for coordinate in support]] = 1
        return result

    return matrix(layout.x_checks), matrix(layout.z_checks)


def logical_labels(layout):
    """(logical X, logical Z) as Pauli labels: X on the left column, Z on the top row."""
    logical_x = "".join("X" if x == 1 else "I" for x, _ in layout.data)
    logical_z = "".join("Z" if y == 1 else "I" for _, y in layout.data)
    return logical_x, logical_z


def stabilizer_code(distance=3):
    """The rotated surface code as a codes.StabilizerCode, with the full lookup decoder of Phase 4.

    Distance 3 only: that decoder lists all 4^n Pauli errors. There is no
    encoding circuit, so only the algebraic methods work (syndromes, the
    decoder table, exact and sampled failure rates), not encode().
    """
    if distance != 3:
        raise ValueError("the full lookup table is only feasible for distance 3 (9 data qubits)")
    layout = rotated_layout(distance)
    logical_x, logical_z = logical_labels(layout)
    return codes.StabilizerCode(name="surface code d=3", stabilizers=stabilizer.css_stabilizers(*parity_matrices(layout)),
                                logical_x=logical_x, logical_z=logical_z, encoding_circuit=[])


def expected_counts(distance, rounds):
    """Derived sizes of a memory experiment (derivation: tests/test_surface.py, part A)."""
    _require_odd_distance(distance)
    if rounds < 1:
        raise ValueError("at least one round is needed")
    data = distance**2
    measure = data - 1
    return {
        "data_qubits": data,
        "measure_qubits": measure,
        "qubits": data + measure,
        "measurements": rounds * measure + data,
        "detectors": rounds * measure,
        "observables": 1,
        # time slice 0, slices 1 .. rounds - 1, and the final slice from the data read-out
        "detectors_per_slice": [measure // 2] + [measure] * (rounds - 1) + [measure // 2],
    }


def memory_circuit(distance, rounds, basis="z", p=0.0, **noise):
    """Stim's rotated surface-code memory circuit.

    The data qubits start in |0..0> (basis "z") or |+..+> (basis "x"), the checks
    are measured `rounds` times, then the data qubits are read in the same basis.
    `p` sets all four of Stim's noise arguments (NOISE_ARGUMENTS); a keyword
    argument overrides one of them, e.g. before_measure_flip_probability=0.
    """
    if basis not in ("z", "x"):
        raise ValueError('basis must be "z" or "x"')
    unknown = set(noise) - set(NOISE_ARGUMENTS)
    if unknown:
        raise ValueError(f"unknown noise argument(s) {sorted(unknown)}; choose from {NOISE_ARGUMENTS}")
    settings = {name: p for name in NOISE_ARGUMENTS}
    settings.update(noise)
    return stim.Circuit.generated(f"surface_code:rotated_memory_{basis}", distance=distance, rounds=rounds,
                                  **settings)


NOISE_MODELS = ("circuit", "dep", "twin")
# Noise instructions that tie several errors together in a way uncorrelated_twin does not undo.
_LINKED_NOISE = ("DEPOLARIZE2", "PAULI_CHANNEL_1", "PAULI_CHANNEL_2", "Y_ERROR", "E", "ELSE_CORRELATED_ERROR",
                 "HERALDED_ERASE", "HERALDED_PAULI_CHANNEL_1")


def uncorrelated_twin(circuit):
    """The circuit with every DEPOLARIZE1(p) replaced by X_ERROR(2p/3) and Z_ERROR(2p/3).

    Depolarizing noise gives a qubit an X part (X or Y) with probability 2p/3 and a
    Z part (Z or Y) with probability 2p/3, and both at once (Y) with p/3. The twin
    keeps the two probabilities and makes the parts independent, so the link
    between X and Z errors is gone (both at once: (2p/3)^2). Used as the control
    experiment of Phase 10. Circuits with other linked noise are refused.
    """
    twin = stim.Circuit()
    for instruction in circuit:
        if isinstance(instruction, stim.CircuitRepeatBlock):
            twin.append(stim.CircuitRepeatBlock(instruction.repeat_count, uncorrelated_twin(instruction.body_copy())))
        elif instruction.name == "DEPOLARIZE1":
            p = instruction.gate_args_copy()[0]
            twin.append("X_ERROR", instruction.targets_copy(), 2 * p / 3)
            twin.append("Z_ERROR", instruction.targets_copy(), 2 * p / 3)
        elif instruction.name in _LINKED_NOISE:
            raise ValueError(f"no uncorrelated twin is defined for circuits with {instruction.name}")
        else:
            twin.append(instruction)
    return twin


def noise_model_circuit(model, distance, rounds, basis, p):
    """The memory circuit under one of the three noise models of Phase 10 (docs/experiment_plan.md).

    "circuit": everything is noisy with the same p (the model of Phase 9).
    "dep":     depolarizing noise on the data qubits before every round, every
               measurement result flipped with probability p; perfect gates and resets.
    "twin":    "dep" with independent X and Z errors (uncorrelated_twin).
    """
    if model == "circuit":
        return memory_circuit(distance, rounds, basis, p=p)
    if model in ("dep", "twin"):
        circuit = memory_circuit(distance, rounds, basis, p=0.0, before_round_data_depolarization=p,
                                 before_measure_flip_probability=p)
        return uncorrelated_twin(circuit) if model == "twin" else circuit
    raise ValueError(f"unknown noise model {model!r}; choose from {NOISE_MODELS}")


def qubit_coordinates(circuit):
    """{Stim's qubit index: (x, y)} as declared in the circuit."""
    return {index: (int(x), int(y)) for index, (x, y) in circuit.get_final_qubit_coordinates().items()}


def detector_table(circuit):
    """(x, y, t) of every detector: (x, y) is the measure qubit, t the time slice."""
    coordinates = circuit.get_detector_coordinates()
    return [tuple(int(value) for value in coordinates[index]) for index in range(circuit.num_detectors)]


def _qubits(instruction):
    return [target.value for target in instruction.targets_copy() if target.is_qubit_target]


def circuit_counts(circuit):
    """The sizes of expected_counts, counted from a circuit (plus Stim's own num_qubits).

    A qubit counts if some operation acts on it; a measure qubit is one that is
    measured and reset in every round (Stim's MR instruction).
    """
    used, measure = set(), set()
    for instruction in circuit.flattened():
        if instruction.name in _ANNOTATIONS:
            continue
        used.update(_qubits(instruction))
        if instruction.name == "MR":
            measure.update(_qubits(instruction))
    slices = [t for _, _, t in detector_table(circuit)]
    return {
        "data_qubits": len(used - measure),
        "measure_qubits": len(measure),
        "qubits": len(used),
        "measurements": circuit.num_measurements,
        "detectors": circuit.num_detectors,
        "observables": circuit.num_observables,
        "detectors_per_slice": [slices.count(t) for t in sorted(set(slices))],
        "stim_num_qubits": circuit.num_qubits,
    }


def checks_from_circuit(circuit):
    """(x_checks, z_checks) read from the CNOTs of the first round, in the form used by Layout.

    A measure qubit that is the control of its CNOTs measures an X-type check of
    the targets; one that is the target measures a Z-type check of the controls.
    """
    coordinate = qubit_coordinates(circuit)
    first_round = []
    for instruction in circuit.flattened():
        first_round.append(instruction)
        if instruction.name == "MR":
            break
    measure = set(_qubits(first_round[-1]))
    x_checks, z_checks = {}, {}
    for instruction in first_round:
        if instruction.name != "CX":
            continue
        qubits = _qubits(instruction)
        for control, target in zip(qubits[::2], qubits[1::2]):
            if control in measure:
                x_checks.setdefault(coordinate[control], []).append(coordinate[target])
            else:
                z_checks.setdefault(coordinate[target], []).append(coordinate[control])
    return ({key: tuple(value) for key, value in x_checks.items()},
            {key: tuple(value) for key, value in z_checks.items()})


def sample_detectors(circuit, shots, seed):
    """Sample the circuit: (detection events, observable flips), one row per shot."""
    return circuit.compile_detector_sampler(seed=seed).sample(shots, separate_observables=True)


def count_detection_events(circuit, shots, seed, batch_size=250_000):
    """In how many of `shots` sampled shots each detector fired (sampled in batches to save memory)."""
    sampler = circuit.compile_detector_sampler(seed=seed)
    counts = np.zeros(circuit.num_detectors, dtype=np.int64)
    remaining = shots
    while remaining > 0:
        batch = min(batch_size, remaining)
        counts += sampler.sample(batch).sum(axis=0)
        remaining -= batch
    return counts


# ---------------------------------------------------------------- single errors

def noise_locations(circuit):
    """Every place where the circuit's noise can strike, in circuit order.

    Each entry is (position, name, qubits, p): `position` is the index of the
    noise instruction in circuit.flattened(), `qubits` the one qubit (or the
    pair, for DEPOLARIZE2) that one error acts on, `p` its probability.
    Different entries are independent of each other.
    """
    locations = []
    for position, instruction in enumerate(circuit.flattened()):
        name = instruction.name
        if name not in _NOISE_GROUP:
            if "ERROR" in name or "CHANNEL" in name or "DEPOLARIZE" in name:
                raise ValueError(f"noise instruction {name} is not supported here")
            continue
        qubits = _qubits(instruction)
        size = _NOISE_GROUP[name]
        p = instruction.gate_args_copy()[0]
        for start in range(0, len(qubits), size):
            locations.append((position, name, tuple(qubits[start:start + size]), p))
    return locations


def fault_paulis(name, p):
    """The errors one noise location can produce: {Pauli letters: probability}."""
    if name in ("X_ERROR", "Y_ERROR", "Z_ERROR"):
        return {name[0]: p}
    if name == "DEPOLARIZE1":
        return {letter: p / 3 for letter in "XYZ"}
    if name == "DEPOLARIZE2":
        return {a + b: p / 15 for a in "IXYZ" for b in "IXYZ" if a + b != "II"}
    raise ValueError(f"{name} is not a supported noise instruction")


def with_fault(circuit, position, qubits, letters):
    """The circuit with all noise removed and one error put in by hand.

    The error is the Pauli `letters` (one letter per qubit, "I" for none) on
    `qubits`, at the place of the noise instruction number `position`. It is
    written as an error that happens with probability 1, because Stim reports
    detection events relative to the circuit as written: a plain X gate would
    count as part of the circuit, not as an error.
    """
    flat = circuit.flattened()
    if flat[position].name not in _NOISE_GROUP:
        raise ValueError("position does not point at a noise instruction")
    fault = stim.Circuit()
    for qubit, letter in zip(qubits, letters):
        if letter != "I":
            fault.append(f"{letter}_ERROR", [qubit], 1.0)
    return flat[:position].without_noise() + fault + flat[position + 1:].without_noise()


def run_once(circuit):
    """(detection events, observable flips) of a circuit in which they are not random."""
    detectors, observables = circuit.compile_detector_sampler(seed=0).sample(8, separate_observables=True)
    if (detectors != detectors[0]).any() or (observables != observables[0]).any():
        raise ValueError("the detection events of this circuit are random; remove the noise first")
    return detectors[0].astype(np.uint8), observables[0].astype(np.uint8)


def detection_probabilities(circuit):
    """Exact probability that each detector fires, by listing every single error.

    For each noise location: put in each of its possible errors by hand, see
    which detectors fire, and add up the probabilities. That gives q, the chance
    that this location flips a given detector. The detector fires when an odd
    number of locations flip it; for independent locations that probability is
        (1 - product over locations of (1 - 2 q)) / 2.
    Exact for Pauli noise, because the effects of two errors simply add (XOR).
    """
    keep = np.ones(circuit.num_detectors)
    for position, name, qubits, p in noise_locations(circuit):
        flip_chance = np.zeros(circuit.num_detectors)
        for letters, chance in fault_paulis(name, p).items():
            detectors, _ = run_once(with_fault(circuit, position, qubits, letters))
            flip_chance += chance * detectors
        keep *= 1 - 2 * flip_chance
    return (1 - keep) / 2
