"""Checks for Chapter 19 (decoding II: minimum-weight perfect matching, weights, boundaries, PyMatching, union-find,
experiments E8.1 and E8.2).

Run from the repository root:  python docs/learning_companion/verification/verify_ch19.py
Read-only: imports the repository, Stim, PyMatching, SciPy; reads results/phase8_decoders.* and results/phase8_stim_matching.*;
writes nothing. Exits 1 if a check fails. Deterministic. Written BEFORE the chapter text (decision L11): expected values are
hand predictions, derived in the comments. Takes about a minute (the union-find decoder is plain Python).
"""

import csv
import functools
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pymatching
import stim
from scipy import stats as sps

from qec import decoders, stats, surface

bad = []
RESULTS = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def pattern(n, qubits):
    v = np.zeros(n, dtype=np.uint8)
    v[list(qubits)] = 1
    return v


X3, Z3 = decoders.surface_problems(3)
X5, Z5 = decoders.surface_problems(5)
L = {key: decoders.LookupDecoder(P) for key, P in (("X3", X3), ("Z3", Z3), ("X5", X5), ("Z5", Z5))}
U = {key: decoders.UnionFindDecoder(P) for key, P in (("X3", X3), ("Z3", Z3), ("X5", X5), ("Z5", Z5))}
M = {key: decoders.MatchingDecoder(P) for key, P in (("X3", X3), ("Z3", Z3), ("X5", X5), ("Z5", Z5))}
PROB = {"X3": X3, "Z3": Z3, "X5": X5, "Z5": Z5}

# ---------------------------------------------------------------- D.1 matching = lightest correction (own matcher)
# DERIVED: a correction's edges split into paths between defects (or defect-boundary) plus cycles; dropping cycles and
# replacing each path by a shortest one never adds weight, so min correction weight = min over pairings (with boundary)
# of the sum of graph distances. Own implementation: BFS distances + dynamic programming over subsets of defects.


def distances(P):
    m = P.m
    boundary = m
    adj = [[] for _ in range(m + 1)]
    for q in range(P.n):
        ends = np.flatnonzero(P.checks[:, q]).tolist()
        a, b = (ends[0], ends[1]) if len(ends) == 2 else (ends[0], boundary)
        adj[a].append(b)
        adj[b].append(a)
    dist = np.full((m + 1, m + 1), 10 ** 9, dtype=np.int64)
    for s in range(m + 1):
        dist[s, s] = 0
        queue = [s]
        for u in queue:
            for v in adj[u]:
                if dist[s, v] > dist[s, u] + 1:
                    dist[s, v] = dist[s, u] + 1
                    queue.append(v)
    return dist


def min_matching_weight(dist, defects):
    boundary = dist.shape[0] - 1

    @functools.lru_cache(maxsize=None)
    def f(rest):
        if not rest:
            return 0
        i, others = rest[0], rest[1:]
        best = dist[i, boundary] + f(others)                       # i matched to the boundary
        for k, j in enumerate(others):
            best = min(best, dist[i, j] + f(others[:k] + others[k + 1:]))
        return int(best)
    return f(tuple(defects))


for key in ("X3", "Z3", "X5", "Z5"):
    P = PROB[key]
    dist = distances(P)
    syn = decoders.all_patterns(P.m)
    mine = np.array([min_matching_weight(dist, np.flatnonzero(s).tolist()) for s in syn])
    mwpm_w = M[key].decode(syn).sum(axis=1)
    check(f"D.1 {key}: own matching weight = lookup's lightest weight = PyMatching's correction weight, all {len(syn)} syndromes",
          np.array_equal(mine, L[key].min_weight) and np.array_equal(mwpm_w, L[key].min_weight))
# Worked example: defects A, C, D (X3): A-C 1, A-D 1, C-D 2, A-b 1, C-b 1, D-b 1; best pairings weight 2
d3 = distances(X3)
A, B_, C, D = 0, 1, 2, 3
opts = {"AC+Db": d3[A, C] + d3[D, 4], "AD+Cb": d3[A, D] + d3[C, 4], "CD+Ab": d3[C, D] + d3[A, 4],
        "Ab+Cb+Db": d3[A, 4] + d3[C, 4] + d3[D, 4]}
check("D.1 defects A, C, D: the four pairings cost 2, 2, 3, 3 (A-C+D-b, A-D+C-b, C-D+A-b, all to boundary)",
      list(opts.values()) == [2, 2, 3, 3], str(opts))
