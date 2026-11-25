"""Checks for Chapter 6 (gates, Pauli operators, commutation, measuring Paulis, CNOT propagation).

Run from the repository root:  python docs/learning_companion/verification/verify_ch06.py
Read-only: imports the repository, never writes to it. Exits 1 if a check fails.
Every number quoted in Chapter 6 and in its solutions is produced or checked here.
"""

import itertools
import sys

import numpy as np

from qec import codes, noise, pauli
from qec import statevector as sv

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


I2, X, Y, Z, H, CNOT = sv.I2, sv.X, sv.Y, sv.Z, sv.H, sv.CNOT
P1 = {"I": I2, "X": X, "Y": Y, "Z": Z}
M = pauli.pauli_matrix
rng = np.random.default_rng(20261125)


def rlabel(n):
    return "".join(rng.choice(list("IXYZ"), size=n))


def rstate(n):
    a = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
    return a / np.linalg.norm(a)


def fmt(phase):
    return {1: "+", -1: "-", 1j: "+i", -1j: "-i"}[phase]


# --- D.1 gates as unitary matrices -----------------------------------------
check("D.1: H, X, Y, Z, CNOT are unitary (U^dagger U = I)",
      all(np.allclose(U.conj().T @ U, np.eye(U.shape[0])) for U in (H, X, Y, Z, CNOT)))
check("D.1: order matters: (HX)|0> != (XH)|0>  [HX|0> = |->, XH|0> = |+>]",
      np.allclose(H @ X @ [1, 0], np.array([1, -1]) / np.sqrt(2)) and np.allclose(X @ H @ [1, 0], np.array([1, 1]) / np.sqrt(2)))

# --- D.2 Pauli matrices -------------------------------------------------------
check("D.2: X^2 = Y^2 = Z^2 = I", all(np.allclose(P @ P, I2) for P in (X, Y, Z)))
check("D.2: XY = iZ, YZ = iX, ZX = iY", np.allclose(X @ Y, 1j * Z) and np.allclose(Y @ Z, 1j * X) and np.allclose(Z @ X, 1j * Y))
check("D.2: YX = -iZ, ZY = -iX, XZ = -iY", np.allclose(Y @ X, -1j * Z) and np.allclose(Z @ Y, -1j * X) and np.allclose(X @ Z, -1j * Y))
check("D.2: Y = iXZ (repository convention)", np.allclose(Y, 1j * X @ Z))
check("D.2: different non-identity Paulis anticommute (AB = -BA)",
      all(np.allclose(P1[a] @ P1[b], -P1[b] @ P1[a]) for a, b in itertools.permutations("XYZ", 2)))
check("D.2: Paulis are Hermitian (P^dagger = P)", all(np.allclose(P.conj().T, P) for P in (X, Y, Z)))
table_ok = True
for a, b in itertools.product("IXYZ", repeat=2):
    ph, c = pauli.pauli_multiply(a, b)
    table_ok &= np.allclose(P1[a] @ P1[b], ph * P1[c])
check("D.2: 4x4 multiplication table (Table 6.1) agrees with pauli.pauli_multiply and the matrices", table_ok)
check("D.2: action on basis: X|0>=|1>, Y|0>=i|1>, Y|1>=-i|0>, Z|1>=-|1>",
      np.allclose(X @ [1, 0], [0, 1]) and np.allclose(Y @ [1, 0], [0, 1j]) and np.allclose(Y @ [0, 1], [-1j, 0]) and np.allclose(Z @ [0, 1], [0, -1]))

# --- D.3 eigenvalues ----------------------------------------------------------
s2 = np.sqrt(2)
eig = {"Z": ([1, 0], [0, 1]), "X": (np.array([1, 1]) / s2, np.array([1, -1]) / s2),
       "Y": (np.array([1, 1j]) / s2, np.array([1, -1j]) / s2)}
check("D.3: eigenvectors: Z|0>=+|0>, Z|1>=-|1>, X|+->=+-|+->, Y|+-i>=+-|+-i>",
      all(np.allclose(P1[k] @ v, v) and np.allclose(P1[k] @ w, -np.asarray(w)) for k, (v, w) in eig.items()))
