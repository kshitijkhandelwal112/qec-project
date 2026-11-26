"""Checks for Chapter 27 (designing follow-up investigations).

Run from the repository root:  python docs/learning_companion/verification/verify_ch27.py
Read-only: imports the repository, NumPy, SciPy; reads results/phase9_pilot.json, results/phase9_threshold.csv/.json,
results/phase10_pilot.json, results/phase10_compare.csv and docs/experiment_plan.md. Writes nothing. Exits 1 if a check fails.
Deterministic. Written BEFORE the chapter text (decision L11). Most numbers here are PLANNING ESTIMATES built on measured costs and
on stated assumptions; each check says which part is measured and which is assumed. A few seconds.
"""

import csv
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from scipy import stats as sps

from qec import threshold

bad = []
RES = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


# ---------------------------------------------------------------- D.1 from open question to plan: the anatomy of a plan
plan = Path("docs/experiment_plan.md").read_text()
heads = re.findall(r"^## (\d+)\. (.+)$", plan, re.M)
check("D.1 the Phase 10 plan has 12 numbered sections, from 'The question in plain words' to 'Amendments'",
      len(heads) == 12 and heads[0][1].startswith("The question") and heads[-1][1] == "Amendments", str([h[1] for h in heads]))

# ---------------------------------------------------------------- D.2 baselines: what already exists and can be reused
rows = list(csv.DictReader(open(RES / "phase9_threshold.csv")))
seeded = [r for r in rows if r["sampler"] == "seeded"]
check("D.2 a reusable, reproducible baseline for r = d exists: 440 seeded points (d = 3..11, both bases, 44 p), each with its Stim seed",
      len(seeded) == 440 and len({r["stim_seed"] for r in seeded}) == 440 and {r["rounds"] == r["distance"] for r in seeded} == {True})

# ---------------------------------------------------------------- D.3 shot budgets from the cost guide
c9 = {int(k): v for k, v in json.load(open(RES / "phase9_pilot.json"))["settings_for_main_run"]["cost_by_distance"].items()}
check("D.3 Phase 9 cost guide (plain, per million shots, p <= 0.012): 0.8, 6.2, 22.7, 59.1, 134.2 core-seconds for d = 3..11",
      [f"{c9[d]:.1f}" for d in (3, 5, 7, 9, 11)] == ["0.8", "6.2", "22.7", "59.1", "134.2"])
ratios = json.load(open(RES / "phase10_pilot.json"))["settings_for_main_run"]["correlated_over_plain_decoding_time"]
check("D.3 Phase 10 pilot: correlated decoding costs 2.2 to 3.3 times plain decoding", f"{min(ratios.values()):.1f}" == "2.2"
      and f"{max(ratios.values()):.1f}" == "3.3")
k = np.polyfit(np.log([5, 7, 9, 11]), np.log([c9[d] for d in (5, 7, 9, 11)]), 1)[0]
print(f"     cost ~ d^k over d = 5..11: k = {k:.2f}")
# (predicted 3.9-4.2; the fit over d = 5..11 gives 3.88, the local exponent between 9 and 11 is 4.09)
check("D.3 cost grows roughly like d^3.9 over d = 5..11 (log-log slope 3.88; computed)", f"{k:.2f}" == "3.88", f"{k:.2f}")
# Design A (B4): new arm r = 2d for d = 3..9, both bases, the 44-point grid, 1e6 shots per point.
# ASSUMPTION: cost per shot proportional to the number of rounds (twice the pilot's cost at r = d).
per_p = 2 * sum(c9[d] for d in (3, 5, 7, 9))
budgetA = per_p * 44 * 2          # core-seconds for 1e6 shots per point (cost is per million shots)
check("D.3 design A budget (assumed cost x2 for r = 2d): 2 x 88.8 = 177.6 core-s per p and basis; 44 p x 2 bases = 4.3 core-hours "
      "(26 min on 10 cores), plus a pilot", f"{per_p:.1f}" == "177.6" and f"{budgetA / 3600:.1f}" == "4.3" and f"{budgetA / 3600 / 10 * 60:.0f}" == "26",
      f"{budgetA:.0f} core-s")