# Number of pairings with a boundary = involution numbers I(n) = I(n-1) + (n-1) I(n-2): I(3) = 4, I(12) = 140,152;
# without boundary (2k points): (2k-1)!!, 12 points: 10,395.
inv = [1, 1]
for n in range(2, 13):
    inv.append(inv[-1] + (n - 1) * inv[-2])
check("D.1 pairings with boundary: I(3) = 4, I(12) = 140,152; perfect matchings of 12 points: 11!! = 10,395",
      inv[3] == 4 and inv[12] == 140152 and math.prod(range(1, 12, 2)) == 10395)
# The phase8 example: lookup {3,7}, MWPM {4,6}, differ by X check {3,4,6,7}: same class
syn_acd = np.array([1, 0, 1, 1])
lk, mw = L["X3"].decode(syn_acd)[0], M["X3"].decode(syn_acd)[0]
check("D.1 syndrome A,C,D: lookup {3,7}, PyMatching {4,6}; they differ by the X check {3,4,6,7} (same class)",
      np.flatnonzero(lk).tolist() == [3, 7] and np.flatnonzero(mw).tolist() == [4, 6]
      and (lk ^ mw).tolist() == Z3.checks[2].tolist())
# MWPM = lookup in effect on every syndrome (equal-weight corrections differ by an even-weight operator without syndrome;
# all logicals have odd weight): d = 3 and 5, both letters
for key in ("X3", "Z3", "X5", "Z5"):
    P = PROB[key]
    syn = decoders.all_patterns(P.m)
    check(f"D.1 {key}: MWPM and lookup flip the logical the same way on every syndrome",
          np.array_equal(P.logical_flips(M[key].decode(syn)), P.logical_flips(L[key].decode(syn))))

# ---------------------------------------------------------------- D.2 weights log((1-P)/P)
w = lambda P: math.log((1 - P) / P)
# Stim's list for d = 3, one round, data depolarizing p = 0.03: q = 0.02; 5 edges q, 2 merged 2q(1-q) = 0.0392; 2 flip L0
c = surface.memory_circuit(3, 1, "z", p=0.0, before_round_data_depolarization=0.03)
dem = c.detector_error_model(decompose_errors=True)
ent = [(ins.args_copy()[0], tuple(t.val for t in ins.targets_copy() if t.is_relative_detector_id()),
        sum(t.is_logical_observable_id() for t in ins.targets_copy())) for ins in dem.flattened() if ins.type == "error"]
probs = sorted(round(e[0], 12) for e in ent)
check("D.2 d = 3 code capacity (p = 0.03): 7 mechanisms: five q = 0.02, two 2q(1-q) = 0.0392; two flip the observable",
      len(ent) == 7 and probs == sorted([0.02] * 5 + [round(2 * 0.02 * 0.98, 12)] * 2) and sum(e[2] for e in ent) == 2)
check("D.2 weights: w(0.02) = ln 49 = 3.892, w(0.0392) = 3.199: the merged edge is cheaper",
      f"{w(0.02):.3f}" == "3.892" and f"{w(0.0392):.3f}" == "3.199")
# Crossing (test plan G): 2 w(2q(1-q)) = w(q) at q = 0.228, p = 1.5 q = 0.342
lo, hi = 0.1, 0.45
for _ in range(80):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if 2 * w(2 * mid * (1 - mid)) > w(mid) else (lo, mid)
q_star = lo
check("D.2 two merged edges become cheaper than one single edge when q > 0.228, i.e. p > 0.342",
      f"{q_star:.3f}" == "0.228" and f"{1.5 * q_star:.3f}" == "0.342", f"q* = {q_star:.5f}, p* = {1.5 * q_star:.5f}")


def stim_vs_lookup(p):
    circ = surface.memory_circuit(3, 1, "z", p=0.0, before_round_data_depolarization=p)
    layout = surface.rotated_layout(3)
    slot = {(x, y): i for i, (x, y, t) in enumerate(surface.detector_table(circ)) if t == 0}
    syn = decoders.all_patterns(4)
    ev = np.zeros((16, circ.num_detectors), dtype=bool)
    for col, coord in enumerate(layout.z_checks):
        ev[:, slot[coord]] = syn[:, col]
    pred = decoders.stim_matching(circ).decode_batch(ev)[:, 0]
    return int((pred != X3.logical_flips(L["X3"].decode(syn))).sum())


