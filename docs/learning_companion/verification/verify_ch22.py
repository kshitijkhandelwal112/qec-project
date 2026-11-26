"""Checks for Chapter 22 (thresholds: theory, finite-size crossings, per shot vs per round, fits and the bootstrap).

Run from the repository root:  python docs/learning_companion/verification/verify_ch22.py
Read-only: imports the repository, NumPy, SciPy; reads results/phase9_threshold.csv/.json, results/phase9_pilot.csv/.json and
results/phase9_bootstrap_calibration.csv. Writes nothing. Exits 1 if a check fails. Deterministic (fixed seeds). Written BEFORE the
chapter text (decision L11): expected values are hand predictions, derived in the comments. Takes under a minute.
"""

import csv
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats as sps

from qec import decoders, stats, threshold

bad = []
RES = Path("results")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


rows = list(csv.DictReader(open(RES / "phase9_threshold.csv")))
for r in rows:
    r["distance"], r["shots"], r["count"], r["p"] = int(r["distance"]), int(r["shots"]), int(r["count"]), float(r["p"])
J = json.load(open(RES / "phase9_threshold.json"))
EST = {(e["sampler"], e["basis"], e["metric"], e["estimate"]): e for e in J["estimates"]}


def count(sampler, basis, d, p):
    return next(r["count"] for r in rows if r["sampler"] == sampler and r["basis"] == basis and r["distance"] == d
                and abs(r["p"] - p) < 1e-9)


# ---------------------------------------------------------------- D.1 one exact crossing (code capacity, Chapter 18)
# Exact lookup-decoder curves of Phase 8 (counts N_w of failing weight-w bit-flip patterns): d = 3 and d = 5 cross at 0.0925.
N3 = [0, 0, 18, 56, 57, 69, 28, 18, 9, 1]
N5 = [0, 0, 0, 292, 4333, 25814, 88170, 254740, 539644, 1042924, 1591492, 2240902, 2549751, 2650549,
      2216498, 1677268, 1000051, 541931, 225960, 88930, 27316, 8317, 2008, 300, 25, 1]
rate = lambda N, p: decoders.rate_from_counts(N, p, 1 - p)
lo, hi = 0.05, 0.15
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if rate(N5, mid) < rate(N3, mid) else (lo, mid)
cross_cc = (lo + hi) / 2
check("D.1 exact code-capacity curves of d = 3 and d = 5 cross at 0.0925; below it d = 5 is better",
      f"{cross_cc:.4f}" == "0.0925" and rate(N5, 0.05) < rate(N3, 0.05) and rate(N5, 0.15) > rate(N3, 0.15), f"{cross_cc:.6f}")

# ---------------------------------------------------------------- D.2 fanning out: local slopes ~ (d+1)/2
# E9.3, Sinter, Z basis, 1e7 shots at p = 0.001 and 0.002 (log table). Slope log(k2/k1)/log 2; hand values:
#   d=3: 30124/7730 = 3.897 -> 1.96;  d=5: 10234/1322 = 7.74 -> 2.95;  d=7: 2781/170 = 16.36 -> 4.03;
#   d=9: 704/24 -> 4.87;  d=11: 187/3 -> 5.96.  Prediction: within 0.15 of (d+1)/2 for d = 3, 5, 7 (thousands of failures);
#   within 2 standard errors for d = 9, 11 (24 and 3 failures at p = 0.001).
slopes, ok = {}, True
for d in (3, 5, 7, 9, 11):
    k1, k2 = count("sinter", "z", d, 0.001), count("sinter", "z", d, 0.002)
    s = math.log(k2 / k1) / math.log(2)
    se = math.sqrt(1 / k1 + 1 / k2) / math.log(2)
    slopes[d] = (round(s, 2), round(se, 2))
    ok &= (abs(s - (d + 1) / 2) < 0.15) if d <= 7 else (abs(s - (d + 1) / 2) < 2 * se)
check("D.2 local slope of log P_L against log p between 0.001 and 0.002 is (d+1)/2 (d = 3, 5, 7 within 0.15; 9, 11 within 2 se)",
      ok, str(slopes))
