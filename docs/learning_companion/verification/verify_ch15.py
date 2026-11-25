"""Checks for Chapter 15 (Stim's language: circuits, noise, detectors, observables, detector error models).

Run from the repository root:  python docs/learning_companion/verification/verify_ch15.py
Read-only: imports the repository and Stim; writes nothing. Exits 1 if a check fails. Deterministic (fixed seeds).
Written BEFORE the chapter text (decision L11): expected values are hand predictions, derived in the comments.
"""

import math
import sys

import numpy as np
import stim

from qec import decoders, stats, surface

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def rep_circuit(p=0.0, q=0.0):
    """Distance-3 repetition-code memory (bit flips), two rounds. Data 0,1,2; ancillas 3 (Z0Z1), 4 (Z1Z2).

    Measurement record m0..m6: round 1 MR 3 4 -> m0, m1; round 2 -> m2, m3; final M 0 1 2 -> m4, m5, m6.
    """
    text = f"""
R 0 1 2 3 4
TICK
X_ERROR({p}) 0 1 2
CX 0 3 1 3 1 4 2 4
X_ERROR({q}) 3 4
MR 3 4
DETECTOR rec[-2]
DETECTOR rec[-1]
TICK
X_ERROR({p}) 0 1 2
CX 0 3 1 3 1 4 2 4
X_ERROR({q}) 3 4
MR 3 4
DETECTOR rec[-2] rec[-4]
DETECTOR rec[-1] rec[-3]
M 0 1 2
DETECTOR rec[-3] rec[-2] rec[-5]
DETECTOR rec[-2] rec[-1] rec[-4]
OBSERVABLE_INCLUDE(0) rec[-3]
"""
    return stim.Circuit(text)


# ---------------------------------------------------------------- D.1-D.3 the small circuit
c0 = rep_circuit()
check("D.1 repetition circuit: 5 qubits, 7 measurements, 6 detectors, 1 observable",
      (c0.num_qubits, c0.num_measurements, c0.num_detectors, c0.num_observables) == (5, 7, 6, 1))
det, obs = c0.compile_detector_sampler(seed=1).sample(100, separate_observables=True)
check("D.3 noiseless: every detector and the observable are 0 in every shot", not det.any() and not obs.any())
meas = c0.compile_sampler(seed=1).sample(10)
check("D.2 noiseless raw measurements are all 0 too (data start in |000>)", not meas.any())
# with the data starting in |111> (X on all data after reset), raw measurements are 1 but detectors stay 0
c1 = stim.Circuit("R 0 1 2 3 4\nX 0 1 2\n") + rep_circuit()[1:]
meas1 = c1.compile_sampler(seed=1).sample(4)
d1, o1 = c1.compile_detector_sampler(seed=1).sample(4, separate_observables=True)
check("D.3 storing |111>: data measurements read 1, observable reads 1 raw, but detectors 0 and the observable "
      "FLIP (relative to the noiseless circuit) is 0",
      (meas1[:, 4:] == 1).all() and not d1.any() and not o1.any())


def effect(error_text_before, position_text):
    """Detectors and observable flipped by inserting one error instruction after line `position_text`."""
    lines = str(rep_circuit()).split("\n")
    out, done = [], False
    for ln in lines:
        out.append(ln)
        if not done and ln.strip() == position_text:
            out.append(error_text_before)
            done = True
    assert done, position_text
    c = stim.Circuit("\n".join(out))
    d, o = c.compile_detector_sampler(seed=0).sample(1, separate_observables=True)
    return tuple(int(i) for i in np.nonzero(d[0])[0]), tuple(int(i) for i in np.nonzero(o[0])[0])


