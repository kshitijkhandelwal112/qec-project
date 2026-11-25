"""Checks for Chapter 17 (repeated syndrome extraction, detection events, the space-time picture, experiment E7.1).

Run from the repository root:  python docs/learning_companion/verification/verify_ch17.py
Read-only: imports the repository and Stim, reads results/phase7_detection_rates.csv and .json; writes nothing.
Exits 1 if a check fails. Deterministic (fixed seeds; sets printed sorted). Written BEFORE the chapter text (decision
L11): expected values are hand predictions, derived in the comments. Takes about half a minute.
"""

import collections
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
import stim
from scipy import stats as sps

from qec import stats, surface

bad = []
RESULTS = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def odd(q, n):
    """Chance that an odd number of n independent events of probability q happen."""
    return (1 - (1 - 2 * q) ** n) / 2


def measured_qubits(circuit):
    """Qubit (coordinate) of every measurement, in record order."""
    coords = surface.qubit_coordinates(circuit)
    out = []
    for ins in circuit.flattened():
        if ins.name in ("M", "MR", "MX", "MRX"):
            out += [coords[t.value] for t in ins.targets_copy()]
    return out


# ---------------------------------------------------------------- D.1 one noisy round is not enough
# Hand: with measurement flips q and perfect data, the chance that at least one of the 4 Z-check results of d = 3 is
# wrong is 1 - (1-q)^4; q = 0.01: 0.0394. If (0,4) alone reads 1, the lightest X error with that syndrome is X(1,5)
# (Chapter 16, Example 16.2), so a decoder trusting one round would CREATE the error X(1,5).
check("D.1 1 - (1 - 0.01)^4 = 0.0394 (4 dp)", round(1 - 0.99 ** 4, 4) == 0.0394, f"{1 - 0.99 ** 4:.6f}")