fac = [count("sinter", "z", d, 0.001) / count("sinter", "z", d + 2, 0.001) for d in (3, 5, 7, 9)]
check("D.2 at p = 0.001 each step in distance divides the failures by 5.8, 7.8, 7.1, 8 (log: 'about 6 to 8')",
      [f"{f:.1f}" for f in fac] == ["5.8", "7.8", "7.1", "8.0"], str([round(f, 2) for f in fac]))
fac4 = [count("sinter", "z", d, 0.004) / count("sinter", "z", d + 2, 0.004) for d in (3, 5, 7, 9)]
check("D.2 at p = 0.004 each step divides by less than 2 (1.50, 1.76, 1.86, 1.95)", all(f < 2 for f in fac4),
      str([round(f, 2) for f in fac4]))

# ---------------------------------------------------------------- D.3 the toy model of drifting per-shot crossings
# If per-round rate were A x^((d+1)/2), x = p/p_th, per-shot ~ d A x^((d+1)/2); d x^((d+1)/2) = (d+2) x^((d+3)/2) -> x = d/(d+2)
toy = [d / (d + 2) for d in (3, 5, 7, 9)]
check("D.3 toy model: per-shot crossings at d/(d+2) of p_th = 0.600, 0.714, 0.778, 0.818", [f"{t:.3f}" for t in toy]
      == ["0.600", "0.714", "0.778", "0.818"])
ps = [EST[("sinter", "z", "per_shot", f"crossing_{a}_{b}")]["value"] for a, b in ((3, 5), (5, 7), (7, 9), (9, 11))]
pr = [EST[("sinter", "z", "per_round", f"crossing_{a}_{b}")]["value"] for a, b in ((3, 5), (5, 7), (7, 9), (9, 11))]
check("D.3 E9.3 (Z, Sinter): per-shot crossings rise 0.00624 -> 0.00777, per-round crossings fall 0.01228 -> 0.01029",
      all(x < y for x, y in zip(ps, ps[1:])) and all(x > y for x, y in zip(pr, pr[1:]))
      and [f"{v:.5f}" for v in ps] == ["0.00624", "0.00740", "0.00759", "0.00777"]
      and [f"{v:.5f}" for v in pr] == ["0.01228", "0.01168", "0.01089", "0.01029"])
# Toy ratios of the per-shot crossings to the per-round ones (same pair): hand 0.6..0.82; data: 0.508, 0.634, 0.698, 0.756
ratio = [a / b for a, b in zip(ps, pr)]
check("D.3 per-shot / per-round crossing ratios 0.51, 0.63, 0.70, 0.76 increase with d, as the toy model's direction says "
      "(but are below its values: computed, not predicted)", all(x < y for x, y in zip(ratio, ratio[1:])) and all(r < t for r, t in zip(ratio, toy)),
      str([round(r, 3) for r in ratio]))

# ---------------------------------------------------------------- D.4 per shot vs per round
for d in (1, 2, 3, 4, 5):          # brute force: odd number of flips among d rounds, each with chance e = 0.07
    e = 0.07
    brute = sum(math.prod(e if b else 1 - e for b in bits) for bits in itertools.product((0, 1), repeat=d) if sum(bits) % 2)
    assert abs(brute - threshold.per_shot_rate(e, d)) < 1e-14
check("D.4 s = (1 - (1-2e)^d)/2 equals the enumeration of all 2^d outcomes (d = 1..5) and threshold.per_shot_rate", True)
k3, k5 = count("sinter", "z", 3, 0.0122), count("sinter", "z", 5, 0.0122)
e3, e5 = threshold.per_round_rate(k3 / 1e6, 3), threshold.per_round_rate(k5 / 1e6, 5)
check("D.4 study note's example: p = 0.0122, Z, Sinter: 82,563 and 129,969 failures -> per round 0.029192 and 0.029214",
      (k3, k5) == (82563, 129969) and f"{e3:.6f}" == "0.029192" and f"{e5:.6f}" == "0.029214")