ok = True
for n in (1, 2, 3, 4):
    for _ in range(10):
        lab = rlabel(n)
        if set(lab) == {"I"}:
            continue
        ev = np.round(np.linalg.eigvalsh(M(lab)), 9)
        ok &= set(ev) == {-1.0, 1.0} and np.sum(ev == 1) == 2 ** (n - 1)
check("D.3: every non-identity Pauli string has eigenvalues +1 and -1, each 2^(n-1) times (40 random strings)", ok)
a_, b_ = 1 / np.sqrt(3), np.sqrt(2 / 3) * np.exp(1j * np.pi / 4)
psi = np.array([a_, b_])
check("D.3: <Z> = |a|^2 - |b|^2 = -1/3 for Example 5.1's state; P(+1) = (1+<Z>)/2 = 1/3",
      abs(pauli.pauli_expectation(psi, "Z") + 1 / 3) < 1e-12 and abs((1 + pauli.pauli_expectation(psi, "Z")) / 2 - 1 / 3) < 1e-12)
check("D.3: syndrome bit b = (1 - m)/2: m=+1 -> 0, m=-1 -> 1; inverse m = (-1)^b",
      [(1 - m) // 2 for m in (+1, -1)] == [0, 1] and [(-1) ** b for b in (0, 1)] == [1, -1])

# --- D.4 Pauli strings, tensor products --------------------------------------
check("D.4: 'ZZI' is Z (x) Z (x) I and acts as Z on qubits 0 and 1", np.allclose(M("ZZI"), np.kron(np.kron(Z, Z), I2)))
A_, B_, C_, D_ = (rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)) for _ in range(4))
check("D.4: mixed-product rule (A(x)B)(C(x)D) = AC (x) BD (random 2x2 matrices)",
      np.allclose(np.kron(A_, B_) @ np.kron(C_, D_), np.kron(A_ @ C_, B_ @ D_)))
check("D.4: ZZI|011> = -|011> (one Z meets a 1)", np.allclose(M("ZZI") @ sv.basis_state("011"), -sv.basis_state("011")))
check("D.4: weight('XIZY') = 3", pauli.weight("XIZY") == 3)
for (a, b), expect in {("XX", "ZZ"): (-1, "YY"), ("XYZ", "ZZZ"): (1, "YXI"), ("ZZI", "IZZ"): (1, "ZIZ")}.items():
    ph, c = pauli.pauli_multiply(a, b)
    check(f"D.4/E: {a} * {b} = {fmt(expect[0])}{expect[1]} (repo and matrices)",
          (ph, c) == expect and np.allclose(M(a) @ M(b), ph * M(c)), f"repo gives {fmt(ph)}{c}")
check("D.4: -YY is Hermitian; i*YY is not", np.allclose((-M("YY")).conj().T, -M("YY")) and not np.allclose((1j * M("YY")).conj().T, 1j * M("YY")))

# --- D.5 commutation ----------------------------------------------------------
ok = True
for _ in range(300):
    n = int(rng.integers(1, 6))
    a, b = rlabel(n), rlabel(n)
    clashes = sum(x != "I" and y != "I" and x != y for x, y in zip(a, b))
    Am, Bm = M(a), M(b)
    ok &= np.allclose(Am @ Bm, (-1) ** clashes * Bm @ Am) and pauli.paulis_commute(a, b) == (clashes % 2 == 0)
check("D.5: AB = (-1)^clashes BA for 300 random pairs (n = 1..5), and paulis_commute agrees", ok)
cases = {("XX", "ZZ"): True, ("ZZI", "IZZ"): True, ("ZZI", "XII"): False, ("ZZI", "IXI"): False, ("ZZI", "IIX"): True,
         ("ZZI", "ZII"): True}
for (a, b), expect in cases.items():
    check(f"D.5: {a} and {b} {'commute' if expect else 'anticommute'}", pauli.paulis_commute(a, b) == expect
          and np.allclose(M(a) @ M(b), (1 if expect else -1) * M(b) @ M(a)))

