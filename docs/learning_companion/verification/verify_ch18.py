"""Checks for Chapter 18 (decoding I: the decoding problem, degeneracy, lookup tables, decoding graphs, separate X/Z decoding).

Run from the repository root:  python docs/learning_companion/verification/verify_ch18.py
Read-only: imports the repository; writes nothing. Exits 1 if a check fails. Deterministic. Written BEFORE the chapter text
(decision L11): expected values are hand predictions, derived in the comments. Exceptions, marked "computed, not
predicted" (decision L30): the most-likely-class comparison of D.2, explored in the scratchpad first.
Qubit numbering as in src/qec/decoders.py and tests/test_decoders.py: row by row from the top, 0..d^2-1.
"""

import itertools
import math
import sys

import numpy as np

from qec import decoders, noise, surface

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def bits(n):
    """All 2^n patterns, row r = binary of r with qubit 0 as the LOWEST bit (own convention, independent)."""
    return ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.uint8)


X3, Z3 = decoders.surface_problems(3)
X5, Z5 = decoders.surface_problems(5)

# ---------------------------------------------------------------- D.1 the problem and what no decoder can avoid
# Hand (test plan A): d = 3, X errors: checks H_Z = A {0,1,3,4}, B {2,5}, C {3,6}, D {4,5,7,8}; logical (top row) {0,1,2}.
check("D.1 d = 3 X problem: checks A..D and the top-row logical as in the hand table",
      [set(np.flatnonzero(r)) for r in X3.checks] == [{0, 1, 3, 4}, {2, 5}, {3, 6}, {4, 5, 7, 8}]
      and set(np.flatnonzero(X3.logical)) == {0, 1, 2})
# 512 patterns, rank 4 -> 16 syndromes x 32 patterns; kernel (dim 5) = 16 stabilizers + 16 logicals -> 16 per class.
for d, P in ((3, X3), (5, X5)):
    cw = decoders.class_weights(P)
    per_class = cw.sum(axis=2)
    n, m = P.n, P.m
    ok = (per_class == 2 ** (n - m - 1)).all()
    check(f"D.1 d = {d}: {2 ** n} patterns = {2 ** m} syndromes x {2 ** (n - m)}, exactly {2 ** (n - m - 1)} in each class",
          ok)
# Any syndrome-only decoder fails on exactly half: 256 (d = 3), 2^24 = 16,777,216 (d = 5)
for d, P in ((3, X3), (5, X5)):
    for name, make in (("lookup", decoders.LookupDecoder), ("union-find", decoders.UnionFindDecoder)):
        counts = decoders.failing_counts(P, make(P))
        check(f"D.1 d = {d}, {name}: fails on exactly half of all patterns ({2 ** (P.n - 1):,})", sum(counts) == 2 ** (P.n - 1))
# Complement symmetry: all-ones is a logical (odd weight, even overlap with every check) -> N_w + N_(n-w) = C(n, w)
for d, P in ((3, X3), (5, X5)):
    ones = np.ones(P.n, dtype=np.uint8)
    counts = decoders.failing_counts(P, decoders.LookupDecoder(P))
    ok = (not P.syndromes(ones[None]).any() and P.logical_flips(ones[None])[0] == 1
          and all(counts[w] + counts[P.n - w] == math.comb(P.n, w) for w in range(P.n + 1)))
    check(f"D.1 d = {d}: all-ones is a logical; N_w + N_(n-w) = C(n, w) for every w", ok)
# Pauli errors, d = 3: 4^9 = 262,144, 2^8 syndromes, 4 classes of 256 -> any decoder fails on 3/4 = 196,608
lookup3 = decoders.LookupDecoder(X3)
sep = decoders.pauli_failing_counts(X3, Z3, lookup3, decoders.LookupDecoder(Z3))
full = surface.stabilizer_code(3).count_failing_patterns_by_weight()
check("D.1 d = 3 Pauli errors: separate and full lookup both fail on 196,608 = 3/4 of 262,144", sum(sep) == sum(full) == 196608)
# Residual of every correction has no syndrome (contract), all 16 / 4096 syndromes
for d, P in ((3, X3), (5, X5)):
    syn = decoders.all_patterns(P.m)
    for name, make in (("lookup", decoders.LookupDecoder), ("MWPM", decoders.MatchingDecoder),
                       ("union-find", decoders.UnionFindDecoder)):
        corr = make(P).decode(syn)
        check(f"D.1 d = {d}, {name}: every correction reproduces its syndrome ({len(syn)} syndromes)",
              np.array_equal(P.syndromes(corr), syn))