# What precision does 1e6 shots per point buy? E9.3's bootstrap sd of a per-shot pair crossing is about 2.5e-5.
J = json.load(open(RES / "phase9_threshold.json"))
sds = [e["sd"] for e in J["estimates"] if e["sampler"] == "seeded" and e["metric"] == "per_shot" and e["estimate"].startswith("crossing")]
sd = float(np.mean(sds))
# (predicted range 2.3e-5..2.7e-5 was too narrow: it is 2.09e-5..2.84e-5; the mean 2.5e-5 held)
check("D.3 E9.3 (seeded, per shot) pair-crossing bootstrap sd: 2.1e-5 to 2.8e-5, mean 2.50e-5",
      f"{min(sds):.1e}" == "2.1e-05" and f"{max(sds):.1e}" == "2.8e-05" and f"{sd:.2e}" == "2.50e-05",
      f"{min(sds):.2e}..{max(sds):.2e}, mean {sd:.2e}")
m = 6                                      # 3 pairs (3-5, 5-7, 7-9) x 2 metrics
za, zb = sps.norm.isf(0.01 / m / 2), sps.norm.isf(0.2)
delta = (za + zb) * math.sqrt(2) * sd
# (predicted about 1.3e-4; it is 1.41e-4, because z_(1 - 0.01/12) = 3.14 is larger than my rough 2.9)
check("D.4 smallest shift between two independent crossings detectable with alpha = 0.01/6 (two-sided), power 80%: 1.4e-4 (2.3% of 0.0062)",
      f"{delta:.2e}" == "1.41e-04", f"z_a {za:.2f}, delta {delta:.2e}")
check("D.4 the rule's family-wise false-alarm rate is at most 0.01 (Bonferroni over 6 comparisons); exactly 1 - (1 - 0.01/6)^6 = 0.00996 if independent",
      f"{1 - (1 - 0.01 / 6) ** 6:.5f}" == "0.00996")
pw = sps.norm.cdf(2e-4 / (math.sqrt(2) * sd) - za)
check("D.4 power against a shift of 2e-4 (about 3% of the crossing): above 0.99", pw > 0.99, f"{pw:.4f}")

# ---------------------------------------------------------------- D.5 worked design: rounds != d -- what does the toy model predict?
# Toy (Chapter 22 (22.2)): per-round rate e = A x^((d+1)/2), x = p / p_th. Per shot with r rounds: s = (1 - (1 - 2e)^r)/2 ~ r e.
# DERIVED prediction 1: with r = c d for any constant c, the small-e per-shot crossing is x = d/(d+2) whatever c is.
# DERIVED prediction 2: with the SAME r for every d, the per-shot curves cross where the per-round ones do (x = 1).
def toy_cross(d1, d2, r1, r2, A=0.002):
    f = lambda x: threshold.per_shot_rate(A * x ** ((d2 + 1) / 2), r2) - threshold.per_shot_rate(A * x ** ((d1 + 1) / 2), r1)
    lo, hi = 0.3, 1.5
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


t1 = [toy_cross(d, d + 2, d, d + 2) for d in (3, 5, 7)]
t2 = [toy_cross(d, d + 2, 2 * d, 2 * (d + 2)) for d in (3, 5, 7)]
t3 = [toy_cross(d, d + 2, 9, 9) for d in (3, 5, 7)]
print(f"     toy crossings (x = p/p_th): r = d {[round(x, 4) for x in t1]}; r = 2d {[round(x, 4) for x in t2]}; r = 9 fixed {[round(x, 4) for x in t3]}")
check("D.5 toy model, exact conversion (A = 0.002): r = d and r = 2d give nearly the same per-shot crossings (within 1%), both near d/(d+2)",
      all(abs(a / b - 1) < 0.01 for a, b in zip(t1, t2)) and all(abs(a - d / (d + 2)) < 0.02 for a, d in zip(t1, (3, 5, 7))))
check("D.5 toy model: with a fixed r for all d, the per-shot crossing sits at the per-round crossing x = 1 (within 1%)",
      all(abs(x - 1) < 0.01 for x in t3))
# Existing data that bear on the toy model: the per-shot / per-round ratio of E9.3's crossings (Chapter 22: 0.51-0.76) vs d/(d+2)
EST = {(e["sampler"], e["basis"], e["metric"], e["estimate"]): e["value"] for e in J["estimates"]}
rr = [EST[("seeded", "z", "per_shot", f"crossing_{a}_{b}")] / EST[("seeded", "z", "per_round", f"crossing_{a}_{b}")] for a, b in ((3, 5), (5, 7), (7, 9))]
check("D.5 E9.3's measured per-shot/per-round crossing ratios (0.50, 0.63, 0.70) are below the toy's 0.60, 0.71, 0.78: the toy is not quantitative, "
      "which is why design A tests it instead of assuming it", all(r < d / (d + 2) for r, d in zip(rr, (3, 5, 7))), str([round(x, 3) for x in rr]))

