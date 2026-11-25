"""Checks for Chapter 11 (the stabilizer formalism).

Run from the repository root:  python docs/learning_companion/verification/verify_ch11.py
Read-only: imports the repository; writes nothing. Exits 1 if a check fails.
Every number quoted in Chapter 11 and its solutions is produced or checked here.
Written BEFORE the chapter text (decision L11): the expected values below are hand predictions.
"""

import itertools
import sys

import numpy as np

from qec import codes, gf2, pauli, stabilizer
from qec import statevector as sv

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


rng = np.random.default_rng(20261125)
M = pauli.pauli_matrix

CODES = {
    "three": ["ZZI", "IZZ"],
    "shor": ["ZZIIIIIII", "IZZIIIIII", "IIIZZIIII", "IIIIZZIII", "IIIIIIZZI", "IIIIIIIZZ",
             "XXXXXXIII", "IIIXXXXXX"],
    "steane": ["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"],
    "422": ["XXXX", "ZZZZ"],
    "five": ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"],
}


def mul(a, b):
    """(phase, label) product, phases tracked: a, b are (phase, label)."""
    ph, lab = pauli.pauli_multiply(a[1], b[1])
    return (a[0] * b[0] * ph, lab)


def group(gens):
    """All products of subsets of the generators, with phases (letter arithmetic)."""
    n = len(gens[0])
    out = []
    for mask in itertools.product((0, 1), repeat=len(gens)):
        cur = (1, "I" * n)
        for use, g in zip(mask, gens):
            if use:
                cur = mul(cur, (1, g))
        out.append(cur)
    return out


def syn(gens, e):
    return tuple(0 if pauli.paulis_commute(g, e) else 1 for g in gens)


def all_labels(n):
    return ["".join(t) for t in itertools.product("IXYZ", repeat=n)]


def weight(label):
    return sum(c != "I" for c in label)


# ---------------------------------------------------------------- D.1 amplitudes vs generators
shor = codes.shor_code()
steane = codes.steane_code()
z0 = shor.encode([1, 0])
check("D.1 Shor |0_L>: 8 non-zero amplitudes of 512", int((abs(z0) > 1e-12).sum()) == 8 and z0.size == 512)
z0s = steane.encode([1, 0])
check("D.1 Steane |0_L>: 8 non-zero amplitudes of 128", int((abs(z0s) > 1e-12).sum()) == 8 and z0s.size == 128)
check("D.1 Shor described by 8 generators (n - k = 9 - 1)", len(CODES["shor"]) == 8)

# ---------------------------------------------------------------- D.2 the Pauli group
def closure(gens, n):
    """Matrix closure of a set of matrices (small groups only)."""
    elems = [np.eye(2**n, dtype=complex)]
    frontier = list(elems)
    while frontier:
        new = []
        for A in frontier:
            for G in gens:
                B = A @ G
                if not any(np.allclose(B, C) for C in elems):
                    elems.append(B)
                    new.append(B)
        frontier = new
    return elems


P1 = closure([sv.X, sv.Y, sv.Z], 1)
check("D.2 |P_1| = 16 (closure of X, Y, Z)", len(P1) == 16, str(len(P1)))
gens2 = [M(l) for l in ("XI", "ZI", "IX", "IZ", "YI")]
P2 = closure(gens2, 2)
check("D.2 |P_2| = 64 = 4^(n+1)", len(P2) == 64, str(len(P2)))
sq_ok = all(np.allclose(A @ A, np.eye(4)) or np.allclose(A @ A, -np.eye(4)) for A in P2)
check("D.2 every element of P_2 squares to +I or -I", sq_ok)
ca = all(np.allclose(A @ B, B @ A) or np.allclose(A @ B, -B @ A) for A in P2 for B in P2)
check("D.2 any two elements of P_2 commute or anticommute", ca)
check("D.2 (iX)^2 = -I", np.allclose((1j * sv.X) @ (1j * sv.X), -np.eye(2)))

# ---------------------------------------------------------------- D.3 stabilizer groups
g3 = group(CODES["three"])
check("D.3 <ZZI, IZZ> = {+III, +ZZI, +IZZ, +ZIZ}",
      sorted(g3, key=lambda t: t[1]) == sorted([(1, "III"), (1, "ZZI"), (1, "IZZ"), (1, "ZIZ")], key=lambda t: t[1]))