# --- D.6 projectors and measuring a Pauli -------------------------------------
ok = True
for _ in range(20):
    n = int(rng.integers(1, 4))
    lab = rlabel(n)
    if set(lab) == {"I"}:
        continue
    P, Id = M(lab), np.eye(2**n)
    Pp, Pm = (Id + P) / 2, (Id - P) / 2
    ok &= (np.allclose(Pp @ Pp, Pp) and np.allclose(Pm @ Pm, Pm) and np.allclose(Pp @ Pm, 0)
           and np.allclose(Pp + Pm, Id) and np.allclose(P @ Pp, Pp) and np.allclose(P @ Pm, -Pm)
           and np.allclose(Pp.conj().T, Pp))
    st = rstate(n)
    ok &= abs(np.linalg.norm(Pp @ st) ** 2 - (1 + pauli.pauli_expectation(st, lab)) / 2) < 1e-12
check("D.6: (I+-P)/2: idempotent, Hermitian, orthogonal, sum to I, P(I+-P)/2 = +-(I+-P)/2; ||Pi_+ psi||^2 = (1+<P>)/2", ok)

al, be = 0.6, 0.8
enc = al * sv.basis_state("000") + be * sv.basis_state("111")
check("D.6: ZZI|000> = |000>, ZZI|111> = |111>, so ZZI enc = enc (+1 eigenstate)", np.allclose(M("ZZI") @ enc, enc))
m, after = pauli.measure_pauli(enc, "ZZI", rng)
check("D.6: measure_pauli(enc, 'ZZI') -> +1, state unchanged (amplitudes 0.6, 0.8 survive)", m == +1 and np.allclose(after, enc))
bad_state = pauli.apply_pauli(enc, "XII")
check("D.6: after X on qubit 0: 0.6|100> + 0.8|011>", np.allclose(bad_state, al * sv.basis_state("100") + be * sv.basis_state("011")))
m1, after1 = pauli.measure_pauli(bad_state, "ZZI", rng)
m2, after2 = pauli.measure_pauli(after1, "IZZ", rng)
check("D.6: measuring ZZI then IZZ on the damaged state gives -1, +1 (syndrome 10) and leaves it unchanged",
      (m1, m2) == (-1, +1) and np.allclose(after2, bad_state))
code3 = codes.three_qubit_code()
syn, _ = code3.measure_syndrome(bad_state, rng)
check("D.6: codes.three_qubit_code().measure_syndrome -> (1, 0) for X on qubit 0", syn == (1, 0))
ok = True
for _ in range(30):
    n = 3
    S_lab, E_lab = rlabel(n), rlabel(n)
    if set(S_lab) == {"I"}:
        continue
    st = rstate(n)
    Pp = (np.eye(8) + M(S_lab)) / 2
    plus_state = Pp @ st
    plus_state /= np.linalg.norm(plus_state)                       # a +1 eigenstate of S
    after_E = M(E_lab) @ plus_state
    expect = 1 if pauli.paulis_commute(S_lab, E_lab) else -1
    ok &= np.allclose(M(S_lab) @ after_E, expect * after_E)
check("D.6: if S psi = psi then S(E psi) = +E psi when E commutes with S, -E psi when it anticommutes (30 random)", ok)
pp = np.kron([1, 1], [1, 1]) / 2                                     # |+>|+>
prob_p, st_p = pauli.project_pauli(pp, "ZZ", +1)
prob_m, st_m = pauli.project_pauli(pp, "ZZ", -1)
check("D.6/Ex 6.3: measuring ZZ on |+>|+>: P(+1) = P(-1) = 1/2; post-states (|00>+|11>)/sqrt2 and (|01>+|10>)/sqrt2",
      abs(prob_p - 0.5) < 1e-12 and abs(prob_m - 0.5) < 1e-12 and np.allclose(st_p, np.array([1, 0, 0, 1]) / s2)
      and np.allclose(st_m, np.array([0, 1, 1, 0]) / s2))
m0 = sv.project(pp, 0, 0)
check("D.6: contrast: measuring qubit 0 of |+>|+> alone leaves a product state |0>|+>",
      np.allclose(m0[1], np.kron([1, 0], [1, 1]) / s2))

# --- D.7 conjugation: H and CNOT ---------------------------------------------
check("D.7: HXH = Z, HZH = X, HYH = -Y", np.allclose(H @ X @ H, Z) and np.allclose(H @ Z @ H, X) and np.allclose(H @ Y @ H, -Y))
check("D.7: error before U = conjugated error after U: U P psi = (U P U^dag) U psi", all(
    np.allclose(H @ P @ v, (H @ P @ H.conj().T) @ (H @ v)) for P in (X, Y, Z) for v in [rstate(1)]))