# ---------------------------------------------------------------- D.6 worked design: R beyond d = 11
B = [r for r in csv.DictReader(open(RES / "phase10_compare.csv")) if r["part"] == "B"]
pl = {(r["basis"], int(r["distance"])): int(r["plain"]) / int(r["shots"]) for r in B if r["p"] == "0.003"}
R = {(r["basis"], int(r["distance"])): float(r["ratio"]) for r in B if r["p"] == "0.003"}
# HYPOTHESES (extrapolations, not results): plain rate falls by the last factor per step; R grows by the fitted factor 1.444 (Z)
f_last = pl[("z", 9)] / pl[("z", 11)]
plain13 = pl[("z", 11)] / f_last
corr13 = plain13 / (R[("z", 11)] * 1.444)
shots13 = 1000 / corr13
cost13 = 117.1 * (13 / 11) ** k                 # both decoders + sampling at d = 11, p = 0.004 (E10.2), scaled by d^k
hours = shots13 / 1e6 * cost13 / 3600
print(f"     d = 13 (Z, p = 0.003; HYPOTHESIS): plain {plain13:.2e}, correlated {corr13:.2e}, shots for 1000 correlated failures {shots13:.2e}, "
      f"cost {cost13:.0f} core-s per million, {hours:.1f} core-hours")
check("D.6 design B estimate (extrapolated; HYPOTHESIS): at d = 13, p = 0.003 (Z) about 8e-5 plain and 1.3e-5 correlated failures per shot; "
      "about 7-8e7 shots for 1000 correlated failures; roughly 4-6 core-hours per (basis, p)",
      7e-5 < plain13 < 9e-5 and 1.1e-5 < corr13 < 1.5e-5 and 6.5e7 < shots13 < 9e7 and 4 < hours < 6.5,
      f"{plain13:.2e}, {corr13:.2e}, {shots13:.2e}, {hours:.1f} h")
# Precision of R from the paired counts the design would get (delta method, Chapter 24 (24.5)), with plan-like counts
a_, b_, c_ = 600, 5300, 400     # both, only plain, only correlated: ~5,900 plain and ~1,000 correlated failures
se = math.sqrt((b_ + c_) / ((a_ + b_) * (a_ + c_)))
# (my mental arithmetic gave se 0.07 and +-14%; (5300 + 400) / (5900 x 1000) = 9.7e-4, so se = 0.031 and the half-width is about 6%)
check("D.6 with about 1000 correlated failures (and 5,900 plain) the relative half-width of R's 95% interval is about 6% (se of log R 0.031)",
      f"{se:.3f}" == "0.031" and f"{math.exp(1.96 * se) - 1:.3f}" == "0.063", f"se {se:.4f}, half-width {math.exp(1.96 * se) - 1:.3f}")

# ---------------------------------------------------------------- exercises
check("Ex 27.4 cost of one more distance (d = 13) on Phase 9's grid, one sampler, both bases: about 6.5 core-hours (Chapter 23)",
      5.5 < c9[11] * (13 / 11) ** 4.09 * 88 / 3600 < 7.5)
# (follows the corrected D.4 value: 1.41e-4 / 2 = 7.1e-5)
check("Ex 27.5 with 4e6 shots per point the detectable shift of D.4 halves to 7.1e-5 (sd scales as 1/sqrt(shots); assumption)",
      f"{(za + zb) * math.sqrt(2) * sd / 2:.1e}" == "7.1e-05", f"{(za + zb) * math.sqrt(2) * sd / 2:.2e}")

check("Ex 27.5 four times the shots costs four times as much: 4 x 4.3 = 17.4 core-hours for design A", f"{4 * budgetA / 3600:.1f}" == "17.4")
# Ex 27.7: +-10% half-width -> se = ln(1.1)/1.96 = 0.0486; with plain = 6 x correlated and both = 0.55 x correlated (as at d = 11:
# a = 271 of 491), (b + c)/((a+b)(a+c)) = (7 - 1.1) C / (6 C^2) -> C = 5.9 / (6 se^2) = 416
se10 = math.log(1.1) / 1.96
Cn = 5.9 / (6 * se10 ** 2)
check("Ex 27.7 about 420 correlated failures give R's 95% interval about +-10% (plain/correlated ~ 6, both ~ 0.55 x correlated)",
      400 < Cn < 430, f"{Cn:.0f}")

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
