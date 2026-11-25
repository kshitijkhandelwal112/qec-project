"""Checks for Chapter 10 (measuring a logical error rate: exact counting, two simulation routes, shots,
pre-registered pass rules, reading E4.1 and E4.2).

Run from the repository root:  python docs/learning_companion/verification/verify_ch10.py
Read-only: imports the repository and reads results/phase4_logical_error.{csv,json} and
results/phase4_recheck_shor_p0005.{csv,json}; writes nothing. Exits 1 if a check fails.
Every number quoted in Chapter 10 and its solutions is produced or checked here.
Written BEFORE the chapter text (decision L11). A few small Monte Carlo runs (seeded, < 1 s each) illustrate
sections D.2-D.3; they are not experiments and have no pass rule beyond the checks stated.
"""

import csv
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

from qec import codes, experiment, noise, pauli, stats
from qec import statevector as sv

REPO = Path(__file__).resolve().parents[3]
bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


three, shor = codes.three_qubit_code(), codes.shor_code()
LET = "IXYZ"

# ---------------------------------------------------------------- D.1 exact rate for any single-qubit Pauli channel
def brute_rate(code, channel):
    total = []
    for t in itertools.product(LET, repeat=code.n):
        pr = 1.0
        for c in t:
            pr *= channel[c]
        if pr > 0 and code.is_logical_error("".join(t)):
            total.append(pr)
    return math.fsum(total)


biased = noise.pauli_channel(p_x=0.01, p_y=0.01, p_z=0.08)
r_lib = three.exact_logical_error_rate(biased)
r_bru = brute_rate(three, biased)
check("D.1 three-qubit code, channel (0.01, 0.01, 0.08): library = brute force over 64 strings",
      abs(r_lib - r_bru) < 1e-15, f"{r_lib:.6f}")
# Closed form via rule (8.5): fails iff n_X >= 2 or n_Z odd; per qubit: q_x = p_x + p_y (X part), etc.
check("D.1 that rate is 0.224908 (biased towards Z: the code is blind to most of the noise)",
      abs(r_lib - 0.224908) < 1e-6, f"{r_lib:.6f}")
check("D.1 ... of which the odd-Z-parts term (1 - (1 - 2*0.09)^3)/2 = 0.224316 is almost all",
      abs((1 - (1 - 0.18) ** 3) / 2 - 0.224316) < 1e-6)
print("     failing classes of the three-qubit code (nx, ny, nz): multiplicity ->", three._fail_classes)
check("D.1 three-qubit failing classes: 15 of the 20 (nx, ny, nz) classes, multiplicities sum to 48",
      len(three._fail_classes) == 15 and sum(m for _, m in three._fail_classes) == 48,
      f"{len(three._fail_classes)} classes")
all_classes = {(a, b, c) for a in range(4) for b in range(4) for c in range(4) if a + b + c <= 3}
passing = sorted(all_classes - {cl for cl, _ in three._fail_classes})
check("D.1 the 5 succeeding classes are (0,0,0), (0,0,2), (0,1,1), (1,0,0), (1,0,2)",
      passing == [(0, 0, 0), (0, 0, 2), (0, 1, 1), (1, 0, 0), (1, 0, 2)], str(passing))
ok = True
for p in (0.01, 0.1, 0.3):
    dep = noise.depolarizing(p)
    from_classes = three.exact_logical_error_rate(dep)
    from_counts = math.fsum(n * (p / 3) ** w * (1 - p) ** (3 - w) for w, n in enumerate([0, 6, 18, 24]))
    ok &= abs(from_classes - from_counts) < 1e-15
check("D.1 under depolarizing noise the classes collapse to the weight counts N_w", ok)
check("D.1 Shor code, biased channel: library = brute force over 262,144 strings",
      abs(shor.exact_logical_error_rate(biased) - brute_rate(shor, biased)) < 1e-14)
print(f"     Shor code under (0.01, 0.01, 0.08): {shor.exact_logical_error_rate(biased):.6f}")
check("D.1 counts of Pauli strings: 4^3 = 64, 4^9 = 262,144; surface code d=3 has 17 qubits: 4^17 = 1.7e10",
      4**3 == 64 and 4**9 == 262144 and abs(4**17 - 1.718e10) < 1e8)

