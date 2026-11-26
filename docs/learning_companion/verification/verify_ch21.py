"""Checks for Chapter 21 (Monte Carlo statistics for rare failures: intervals, tests, multiple comparisons, exact bounds).

Run from the repository root:  python docs/learning_companion/verification/verify_ch21.py
Read-only: imports the repository, SciPy; reads results/phase3_calibration.csv and results/phase9_low_p_check.csv/.json. Writes
nothing. Exits 1 if a check fails. Deterministic (fixed seeds). Written BEFORE the chapter text (decision L11): expected values are
hand predictions, derived in the comments. Takes about a minute (E9.1's bounds are recomputed for one point).
"""

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats as sps

from qec import decoders, experiment, stats, surface

bad = []
RES = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


# ---------------------------------------------------------------- D.1 binomial model and relative precision
# DERIVED: Var(k) = n P (1-P); relative standard error of P_hat = sqrt((1-P)/(nP)) ~ 1/sqrt(expected failures).
# 1000 expected failures (the repository's ceil(1000/P) shot rule) -> 3.16% relative standard error.
check("D.1 1000 expected failures -> relative standard error 1/sqrt(1000) = 3.16%", f"{1 / math.sqrt(1000):.4f}" == "0.0316")
e91 = list(csv.DictReader(open(RES / "phase9_low_p_check.csv")))
k_ex = int(next(r["count"] for r in e91 if r["sampler"] == "seeded" and r["basis"] == "z" and r["p"] == "0.001"))
check("D.1 E9.1 seeded, Z, p = 0.001: 30,727 failures -> relative standard error 0.57%",
      k_ex == 30727 and f"{1 / math.sqrt(k_ex):.4f}" == "0.0057")

# ---------------------------------------------------------------- D.2 intervals: Wilson vs Clopper-Pearson, exact coverage
# Clopper-Pearson (exact) has coverage >= 95% at every p (by construction); Wilson is close to 95% but can dip below.
cp = lambda k, n, a=0.05: (0.0 if k == 0 else sps.beta.ppf(a / 2, k, n - k + 1), 1.0 if k == n else sps.beta.ppf(1 - a / 2, k + 1, n - k))
ok = all(max(abs(x - y) for x, y in zip(stats.clopper_pearson_interval(k, n), cp(k, n))) < 1e-9
         for k, n in ((0, 100), (3, 1000), (50, 1000), (1000, 1000000), (12617, 400000000)))
check("D.2 stats.clopper_pearson_interval equals SciPy's beta-quantile formula (5 cases, 1e-9)", ok)


def coverage(n, p, interval):
    ks = np.arange(n + 1)
    pmf = sps.binom.pmf(ks, n, p)
    keep = pmf > 1e-15
    return float(sum(w for k, w in zip(ks[keep], pmf[keep]) if interval(int(k), n)[0] <= p <= interval(int(k), n)[1]))


cov = {p: (coverage(1000, p, stats.wilson_interval), coverage(1000, p, cp)) for p in (0.001, 0.005, 0.01, 0.05)}
print("     exact coverage at n = 1000 (Wilson, Clopper-Pearson):", {p: (round(a, 4), round(b, 4)) for p, (a, b) in cov.items()})
check("D.2 exact coverage at n = 1000: Clopper-Pearson >= 0.95 at p = 0.001, 0.005, 0.01, 0.05; Wilson within 0.90-0.99",
      all(b >= 0.95 for _, b in cov.values()) and all(0.90 <= a <= 0.99 for a, _ in cov.values()))
check("D.2 Wilson dips below 95% somewhere among these p (it is not 'exact')", any(a < 0.95 for a, _ in cov.values()))
# The repository's shot rule aims at >= 1000 expected failures; there Wilson's coverage should be close to 95%, which is what the
# follow-up rule (5% misses expected) assumes. Prediction: within 0.945-0.955 at n = 1e6, p = 1e-3 and n = 2e7, p = 5e-5.
cov_big = [coverage(1_000_000, 1e-3, stats.wilson_interval), coverage(20_000_000, 5e-5, stats.wilson_interval)]
check("D.2 at about 1000 expected failures Wilson's exact coverage is 0.945-0.955 (n = 1e6, p = 1e-3; n = 2e7, p = 5e-5)",
      all(0.945 <= c <= 0.955 for c in cov_big), str([round(c, 4) for c in cov_big]))