# small-e approximation: s ~ d e (1 - (d-1) e): for e = 0.029192, d = 3: 0.08758 x (1 - 0.0584) = 0.0825 vs 0.082563
check("D.4 s ~ d e - d(d-1) e^2 + ...: d = 3, e = 0.029192 gives 0.0825 (exact 0.082563)",
      f"{3 * e3 - 6 * e3**2:.4f}" == "0.0825")
# (my hand value 0.2591 was wrong: 0.74^-0.8 = 1.2724, so the slope is 0.2545)
check("D.4 per_round_sigma is the slope (1-2s)^(1/r-1)/r times the per-shot sigma (d = 5, s = 0.13: slope 0.2545)",
      abs(threshold.per_round_sigma(0.13, 1.0, 5) - (1 - 0.26) ** (1 / 5 - 1) / 5) < 1e-12 and f"{(0.74) ** (-0.8) / 5:.4f}" == "0.2545")


# ---------------------------------------------------------------- D.5 the pair-crossing estimator, recomputed and re-implemented
def curve(sampler, basis, d, window, per_round=False):
    pts = sorted((r for r in rows if r["sampler"] == sampler and r["basis"] == basis and r["distance"] == d
                  and r["fit_point"] == "True"), key=lambda r: r["p"])
    p = np.array([r["p"] for r in pts]); k = np.array([r["count"] for r in pts]); n = np.array([r["shots"] for r in pts])
    rt, sg = k / n, threshold.binomial_sigma(k, n)
    if per_round:
        rt, sg = threshold.per_round_rate(rt, d), threshold.per_round_sigma(rt, sg, d)
    inside = (p >= window[0] - 1e-9) & (p <= window[1] + 1e-9)
    return p[inside], rt[inside], sg[inside]


W = J["windows"]
win = W["per_shot"]["pairs"]["3_5"]
c3, c5 = curve("sinter", "z", 3, win), curve("sinter", "z", 5, win)
mine = threshold.pair_crossing(c3, c5, win)
check("D.5 threshold.pair_crossing on the CSV (Z, Sinter, per shot, 3 vs 5, window 0.005-0.007, 11 points each) = 0.0062425 (JSON)",
      abs(mine - EST[("sinter", "z", "per_shot", "crossing_3_5")]["value"]) < 1e-12 and len(c3[0]) == 11, f"{mine:.7f}")


def own_crossing(a, b, window):
    # independent: weighted quadratic least squares in (log p, log rate) by the normal equations, then the root of the difference
    def fit(p, r, s):
        X = np.vstack([np.ones_like(p), np.log(p), np.log(p) ** 2]).T
        w = (r / s) ** 2
        return np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (w * np.log(r)))
    diff = fit(*a) - fit(*b)
    roots = [z.real for z in np.roots(diff[::-1]) if abs(z.imag) < 1e-12 and math.log(window[0]) <= z.real <= math.log(window[1])]
    return math.exp(roots[0]) if len(roots) == 1 else math.nan


own = own_crossing(c3, c5, win)
check("D.5 own normal-equation fit + root gives the same crossing (to 1e-8)", abs(own - mine) < 1e-8, f"{own:.9f}")
# all 32 pair estimates (2 samplers x 2 bases x 2 metrics x 4 pairs) recomputed
ok, n = True, 0
for sampler, basis, metric in itertools.product(("sinter", "seeded"), ("z", "x"), ("per_shot", "per_round")):
    for key, w in W[metric]["pairs"].items():
        a, b = map(int, key.split("_"))
        val = threshold.pair_crossing(curve(sampler, basis, a, w, metric == "per_round"), curve(sampler, basis, b, w, metric == "per_round"), w)
        ok &= abs(val - EST[(sampler, basis, metric, f"crossing_{key}")]["value"]) < 1e-12
        n += 1
