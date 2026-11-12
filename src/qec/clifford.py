"""Clifford circuits with measurements on the statevector simulator (Phase 6).

A circuit is a list of (name, targets):
    ("H", [0])   ("CNOT", [0, 1])   ("M", [2])
Gate names are H, S, X, Y, Z and CNOT (control first). "M" measures one qubit
in the 0/1 basis; the outcomes, in order, form the "record" of a run.

These circuits are exactly what a stabilizer simulator such as Stim can run, so
they are the common ground for comparing the two simulators. Here they are run
the slow, exact way, with all 2^n amplitudes.
"""

from qec import statevector as sv

GATES = {"H": sv.H, "S": sv.S, "X": sv.X, "Y": sv.Y, "Z": sv.Z, "CNOT": sv.CNOT}


def random_clifford_circuit(n, n_operations, rng, measure_probability=0.0, measure_all=True):
    """A random circuit on n qubits.

    Each of the n_operations steps is a measurement of a random qubit with
    probability `measure_probability`, otherwise a gate drawn uniformly from the
    gate set on random qubits. With measure_all, every qubit is measured at the end.
    """
    names = [name for name in GATES if n >= 2 or name != "CNOT"]
    circuit = []
    for _ in range(n_operations):
        if rng.random() < measure_probability:
            circuit.append(("M", [int(rng.integers(n))]))
            continue
        name = names[int(rng.integers(len(names)))]
        if name == "CNOT":
            targets = [int(q) for q in rng.choice(n, size=2, replace=False)]
        else:
            targets = [int(rng.integers(n))]
        circuit.append((name, targets))
    if measure_all:
        circuit += [("M", [q]) for q in range(n)]
    return circuit


def final_state(circuit, n):
    """State vector after a circuit that contains no measurements, starting from |0...0>."""
    state = sv.zero_state(n)
    for name, targets in circuit:
        if name == "M":
            raise ValueError("final_state only handles circuits without measurements")
        state = sv.apply_gate(state, GATES[name], targets)
    return state


def record_distribution(circuit, n):
    """Exact probability of every possible measurement record.

    Returns a dictionary {record: probability}, where a record is a tuple of 0/1
    with one entry per "M". The circuit is followed along every possible
    outcome: at each measurement a run splits in two if both outcomes can occur.
    """
    branches = [(sv.zero_state(n), (), 1.0)]   # (state, record so far, probability of that record)
    for name, targets in circuit:
        if name != "M":
            branches = [(sv.apply_gate(state, GATES[name], targets), record, probability)
                        for state, record, probability in branches]
            continue
        qubit = targets[0]
        split = []
        for state, record, probability in branches:
            p_one = sv.probability_of_one(state, qubit)
            for outcome, p_outcome in ((0, 1 - p_one), (1, p_one)):
                if p_outcome > 1e-9:
                    _, collapsed = sv.project(state, qubit, outcome)
                    split.append((collapsed, record + (outcome,), probability * p_outcome))
        branches = split
    return {record: probability for _, record, probability in branches}


def sample_record(circuit, n, rng):
    """One run of the circuit on the statevector simulator: returns its measurement record."""
    state = sv.zero_state(n)
    record = []
    for name, targets in circuit:
        if name == "M":
            outcome, state = sv.measure(state, targets[0], rng)
            record.append(outcome)
        else:
            state = sv.apply_gate(state, GATES[name], targets)
    return tuple(record)