# Where the repository uses each: Wilson in experiment.evaluate_point/evaluate_bounds; Clopper-Pearson in no script or judge
srcs = {f: f.read_text() for f in list(Path("scripts").glob("*.py")) + [Path("src/qec/experiment.py")]}
check("D.2 Clopper-Pearson is not used by any experiment script or by qec.experiment (only provided in qec.stats, with tests)",
      not any("clopper" in t for t in srcs.values()) and "wilson_interval" in srcs[Path("src/qec/experiment.py")])

# ---------------------------------------------------------------- D.3 exact binomial test (incl. the bounds version of E9.1)
ok, worst = True, 1.0
for r in e91:
    n, k, lo, hi = int(r["shots"]), int(r["count"]), float(r["lower"]), float(r["upper"])
    pv = min(1.0, 2 * min(sps.binom.cdf(k, n, lo), sps.binom.sf(k - 1, n, hi)))
    # (tolerance 1e-5 relative: for n = 4e8 SciPy's and the repository's tail sums differ at the 1e-6 level; a first version
    # demanded 1e-9 and failed on rounding alone)
    ok &= abs(pv - float(r["p_value"])) <= 1e-5 * pv + 1e-12
    worst = min(worst, pv)
    ev = experiment.evaluate_bounds(k, n, lo, hi)
    ok &= abs(ev["p_value"] - pv) <= 1e-5 * pv + 1e-12 and ev["inside_wilson"] == (r["inside_wilson"] == "True")
check("D.3 E9.1: all 12 bound p-values = 2 min(P(X<=k | lower), P(X>=k | upper)) (SciPy and experiment.evaluate_bounds); smallest 0.44",
      ok and f"{worst:.2f}" == "0.44", f"smallest {worst:.4f}")
check("D.3 E9.1: all 12 Wilson intervals touch the allowed range", all(r["inside_wilson"] == "True" for r in e91))

# ---------------------------------------------------------------- D.4 two-sample test (Fisher) on E9.1's Sinter/seeded pairs
pairs = {}
for r in e91:
    pairs.setdefault((r["basis"], r["p"]), {})[r["sampler"]] = (int(r["count"]), int(r["shots"]))
ok, pmin = True, 1.0
for key, d in pairs.items():
    (k1, n1), (k2, n2) = d["sinter"], d["seeded"]
    mine = stats.two_sample_p_value(k1, n1, k2, n2)
    ref = sps.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1]
    ok &= abs(mine - ref) < 1e-6
    pmin = min(pmin, mine)
check("D.4 E9.1: 6 Sinter-vs-seeded Fisher p-values, stats.two_sample_p_value = SciPy's fisher_exact (1e-6); smallest 0.29",
      len(pairs) == 6 and ok and f"{pmin:.2f}" == "0.29", f"smallest {pmin:.4f}")
# Example (hand): Z, p = 0.0005: 19,531 vs 19,699 of 1e8 each -> difference 168, SE sqrt(2 x 19,615) = 198 -> z = -0.85, p about 0.40
k1, k2 = 19531, 19699
z = (k1 - k2) / math.sqrt(k1 + k2)
check("Example 21.2 hand normal approximation: z = -0.85, two-sided p about 0.40, close to Fisher's exact value",
      f"{z:.2f}" == "-0.85" and abs(2 * sps.norm.sf(abs(z)) - stats.two_sample_p_value(k1, 10**8, k2, 10**8)) < 0.01,
      f"normal {2 * sps.norm.sf(abs(z)):.4f}, Fisher {stats.two_sample_p_value(k1, 10**8, k2, 10**8):.4f}")

# ---------------------------------------------------------------- D.5 multiple comparisons
# Bonferroni: family-wise error <= m x (alpha/m) = alpha; with independent tests exactly 1 - (1 - alpha/m)^m.
# (hand value 0.00996 was wrong in the last digit; 1 - (1 - 0.01/12)^12 = 0.009954)
check("D.5 E9.1 thresholds 0.01/12 = 8.3e-4 and 0.01/6 = 1.7e-3; exact family-wise error for 12 independent tests 0.00995 <= 0.01",
      f"{0.01 / 12:.1e}" == "8.3e-04" and f"{0.01 / 6:.1e}" == "1.7e-03" and f"{1 - (1 - 0.01 / 12) ** 12:.5f}" == "0.00995")
check("D.5 without correction, 12 tests at 0.01 each: family-wise error 1 - 0.99^12 = 0.114", f"{1 - 0.99 ** 12:.3f}" == "0.114")