check("D.5 all 32 pair-crossing values of E9.3 recomputed from the CSV equal the JSON (1e-12)", ok and n == 32)
check("D.5 Phase 8 test: a quadratic fit over 11 exact points in [0.07, 0.12] finds 0.0925 to within 5e-4",
      abs(threshold.pair_crossing(*[(np.linspace(0.07, 0.12, 11), np.array([rate(N, x) for x in np.linspace(0.07, 0.12, 11)]),
                                     0.01 * np.array([rate(N, x) for x in np.linspace(0.07, 0.12, 11)])) for N in (N3, N5)],
                                  window=(0.07, 0.12)) - cross_cc) < 5e-4)

# ---------------------------------------------------------------- D.6 the scaling fit and chi-square
ws = W["per_shot"]["scaling"]
parts = [curve("sinter", "z", d, ws) for d in (3, 5, 7, 9, 11)]
dist = np.concatenate([[d] * len(c[0]) for d, c in zip((3, 5, 7, 9, 11), parts)])
p_all, r_all, s_all = (np.concatenate([c[i] for c in parts]) for i in range(3))
fit = threshold.scaling_fit(dist, p_all, r_all, s_all)
sc = EST[("sinter", "z", "per_shot", "scaling_all")] if ("sinter", "z", "per_shot", "scaling_all") in EST else None
names = sorted({e["estimate"] for e in J["estimates"]})
print("     estimate names:", names)
check("D.6 scaling fit recomputed (Z, Sinter, per shot, all five, window 0.005-0.0088): 100 points, p_th 0.007167, nu 1.29, "
      "chi2/dof 86.4 (dof 95)", len(p_all) == 100 and f"{fit['p_th']:.6f}" == "0.007167" and f"{fit['nu']:.2f}" == "1.29"
      and f"{fit['chi2'] / fit['dof']:.1f}" == "86.4" and fit["dof"] == 95, f"{fit['p_th']:.7f}, {fit['nu']:.3f}, {fit['chi2'] / fit['dof']:.2f}")
crit = sps.chi2.isf(0.01, 95) / 95
# (hand 1.36; it is 1.368)
check("D.6 for 95 degrees of freedom a good fit has chi2/dof below 1.37 (1% level); 86.4 has p-value 0 to machine precision",
      f"{crit:.2f}" == "1.37" and sps.chi2.sf(86.4 * 95, 95) == 0.0, f"{crit:.3f}")
# A fit to exact synthetic scaling data recovers its parameters (the form is self-consistent)
true = (0.0067, 1.4, 0.05, 1.5, 20.0)
dd = np.repeat([3, 5, 7, 9], 11); pp = np.tile(np.linspace(0.0055, 0.0075, 11), 4)
rr = threshold.scaling_curve(true, dd, pp)
f2 = threshold.scaling_fit(dd, pp, rr, 1e-4 * np.ones_like(rr))
check("D.6 scaling_fit recovers exact synthetic parameters (E9.4 part B's truth) with chi2 ~ 0",
      abs(f2["p_th"] - 0.0067) < 1e-9 and abs(f2["nu"] - 1.4) < 1e-6 and f2["chi2"] < 1e-12)

# ---------------------------------------------------------------- D.7 the bootstrap and its calibration (E9.4)
e35 = EST[("sinter", "z", "per_shot", "crossing_3_5")]
check("D.7 E9.3 interval width = 3.9 bootstrap sd (Z, Sinter, per shot, 3-5: sd 2.51e-5, interval [0.006191, 0.006290])",
      f"{(e35['high'] - e35['low']) / e35['sd']:.1f}" == "3.9" and e35["failed"] == 0, f"{(e35['high'] - e35['low']) / e35['sd']:.2f}")
rng = np.random.default_rng([2026, 22, 7])
boot = threshold.bootstrap(lambda k: [threshold.pair_crossing((c3[0], k[:11] / 1e6, threshold.binomial_sigma(k[:11], 1e6)),
                                                              (c5[0], k[11:] / 1e6, threshold.binomial_sigma(k[11:], 1e6)), win)],
                           np.concatenate([np.round(c3[1] * 1e6), np.round(c5[1] * 1e6)]).astype(int), 1_000_000, 400, rng)