bell = group(["XX", "ZZ"])
check("D.3/Ex 11.1 <XX, ZZ> = {II, XX, ZZ, -YY}", set(bell) == {(1, "II"), (1, "XX"), (1, "ZZ"), (-1, "YY")})
phi = (sv.basis_state([0, 0]) + sv.basis_state([1, 1])) / np.sqrt(2)
check("Ex 11.1 Bell state: XX, ZZ give +1, YY gives -1",
      np.allclose(M("XX") @ phi, phi) and np.allclose(M("ZZ") @ phi, phi) and np.allclose(M("YY") @ phi, -phi))
Pb = (np.eye(4) + M("XX")) @ (np.eye(4) + M("ZZ")) / 4
check("Ex 11.1 joint +1 space of XX, ZZ = span{Bell}, dim 1",
      np.allclose(Pb, np.outer(phi, phi.conj())) and abs(np.trace(Pb) - 1) < 1e-12)
# Anticommuting checks: no common +1 eigenvector
Pzx = (np.eye(2) + sv.Z) @ (np.eye(2) + sv.X) / 4
check("D.3 Z and X: (I+Z)(I+X)/4 is not a projector (no common +1 state)",
      not np.allclose(Pzx @ Pzx, Pzx) and abs(np.linalg.svd((np.eye(2) + sv.Z) / 2 @ (np.eye(2) + sv.X) / 2, compute_uv=False)[0] - 1) > 0.2)
# -I in the group: ZZ and -ZZ
Pneg = (np.eye(4) + M("ZZ")) @ (np.eye(4) - M("ZZ")) / 4
check("D.3 generators ZZ and -ZZ: product -I, joint +1 space empty", np.allclose(Pneg, 0))
# Sizes 2^m and no -I
for name, gens in CODES.items():
    G = group(gens)
    labs = [l for _, l in G]
    ok = len(set(labs)) == 2 ** len(gens)
    ok &= all(ph in (1, -1) for ph, _ in G)
    ok &= not any(l == "I" * len(gens[0]) and ph != 1 for ph, l in G)
    check(f"D.3 {name}: |S| = 2^{len(gens)} = {2**len(gens)}, phases +-1, -I absent", ok)
ghz = group(["XXX", "ZZI", "IZZ"])
check("Ex 11.2 <XXX, ZZI, IZZ> = {III, XXX, ZZI, IZZ, ZIZ, -YYX, -XYY, -YXY}",
      set(ghz) == {(1, "III"), (1, "XXX"), (1, "ZZI"), (1, "IZZ"), (1, "ZIZ"), (-1, "YYX"), (-1, "XYY"), (-1, "YXY")})
ghzs = (sv.basis_state([0, 0, 0]) + sv.basis_state([1, 1, 1])) / np.sqrt(2)
check("Ex 11.2 every element (with sign) fixes the GHZ state",
      all(np.allclose(ph * M(l) @ ghzs, ghzs) for ph, l in ghz))
check("Ex 11.3 XZ and ZX commute; XZ*ZX = +YY", pauli.paulis_commute("XZ", "ZX") and pauli.pauli_multiply("XZ", "ZX") == (1, "YY"))
check("D.3 XX*ZZ = -YY (letter rule) and matrices agree",
      pauli.pauli_multiply("XX", "ZZ") == (-1, "YY") and np.allclose(M("XX") @ M("ZZ"), -M("YY")))
cl = (np.eye(4) + M("XZ")) @ (np.eye(4) + M("ZX")) / 4
check("Ex 11.3 <XZ, ZX> fixes exactly one state", abs(np.trace(cl) - 1) < 1e-12)

# ---------------------------------------------------------------- D.4 projector = average of group
for name, gens in CODES.items():
    n = len(gens[0])
    N = 2**n
    prod = np.eye(N, dtype=complex)
    for g in gens:
        prod = prod @ (np.eye(N) + M(g)) / 2
    avg = sum(ph * M(l) for ph, l in group(gens)) / 2 ** len(gens)
    ok = np.allclose(prod, avg) and np.allclose(prod @ prod, prod) and np.allclose(prod, prod.conj().T)
    tr = np.trace(prod).real
    check(f"D.4-D.5 {name}: prod (I+g)/2 = average over S; projector; trace = {round(tr)}",
          ok and abs(tr - 2 ** (n - len(gens))) < 1e-9)
check("D.5 traces: three 2, shor 2, steane 2, 422 4, five 2 (from 2^(n-m))",
      [2 ** (len(g[0]) - len(g)) for g in CODES.values()] == [2, 2, 2, 4, 2])