# ---------------------------------------------------------------- D.6 the follow-up trigger
info = json.load(open(RES / "phase9_low_p_check.json"))["summary"]
print("     E9.1 summary:", {k: info[k] for k in info if k in ("verdict", "follow_up_required")} if isinstance(info, dict) else info)
misses = sum(r["inside_wilson"] != "True" for r in e91)
below = sum(stats.two_sample_p_value(*d["sinter"], *d["seeded"]) < 0.05 for d in pairs.values())
check("D.6 E9.1 follow-up trigger: 0 of 12 intervals miss and 0 of 6 pairs below 0.05 -> chance 1, no follow-up",
      misses == 0 and below == 0 and stats.binomial_tail(0, 12, 0.05) == 1.0)
# Hand example (my first values, 0.038 and 0.0084, were wrong; corrected after computing): 7 misses among 50 random points:
# P(X >= 7 | Bin(50, 0.05)) = 0.0118 -> just above 1%, no follow-up; 8 misses: 0.0032 -> follow-up
check("Example 21.3 P(Bin(50, 0.05) >= 7) = 0.0118 (no follow-up); P(>= 8) = 0.0032 (follow-up)",
      f"{stats.binomial_tail(7, 50, 0.05):.4f}" == "0.0118" and f"{stats.binomial_tail(8, 50, 0.05):.4f}" == "0.0032",
      f"{stats.binomial_tail(7, 50, 0.05):.4f}, {stats.binomial_tail(8, 50, 0.05):.4f}")

# ---------------------------------------------------------------- D.7 sampler calibration E3.2, re-derived
cal = list(csv.DictReader(open(RES / "phase3_calibration.csv")))
LOG = {"A: bit flips": (0.009, 1.011, 98), "B: Pauli codes": (-0.014, 1.004, 95), "C: repetition n=3 decoding": (0.003, 1.025, 107)}
ok, tot_miss = True, 0
for name, (mz, mz2, mi) in LOG.items():
    rs = [r for r in cal if r["sampler"] == name]
    n, q = int(rs[0]["shots"]), float(rs[0]["expected"])
    ks = np.array([int(r["count"]) for r in rs])
    zz = (ks - n * q) / math.sqrt(n * q * (1 - q))
    m = sum(not (stats.wilson_interval(int(k), n)[0] <= q <= stats.wilson_interval(int(k), n)[1]) for k in ks)
    ok &= len(rs) == 2000 and f"{zz.mean():+.3f}" == f"{mz:+.3f}" and f"{(zz**2).mean():.3f}" == f"{mz2:.3f}" and m == mi
    tot_miss += m
check("D.7 E3.2 table re-derived from the 6,000 counts: mean z, mean z^2 and Wilson misses (98, 95, 107) match the log; pooled 300",
      ok and tot_miss == 300)
# False-alarm rate of the nine checks for CORRECT samplers. Union bound with normal / chi-square approximations:
#   |mean z| >= 0.08: mean z ~ N(0, 1/2000)         -> 2 Phi(-0.08 sqrt(2000)) = 3.5e-4 per sampler
#   mean z^2 outside (0.9, 1.1): 2000 mean z^2 ~ chi2(2000)  -> about 1.6e-3
#   misses outside [70, 130]: Bin(2000, 0.05) (if Wilson's miss rate is 5%) -> about 1.7e-3
# Sum per sampler ~ 3.6e-3; three samplers ~ 1.1%  (prediction: the docstring's "about 2%" is an overstatement; true rate ~ 1%)
pz = 2 * sps.norm.sf(0.08 * math.sqrt(2000))
pz2 = sps.chi2.sf(2200, 2000) + sps.chi2.cdf(1800, 2000)
pm = sps.binom.cdf(69, 2000, 0.05) + sps.binom.sf(130, 2000, 0.05)
union = 3 * (pz + pz2 + pm)
print(f"     union bound: per sampler |mean z| {pz:.2e}, mean z^2 {pz2:.2e}, misses {pm:.2e}; three samplers {union:.4f}")
check("D.7 union bound on E3.2's false-alarm rate (approximations above): about 1.1%", 0.009 < union < 0.013, f"{union:.4f}")
# Monte Carlo of the whole procedure with exact binomial counts (6000 replicate calibrations)
rng = np.random.default_rng([2026, 21, 7])
R = 6000
fails = np.zeros(R, dtype=bool)
for name in LOG:
    rs = [r for r in cal if r["sampler"] == name]
    n, q = int(rs[0]["shots"]), float(rs[0]["expected"])
    ks = rng.binomial(n, q, size=(R, 2000))
    zz = (ks - n * q) / math.sqrt(n * q * (1 - q))
    zc = sps.norm.ppf(0.975)
    ph = ks / n
    centre = (ph + zc**2 / (2 * n)) / (1 + zc**2 / n)
    half = zc * np.sqrt(ph * (1 - ph) / n + zc**2 / (4 * n * n)) / (1 + zc**2 / n)
    miss = ((centre - half > q) | (centre + half < q)).mean(axis=1)
    fails |= (np.abs(zz.mean(axis=1)) >= 0.08) | (zz.__pow__(2).mean(axis=1) <= 0.9) | (zz.__pow__(2).mean(axis=1) >= 1.1) \
        | (miss < 0.035) | (miss > 0.065)