# Hand predictions (comments give the derivation)
#  X on data 0 before round 1 CX: m0, m2, m4 flip -> D0 = m0 = 1; D2 = m2+m0 = 0; D4 = m4+m5+m2 = 0; L0 = m4 = 1
#  X on data 1 before round 1: m0, m1, m2, m3 flip, m5 -> D0, D1 fire; D2 = D3 = 0; D4 = m4+m5+m2 = 0+1+1 = 0; D5 = 0
#  X on data 2 before round 1: D1 only
#  X on ancilla 3 before round-1 MR (measurement error): m0 -> D0 and D2 (= m2 + m0)
#  X on ancilla 3 before round-2 MR: m2 -> D2 and D4
#  X on data 0 before round 2: m2, m4 -> D2 (m2+m0), D4 = m4+m5+m2 = 0, L0
first_tick = "TICK"
check("D.3 X on data 0 before round 1 -> D0 and L0", effect("X_ERROR(1) 0", "TICK") == ((0,), (0,)))
check("D.3 X on data 1 before round 1 -> D0, D1", effect("X_ERROR(1) 1", "TICK") == ((0, 1), ()))
check("D.3 X on data 2 before round 1 -> D1", effect("X_ERROR(1) 2", "TICK") == ((1,), ()))
lines = str(rep_circuit()).split("\n")
mr_lines = [i for i, l in enumerate(lines) if l.startswith("MR")]


def effect_at(index, err):
    out = lines[:index] + [err] + lines[index:]
    c = stim.Circuit("\n".join(out))
    d, o = c.compile_detector_sampler(seed=0).sample(1, separate_observables=True)
    return tuple(int(i) for i in np.nonzero(d[0])[0]), tuple(int(i) for i in np.nonzero(o[0])[0])


check("D.3 measurement error on ancilla 3 in round 1 -> D0, D2 (a pair in time)", effect_at(mr_lines[0], "X_ERROR(1) 3") == ((0, 2), ()))
check("D.3 measurement error on ancilla 3 in round 2 -> D2, D4", effect_at(mr_lines[1], "X_ERROR(1) 3") == ((2, 4), ()))
check("D.3 measurement error on ancilla 4 in round 2 -> D3, D5", effect_at(mr_lines[1], "X_ERROR(1) 4") == ((3, 5), ()))
tick2 = [i for i, l in enumerate(lines) if l == "TICK"][1]
check("D.3 X on data 0 before round 2 -> D2 and L0", effect_at(tick2 + 1, "X_ERROR(1) 0") == ((2,), (0,)))
check("D.3 Z on data 1 (phase flip) is invisible: no detector, no observable", effect_at(tick2 + 1, "Z_ERROR(1) 1") == ((), ()))

# ---------------------------------------------------------------- D.5 the detector error model
p, q = 0.01, 0.02
dem = rep_circuit(p, q).detector_error_model()
print("     DEM of the repetition circuit (p = 0.01 data, q = 0.02 measurement):")
for line in str(dem).split("\n"):
    print("       ", line)
errors = []
for ins in dem.flattened():
    if ins.type == "error":
        dets = tuple(sorted(t.val for t in ins.targets_copy() if t.is_relative_detector_id()))
        obs_ = tuple(sorted(t.val for t in ins.targets_copy() if t.is_logical_observable_id()))
        errors.append((round(ins.args_copy()[0], 12), dets, obs_))
predicted = {
    (p, (0,), (0,)), (p, (0, 1), ()), (p, (1,), ()),            # round 1 data
    (p, (2,), (0,)), (p, (2, 3), ()), (p, (3,), ()),            # round 2 data
    (q, (0, 2), ()), (q, (1, 3), ()), (q, (2, 4), ()), (q, (3, 5), ()),   # measurement errors
}
check("D.5 DEM = the 10 hand-derived mechanisms (6 data, 4 measurement) with probabilities p, q",
      set(errors) == predicted and len(errors) == 10, str(sorted(errors)))
check("D.5 every mechanism fires at most 2 detectors (graph-like)", all(len(d) <= 2 for _, d, _ in errors))
fl = decoders.fault_list(rep_circuit(p, q))
check("D.5 decoders.fault_list reads the same 10 mechanisms (probabilities and detector rows)",
      len(fl[0]) == 10 and sorted(round(x, 12) for x in fl[0]) == sorted(e[0] for e in errors)
      and fl[1].shape == (10, 6) and fl[2].shape == (10, 1))