cnot_rules = {"XI": (1, "XX"), "IX": (1, "IX"), "ZI": (1, "ZI"), "IZ": (1, "ZZ"), "YI": (1, "YX"), "IY": (1, "ZY")}
ok = True
for src_lab, (ph, dst) in cnot_rules.items():
    ok &= np.allclose(CNOT @ M(src_lab) @ CNOT, ph * M(dst))
check("D.7: CNOT rules (control first): XI->XX, IX->IX, ZI->ZI, IZ->ZZ, YI->YX, IY->ZY", ok)
full = {}
for lab in ("".join(t) for t in itertools.product("IXYZ", repeat=2)):
    conj = CNOT @ M(lab) @ CNOT
    for cand in ("".join(t) for t in itertools.product("IXYZ", repeat=2)):
        for ph in (1, -1):
            if np.allclose(conj, ph * M(cand)):
                full[lab] = (ph, cand)
check("D.7: Table 6.2: CNOT maps each of the 16 two-qubit Paulis to +-(a Pauli)", len(full) == 16,
      " ".join(f"{k}->{fmt(v[0])}{v[1]}" for k, v in full.items()))
check("D.7: Table 6.2 signs: exactly two of the 16 pick up a minus sign, XZ -> -YY and YY -> -XZ",
      sorted(k for k, v in full.items() if v[0] == -1) == ["XZ", "YY"] and full["XZ"] == (-1, "YY") and full["YY"] == (-1, "XZ"))
check("D.7: CNOT is its own inverse (CNOT^dag = CNOT)", np.allclose(CNOT @ CNOT, np.eye(4)))
# Encoding circuit of the 3-qubit code: U = CNOT(0->2) CNOT(0->1)
U = sv.operator_on(CNOT, [0, 2], 3) @ sv.operator_on(CNOT, [0, 1], 3)
check("Ex 6.4: X on qubit 0 before the encoding circuit = XXX after it", np.allclose(U @ M("XII") @ U.conj().T, M("XXX")))
check("Ex 6.4: Z on qubit 0 before encoding = ZII after (unchanged)", np.allclose(U @ M("ZII") @ U.conj().T, M("ZII")))
check("Ex 6.4: Z on qubit 2 before encoding = ZIZ after", np.allclose(U @ M("IIZ") @ U.conj().T, M("ZIZ")))
check("Ex 6.4: X on qubit 1 before encoding = IXI after (unchanged)", np.allclose(U @ M("IXI") @ U.conj().T, M("IXI")))
# Ancilla extraction of Z0 Z1: qubits 0,1 data, 2 ancilla. V = CNOT(1->2) CNOT(0->2)
V = sv.operator_on(CNOT, [1, 2], 3) @ sv.operator_on(CNOT, [0, 2], 3)
check("D.7: V^dag Z_a V = Z0 Z1 Z_a for V = CNOT(1->a) CNOT(0->a)", np.allclose(V.conj().T @ M("IIZ") @ V, M("ZZZ")))
ok = True
for _ in range(10):
    data = rstate(2)
    full_state = V @ np.kron(data, [1, 0])
    p_anc1 = sv.probability_of_one(full_state, 2)
    p_zz_minus = pauli.project_pauli(data, "ZZ", -1)[0] if abs(pauli.pauli_expectation(data, "ZZ") - 1) > 1e-12 else 0.0
    ok &= abs(p_anc1 - p_zz_minus) < 1e-12
    p, post = sv.project(full_state, 2, 1)
    expected = np.kron(pauli.project_pauli(data, "ZZ", -1)[1], [0, 1])
    ok &= sv.equal_up_to_global_phase(post, expected)
check("D.7: ancilla reads 1 with probability P(Z0Z1 = -1), and leaves the data in the matching eigenstate (10 random)", ok)