diffs = {p: stim_vs_lookup(p) for p in (0.001, 0.1, 0.3, 0.33, 0.35, 0.36)}
check("D.2 Stim-weighted matching = lookup on all 16 syndromes for p <= 0.33, differs for p = 0.35, 0.36",
      all(diffs[p] == 0 for p in (0.001, 0.1, 0.3, 0.33)) and diffs[0.35] > 0 and diffs[0.36] > 0, str(diffs))
# Chapter 15's running example (repetition code, 2 rounds, p = 0.01 data, q = 0.02 measurement): events D0, D2
rep = stim.Circuit("""
R 0 1 2 3 4
TICK
X_ERROR(0.01) 0 1 2
CX 0 3 1 3 1 4 2 4
X_ERROR(0.02) 3 4
MR 3 4
DETECTOR rec[-2]
DETECTOR rec[-1]
TICK
X_ERROR(0.01) 0 1 2
CX 0 3 1 3 1 4 2 4
X_ERROR(0.02) 3 4
MR 3 4
DETECTOR rec[-2] rec[-4]
DETECTOR rec[-1] rec[-3]
M 0 1 2
DETECTOR rec[-3] rec[-2] rec[-5]
DETECTOR rec[-2] rec[-1] rec[-4]
OBSERVABLE_INCLUDE(0) rec[-3]
""")
mt = pymatching.Matching.from_detector_error_model(rep.detector_error_model())
ev = np.array([[1, 0, 1, 0, 0, 0]], dtype=bool)
pred = mt.decode_batch(ev)[0].tolist()
pairs = mt.decode_to_matched_dets_array(ev[0]).tolist()
check("D.2 Example 15.3 made systematic: events D0, D2 -> matched together (one measurement error, weight ln(0.98/0.02) = 3.89 "
      "< 2 ln(0.99/0.01) = 9.19); observable not flipped",
      pred == [0] and sorted(map(sorted, pairs)) == [[0, 2]] and f"{w(0.02):.2f}" == "3.89" and f"{2 * w(0.01):.2f}" == "9.19")
check("D.2 a mechanism with P > 1/2 would get a negative weight: w(0.6) = -0.405", f"{w(0.6):.3f}" == "-0.405")

# ---------------------------------------------------------------- D.3 boundaries
# A single defect must be matched to the boundary: syndrome A alone -> one qubit, 0 or 1 (both are A-b edges)
one = M["X3"].decode(np.array([1, 0, 0, 0]))[0]
check("D.3 a lone defect (A) is matched to the boundary: MWPM flips one of the A-boundary qubits 0, 1",
      one.sum() == 1 and one[[0, 1]].sum() == 1)
# Odd syndromes: 8 of the 16 X3 syndromes have an odd number of defects; each needs >= 1 boundary match
odd = [s for s in decoders.all_patterns(4) if s.sum() % 2]
check("D.3 8 of 16 syndromes have an odd number of defects (impossible without a boundary)", len(odd) == 8)

# ---------------------------------------------------------------- D.4 PyMatching from Stim's error model (circuit level)
circ = surface.memory_circuit(3, 3, "z", p=0.001)
mtc = decoders.stim_matching(circ)
dec = circ.detector_error_model(decompose_errors=True)
print(f"     d = 3, r = 3, p = 0.001 circuit: {mtc.num_detectors} detectors, {mtc.num_edges} edges, "
      f"{sum(1 for i in dec.flattened() if i.type == 'error')} decomposed DEM entries")
check("D.4 the circuit-level matching graph has the 24 detectors of the circuit; no events -> no flip",
      mtc.num_detectors == 24 and decoders.predict(mtc, np.zeros((1, 24), dtype=bool)).tolist() == [[0]])
sam = circ.compile_detector_sampler(seed=1919)
det, obs = sam.sample(20000, separate_observables=True)
fails = int((decoders.predict(mtc, det) != obs).any(axis=1).sum())
print(f"     illustration only: {fails} failures in 20,000 shots (d = 3, r = 3, p = 0.001)")
check("D.4 count_stim_failures reproduces the same count with the same seed and one batch",
      decoders.count_stim_failures(circ, 20000, seed=1919, batch_size=20000) == fails)