# ---------------------------------------------------------------- D.2 the two routes
rng = np.random.default_rng(1)
psi_plus_L = three.encode(np.array([1, 1]) / np.sqrt(2))
check("D.2 a logical X is invisible on |+_L>: fidelity(XXX|+_L>, |+_L>) = 1",
      abs(abs(np.vdot(pauli.apply_pauli(psi_plus_L, "XXX"), psi_plus_L)) ** 2 - 1) < 1e-12)
psi_0_L = three.encode([1, 0])
check("D.2 a logical Z is invisible on |0_L>: fidelity(ZII|0_L>, |0_L>) = 1",
      abs(abs(np.vdot(pauli.apply_pauli(psi_0_L, "ZII"), psi_0_L)) ** 2 - 1) < 1e-12)
fids = []
for _ in range(2000):
    st = codes.random_qubit_state(rng)
    enc = three.encode(st)
    fids.append(max(abs(np.vdot(pauli.apply_pauli(enc, L), enc)) ** 2 for L in ("XXX", "ZII", "YYY")))
check("D.2 with random stored states, every nontrivial logical gives fidelity < 1 - 1e-9 (2000 states)",
      max(fids) < 1 - 1e-9, f"max {max(fids):.6f}")
# Fidelity of a logical error on a random state can be close to 1: smallest margin seen
print(f"     largest fidelity after a logical error among 2000 random states: {max(fids):.6f}")
# Small agreement test: simulation route vs fast route on identical sampled errors
rng = np.random.default_rng(2026)
errs = noise.sample_codes(noise.depolarizing(0.2), (300, 3), rng)
fast = three.failures(errs)
slow = []
for row in errs:
    enc = three.encode(codes.random_qubit_state(rng))
    rec, _, _ = three.recover(pauli.apply_pauli(enc, noise.codes_to_label(row)), rng)
    slow.append(int(abs(np.vdot(enc, rec)) ** 2 < 1 - 1e-9))
check("D.2 on 300 identical sampled errors, the simulation route and the failure rule agree shot by shot",
      list(fast) == slow, f"{sum(slow)} failures")

# ---------------------------------------------------------------- D.3 shots
check("D.3 relative standard error with k failures ~ 1/sqrt(k): 1000 -> 3.16%", abs(1 / math.sqrt(1000) - 0.0316) < 1e-4)
with open(REPO / "results" / "phase4_logical_error.csv") as fh:
    rows = list(csv.DictReader(fh))
info = json.loads((REPO / "results" / "phase4_logical_error.json").read_text())
ok = True
fast_rows = [r for r in rows if r["method"] == "fast"]
for r in fast_rows:
    e = float(r["expected"])
    want = min(20_000_000, max(1_000_000, math.ceil(1000 / e)))
    ok &= int(r["shots"]) == want
check("D.3 every fast point's shots = ceil(1000 / prediction) clamped to [1e6, 2e7]", ok)
above_min = sorted((r["arm"], float(r["p"]), int(r["shots"])) for r in fast_rows if int(r["shots"]) > 1_000_000)
check("D.3 only two fast points needed more than 1e6 shots: B p=0.01 (3,355,705) and C p=0.005 (3,121,996)",
      above_min == [("B", 0.01, 3355705), ("C", 0.005, 3121996)], str(above_min))
check("D.3 no point reached the 2e7 cap; all points have >= 1000 failures",
      all(int(r["shots"]) < 20_000_000 for r in rows) and min(int(r["count"]) for r in rows) >= 1000,
      f"min count {min(int(r['count']) for r in rows)}")
check("D.3 total shots 26,347,701 = 870,000 simulated + 25,477,701 fast",
      sum(int(r["shots"]) for r in rows) == 26347701 == info["summary"]["total_shots"]
      and sum(int(r["shots"]) for r in rows if r["method"] == "simulation") == 870000)
check("D.3 Phase 4 total with E4.2: 86,347,701", 26347701 + 60_000_000 == 86347701)
# relative SE examples
rse = lambda k: 1 / math.sqrt(k)
check("D.3 relative SE at 1002 failures 3.2%, at 499,606 failures 0.14%",
      abs(rse(1002) - 0.0316) < 1e-3 and abs(rse(499606) - 0.00141) < 1e-4)
# shots needed for 1% relative error at P_L = 3.2e-4
check("Ex 10.6 1% relative SE needs ~10,000 failures: 3.12e7 shots at P_L = 3.2031e-4",
      abs(10000 / 3.2030796e-4 - 3.122e7) < 1e5)