# --- D.8 binary (x|z) form ----------------------------------------------------
x, z = pauli.label_to_xz("XZIY")
check("D.8: label_to_xz('XZIY') = x 1001, z 0101", x.tolist() == [1, 0, 0, 1] and z.tolist() == [0, 1, 0, 1])
x2, z2 = pauli.label_to_xz("ZXYI")
check("D.8: label_to_xz('ZXYI') = x 0110, z 1010", x2.tolist() == [0, 1, 1, 0] and z2.tolist() == [1, 0, 1, 0])
sp = (int(x @ z2) + int(z @ x2)) % 2
check("D.8: symplectic product of XZIY and ZXYI = 0 (commute); 2 clashes", sp == 0 and pauli.paulis_commute("XZIY", "ZXYI"))
ok = True
for _ in range(200):
    n = int(rng.integers(1, 8))
    a, b = rlabel(n), rlabel(n)
    xa, za = pauli.label_to_xz(a)
    xb, zb = pauli.label_to_xz(b)
    ok &= ((int(xa @ zb) + int(za @ xb)) % 2 == 0) == pauli.paulis_commute(a, b)
    ph, c = pauli.pauli_multiply(a, b)
    xc, zc = pauli.label_to_xz(c)
    ok &= np.array_equal(xc, xa ^ xb) and np.array_equal(zc, za ^ zb)
check("D.8: symplectic formula = clash rule, and product's (x|z) = XOR of the factors' (200 random pairs)", ok)
single_ok = all(((pauli.label_to_xz(a)[0][0] * pauli.label_to_xz(b)[1][0] + pauli.label_to_xz(a)[1][0] * pauli.label_to_xz(b)[0][0]) % 2 == 1)
                == (a != "I" and b != "I" and a != b) for a, b in itertools.product("IXYZ", repeat=2))
check("D.8: Table 6.3: x_a z_b + z_a x_b is odd exactly for the 6 clashing single-qubit pairs", single_ok)
check("G: two integer encodings in the repo: noise codes 0,1,2,3 = I,X,Y,Z; xz_to_label index x+2z gives I,X,Z,Y",
      noise.codes_to_label([0, 1, 2, 3]) == "IXYZ" and [pauli.xz_to_label([a], [b]) for a, b in ((0, 0), (1, 0), (0, 1), (1, 1))] == ["I", "X", "Z", "Y"])

# --- D.9 Pauli decomposition of 2x2 matrices ----------------------------------
ok = True
for _ in range(10):
    Mx = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
    m00, m01, m10, m11 = Mx[0, 0], Mx[0, 1], Mx[1, 0], Mx[1, 1]
    rec = (m00 + m11) / 2 * I2 + (m01 + m10) / 2 * X + 1j * (m01 - m10) / 2 * Y + (m00 - m11) / 2 * Z
    ok &= np.allclose(rec, Mx)
    coeffs = [np.trace(P.conj().T @ Mx) / 2 for P in (I2, X, Y, Z)]
    ok &= np.allclose(sum(c * P for c, P in zip(coeffs, (I2, X, Y, Z))), Mx)
check("D.9: M = (m00+m11)/2 I + (m01+m10)/2 X + i(m01-m10)/2 Y + (m00-m11)/2 Z, and c_P = tr(P M)/2 (10 random)", ok)
check("D.9/6.11: H = (X + Z)/sqrt2; S = (1+i)/2 I + (1-i)/2 Z", np.allclose(H, (X + Z) / s2)
      and np.allclose(sv.S, (1 + 1j) / 2 * I2 + (1 - 1j) / 2 * Z))

# --- Worked example 6.2 / exercise 6.12: syndrome table of the 3-qubit code ----
table = {}
for q in range(3):
    for letter in "XYZ":
        lab = "".join(letter if i == q else "I" for i in range(3))
        bits = tuple(0 if pauli.paulis_commute(lab, s) else 1 for s in ("ZZI", "IZZ"))
        table[lab] = bits
        if code3.syndrome_of(lab) != bits:
            table[lab] = None
check("Ex 6.2: 3-qubit-code syndromes by clash counting = codes.syndrome_of for all 9 single-qubit errors",
      None not in table.values(), " ".join(f"{k}:{''.join(map(str, v))}" for k, v in table.items()))
check("Ex 6.2: X and Y on the same qubit give the same syndrome; every Z error gives 00",
      all(table[l.replace("Y", "X")] == table[l] for l in table if "Y" in l) and all(table[l] == (0, 0) for l in table if "Z" in l))
check("Ex 6.2: logical operators XXX and ZII commute with both checks; XXX and ZII anticommute with each other",
      all(pauli.paulis_commute(L, s) for L in ("XXX", "ZII") for s in ("ZZI", "IZZ")) and not pauli.paulis_commute("XXX", "ZII"))