# ---------------------------------------------------------------- D.2 minimum weight vs most likely error vs most likely class
# DERIVED: for i.i.d. flips with p < 1/2, P(pattern) = p^w (1-p)^(n-w) = (1-p)^n x^w, x = p/(1-p) < 1: decreasing in w.
check("D.2 x = p/(1-p) < 1 for p < 1/2, so lighter patterns are likelier (p = 0.01, 0.2, 0.49)",
      all(p / (1 - p) < 1 for p in (0.01, 0.2, 0.49)))
# Own brute-force minimum-weight decoder for d = 3 (own bit convention) gives the same failing counts as LookupDecoder
B = bits(9)
syn_own = (B.astype(int) @ X3.checks.T.astype(int)) % 2
key = syn_own @ (1 << np.arange(4))
wt = B.sum(axis=1)
flip = (B.astype(int) @ X3.logical.astype(int)) % 2
best = {}
for i in np.argsort(wt, kind="stable"):
    best.setdefault(int(key[i]), i)
fails = flip != np.array([flip[best[int(k)]] for k in key])
own_counts = np.bincount(wt[fails], minlength=10).tolist()
check("D.2 own brute-force minimum-weight decoder, d = 3: N = 0,0,18,56,57,69,28,18,9,1 (= LookupDecoder)",
      own_counts == [0, 0, 18, 56, 57, 69, 28, 18, 9, 1] == decoders.failing_counts(X3, lookup3))
# Lightest-correction weights of the 16 syndromes (test plan B): 1 of weight 0, 7 of weight 1, 8 of weight 2.
check("D.2 d = 3: lightest correction weights 0/1/2 for 1/7/8 syndromes; no syndrome is ambiguous (d = 3, 5)",
      np.bincount(lookup3.min_weight).tolist() == [1, 7, 8] and not lookup3.ambiguous.any()
      and not decoders.LookupDecoder(X5).ambiguous.any())

# Most likely CLASS (computed, not predicted; scratchpad first). Class probability = sum_w count[s, b, w] p^w (1-p)^(n-w).


def ml_vs_mw(P, p, cw=None, mw_class=None):
    cw = decoders.class_weights(P) if cw is None else cw
    if mw_class is None:
        mw_class = P.logical_flips(decoders.LookupDecoder(P).decode(decoders.all_patterns(P.m))).astype(int)
    w = np.array([p ** k * (1 - p) ** (P.n - k) for k in range(P.n + 1)])
    prob = cw @ w
    rows = np.arange(len(prob))
    differs = (prob.argmax(axis=1) != mw_class) & (prob[:, 0] != prob[:, 1])
    return 1 - prob[rows, mw_class].sum(), 1 - prob.max(axis=1).sum(), int(differs.sum())


cw3 = decoders.class_weights(X3)
mw3 = X3.logical_flips(lookup3.decode(decoders.all_patterns(4))).astype(int)
grid = [k / 200 for k in range(1, 100)]
check("D.2 d = 3 (computed): most-likely-class decoding = minimum weight on all 16 syndromes for every p = 0.005..0.495",
      all(ml_vs_mw(X3, p, cw3, mw3)[2] == 0 for p in grid))
cw5 = decoders.class_weights(X5)
lookup5 = decoders.LookupDecoder(X5)
mw5 = X5.logical_flips(lookup5.decode(decoders.all_patterns(12))).astype(int)
res = {p: ml_vs_mw(X5, p, cw5, mw5) for p in (0.01, 0.02, 0.05, 0.1, 0.2)}
print("     d = 5 (MW fail, ML fail, syndromes that differ):", {p: (f"{a:.6e}", f"{b:.6e}", c) for p, (a, b, c) in res.items()})
lo, hi = 0.01, 0.05
for _ in range(50):
    mid = (lo + hi) / 2
    (lo, hi) = (lo, mid) if ml_vs_mw(X5, mid, cw5, mw5)[2] > 0 else (mid, hi)