# Merging: two independent X_ERROR(p) on data 0 in a row -> one mechanism with 2p(1-p)
lines_m = lines[:]
i_err = [i for i, l in enumerate(lines_m) if l.startswith("X_ERROR")][0]
cm = stim.Circuit("\n".join(lines_m[:i_err + 1] + [f"X_ERROR({p}) 0"] + lines_m[i_err + 1:]).replace("X_ERROR(0)", f"X_ERROR({p})"))
dm = cm.detector_error_model()
pm = [ins.args_copy()[0] for ins in dm.flattened() if ins.type == "error"
      and sorted(t.val for t in ins.targets_copy() if t.is_relative_detector_id()) == [0]
      and any(t.is_logical_observable_id() for t in ins.targets_copy())]
check("D.5 two independent X_ERROR(p) with the same effect merge into one mechanism of probability 2p(1-p) = 0.0198",
      len(pm) == 1 and abs(pm[0] - 2 * p * (1 - p)) < 1e-12, str(pm))
# DEPOLARIZE1(r) on a data qubit of the repetition code: X and Y have the same symptoms; Z none
r = 0.03
cd = stim.Circuit(str(rep_circuit()).replace("X_ERROR(0) 0 1 2\nCX 0 3 1 3 1 4 2 4\nX_ERROR(0) 3 4\nMR 3 4\nDETECTOR rec[-2]\n",
                                             f"DEPOLARIZE1({r}) 0\nCX 0 3 1 3 1 4 2 4\nMR 3 4\nDETECTOR rec[-2]\n", 1))
dd = cd.detector_error_model()
pd = [ins.args_copy()[0] for ins in dd.flattened() if ins.type == "error"]
check("D.5 DEPOLARIZE1(0.03) on data 0: one mechanism (D0, L0) with probability 2r/3 = 0.02 (X or Y; Z invisible)",
      len(pd) == 1 and abs(pd[0] - 2 * r / 3) < 1e-12, str(pd))

# ---------------------------------------------------------------- D.4 sampling vs exact detector probabilities
circ = rep_circuit(p, q)
exact = surface.detection_probabilities(circ)
# By hand: D0 is touched by X0 r1 (p), X1 r1 (p), meas q3 r1 (q): P = (1 - (1-2p)^2 (1-2q)) / 2
hand_D0 = (1 - (1 - 2 * p) ** 2 * (1 - 2 * q)) / 2
# D2 touched by: X0 r2 (p), X1 r2 (p), meas q3 r1 (q), meas q3 r2 (q)
hand_D2 = (1 - (1 - 2 * p) ** 2 * (1 - 2 * q) ** 2) / 2
# D4 touched by: meas q3 r2 (q) only
hand_D4 = q
check("D.4 exact firing probabilities by hand: D0 = 0.039008, D2 = 0.057448, D4 = 0.02 (= surface.detection_probabilities)",
      abs(exact[0] - hand_D0) < 1e-12 and abs(exact[2] - hand_D2) < 1e-12 and abs(exact[4] - hand_D4) < 1e-12
      and abs(hand_D0 - 0.039008) < 1e-6 and abs(hand_D2 - 0.057448) < 1e-6, f"{hand_D0:.6f} {hand_D2:.6f}")
shots = 1_000_000
counts = surface.count_detection_events(circ, shots, seed=20261129)
ok = True
pvals = []
for k in range(6):
    lo, hi = stats.wilson_interval(int(counts[k]), shots)
    pv = stats.binomial_two_sided_p_value(int(counts[k]), shots, float(exact[k]))
    pvals.append(pv)
    ok &= pv > 0.01 / 6
print("     sampled firing rates (1e6 shots, seed 20261129):", [round(c / shots, 5) for c in counts])
print("     exact:", [round(float(e), 5) for e in exact], " p-values:", [round(v, 3) for v in pvals])
check("D.4 sampled rates agree with the exact ones (no p-value below 0.01/6; rule fixed before running)", ok)
d_, o_ = surface.sample_detectors(circ, 1000, seed=3)
check("D.4 sample_detectors returns (shots x 6) detectors and (shots x 1) observables, booleans",
      d_.shape == (1000, 6) and o_.shape == (1000, 1) and d_.dtype == np.bool_)

