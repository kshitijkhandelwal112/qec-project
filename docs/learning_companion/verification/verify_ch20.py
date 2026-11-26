"""Checks for Chapter 20 (noise models revisited: code capacity, phenomenological, circuit level; DEP and TWIN).

Run from the repository root:  python docs/learning_companion/verification/verify_ch20.py
Read-only: imports the repository, Stim, PyMatching and SciPy; reads results/phase10_compare.csv. Writes nothing. Exits 1 if a check
fails. Deterministic (fixed seeds). Written BEFORE the chapter text (decision L11): expected values are hand predictions, derived in
the comments.
"""

import collections
import csv
import math
import sys
from pathlib import Path

import numpy as np
import pymatching
import stim
from scipy import stats as sps

from qec import decoders, noise, surface

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


P = 0.001
# ---------------------------------------------------------------- D.1 three levels as circuits: noise locations and mechanisms
# Hand counts for d = 3, r = 3, Z basis (noise locations = surface.noise_locations entries; a DEPOLARIZE2 pair is one location):
#   code capacity, 1 round, data depolarizing only:  9
#   DEP: data depolarizing 9 x 3 = 27; flips before measurement 8 x 3 + 9 (final data) = 33  -> 60
#   TWIN: the 27 DEPOLARIZE1 become 27 X_ERROR + 27 Z_ERROR -> 54 + 33 = 87
#   circuit level (all four settings = p): H noise 4 X-type measure qubits x 2 H x 3 rounds = 24; CNOT noise 24 CNOTs x 3 = 72;
#     data depolarizing 27; measurement flips 33; reset flips 17 (start) + 8 x 3 (after each MR) = 41   -> 197
# General formula (derived): L(d, r) = r [3(d^2-1) + 4d(d-1) + d^2] + 3d^2 - 1;  L(3,3) = 197, L(5,5) = 959.
circuits = {
    "code capacity": surface.memory_circuit(3, 1, "z", p=0.0, before_round_data_depolarization=P),
    "DEP": surface.noise_model_circuit("dep", 3, 3, "z", P),
    "TWIN": surface.noise_model_circuit("twin", 3, 3, "z", P),
    "circuit": surface.memory_circuit(3, 3, "z", p=P),
}
want_loc = {"code capacity": 9, "DEP": 60, "TWIN": 87, "circuit": 197}
want_mech = {"code capacity": 7, "DEP": 76, "TWIN": 58, "circuit": 219}   # 7: Ch 19; 76, 58: Ch 17; 219: Ch 15
rows = {}
for name, c in circuits.items():
    locs = surface.noise_locations(c)
    dem = c.detector_error_model()
    mech = [ins for ins in dem.flattened() if ins.type == "error"]
    sizes = collections.Counter(sum(t.is_relative_detector_id() for t in m.targets_copy()) for m in mech)
    rows[name] = (len(locs), len(mech), dict(sorted(sizes.items())))
print("     level: (noise locations, DEM mechanisms, mechanisms by number of detectors):", rows)
check("D.1 noise locations d = 3, r = 3: code capacity 9, DEP 60, TWIN 87, circuit level 197",
      {k: v[0] for k, v in rows.items()} == want_loc)
check("D.1 DEM mechanisms: 7, 76, 58, 219 (agree with Chapters 19, 17, 17, 15)", {k: v[1] for k, v in rows.items()} == want_mech)
L = lambda d, r: r * (3 * (d * d - 1) + 4 * d * (d - 1) + d * d) + 3 * d * d - 1
ok = all(len(surface.noise_locations(surface.memory_circuit(d, r, "z", p=P))) == L(d, r) for d, r in ((3, 3), (5, 5), (3, 1), (7, 2)))
check("D.1 formula L(d, r) = r[3(d^2-1) + 4d(d-1) + d^2] + 3d^2 - 1 (197 at (3,3), 959 at (5,5)) holds for 4 circuits",
      ok and L(3, 3) == 197 and L(5, 5) == 959)
by_kind = collections.Counter(name for _, name, _, _ in surface.noise_locations(circuits["circuit"]))
check("D.1 circuit level by instruction: DEPOLARIZE1 51 (24 H + 27 data), DEPOLARIZE2 72, X_ERROR 74 (33 measurement + 41 reset)",
      dict(by_kind) == {"DEPOLARIZE1": 51, "DEPOLARIZE2": 72, "X_ERROR": 74}, str(dict(by_kind)))
