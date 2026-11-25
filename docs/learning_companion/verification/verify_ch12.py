"""Checks for Chapter 12 (Paulis as bits: check matrices and the symplectic product).

Run from the repository root:  python docs/learning_companion/verification/verify_ch12.py
Read-only: imports the repository; writes nothing. Exits 1 if a check fails.
Every number quoted in Chapter 12 and its solutions is produced or checked here.
Written BEFORE the chapter text (decision L11): the expected values below are hand predictions.
"""

import itertools
import math
import sys

import numpy as np

from qec import codes, gf2, pauli, stabilizer
from qec import statevector as sv

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


rng = np.random.default_rng(20261126)
M = pauli.pauli_matrix
CODES = {
    "three": ["ZZI", "IZZ"],
    "shor": ["ZZIIIIIII", "IZZIIIIII", "IIIZZIIII", "IIIIZZIII", "IIIIIIZZI", "IIIIIIIZZ",
             "XXXXXXIII", "IIIXXXXXX"],
    "steane": ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"],
    "422": ["XXXX", "ZZZZ"],
    "five": ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"],
}


def bits(label):
    x, z = pauli.label_to_xz(label)
    return np.concatenate([x, z]).astype(np.uint8)


def sp(a, b):
    """Symplectic product of two 2n-bit rows, written out from the definition."""
    n = len(a) // 2
    return int((a[:n] @ b[n:] + a[n:] @ b[:n]) % 2)


def all_labels(n):
    return ["".join(t) for t in itertools.product("IXYZ", repeat=n)]


def Lam(n):
    Z = np.zeros((n, n), dtype=np.uint8)
    E = np.eye(n, dtype=np.uint8)
    return np.block([[Z, E], [E, Z]])


# ---------------------------------------------------------------- D.1 binary form
check("D.1 XZIY -> x = 1001, z = 0101", list(bits("XZIY")) == [1, 0, 0, 1, 0, 1, 0, 1])
check("D.1 check_matrix(three) = [000|110 ; 000|011]",
      stabilizer.check_matrix(CODES["three"]).tolist() == [[0, 0, 0, 1, 1, 0], [0, 0, 0, 0, 1, 1]])
check("D.1 labels_of inverts check_matrix (five codes)",
      all(stabilizer.labels_of(stabilizer.check_matrix(v)) == v for v in CODES.values()))
check("D.1 4^n strings <-> 2^(2n) bit vectors (n = 3: 64, all distinct)",
      len({tuple(bits(l)) for l in all_labels(3)}) == 64)
check("D.1 xz_to_label uses 'IXZY'[x + 2z]", pauli.xz_to_label([1, 0, 1, 0], [0, 1, 1, 0]) == "XZYI")
try:
    stabilizer.check_matrix(["-ZZ"])
    raised = False
except ValueError:
    raised = True
check("D.1 a sign cannot be written: check_matrix(['-ZZ']) raises ValueError", raised)

# ---------------------------------------------------------------- D.2 products = XOR
ok = True
for a, b in itertools.product(all_labels(2), repeat=2):
    ok &= np.array_equal(bits(a) ^ bits(b), bits(pauli.pauli_multiply(a, b)[1]))
check("D.2 product = XOR of rows, all 256 two-qubit pairs", ok)
check("D.2 X*Z: (10) xor (01) = (11) = Y, and XZ = -iY (phase lost)",
      list(bits("X") ^ bits("Z")) == [1, 1] and pauli.pauli_multiply("X", "Z") == (-1j, "Y"))
check("Ex 12.1 YYI * IXZ: rows 110|110 xor 010|001 = 100|111 = YZZ; pauli_multiply phase -i",
      list(bits("YYI") ^ bits("IXZ")) == [1, 0, 0, 1, 1, 1] and pauli.pauli_multiply("YYI", "IXZ") == (-1j, "YZZ"),
      str(pauli.pauli_multiply("YYI", "IXZ")))

# ---------------------------------------------------------------- D.3 symplectic product, derived
XZ = {(0, 0): np.eye(2), (1, 0): sv.X, (0, 1): sv.Z, (1, 1): sv.X @ sv.Z}
check("D.3 X^1 Z^1 = XZ = -iY", np.allclose(XZ[(1, 1)], -1j * sv.Y))
check("D.3 ZX = -XZ", np.allclose(sv.Z @ sv.X, -sv.X @ sv.Z))
ok = True
for (xa, za), (xb, zb) in itertools.product(XZ, repeat=2):
    A, B = XZ[(xa, za)], XZ[(xb, zb)]
    ok &= np.allclose(A @ B, (-1) ** (za * xb + xa * zb) * B @ A)