# Scale of D.1: expected detection events per shot, d = 11, 11 rounds, all four settings at p = 0.001 (Stim's error model)
c11 = surface.memory_circuit(11, 11, "z", p=0.001)
keep = np.ones(c11.num_detectors)
for ins in c11.detector_error_model().flattened():
    if ins.type == "error":
        pe = ins.args_copy()[0]
        for t in ins.targets_copy():
            if t.is_relative_detector_id():
                keep[t.val] *= 1 - 2 * pe
ev11 = ((1 - keep) / 2).sum()
print(f"     d = 11, r = 11, p = 0.001: {c11.num_detectors} detectors, {ev11:.1f} expected detection events per shot")
# (Hand estimate 1320 x 0.015 = 20 was low; the error model gives 22.5. Corrected after the first run.)
check("D.1 scale: d = 11, r = 11, p = 0.001 has 1320 detectors and 22.5 expected detection events per shot",
      c11.num_detectors == 1320 and f"{ev11:.1f}" == "22.5", f"{ev11:.2f}")
# Example 19.2 by hand: w(0.24) = 1.153; merged 2(0.24)(0.76) = 0.3648, w = 0.555, two = 1.109
check("Example 19.2: w(0.24) = 1.153 > 2 w(0.3648) = 1.109", f"{w(0.24):.3f}" == "1.153" and f"{2 * w(2 * 0.24 * 0.76):.3f}" == "1.109")
# Example 19.3: leading term 18 * 1e-4 * 0.99^7 = 1.678e-3; full 1.731e-3; CSV count 1745
check("Example 19.3: leading term 1.678e-3, full prediction 1.731e-3", f"{18e-4 * 0.99 ** 7:.3e}" == "1.678e-03")

# ---------------------------------------------------------------- D.5 union-find
# Hand trace (chapter D.5): error {3,7}, defects A, C, D. Round 1: all three grow half an edge; edges 3 (A-C) and 4 (A-D)
# are grown from both ends -> one cluster {A, C, D} with 3 defects (odd). Round 2: it grows again and reaches the boundary
# (and absorbs B). Peeling from the first boundary node (edge 0) gives {0, 3, 4}; residual {0,4,7} = logical: failure.
uf = U["X3"]
check("D.5 union-find on A, C, D returns {0,3,4} (hand trace); residual {0,4,7} is a logical",
      np.flatnonzero(uf.decode(syn_acd)[0]).tolist() == [0, 3, 4]
      and X3.logical_flips(pattern(9, [0, 4, 7])[None])[0] == 1 and not X3.syndromes(pattern(9, [0, 4, 7])[None]).any())
# Extra failing pairs of union-find (X3): N_2 = 21 = 18 + 3; prediction: the 3 extra are exactly the weight-2 patterns with
# syndrome A, C, D: {3,7}, {3,8}, {4,6}
uf_fail_pairs = {frozenset(pq) for pq in itertools.combinations(range(9), 2)
                 if decoders.failures(X3, uf, pattern(9, pq)[None])[0]}
mw_fail_pairs = {frozenset(pq) for pq in itertools.combinations(range(9), 2)
                 if decoders.failures(X3, L["X3"], pattern(9, pq)[None])[0]}
extra = sorted(sorted(s) for s in uf_fail_pairs - mw_fail_pairs)
check("D.5 union-find X3: fails on the 18 minimum-weight pairs plus exactly {3,7}, {3,8}, {4,6} (syndrome A, C, D)",
      mw_fail_pairs <= uf_fail_pairs and extra == [[3, 7], [3, 8], [4, 6]], str(extra))
zuf = {frozenset(pq) for pq in itertools.combinations(range(9), 2) if decoders.failures(Z3, U["Z3"], pattern(9, pq)[None])[0]}
zmw = {frozenset(pq) for pq in itertools.combinations(range(9), 2) if decoders.failures(Z3, L["Z3"], pattern(9, pq)[None])[0]}
check("D.5 union-find Z3: its failing pairs are exactly the 18 minimum-weight failing pairs", zuf == zmw and len(zuf) == 18)
# Counts (pinned in the tests): X3 0,0,21,49,63,63,35,15,9,1; Z3 N_2 = 18; X5 N_3 = 473; Z5 N_3 = 452
uc = {key: decoders.failing_counts(PROB[key], U[key]) for key in PROB}
check("D.5 union-find counts: X3 = 0,0,21,49,63,63,35,15,9,1; Z3 N_2 = 18; X5 N_3 = 473, N_4 = 5103; Z5 N_3 = 452",
      uc["X3"] == [0, 0, 21, 49, 63, 63, 35, 15, 9, 1] and uc["Z3"][:3] == [0, 0, 18]
      and uc["X5"][:5] == [0, 0, 0, 473, 5103] and uc["Z5"][:4] == [0, 0, 0, 452])