fa = int(fails.sum())
lo, hi = stats.wilson_interval(fa, R)
print(f"     simulated false-alarm rate: {fa}/{R} = {fa / R:.4f}, 95% interval [{lo:.4f}, {hi:.4f}]")
check("D.7 simulated false-alarm rate of E3.2's rule for correct samplers is about 1% (95% interval entirely below 2%)",
      hi < 0.02, f"{fa / R:.4f} [{lo:.4f}, {hi:.4f}]")
# Power remark in the docstring: "mean z^2 would be about 8 standard deviations above the limit" if mean z^2 were 1.27.
sd1 = math.sqrt(2 / 2000)
sd_over = math.sqrt(2 * 1.27**2 / 2000)
print(f"     (1.27 - 1.1)/sd = {(1.27 - 1.1) / sd1:.2f}; (1.27 - 1.0)/sd = {(1.27 - 1.0) / sd1:.2f}; "
      f"with the over-dispersed sd: {(1.27 - 1.1) / sd_over:.2f}")
check("D.7 power: 1.27 is 8.5 sd above 1.0 but 5.4 sd above the limit 1.1 (4.2 sd with the larger spread of an over-dispersed "
      "sampler); detection is essentially certain either way",
      f"{(1.27 - 1.0) / sd1:.1f}" == "8.5" and f"{(1.27 - 1.1) / sd1:.1f}" == "5.4" and f"{(1.27 - 1.1) / sd_over:.1f}" == "4.2"
      and sps.norm.sf(-(1.27 - 1.1) / sd_over) > 0.9999)

# ---------------------------------------------------------------- D.8 exact bounds from fault sets (E9.1)
circ = surface.memory_circuit(3, 3, "z", p=0.001)
probs, dets, obs = decoders.fault_list(circ)
fs = json.load(open(RES / "phase9_low_p_check.json"))["fault_sets"]["z"]
check("D.8 fault list (Z basis, d = 3, r = 3): 219 faults; C(219,2) = 23,871 pairs; C(219,3) = 1,726,669 triples",
      len(probs) == 219 == fs["faults"] and math.comb(219, 2) == 23871 == fs["pairs"] and math.comb(219, 3) == 1726669)
# Own Poisson-binomial distribution (independent faults) vs the repository's
dist = np.zeros(5)
dist[0] = 1.0
for q in probs:
    dist[1:] = dist[1:] * (1 - q) + dist[:-1] * q
    dist[0] *= 1 - q
check("D.8 own Poisson-binomial P(0..4 faults) = decoders.fault_number_distribution (1e-12)",
      np.allclose(dist, decoders.fault_number_distribution(probs, 4), atol=1e-12))
lam = probs.sum()
tail = 1 - dist[:4].sum()
print(f"     lambda = sum of fault probabilities = {lam:.5f}; P(> 3 faults) = {tail:.3e}; Poisson approximation {1 - sps.poisson.cdf(3, lam):.3e}")
# (I predicted agreement within 2%; it is 8.7%: a sum of independent Bernoullis with unequal p has smaller variance than a
# Poisson count with the same mean, so the Poisson tail overestimates. The repository's exact recursion is what is used.)
check("D.8 P(more than 3 faults) = 2.86e-5 exactly; the Poisson tail with lambda = sum p_i = 0.171 overestimates it (3.11e-5, +8.7%)",
      f"{tail:.2e}" == "2.86e-05" and f"{1 - sps.poisson.cdf(3, lam):.2e}" == "3.11e-05" and f"{lam:.3f}" == "0.171")
terms = decoders.fault_set_terms(circ, 3)
check("D.8 0 single faults and 3,483 of 23,871 pairs fool the decoder (Z basis), as pinned in E9.1; 499,413 triples at p = 0.001 "
      "(E10.1's table; E9.1's 499,285 is for p = 0.0002)",
      terms[1]["failing"] == 0 and terms[2]["failing"] == 3483 == fs["failing_pairs"] and terms[3]["failing"] == 499413,
      f"triples failing {terms[3]['failing']}")