check("D.3 single qubit: X^xa Z^za X^xb Z^zb = (-1)^(za xb + xa zb) (reversed), all 16", ok)
ok = all(sp(bits(a), bits(b)) == (0 if pauli.paulis_commute(a, b) else 1)
         for a, b in itertools.product(all_labels(2), repeat=2))
check("D.3 symplectic product = commutation, all 256 two-qubit pairs", ok)
ok = True
for _ in range(500):
    a = "".join(rng.choice(list("IXYZ"), size=7))
    b = "".join(rng.choice(list("IXYZ"), size=7))
    ok &= sp(bits(a), bits(b)) == (0 if np.allclose(M(a) @ M(b), M(b) @ M(a)) else 1)
check("D.3 symplectic product vs matrices, 500 random 7-qubit pairs", ok)
ok = True
for _ in range(50):
    A = rng.integers(0, 2, size=(4, 10)).astype(np.uint8)
    B = rng.integers(0, 2, size=(3, 10)).astype(np.uint8)
    ok &= np.array_equal(gf2.matmul(gf2.matmul(A, Lam(5)), B.T), stabilizer.commutation_matrix(A, B))
check("D.3 a Lambda b^T = commutation_matrix(a, b) (50 random pairs of matrices)", ok)
vecs = [np.array(v, dtype=np.uint8) for v in itertools.product((0, 1), repeat=6)]
check("D.3 <a,a> = 0 for all 64 vectors (n = 3); <a,b> = <b,a>",
      all(sp(v, v) == 0 for v in vecs) and all(sp(u, v) == sp(v, u) for u in vecs[:20] for v in vecs))
check("D.3 bilinear: <a, b xor c> = <a,b> + <a,c> (random)",
      all(sp(u, v ^ w) == (sp(u, v) + sp(u, w)) % 2 for u, v, w in (rng.integers(0, 2, size=(3, 8)).astype(np.uint8) for _ in range(200))))
check("D.3 plain dot product is NOT the rule: X vs X has x.x = 1 but they commute",
      int(bits("X") @ bits("X")) % 2 == 1 and pauli.paulis_commute("X", "X"))
check("Example 12.1 XYZI = 1100|0110, ZZXI = 0010|1100; x1.z2 = 2, z1.x2 = 1 -> 1, anticommute",
      list(bits("XYZI")) == [1, 1, 0, 0, 0, 1, 1, 0] and list(bits("ZZXI")) == [0, 0, 1, 0, 1, 1, 0, 0]
      and int(bits("XYZI")[:4] @ bits("ZZXI")[4:]) == 2 and int(bits("XYZI")[4:] @ bits("ZZXI")[:4]) == 1
      and sp(bits("XYZI"), bits("ZZXI")) == 1)
cm = stabilizer.commutation_matrix(stabilizer.check_matrix(["XYZI", "ZZXI", "XXXX"]))
check("Example 12.1 commutation matrix of XYZI, ZZXI, XXXX = [[0,1,0],[1,0,0],[0,0,0]]",
      cm.tolist() == [[0, 1, 0], [1, 0, 0], [0, 0, 0]])
check("Ex 12.2 <XZZXI, IXZZX> = 0 (x1.z2 = 1, z1.x2 = 1)",
      int(bits("XZZXI")[:5] @ bits("IXZZX")[5:]) == 1 and int(bits("XZZXI")[5:] @ bits("IXZZX")[:5]) == 1
      and sp(bits("XZZXI"), bits("IXZZX")) == 0)

# ---------------------------------------------------------------- D.4 check matrix, commutation test, syndromes
for name, v in CODES.items():
    H = stabilizer.check_matrix(v)
    n = H.shape[1] // 2
    ok = not gf2.matmul(gf2.matmul(H, Lam(n)), H.T).any() and stabilizer.all_commute(H)
    hx, hz = H[:, :n], H[:, n:]
    ok &= np.array_equal(gf2.matmul(gf2.matmul(H, Lam(n)), H.T), gf2.add(gf2.matmul(hx, hz.T), gf2.matmul(hz, hx.T)))
    check(f"D.4 {name}: H Lambda H^T = Hx Hz^T + Hz Hx^T = 0", ok)
