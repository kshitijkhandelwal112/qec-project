"""Open question A10: does the CNOT order of Stim's rotated surface-code circuits preserve the
fault distance, and can a badly chosen order reduce it?

Companion script (session 3, 2026-11-25). It does NOT modify src/, tests/ or results/.
Run from the repository root with the project's virtual environment active:

    python docs/learning_companion/verification/investigate_a10_cnot_order.py

What it does
  1. Builds Stim's generated circuit "surface_code:rotated_memory_{z,x}" (the circuit the
     repository uses, via qec.surface.memory_circuit) for d = 3, 5, 7.
  2. Builds two re-ordered variants of the same circuit. Only the order of the four CNOT
     layers of each round is changed; every gate, noise channel, measurement, detector and
     observable is otherwise identical:
       "bad X order": X-type checks visit their data qubits in the order Stim uses for
                      Z-type checks, so the last two qubits (the ones a mid-circuit ancilla
                      fault spreads to) lie in a COLUMN, along logical X.
       "bad Z order": Z-type checks use the X-type order, so their last two qubits lie in a
                      ROW, along logical Z.
     Before anything is measured, the script checks that each variant is still a valid
     circuit: Stim must accept every detector as deterministic (detector_error_model raises
     otherwise) and a noiseless run must fire no detector and no observable.
  3. Measures the circuit-level fault distance in two ways:
       a. stim.Circuit.shortest_graphlike_error()  (only errors firing <= 2 detectors)
       b. stim.Circuit.search_for_undetectable_logical_errors(...) with hyperedges allowed
          (d = 3 and 5 only; slower)
     Both are Stim's own searches; "distance" = number of single faults in the shortest
     undetected logical error found.
  4. A small Monte Carlo comparison (PyMatching, p = 0.001, rounds = d, fixed seeds) of the
     standard and the bad order at d = 3 and 5 in the Z basis. Illustration only: no pass rule.

Prediction written BEFORE running (HYPOTHESIS from the hook-error argument in
docs/study/phase7.md):
  standard order: distance d in both bases;
  bad X order:    Z-basis memory (which is broken by X errors) drops to (d+1)//2, because one
                  ancilla fault puts X on 2 qubits of a column of d, so about d/2 faults cover
                  the whole column; X-basis memory unchanged;
  bad Z order:    the mirror image (X-basis memory drops to (d+1)//2).
Result (2026-11-25, stim 1.16.0): exactly as predicted; see the .output.txt file.
"""

import math

import numpy as np
import pymatching
import stim

from qec import surface

DISTANCES = (3, 5, 7)
HYPER_DISTANCES = (3, 5)
P = 0.001

# Offsets (dx, dy) from measure qubit to data qubit, y growing downwards, read from Stim
# 1.16.0 (tests/test_surface.py::test_order_of_the_cnots_as_read_from_stim).
STIM_ORDER = {"X": [(1, 1), (-1, 1), (1, -1), (-1, -1)], "Z": [(1, 1), (1, -1), (-1, 1), (-1, -1)]}
VARIANTS = {
    "standard": STIM_ORDER,
    "bad X order": {"X": STIM_ORDER["Z"], "Z": STIM_ORDER["Z"]},
    "bad Z order": {"X": STIM_ORDER["X"], "Z": STIM_ORDER["X"]},
}

checks = 0


def check(condition, message):
    global checks
    checks += 1
    print(("PASS " if condition else "FAIL ") + message)
    if not condition:
        raise SystemExit("A check failed.")


def reorder(circuit, order):
    """The flattened circuit with each round's 4 CX layers rebuilt in the given order."""
    flat = circuit.flattened()
    coords = {q: tuple(int(c) for c in xy) for q, xy in circuit.get_final_qubit_coordinates().items()}
    layout = surface.rotated_layout(int(round(math.sqrt(len([q for q, (x, y) in coords.items()
                                                                  if x % 2 == 1 and y % 2 == 1])))))
    x_anc = {q for q, xy in coords.items() if xy in layout.x_checks}
    z_anc = {q for q, xy in coords.items() if xy in layout.z_checks}
    out = stim.Circuit()
    buffer, noise_p, layers_in_buffer = [], None, 0
    instructions = list(flat)
    i = 0
    while i < len(instructions):
        ins = instructions[i]
        if ins.name == "CX":
            t = [x.value for x in ins.targets_copy()]
            buffer += list(zip(t[0::2], t[1::2]))
            layers_in_buffer += 1
            if i + 1 < len(instructions) and instructions[i + 1].name == "DEPOLARIZE2":
                noise_p = instructions[i + 1].gate_args_copy()[0]
                i += 1
            if i + 1 < len(instructions) and instructions[i + 1].name == "TICK":
                i += 1
            if layers_in_buffer == 4:          # Stim's rounds have exactly four CX layers
                layers = [[] for _ in range(4)]
                for a, b in buffer:
                    if a in x_anc:          # X-type: CX ancilla -> data
                        anc, data, kind = a, b, "X"
                    else:                   # Z-type: CX data -> ancilla
                        anc, data, kind = b, a, "Z"
                        assert b in z_anc
                    off = (coords[data][0] - coords[anc][0], coords[data][1] - coords[anc][1])
                    layers[order[kind].index(off)].append((a, b))
                for k, layer in enumerate(layers):
                    flat_targets = [q for pair in layer for q in pair]
                    out.append("CX", flat_targets)
                    if noise_p is not None and noise_p > 0:
                        out.append("DEPOLARIZE2", flat_targets, noise_p)
                    out.append("TICK")
                buffer, noise_p, layers_in_buffer = [], None, 0
            i += 1
            continue
        out.append(ins)
        i += 1
    assert not buffer
    return out