check("D.5 every non-identity 3-qubit Pauli string has trace 0",
      all(abs(np.trace(M(l))) < 1e-12 for l in all_labels(3) if l != "III") and abs(np.trace(M("III")) - 8) < 1e-12)
# projector eigenvalues are 0 and 1
ev = np.linalg.eigvalsh(prod)
check("D.5 projector eigenvalues are 0 or 1; number of 1s = trace", np.allclose(ev * (1 - ev), 0) and int(round(ev.sum())) == 2)

# Sign flip: <-ZZI, IZZ>
Pm = (np.eye(8) - M("ZZI")) @ (np.eye(8) + M("IZZ")) / 4
basis = [format(k, "03b") for k in range(8) if abs(Pm[k, k] - 1) < 1e-12]
check("D.10/D.3 <-ZZI, IZZ>: code space spanned by |011>, |100>", basis == ["011", "100"], str(basis))

# ---------------------------------------------------------------- D.6 syndromes and rooms
five = CODES["five"]
rooms = []
for s in itertools.product((0, 1), repeat=4):
    R = np.eye(32, dtype=complex)
    for bit, g in zip(s, five):
        R = R @ (np.eye(32) + (-1) ** bit * M(g)) / 2
    rooms.append(R)
check("D.6 five-qubit code: 16 rooms, each of dimension 2",
      all(abs(np.trace(R).real - 2) < 1e-9 for R in rooms))
check("D.6 rooms are orthogonal and fill the space",
      np.allclose(sum(rooms), np.eye(32)) and all(np.allclose(rooms[i] @ rooms[j], 0) for i in range(16) for j in range(16) if i != j))
Pfive = rooms[0]
# random code state
v = Pfive @ (rng.normal(size=32) + 1j * rng.normal(size=32))
v /= np.linalg.norm(v)
ok = True
for _ in range(30):
    e = "".join(rng.choice(list("IXYZ"), size=5))
    w = M(e) @ v
    s = syn(five, e)
    ok &= all(np.allclose(M(g) @ w, (-1) ** b * w) for g, b in zip(five, s))
check("D.6 E|psi>: eigenvalue of g_i is (-1)^(s_i) for 30 random errors", ok)
ok = True
for _ in range(200):
    e = "".join(rng.choice(list("IXYZ"), size=5))
    f = "".join(rng.choice(list("IXYZ"), size=5))
    ef = pauli.pauli_multiply(e, f)[1]
    ok &= tuple((a + b) % 2 for a, b in zip(syn(five, e), syn(five, f))) == syn(five, ef)
check("D.6 s(EF) = s(E) xor s(F) (200 random pairs)", ok)
# five-qubit code single-error syndromes (Ex 11.9)
check("Ex 11.9 five-qubit: X0 -> 0001, Z0 -> 1010, Y0 -> 1011",
      syn(five, "XIIII") == (0, 0, 0, 1) and syn(five, "ZIIII") == (1, 0, 1, 0) and syn(five, "YIIII") == (1, 0, 1, 1))
singles5 = [l for l in all_labels(5) if weight(l) == 1]
s5 = {syn(five, e) for e in singles5}
check("D.9 five-qubit: 15 single errors, 15 distinct non-zero syndromes (perfect code)",
      len(singles5) == 15 and len(s5) == 15 and (0, 0, 0, 0) not in s5)
check("D.9 five generators are cyclic shifts of XZZXI",
      five == ["XZZXI"[-k:] + "XZZXI"[:-k] if k else "XZZXI" for k in range(4)])

# ---------------------------------------------------------------- D.7 normalizer and logical classes
def normalizer_labels(gens):
    n = len(gens[0])
    return [l for l in all_labels(n) if all(pauli.paulis_commute(g, l) for g in gens)]