hamming = np.array([[0, 0, 0, 1, 1, 1, 1], [0, 1, 1, 0, 0, 1, 1], [1, 0, 1, 0, 1, 0, 1]], dtype=np.uint8)
check("D.4 Steane: Hx Hz^T = H H^T = 0 (Hamming)", not gf2.matmul(hamming, hamming.T).any())
Hst = stabilizer.check_matrix(CODES["steane"])
st = codes.steane_code()
ok = True
for e in all_labels(7):
    s = gf2.matmul(gf2.matmul(Hst, Lam(7)), bits(e)[:, None])[:, 0]
    ok &= tuple(int(t) for t in s) == st.syndrome_of(e)
check("D.4 syndrome s = H Lambda e^T equals StabilizerCode.syndrome_of, all 16384 Steane errors", ok)
sy = gf2.matmul(gf2.matmul(Hst, Lam(7)), bits("IIYIIII")[:, None])[:, 0].tolist()
check("Example 12.2 Steane, Y on qubit 2: syndrome (0,1,1,0,1,1)", sy == [0, 1, 1, 0, 1, 1])
check("D.4 H Lambda = [Hz | Hx] (swap halves)",
      np.array_equal(gf2.matmul(Hst, Lam(7)), np.hstack([Hst[:, 7:], Hst[:, :7]])))

# ---------------------------------------------------------------- D.5 independence = rank
RANKS = {"three": 2, "shor": 8, "steane": 6, "422": 2, "five": 4}
check("D.5 ranks 2, 8, 6, 2, 4 = number of generators (all independent)",
      all(gf2.rank(stabilizer.check_matrix(CODES[c])) == r == len(CODES[c]) for c, r in RANKS.items()))
red = stabilizer.check_matrix(["ZZI", "IZZ", "ZIZ"])
check("D.5 three-qubit plus ZIZ: rank 2, not independent, still k = 1",
      gf2.rank(red) == 2 and not stabilizer.is_independent(red) and stabilizer.num_logical_qubits(red) == 1)
check("D.5 k = n - rank: 1, 1, 1, 2, 1",
      [stabilizer.num_logical_qubits(stabilizer.check_matrix(CODES[c])) for c in RANKS] == [1, 1, 1, 2, 1])
H3 = stabilizer.check_matrix(CODES["three"])
check("D.5 in_group(three, ZIZ) True; ZII False; XXX False",
      stabilizer.in_group(H3, "ZIZ") and not stabilizer.in_group(H3, "ZII") and not stabilizer.in_group(H3, "XXX"))
# sign blindness: ZZ and -ZZ have the same row; their product is -I but rank is 1
check("D.5 ZZ and -ZZ: same row, rank 1, joint +1 space empty (matrix)",
      gf2.rank(np.vstack([bits("ZZ"), bits("ZZ")])) == 1
      and np.allclose((np.eye(4) + M("ZZ")) @ (np.eye(4) - M("ZZ")), 0))
# A dependency among commuting Hermitian generators multiplies to +I or -I
ok = True
for _ in range(100):
    # product of generators that XOR to zero: g1 g2 g3 with g3 = g1 g2 up to phase
    a = "".join(rng.choice(list("IXYZ"), size=4))
    b = "".join(rng.choice(list("IXYZ"), size=4))
    if not pauli.paulis_commute(a, b):
        continue
    ph, c = pauli.pauli_multiply(a, b)          # c = ph^-1 a b; ph is +-1 since a, b commute
    ok &= ph in (1, -1)
check("D.5 product of two commuting Pauli strings has phase +-1 (random)", ok)

# ---------------------------------------------------------------- D.6 normalizer as a null space
NULL = {"three": 4, "shor": 10, "steane": 8, "422": 6, "five": 6}
for c, d in NULL.items():
    H = stabilizer.check_matrix(CODES[c])
    N = stabilizer.normalizer(H)
    n = H.shape[1] // 2
    ok = N.shape == (d, 2 * n) and d == 2 * n - gf2.rank(H)
    ok &= not stabilizer.commutation_matrix(N, H).any()
    ok &= gf2.rank(np.vstack([N, H])) == gf2.rank(N)           # rows of H lie in span(N)
    ok &= gf2.rank(np.hstack([H[:, n:], H[:, :n]])) == gf2.rank(H)
    ok &= (d - gf2.rank(H)) // 2 == stabilizer.num_logical_qubits(H)
    check(f"D.6 {c}: normalizer basis has 2n - r = {d} rows, commutes with H, contains rowspace(H); (dim N - r)/2 = k", ok)
N3 = stabilizer.normalizer(H3)
check("D.6 three-qubit normalizer basis (library) = XXX, ZII, IZI, IIZ",
      stabilizer.labels_of(N3) == ["XXX", "ZII", "IZI", "IIZ"], str(stabilizer.labels_of(N3)))