# ---------------------------------------------------------------- D.6-D.7 the generated surface-code circuit
g = surface.memory_circuit(3, 3, "z", p=0.001)
cnt = surface.circuit_counts(g)
print("     circuit_counts(d=3, r=3, z, p=0.001):", cnt)
check("D.7 d = 3, r = 3: 9 data + 8 measure = 17 qubits used; 33 measurements; 24 detectors; 1 observable",
      (cnt["data_qubits"], cnt["measure_qubits"], cnt["qubits"], cnt["measurements"], cnt["detectors"], cnt["observables"])
      == (9, 8, 17, 33, 24, 1))
check("D.7 detectors per time slice 4, 8, 8, 4 (first round and final readout: Z-type checks only)",
      cnt["detectors_per_slice"] == [4, 8, 8, 4])
check("D.7 Stim's num_qubits = 26 (qubit indices are not contiguous)", cnt["stim_num_qubits"] == 26, str(cnt["stim_num_qubits"]))
text = str(g)
names = {ins.name for ins in g.flattened()}
check("D.7 instructions present: QUBIT_COORDS R X_ERROR TICK DEPOLARIZE1 H CX DEPOLARIZE2 MR DETECTOR M OBSERVABLE_INCLUDE",
      {"QUBIT_COORDS", "R", "X_ERROR", "TICK", "DEPOLARIZE1", "H", "CX", "DEPOLARIZE2", "MR", "DETECTOR",
       "M", "OBSERVABLE_INCLUDE"} <= names, str(sorted(names)))
check("D.7 SHIFT_COORDS(0, 0, 1) appears in the text, inside the REPEAT block (flattened() applies it and drops it)",
      "SHIFT_COORDS(0, 0, 1)" in text and "SHIFT_COORDS" not in names)
check("D.7 the middle rounds are a REPEAT block of r - 1 = 2", "REPEAT 2 {" in text)
check("D.7 noiseless generated circuit: no detection events", not surface.sample_detectors(surface.memory_circuit(3, 3, "z"), 200, 1)[0].any())
for d_, r_ in ((5, 5), (7, 7), (3, 1), (5, 2)):
    cc = surface.circuit_counts(surface.memory_circuit(d_, r_, "z", p=0.001))
    ok = cc["detectors"] == r_ * (d_ * d_ - 1) and cc["measurements"] == r_ * (d_ * d_ - 1) + d_ * d_ and cc["qubits"] == 2 * d_ * d_ - 1
    check(f"D.7 d = {d_}, r = {r_}: detectors r(d^2-1) = {r_ * (d_ * d_ - 1)}, measurements r(d^2-1)+d^2, qubits 2d^2-1", ok, str(cc["detectors"]))
gx = surface.memory_circuit(3, 3, "x", p=0.001)
check("D.7 X basis: also 24 detectors and 1 observable", (gx.num_detectors, gx.num_observables) == (24, 1))
dt = surface.detector_table(g)
check("D.7 detector coordinates are (x, y, t) with t = 0..3", sorted({t for _, _, t in dt}) == [0, 1, 2, 3] and len(dt) == 24)

# decompose_errors
dem_raw = g.detector_error_model()
dem_dec = g.detector_error_model(decompose_errors=True)


def n_dets(ins):
    return sum(1 for t in ins.targets_copy() if t.is_relative_detector_id())


raw_errs = [ins for ins in dem_raw.flattened() if ins.type == "error"]
big = [ins for ins in raw_errs if n_dets(ins) > 2]
dec_errs = [ins for ins in dem_dec.flattened() if ins.type == "error"]


def components(ins):
    comps, cur = [], []
    for t in ins.targets_copy():
        if t.is_separator():
            comps.append(cur)
            cur = []
        else:
            cur.append(t)
    comps.append(cur)
    return comps


max_comp = max(sum(1 for t in comp if t.is_relative_detector_id()) for ins in dec_errs for comp in components(ins))
print(f"     surface d=3 r=3 p=0.001: {len(raw_errs)} mechanisms, {len(big)} fire more than 2 detectors; "
      f"after decompose_errors every component has <= {max_comp} detectors")