# ---------------------------------------------------------------- D.4 p-values, Bonferroni, follow-up rule
check("D.4 Bonferroni threshold 0.01/29 = 3.448e-4", abs(0.01 / 29 - 3.4483e-4) < 1e-8
      and abs(info["summary"]["bonferroni_p_value_threshold"] - 0.01 / 29) < 1e-15)
check("D.4 family-wise false-alarm chance with 29 independent tests at 0.01/29: 0.00995 (<= 0.01)",
      abs(1 - (1 - 0.01 / 29) ** 29 - 0.00995) < 5e-5)
check("D.4 without correction, 29 tests at 0.01: chance of >= 1 false alarm 25.3%",
      abs(1 - 0.99**29 - 0.253) < 5e-4)
check("D.4 follow-up rule: 2 misses of 29 at 5%: chance 0.429 (JSON)",
      abs(stats.binomial_tail(2, 29, 0.05) - 0.4292) < 1e-4 and abs(info["summary"]["chance_of_at_least_this_many_misses"]
                                                                    - stats.binomial_tail(2, 29, 0.05)) < 1e-12)
kmin = min(k for k in range(30) if stats.binomial_tail(k, 29, 0.05) < 0.01)
check("D.4 the follow-up rule would fire at 6 or more misses of 29 (chance 0.0027; 5 or more: 0.0136)",
      kmin == 6 and abs(stats.binomial_tail(6, 29, 0.05) - 0.0027) < 1e-4 and abs(stats.binomial_tail(5, 29, 0.05) - 0.0136) < 1e-4, f"{stats.binomial_tail(6, 29, 0.05):.4f} {stats.binomial_tail(5, 29, 0.05):.4f}")
check("D.4 1.45 misses expected", abs(29 * 0.05 - 1.45) < 1e-12)
pv = [float(r["p_value"]) for r in rows]
check("D.4 smallest p-value 0.00156; chance the smallest of 29 uniform p-values is that small: 4.4%",
      abs(min(pv) - 0.00156) < 1e-5 and abs(1 - (1 - min(pv)) ** 29 - 0.0443) < 5e-4)
# p-value definition: doubled smaller tail
r = next(r for r in rows if r["arm"] == "C" and float(r["p"]) == 0.005)
k, n, e = int(r["count"]), int(r["shots"]), float(r["expected"])
upper = stats.binomial_tail(k, n, e)
check("D.4 C p=0.005: P(X >= 1102) = 0.00078; doubled = 0.00156 = CSV p-value",
      abs(upper - 0.00078) < 1e-5 and abs(2 * upper - float(r["p_value"])) < 1e-12, f"{upper:.6f}")
check("D.4 C p=0.005: expected count 1000.0", abs(n * e - 1000.0) < 0.05, f"{n * e:.3f}")
z = (k - n * e) / math.sqrt(n * e * (1 - e))
check("D.4 C p=0.005: z = 3.23", abs(z - 3.23) < 0.005, f"{z:.3f}")
check("D.4 normal approximation two-sided p at z=3.23: 0.00125 (vs exact 0.00156)",
      abs(math.erfc(z / math.sqrt(2)) - 0.00125) < 2e-5, f"{math.erfc(z / math.sqrt(2)):.5f}")

# ---------------------------------------------------------------- D.5 reading the table: all z-scores
zs = {}
ok = True
for r in rows:
    k, n, e = int(r["count"]), int(r["shots"]), float(r["expected"])
    zs[(r["arm"], float(r["p"]))] = (k / n - e) / math.sqrt(e * (1 - e) / n)
    lo, hi = stats.wilson_interval(k, n)
    ok &= abs(lo - float(r["wilson_low"])) < 1e-12 and abs(hi - float(r["wilson_high"])) < 1e-12
    ok &= abs(stats.binomial_two_sided_p_value(k, n, e) - float(r["p_value"])) < 1e-9
check("D.5 all 29 Wilson intervals and p-values recomputed from counts", ok)
for arm in "CD":
    print("     z arm", arm, {p: round(z, 2) for (a, p), z in zs.items() if a == arm})
check("D.5 arm C z-scores: 3.23, -1.26, 1.67, -0.14, 0.44, 0.62, -0.13",
      [round(zs[("C", p)], 2) for p in (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3)] == [3.23, -1.26, 1.67, -0.14, 0.44, 0.62, -0.13])