N422 = stabilizer.labels_of(stabilizer.normalizer(stabilizer.check_matrix(CODES["422"])))
print("     [[4,2,2]] normalizer basis (library):", N422)
N5 = stabilizer.labels_of(stabilizer.normalizer(stabilizer.check_matrix(CODES["five"])))
print("     five-qubit normalizer basis (library):", N5)


def trace_logicals(matrix):
    """Re-implementation of stabilizer.logical_operators that records every step (labels)."""
    n = matrix.shape[1] // 2
    cands = [r.copy() for r in stabilizer.normalizer(matrix)]
    steps, pairs = [], []
    while cands:
        first = cands.pop(0)
        idx = next((i for i, o in enumerate(cands) if sp(first, o)), None)
        if idx is None:
            steps.append(("drop", pauli.xz_to_label(first[:n], first[n:])))
            continue
        second = cands.pop(idx)
        new = []
        for o in cands:
            fix = np.zeros_like(o)
            if sp(o, second):
                fix ^= first
            if sp(o, first):
                fix ^= second
            new.append(o ^ fix)
        cands = new
        f, s_ = first, second
        if f[:n].sum() < s_[:n].sum():
            f, s_ = s_, f
        pairs.append((pauli.xz_to_label(f[:n], f[n:]), pauli.xz_to_label(s_[:n], s_[n:])))
        steps.append(("pair", pairs[-1], [pauli.xz_to_label(o[:n], o[n:]) for o in cands]))
    return pairs, steps


p3, s3 = trace_logicals(H3)
check("D.6 trace (three-qubit): pair (XXX, ZII); IZI -> ZZI, IIZ -> ZIZ; both dropped",
      p3 == [("XXX", "ZII")] and s3[0][2] == ["ZZI", "ZIZ"] and s3[1:] == [("drop", "ZZI"), ("drop", "ZIZ")], str(s3))
p422, s422 = trace_logicals(stabilizer.check_matrix(CODES["422"]))
print("     [[4,2,2]] trace:", s422)
check("Ex 12.9 trace (422) reproduces the library output",
      p422 == stabilizer.logical_operators(stabilizer.check_matrix(CODES["422"])))
for c, v in CODES.items():
    H = stabilizer.check_matrix(v)
    prs = stabilizer.logical_operators(H)
    labs = [l for pr in prs for l in pr]
    ok = len(prs) == stabilizer.num_logical_qubits(H)
    ok &= all(all(pauli.paulis_commute(g, l) for g in v) for l in labs)
    ok &= all(not stabilizer.in_group(H, l) for l in labs)
    for i, (xa, za) in enumerate(prs):
        for j, (xb, zb) in enumerate(prs):
            ok &= pauli.paulis_commute(xa, zb) == (i != j)
            ok &= pauli.paulis_commute(xa, xb) and pauli.paulis_commute(za, zb)
    ok &= gf2.rank(np.vstack([H] + [bits(l) for l in labs])) == gf2.rank(H) + 2 * len(prs)
    check(f"D.6 {c}: library logical pairs valid: {prs}", ok)
check("D.6 Shor: library names (XXXIIIIII, ZIIZIIZII); codes.shor_code names logical_x = ZIIZIIZII (swapped)",
      stabilizer.logical_operators(stabilizer.check_matrix(CODES["shor"])) == [("XXXIIIIII", "ZIIZIIZII")]
      and codes.shor_code().logical_x == "ZIIZIIZII" and codes.shor_code().logical_z == "XXXIIIIII")
Hsh = stabilizer.check_matrix(CODES["shor"])
check("Example 12.3 Shor: XXXXXXXXX commutes with all checks, not in group; times XXXIIIIII = IIIXXXXXX (a generator)",
      not stabilizer.commutation_matrix(stabilizer.check_matrix(["XXXXXXXXX"]), Hsh).any()
      and not stabilizer.in_group(Hsh, "XXXXXXXXX")
      and pauli.pauli_multiply("XXXXXXXXX", "XXXIIIIII")[1] == "IIIXXXXXX")
check("Example 12.3 Shor: XXXIIIXXX is in the group (product of the two X checks)",
      pauli.pauli_multiply("XXXXXXIII", "IIIXXXXXX")[1] == "XXXIIIXXX" and stabilizer.in_group(Hsh, "XXXIIIXXX"))

# ---------------------------------------------------------------- D.7 distance by search: cost
def upto(n, w):
    return sum(math.comb(n, j) * 3**j for j in range(1, w + 1))


