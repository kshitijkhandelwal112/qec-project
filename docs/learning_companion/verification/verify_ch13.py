"""Checks for Chapter 13 (CSS codes and the Steane code; experiment E5.1).

Run from the repository root:  python docs/learning_companion/verification/verify_ch13.py
Read-only: imports the repository and reads results/phase5_steane.csv and .json; writes nothing.
Exits 1 if a check fails. Every number quoted in Chapter 13 and its solutions is produced or checked here.
Written BEFORE the chapter text (decision L11): the expected values below are hand predictions.
"""

import csv
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from qec import codes, decoders, gf2, noise, pauli, stabilizer, stats
from qec import statevector as sv

REPO = Path(__file__).resolve().parents[3]
bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


h = np.array([[0, 0, 0, 1, 1, 1, 1], [0, 1, 1, 0, 0, 1, 1], [1, 0, 1, 0, 1, 0, 1]], dtype=np.uint8)
steane = codes.steane_code()
ALL7 = ["".join(t) for t in itertools.product("IXYZ", repeat=7)]


def words(rows):
    """All GF(2) combinations of the rows (the row space)."""
    rows = np.atleast_2d(rows)
    out = set()
    for mask in itertools.product((0, 1), repeat=rows.shape[0]):
        v = np.zeros(rows.shape[1], dtype=np.uint8)
        for m_, r in zip(mask, rows):
            if m_:
                v ^= r
        out.add(tuple(int(t) for t in v))
    return out


def null_words(H, n):
    return {w for w in itertools.product((0, 1), repeat=n) if not gf2.matmul(H, np.array(w, dtype=np.uint8)[:, None]).any()}


def weight(label):
    return sum(c != "I" for c in label)