# Pauli outcomes over all locations: 51 x 3 + 72 x 15 + 74 = 1307 distinct single-fault Paulis -> 219 merged mechanisms
n_paulis = sum(len(surface.fault_paulis(name, p)) for _, name, _, p in surface.noise_locations(circuits["circuit"]))
check("D.1 circuit level: 1,307 single-fault Paulis (51 x 3 + 72 x 15 + 74) collapse to 219 mechanisms", n_paulis == 1307)

# ---------------------------------------------------------------- D.2 the four settings: expected fault events per shot
# DERIVED: each location has total fault probability p, so the expected number of fault events per shot is 197 p = 0.197 at
# p = 0.001. Stim's mechanisms add up to less (harmless faults are dropped, equal ones merged): printed, not predicted.
dem_sum = sum(ins.args_copy()[0] for ins in circuits["circuit"].detector_error_model().flattened() if ins.type == "error")
print(f"     sum of DEM mechanism probabilities at p = 0.001: {dem_sum:.5f} (vs 197 p = 0.197 fault events)")
check("D.2 expected fault events per shot at p = 0.001: 197 p = 0.197; the DEM's sum is smaller (harmless faults dropped)",
      abs(197 * P - 0.197) < 1e-12 and dem_sum < 0.197)
# Each setting alone: locations 51-27=24 (gates: H) + 72 pairs; data 27; measure 33; reset 41
alone = {}
for setting in surface.NOISE_ARGUMENTS:
    kw = {s: 0.0 for s in surface.NOISE_ARGUMENTS}
    kw[setting] = P
    alone[setting] = len(surface.noise_locations(surface.memory_circuit(3, 3, "z", **kw)))
check("D.2 each setting alone: after_clifford 96 (24 + 72), data 27, measurement 33, reset 41 locations (sum 197)",
      alone == {"after_clifford_depolarization": 96, "before_round_data_depolarization": 27,
                "before_measure_flip_probability": 33, "after_reset_flip_probability": 41}, str(alone))

# ---------------------------------------------------------------- D.3 a single fault inside the round
# Hand derivations (Chapter 16's CNOT schedule; round index 1 = the second round, its detectors in slice 1 vs 2):
# (a) DEPOLARIZE2 after layer 2 on the pair (11 = X(4,2), 10 = data (3,3)), Pauli I on 11, X on 10: X on (3,3) appears after
#     layer 2. Z(2,2) visited (3,3) in layer 1 (misses it this round), Z(4,4) visits it in layer 4 (sees it). So s_1(4,4) flips
#     -> event (4,4,1); s_2(2,2) flips -> event (2,2,2). A "diagonal" edge in space-time. Observable unchanged.
# (b) Hook: DEPOLARIZE2 after layer 2 on the pair (16 = X(2,4), 15 = data (1,5)), Pauli X on 16, I on 15: the X spreads to (3,3)
#     (layer 3) and (1,3) (layer 4). This round only Z(4,4) (layer 4) sees (3,3); Z(2,2) visits (3,3) in layer 1 and (1,3) in
#     layer 3, Z(0,4) visits (1,3) in layer 2: both miss. Next round: Z(2,2) sees both (even, no change), Z(0,4) sees (1,3).
#     Events (4,4,1) and (0,4,2). The X-check's own result is unchanged (X on the ancilla becomes Z after the final H).
c = circuits["circuit"]
coords = surface.qubit_coordinates(c)
tab = surface.detector_table(c)
locs = surface.noise_locations(c)


def fire(qubits, letters, occurrence=1):
    pos = [p for p, name, qs, _ in locs if name == "DEPOLARIZE2" and qs == qubits][occurrence]
    det, obs = surface.run_once(surface.with_fault(c, pos, qubits, letters))
    return sorted(tab[k] for k in np.flatnonzero(det)), int(obs[0])


check("D.3 (a) IX after the layer-2 CNOT X(4,2)->(3,3), round 2: events (2,2,2), (4,4,1), no flip (diagonal edge)",
      fire((11, 10), "IX") == ([(2, 2, 2), (4, 4, 1)], 0), str(fire((11, 10), "IX")))