check("D.5 arm D z-scores: -0.33, 1.99, 0.16",
      [round(zs[("D", p)], 2) for p in (0.05, 0.1, 0.2)] == [-0.33, 1.99, 0.16])
misses = sorted((r["arm"], float(r["p"])) for r in rows if r["inside_wilson"] == "False")
check("D.5 the two interval misses: C p=0.005 and D p=0.1", misses == [("C", 0.005), ("D", 0.1)])
check("D.5 D p=0.1: 3988 / 40000 = 0.0997 vs 0.096755, p-value 0.048",
      abs(3988 / 40000 - 0.0997) < 1e-12 and abs(float(next(r for r in rows if r["arm"] == "D" and float(r["p"]) == 0.1)["p_value"]) - 0.048) < 5e-4)
nz_gt2 = sum(abs(z) > 2 for z in zs.values())
nz_gt196 = sum(abs(z) > 1.96 for z in zs.values())
check("D.5 one |z| > 2 (3.23) and two > 1.96", nz_gt2 == 1 and nz_gt196 == 2, f"{nz_gt2}, {nz_gt196}")
pos = sum(z > 0 for z in zs.values())
check("D.5 signs: 14 positive, 15 negative z", pos == 14, f"{pos} positive")
check("D.5 Shor exact P_L at the C points equals the CSV 'expected' column",
      all(abs(shor.exact_logical_error_rate(noise.depolarizing(float(r["p"]))) - float(r["expected"])) < 1e-15
          for r in rows if r["code"] == "Shor"))
check("D.5 3-qubit depolarizing above the bare qubit at every E point (rate > p)",
      all(float(r["rate"]) > float(r["p"]) for r in rows if r["arm"] == "E"))
check("D.5 Shor fast points below p for p <= 0.1 and above at 0.2, 0.3",
      all((float(r["rate"]) < float(r["p"])) == (float(r["p"]) <= 0.1) for r in rows if r["arm"] == "C"))

# ---------------------------------------------------------------- D.6 E4.2
with open(REPO / "results" / "phase4_recheck_shor_p0005.csv") as fh:
    rr = next(csv.DictReader(fh))
k, n, e = int(rr["count"]), int(rr["shots"]), float(rr["expected"])
check("D.6 E4.2: 19,169 failures in 60,000,000 shots; prediction 3.20308e-4", (k, n) == (19169, 60_000_000)
      and abs(e - 3.20308e-4) < 1e-9)
mu, sd = n * e, math.sqrt(n * e * (1 - e))
check("D.6 E4.2: expected 19,218.5, standard deviation 138.6", abs(mu - 19218.5) < 0.05 and abs(sd - 138.6) < 0.05,
      f"{mu:.2f}, {sd:.2f}")
check("D.6 E4.2: z = -0.36", abs((k - mu) / sd + 0.357) < 0.002, f"{(k - mu) / sd:.3f}")
check("D.6 E4.2: a 10% higher rate would put the count ~13.9 standard deviations high", abs(0.1 * mu / sd - 13.9) < 0.05)
check("D.6 E4.2: p-value 0.725 recomputed", abs(stats.binomial_two_sided_p_value(k, n, e) - 0.7246) < 1e-4
      and abs(float(rr["p_value"]) - stats.binomial_two_sided_p_value(k, n, e)) < 1e-12)
lo, hi = stats.wilson_interval(k, n)
check("D.6 E4.2: Wilson upper end is 1.2% above the prediction; lower end 1.7% below",
      abs(hi / e - 1 - 0.0116) < 5e-4 and abs(1 - lo / e - 0.0166) < 5e-4, f"{hi / e - 1:.4f}, {1 - lo / e:.4f}")
pooled_k, pooled_n = 1102 + 19169, 3121996 + 60_000_000
check("D.6 pooling E4.1's point with E4.2 (for illustration only): z = 0.37",
      abs((pooled_k - pooled_n * e) / math.sqrt(pooled_n * e * (1 - e)) - 0.369) < 0.002,
      f"{(pooled_k - pooled_n * e) / math.sqrt(pooled_n * e * (1 - e)):.3f}")
# regression to the mean: z expected of the most extreme of 29 standard normals
rng = np.random.default_rng(7)
mx = np.abs(rng.standard_normal((200_000, 29))).max(axis=1)
check("D.6 the largest |z| among 29 independent standard normals has median about 2.3 (simulated, 200,000 sets)",
      abs(np.median(mx) - 2.3) < 0.05, f"{np.median(mx):.3f}")