# ---------------------------------------------------------------- D.1-D.2 CSS construction and condition
check("D.2 css_stabilizers(h, h) = the Steane generators (X checks first)",
      stabilizer.css_stabilizers(h, h) == steane.stabilizers == ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"])
try:
    stabilizer.css_check_matrix([[1, 1, 0]], [[1, 0, 0]])
    raised = False
except ValueError:
    raised = True
check("D.2 css_check_matrix rejects Hx = [110], Hz = [100] (overlap 1, odd)", raised)
check("D.2 XXI and ZII anticommute (one clash) -- the rejected pair", not pauli.paulis_commute("XXI", "ZII"))
check("D.3 Hamming rows have weight 4 and pairwise overlap 2; h h^T = 0",
      list(h.sum(axis=1)) == [4, 4, 4] and all(int(h[i] @ h[j]) == 2 for i in range(3) for j in range(3) if i != j)
      and not gf2.matmul(h, h.T).any())
H = stabilizer.check_matrix(steane.stabilizers)
check("D.2 block form: H Lambda H^T reduces to Hx Hz^T (off-diagonal blocks)",
      np.array_equal(stabilizer.commutation_matrix(H)[:3, 3:], gf2.matmul(h, h.T)) and not stabilizer.commutation_matrix(H).any())


def css_k(hx, hz):
    n = np.atleast_2d(hx).shape[1] if np.size(hx) else np.atleast_2d(hz).shape[1]
    rx = gf2.rank(hx) if np.size(hx) else 0
    rz = gf2.rank(hz) if np.size(hz) else 0
    return n - rx - rz


shor_hx = np.array([[1, 1, 1, 1, 1, 1, 0, 0, 0], [0, 0, 0, 1, 1, 1, 1, 1, 1]], dtype=np.uint8)
shor_hz = np.zeros((6, 9), dtype=np.uint8)
for b, first in enumerate((0, 3, 6)):
    shor_hz[2 * b, first:first + 2] = 1
    shor_hz[2 * b + 1, first + 1:first + 3] = 1
check("D.2 Shor is CSS: css_stabilizers(Hx, Hz) lists the 8 Shor checks (X first)",
      sorted(stabilizer.css_stabilizers(shor_hx, shor_hz)) == sorted(codes.shor_code().stabilizers))
check("D.2 k = n - rank Hx - rank Hz: Steane 7-3-3 = 1; Shor 9-2-6 = 1; [[4,2,2]] 4-1-1 = 2",
      css_k(h, h) == 1 and css_k(shor_hx, shor_hz) == 1 and css_k(np.ones((1, 4), dtype=np.uint8), np.ones((1, 4), dtype=np.uint8)) == 2)

# ---------------------------------------------------------------- D.3 Hamming code, its dual, Steane logicals
ham = null_words(h, 7)
row = words(h)
wc_ham = Counter(sum(w) for w in ham)
wc_row = Counter(sum(w) for w in row)
check("D.3 Hamming code null(h): 16 words, weights {0:1, 3:7, 4:7, 7:1}", len(ham) == 16 and wc_ham == {0: 1, 3: 7, 4: 7, 7: 1}, str(dict(wc_ham)))
check("D.3 row space of h: 8 words, weights {0:1, 4:7}; contained in null(h)", len(row) == 8 and wc_row == {0: 1, 4: 7} and row <= ham)
diff = ham - row
check("D.3 null(h) minus row(h): 8 words = seven of weight 3 and 1111111 (exactly the odd-weight codewords)",
      Counter(sum(w) for w in diff) == {3: 7, 7: 1} and all(sum(w) % 2 == 1 for w in diff))
check("D.3 1110000 and 0010110 are Hamming codewords (weight-3 logical X supports)",
      (1, 1, 1, 0, 0, 0, 0) in ham and (0, 0, 1, 0, 1, 1, 0) in ham)
check("D.3 library logical pair (XXXIIII, ZZZIIII); repository pair (XXXXXXX, ZZZZZZZ)",
      stabilizer.logical_operators(H) == [("XXXIIII", "ZZZIIII")] and steane.logical_x == "XXXXXXX" and steane.logical_z == "ZZZZZZZ")
check("D.3 XXXXXXX * XXXIIII = IIIXXXX, a generator (equivalent logicals)",
      pauli.pauli_multiply("XXXXXXX", "XXXIIII")[1] == "IIIXXXX")


def css_dist(hx, hz):
    """d_X = min weight of null(hz) minus row(hx); d_Z likewise."""
    n = hx.shape[1]
    dx = min(sum(w) for w in null_words(hz, n) - words(hx))
    dz = min(sum(w) for w in null_words(hx, n) - words(hz))
    return dx, dz


check("D.2 d = min(d_X, d_Z): Steane (3,3) -> 3; Shor (3,3) -> 3; [[4,2,2]] (2,2) -> 2 (= library distance)",
      css_dist(h, h) == (3, 3) and css_dist(shor_hx, shor_hz) == (3, 3)
      and css_dist(np.ones((1, 4), dtype=np.uint8), np.ones((1, 4), dtype=np.uint8)) == (2, 2)
      and stabilizer.distance(H) == 3 and stabilizer.distance(stabilizer.check_matrix(codes.shor_code().stabilizers)) == 3)

# ---------------------------------------------------------------- D.3 encoded states
zero_L = np.zeros(128, dtype=complex)
for w in row:
    zero_L[int("".join(map(str, w)), 2)] = 1
zero_L /= np.sqrt(8)
one_L = np.zeros(128, dtype=complex)
for w in row:
    one_L[int("".join(str(1 - t) for t in w), 2)] = 1
one_L /= np.sqrt(8)
check("D.3 |0_L> = sum over the 8 row-space words / sqrt 8 equals encode([1,0])", np.allclose(steane.encode([1, 0]), zero_L))
check("D.3 |1_L> = the same with every bit flipped equals encode([0,1])", np.allclose(steane.encode([0, 1]), one_L))
listed = ["0000000", "0001111", "0110011", "0111100", "1010101", "1011010", "1100110", "1101001"]
check("D.3 the 8 words of |0_L> are the ones listed in docs/study/phase5.md",
      sorted("".join(map(str, w)) for w in row) == listed)
ZL = pauli.pauli_matrix("ZZZZZZZ")
check("D.3 Z_L = ZZZZZZZ: +1 on |0_L>, -1 on |1_L>", np.allclose(ZL @ zero_L, zero_L) and np.allclose(ZL @ one_L, -one_L))
check("D.3 every stabilizer fixes |0_L> and |1_L>",
      all(np.allclose(pauli.pauli_matrix(g) @ v, v) for g in steane.stabilizers for v in (zero_L, one_L)))
rng = np.random.default_rng(20261127)
psi = codes.random_qubit_state(rng)
Hall = sv.kron(*[sv.H] * 7)
check("D.3 transversal H: H^(x7) encode(psi) = encode(H psi) (up to global phase)",
      sv.equal_up_to_global_phase(Hall @ steane.encode(psi), steane.encode(sv.H @ psi)))
check("D.3 H^(x7) X_L H^(x7) = Z_L (matrix)",
      np.allclose(Hall @ pauli.pauli_matrix("XXXXXXX") @ Hall, ZL))
# Encoder structure
enc = steane.encoding_circuit
check("D.3 encoder: data on qubit 2; CNOT 2->4, 2->5; H on 3, 1, 0; 9 more CNOTs (14 gates)",
      steane.data_qubit == 2 and enc[0][1] == [2, 4] and enc[1][1] == [2, 5]
      and [g[1] for g in enc[2:5]] == [3, 1, 0] and len(enc) == 14)
check("D.3 pivots 3, 1, 0 belong to one check each (columns 3, 1, 0 of h are unit vectors)",
      h[:, 3].tolist() == [1, 0, 0] and h[:, 1].tolist() == [0, 1, 0] and h[:, 0].tolist() == [0, 0, 1])

# ---------------------------------------------------------------- D.4 syndromes and separate decoding
check("D.4 Y on qubit 2: syndrome (0,1,1, 0,1,1)", steane.syndrome_of("IIYIIII") == (0, 1, 1, 0, 1, 1))
check("D.4 X on qubit 4: Z-check half 101 = column 4 of h = binary 5",
      steane.syndrome_of("IIIIXII")[3:] == (1, 0, 1) and h[:, 4].tolist() == [1, 0, 1])
singles = [l for l in ALL7 if weight(l) == 1]
check("D.4 21 single-qubit errors, 21 distinct non-zero syndromes", len({steane.syndrome_of(e) for e in singles}) == 21
      and (0,) * 6 not in {steane.syndrome_of(e) for e in singles})

col_to_pos = {tuple(h[:, j]): j for j in range(7)}


def hamming_decode(part):
    """Correction (0/1 vector) for a 7-bit error part, by the Hamming rule: flip the position named by the syndrome."""
    s = tuple(int(t) for t in gf2.matmul(h, np.array(part, dtype=np.uint8)[:, None])[:, 0])
    c = [0] * 7
    if any(s):
        c[col_to_pos[s]] = 1
    return c


def separate_fails(label):
    x, z = pauli.label_to_xz(label)
    rx = [(a + b) % 2 for a, b in zip(x, hamming_decode(x))]
    rz = [(a + b) % 2 for a, b in zip(z, hamming_decode(z))]
    return sum(rx) % 2 == 1 or sum(rz) % 2 == 1        # residual is a codeword; odd weight = logical


sep_counts = [0] * 8
for e in ALL7:
    if separate_fails(e):
        sep_counts[weight(e)] += 1
xp, zp = decoders.code_problems(steane)
lib_sep = decoders.pauli_failing_counts(xp, zp, decoders.LookupDecoder(xp), decoders.LookupDecoder(zp))
print("     separate decoding failing counts (own):", sep_counts)
print("     separate decoding failing counts (decoders module):", lib_sep)
check("D.4 separate decoding: N_2 = 147 (own implementation and decoders module agree)",
      sep_counts[2] == 147 and sep_counts == lib_sep)
check("D.4 separate decoding total = 12,288 = joint table total",
      sum(sep_counts) == 12_288 == sum(steane.count_failing_patterns_by_weight()))
joint = steane.count_failing_patterns_by_weight()
check("D.5 joint table failing counts 0, 0, 147, 693, 2226, 3822, 3675, 1725",
      joint == [0, 0, 147, 693, 2226, 3822, 3675, 1725])
check("D.4 separate vs joint: same counts at every weight",
      sep_counts == joint, f"sep {sep_counts}")

# ---------------------------------------------------------------- D.5 the 147, by category
w2 = [l for l in ALL7 if weight(l) == 2]
cat = Counter()
cat_fail = Counter()
for e in w2:
    letters = tuple(sorted(c for c in e if c != "I"))
    key = letters if letters[0] == letters[1] else "mixed"
    cat[key] += 1
    cat_fail[key] += int(steane.is_logical_error(e))
check("D.5 weight 2: 189 errors; XX 21/21, YY 21/21, ZZ 21/21 fail; mixed 84 of 126",
      len(w2) == 189 and cat_fail[("X", "X")] == 21 and cat_fail[("Y", "Y")] == 21 and cat_fail[("Z", "Z")] == 21
      and cat["mixed"] == 126 and cat_fail["mixed"] == 84, f"{dict(cat_fail)}")
mixed = [e for e in w2 if len(set(c for c in e if c != "I")) == 2]
by_syn = {}
for e in mixed:
    by_syn.setdefault(steane.syndrome_of(e), []).append(e)
check("D.5 the 126 mixed errors share 42 syndromes, three per syndrome, both halves non-zero and different",
      len(by_syn) == 42 and all(len(v) == 3 for v in by_syn.values())
      and all(any(s[:3]) and any(s[3:]) and s[:3] != s[3:] for s in by_syn))
ok = True
Hsel = H
for s, errs in by_syn.items():
    for a, b in itertools.combinations(errs, 2):
        prod = pauli.pauli_multiply(a, b)[1]
        ok &= steane.syndrome_of(prod) == (0,) * 6 and not stabilizer.in_group(Hsel, prod)
    ok &= sum(not steane.is_logical_error(e) for e in errs) == 1
check("D.5 in each triple the errors differ by logical operators; the table saves exactly one", ok)
ex = by_syn[steane.syndrome_of("XIIIIZI")]
check("Example 13.2 X0 Z5 shares its syndrome with Y0 Z6 and X6 Y5 (col0 + col5 = col6)",
      sorted(ex) == sorted(["XIIIIZI", "YIIIIIZ", "IIIIIYX"]), str(ex))
print("     Example 13.2: the table saves", [e for e in ex if not steane.is_logical_error(e)])
# the separate decoder saves the X_i Z_j member of each triple
sep_saved = [e for e in mixed if not separate_fails(e)]
check("D.5 separate decoder saves exactly the 42 errors with one X and one Z",
      len(sep_saved) == 42 and all(sorted(c for c in e if c != "I") == ["X", "Z"] for e in sep_saved))
check("D.5 separate decoder fails on 7 of the 9 letter pairs: 7*21 = 147",
      7 * 21 == 147 == sep_counts[2])

# ---------------------------------------------------------------- D.5 exact rates and break-even
rate = lambda p: steane.exact_logical_error_rate(noise.depolarizing(p))
shor = codes.shor_code()
srate = lambda p: shor.exact_logical_error_rate(noise.depolarizing(p))
check("D.5 leading term 147/9 = 16.33 p^2; exact at p = 1e-5 within 0.1%",
      abs(147 / 9 - 16.333) < 1e-3 and abs(rate(1e-5) / (147 / 9 * 1e-10) - 1) < 1e-3)
table = {p: (rate(p), srate(p)) for p in (0.001, 0.01, 0.05, 0.1)}
for p, (a, b) in table.items():
    print(f"     p = {p}: Steane {a:.4e}  Shor {b:.4e}")
check("D.5 table: Steane 1.6e-5, 1.6e-3, 3.4e-2, 1.2e-1; Shor 1.3e-5, 1.3e-3, 2.8e-2, 9.7e-2 (2 s.f.)",
      [float(f"{table[p][0]:.1e}") for p in table] == [1.6e-5, 1.6e-3, 3.4e-2, 1.2e-1]
      and [float(f"{table[p][1]:.1e}") for p in table] == [1.3e-5, 1.3e-3, 2.8e-2, 9.7e-2])
pt = codes.pseudo_threshold(steane, noise.depolarizing)
check("D.5 break-even (pseudo-threshold) 0.0811 (library bisection) = JSON value",
      abs(pt - 0.08108) < 5e-5 and abs(pt - json.loads((REPO / "results/phase5_steane.json").read_text())["steane_pseudo_threshold_exact"]) < 1e-9,
      f"{pt:.6f}")
check("D.5 Shor break-even 0.1049", abs(codes.pseudo_threshold(shor, noise.depolarizing) - 0.1049) < 5e-5)
check("D.5 at p = 0.1 Steane is worse than bare (0.1154 > 0.1); Shor better (0.097 < 0.1)",
      rate(0.1) > 0.1 and srate(0.1) < 0.1)
# Separate decoding exact rate (same counts -> same rate)
check("D.5 same N_w, so separate and joint decoding have identical exact P_L under depolarizing noise", sep_counts == joint)

# ---------------------------------------------------------------- D.6 E5.1 read from results
rows = list(csv.DictReader(open(REPO / "results/phase5_steane.csv")))
check("E5.1 11 points: 7 arm F, 4 arm S", len(rows) == 11 and sum(r["arm"] == "F" for r in rows) == 7)
ok = True
zs = {}
for r in rows:
    n, c, pred, p = int(r["shots"]), int(r["count"]), float(r["expected"]), float(r["p"])
    ok &= abs(pred - rate(p)) < 1e-12
    lo, hi = stats.wilson_interval(c, n)
    ok &= abs(lo - float(r["wilson_low"])) < 1e-12 and abs(hi - float(r["wilson_high"])) < 1e-12
    ok &= abs(stats.binomial_two_sided_p_value(c, n, pred) - float(r["p_value"])) < 1e-9
    ok &= (lo <= pred <= hi) == (r["inside_wilson"] == "True")
    zs[(r["arm"], p)] = (c / n - pred) / math.sqrt(pred * (1 - pred) / n)
check("E5.1 predictions = exact formula; Wilson intervals and p-values recomputed", ok)
check("E5.1 all 11 predictions inside their 95% intervals; none disagrees", all(r["inside_wilson"] == "True" and r["disagrees"] == "False" for r in rows))
pmin = min(float(r["p_value"]) for r in rows)
check("E5.1 smallest p-value 0.234 (arm F, p = 0.1); Bonferroni threshold 0.01/11 = 9.09e-4",
      abs(pmin - 0.2338) < 1e-3 and [r for r in rows if float(r["p_value"]) == pmin][0]["p"] == "0.1"
      and abs(0.01 / 11 - 9.0909e-4) < 1e-7)
print("     z-scores:", {k: round(v, 2) for k, v in zs.items()})
zmax = max(zs.items(), key=lambda kv: abs(kv[1]))
check("E5.1 largest |z| is about 1.2 (arm F, p = 0.1)", zmax[0] == ("F", 0.1) and round(zmax[1], 1) == 1.2, f"{zmax}")
check("E5.1 expected misses 11 * 0.05 = 0.55; chance all inside 0.95^11 = 0.569",
      abs(11 * 0.05 - 0.55) < 1e-12 and abs(0.95**11 - 0.5688) < 1e-4)
shots = {(r["arm"], float(r["p"])): int(r["shots"]) for r in rows}
rule = {p: min(20_000_000, max(1_000_000, math.ceil(1000 / rate(p)))) for p in (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3)}
check("E5.1 arm F shots follow the rule: 2,491,354 at p = 0.005, else the 1e6 floor",
      all(shots[("F", p)] == rule[p] for p in rule) and shots[("F", 0.005)] == 2_491_354)
check("E5.1 total shots 8,781,354 = 2,491,354 + 6e6 + 290,000",
      sum(shots.values()) == 8_781_354 == 2_491_354 + 6_000_000 + 290_000)
check("E5.1 arm S at p = 0.02: 170,000 x 6.0992e-3 = 1037 expected failures (observed 1026)",
      abs(170_000 * rate(0.02) - 1036.9) < 0.5 and int([r for r in rows if r["arm"] == "S" and r["p"] == "0.02"][0]["count"]) == 1026)
js = json.loads((REPO / "results/phase5_steane.json").read_text())
check("E5.1 JSON: verdict PASS, commit 69bc393..., numpy 2.5.4, follow-up not required",
      js["summary"]["verdict"] == "PASS" and js["git_commit"].startswith("69bc393") and js["versions"]["numpy"] == "2.5.4"
      and js["summary"]["follow_up_required"] is False)
check("E5.1 fast-arm minimum failures >= 1000 (every point)", min(int(r["count"]) for r in rows) >= 1000)

# ---------------------------------------------------------------- exercises
rep = np.array([[1, 1, 0], [0, 1, 1]], dtype=np.uint8)
check("Ex 13.4 repetition code as CSS: Hx empty, Hz = [[1,1,0],[0,1,1]] -> k = 1, d_X = 3, d_Z = 1",
      css_k(np.zeros((0, 3), dtype=np.uint8), rep) == 1
      and min(sum(w) for w in null_words(rep, 3) if any(w)) == 3
      and min(sum(w) for w in itertools.product((0, 1), repeat=3) if any(w)) == 1)
weights_S = Counter()
for a in row:
    for b in row:
        weights_S[sum(1 for i in range(7) if a[i] or b[i])] += 1
check("Ex 13.6 Steane stabilizer weight distribution {0:1, 4:21, 6:42}", weights_S == {0: 1, 4: 21, 6: 42}, str(dict(weights_S)))
check("Ex 13.8 Steane at p = 0.01: P_L = 1.578e-3, ratio to bare 0.158", abs(rate(0.01) - 1.5782e-3) < 1e-7)

# ---------------------------------------------------------------- examples and exercises added with the text
hx1 = np.array([[1, 1, 1, 1]], dtype=np.uint8)
hz1 = np.array([[1, 1, 0, 0], [0, 0, 1, 1]], dtype=np.uint8)
H1 = stabilizer.css_check_matrix(hx1, hz1)
check("Example 13.1 Hx = 1111, Hz = 1100/0011: valid, k = 1, (d_X, d_Z) = (2, 2), library distance 2",
      css_k(hx1, hz1) == 1 and css_dist(hx1, hz1) == (2, 2) and stabilizer.distance(H1) == 2)
ph, res = pauli.pauli_multiply("XIIIIZI", "IIIIIYX")
check("Example 13.2 residual X0Z5 * Y5X6 ~ X on {0,5,6}; 1000011 is an odd Hamming codeword",
      res == "XIIIIXX" and (1, 0, 0, 0, 0, 1, 1) in ham and steane.is_logical_error("XIIIIZI") and not steane.is_logical_error("IIIIIYX"))
r = 4661 / 40000
se = math.sqrt(rate(0.1) * (1 - rate(0.1)) / 40000)
check("Example 13.3 arm S p=0.1: rate 0.1165, SE 1.597e-3, z = 0.69",
      abs(r - 0.116525) < 1e-9 and abs(se - 1.597e-3) < 1e-6 and round((r - rate(0.1)) / se, 2) == 0.69)
p1 = 14.7 * 3 / 693
p2 = 14.7 / (231 + 14.7)
check("Ex 13.8(b) next term is 10% of the leading term at p = 0.0636 (without (1-p) factors), 0.0598 (with)",
      abs(p1 - 0.0636) < 1e-4 and abs(p2 - 0.0598) < 1e-4
      and abs(693 * (p2 / 3) ** 3 * (1 - p2) ** 4 / (147 * (p2 / 3) ** 2 * (1 - p2) ** 5) - 0.1) < 1e-12)
prods = {}
for a, b in (("XIIIIZI", "YIIIIIZ"), ("XIIIIZI", "IIIIIYX"), ("YIIIIIZ", "IIIIIYX")):
    lab = pauli.pauli_multiply(a, b)[1]
    prods[(a, b)] = (lab, not pauli.paulis_commute(lab, "XXXXXXX"), not pauli.paulis_commute(lab, "ZZZZZZZ"))
check("Ex 13.9 products: ZIIIIZZ (Z class), XIIIIXX (X class), YIIIIYY (Y class)",
      [v for v in prods.values()] == [("ZIIIIZZ", True, False), ("XIIIIXX", False, True), ("YIIIIYY", True, True)], str(prods))
zfirst = codes.StabilizerCode("steane z first", steane.stabilizers[3:] + steane.stabilizers[:3], steane.logical_x,
                              steane.logical_z, steane.encoding_circuit, data_qubit=2)
check("Ex 13.12 Z-type checks listed first: same failing counts",
      zfirst.count_failing_patterns_by_weight() == joint)
h15 = np.array([[(j + 1) >> (3 - i) & 1 for j in range(15)] for i in range(4)], dtype=np.uint8)
H15 = stabilizer.css_check_matrix(h15, h15)
check("Ex 13.13 Hamming(15,11): h h^T = 0; CSS(h,h) is [[15,7,3]]; 7 logical pairs",
      not gf2.matmul(h15, h15.T).any() and stabilizer.num_logical_qubits(H15) == 7 and stabilizer.distance(H15) == 3
      and len(stabilizer.logical_operators(H15)) == 7)
ext_words = [list(w) + [sum(w) % 2] for w in sorted(ham)]
G8 = np.array(ext_words, dtype=np.uint8)
r8 = gf2.rank(G8)
basis8 = np.array([w for w in gf2.rref(G8)[0] if w.any()], dtype=np.uint8)
check("Ex 13.13(b) extended Hamming [8,4,4] is self-dual (rank 4, G G^T = 0): CSS(h8, h8) has k = 8 - 4 - 4 = 0",
      r8 == 4 and not gf2.matmul(basis8, basis8.T).any()
      and stabilizer.num_logical_qubits(stabilizer.css_check_matrix(basis8, basis8)) == 0
      and min(sum(w) for w in ext_words if any(w)) == 4)

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