check("D.3 (b) hook: X on X(2,4)'s measure qubit after layer 2, round 2: events (0,4,2), (4,4,1), no flip",
      fire((16, 15), "XI") == ([(0, 4, 2), (4, 4, 1)], 0), str(fire((16, 15), "XI")))
# Example 20.4 (hand): the same X on (3,3) appearing after layer 3 (pair X(2,4)=16 -> data 10) gives the same events as after
# layer 2; after layer 4 (pair data 10 -> Z(4,4)=18, X on the data) both Z checks have already looked: (2,2,2), (4,4,2).
check("Example 20.4 X on (3,3) after layer 3: (2,2,2), (4,4,1); after layer 4: (2,2,2), (4,4,2) (space-like)",
      fire((16, 10), "IX") == ([(2, 2, 2), (4, 4, 1)], 0) and fire((10, 18), "XI") == ([(2, 2, 2), (4, 4, 2)], 0),
      f"{fire((16, 10), 'IX')}, {fire((10, 18), 'XI')}")
# Ex 20.9 (hand): Z on Z(2,2)'s measure qubit (9) after layer 2 (pair data (3,1) = 3 -> 9) is copied back to (1,3) (layer 3) and
# (1,1) (layer 4). X(2,4) visits (1,3) in layer 4 (sees it now); X(2,0) visited (1,1) in layer 2 (sees it next round).
# Events (2,4,1) and (2,0,2); the Z check's own result is unchanged.
check("Ex 20.9 Z on Z(2,2)'s measure qubit after layer 2, round 2: events (2,0,2), (2,4,1), no flip",
      fire((3, 9), "IZ") == ([(2, 0, 2), (2, 4, 1)], 0), str(fire((3, 9), "IZ")))
# Distribution of how many detectors a single fault fires (printed), and the largest number
counts = collections.Counter()
for pos, name, qs, p in locs:
    for letters in surface.fault_paulis(name, p):
        det, _ = surface.run_once(surface.with_fault(c, pos, qs, letters))
        counts[int(det.sum())] += 1
print("     single-fault Paulis by number of detectors fired:", dict(sorted(counts.items())))
check("D.3 1,307 single-fault Paulis; 141 fire nothing; the most any single fault fires is 4 detectors (observed)",
      sum(counts.values()) == 1307 and counts[0] == 141 and max(counts) == 4, str(dict(sorted(counts.items()))))
check("D.3 Stim's shortest graph-like logical error for this circuit (d = 3, r = 3) has 3 faults (Chapter 16 §D.6)",
      len(c.shortest_graphlike_error()) == 3)

# ---------------------------------------------------------------- D.4 how Stim turns a channel into independent mechanisms
# DERIVED: DEPOLARIZE1(p) = three independent mechanisms X, Y, Z of probability q1 with 3 q1 (1 - q1) = p, i.e.
#   q1 = (1 - sqrt(1 - 4p/3)) / 2   (p = 0.03: 0.0101021...).
# DEPOLARIZE2(p) = fifteen independent mechanisms of probability q2 with (1 - 2 q2)^8 = 1 - 16p/15, i.e.
#   q2 = (1 - (1 - 16p/15)^(1/8)) / 2   (p = 0.03: 0.0020287..., slightly more than p/15 = 0.002).
p = 0.03
q1 = (1 - math.sqrt(1 - 4 * p / 3)) / 2
q2 = (1 - (1 - 16 * p / 15) ** (1 / 8)) / 2
one = stim.Circuit(f"H 1\nCX 1 0\nDEPOLARIZE1({p}) 0\nMPP X0*X1 Z0*Z1\nDETECTOR rec[-2]\nDETECTOR rec[-1]")
probs1 = sorted(ins.args_copy()[0] for ins in one.detector_error_model().flattened() if ins.type == "error")
two = stim.Circuit(f"H 2 3\nCX 2 0 3 1\nDEPOLARIZE2({p}) 0 1\nMPP X0*X2 Z0*Z2 X1*X3 Z1*Z3\n"
                   "DETECTOR rec[-4]\nDETECTOR rec[-3]\nDETECTOR rec[-2]\nDETECTOR rec[-1]")
probs2 = sorted(ins.args_copy()[0] for ins in two.detector_error_model().flattened() if ins.type == "error")
check("D.4 DEPOLARIZE1(0.03): Stim lists 3 mechanisms, each q1 = (1 - sqrt(1 - 4p/3))/2 = 0.010102",
      len(probs1) == 3 and all(abs(x - q1) < 1e-12 for x in probs1) and f"{q1:.6f}" == "0.010102", f"{probs1}")