check("D.2 d = 5 (computed): ML = MW up to p = 0.0264, then ML differs on some syndromes and fails less "
      "(p = 0.05: 2.4532e-2 vs 2.4528e-2; p = 0.1: 1.2442e-1 vs 1.2390e-1)",
      f"{hi:.4f}" == "0.0264" and res[0.01][2] == res[0.02][2] == 0
      and f"{res[0.05][0]:.4e}" == "2.4532e-02" and f"{res[0.05][1]:.4e}" == "2.4528e-02"
      and f"{res[0.1][0]:.4e}" == "1.2442e-01" and f"{res[0.1][1]:.4e}" == "1.2390e-01", f"first difference at p = {hi:.5f}")
p_first = hi   # first p where ML and MW differ (kept: hi is reused below)
# The example syndrome: lightest class has ONE pattern of weight 5; the other class 40 of weight 6.
p_above = p_first * 1.001
w = np.array([p_above ** k * (1 - p_above) ** (25 - k) for k in range(26)])
prob = cw5 @ w
s = int(np.flatnonzero((prob.argmax(axis=1) != mw5) & (prob[:, 0] != prob[:, 1]))[0])
good, other = cw5[s, mw5[s]], cw5[s, 1 - mw5[s]]
print("     example syndrome", s, "lightest class counts w=5..9:", good[5:10].tolist(), "other class:", other[5:10].tolist())
check("D.2 d = 5 example syndrome: the minimum-weight class has 1 pattern of weight 5, the other class 40 of weight 6",
      good[5] == 1 and good[:5].sum() == 0 and other[6] == 40 and other[:6].sum() == 0)
# Leading-order estimate (DERIVED): p^5(1-p)^20 = 40 p^6 (1-p)^19  <=>  p/(1-p) = 1/40  <=>  p = 1/41 = 0.0244
check("D.2 leading-order crossing of the example: x = 1/40 -> p = 1/41 = 0.0244 (below the exact 0.0264)",
      f"{1 / 41:.4f}" == "0.0244" and 1 / 41 < p_first)

# Example 18.3: exact class probabilities of the example syndrome at p = 0.05 (all weights), and the share of the MW class
p05 = 0.05
w05 = np.array([p05 ** k * (1 - p05) ** (25 - k) for k in range(26)])
share_mw = (good @ w05) / ((good + other) @ w05)
print(f"     Example 18.3: at p = 0.05 the minimum-weight class has posterior probability {share_mw:.3f}")
check("Example 18.3: at p = 0.05 the minimum-weight class of the example syndrome has posterior 0.385 (the decoder is wrong "
      "about 61% of the time on it)", f"{share_mw:.3f}" == "0.385", f"{share_mw:.4f}")
# Ex 18.8: two terms per class: 1 + 122 x^2 = 40 x + 265 x^3 -> smallest positive root
f2 = lambda x: 1 + 122 * x * x - 40 * x - 265 * x ** 3
lo, hi = 0.0, 0.05
for _ in range(80):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if f2(mid) > 0 else (lo, mid)
p2 = lo / (1 + lo)
# (My first guess, x = 0.0270 and p = 0.0263, was wrong in the last digit; corrected after the run. A second version of this
# check compared with `hi` after the bisection below had reused that name; fixed by keeping p_first.)
check("Ex 18.8 two terms per class: x = 0.0271, p = 0.0264 (equal to the exact crossing to 4 decimals; 1/41 = 0.0244 is not)",
      f"{lo:.4f}" == "0.0271" and f"{p2:.4f}" == f"{p_first:.4f}" == "0.0264", f"x = {lo:.5f}, p = {p2:.5f}")