check("D.6 the generated surface-code DEM has mechanisms with more than 2 detectors", len(big) > 0)
check("D.6 decompose_errors=True splits every mechanism into components with at most 2 detectors", max_comp <= 2)
check("D.6 entry counts: 219 without decomposition, 286 with (observed; the number of entries is not preserved)",
      (len(raw_errs), len(dec_errs)) == (219, 286), f"{len(raw_errs)} {len(dec_errs)}")
yerr = None
# A Y error on a central data qubit in the middle of the circuit: symptoms of both X- and Z-type checks
coords = surface.qubit_coordinates(g)
centre = [k for k, v in coords.items() if v == (3, 3)][0]
gl = str(g.without_noise()).split("\n")
pos = [i for i, l in enumerate(gl) if l.startswith("REPEAT")][0]          # between round 1 and round 2
cy = stim.Circuit("\n".join(gl[:pos] + [f"Y_ERROR(1) {centre}"] + gl[pos:]))
dy, oy = cy.compile_detector_sampler(seed=0).sample(1, separate_observables=True)
fired = np.nonzero(dy[0])[0]
check("D.6 a Y error on the centre data qubit (3,3) between rounds 1 and 2 fires 4 detectors at t = 1: Z-type (2,2), (4,4); X-type (2,4), (4,2)",
      sorted(dt[i] for i in fired) == [(2, 2, 1), (2, 4, 1), (4, 2, 1), (4, 4, 1)], str([dt[i] for i in fired]))
gz = "\n".join(gl[:pos] + [f"Z_ERROR(1) {centre}"] + gl[pos:])
dz = stim.Circuit(gz).compile_detector_sampler(seed=0).sample(1)[0]
check("D.6 the same place, a Z error alone: only the two X-type detectors (2,4,1), (4,2,1)",
      sorted(dt[i] for i in np.nonzero(dz)[0]) == [(2, 4, 1), (4, 2, 1)])
check("D.6 timing matters: a Y error before round 1 fires only the two Z-type detectors at t = 0 (X-type checks have no t = 0 detectors)",
      sorted(dt[i] for i in np.nonzero(stim.Circuit("\n".join(gl[:18] + [f"Y_ERROR(1) {centre}"] + gl[18:])).compile_detector_sampler(seed=0).sample(1)[0])[0]) == [(2, 2, 0), (4, 4, 0)])

# ---------------------------------------------------------------- examples and exercises added with the text
import itertools
mechs = [(frozenset(d), frozenset(o)) for _, d, o in errors]
target = (frozenset({0, 2}), frozenset())
expl = []
for k in (1, 2):
    for combo in itertools.combinations(range(len(mechs)), k):
        dd, oo = frozenset(), frozenset()
        for i in combo:
            dd ^= mechs[i][0]
            oo ^= mechs[i][1]
        if (dd, oo) == target or (dd == target[0]):
            expl.append(sorted((tuple(sorted(mechs[i][0])), tuple(sorted(mechs[i][1]))) for i in combo))
check("Example 15.3 events {D0, D2}: explanations with <= 2 mechanisms are exactly 'D0 D2' and 'D0 L0' + 'D2 L0' (no net flip)",
      sorted(expl) == sorted([[((0, 2), ())], [((0,), (0,)), ((2,), (0,))]]), str(expl))
check("Example 15.4 d = 11, r = 11: 1320 detectors, 1441 measurements",
      surface.circuit_counts(surface.memory_circuit(11, 11, "z", p=0.001))["detectors"] == 1320
      and surface.memory_circuit(11, 11, "z", p=0.001).num_measurements == 1441)
# Ex 15.8: DEPOLARIZE1(r) on the centre data qubit between rounds, surface code: three mechanisms with q, q(1-q) = r/3
r8 = 0.03
gl0 = str(surface.memory_circuit(3, 3, "z").without_noise()).split("\n")
posr = [i for i, l in enumerate(gl0) if l.startswith("REPEAT")][0]
cdep = stim.Circuit("\n".join(gl0[:posr] + [f"DEPOLARIZE1({r8}) {centre}"] + gl0[posr:]))
pr = sorted(round(ins.args_copy()[0], 12) for ins in cdep.detector_error_model().flattened() if ins.type == "error")
qpred = (1 - math.sqrt(1 - 4 * r8 / 3)) / 2
print("     Ex 15.8 DEM probabilities for DEPOLARIZE1(0.03) on the centre qubit:", pr, " q =", round(qpred, 9))
check("Ex 15.8 surface code: DEPOLARIZE1(0.03) gives three mechanisms, each q = (1 - sqrt(1 - 4r/3))/2 = 0.010103 (not r/3 = 0.01)",
      len(pr) == 3 and all(abs(x - qpred) < 1e-9 for x in pr) and abs(qpred - 0.010103) < 1e-6)