# (My hand value 0.0020287 was a rounding slip; the formula gives 0.00202857, which Stim lists exactly.)
check("D.4 DEPOLARIZE2(0.03): Stim lists 15 mechanisms, each q2 = (1 - (1 - 16p/15)^(1/8))/2 = 0.0020286 (> p/15 = 0.002)",
      len(probs2) == 15 and all(abs(x - q2) < 1e-12 for x in probs2) and f"{q2:.7f}" == "0.0020286", f"{probs2[0]:.9f}")
# The algebra: with independent mechanisms, P(net Pauli = X) = q1(1-q1) = p/3 exactly; P(net I) = 1 - p
check("D.4 independent q1-mechanisms reproduce depolarizing exactly: P(net X) = q1(1-q1) = p/3, P(I) = (1-q1)^3 + q1^3 = 1-p",
      abs(q1 * (1 - q1) - p / 3) < 1e-15 and abs((1 - q1) ** 3 + q1 ** 3 - (1 - p)) < 1e-15)
# Two-qubit: brute force over the 2^15 subsets would be heavy; use the character formula and a direct check of P(net I)
g = [(a, b) for a in range(4) for b in range(4) if (a, b) != (0, 0)]           # Paulis as (x0z0, x1z1) bit pairs
dist = {(0, 0): 1.0}
for a, b in g:                                                                   # convolve one mechanism at a time (group XOR)
    new = collections.defaultdict(float)
    for (u, v), w in dist.items():
        new[(u, v)] += w * (1 - q2)
        new[(u ^ a, v ^ b)] += w * q2
    dist = new
check("D.4 fifteen independent q2-mechanisms give P(net I) = 1 - p and p/15 for each of the 15 Paulis (exact convolution)",
      abs(dist[(0, 0)] - (1 - p)) < 1e-14 and all(abs(dist[k] - p / 15) < 1e-14 for k in g))

# ---------------------------------------------------------------- D.5 DEP and TWIN
# Marginals (DERIVED): X part 2p/3 in both; both parts p/3 (DEP) vs 4p^2/9 (TWIN); no error 1-p vs (1-2p/3)^2.
pp = 0.03
check("D.5 one qubit: X part 2p/3 in both; both parts p/3 = 0.01 (DEP) vs 4p^2/9 = 0.0004 (TWIN); none 1-p vs (1-2p/3)^2",
      abs(2 * pp / 3 - 0.02) < 1e-15 and abs(pp / 3 - 0.01) < 1e-15 and abs(4 * pp * pp / 9 - 0.0004) < 1e-15
      and abs((1 - 2 * pp / 3) ** 2 - (1 - 4 * pp / 3 + 4 * pp * pp / 9)) < 1e-15)
# (A first version of this check passed without testing anything: it expected a list, the function returns a dict.)
ch = noise.depolarizing(pp)
check("D.5 noise.depolarizing gives X part 2p/3, Z part 2p/3, both p/3 (repository channel)",
      abs(ch["X"] + ch["Y"] - 2 * pp / 3) < 1e-15 and abs(ch["Z"] + ch["Y"] - 2 * pp / 3) < 1e-15 and abs(ch["Y"] - pp / 3) < 1e-15)
# The decoding consequence (DERIVED): in DEP the X part of a data error comes from two independent Stim mechanisms (X and the X
# component of Y), each q1, so it occurs with probability 2 q1 (1 - q1) = 2p/3, exactly TWIN's X_ERROR(2p/3). Hence the Z-type
# part of the matching graph has the same edges and the same edge probabilities in both models. Check on PyMatching's graphs.
dep = surface.noise_model_circuit("dep", 3, 3, "z", pp)
twin = surface.noise_model_circuit("twin", 3, 3, "z", pp)
lay = surface.rotated_layout(3)
tab_d = surface.detector_table(dep)


def ztype_edges(circ):
    m = decoders.stim_matching(circ)
    out = {}
    for u, v, data in m.edges():
        nodes = [x for x in (u, v) if x is not None]
        if all((tab_d[x][0], tab_d[x][1]) in lay.z_checks for x in nodes):
            out[tuple(sorted((u if u is not None else -1, v if v is not None else -1)))] = data["error_probability"]
    return out