lower = math.fsum(t["probability"] for t in terms)
upper = lower + tail
row = next(r for r in e91 if r["basis"] == "z" and r["p"] == "0.001" and r["sampler"] == "seeded")
check("D.8 recomputed bounds, Z, p = 0.001: [7.6314e-4, 7.9174e-4] = the CSV's (rel. 1e-9)",
      abs(lower - float(row["lower"])) < 1e-9 * lower and abs(upper - float(row["upper"])) < 1e-9 * upper
      and f"{lower:.4e}" == "7.6314e-04" and f"{upper:.4e}" == "7.9174e-04", f"[{lower:.6e}, {upper:.6e}]")
gap = {(r["basis"], r["p"]): (float(r["upper"]) - float(r["lower"])) / float(r["lower"]) for r in e91 if r["sampler"] == "seeded"}
check("D.8 relative width of the bounds: 3.75% (Z) and 3.34% (X) at p = 0.001; 0.16% (Z) at p = 0.0002 (log: 3.3% to 3.7%)",
      f"{gap[('z', '0.001')]:.4f}" == "0.0375" and f"{gap[('x', '0.001')]:.4f}" == "0.0334" and f"{gap[('z', '0.0002')]:.4f}" == "0.0016",
      str({k: round(v, 4) for k, v in gap.items()}))
# Leading order: P_L ~ sum over failing pairs of p_i p_j; the pair term dominates the lower bound at small p
check("D.8 at p = 0.001 the pair term is the largest part of the lower bound (pairs > triples > singles = 0)",
      terms[2]["probability"] > terms[3]["probability"] > terms[1]["probability"] == 0.0,
      f"pairs {terms[2]['probability']:.3e}, triples {terms[3]['probability']:.3e}")

# ---------------------------------------------------------------- D.9 how many shots
# To detect a relative deviation delta of a rate P with a two-sided level alpha and power 1 - beta (normal approximation):
#   n ~ (z_{1-alpha/2} + z_{1-beta})^2 / (delta^2 P).  E9.1-like: delta = 3%, P = 7.7e-4, alpha = 0.01/12, power 80% -> 2.5e7 shots.
za, zb = sps.norm.isf(0.01 / 24), sps.norm.isf(0.2)
n_need = (za + zb) ** 2 / (0.03**2 * 7.7e-4)
check("D.9 shots to detect a 3% deviation at P = 7.7e-4 (alpha 0.01/12, power 80%): about 2.5e7 (E9.1 used 4e7)",
      2.4e7 < n_need < 2.6e7, f"{n_need:.3e}")
check("D.9 E9.1's expected failures: 4e8 x 3.15e-5 = 12,600 (rel. SE 0.89%); 4e7 x 7.7e-4 = 30,800 (0.57%) (log: 0.6% to 0.9%)",
      f"{1 / math.sqrt(4e8 * 3.15e-5):.4f}" == "0.0089" and f"{1 / math.sqrt(4e7 * 7.7e-4):.4f}" == "0.0057")

# ---------------------------------------------------------------- exercises
check("Ex 21.5 Clopper-Pearson for 0 failures in n shots: upper limit 1 - 0.025^(1/n); n = 1000 -> 3.68e-3 ('rule of 3.7/n')",
      f"{1 - 0.025 ** (1 / 1000):.2e}" == "3.68e-03" and abs(stats.clopper_pearson_interval(0, 1000)[1] - (1 - 0.025 ** (1 / 1000))) < 1e-9)
cx = surface.memory_circuit(3, 3, "x", p=0.001)
tx = decoders.fault_set_terms(cx, 2)
fx = json.load(open(RES / "phase9_low_p_check.json"))["fault_sets"]["x"]
check("Ex 21.11 X basis: 221 faults, 0 failing singles, 3,870 of 24,310 failing pairs (= E9.1's JSON)",
      len(decoders.fault_list(cx)[0]) == 221 == fx["faults"] and tx[1]["failing"] == 0 == fx["failing_singles"]
      and tx[2]["failing"] == 3870 == fx["failing_pairs"] and math.comb(221, 2) == 24310 == fx["pairs"])
check("Ex 21.6 shots for P = 1e-5 at 1000 expected failures: 1e8; for P = 1e-6: 1e9", math.ceil(1000 / 1e-5) == 10**8)
check("Ex 21.7 Wilson for k = 0, n = 1000: upper limit z^2/(n + z^2) = 3.83e-3",
      f"{stats.wilson_interval(0, 1000)[1]:.2e}" == "3.83e-03")

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