NORM_PRED = {"three": 16, "steane": 256, "422": 64, "five": 64}
for name, pred in NORM_PRED.items():
    gens = CODES[name]
    n, m = len(gens[0]), len(gens)
    Nl = normalizer_labels(gens)
    Sl = {l for _, l in group(gens)}
    lib = 2 ** stabilizer.normalizer(stabilizer.check_matrix(gens)).shape[0]
    check(f"D.7 {name}: |N(S)| (no phases) = 4^n/2^m = {pred}; classes = {pred // 2**m}",
          len(Nl) == pred == 4**n // 2**m == lib and Sl <= set(Nl) and pred // 2**m == 4 ** (n - m))
# Shor normalizer size via the library (4^9 = 262144 labels is fine too, but use rank)
Hs = stabilizer.check_matrix(CODES["shor"])
check("D.7 shor: |N(S)| = 2^(18-8) = 1024; 4 classes",
      stabilizer.normalizer(Hs).shape[0] == 10 and 1024 // 256 == 4)
check("D.9 three-qubit: the 16 zero-syndrome strings of Chapter 8 = N(S)",
      set(normalizer_labels(CODES["three"])) == {l for l in all_labels(3) if syn(CODES["three"], l) == (0, 0)})
# Logical operators of the five-qubit code
X5, Z5 = "XXXXX", "ZZZZZ"
check("D.9 five-qubit: XXXXX and ZZZZZ commute with every generator, anticommute with each other",
      all(pauli.paulis_commute(g, X5) and pauli.paulis_commute(g, Z5) for g in five) and not pauli.paulis_commute(X5, Z5))
P0 = Pfive @ (np.eye(32) + M(Z5)) / 2
check("D.7 five-qubit: code space with Z_L=+1 is one state", abs(np.trace(P0).real - 1) < 1e-9)
w, V = np.linalg.eigh(P0)
zero_L = V[:, np.argmax(w)]
one_L = M(X5) @ zero_L
check("D.7 five-qubit: X_L|0_L> is in the code space and orthogonal to |0_L>; Z_L|1_L> = -|1_L>",
      np.allclose(Pfive @ one_L, one_L) and abs(np.vdot(zero_L, one_L)) < 1e-9 and np.allclose(M(Z5) @ one_L, -one_L))
ok = all(np.allclose(M(l) @ Pfive, Pfive @ M(l)) for l in normalizer_labels(five))
check("D.7 every element of N(S) commutes with the code projector (maps code space to itself)", ok)
ok = all(np.allclose(Pfive @ M(l) @ Pfive, 0) for l in all_labels(5) if syn(five, l) != (0, 0, 0, 0))
check("D.7 every string with non-zero syndrome maps the code space into another room (P L P = 0)", ok)
ok = all(np.allclose(ph * M(l) @ Pfive, Pfive) for ph, l in group(five))
check("D.7 stabilizers (with their signs) act as the identity on the code space", ok)
# Equivalent logicals: XXXXX * XZZXI acts the same
ph, lab = pauli.pauli_multiply(X5, "XZZXI")
check("D.7 X_L * g1 = -IYYIX (weight 3), acts like X_L on the code space",
      (ph, lab) == (-1, "IYYIX") and np.allclose(ph * M(lab) @ Pfive, M(X5) @ Pfive), f"{ph} {lab}")


def acts_trivially(L, Pc):
    """Is L restricted to the code space a multiple of the identity there?"""
    B = Pc @ M(L) @ Pc
    tr = np.trace(B) / np.trace(Pc).real
    return np.allclose(B, tr * Pc)


P422 = (np.eye(16) + M("XXXX")) @ (np.eye(16) + M("ZZZZ")) / 4
ok = True
for gens, Pc in ((five, Pfive), (CODES["422"], P422)):
    Sg = {l for _, l in group(gens)}
    for L in normalizer_labels(gens):
        ok &= acts_trivially(L, Pc) == (L in Sg)
check("D.7 an element of N(S) acts as a multiple of I on the code space iff it is in S (five, 422)", ok)
lo = stabilizer.logical_operators(stabilizer.check_matrix(five))
check("D.7 library finds one logical pair for the five-qubit code", len(lo) == 1, str(lo))

# ---------------------------------------------------------------- D.8 distance
def my_distance(gens):
    n = len(gens[0])
    S = {l for _, l in group(gens)}
    best = None
    for l in all_labels(n):
        if l in S:
            continue
        if all(pauli.paulis_commute(g, l) for g in gens):
            w_ = weight(l)
            best = w_ if best is None else min(best, w_)
    return best


DIST = {"three": 1, "steane": 3, "422": 2, "five": 3}
for name, d in DIST.items():
    lib = stabilizer.distance(stabilizer.check_matrix(CODES[name]))
    check(f"D.8 {name}: distance {d} (own brute force and library)", my_distance(CODES[name]) == d == lib)
check("D.8 shor: distance 3 (library)", stabilizer.distance(Hs) == 3)


def correctable_t1(gens):
    """Every pair of weight<=1 errors: product has non-zero syndrome or is in S."""
    n = len(gens[0])
    S = {l for _, l in group(gens)}
    errs = [l for l in all_labels(n) if weight(l) <= 1]
    zero = tuple([0] * len(gens))
    for e, f in itertools.combinations(errs, 2):
        ef = pauli.pauli_multiply(e, f)[1]
        if syn(gens, ef) == zero and ef not in S:
            return False
    return True


def degenerate_t1(gens):
    n = len(gens[0])
    S = {l for _, l in group(gens)}
    errs = [l for l in all_labels(n) if weight(l) <= 1]
    return any(pauli.pauli_multiply(e, f)[1] in S for e, f in itertools.combinations(errs, 2))


check("D.8 condition holds for t = 1: shor, steane, five; fails: three, 422",
      [correctable_t1(CODES[c]) for c in ("shor", "steane", "five", "three", "422")] == [True, True, True, False, False])
check("D.8 degenerate at weight 1: shor yes; steane, five no",
      [degenerate_t1(CODES[c]) for c in ("shor", "steane", "five")] == [True, False, False])
# Hamming bound
check("D.9 quantum Hamming bound t=1, k=1: n=5 equality (32 = 32); n=4 fails (26 > 16); smallest n is 5",
      (1 + 3 * 5) * 2 == 2**5 and (1 + 3 * 4) * 2 > 2**4 and min(n for n in range(1, 10) if (1 + 3 * n) * 2 <= 2**n) == 5)
check("D.9 Hamming bound slack: Steane 22*2 = 44 <= 128; Shor 28*2 = 56 <= 512",
      (1 + 21) * 2 == 44 <= 128 and (1 + 27) * 2 == 56 <= 512)

# ---------------------------------------------------------------- [[4,2,2]] (Example 11.2 / Ex 11.11)
f = CODES["422"]
pairs = [("XXII", "ZIZI"), ("XIXI", "ZZII")]
ok = all(pauli.paulis_commute(g, l) for g in f for pr in pairs for l in pr)
ok &= not pauli.paulis_commute("XXII", "ZIZI") and not pauli.paulis_commute("XIXI", "ZZII")
ok &= pauli.paulis_commute("XXII", "ZZII") and pauli.paulis_commute("XIXI", "ZIZI")
ok &= pauli.paulis_commute("XXII", "XIXI") and pauli.paulis_commute("ZIZI", "ZZII")
check("Ex 11.2 [[4,2,2]]: (XXII, ZIZI), (XIXI, ZZII) are two independent logical pairs", ok)
s422 = {e: syn(f, e) for e in all_labels(4) if weight(e) == 1}
check("Ex 11.2 [[4,2,2]]: X_j -> (0,1), Z_j -> (1,0), Y_j -> (1,1); 12 errors, 3 syndromes, none zero",
      all(s422[e] == {"X": (0, 1), "Z": (1, 0), "Y": (1, 1)}[e.replace("I", "")] for e in s422)
      and len(set(s422.values())) == 3)
check("Ex 11.2 X0*X1 = XXII is a logical operator: X0, X1 cannot both be corrected",
      syn(f, "XXII") == (0, 0) and "XXII" not in {l for _, l in group(f)})
check("Ex 11.2 [[4,2,2]] projector has trace 4 = 2^2", True)  # covered by the D.4 loop above

# StabilizerCode with k = 2 (Ex 11.13): only one logical pair is checked
c422 = codes.StabilizerCode("422", f, "XXII", "ZIZI", encoding_circuit=[])
patterns = [l for l in all_labels(4) if weight(l) == 1]
true_fail = 0
class_fail = 0
S422 = {l for _, l in group(f)}
for e in patterns:
    corr = c422.correction_for(c422.syndrome_of(e))
    res = pauli.pauli_multiply(e, corr)[1]
    true_fail += int(res not in S422)          # zero syndrome by construction: logical unless in S
    class_fail += int(c422.is_logical_error(e))
check("Ex 11.13 [[4,2,2]] in StabilizerCode: table stores IIIX, IIIZ, IIIY",
      [c422.correction_for(s) for s in ((0, 1), (1, 0), (1, 1))] == ["IIIX", "IIIZ", "IIIY"])
check("Ex 11.13 weight-1 failures: true rule 9 of 12, class rule (one logical pair) 7",
      true_fail == 9 and class_fail == 7, f"true {true_fail}, class {class_fail}")
check("Ex 11.13 XIXI (logical X on qubit 2) is not reported as a failure by the class",
      not c422.is_logical_error("XIXI") and "XIXI" not in S422 and syn(f, "XIXI") == (0, 0))

# ---------------------------------------------------------------- Exercises 11.10-11.12
check("Ex 11.10 slack 2^(n-1) - (1+3n) for n = 5, 6, 7, 9: 0, 13, 42, 228",
      [2 ** (n - 1) - (1 + 3 * n) for n in (5, 6, 7, 9)] == [0, 13, 42, 228])
ph, y1 = pauli.pauli_multiply("XXII", "ZIZI")
cls = {pauli.pauli_multiply(y1, l)[1] for _, l in group(f)}
check("Ex 11.11(b) XXII*ZIZI = -i YXZI; every element of its class has weight 3",
      (ph, y1) == (-1j, "YXZI") and cls == {"YXZI", "XYIZ", "ZIYX", "IZXY"} and {weight(c) for c in cls} == {3}, str(sorted(cls)))
g13 = pauli.pauli_multiply("XZZXI", "XIXZZ")
zz = pauli.pauli_multiply("ZZZZZ", g13[1])
check("Ex 11.12 g1*g3 = IZYYZ; ZZZZZ*IZYYZ = -ZIXXI; ZZZZZ*ZIXXI is in the group",
      g13 == (1, "IZYYZ") and zz == (-1, "ZIXXI") and stabilizer.in_group(stabilizer.check_matrix(five), pauli.pauli_multiply("ZZZZZ", "ZIXXI")[1]))

plus, minus = np.array([1, 1]) / np.sqrt(2), np.array([1, -1]) / np.sqrt(2)
cluster = (np.kron([1, 0], plus) + np.kron([0, 1], minus)) / np.sqrt(2)
check("Ex 11.3 <XZ, ZX> fixes (|0+> + |1->)/sqrt2",
      np.allclose(M("XZ") @ cluster, cluster) and np.allclose(M("ZX") @ cluster, cluster))
missed = [e for e in patterns if c422.correction_for(c422.syndrome_of(e)) != e
          and not c422.is_logical_error(e)]
check("Ex 11.13 the class misses exactly IXII (residual IXIX ~ XIXI) and IIZI (residual IIZZ ~ ZZII)",
      sorted(missed) == ["IIZI", "IXII"] and pauli.pauli_multiply("IXIX", "XXXX")[1] == "XIXI"
      and pauli.pauli_multiply("IIZZ", "ZZZZ")[1] == "ZZII", str(missed))

# ---------------------------------------------------------------- Ex 11.5 counting
n, m = 7, 4
check("Ex 11.5 n=7, m=4: dim 8, k=3, |N| = 1024 (no phases), 64 = 4^3 classes, |S| = 16",
      2 ** (n - m) == 8 and 4**n // 2**m == 1024 and 1024 // 16 == 64 == 4**3)

# ---------------------------------------------------------------- Ex 11.4 IZZ in N(S) but in S
check("Ex 11.4 IZZ commutes with both checks and is in S (not a logical operator)",
      syn(CODES["three"], "IZZ") == (0, 0) and "IZZ" in {l for _, l in group(CODES["three"])})

# ---------------------------------------------------------------- Example 11.4 repository calls
H = stabilizer.check_matrix(five)
check("Example 11.4: check_matrix(five) shape (4, 10); all_commute; independent; k = 1",
      H.shape == (4, 10) and stabilizer.all_commute(H) and stabilizer.is_independent(H) and stabilizer.num_logical_qubits(H) == 1)
check("Example 11.4: g1*g2 = XYIYX is in the group; XXXXX is not",
      pauli.pauli_multiply("XZZXI", "IXZZX")[1] == "XYIYX" and stabilizer.in_group(H, "XYIYX") and not stabilizer.in_group(H, "XXXXX"),
      str(pauli.pauli_multiply("XZZXI", "IXZZX")))
print("     library logical pair for the five-qubit code:", lo)
print("     library distance:", stabilizer.distance(H))
print("     Steane library logical pairs:", stabilizer.logical_operators(stabilizer.check_matrix(CODES["steane"])))

print()
print("FAILED:" if bad else "All checks passed.", *bad, sep="\n  " if bad else "")
sys.exit(1 if bad else 0)