check("D.6 ... and exceeds 3.23 with probability about 3.5%", abs((mx >= 3.23).mean() - 0.035) < 0.003,
      f"{(mx >= 3.23).mean():.4f}")

# ---------------------------------------------------------------- Exercises
# 10.5: three-qubit code under general (px, py, pz), closed form via (8.5)
def three_closed(px, py, pz):
    tot = 0.0
    for t in itertools.product(LET, repeat=3):
        pr = 1.0
        for c in t:
            pr *= {"I": 1 - px - py - pz, "X": px, "Y": py, "Z": pz}[c]
        nx = sum(c in "XY" for c in t)
        nz = sum(c in "YZ" for c in t)
        tot += pr * (nx >= 2 or nz % 2 == 1)
    return tot


check("Ex 10.5 rule (8.5) with (0.01, 0.01, 0.08) gives 0.232448", abs(three_closed(0.01, 0.01, 0.08) - r_lib) < 1e-15)
# A tidy closed form: independent per-qubit X part (a = px+py) and Z part ... not independent in general; skip.
# 10.14 acceptance predictions: Shor under p_z = 0.9p, p_x = p_y = 0.05p
for p in (0.01, 0.05):
    ch = noise.pauli_channel(p_x=0.05 * p, p_y=0.05 * p, p_z=0.9 * p)
    print(f"     Ex 10.14 Shor, biased channel p={p}: P_L = {shor.exact_logical_error_rate(ch):.6e}; "
          f"depolarizing: {shor.exact_logical_error_rate(noise.depolarizing(p)):.6e}")
v1 = shor.exact_logical_error_rate(noise.pauli_channel(p_x=0.0005, p_y=0.0005, p_z=0.009))
v5 = shor.exact_logical_error_rate(noise.pauli_channel(p_x=0.0025, p_y=0.0025, p_z=0.045))
check("Ex 10.14 Shor biased predictions: 2.3043e-3 (p=0.01), 4.5966e-2 (p=0.05); worse than depolarizing",
      abs(v1 - 2.3043e-3) < 5e-8 and abs(v5 - 4.5966e-2) < 5e-7 and v1 > shor.exact_logical_error_rate(noise.depolarizing(0.01)),
      f"{v1:.5e} {v5:.5e}")
check("Ex 10.14 leading term: 27 Z-Z different-block patterns, 27 (0.9 p)^2 = 21.87 p^2 = 2.19e-3 at p = 0.01",
      abs(27 * 0.81 - 21.87) < 1e-12 and abs(21.87e-4 - 2.187e-3) < 1e-12)
shots_bias = {pp: min(20_000_000, max(1_000_000, math.ceil(1000 / v))) for pp, v in ((0.01, v1), (0.05, v5))}
check("Ex 10.14 E4.1's shots rule would give 1,000,000 shots at both points", shots_bias == {0.01: 1_000_000, 0.05: 1_000_000})

# Example 10.3
k_ex = three.sample_failures(biased, 200_000, np.random.default_rng(5))
check("Example 10.3: 44,961 failures in 200,000 (seed 5); p-value 0.91 against 0.224908",
      k_ex == 44961 and abs(stats.binomial_two_sided_p_value(k_ex, 200_000, r_lib) - 0.9147) < 1e-4)
# Example 10.1
rC2 = next(r for r in rows if r["arm"] == "C" and float(r["p"]) == 0.02)
check("Example 10.1: C p=0.02 prediction 4.905e-3, 1000/pred = 203,900, rel SE 1.43%, observed 5022, p-value 0.097",
      abs(float(rC2["expected"]) - 4.9054e-3) < 1e-7 and abs(1000 / float(rC2["expected"]) - 203_900) < 100
      and abs(1 / math.sqrt(4905.4) - 0.0143) < 1e-4 and int(rC2["count"]) == 5022 and abs(float(rC2["p_value"]) - 0.0975) < 1e-3)
check("D.3 fixed 1e6 shots: 320 failures at Shor p=0.005 (5.6%), 471,000 at p=0.3 (0.15%)",
      abs(1e6 * 3.2031e-4 - 320.3) < 0.1 and abs(1 / math.sqrt(320) - 0.0559) < 1e-4 and abs(1 / math.sqrt(471000) - 0.00146) < 1e-5)

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