def fault_distance_graphlike(circuit):
    return len(circuit.shortest_graphlike_error())


def fault_distance_hyper(circuit):
    return len(circuit.search_for_undetectable_logical_errors(
        dont_explore_detection_event_sets_with_size_above=4,
        dont_explore_edges_with_degree_above=4,
        dont_explore_edges_increasing_symptom_degree=False,
        canonicalize_circuit_errors=True))


def logical_failures(circuit, shots, seed):
    dem = circuit.detector_error_model(decompose_errors=True)
    matcher = pymatching.Matching.from_detector_error_model(dem)
    sampler = circuit.compile_detector_sampler(seed=seed)
    det, obs = sampler.sample(shots, separate_observables=True)
    pred = matcher.decode_batch(det)
    return int(np.any(pred != obs, axis=1).sum())


def main():
    print(f"stim {stim.__version__}, pymatching {pymatching.__version__}")
    results = {}
    for d in DISTANCES:
        for basis in ("z", "x"):
            base = surface.memory_circuit(d, rounds=d, basis=basis, p=P)
            for name, order in VARIANTS.items():
                circ = reorder(base, order)
                # Same instruction counts as the original (only the order of CX pairs moved).
                check(circ.num_qubits == base.num_qubits and circ.num_detectors == base.num_detectors
                      and circ.num_observables == base.num_observables,
                      f"d={d} {basis} {name}: same qubits, detectors, observables as Stim's circuit")
                n_cx = lambda c: sum(len(i.targets_copy()) // 2 for i in c.flattened() if i.name == "CX")
                check(n_cx(circ) == n_cx(base), f"d={d} {basis} {name}: same number of CNOTs ({n_cx(base)})")
                if name == "standard":
                    check(str(circ.without_noise()) == str(base.flattened().without_noise()),
                          f"d={d} {basis}: rebuilding with Stim's own order reproduces Stim's circuit exactly")
                # Validity: deterministic detectors (Stim raises otherwise) and a quiet noiseless run.
                circ.detector_error_model(decompose_errors=True)
                det, obs = circ.without_noise().compile_detector_sampler(seed=1).sample(
                    20, separate_observables=True)
                check(not det.any() and not obs.any(),
                      f"d={d} {basis} {name}: valid circuit (deterministic detectors, noiseless run silent)")
                g = fault_distance_graphlike(circ)
                results[(d, basis, name, "graphlike")] = g
                print(f"      graphlike fault distance d={d} basis={basis} {name}: {g}")
                if d in HYPER_DISTANCES:
                    h = fault_distance_hyper(circ)
                    results[(d, basis, name, "hyper")] = h
                    print(f"      search with hyperedges   d={d} basis={basis} {name}: {h}")

    print("\nSummary table (graphlike / with hyperedges):")
    for d in DISTANCES:
        for basis in ("z", "x"):
            cells = []
            for name in VARIANTS:
                g = results[(d, basis, name, "graphlike")]
                h = results.get((d, basis, name, "hyper"), "-")
                cells.append(f"{name}: {g}/{h}")
            print(f"  d={d} {basis}: " + "; ".join(cells))

    for d in DISTANCES:
        for basis in ("z", "x"):
            check(results[(d, basis, "standard", "graphlike")] == d, f"d={d} {basis}: Stim's order keeps distance d")
            if d in HYPER_DISTANCES:
                check(results[(d, basis, "standard", "hyper")] == d,
                      f"d={d} {basis}: Stim's order keeps distance d, hyperedges included")
        broken = {"z": "bad X order", "x": "bad Z order"}
        for basis in ("z", "x"):
            bad = results[(d, basis, broken[basis], "graphlike")]
            check(bad == (d + 1) // 2, f"d={d} {basis}: {broken[basis]} reduces the distance to (d+1)//2 = {(d+1)//2}")
            other = {"bad X order": "bad Z order", "bad Z order": "bad X order"}[broken[basis]]
            check(results[(d, basis, other, "graphlike")] == d,
                  f"d={d} {basis}: {other} (the hook along the other logical) leaves distance d")

    print("\nMonte Carlo illustration (Z basis, p = 0.001, rounds = d, PyMatching; no pass rule):")
    for d, shots in ((3, 200_000), (5, 200_000)):
        base = surface.memory_circuit(d, rounds=d, basis="z", p=P)
        for name in ("standard", "bad X order"):
            fails = logical_failures(reorder(base, VARIANTS[name]), shots, seed=2026 + d)
            print(f"  d={d} {name:12s}: {fails} failures in {shots} shots (rate {fails / shots:.2e})")

    print(f"\n{checks} checks. All checks passed.")


if __name__ == "__main__":
    main()