# ---------------------------------------------------------------- D.2 detectors from the raw measurements
# Hand formula (Z basis): s_t(c) = result of check c in round t (t = 0..r-1), m_q = final data result.
#   t = 0      : D = s_0(c)                         Z-type only
#   1..r-1     : D = s_t(c) xor s_{t-1}(c)          all checks
#   t = r      : D = xor_{q in c} m_q xor s_{r-1}(c)  Z-type only
# Observable: xor of m_q over the top row. Noiseless reference values are all 0, so Stim's detectors are exactly these
# XORs. (X basis: the same with the roles of the types swapped and the left column.) Prediction: equal on every shot.
for d, r, basis in ((3, 3, "z"), (5, 5, "z"), (3, 4, "x"), (5, 3, "x")):
    c = surface.memory_circuit(d, r, basis, p=0.01)
    L = surface.rotated_layout(d)
    first, other = (L.z_checks, L.x_checks) if basis == "z" else (L.x_checks, L.z_checks)
    mq = measured_qubits(c)
    n_meas = len(L.x_checks) + len(L.z_checks)
    shots = c.compile_sampler(seed=1700 + d + r).sample(2000).astype(np.uint8)
    det_stim, obs_stim = c.compile_m2d_converter().convert(measurements=shots.astype(bool), separate_observables=True)
    pos = {}   # (coordinate, round) -> record index; data results: (coordinate, "final")
    for i, q in enumerate(mq):
        if i < r * n_meas:
            pos[(q, i // n_meas)] = i
        else:
            pos[(q, "final")] = i
    table = surface.detector_table(c)
    mine = np.zeros((2000, len(table)), dtype=np.uint8)
    for k, (x, y, t) in enumerate(table):
        m = (x, y)
        if t == 0:
            assert m in first
            mine[:, k] = shots[:, pos[(m, 0)]]
        elif t < r:
            mine[:, k] = shots[:, pos[(m, t)]] ^ shots[:, pos[(m, t - 1)]]
        else:
            assert m in first
            v = shots[:, pos[(m, r - 1)]].copy()
            for q in first[m]:
                v ^= shots[:, pos[(q, "final")]]
            mine[:, k] = v
    logical = [q for q in L.data if (q[1] == 1 if basis == "z" else q[0] == 1)]
    o = np.zeros(2000, dtype=np.uint8)
    for q in logical:
        o ^= shots[:, pos[(q, "final")]]
    check(f"D.2 d = {d}, r = {r}, basis {basis}, p = 0.01: hand XOR formula = Stim's detectors and observable on 2000 "
          "shots", np.array_equal(mine, det_stim.astype(np.uint8)) and np.array_equal(o, obs_stim[:, 0].astype(np.uint8)),
          f"{int(mine.sum())} events")
    if (d, r, basis) == (3, 3, "z"):
        # syndrome history back from the detection events: Z checks s_t = xor_{u <= t} D_u(c)
        ok = True
        for m in first:
            cum = np.zeros(2000, dtype=np.uint8)
            for t in range(r):
                cum ^= mine[:, table.index((m[0], m[1], t))]
                ok &= np.array_equal(cum, shots[:, pos[(m, t)]])
        for m in other:   # X checks: s_t xor s_0 = xor_{1 <= u <= t} D_u
            cum = np.zeros(2000, dtype=np.uint8)
            for t in range(1, r):
                cum ^= mine[:, table.index((m[0], m[1], t))]
                ok &= np.array_equal(cum, shots[:, pos[(m, t)]] ^ shots[:, pos[(m, 0)]])
        check("D.2 d = 3: the Z-check history is the running XOR of its detection events; the X-check history is "
              "recovered up to its random first result", ok)
        first_x = shots[:, [pos[(m, 0)] for m in other]]
        noiseless = surface.memory_circuit(3, 3).compile_sampler(seed=5).sample(4000)
        nx = noiseless[:, [pos[(m, 0)] for m in other]].mean(axis=0)
        check("D.2 noiseless d = 3: first-round X-check results are fair coins (each mean within 0.04 of 1/2)",
              (abs(nx - 0.5) < 0.04).all(), f"{nx.round(3).tolist()}")

# ---------------------------------------------------------------- D.3 counts and time slices
for d, r in ((3, 1), (3, 3), (5, 5), (7, 3), (9, 9)):
    for basis in ("z", "x"):
        c = surface.memory_circuit(d, r, basis)
        got = surface.circuit_counts(c)
        want = surface.expected_counts(d, r)
        same = all(got[k] == want[k] for k in want)
        L = surface.rotated_layout(d)
        first = L.z_checks if basis == "z" else L.x_checks
        edge_slices = all((x, y) in first for x, y, t in surface.detector_table(c) if t in (0, r))
        check(f"D.3 d = {d}, r = {r}, basis {basis}: counts = expected_counts; detectors {want['detectors']}; slices "
              f"{want['detectors_per_slice'] if r < 4 else '...'}; slices 0 and r hold only the {'Z' if basis == 'z' else 'X'}-type checks",
              same and edge_slices)
check("D.3 d = 9, r = 9: 81 + 80 qubits, 720 detectors, 801 measurements (phase7 note, question 1)",
      (lambda e: (e["data_qubits"], e["measure_qubits"], e["detectors"], e["measurements"]) == (81, 80, 720, 801))(
          surface.expected_counts(9, 9)))

# ---------------------------------------------------------------- D.4 the space-time picture: single faults
# Circuit with three of Stim's settings on (gates off), d = 3, r = 3, Z basis. Each fault put in by hand.


def locations(circuit):
    """{(name, coordinate): [positions in order]} for single-qubit noise locations."""
    coords = surface.qubit_coordinates(circuit)
    out = collections.defaultdict(list)
    for position, name, qubits, p in surface.noise_locations(circuit):
        out[(name, coords[qubits[0]])].append(position)
    return out


def fired(circuit, faults):
    """Detectors (x, y, t) fired and observable flip when the listed faults [(position, coordinate, letter)] happen."""
    coords = surface.qubit_coordinates(circuit)
    index = {xy: q for q, xy in coords.items()}
    flat = circuit.flattened()
    out = stim.Circuit()
    for i, ins in enumerate(flat):
        hits = [(xy, letter) for position, xy, letter in faults if position == i]
        if ins.name in ("DEPOLARIZE1", "DEPOLARIZE2", "X_ERROR", "Z_ERROR", "Y_ERROR"):
            for xy, letter in hits:
                out.append(f"{letter}_ERROR", [index[xy]], 1.0)
            continue
        out.append(ins)
    det, obs = surface.run_once(out)
    table = surface.detector_table(circuit)
    return sorted(table[k] for k in np.nonzero(det)[0]), int(obs[0])


def arm(**kw):
    settings = {name: 0.0 for name in surface.NOISE_ARGUMENTS}
    settings.update(kw)
    return surface.memory_circuit(3, 3, "z", **settings)


c_data = arm(before_round_data_depolarization=0.01)
c_meas = arm(before_measure_flip_probability=0.01)
c_reset = arm(after_reset_flip_probability=0.01)
ld, lm, lr = locations(c_data), locations(c_meas), locations(c_reset)
check("D.4 data noise: 3 locations per data qubit (before rounds 1, 2, 3); measurement noise: 3 per measure qubit and "
      "1 per data qubit (final readout)",
      all(len(ld[("DEPOLARIZE1", q)]) == 3 for q in surface.rotated_layout(3).data)
      and len(lm[("X_ERROR", (2, 2))]) == 3 and len(lm[("X_ERROR", (3, 3))]) == 1)
print(f"     reset noise locations: measure qubit (2,2): {len(lr[('X_ERROR', (2, 2))])}, "
      f"data qubit (3,3): {len(lr[('X_ERROR', (3, 3))])}")
D = lambda q, k: ld[("DEPOLARIZE1", q)][k]
Mq = lambda q, k: lm[("X_ERROR", q)][k]
cases = [
    # (description, circuit, faults, predicted detectors, predicted observable flip)
    ("X on data (3,3) before round 2", c_data, [(D((3, 3), 1), (3, 3), "X")], [(2, 2, 1), (4, 4, 1)], 0),
    ("Z on data (3,3) before round 2", c_data, [(D((3, 3), 1), (3, 3), "Z")], [(2, 4, 1), (4, 2, 1)], 0),
    ("Y on data (3,3) before round 2", c_data, [(D((3, 3), 1), (3, 3), "Y")],
     [(2, 2, 1), (2, 4, 1), (4, 2, 1), (4, 4, 1)], 0),
    ("X on data (3,3) before round 1", c_data, [(D((3, 3), 0), (3, 3), "X")], [(2, 2, 0), (4, 4, 0)], 0),
    ("X on corner (1,1) before round 2", c_data, [(D((1, 1), 1), (1, 1), "X")], [(2, 2, 1)], 1),
    ("X on (1,5) before round 2 (phase7 note, question 2)", c_data, [(D((1, 5), 1), (1, 5), "X")], [(0, 4, 1)], 0),
    ("Z on data (3,3) before round 1", c_data, [(D((3, 3), 0), (3, 3), "Z")], [], 0),
    ("Z-check (2,2) result flipped in round 1", c_meas, [(Mq((2, 2), 0), (2, 2), "X")], [(2, 2, 0), (2, 2, 1)], 0),
    ("Z-check (2,2) result flipped in round 2", c_meas, [(Mq((2, 2), 1), (2, 2), "X")], [(2, 2, 1), (2, 2, 2)], 0),
    ("Z-check (2,2) result flipped in round 3", c_meas, [(Mq((2, 2), 2), (2, 2), "X")], [(2, 2, 2), (2, 2, 3)], 0),
    ("X-check (4,2) result flipped in round 1", c_meas, [(Mq((4, 2), 0), (4, 2), "X")], [(4, 2, 1)], 0),
    ("X-check (4,2) result flipped in round 2", c_meas, [(Mq((4, 2), 1), (4, 2), "X")], [(4, 2, 1), (4, 2, 2)], 0),
    ("X-check (4,2) result flipped in round 3", c_meas, [(Mq((4, 2), 2), (4, 2), "X")], [(4, 2, 2)], 0),
    ("final readout of (3,1) flipped", c_meas, [(Mq((3, 1), 0), (3, 1), "X")], [(2, 2, 3)], 1),
    ("final readout of (3,3) flipped", c_meas, [(Mq((3, 3), 0), (3, 3), "X")], [(2, 2, 3), (4, 4, 3)], 0),
    ("reset flip of data (3,3) at the start", c_reset, [(lr[("X_ERROR", (3, 3))][0], (3, 3), "X")],
     [(2, 2, 0), (4, 4, 0)], 0),
    ("reset flip of measure qubit (2,2) at the start", c_reset, [(lr[("X_ERROR", (2, 2))][0], (2, 2), "X")],
     [(2, 2, 0), (2, 2, 1)], 0),
    ("reset flip of measure qubit (2,2) after round 1", c_reset, [(lr[("X_ERROR", (2, 2))][1], (2, 2), "X")],
     [(2, 2, 1), (2, 2, 2)], 0),
    # Example 17.1: X on (3,3) before round 2 AND the (0,4) result flipped in round 3
    ("Example 17.1: X on (3,3) before round 2 + (0,4) flipped in round 3", arm(before_round_data_depolarization=0.01,
                                                                             before_measure_flip_probability=0.01), None,
     [(0, 4, 2), (0, 4, 3), (2, 2, 1), (4, 4, 1)], 0),
]
both = cases[-1][1]
lb = locations(both)
cases[-1] = cases[-1][:2] + ([(lb[("DEPOLARIZE1", (3, 3))][1], (3, 3), "X"), (lb[("X_ERROR", (0, 4))][2], (0, 4), "X")],) \
    + cases[-1][3:]
for desc, circ, faults, want_d, want_o in cases:
    got_d, got_o = fired(circ, faults)
    check(f"D.4 {desc}: fires {want_d}, observable {want_o}", (got_d, got_o) == (want_d, want_o),
          f"got {got_d}, {got_o}")
# cross-check of the hand inserter against the repository's with_fault for one case
pos0 = D((3, 3), 1)
det_r, obs_r = surface.run_once(surface.with_fault(c_data, pos0, (surface.qubit_coordinates(c_data).__class__(
    {v: k for k, v in surface.qubit_coordinates(c_data).items()})[(3, 3)],), "X"))
tab = surface.detector_table(c_data)
check("D.4 the same fault through surface.with_fault + run_once gives the same detectors",
      sorted(tab[k] for k in np.nonzero(det_r)[0]) == [(2, 2, 1), (4, 4, 1)])

# ---------------------------------------------------------------- D.4 decoding graphs of the phenomenological model
# 'twin' model (Phase 10): data X_ERROR(2p/3) and Z_ERROR(2p/3) before every round, every result flipped with p.
# Hand count for d = 3, r = 3 (chapter D.4):
#   Z-type graph: 7 distinct data symptom sets per slice x slices 0,1,2 = 21; Z-check flips rounds 1-3: 4 x 3 = 12
#   (time edges); final data flips: the same 7 sets at slice 3 = 7.  Total 40, of which 28 space-like, 12 time-like.
#   X-type graph: Z errors before round 1 fire nothing; before rounds 2, 3: 7 sets per slice = 14; X-check flips in
#   round 2: 4 time edges; flips in rounds 1 and 3 fire one detector each and MERGE with the single-detector data sets
#   (each X check has one: (1,1)->(2,0), (5,1)/(5,3)->(4,2), (1,3)/(1,5)->(2,4), (5,5)->(4,6)).  Total 14 + 4 = 18.
#   No mechanism touches both types; total 58; all have <= 2 detectors.
# 'dep' model (linked DEPOLARIZE1): additionally Y before rounds 2, 3 with symptoms = union; 9 distinct per slice
#   = 18 mixed mechanisms (corners 2 detectors, sides 3, centre 4: per slice 4, 4, 1).  Y before round 1 merges with X.
#   Total 76.


def classify(dem, ztype):
    """Return counts of mechanisms by (types touched, space/time/other) and their detector numbers."""
    coords = dem.get_detector_coordinates()
    out = collections.Counter()
    sizes = collections.Counter()
    for ins in dem.flattened():
        if ins.type != "error":
            continue
        dets = [t.val for t in ins.targets_copy() if t.is_relative_detector_id()]
        xyt = [tuple(int(v) for v in coords[k]) for k in dets]
        kinds = {"Z" if (x, y) in ztype else "X" for x, y, _ in xyt}
        key = "".join(sorted(kinds))
        if len(kinds) == 1:
            if len({t for _, _, t in xyt}) == 1:
                shape = "space"
            elif len(xyt) == 2 and xyt[0][:2] == xyt[1][:2] and abs(xyt[0][2] - xyt[1][2]) == 1:
                shape = "time"
            else:
                shape = "other"
        else:
            shape = "mixed"
        out[(key, shape)] += 1
        sizes[(key, len(dets))] += 1
    return out, sizes


L3 = surface.rotated_layout(3)
twin = surface.noise_model_circuit("twin", 3, 3, "z", 0.01)
dep = surface.noise_model_circuit("dep", 3, 3, "z", 0.01)
ct, st = classify(twin.detector_error_model(), L3.z_checks)
cd, sd = classify(dep.detector_error_model(), L3.z_checks)
print("     twin d=3 r=3:", sorted(ct.items()), "sizes", sorted(st.items()))
print("     dep  d=3 r=3:", sorted(cd.items()), "sizes", sorted(sd.items()))
check("D.4 twin model, d = 3, r = 3: Z-type graph 28 space + 12 time = 40; X-type graph 14 space + 4 time = 18; "
      "nothing mixed; 58 in all",
      ct == collections.Counter({("Z", "space"): 28, ("Z", "time"): 12, ("X", "space"): 14, ("X", "time"): 4}))
check("D.4 twin model: every mechanism fires 1 or 2 detectors", all(n <= 2 for _, n in st))
check("D.4 dep model, d = 3, r = 3: the same 58 plus 18 mixed (Y) mechanisms: 8 with 2 detectors, 8 with 3, 2 with 4",
      sum(cd.values()) == 76 and cd[("XZ", "mixed")] == 18
      and (sd[("XZ", 2)], sd[("XZ", 3)], sd[("XZ", 4)]) == (8, 8, 2))

# ---------------------------------------------------------------- D.6 E7.1: hand formulas
# data:    t < r: odd(2p/3, w);   t = r: 0
# measure: t = 0: p;  0 < t < r: odd(p, 2);  t = r: odd(p, w + 1)
# reset:   t = 0: odd(p, w + 1);  0 < t < r: odd(p, 2);  t = r: p


def formula(arm_name, p, t, w, r=3):
    if arm_name == "data":
        return 0.0 if t == r else odd(2 * p / 3, w)
    if arm_name == "measure":
        return p if t == 0 else (odd(p, 2) if t < r else odd(p, w + 1))
    if arm_name == "reset":
        return odd(p, w + 1) if t == 0 else (odd(p, 2) if t < r else p)
    raise ValueError(arm_name)


def dem_probabilities(circuit):
    """Exact detector probabilities from Stim's own error model: (1 - prod (1 - 2 p_e)) / 2 (independent route)."""
    keep = np.ones(circuit.num_detectors)
    for ins in circuit.detector_error_model().flattened():
        if ins.type != "error":
            continue
        pe = ins.args_copy()[0]
        for t in ins.targets_copy():
            if t.is_relative_detector_id():
                keep[t.val] *= 1 - 2 * pe
    return (1 - keep) / 2


ARM_SETTING = {"data": "before_round_data_depolarization", "measure": "before_measure_flip_probability",
               "reset": "after_reset_flip_probability", "gates": "after_clifford_depolarization"}
# Exact enumeration with the repository's own function equals the three formulas for every detector (d = 3, p = 0.01)
for a in ("data", "measure", "reset"):
    c = surface.memory_circuit(3, 3, "z", p=0.0, **{ARM_SETTING[a]: 0.01})
    ex = surface.detection_probabilities(c)
    L = surface.rotated_layout(3)
    weights = [len((L.x_checks | L.z_checks)[(x, y)]) for x, y, _ in surface.detector_table(c)]
    fo = [formula(a, 0.01, t, w) for (_, _, t), w in zip(surface.detector_table(c), weights)]
    check(f"D.6 arm {a}, d = 3, p = 0.01: formula = surface.detection_probabilities for all 24 detectors (1e-12)",
          np.allclose(ex, fo, rtol=0, atol=1e-12))

rows = list(csv.DictReader(open(RESULTS / "phase7_detection_rates.csv")))
check("D.6 E7.1 CSV: 240 points", len(rows) == 240)
circ_cache, dem_cache = {}, {}
max_formula_err, max_dem_err = 0.0, 0.0
for row in rows:
    a, d, p, t, w = row["arm"], int(row["distance"]), float(row["p"]), int(row["t"]), int(row["weight"])
    exp = float(row["expected"])
    if a in ("data", "measure", "reset"):
        max_formula_err = max(max_formula_err, abs(formula(a, p, t, w) - exp))
    key = (a, d, p)
    if key not in dem_cache:
        settings = {name: (p if a == "all" else 0.0) for name in surface.NOISE_ARGUMENTS}
        if a != "all":
            settings[ARM_SETTING[a]] = p
        circ_cache[key] = surface.memory_circuit(d, 3, "z", **settings)
        dem_cache[key] = dem_probabilities(circ_cache[key])
    k = int(row["detector"])
    assert surface.detector_table(circ_cache[key])[k] == (int(row["x"]), int(row["y"]), t)
    max_dem_err = max(max_dem_err, abs(dem_cache[key][k] - exp) / max(exp, 1e-300) if exp > 0 else abs(dem_cache[key][k]))
check("D.6 E7.1: every data/measure/reset prediction in the CSV equals the hand formula (abs. error < 1e-12)",
      max_formula_err < 1e-12, f"max {max_formula_err:.1e}")
check("D.6 E7.1: every prediction (all 240) equals Stim's own error model (rel. error < 1e-10)", max_dem_err < 1e-10,
      f"max {max_dem_err:.1e}")

# Per-arm summary table of the log, re-derived from the raw CSV (decision L24)
LOG = {  # arm, p: shots, events, largest |z|, smallest p-value, misses, random points, min pred, max pred
    ("data", 0.001): (11662520, 20213, 2.09, 0.040, 1, 20, "0", "0.002661"),
    ("data", 0.01): (2400000, 39182, 1.97, 0.051, 1, 20, "0", "0.02614"),
    ("measure", 0.001): (13077622, 23932, 2.03, 0.042, 1, 24, "0.001", "0.00498"),
    ("measure", 0.01): (2400000, 50857, 2.32, 0.020, 1, 24, "0.01", "0.04804"),
    ("reset", 0.001): (13077622, 23963, 2.66, 0.009, 1, 24, "0.001", "0.00498"),
    ("reset", 0.01): (2400000, 50916, 2.36, 0.018, 1, 24, "0.01", "0.04804"),
    ("gates", 0.001): (5738849, 24826, 1.94, 0.053, 0, 24, "0.001066", "0.01264"),
    ("gates", 0.01): (2400000, 146140, 1.95, 0.053, 0, 24, "0.01061", "0.1135"),
    ("all", 0.001): (2604605, 31492, 2.09, 0.038, 1, 24, "0.006365", "0.01911"),
    ("all", 0.01): (2400000, 265671, 1.72, 0.086, 0, 24, "0.06056", "0.1621"),
}


def sig(x, ref):
    """Round x the way the reference string is written (significant digits of the log)."""
    if ref == "0":
        return "0" if x == 0 else repr(x)
    digits = len(ref.split(".")[1]) if "." in ref else 0
    return f"{x:.{digits}f}"


all_ok, mismatch = True, []
pvals, misses_total, random_total = [], 0, 0
for (a, p), (shots, events, zmax, pmin, miss, nrand, lo, hi) in LOG.items():
    sel = [r for r in rows if r["arm"] == a and float(r["p"]) == p]
    n = [int(r["shots"]) for r in sel]
    k = [int(r["count"]) for r in sel]
    e = [float(r["expected"]) for r in sel]
    rand = [i for i in range(len(sel)) if 0 < e[i] < 1]
    z = [abs(k[i] - n[i] * e[i]) / math.sqrt(n[i] * e[i] * (1 - e[i])) for i in rand]
    pv = [float(sel[i]["p_value"]) for i in rand]
    ms = sum(1 for i in rand if sel[i]["inside_wilson"] == "False")
    got = (sum(n), sum(k), round(max(z), 2), round(min(pv), 3), ms, len(rand), sig(min(e), lo), sig(max(e), hi))
    want = (shots, events, zmax, pmin, miss, nrand, lo, hi)
    if got != want or len(sel) != 24:
        all_ok = False
        mismatch.append((a, p, got, want))
    pvals += pv
    misses_total += ms
    random_total += len(rand)
check("D.6 E7.1 log table (10 rows: shots, events, largest |z|, smallest p-value, misses, prediction range) = CSV",
      all_ok, str(mismatch) if mismatch else "")
zero = [r for r in rows if float(r["expected"]) == 0.0]
check("D.6 E7.1: the 8 never-firing points fired 0 times in 8 x 100,000 shots",
      len(zero) == 8 and all(int(r["count"]) == 0 and int(r["shots"]) == 100000 for r in zero))
tot = sum(int(r["shots"]) for r in rows)
tail = 1 - sps.binom.cdf(6, random_total, 0.05)
check("D.6 E7.1: 58,161,218 shots; smallest p-value 0.0090 > 0.01/240 = 4.2e-5; 7 of 232 intervals miss; "
      "11.6 expected; P(>= 7 misses) = 0.95",
      tot == 58161218 and round(min(pvals), 4) == 0.0090 and misses_total == 7 and random_total == 232
      and round(232 * 0.05, 1) == 11.6 and round(tail, 2) == 0.95, f"P(>=7) = {tail:.4f}")
check("D.6 E7.1: the repository's binomial_tail gives the same P(>= 7 misses)",
      abs(stats.binomial_tail(7, 232, 0.05) - tail) < 1e-9)
# p-values and Wilson intervals recomputed independently (scipy) for every random point
pv_err, wil_err = 0.0, 0.0
for r in rows:
    e = float(r["expected"])
    if not 0 < e < 1:
        continue
    n, k = int(r["shots"]), int(r["count"])
    pv = min(1.0, 2 * min(sps.binom.cdf(k, n, e), sps.binom.sf(k - 1, n, e)))
    pv_err = max(pv_err, abs(pv - float(r["p_value"])) / float(r["p_value"]))
    zz = 1.959963984540054
    ph = k / n
    centre = (ph + zz * zz / (2 * n)) / (1 + zz * zz / n)
    half = zz * math.sqrt(ph * (1 - ph) / n + zz * zz / (4 * n * n)) / (1 + zz * zz / n)
    wil_err = max(wil_err, abs(centre - half - float(r["wilson_low"])), abs(centre + half - float(r["wilson_high"])))
check("D.6 E7.1: all 232 p-values (scipy, rel. 1e-6) and Wilson intervals (own formula, abs. 1e-12) reproduced",
      pv_err < 1e-6 and wil_err < 1e-12, f"p {pv_err:.1e}, Wilson {wil_err:.1e}")

# Phase 7 note example: d = 5, data arm, p = 0.01, detector (2,2,1): 2607 of 100,000; 0.02510 .. 0.02708; odd(2p/3,4)
row = next(r for r in rows if r["arm"] == "data" and r["distance"] == "5" and r["p"] == "0.01"
           and (r["x"], r["y"], r["t"]) == ("2", "2", "1"))
check("D.6 phase7 note example: d = 5 (2,2,1), data arm p = 0.01: 2607/100000, Wilson 0.02510..0.02708, "
      "prediction 0.026138",
      (int(row["count"]), int(row["shots"])) == (2607, 100000) and f"{float(row['wilson_low']):.5f}" == "0.02510"
      and f"{float(row['wilson_high']):.5f}" == "0.02708" and f"{odd(0.02 / 3, 4):.6f}" == "0.026138")

# JSON: exact probabilities with all four settings (mean, smallest, largest) against the DEM route
info = json.load(open(RESULTS / "phase7_detection_rates.json"))
ok = True
for entry in info["exact_detection_probability_all_four"]:
    pr = dem_probabilities(surface.memory_circuit(entry["distance"], entry["rounds"], "z", p=entry["p"]))
    ok &= (len(pr) == entry["detectors"] and abs(pr.mean() - entry["mean"]) < 1e-12
           and abs(pr.min() - entry["smallest"]) < 1e-12 and abs(pr.max() - entry["largest"]) < 1e-12)
check("D.6 E7.1 JSON: mean/smallest/largest exact probabilities (4 circuits) = Stim's error model (1e-12)", ok)
# Phase 7 note table: average / first X-type square t=1 / first Z-type square t=1 (4 dp), and events per shot
NOTE = {(3, 0.001): ("0.0123", "0.0181", "0.0155"), (5, 0.001): ("0.0140", "0.0191", "0.0155"),
        (5, 0.01): ("0.1231", "0.1621", "0.1358")}
ok, shown = True, []
for (d, p), want in NOTE.items():
    c = surface.memory_circuit(d, 3, "z", p=p)
    pr = dem_probabilities(c)
    tab = surface.detector_table(c)
    L = surface.rotated_layout(d)
    xs = next(i for i, (x, y, t) in enumerate(tab) if t == 1 and len(L.x_checks.get((x, y), ())) == 4)
    zs = next(i for i, (x, y, t) in enumerate(tab) if t == 1 and len(L.z_checks.get((x, y), ())) == 4)
    got = (f"{pr.mean():.4f}", f"{pr[xs]:.4f}", f"{pr[zs]:.4f}")
    shown.append((d, p, tab[xs], tab[zs], got))
    ok &= got == want
check("D.6 phase7 note table of exact values (average, X-type square, Z-type square at t = 1)", ok, str(shown))
pr5 = dem_probabilities(surface.memory_circuit(5, 3, "z", p=0.001))
pr5b = dem_probabilities(surface.memory_circuit(5, 3, "z", p=0.01))
check("D.6 expected detection events per shot, d = 5, r = 3: 72 x mean = 1.01 (p = 0.001) and 8.86 (p = 0.01)",
      f"{pr5.sum():.2f}" == "1.01" and f"{pr5b.sum():.2f}" == "8.86", f"{pr5.sum():.4f}, {pr5b.sum():.4f}")

# ---------------------------------------------------------------- D.6 why X-type squares fire more often (gates only)
# Hand (DERIVED): an X-type measure qubit has two H gates per round, each followed by DEPOLARIZE1(p). After the first H
# (ancilla in |+>) a Z or Y flips the result (X is copied onto the four data qubits = the check itself, harmless);
# after the second H an X or Y flips it. 2 rounds feed a t = 1 detector: 4 locations x 2p/3 = 8p/3 = 0.002667 at
# p = 0.001 to first order. Prediction (from the scratchpad exploration, re-checked here): for checks in the interior of
# d = 7 the contributions of their own CNOTs and of neighbouring CNOTs are equal for both types, so the first-order gap
# is exactly 8p/3; the phase7 note's pair (4,2) vs (2,2) at d = 5 differs also by position (neighbouring CNOT faults
# 0.005867 vs 0.0048), which is the "unexplained" ~0.001.


def first_order(circuit, wanted):
    """First-order contribution (sum over single faults of their probability) to each wanted detector, by source."""
    coords = surface.qubit_coordinates(circuit)
    tab = surface.detector_table(circuit)
    idx = {w: tab.index((w[0], w[1], 1)) for w in wanted}
    out = collections.defaultdict(float)
    for position, name, qubits, p in surface.noise_locations(circuit):
        if not any(max(abs(coords[q][0] - w[0]), abs(coords[q][1] - w[1])) <= 4 for w in wanted for q in qubits):
            continue   # faults farther away cannot reach a t = 1 detector in one round of four CNOT layers
        for letters, chance in surface.fault_paulis(name, p).items():
            det, _ = surface.run_once(surface.with_fault(circuit, position, qubits, letters))
            for w, k in idx.items():
                if det[k]:
                    src = "H" if name == "DEPOLARIZE1" else ("own" if w in [coords[q] for q in qubits] else "other")
                    out[(w, src)] += chance
    return out


P = 0.001
g5 = first_order(surface.memory_circuit(5, 3, "z", p=0.0, after_clifford_depolarization=P), [(4, 2), (2, 2)])
g7 = first_order(surface.memory_circuit(7, 3, "z", p=0.0, after_clifford_depolarization=P), [(6, 4), (6, 6)])
f = lambda g, w: tuple(round(g[(w, s)] / (P / 15)) for s in ("H", "own", "other"))   # in units of p/15
print("     first order, units of p/15 (H, own CNOTs, other CNOTs):",
      {"d5 X(4,2)": f(g5, (4, 2)), "d5 Z(2,2)": f(g5, (2, 2)), "d7 X(6,4)": f(g7, (6, 4)), "d7 Z(6,6)": f(g7, (6, 6))})
check("D.6 gates only, p = 0.001: the H term of an X-type square is 8p/3 = 40 p/15 at first order; Z-type squares have none",
      f(g5, (4, 2))[0] == 40 and f(g5, (2, 2))[0] == 0 and f(g7, (6, 4))[0] == 40 and f(g7, (6, 6))[0] == 0)
check("D.6 interior of d = 7: X(6,4) and Z(6,6) get the same own-CNOT and other-CNOT terms, so the gap is the H term only",
      f(g7, (6, 4))[1:] == f(g7, (6, 6))[1:])
check("D.6 d = 5 pair of the phase7 note: own-CNOT terms equal (64 p/15); other-CNOT terms 88 vs 72 p/15 -> extra 16 p/15 "
      "= 0.00107 from position", f(g5, (4, 2))[1] == f(g5, (2, 2))[1] == 64 and (f(g5, (4, 2))[2], f(g5, (2, 2))[2]) == (88, 72))
g3 = first_order(surface.memory_circuit(3, 3, "z", p=0.0, after_clifford_depolarization=P), [(4, 2), (2, 2)])
ex3 = surface.detection_probabilities(surface.memory_circuit(3, 3, "z", p=0.0, after_clifford_depolarization=P))
tab3 = surface.detector_table(surface.memory_circuit(3, 3, "z"))
gap3 = ex3[tab3.index((4, 2, 1))] - ex3[tab3.index((2, 2, 1))]
check("D.6 d = 3 (gates only, p = 0.001): X(4,2) and Z(2,2) differ only by the H term: (40, 64, 72) vs (0, 64, 72) p/15; "
      "exact gap 0.0026", (f(g3, (4, 2)), f(g3, (2, 2))) == ((40, 64, 72), (0, 64, 72)) and f"{gap3:.4f}" == "0.0026",
      f"exact gap {gap3:.6f}")
ex5 = surface.detection_probabilities(surface.memory_circuit(5, 3, "z", p=0.0, after_clifford_depolarization=P))
tab5 = surface.detector_table(surface.memory_circuit(5, 3, "z"))
gap = ex5[tab5.index((4, 2, 1))] - ex5[tab5.index((2, 2, 1))]
check("D.6 exact gap at d = 5 (gates only, p = 0.001) is 0.0037 (phase7 note), first-order gap 56 p/15 = 0.00373",
      f"{gap:.4f}" == "0.0037", f"{gap:.6f}")

# ---------------------------------------------------------------- exercises
# (First version compared two floats with ==; 1 - (1-2p)^2)/2 and 2p(1-p) differ in the last bit. Fixed: tolerance.)
check("Ex 17.4 measurement flips only, p = 0.01: middle-slice detector fires with 2p(1-p) = 0.0198", abs(odd(0.01, 2) - 2 * 0.01 * 0.99) < 1e-15
      and f"{odd(0.01, 2):.4f}" == "0.0198")
check("Ex 17.5 reset arm, t = 0, p = 0.001: weight 2 -> odd(p,3) = 0.002994; weight 4 -> odd(p,5) = 0.004980",
      f"{odd(0.001, 3):.6f}" == "0.002994" and f"{odd(0.001, 5):.6f}" == "0.004980")
row173 = next(r for r in rows if r["arm"] == "measure" and r["p"] == "0.01" and r["distance"] == "5" and r["t"] == "3"
              and r["weight"] == "4")
check("Example 17.3: ceil(1000 / odd(0.01, 5)) = 20817 -> clamped to 100,000; CSV row d = 5 (2,2,3): 100,000 shots, 4,732 events",
      math.ceil(1000 / odd(0.01, 5)) == 20817 and (row173["x"], row173["y"], row173["shots"], row173["count"]) == ("2", "2", "100000", "4732"))
check("Example 17.3: measure arm, p = 0.01, t = 3, weight 4: odd(p, 5) = 0.04804",
      f"{odd(0.01, 5):.5f}" == "0.04804" and any(r["arm"] == "measure" and r["p"] == "0.01" and r["t"] == "3"
                                                 and r["weight"] == "4" and abs(float(r["expected"]) - odd(0.01, 5)) < 1e-15
                                                 for r in rows))

# Ex 17.10 worked row: the Example 17.3 row, by hand
n, k, e = 100000, 4732, odd(0.01, 5)
zval = (k - n * e) / math.sqrt(n * e * (1 - e))
pv = min(1.0, 2 * min(sps.binom.cdf(k, n, e), sps.binom.sf(k - 1, n, e)))
print(f"     Ex 17.10 row: rate {k / n:.5f}, z {zval:.3f}, p-value {pv:.4f}, Wilson [{float(row173['wilson_low']):.5f}, "
      f"{float(row173['wilson_high']):.5f}], disagrees {row173['disagrees']}")
check("Ex 17.10 the Example 17.3 row: z = -1.06, p-value 0.29 (> 4.2e-5, agrees), interval contains the prediction",
      f"{zval:.2f}" == "-1.06" and f"{pv:.2f}" == "0.29" and row173["disagrees"] == "False" and row173["inside_wilson"] == "True")
# Ex 17.11 example: d = 5, X on the centre (5,5) before round 2 -> Z checks (4,4), (6,6) in slice 1
c5 = surface.memory_circuit(5, 3, "z", p=0.0, before_round_data_depolarization=0.01)
l5 = locations(c5)
check("Ex 17.11 d = 5: X on (5,5) before round 2 fires (4,4,1), (6,6,1); no observable flip",
      fired(c5, [(l5[("DEPOLARIZE1", (5, 5))][1], (5, 5), "X")]) == ([(4, 4, 1), (6, 6, 1)], 0))

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