# Corrects every error of weight <= (d-1)/2 (d = 3, 5; both letters)
ok = True
for key, t in (("X3", 1), ("Z3", 1), ("X5", 2), ("Z5", 2)):
    P = PROB[key]
    for wgt in range(t + 1):
        pats = np.array([pattern(P.n, c) for c in itertools.combinations(range(P.n), wgt)]).reshape(-1, P.n)
        ok &= not decoders.failures(P, U[key], pats).any()
check("D.5 union-find corrects every error of weight <= (d-1)/2 (d = 3, 5, both letters)", ok)
# Peeling lemma, by brute force: on every syndrome the correction's odd-degree check nodes are exactly the defects
ok = all(np.array_equal(PROB[k].syndromes(U[k].decode(decoders.all_patterns(PROB[k].m))), decoders.all_patterns(PROB[k].m))
         for k in PROB)
check("D.5 peeling explains the syndrome exactly on all 16 / 4096 syndromes (both letters, d = 3, 5)", ok)
# Pauli counts with union-find, d = 3: N_2 = 153 = 3*21 + 3*18 + 36 (XX/XY/YX on X pairs, ZZ/ZY/YZ on Z pairs, YY any)
upc = decoders.pauli_failing_counts(X3, Z3, U["X3"], U["Z3"])
check("D.5 union-find, Pauli errors d = 3: N_2 = 153 = 3*21 + 3*18 + 36", upc[2] == 153 == 3 * 21 + 3 * 18 + 36)

# ---------------------------------------------------------------- D.6 E8.1 / E8.2, re-derived from results/
lc = {key: decoders.failing_counts(PROB[key], L[key]) for key in ("X3", "X5")}
sep = decoders.pauli_failing_counts(X3, Z3, L["X3"], L["Z3"])
full = surface.stabilizer_code(3).count_failing_patterns_by_weight()
COUNTS = {("A", "lookup"): (lc["X3"], 1), ("A", "MWPM"): (lc["X3"], 1), ("A", "union-find"): (uc["X3"], 1),
          ("B", "full lookup"): (full, 3), ("B", "lookup"): (sep, 3), ("B", "MWPM"): (sep, 3), ("B", "union-find"): (upc, 3),
          ("C", "lookup"): (lc["X5"], 1), ("C", "MWPM"): (lc["X5"], 1), ("C", "union-find"): (uc["X5"], 1)}
rows = list(csv.DictReader(open(RESULTS / "phase8_decoders.csv")))
check("D.6 E8.1 CSV: 81 rows (A 27, B 36, C 18)", len(rows) == 81 and
      [sum(r["arm"] == a for r in rows) for a in "ABC"] == [27, 36, 18])
err = 0.0
for r in rows:
    counts, div = COUNTS[(r["arm"], r["decoder"])]
    p = float(r["p"])
    pred = decoders.rate_from_counts(counts, p / div, 1 - p)
    err = max(err, abs(pred - float(r["expected"])) / float(r["expected"]))
check("D.6 E8.1: all 81 predictions = exact rates from the failing counts recomputed here (rel. < 1e-12)", err < 1e-12,
      f"max {err:.1e}")
shots_by_arm = {a: sum(int(r["shots"]) for r in rows if r["arm"] == a and r["decoder"] == "lookup") for a in "ABC"}
verdicts = sum(int(r["shots"]) for r in rows)
check("D.6 E8.1: 181,021,936 sampled errors (78,035,564 + 94,301,067 + 8,685,305) and 637,366,875 verdicts",
      sum(shots_by_arm.values()) == 181021936 and shots_by_arm == {"A": 78035564, "B": 94301067, "C": 8685305}
      and verdicts == 637366875)
check("D.6 E8.1: MWPM judged 0 shots differently from the lookup in every row; MWPM counts = lookup counts",
      all(int(r["shots_judged_differently_from_lookup"]) == 0 for r in rows if r["decoder"] == "MWPM")
      and all(r["count"] == next(s["count"] for s in rows if s["arm"] == r["arm"] and s["p"] == r["p"] and s["decoder"] == "lookup")
              for r in rows if r["decoder"] == "MWPM"))