check("Ex 15.8 consistency: X part probability 2q(1-q) = 2r/3", abs(2 * qpred * (1 - qpred) - 2 * r8 / 3) < 1e-12)
# Ex 15.9: observable of memory_z d = 3: which data qubits
c31 = surface.memory_circuit(3, 1, "z")
final_m = [ins for ins in c31.flattened() if ins.name == "M"][-1]
mq = [t.value for t in final_m.targets_copy()]
obs_ins = [ins for ins in c31.flattened() if ins.name == "OBSERVABLE_INCLUDE"][0]
recs = [t.value for t in obs_ins.targets_copy()]
obs_q = sorted(surface.qubit_coordinates(c31)[mq[len(mq) + k]] for k in recs)
check("Ex 15.9 the Z-basis observable is the data row y = 1: (1,1), (3,1), (5,1) (the top row of Chapter 16's layout)",
      obs_q == [(1, 1), (3, 1), (5, 1)], str(obs_q))
check("Ex 15.11 fault_list on d = 3, r = 3, p = 0.001: 219 mechanisms, 113 with more than 2 detectors",
      len(decoders.fault_list(g)[0]) == 219 and int((decoders.fault_list(g)[1].sum(axis=1) > 2).sum()) == 113)
check("Ex 15.5 symmetry: P(D1) = P(D0), P(D3) = P(D2)", abs(exact[1] - exact[0]) < 1e-12 and abs(exact[3] - exact[2]) < 1e-12)
check("Ex 15.6 merging three equal mechanisms: p12 merged with p = (1 - (1-2p)^3)/2",
      abs((lambda a, b: a * (1 - b) + b * (1 - a))(2 * p * (1 - p), p) - (1 - (1 - 2 * p) ** 3) / 2) < 1e-15)
check("Ex 15.7 d = 5, r = 5: 120 detectors, 145 measurements; d = 7, r = 7: 336, 385",
      5 * 24 == 120 and 120 + 25 == 145 and 7 * 48 == 336 and 336 + 49 == 385
      and surface.memory_circuit(5, 5, "z").num_measurements == 145 and surface.memory_circuit(7, 7, "z").num_measurements == 385)

locs = surface.noise_locations(g)
data_q = sorted(k for k, v in surface.qubit_coordinates(g).items() if v[0] % 2 == 1 and v[1] % 2 == 1)
first = [l for l in locs if l[1] == "X_ERROR" and len(l[2]) == 1 and l[2][0] in data_q][0]
dets1, obs1 = surface.run_once(surface.with_fault(g, first[0], first[2], "X"))
sym = (tuple(int(i) for i in np.nonzero(dets1)[0]), tuple(int(i) for i in np.nonzero(obs1)[0]))
line = [ins.args_copy()[0] for ins in g.detector_error_model().flattened() if ins.type == "error"
        and (tuple(sorted(t.val for t in ins.targets_copy() if t.is_relative_detector_id())),
             tuple(sorted(t.val for t in ins.targets_copy() if t.is_logical_observable_id()))) == sym]
print("     Ex 15.10 first data-qubit fault:", first[:3], "symptoms", sym, "DEM probability", line)
check("Ex 15.10 an X fault after the reset on the first data qubit fires 1-2 first-round Z-type detectors; the DEM line with "
      "those symptoms exists and its probability exceeds the single fault's p = 0.001 (merged)",
      1 <= len(sym[0]) <= 2 and all(dt[i][2] == 0 for i in sym[0]) and len(line) == 1 and line[0] > 0.001)

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