sd = float(np.nanstd(boot[:, 0], ddof=1))
check("D.7 own 400-redraw bootstrap of that crossing: sd within 15% of E9.3's 2.51e-5", abs(sd / e35["sd"] - 1) < 0.15, f"{sd:.3e}")
cal = list(csv.DictReader(open(RES / "phase9_bootstrap_calibration.csv")))
LOG = {"A": (400, 399, 382, "0.957", "0.59", "0.993"), "B": (200, 200, 191, "0.955", "0.91", "1.053")}
ok = True
for part, (ne, nw, nc, cv, pv, sr) in LOG.items():
    rs = [r for r in cal if r["part"] == part]
    has = [r for r in rs if r["estimate"] not in ("", "nan")]
    cov = sum(r["covered"] == "True" for r in has)
    est = np.array([float(r["estimate"]) for r in has]); bsd = np.array([float(r["bootstrap_sd"]) for r in has])
    p_cov = stats.binomial_two_sided_p_value(cov, len(has), 0.95)
    ok &= (len(rs), len(has), cov) == (ne, nw, nc) and f"{cov / len(has):.3f}" == cv and f"{p_cov:.2f}" == pv \
        and f"{bsd.mean() / est.std(ddof=1):.3f}" == sr
    print(f"     E9.4 part {part}: {len(rs)} experiments, {len(has)} with estimate, {cov} covered, p {p_cov:.3f}, "
          f"sd ratio {bsd.mean() / est.std(ddof=1):.3f}, bias {est.mean() - float(rs[0]['truth']):.3e} +- {est.std(ddof=1) / math.sqrt(len(est)):.1e}")
check("D.7 E9.4 table re-derived from its CSV: A 382/399 (0.957, p 0.59, sd ratio 0.993); B 191/200 (0.955, p 0.91, 1.053)", ok)
# (my hand value 0.032 was wrong by a factor 10, and 51 is not "the lowest count above 1%": P(<=51) = 0.0028, P(<=52) = 0.0098.
#  So the test's limit corresponds to a one-sided level of about 0.3%, and the observed 51 was itself an unusual result:
#  the reason D9.8 made the calibration a recorded experiment, E9.4.)
check("D.7 the unit test's 'at least 51 of 60': P(Bin(60, 0.95) <= 51) = 0.0028, so getting exactly 51 was unusual (why E9.4 exists)",
      f"{stats.binomial_cdf(51, 60, 0.95):.4f}" == "0.0028" and f"{stats.binomial_cdf(50, 60, 0.95):.4f}" == "0.0007",
      f"P(<=51) {stats.binomial_cdf(51, 60, 0.95):.4f}, P(<=50) {stats.binomial_cdf(50, 60, 0.95):.4f}")

# ---------------------------------------------------------------- D.8 pilot windows re-derived by the written rule
pil = list(csv.DictReader(open(RES / "phase9_pilot.csv")))
settings = json.load(open(RES / "phase9_pilot.json"))["settings_for_main_run"]["windows"]
ok = True
for metric in ("per_shot", "per_round"):
    for a, b in ((3, 5), (5, 7), (7, 9), (9, 11)):
        cen = []
        for basis in ("z", "x"):
            def rt(d):
                m = sorted((r for r in pil if r["basis"] == basis and int(r["distance"]) == d), key=lambda r: float(r["p"]))
                p = np.array([float(r["p"]) for r in m]); v = np.array([int(r["count"]) / int(r["shots"]) for r in m])
                if metric == "per_round":
                    use = v < 0.5
                    v = np.where(use, threshold.per_round_rate(np.where(use, v, 0.0), d), 0.0)
                return p, v
            (p, f1), (_, f2_) = rt(a), rt(b)
            # own straight-line interpolation of log(ratio) in log p, independent of grid_crossings
            x, lr = np.log(p), np.log(f2_ / f1)
            cs = [math.exp(x[i] - lr[i] * (x[i + 1] - x[i]) / (lr[i + 1] - lr[i])) for i in range(len(x) - 1) if lr[i] * lr[i + 1] < 0]
            ok &= len(cs) == 1
            cen.append(cs[0])
        c = sum(cen) / 2
        w = [round(math.floor(c * 0.85 / 0.0002 + 1e-9) * 0.0002, 4), round(math.ceil(c * 1.15 / 0.0002 - 1e-9) * 0.0002, 4)]
        ok &= w == settings[metric]["pairs"][f"{a}_{b}"]["window"] == W[metric]["pairs"][f"{a}_{b}"]