check("D.7 strings of weight <= 2: Steane 210, Shor 351", upto(7, 2) == 210 and upto(9, 2) == 351)
check("D.7 n = 25 (d = 5 surface code): weight <= 4 is 1,089,525; weight 5 alone 12,910,590",
      upto(25, 4) == 1_089_525 and math.comb(25, 5) * 3**5 == 12_910_590)
w49 = upto(49, 6)
print("     n = 49 (d = 7), weight <= 6:", f"{w49:,}")
check("D.7 n = 49: weight <= 6 is 10,675,244,811 (about 1.1e10)", w49 == 10_675_244_811, f"{w49:,}")
check("D.7 all 4^n - 1 strings: n = 25 about 1.1e15", abs((4**25 - 1) - 1.1259e15) / 1.1259e15 < 1e-3)
# library distance agrees with an independent search over the normalizer (Steane)
Nst = stabilizer.normalizer(Hst)
best = min(int(((v[:7] | v[7:]) > 0).sum())
           for mask in itertools.product((0, 1), repeat=Nst.shape[0]) if any(mask)
           for v in [gf2.matmul(np.array(mask, dtype=np.uint8)[None, :], Nst)[0]]
           if gf2.rank(np.vstack([Hst, v])) > gf2.rank(Hst))
check("D.7 Steane: minimum weight over the 2^8 - 1 normalizer combinations outside S = 3 = library",
      best == 3 == stabilizer.distance(Hst))

# ---------------------------------------------------------------- StabilizerCode syndrome formula (Ex 12.12)
three = codes.three_qubit_code()
check("Ex 12.12 StabilizerCode stores stab_x, stab_z; x @ stab_z.T + z @ stab_x.T = H Lambda e^T (three, all 64)",
      all(tuple(gf2.matmul(gf2.matmul(H3, Lam(3)), bits(e)[:, None])[:, 0].tolist()) == three.syndrome_of(e)
          for e in all_labels(3)))

# ---------------------------------------------------------------- text and exercise extras
check("D.7 weight-d counts: Steane 35*27 = 945; Shor 84*27 = 2268",
      math.comb(7, 3) * 27 == 945 and math.comb(9, 3) * 27 == 2268)
check("Example 12.4 1.07e10 candidates at 1e6/s is about 3 hours", abs(10_675_244_811 / 1e6 / 3600 - 2.97) < 0.01)
shor_c = codes.shor_code()
cls = {}
for lab in ("XXXXXXXXX", "ZZZZZZZZZ", "ZIIIIIIII", "XIIIIIIII"):
    syn_ = tuple(int(t) for t in stabilizer.commutation_matrix(Hsh, stabilizer.check_matrix([lab]))[:, 0])
    if any(syn_):
        cls[lab] = syn_
    else:
        cls[lab] = "stabilizer" if stabilizer.in_group(Hsh, lab) else "logical"
check("Ex 12.11 Shor: XXXXXXXXX logical, ZZZZZZZZZ logical, Z0 syndrome 00000010, X0 syndrome 10000000",
      cls == {"XXXXXXXXX": "logical", "ZZZZZZZZZ": "logical", "ZIIIIIIII": (0, 0, 0, 0, 0, 0, 1, 0),
              "XIIIIIIII": (1, 0, 0, 0, 0, 0, 0, 0)}, str(cls))
check("Ex 12.11 ZZZZZZZZZ ~ ZIIZIIZII (times IZZ on each block, a stabilizer)",
      stabilizer.in_group(Hsh, pauli.pauli_multiply("ZZZZZZZZZ", "ZIIZIIZII")[1]))
swapped = codes.StabilizerCode("shor swapped", CODES["shor"], shor_c.logical_z, shor_c.logical_x,
                               shor_c.encoding_circuit)
check("Ex 12.13 swapping the names of logical X and Z leaves the failing counts unchanged (Shor)",
      swapped.count_failing_patterns_by_weight() == shor_c.count_failing_patterns_by_weight()
      == [0, 0, 117, 1437, 7677, 23949, 46791, 57519, 43335, 15783])
h = hamming
check("Example 12.2 column 2 of the Hamming matrix is (0,1,1) = binary 3", h[:, 2].tolist() == [0, 1, 1])
check("Ex 12.8 null(H Lambda) for three-qubit: H Lambda = [Hz | 0]; 2^4 = 16 strings",
      np.array_equal(gf2.matmul(H3, Lam(3)), np.hstack([H3[:, 3:], np.zeros((2, 3), dtype=np.uint8)])))

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