misses = [(r["arm"], r["decoder"], r["p"]) for r in rows if r["inside_wilson"] == "False"]
check("D.6 E8.1: 4 of 81 intervals miss, all in arm C, three of them at p = 0.1 (the log's caveat 2)",
      len(misses) == 4 and all(a == "C" for a, _, _ in misses) and sum(p == "0.1" for _, _, p in misses) == 3, str(misses))
pv = [float(r["p_value"]) for r in rows]
check("D.6 E8.1: smallest p-value 0.0099 > the series thresholds 0.001/9 = 1.1e-4 and 0.001/6 = 1.7e-4",
      f"{min(pv):.4f}" == "0.0099" and min(pv) > 0.001 / 6)
perr, werr = 0.0, 0.0
for r in rows:
    n, k, e = int(r["shots"]), int(r["count"]), float(r["expected"])
    pval = min(1.0, 2 * min(sps.binom.cdf(k, n, e), sps.binom.sf(k - 1, n, e)))
    perr = max(perr, abs(pval - float(r["p_value"])) / float(r["p_value"]))
    z = 1.959963984540054
    ph = k / n
    centre = (ph + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    werr = max(werr, abs(centre - half - float(r["wilson_low"])), abs(centre + half - float(r["wilson_high"])))
check("D.6 E8.1: all 81 p-values (SciPy, rel. 1e-6) and Wilson intervals (own formula, abs. 1e-12) reproduced",
      perr < 1e-6 and werr < 1e-12, f"p {perr:.1e}, Wilson {werr:.1e}")
# Log tables, arm A and C counts and the union-find/lookup difference column, arm B counts
LOG_A = {"0.001": (55772141, 1018, 1167, 149), "0.002": (13997451, 1012, 1184, 174), "0.005": (2265972, 959, 1107, 148),
         "0.01": (1000000, 1745, 1991, 278), "0.02": (1000000, 6634, 7692, 1124), "0.05": (1000000, 36924, 41500, 5830),
         "0.1": (1000000, 119358, 130292, 18616), "0.2": (1000000, 308315, 320958, 43891), "0.3": (1000000, 438440, 445039, 58461)}
LOG_C = {"0.01": (3685305, 980, 1547, 599), "0.02": (1000000, 2065, 3130, 1165), "0.05": (1000000, 24478, 33373, 11715),
         "0.1": (1000000, 123565, 149834, 48591), "0.2": (1000000, 371677, 392917, 119912), "0.3": (1000000, 481049, 485369, 153402)}
LOG_B = {"0.001": (68385364, 985, 1059, 1127), "0.002": (17147417, 1060, 1102, 1176), "0.005": (2768286, 1017, 1101, 1171),
         "0.01": (1000000, 1374, 1520, 1602), "0.02": (1000000, 5531, 5961, 6301), "0.05": (1000000, 31713, 34005, 35650),
         "0.1": (1000000, 108041, 113885, 118798), "0.2": (1000000, 312227, 322165, 330829), "0.3": (1000000, 501273, 508788, 516816)}
get = lambda arm, dec, p, col: next(r[col] for r in rows if r["arm"] == arm and r["decoder"] == dec and r["p"] == p)
ok = True
for arm, table in (("A", LOG_A), ("C", LOG_C)):
    for p, (n, lk_, uf_, diff) in table.items():
        ok &= (int(get(arm, "lookup", p, "shots")) == n and int(get(arm, "lookup", p, "count")) == lk_
               and int(get(arm, "union-find", p, "count")) == uf_
               and int(get(arm, "union-find", p, "shots_judged_differently_from_lookup")) == diff)
for p, (n, fl, lk_, uf_) in LOG_B.items():
    ok &= (int(get("B", "full lookup", p, "shots")) == n and int(get("B", "full lookup", p, "count")) == fl
           and int(get("B", "lookup", p, "count")) == lk_ and int(get("B", "union-find", p, "count")) == uf_)
check("D.6 E8.1: every count in the log's three tables (24 rows) = CSV", ok)
# Ratios of the exact predictions (log): UF/MW 1.166 (d=3, 0.001), 1.558 (d=5, 0.01), 1.014 (d=3, 0.3), 1.009 (d=5, 0.3);
# separate/full depolarizing 1.091 (0.001), 1.016 (0.3)
rt = lambda counts, p, div=1: decoders.rate_from_counts(counts, p / div, 1 - p)
ratios = [rt(uc["X3"], 0.001) / rt(lc["X3"], 0.001), rt(uc["X5"], 0.01) / rt(lc["X5"], 0.01),
          rt(uc["X3"], 0.3) / rt(lc["X3"], 0.3), rt(uc["X5"], 0.3) / rt(lc["X5"], 0.3),
          rt(sep, 0.001, 3) / rt(full, 0.001, 3), rt(sep, 0.3, 3) / rt(full, 0.3, 3)]
check("D.6 E8.1 ratios: 1.166, 1.558, 1.014, 1.009, 1.091, 1.016", [f"{x:.3f}" for x in ratios] ==
      ["1.166", "1.558", "1.014", "1.009", "1.091", "1.016"], str([round(x, 4) for x in ratios]))
# Break-even points (phase8 note): 0.0753, 0.0646, 0.0899, 0.0828, 0.0777, 0.0826, 0.0676
# (Bit flip: at p = 0.5 every decoder fails exactly half the time, rate(0.5) = 0.5, so break_even's default upper end
# 0.5 is refused; the repository's test uses high=0.4. A first version of this script used the default and crashed.)
be = [decoders.break_even(lambda p: rt(lc["X3"], p), high=0.4), decoders.break_even(lambda p: rt(uc["X3"], p), high=0.4),
      decoders.break_even(lambda p: rt(full, p, 3)), decoders.break_even(lambda p: rt(sep, p, 3)),
      decoders.break_even(lambda p: rt(upc, p, 3)), decoders.break_even(lambda p: rt(lc["X5"], p), high=0.4),
      decoders.break_even(lambda p: rt(uc["X5"], p), high=0.4)]
check("D.6 break-even p: 0.0753, 0.0646, 0.0899, 0.0828, 0.0777, 0.0826, 0.0676",
      [f"{x:.4f}" for x in be] == ["0.0753", "0.0646", "0.0899", "0.0828", "0.0777", "0.0826", "0.0676"],
      str([round(x, 5) for x in be]))
info = json.load(open(RESULTS / "phase8_decoders.json"))["summary"]
check("D.6 E8.1 JSON summary: PASS, 0 disagree, 4 misses (4.05 expected), 0 MWPM differences",
      info["verdict"] == "PASS" and info["points_that_disagree"] == 0 and info["wilson_intervals_missing_expected"] == 4
      and info["mwpm_shots_judged_differently_from_lookup"] == 0)
# E8.2
rows2 = list(csv.DictReader(open(RESULTS / "phase8_stim_matching.csv")))
err2 = max(abs(decoders.rate_from_counts(lc["X3"], 2 * float(r["p"]) / 3, 1 - 2 * float(r["p"]) / 3) - float(r["expected"]))
           / float(r["expected"]) for r in rows2)
miss2 = [(r["basis"], r["p"]) for r in rows2 if r["inside_wilson"] == "False"]
info2 = json.load(open(RESULTS / "phase8_stim_matching.json"))["summary"]
check("D.6 E8.2: 18 rows; predictions = N_w q^w (1-q)^(9-w), q = 2p/3 (rel. < 1e-12); 336,170,970 shots; smallest p-value "
      "0.014; 1 miss (Z basis, p = 0.001); P(>= 1 miss) = 0.603",
      len(rows2) == 18 and err2 < 1e-12 and sum(int(r["shots"]) for r in rows2) == 336170970
      and f"{min(float(r['p_value']) for r in rows2):.3f}" == "0.014" and miss2 == [("z", "0.001")]
      and f"{1 - 0.95 ** 18:.3f}" == "0.603" and f"{info2['chance_of_at_least_this_many_misses']:.3f}" == "0.603",
      f"max rel {err2:.1e}")
LOG2 = {("z", "0.001"): 923, ("z", "0.01"): 1001, ("z", "0.3"): 308824, ("x", "0.001"): 1028, ("x", "0.01"): 967,
        ("x", "0.3"): 308555}
check("D.6 E8.2: six spot counts of the log's table = CSV",
      all(int(next(r["count"] for r in rows2 if (r["basis"], r["p"]) == k)) == v for k, v in LOG2.items()))
# d = 5: Stim-weighted matching = lookup in effect on all 4096 syndromes at p = 0.01 (re-run of the repository's test)
c5 = surface.memory_circuit(5, 1, "z", p=0.0, before_round_data_depolarization=0.01)
lay5 = surface.rotated_layout(5)
slot5 = {(x, y): i for i, (x, y, t) in enumerate(surface.detector_table(c5)) if t == 0}
syn5 = decoders.all_patterns(12)
ev5 = np.zeros((4096, c5.num_detectors), dtype=bool)
for col, coord in enumerate(lay5.z_checks):
    ev5[:, slot5[coord]] = syn5[:, col]
check("D.6 d = 5, p = 0.01: Stim-weighted matching predicts the lookup's logical flip on all 4096 syndromes",
      np.array_equal(decoders.stim_matching(c5).decode_batch(ev5)[:, 0], X5.logical_flips(L["X5"].decode(syn5))))

# ---------------------------------------------------------------- exercises
check("Ex 19.5 I(4) = 10, I(6) = 76, I(12) = 140,152", (inv[4], inv[6], inv[12]) == (10, 76, 140152))
# Ex 19.6: all four Z checks fired; pairings (10); min 2 by {A-C, B-D} only -> correction {3, 5}
defs = [A, B_, C, D]


def pairings(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for tail in pairings(rest):
        yield [(first, None)] + tail
    for k, other in enumerate(rest):
        for tail in pairings(rest[:k] + rest[k + 1:]):
            yield [(first, other)] + tail


allp = [(sum(d3[a, 4] if b is None else d3[a, b] for a, b in pr), pr) for pr in pairings(defs)]
best = [pr for wt, pr in allp if wt == min(x for x, _ in allp)]
check("Ex 19.6 four defects: 10 pairings, minimum 2 reached only by A-C + B-D; lookup gives {3, 5}",
      len(allp) == 10 and len(best) == 1 and sorted(best[0]) == [(A, C), (B_, D)]
      and np.flatnonzero(L["X3"].decode(np.array([1, 1, 1, 1]))[0]).tolist() == [3, 5],
      str(sorted(wt for wt, _ in allp)))
# Ex 19.8: union-find on C alone -> {6}; on B, D -> {5}; same as MWPM in effect
uc_c = np.flatnonzero(U["X3"].decode(np.array([0, 0, 1, 0]))[0]).tolist()
uc_bd = np.flatnonzero(U["X3"].decode(np.array([0, 1, 0, 1]))[0]).tolist()
check("Ex 19.8 union-find: defect C alone -> {6}; defects B, D -> {5}", uc_c == [6] and uc_bd == [5], f"{uc_c}, {uc_bd}")
# Ex 19.9: union-find's 21 X-pairs and 18 Z-pairs overlap in exactly the 3 extra pairs; union = all 36
check("Ex 19.9 union-find failing pairs: X (21) and Z (18) overlap in 3, union 36 -> 3*21 + 3*18 + 36 = 153",
      len(uf_fail_pairs) == 21 and len(zuf) == 18 and len(uf_fail_pairs & zuf) == 3 and len(uf_fail_pairs | zuf) == 36)
# Ex 19.10: arm C, p = 0.01: lookup 980, UF 1547, differ on 599 shots -> UF only 583, lookup only 16, both 964
both, uf_only, lk_only = 964, 583, 16
check("Ex 19.10 paired split: 964 + 583 = 1547, 964 + 16 = 980, 583 + 16 = 599; sampled ratio 1.579",
      both + uf_only == 1547 and both + lk_only == 980 and uf_only + lk_only == 599 and f"{1547 / 980:.3f}" == "1.579")
_, lo_r, hi_r = stats.paired_ratio_interval(both, uf_only, lk_only)   # returns (ratio, low, high); first version unpacked two
print(f"     Ex 19.10 stats.paired_ratio_interval: [{lo_r:.3f}, {hi_r:.3f}]")
check("Ex 19.10 the paired 95% interval for the ratio contains the exact 1.558", lo_r < 1.558 < hi_r, f"[{lo_r:.3f}, {hi_r:.3f}]")
check("Ex 19.7 q* = 0.22816, p* = 0.34223", f"{q_star:.5f}" == "0.22816" and f"{1.5 * q_star:.5f}" == "0.34223")

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
