"""Numerical checks for the learning companion, session 1.

Every number quoted in these documents that is not copied from REPORT.md or a results
file is recomputed here, where possible in two independent ways (a formula and a brute-force
enumeration), and where the repository has a function for it, against that function as well.

Run from the repository root with the project's virtual environment:

    source .venv/bin/activate
    python docs/learning_companion/verification/verify_session1.py

Read-only: it imports `qec` and reads `results/`; it writes nothing.
Each check prints PASS or FAIL; the script exits with status 1 if anything fails.
"""

import csv
import itertools
import math
import sys
from pathlib import Path

import numpy as np

from qec import classical, codes, gf2, noise, stats

REPO = Path(__file__).resolve().parents[3]
failures = []


def check(name, condition, detail=""):
    print(f"{'PASS' if condition else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not condition:
        failures.append(name)


def close(a, b, rel=1e-12, abs_=1e-15):
    return math.isclose(a, b, rel_tol=rel, abs_tol=abs_)


# ---------------------------------------------------------------- Chapter 1: probability
print("\n== Chapter 1: probability of independent errors")

# Binomial pmf by formula against brute-force enumeration of all 2^n patterns.
for n, p in [(3, 0.1), (5, 0.1), (7, 0.01)]:
    brute = [0.0] * (n + 1)
    for pattern in itertools.product([0, 1], repeat=n):
        w = sum(pattern)
        brute[w] += p**w * (1 - p) ** (n - w)
    formula = [math.comb(n, w) * p**w * (1 - p) ** (n - w) for w in range(n + 1)]
    check(f"binomial pmf n={n}, p={p}: formula = enumeration",
          all(close(a, b) for a, b in zip(brute, formula)),
          "P(W=w) = " + ", ".join(f"{x:.6g}" for x in formula))
    repo = [stats.binomial_pmf(w, n, p) for w in range(n + 1)]
    check(f"binomial pmf n={n}, p={p}: repo stats.binomial_pmf agrees",
          all(close(a, b, rel=1e-10) for a, b in zip(repo, formula)))

# "At least one error among n" = 1 - (1-p)^n
for n, p in [(7, 0.01), (100, 0.01), (1000, 0.001)]:
    print(f"     info: P(at least one of {n} bits flips | p={p}) = {1 - (1 - p) ** n:.6f}")
check("1 - 0.97^100 is about 0.95 (QFF Part 2, sec 5.1 table: 0.97^100 = 5%)",
      abs(0.97**100 - 0.0476) < 0.0005, f"0.97^100 = {0.97**100:.4f}")

# Standard error and Wilson interval examples
for k, n in [(0, 10), (12, 1000), (1000, 1_000_000)]:
    lo, hi = stats.wilson_interval(k, n)
    z = 1.959963984540054
    ph = k / n
    centre = (ph + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    mine = (max(0.0, centre - half), min(1.0, centre + half))
    check(f"Wilson 95% interval k={k}, n={n}: own formula = repo",
          close(lo, mine[0], rel=1e-9, abs_=1e-12) and close(hi, mine[1], rel=1e-9),
          f"[{lo:.6g}, {hi:.6g}]; standard error sqrt(p(1-p)/n) = {math.sqrt(ph * (1 - ph) / n):.4g}")

# Rule of three: k = 0 in n shots, 95% upper limit about 3/n (Clopper-Pearson exact: 1-0.025^(1/n))
n = 1000
cp = stats.clopper_pearson_interval(0, n)[1]
check("k=0, n=1000: Clopper-Pearson upper limit = 1 - 0.025^(1/n) (about 3.7/n)",
      close(cp, 1 - 0.025 ** (1 / n), rel=1e-6), f"{cp:.6g} vs 3/n = {3 / n}")

# Relative error with k failures: about 1/sqrt(k)
for k in (100, 1000, 10000):
    print(f"     info: relative standard error with {k} failures ~ 1/sqrt(k) = {1 / math.sqrt(k):.3f}")

# A small seeded Monte Carlo of the repetition code (used as an illustration in Chapter 1/2)
rng = np.random.default_rng(2026)
shots, p = 100_000, 0.1
flips = (rng.random((shots, 3)) < p).astype(np.uint8)
fails = int((flips.sum(axis=1) >= 2).sum())
lo, hi = stats.wilson_interval(fails, shots)
exact = 3 * p**2 - 2 * p**3
check("seeded Monte Carlo (seed 2026, 100,000 shots, p=0.1): Wilson interval contains 3p^2-2p^3",
      lo <= exact <= hi, f"{fails} failures, rate {fails / shots:.5f}, [{lo:.5f}, {hi:.5f}], exact {exact:.5f}")

# ---------------------------------------------------------------- Chapter 2: repetition code
print("\n== Chapter 2: the repetition code")


def majority_fail_enumeration(n, p):
    total = 0.0
    for pattern in itertools.product([0, 1], repeat=n):
        if sum(pattern) > n // 2:
            total += p ** sum(pattern) * (1 - p) ** (n - sum(pattern))
    return total


for p in (0.01, 0.1, 0.2, 0.5):
    f3 = 3 * p**2 - 2 * p**3
    check(f"n=3, p={p}: 3p^2-2p^3 = enumeration = repo formula",
          close(f3, majority_fail_enumeration(3, p))
          and close(f3, classical.repetition_failure_probability(3, p), rel=1e-10),
          f"{f3:.6g}")
    f5 = 10 * p**3 - 15 * p**4 + 6 * p**5
    check(f"n=5, p={p}: 10p^3-15p^4+6p^5 = enumeration = repo formula",
          close(f5, majority_fail_enumeration(5, p))
          and close(f5, classical.repetition_failure_probability(5, p), rel=1e-10),
          f"{f5:.6g}")

# Break-even of repetition codes is p = 1/2: f(p) < p for 0 < p < 1/2
grid = np.linspace(0.001, 0.499, 499)
check("n=3: 3p^2-2p^3 < p on (0, 1/2), equal at 1/2",
      all(3 * q**2 - 2 * q**3 < q for q in grid) and close(3 * 0.25 - 2 * 0.125, 0.5))
check("p - (3p^2-2p^3) = p(1-p)(1-2p) at sample points",
      all(close(q - (3 * q**2 - 2 * q**3), q * (1 - q) * (1 - 2 * q)) for q in grid))

# Suppression factor at small p: f3/p ~ 3p
print(f"     info: p=0.001: 3p^2-2p^3 = {3e-6 - 2e-9:.6g}, ratio to p = {(3e-6 - 2e-9) / 1e-3:.4g}")

# Saved Phase 1 result: read two rows and recompute their formula column
rows = list(csv.DictReader(open(REPO / "results/phase1_classical_mc.csv")))
r = next(x for x in rows if x["code"] == "repetition n=3" and float(x["p"]) == 0.01)
check("results/phase1_classical_mc.csv: repetition n=3, p=0.01 formula column = 3p^2-2p^3",
      close(float(r["formula"]), 3e-4 - 2e-6, rel=1e-9),
      f"shots {r['shots']}, failures {r['failures']}, Wilson [{float(r['wilson_low']):.4g}, {float(r['wilson_high']):.4g}]")

# ---------------------------------------------------------------- Chapter 3: GF(2)
print("\n== Chapter 3: GF(2) linear algebra")
A = [[1, 1, 0, 1],
     [0, 1, 1, 1],
     [1, 0, 1, 0]]
r_, piv = gf2.rref(A)
print("     info: rref of A =\n", r_, "pivots", piv)
check("rank of worked-example matrix A is 2", gf2.rank(A) == 2)
N = gf2.nullspace(A)
check("null space of A has 4 - 2 = 2 basis vectors, each with A x = 0",
      N.shape == (2, 4) and not gf2.matmul(A, N.T).any(), f"basis rows {N.tolist()}")
brute_null = [v for v in itertools.product([0, 1], repeat=4) if not gf2.matmul(A, v).any()]
check("brute force: A x = 0 has exactly 2^2 = 4 solutions", len(brute_null) == 4, str(brute_null))
# third row = first + second
check("row3 = row1 + row2 over GF(2)", (gf2.add(A[0], A[1]) == np.array(A[2])).all())
x = gf2.solve(A, [1, 0, 1])
check("solve A x = (1,0,1): a solution exists and satisfies it",
      x is not None and (gf2.matmul(A, x) == np.array([1, 0, 1])).all(), f"x = {None if x is None else x.tolist()}")
check("solve A x = (1,0,0): no solution (inconsistent: row3 = row1 + row2 forces b3 = b1 + b2)",
      gf2.solve(A, [1, 0, 0]) is None)

# ---------------------------------------------------------------- Chapter 4: linear codes
print("\n== Chapter 4: linear codes and Hamming(7,4)")
ham = classical.hamming_7_4()
H = ham.H
for j in range(7):
    e = np.zeros(7, dtype=np.uint8)
    e[j] = 1
    s = ham.syndrome(e)
    check(f"Hamming: syndrome of a flip at position {j + 1} spells {j + 1} in binary",
          int("".join(map(str, s)), 2) == j + 1, f"syndrome {s.tolist()}")
cw = ham.codewords()
weights = sorted(cw.sum(axis=1).tolist())
check("Hamming(7,4): 16 codewords, weight distribution 1x0, 7x3, 7x4, 1x7",
      len(cw) == 16 and weights.count(0) == 1 and weights.count(3) == 7 and weights.count(4) == 7
      and weights.count(7) == 1)
check("Hamming(7,4): distance 3", ham.distance() == 3)
check("Hamming(7,4): k = 4, data positions", ham.k == 4, f"data_positions = {ham.data_positions}")
for p in (0.01, 0.1):
    formula = 1 - (1 - p) ** 7 - 7 * p * (1 - p) ** 6
    check(f"Hamming p={p}: 1-(1-p)^7-7p(1-p)^6 = repo exact_block_error_rate = repo formula",
          close(formula, ham.exact_block_error_rate(p), rel=1e-10)
          and close(formula, classical.hamming_7_4_failure_probability(p), rel=1e-10), f"{formula:.6g}")
# Every weight-2 error is decoded wrongly (decoder turns it into a weight-3 codeword)
wrong = 0
for pos in itertools.combinations(range(7), 2):
    e = np.zeros(7, dtype=np.uint8)
    e[list(pos)] = 1
    decoded = ham.decode(e)  # sent codeword 0000000
    wrong += int(decoded.any())
check("Hamming: all 21 weight-2 errors are decoded to a wrong codeword", wrong == 21)
# Example: message 1011
msg = np.array([1, 0, 1, 1], dtype=np.uint8)
c = ham.encode(msg)
check("Hamming encode/extract round trip for message 1011", (ham.extract_message(c) == msg).all(),
      f"codeword {c.tolist()}")

rep3 = classical.repetition_code(3)
check("repetition n=3 as LinearCode: H = [[1,1,0],[0,1,1]], k=1, d=3",
      rep3.H.tolist() == [[1, 1, 0], [0, 1, 1]] and rep3.k == 1 and rep3.distance() == 3)

# ---------------------------------------------------------------- Project explanation numbers
print("\n== Project explanation: numbers recomputed")

# per-shot <-> per-round, Phase 9 study note worked example 1
for d, s in [(3, 0.082563), (5, 0.129969)]:
    e = (1 - (1 - 2 * s) ** (1 / d)) / 2
    print(f"     info: d={d}, per-shot s={s} -> per-round e={e:.6f}")
check("per round, d=3, s=0.082563 -> e = 0.029192", abs((1 - (1 - 2 * 0.082563) ** (1 / 3)) / 2 - 0.029192) < 5e-7)

# Odd number of flips in d independent rounds: s = (1 - (1-2e)^d)/2, check by enumeration
for d, e in [(3, 0.03), (5, 0.01)]:
    brute = sum(e ** sum(f) * (1 - e) ** (d - sum(f))
                for f in itertools.product([0, 1], repeat=d) if sum(f) % 2 == 1)
    check(f"P(odd number of flips in {d} rounds, e={e}) = (1-(1-2e)^d)/2", close(brute, (1 - (1 - 2 * e) ** d) / 2))

# Shor code break-even, recomputed from the failing-pattern counts in project-state.md
N_shor = [0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783]
shor = codes.shor_code()
check("Shor failing counts by weight (repo enumeration) equal project-state.md",
      shor.count_failing_patterns_by_weight() == N_shor)


def shor_rate(p):
    return sum(N * (p / 3) ** w * (1 - p) ** (9 - w) for w, N in enumerate(N_shor))


lo_, hi_ = 1e-6, 0.5
for _ in range(80):
    mid = (lo_ + hi_) / 2
    lo_, hi_ = (mid, hi_) if shor_rate(mid) < mid else (lo_, mid)
check("Shor break-even with a bare qubit at p = 0.1049 (own bisection)", abs(lo_ - 0.1049) < 5e-5, f"{lo_:.5f}")
check("Shor: weight-1 errors all corrected (27 of 27), 117 of 324 weight-2 errors fail",
      N_shor[1] == 0 and math.comb(9, 2) * 9 == 324)

three = codes.three_qubit_code()
check("3-qubit code, depolarizing: failing counts 0, 6, 18, 24",
      three.count_failing_patterns_by_weight() == [0, 6, 18, 24])
# the 3-qubit code under depolarizing is worse than a bare qubit at every p tested
worse = all(three.exact_logical_error_rate(noise.depolarizing(q)) > q for q in (0.001, 0.01, 0.1, 0.3))
check("3-qubit code under depolarizing noise has a higher logical error rate than a bare qubit", worse,
      f"p=0.01: {three.exact_logical_error_rate(noise.depolarizing(0.01)):.5f}")

# Phase 10 worked example from results/phase10_compare.csv: Z basis, d=11, p=0.003
rows = list(csv.DictReader(open(REPO / "results/phase10_compare.csv")))
r = next(x for x in rows if x["part"] == "B" and x["basis"] == "z" and x["distance"] == "11" and x["p"] == "0.003")
a, b, c_ = int(r["both"]), int(r["only_plain"]), int(r["only_correlated"])
R = (a + b) / (a + c_)
se = math.sqrt((b + c_) / ((a + b) * (a + c_)))
check("Phase 10, Z, d=11, p=0.003: R = (both + only_plain)/(both + only_correlated) matches the CSV",
      close(R, float(r["ratio"]), rel=1e-12),
      f"shots {r['shots']}, plain {r['plain']}, correlated {r['correlated']}, both {a}, only plain {b}, "
      f"only correlated {c_}, R = {R:.3f}, 95% [{R * math.exp(-1.96 * se):.3f}, {R * math.exp(1.96 * se):.3f}]")
check("Phase 10 ratio interval by the delta method reproduces the CSV interval to 3 digits",
      abs(R * math.exp(-1.96 * se) - float(r["ratio_low"])) < 2e-3 and abs(R * math.exp(1.96 * se) - float(r["ratio_high"])) < 2e-3)

rows9 = list(csv.DictReader(open(REPO / "results/phase9_threshold.csv")))
pt = [x for x in rows9 if x["sampler"] == "sinter" and x["basis"] == "z" and x["p"] == "0.001"]
print("     info: Phase 9, Z basis, p = 0.001, Sinter: " +
      "; ".join(f"d={x['distance']}: {x['count']} of {x['shots']} ({float(x['rate']):.2g})" for x in pt))

# Small-p slope of the Phase 9 curves: a distance-d code needs about (d+1)/2 faults to fail,
# so rate ~ p^((d+1)/2) and the log-log slope between p = 0.001 and 0.002 should be near (d+1)/2.
by = {(int(x["distance"]), float(x["p"])): int(x["count"]) / int(x["shots"])
      for x in rows9 if x["sampler"] == "sinter" and x["basis"] == "z"}
for d in (3, 5, 7, 9, 11):
    slope = math.log(by[(d, 0.002)] / by[(d, 0.001)]) / math.log(2)
    check(f"Phase 9 (E9.3, Z, Sinter): log-log slope d={d} between p=0.001 and 0.002 within 0.2 of (d+1)/2",
          abs(slope - (d + 1) / 2) < 0.2, f"slope {slope:.2f} vs {(d + 1) / 2}")

print()
if failures:
    print(f"{len(failures)} check(s) FAILED:", *failures, sep="\n  ")
    sys.exit(1)
print("All checks passed.")