ed, et = ztype_edges(dep), ztype_edges(twin)
check("D.5 PyMatching graphs: the Z-type edges of DEP and TWIN are the same set with the same probabilities (to 1e-12)",
      ed.keys() == et.keys() and all(abs(ed[k] - et[k]) < 1e-12 for k in ed), f"{len(ed)} Z-type edges")
# Same events -> same prediction: decode 20,000 TWIN shots with both matchers
det, obs = twin.compile_detector_sampler(seed=2020).sample(20000, separate_observables=True)
pd_, pt_ = decoders.stim_matching(dep).decode_batch(det), decoders.stim_matching(twin).decode_batch(det)
check("D.5 the plain matchers of DEP and TWIN give the same prediction on all 20,000 sampled TWIN shots", np.array_equal(pd_, pt_))
# Correlated matching in TWIN = plain (no linked mechanisms): same prediction on the same shots
pc = decoders.predict(decoders.stim_matching(twin, correlated=True), det, correlated=True)
check("D.5 TWIN: correlated matching predicts exactly as plain matching on all 20,000 shots", np.array_equal(pc, pt_))

# E10.3 (part A of results/phase10_compare.csv), re-derived from the raw CSV (decision L24)
rows_c = [r for r in csv.DictReader(open(Path("results") / "phase10_compare.csv")) if r["part"] == "A"]
dep_r = [r for r in rows_c if r["model"] == "dep"]
twin_r = [r for r in rows_c if r["model"] == "twin"]
ratios = [int(r["plain"]) / int(r["correlated"]) for r in dep_r]
print(f"     E10.3: DEP points {len(dep_r)}, TWIN points {len(twin_r)}; distances {sorted({r['distance'] for r in dep_r})}; "
      f"p {sorted({float(r['p']) for r in dep_r})}")
check("D.5 E10.3 DEP: correlated fails less often at 18 of 18 points; plain/correlated from 1.07 to 2.02",
      len(dep_r) == 18 and all(int(r["correlated"]) < int(r["plain"]) for r in dep_r)
      and f"{min(ratios):.2f}" == "1.07" and f"{max(ratios):.2f}" == "2.02", f"{min(ratios):.4f}..{max(ratios):.4f}")
check("D.5 E10.3 TWIN: plain and correlated give the same prediction on every shot (only_plain = only_correlated = 0), 90,000,000 shots",
      len(twin_r) == 18 and all(r["only_plain"] == r["only_correlated"] == "0" for r in twin_r)
      and sum(int(r["shots"]) for r in twin_r) == 90_000_000)
# The derivation predicts that plain matching fails equally often in DEP and TWIN (same distribution): Fisher test per point
key = lambda r: (r["distance"], r["p"])
tw = {key(r): r for r in twin_r}
pvals = [sps.fisher_exact([[int(r["plain"]), int(r["shots"]) - int(r["plain"])],
                           [int(tw[key(r)]["plain"]), int(tw[key(r)]["shots"]) - int(tw[key(r)]["plain"])]])[1] for r in dep_r]
print(f"     E10.3 plain DEP vs plain TWIN, Fisher p-values: min {min(pvals):.3f}; below 0.05: {sum(x < 0.05 for x in pvals)} of 18")
check("D.5 E10.3: plain matching's failures in DEP and TWIN agree at every point (Fisher p > 0.01/18), as derived",
      min(pvals) > 0.01 / 18, f"min p {min(pvals):.3f}")

# ---------------------------------------------------------------- exercises
check("Ex 20.4 q1 at p = 0.001: 3.3344e-4 (vs p/3 = 3.3333e-4)", f"{(1 - math.sqrt(1 - 4 * 0.001 / 3)) / 2:.4e}" == "3.3344e-04")
check("Ex 20.5 L(7, 7) = 7 [3*48 + 168 + 49] + 146 = 2673 noise locations", L(7, 7) == 2673
      and len(surface.noise_locations(surface.memory_circuit(7, 7, "z", p=P))) == 2673)
x_c = surface.memory_circuit(3, 3, "x", p=P)
check("Ex 20.6 X basis, d = 3, r = 3: also 197 locations, but 221 DEM mechanisms (E9.1's fault list)",
      len(surface.noise_locations(x_c)) == 197 and sum(1 for i in x_c.detector_error_model().flattened() if i.type == "error") == 221)

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