check("D.8 every pair had exactly one rough crossing per basis in the pilot, and the rule gives the 8 windows of E9.2/E9.3", ok)
check("D.8 the main run's fit points do not reuse the pilot's counts (different shots: pilot 1e5 per point, main 1e6)",
      {int(r["shots"]) for r in pil} == {100000} and {r["shots"] for r in rows if r["fit_point"] == "True"} == {1000000})
check("D.8 the fit grid is 0.0050, 0.0052, ..., 0.0136: 44 values", len({r["p"] for r in rows if r["fit_point"] == "True"}) == 44)

check("Example 22.3 counts at p = 0.0062 (d = 3, 5): Sinter 25,372 / 25,652; seeded 25,628 / 25,318 (the samples disagree on the order)",
      [count(sm, "z", d, 0.0062) for sm in ("sinter", "seeded") for d in (3, 5)] == [25372, 25652, 25628, 25318])
# ---------------------------------------------------------------- exercises
# (hand 0.0345 was wrong: 0.6^(1/7) = 0.92963, e = 0.0352)
check("Ex 22.4 per round from per shot: s = 0.2 over d = 7 rounds -> e = 0.0352 (d e = 0.246 would overstate it)",
      f"{threshold.per_round_rate(0.2, 7):.4f}" == "0.0352")
check("Ex 22.5 toy model d x^((d+1)/2) = (d+2) x^((d+3)/2) at d = 11: x = 11/13 = 0.846", f"{11 / 13:.3f}" == "0.846")
e = 0.0292
check("Ex 22.7 d = 3, e = 0.0292: exact s = 0.082584, two-term approximation 0.082484", f"{threshold.per_shot_rate(e, 3):.6f}" == "0.082584"
      and f"{3 * e - 6 * e * e:.6f}" == "0.082484")
lo6, hi6 = stats.wilson_interval(6200, 10**6)
check("Ex 22.6 Wilson half-width for 6,200 of 1e6: 1.54e-4 = 1.96 x 7.85e-5", f"{(hi6 - lo6) / 2:.2e}" == "1.54e-04")
# Ex 22.9 (computed, not predicted): X-basis slopes 1.97, 2.99, 4.28, 5.72, 5.26 (se 0.02, 0.04, 0.11, 0.36, 0.60)
xs = {d: (math.log(count("sinter", "x", d, 0.002) / count("sinter", "x", d, 0.001)) / math.log(2),
          math.sqrt(1 / count("sinter", "x", d, 0.001) + 1 / count("sinter", "x", d, 0.002)) / math.log(2)) for d in (3, 5, 7, 9, 11)}
check("Ex 22.9 X basis slopes (computed): 1.97, 2.99 match (d+1)/2; d = 7 gives 4.28 (2.5 se above 4); d = 9, 11 within 2 se",
      [f"{xs[d][0]:.2f}" for d in (3, 5, 7, 9, 11)] == ["1.97", "2.99", "4.28", "5.72", "5.26"]
      and all(abs(xs[d][0] - (d + 1) / 2) < 2 * xs[d][1] for d in (9, 11)), str({d: (round(a, 2), round(b, 2)) for d, (a, b) in xs.items()}))
check("Ex 22.10 X, seeded, per round, pair 5-7 = 0.01071 (E9.3 table)",
      f"{EST[('seeded', 'x', 'per_round', 'crossing_5_7')]['value']:.5f}" == "0.01071")
check("Ex 22.6 bootstrap of one rate: sd of Binomial(1e6, 0.0062)/1e6 = 7.85e-5",
      f"{math.sqrt(0.0062 * 0.9938 / 1e6):.2e}" == "7.85e-05")

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