# --- Solutions --------------------------------------------------------------
check("6.5: YZ = iX, ZY = -iX (matrices)", np.allclose(Y @ Z, 1j * X) and np.allclose(Z @ Y, -1j * X))
for (a, b), expect in {("XYZ", "YYY"): (1, "ZIX"), ("ZZI", "IZZ"): (1, "ZIZ"), ("XZIY", "ZXYI"): (1, "YYYY")}.items():
    ph, c = pauli.pauli_multiply(a, b)
    check(f"6.6: {a} * {b} = {fmt(expect[0])}{expect[1]}", (ph, c) == expect and np.allclose(M(a) @ M(b), ph * M(c)),
          f"repo gives {fmt(ph)}{c}")
for (a, b), expect in {("XZIY", "ZXYI"): True, ("XXXX", "ZZII"): True, ("XZZXI", "IXZZX"): True, ("YYY", "XXX"): False,
                       ("XXXX", "ZIII"): False}.items():
    check(f"6.7: {a} vs {b}: {'commute' if expect else 'anticommute'}",
          pauli.paulis_commute(a, b) == expect and np.allclose(M(a) @ M(b), (1 if expect else -1) * M(b) @ M(a)))
pr, stx = pauli.project_pauli(np.array([1, 0]), "X", +1)
check("6.8a: measuring X on |0>: P(+1) = P(-1) = 1/2, post-states |+>, |->",
      abs(pr - 0.5) < 1e-12 and np.allclose(stx, np.array([1, 1]) / s2)
      and np.allclose(pauli.project_pauli(np.array([1, 0]), "X", -1)[1], np.array([1, -1]) / s2))
psi_m = np.array([0, 1, 1, 0]) / s2
check("6.8b: (|01>+|10>)/sqrt2 is a -1 eigenstate of ZZ (outcome -1 with certainty) and +1 of XX",
      abs(pauli.pauli_expectation(psi_m, "ZZ") + 1) < 1e-12 and abs(pauli.pauli_expectation(psi_m, "XX") - 1) < 1e-12)
check("6.9: CNOT: Y_c -> Y_c X_t; X_c Z_t -> -Y_c Y_t  (from the product rule, with signs)",
      np.allclose(CNOT @ M("YI") @ CNOT, M("YX")) and np.allclose(CNOT @ M("XZ") @ CNOT, -M("YY")))
HH = np.kron(H, H)
rev = np.array([[1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0]])  # control = qubit 1, target = qubit 0
check("6.16: (H(x)H) CNOT (H(x)H) = CNOT with control and target swapped", np.allclose(HH @ CNOT @ HH, rev))
V2 = sv.operator_on(CNOT, [2, 3], 4) @ sv.operator_on(CNOT, [1, 3], 4)
check("6.14: CNOT(1->a), CNOT(2->a) on 3 data + ancilla: V^dag Z_a V = Z1 Z2 Z_a", np.allclose(V2.conj().T @ M("IIIZ") @ V2, M("IZZZ")))
check("6.13: syndrome of 'YII' by the binary formula = (1, 0)", code3.syndrome_of("YII") == (1, 0))
w2 = ["".join(t) for t in itertools.product("IXYZ", repeat=3) if sum(ch != "I" for ch in t) == 2]
silent = sorted(l for l in w2 if code3.syndrome_of(l) == (0, 0))
enc_r = rstate(1)
enc_state = code3.encode(enc_r)
check("6.12: 27 weight-2 errors; exactly 3 have syndrome 00 (IZZ, ZIZ, ZZI), and each leaves every code state unchanged",
      len(w2) == 27 and silent == ["IZZ", "ZIZ", "ZZI"] and all(np.allclose(pauli.apply_pauli(enc_state, l), enc_state) for l in silent),
      f"silent = {silent}")
check("6.12: the weight-1 Z errors (syndrome 00) do change the code state (logical Z)",
      all(not sv.equal_up_to_global_phase(pauli.apply_pauli(enc_state, l), enc_state) for l in ("ZII", "IZI", "IIZ")))

print()
print('All checks passed.' if not bad else f'{len(bad)} check(s) FAILED: {bad}')
sys.exit(1 if bad else 0)