# ---------------------------------------------------------------- D.3 lookup tables and their cost
# Rows 2^m, m = (d^2 - 1)/2: 16, 4096, 2^24 = 16,777,216, 2^40, 2^60. Bytes of a uint8 table with n columns: 2^m * d^2.
sizes = {d: 2 ** ((d * d - 1) // 2) for d in (3, 5, 7, 9, 11)}
check("D.3 rows 2^((d^2-1)/2): 16, 4096, 16,777,216, 2^40, 2^60 for d = 3..11; d = 7 table = 822,083,584 bytes",
      list(sizes.values()) == [16, 4096, 2 ** 24, 2 ** 40, 2 ** 60] and sizes[7] * 49 == 822083584)
check("D.3 d = 5: 21 syndromes have a weight-1 correction (25 qubits, two pairs on each of the top and bottom rows share one)",
      int((lookup5.min_weight == 1).sum()) == 21)
print("     d = 5 lightest-correction weights by syndrome count:", np.bincount(lookup5.min_weight).tolist())
check("D.3 d = 5: the heaviest lightest correction has weight 6, so the table is built from patterns of weight <= 6",
      int(lookup5.min_weight.max()) == 6, f"max {int(lookup5.min_weight.max())}")
# Tie-break: among equally light patterns the first in dictionary order of qubits. Syndrome of qubit 0 alone = of qubit 1.
check("D.3 tie-break: syndrome A alone -> correction {0} (not {1}); syndrome D alone -> {7} (not {8})",
      np.flatnonzero(lookup3.decode(np.array([1, 0, 0, 0]))[0]).tolist() == [0]
      and np.flatnonzero(lookup3.decode(np.array([0, 0, 0, 1]))[0]).tolist() == [7])

# ---------------------------------------------------------------- D.4 the decoding graph
# X problem d = 3: edges 0:A-b 1:A-b 2:B-b 3:A-C 4:A-D 5:B-D 6:C-b 7:D-b 8:D-b (b = boundary); 2d boundary edges.
names = "ABCD"
edges = [tuple(names[c] for c in np.flatnonzero(X3.checks[:, q])) for q in range(9)]
want = [("A",), ("A",), ("B",), ("A", "C"), ("A", "D"), ("B", "D"), ("C",), ("D",), ("D",)]
check("D.4 d = 3 X-error graph: edges 0..8 = A-b A-b B-b A-C A-D B-D C-b D-b D-b", edges == want)
# Z problem d = 3 (Exercise 18.7): X checks a {0,1}, b {1,2,4,5}, c {3,4,6,7}, e {7,8}; boundary edges 0,2,3,5,6,8
check("Ex 18.7 d = 3 Z-error graph: X checks {0,1} {1,2,4,5} {3,4,6,7} {7,8}; boundary edges at qubits 0,2,3,5,6,8",
      [set(np.flatnonzero(r)) for r in Z3.checks] == [{0, 1}, {1, 2, 4, 5}, {3, 4, 6, 7}, {7, 8}]
      and [q for q in range(9) if Z3.checks[:, q].sum() == 1] == [0, 2, 3, 5, 6, 8])
for d in (3, 5, 7, 9):
    Xp, Zp = decoders.surface_problems(d)
    ok = all(set(P.checks.sum(axis=0)) <= {1, 2} and int((P.checks.sum(axis=0) == 1).sum()) == 2 * d for P in (Xp, Zp))
    check(f"D.4 d = {d}: every qubit is in 1 or 2 checks of each type; 2d = {2 * d} boundary edges per graph", ok)
# Syndrome = odd-degree check nodes of the error's edge set; a chain fires only its ends. X on {3,7}: A,C (edge 3) and D.
check("D.4 X on {3,7} fires A, C, D; X on {0,3,6} (a column = logical X) fires nothing and flips the logical",
      X3.syndromes(np.isin(np.arange(9), [3, 7])[None].astype(np.uint8))[0].tolist() == [1, 0, 1, 1]
      and not X3.syndromes(np.isin(np.arange(9), [0, 3, 6])[None].astype(np.uint8)).any()
      and X3.logical_flips(np.isin(np.arange(9), [0, 3, 6])[None].astype(np.uint8))[0] == 1)
# Brute force: for all 512 patterns, the syndrome equals the set of check nodes of odd degree in the edge subgraph.
deg = (B.astype(int) @ X3.checks.T.astype(int))
check("D.4 all 512 patterns: syndrome bit = parity of the number of error edges at that check node", np.array_equal(deg % 2, syn_own))

# ---------------------------------------------------------------- D.5 separate X and Z decoding; the cost of Y
# The 8 weight-3 X logicals contain 18 distinct pairs; these are exactly the failing pairs of minimum weight. Same for Z.
X_TRIPLES = [{0, 4, 7}, {0, 4, 8}, {1, 4, 7}, {1, 4, 8}, {2, 5, 7}, {2, 5, 8}, {0, 3, 6}, {1, 3, 6}]
Z_TRIPLES = [{2, 3, 4}, {3, 4, 5}, {2, 4, 6}, {4, 5, 6}, {0, 1, 2}, {0, 1, 5}, {3, 7, 8}, {6, 7, 8}]
for letter, P, triples in (("X", X3, X_TRIPLES), ("Z", Z3, Z_TRIPLES)):
    v = np.zeros((len(triples), 9), dtype=np.uint8)
    for i, t in enumerate(triples):
        v[i, list(t)] = 1
    all_w3 = [set(c) for c in itertools.combinations(range(9), 3)
              if not P.syndromes(np.isin(np.arange(9), c)[None].astype(np.uint8)).any()
              and P.logical_flips(np.isin(np.arange(9), c)[None].astype(np.uint8))[0]]
    pairs = {frozenset(p) for t in triples for p in itertools.combinations(t, 2)}
    lk = decoders.LookupDecoder(P)
    failing = {frozenset(c) for c in itertools.combinations(range(9), 2)
               if decoders.failures(P, lk, np.isin(np.arange(9), c)[None].astype(np.uint8))[0]}
    check(f"D.5 {letter} errors: the weight-3 logicals are exactly the 8 hand triples; they contain 18 pairs = the failing pairs",
          sorted(map(sorted, all_w3)) == sorted(map(sorted, triples)) and len(pairs) == 18 and pairs == failing)
    if letter == "X":
        xpairs = pairs
    else:
        zpairs = pairs
check("D.5 the X and Z failing pairs are disjoint and together are all 36 pairs",
      not (xpairs & zpairs) and len(xpairs | zpairs) == 36)
check("D.5 separate decoding: N_2 = 36 x 4 = 144; full lookup (Y counted once): N_2 = 132",
      sep[2] == 144 and full[2] == 132 and sep == [0, 0, 144, 1576, 7704, 23424, 46656, 58152, 43416, 15536]
      and full == [0, 0, 132, 1592, 7692, 23424, 46716, 58104, 43380, 15568])
# 50 / 38 split (phase8 note) and the letter combinations of the 50
code3 = surface.stabilizer_code(3)
lookupZ3 = decoders.LookupDecoder(Z3)
w2 = []
for a, b in itertools.combinations(range(9), 2):
    for la, lb in itertools.product((1, 2, 3), repeat=2):
        e = np.zeros(9, dtype=np.uint8)
        e[a], e[b] = la, lb
        w2.append(e)
w2 = np.array(w2)
f_sep = decoders.pauli_failures(X3, Z3, lookup3, lookupZ3, w2)
f_full = code3.failures(w2).astype(bool)
only_sep = w2[f_sep & ~f_full]
combo = lambda e: "".join("IXYZ"[c] for c in e if c)
from collections import Counter
c_only_sep = Counter(combo(e) for e in only_sep)
print("     weight-2 errors where the full lookup wins, by letters:", dict(sorted(c_only_sep.items())))
check("D.5 weight 2: full lookup succeeds on 50 errors where separate decoding fails, fails on 38 where it succeeds; "
      "324 weight-2 errors in all",
      len(w2) == 324 and int((f_sep & ~f_full).sum()) == 50 and int((f_full & ~f_sep).sum()) == 38)
check("D.5 the YY pairs: separate decoding fails on all 36 YY pairs (each pair is in one failing set)",
      sum(1 for e, f in zip(w2, f_sep) if combo(e) == "YY" and f) == 36)
# Tie example: Z0 X2 and Z1 Y2 share a syndrome, have equal weight, differ by logical Z (ZZZ on the top row)
e1 = noise_codes = np.array([[3, 0, 1, 0, 0, 0, 0, 0, 0]])
e2 = np.array([[0, 3, 2, 0, 0, 0, 0, 0, 0]])
same_syn = (np.array_equal(X3.syndromes(noise.has_x(e1)), X3.syndromes(noise.has_x(e2)))
            and np.array_equal(Z3.syndromes(noise.has_z(e1)), Z3.syndromes(noise.has_z(e2))))
prod_z = noise.has_z(e1) ^ noise.has_z(e2)
prod_x = noise.has_x(e1) ^ noise.has_x(e2)
check("D.5 tie example: Z0X2 and Z1Y2 share a syndrome, both weight 2, and differ by Z on {0,1,2} = logical Z",
      same_syn and np.flatnonzero(prod_z[0]).tolist() == [0, 1, 2] and not prod_x.any())
# Exact rate ratio at p = 0.001 (depolarizing; hit = p/3): separate / full = 1.091
r = lambda counts, p: decoders.rate_from_counts(counts, p / 3, 1 - p)
check("D.5 depolarizing d = 3: separate / full rate = 1.091 at p = 0.001, and the ratio of the leading terms 144/132 = 1.0909",
      f"{r(sep, 0.001) / r(full, 0.001):.3f}" == "1.091" and f"{144 / 132:.4f}" == "1.0909",
      f"{r(sep, 0.001) / r(full, 0.001):.5f}")
# Small-p rates (phase8 note): N_2 p^2 leading term; p = 0.01: d = 3 1.73e-3, d = 5 2.71e-4; crossing 0.0925
c3 = decoders.failing_counts(X3, lookup3)
c5 = decoders.failing_counts(X5, lookup5)
f3 = lambda p: decoders.rate_from_counts(c3, p, 1 - p)
f5 = lambda p: decoders.rate_from_counts(c5, p, 1 - p)
lo, hi = 0.05, 0.2
for _ in range(60):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if f5(mid) < f3(mid) else (lo, mid)
check("D.5 bit flip, p = 0.01: d = 3 rate 1.73e-3, d = 5 rate 2.71e-4; the exact curves cross at p = 0.0925",
      f"{f3(0.01):.2e}" == "1.73e-03" and f"{f5(0.01):.2e}" == "2.71e-04" and f"{lo:.4f}" == "0.0925", f"{lo:.5f}")
check("D.5 d = 5 lookup counts start 0,0,0,292,4333 (N_3 = 292)", c5[:5] == [0, 0, 0, 292, 4333])

# ---------------------------------------------------------------- examples and exercises
# Ex 18.4: d = 5 Pauli: 4^25 errors, 2^24 syndromes, 4 classes of 2^24 / ... (just the one-letter numbers are used)
check("Ex 18.11 d = 3, p = 0.1: maximum-likelihood failure = minimum-weight failure = 1.196946e-01",
      f"{ml_vs_mw(X3, 0.1, cw3, mw3)[1]:.6e}" == f"{ml_vs_mw(X3, 0.1, cw3, mw3)[0]:.6e}" == "1.196946e-01")
check("Ex 18.6 d = 9 packed: 81 bits = 11 bytes per row, 2^40 * 11 = 1.21e13 bytes (about 12 TB)", 2 ** 40 * 11 == 12094627905536)
check("Ex 18.12 ratios MW/ML from the printed rates: 1.0042 at p = 0.1, 1.0119 at p = 0.2",
      f"{res[0.1][0] / res[0.1][1]:.4f}" == "1.0042" and f"{res[0.2][0] / res[0.2][1]:.4f}" == "1.0119")
check("Ex 18.6 d = 7 table packed into 7 bytes per row: 2^24 * 7 = 117,440,512 bytes", 2 ** 24 * 7 == 117440512)
check("Ex 18.4 d = 5 one letter: 2^25 patterns, 4096 syndromes x 8192, any decoder fails on 16,777,216",
      2 ** 25 == 4096 * 8192 and 2 ** 24 == 16777216)
# Ex 18.1 / Example 18.1: syndrome C alone -> lookup flips 6; pairs {0,3}, {1,3} then complete {0,3,6}, {1,3,6}
corr_c = np.flatnonzero(lookup3.decode(np.array([0, 0, 1, 0]))[0]).tolist()
fail03 = decoders.failures(X3, lookup3, np.isin(np.arange(9), [0, 3])[None].astype(np.uint8))[0]
fail13 = decoders.failures(X3, lookup3, np.isin(np.arange(9), [1, 3])[None].astype(np.uint8))[0]
check("Example 18.1: syndrome {C} -> correction {6}; X on {0,3} and on {1,3} have syndrome {C} and fail",
      corr_c == [6] and fail03 and fail13 and X3.syndromes(np.isin(np.arange(9), [0, 3])[None].astype(np.uint8))[0].tolist() == [0, 0, 1, 0])

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
