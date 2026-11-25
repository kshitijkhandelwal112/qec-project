"""Checks for Chapter 16 (the rotated surface code: layout, checks, logical operators, distance, syndrome circuit).

Run from the repository root:  python docs/learning_companion/verification/verify_ch16.py
Read-only: imports the repository and Stim; writes nothing. Exits 1 if a check fails. Deterministic (fixed seeds,
sets printed sorted). Written BEFORE the chapter text (decision L11): expected values are hand predictions, derived in
the comments. Coordinates as in src/qec/surface.py: data qubits at odd (x, y), measure qubits at even (x, y), y grows
downwards; layout.data is listed row by row from the top, so data qubit (2c+1, 2r+1) has index r*d + c.
"""

import itertools
import math
import sys

import numpy as np
import stim

from qec import stabilizer, surface

bad = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} | {name}" + (f" | {detail}" if detail else ""))
    if not ok:
        bad.append(name)


def rank2(m):
    """Rank over GF(2) (own implementation, independent of the repository)."""
    m = (np.array(m, dtype=np.uint8) % 2).copy()
    r = 0
    rows, cols = m.shape
    for c in range(cols):
        piv = next((i for i in range(r, rows) if m[i, c]), None)
        if piv is None:
            continue
        m[[r, piv]] = m[[piv, r]]
        for i in range(rows):
            if i != r and m[i, c]:
                m[i] ^= m[r]
        r += 1
        if r == rows:
            break
    return r


def in_rowspace(h, v):
    return rank2(np.vstack([h, v])) == rank2(h)


# ---------------------------------------------------------------- D.2 the d = 3 layout by hand
# Hand rule: check positions (2i, 2j), 0 <= i, j <= d; X-type iff i + j odd; X-type not on the left/right sides
# (i = 0, d); Z-type not on the top/bottom (j = 0, d); support = the corners (2i +- 1, 2j +- 1) that are data qubits.
# For d = 3 that gives (worked out by hand):
HAND_X = {(2, 0): {(1, 1), (3, 1)}, (4, 2): {(3, 1), (5, 1), (3, 3), (5, 3)},
          (2, 4): {(1, 3), (3, 3), (1, 5), (3, 5)}, (4, 6): {(3, 5), (5, 5)}}
HAND_Z = {(2, 2): {(1, 1), (3, 1), (1, 3), (3, 3)}, (6, 2): {(5, 1), (5, 3)},
          (0, 4): {(1, 3), (1, 5)}, (4, 4): {(3, 3), (5, 3), (3, 5), (5, 5)}}
L3 = surface.rotated_layout(3)
check("D.2 d = 3: the eight checks and their supports equal the hand table",
      {k: set(v) for k, v in L3.x_checks.items()} == HAND_X and {k: set(v) for k, v in L3.z_checks.items()} == HAND_Z)
check("D.2 d = 3: data qubits (2c+1, 2r+1) listed row by row from the top",
      list(L3.data) == [(2 * c + 1, 2 * r + 1) for r in range(3) for c in range(3)])

# Stim numbers qubits as x + (2d+1) * (y // 2) (phase7 note); check d = 3, 5, 7
for d in (3, 5, 7):
    coords = surface.qubit_coordinates(surface.memory_circuit(d, 1))
    check(f"D.2 d = {d}: Stim qubit index = x + (2d+1)*(y//2) for all {len(coords)} qubits",
          all(q == x + (2 * d + 1) * (y // 2) for q, (x, y) in coords.items()) and len(coords) == 2 * d * d - 1)

# ---------------------------------------------------------------- D.3 commutation
# Prediction: an X check and a Z check share 0 or 2 data qubits, never 1 (or 3, 4).
# The number of (X, Z) pairs sharing 2 qubits = number of grid edges with a check on both sides:
# interior edges 2d(d-1) - 4(d-1) = 2(d-1)(d-2), plus the 2(d-1) boundary edges that carry a boundary check
# => 2(d-1)(d-2) + 2(d-1) = 2(d-1)^2.  d = 3: 8; d = 5: 32; d = 7: 72.
for d in (3, 5, 7, 9):
    L = surface.rotated_layout(d)
    overlaps = [len(set(a) & set(b)) for a in L.x_checks.values() for b in L.z_checks.values()]
    hx, hz = surface.parity_matrices(L)
    check(f"D.3 d = {d}: every X/Z overlap is 0 or 2; pairs with overlap 2 = 2(d-1)^2 = {2 * (d - 1) ** 2}; "
          "H_X H_Z^T = 0 mod 2",
          set(overlaps) <= {0, 2} and overlaps.count(2) == 2 * (d - 1) ** 2 and not ((hx.astype(int) @ hz.T.astype(int)) % 2).any(),
          f"overlap-2 pairs {overlaps.count(2)}")

# Why each side carries ONE type: a hypothetical Z-type check in a gap of the top side (position (2i, 0), i + 0 even,
# 0 < i < d) shares exactly 1 qubit with a neighbouring top X-type check, so it would anticommute. Mirror for X-type
# checks in the gaps of the left/right sides. Prediction: true for every gap, d = 3, 5, 7.
for d in (3, 5, 7):
    L = surface.rotated_layout(d)
    data = set(L.data)
    ok = True
    gaps = 0
    for j in (0, d):
        for i in range(1, d):
            if (i + j) % 2 == 0:   # a Z-type position on top/bottom (excluded by the rule)
                sup = {(2 * i + dx, 2 * j + dy) for dx in (-1, 1) for dy in (-1, 1)} & data
                gaps += 1
                ok &= any(len(sup & set(s)) % 2 == 1 for s in L.x_checks.values())
    for i in (0, d):
        for j in range(1, d):
            if (i + j) % 2 == 1:   # an X-type position on left/right (excluded)
                sup = {(2 * i + dx, 2 * j + dy) for dx in (-1, 1) for dy in (-1, 1)} & data
                gaps += 1
                ok &= any(len(sup & set(s)) % 2 == 1 for s in L.z_checks.values())
    check(f"D.3 d = {d}: each of the {gaps} excluded side checks would anticommute with an existing check", ok)

# ---------------------------------------------------------------- D.4 counting
# Prediction: d^2 data; (d-1)^2 squares (weight 4) and 2(d-1) side checks (weight 2); d^2 - 1 checks, (d^2-1)/2 of each
# type; X type: (d-1)^2/2 squares + (d-1) side checks. Ranks (d^2-1)/2 each, so k = d^2 - (d^2 - 1) = 1.
for d in (3, 5, 7, 9, 11):
    L = surface.rotated_layout(d)
    hx, hz = surface.parity_matrices(L)
    wx = sorted(len(s) for s in L.x_checks.values())
    wz = sorted(len(s) for s in L.z_checks.values())
    half = (d * d - 1) // 2
    ok = (len(L.data) == d * d and len(wx) == len(wz) == half
          and wx.count(4) == wz.count(4) == (d - 1) ** 2 // 2 and wx.count(2) == wz.count(2) == d - 1
          and rank2(hx) == rank2(hz) == half)
    check(f"D.4 d = {d}: {d * d} data, {half}+{half} checks ({(d - 1) ** 2} squares, {2 * (d - 1)} side checks), "
          f"ranks {half}, k = 1", ok)

# Incidences: each data qubit is in 2 (corner), 3 (side) or 4 (interior) checks; total = sum of weights = 4d(d-1).
for d in (3, 5):
    L = surface.rotated_layout(d)
    hx, hz = surface.parity_matrices(L)
    deg = (hx.sum(axis=0) + hz.sum(axis=0)).reshape(d, d)
    corners = {deg[0, 0], deg[0, -1], deg[-1, 0], deg[-1, -1]}
    check(f"D.4 d = {d}: corner qubits in 2 checks, interior in 4, total incidences 4d(d-1) = {4 * d * (d - 1)}",
          corners == {2} and (deg[1:-1, 1:-1] == 4).all() and deg.sum() == 4 * d * (d - 1))
# d = 3 hand table of degrees: corners 2, side 3, centre 4 -> [[2,3,2],[3,4,3],[2,3,2]]
hx3, hz3 = surface.parity_matrices(L3)
check("D.4 d = 3: degree table [[2,3,2],[3,4,3],[2,3,2]]",
      ((hx3.sum(axis=0) + hz3.sum(axis=0)).reshape(3, 3) == np.array([[2, 3, 2], [3, 4, 3], [2, 3, 2]])).all())
# second route: the repository's StabilizerCode / stabilizer module
code3 = surface.stabilizer_code(3)
m3 = stabilizer.check_matrix(code3.stabilizers)
check("D.4 d = 3 via the repository: 8 independent commuting generators, k = 1, distance 3 (stabilizer.distance)",
      stabilizer.all_commute(m3) and stabilizer.is_independent(m3) and stabilizer.num_logical_qubits(m3) == 1
      and stabilizer.distance(m3) == 3)

# The unrotated planar code (for comparison in D.1): data on the cells (x, y) of a (2d-1) x (2d-1) grid with x + y even;
# Z checks at (odd x, even y), X checks at (even x, odd y), each on its 2-4 grid neighbours.
# Prediction: n = d^2 + (d-1)^2 = 2d^2 - 2d + 1 (13 for d = 3, 41 for d = 5), d(d-1) checks of each type, k = 1; distance 3
# for d = 3 (one-letter brute force, enough for a CSS code).


def planar(d):
    m = 2 * d - 1
    data = [(x, y) for y in range(m) for x in range(m) if (x + y) % 2 == 0]
    col = {q: i for i, q in enumerate(data)}

    def checks(xpar):
        rows = []
        for y in range(m):
            for x in range(m):
                if x % 2 == xpar and y % 2 == 1 - xpar:
                    row = np.zeros(len(data), dtype=np.uint8)
                    for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if q in col:
                            row[col[q]] = 1
                    rows.append(row)
        return np.array(rows)
    return data, checks(0), checks(1)   # (data, X checks at even x / odd y, Z checks at odd x / even y)


def min_logical_weight_one_letter(h_detect, h_same, n, up_to):
    """Smallest weight of a one-letter operator v with h_detect v = 0 that is not in rowspace(h_same)."""
    for w in range(1, up_to + 1):
        for supp in itertools.combinations(range(n), w):
            v = np.zeros(n, dtype=np.uint8)
            v[list(supp)] = 1
            if not ((h_detect.astype(int) @ v) % 2).any() and not in_rowspace(h_same, v):
                return w
    return None


for d in (3, 5):
    data, phx, phz = planar(d)
    n = len(data)
    ok = (n == 2 * d * d - 2 * d + 1 and len(phx) == len(phz) == d * (d - 1)
          and not ((phx.astype(int) @ phz.T.astype(int)) % 2).any() and n - rank2(phx) - rank2(phz) == 1)
    check(f"D.1 unrotated planar code d = {d}: n = {2 * d * d - 2 * d + 1}, {d * (d - 1)}+{d * (d - 1)} commuting checks, k = 1",
          ok, f"n = {n}")
data_p, phx3, phz3 = planar(3)
dz = min_logical_weight_one_letter(phx3, phz3, 13, 4)   # Z-type logical: passes X checks, not a Z stabilizer
dx = min_logical_weight_one_letter(phz3, phx3, 13, 4)
check("D.1 unrotated planar code d = 3: smallest Z-type and X-type logical weights are 3, 3 ([[13,1,3]])",
      (dz, dx) == (3, 3), f"{dz}, {dx}")

# ---------------------------------------------------------------- D.5 logical operators and distance
# Predictions: Zbar = Z on the top row, Xbar = X on the left column (logical_labels); each row passes all X checks,
# each column all Z checks; they anticommute (share qubit (1,1)); every row = Zbar * (Z stabilizers), every column =
# Xbar * (X stabilizers); neither is a stabilizer.
for d in (3, 5, 7, 9, 11):
    L = surface.rotated_layout(d)
    hx, hz = surface.parity_matrices(L)
    lx, lz = surface.logical_labels(L)
    xbar = np.array([c == "X" for c in lx], dtype=np.uint8)
    zbar = np.array([c == "Z" for c in lz], dtype=np.uint8)
    rows = [np.array([1 if k // d == r else 0 for k in range(d * d)], dtype=np.uint8) for r in range(d)]
    cols = [np.array([1 if k % d == c else 0 for k in range(d * d)], dtype=np.uint8) for c in range(d)]
    ok = (np.array_equal(zbar, rows[0]) and np.array_equal(xbar, cols[0]) and int(xbar @ zbar) % 2 == 1
          and all(not ((hx.astype(int) @ r) % 2).any() for r in rows)
          and all(not ((hz.astype(int) @ c) % 2).any() for c in cols)
          and all(in_rowspace(hz, (r + rows[0]) % 2) for r in rows)
          and all(in_rowspace(hx, (c + cols[0]) % 2) for c in cols)
          and not in_rowspace(hz, zbar) and not in_rowspace(hx, xbar))
    check(f"D.5 d = {d}: Zbar = top row, Xbar = left column; every row ~ Zbar, every column ~ Xbar; anticommute; "
          "not stabilizers", ok)

# A Z column is NOT a logical: the top X side check (2,0) meets column x = 1 in one qubit (1,1).
col0 = np.array([1 if k % 3 == 0 else 0 for k in range(9)], dtype=np.uint8)
check("D.5 d = 3: Z on the left column is detected (by X check (2,0) only)",
      [k for k, s in zip(L3.x_checks, (hx3.astype(int) @ col0) % 2) if s] == [(2, 0)])

# Distance by brute force, d = 3, ALL 4^9 Pauli strings (own symplectic code). Prediction: smallest nontrivial logical
# has weight 3.  Z-type weight-3 logicals: one qubit per column (odd overlap with each column ~ Xbar, weight 3) with
# rows (r0, r1, r2) satisfying (r0 = 0) <=> (r1 = 0) [check (2,0)] and (r1 = 2) <=> (r2 = 2) [check (4,6)]; the two
# square checks give the same conditions. Count: r1 = 0: 2; r1 = 1: 4; r1 = 2: 2  =>  8.  By symmetry 8 X-type.
n3 = 9
xs = np.arange(2 ** n3)
bits = ((xs[:, None] >> np.arange(n3)) & 1).astype(np.uint8)            # row v -> bit vector (qubit k = bit k)
synd_x_of_z = (bits.astype(int) @ hx3.T.astype(int)) % 2                # X checks see the z part
synd_z_of_x = (bits.astype(int) @ hz3.T.astype(int)) % 2                # Z checks see the x part
pass_x = ~synd_x_of_z.any(axis=1)                                        # z vectors passing all X checks
pass_z = ~synd_z_of_x.any(axis=1)
stab_z = np.array([in_rowspace(hz3, b) for b in bits])
stab_x = np.array([in_rowspace(hx3, b) for b in bits])
X_idx = np.nonzero(pass_z)[0]
Z_idx = np.nonzero(pass_x)[0]
min_w, count_w3 = 99, 0
for xi in X_idx:
    for zi in Z_idx:
        if stab_x[xi] and stab_z[zi]:
            continue
        w = bin(int(xi) | int(zi)).count("1")
        min_w = min(min_w, w)
        count_w3 += (w == 3)
z_w3 = [zi for zi in Z_idx if not stab_z[zi] and bin(int(zi)).count("1") == 3]
x_w3 = [xi for xi in X_idx if not stab_x[xi] and bin(int(xi)).count("1") == 3]
check("D.5 d = 3 brute force over all 262,144 Pauli strings: smallest nontrivial logical weight 3",
      min_w == 3 and len(Z_idx) == 32 and len(X_idx) == 32,
      f"normalizer: {len(X_idx)} x-parts x {len(Z_idx)} z-parts; weight-3 nontrivial logicals (any letters): {count_w3}")
check("D.5 d = 3: exactly 8 Z-type and 8 X-type weight-3 logicals (hand count)", len(z_w3) == 8 and len(x_w3) == 8)
coords_of = lambda v: sorted(L3.data[k] for k in range(9) if (v >> k) & 1)
print("     the 8 weight-3 Z-type logicals:", sorted(coords_of(int(z)) for z in z_w3))
# Hand list of the 8 (rows chosen per column): (0,0,0) (0,0,1) (1,1,0) (1,1,1) (2,1,0) (2,1,1) (1,2,2) (2,2,2)
hand8 = sorted(sorted((2 * c + 1, 2 * r + 1) for c, r in enumerate(rs)) for rs in
               [(0, 0, 0), (0, 0, 1), (1, 1, 0), (1, 1, 1), (2, 1, 0), (2, 1, 1), (1, 2, 2), (2, 2, 2)])
check("D.5 d = 3: the 8 weight-3 Z-type logicals are the hand list (3 rows + 5 bent paths)",
      sorted(coords_of(int(z)) for z in z_w3) == hand8)
# Every nontrivial Z-type logical (any weight) meets every column an odd number of times (the column argument)
odd_all = all(all(bin(int(z) & int(sum(1 << (r * 3 + c) for r in range(3)))).count("1") % 2 == 1 for c in range(3))
              for z in Z_idx if not stab_z[z])
check("D.5 d = 3: every nontrivial Z-type logical (all 16) meets every column an odd number of times", odd_all)

# d = 5: no one-letter logical of weight <= 4 (both letters), and the top row (weight 5) is one.
L5 = surface.rotated_layout(5)
hx5, hz5 = surface.parity_matrices(L5)
check("D.5 d = 5: smallest Z-type and X-type logical weights are 5 (search of weights 1..5)",
      (min_logical_weight_one_letter(hx5, hz5, 25, 5), min_logical_weight_one_letter(hz5, hx5, 25, 5)) == (5, 5))

# ---------------------------------------------------------------- Example 16.2: a weight-2 error that looks like weight 1
# Hand: X on (1,1) fires Z check (2,2); X on (1,3) fires (2,2) and (0,4) -> together only (0,4).  X on (1,5) fires (0,4)
# alone. Same syndrome; the product is Xbar (the left column).
col = {q: i for i, q in enumerate(L3.data)}


def z_syndrome(qs):
    v = np.zeros(9, dtype=np.uint8)
    v[[col[q] for q in qs]] = 1
    return [k for k, s in zip(L3.z_checks, (hz3.astype(int) @ v) % 2) if s]


check("Ex 16.2: X(1,1)X(1,3) and X(1,5) both give Z-syndrome {(0,4)}; X(3,3) gives {(2,2),(4,4)}",
      z_syndrome([(1, 1), (1, 3)]) == [(0, 4)] and z_syndrome([(1, 5)]) == [(0, 4)]
      and sorted(z_syndrome([(3, 3)])) == [(2, 2), (4, 4)])

# ---------------------------------------------------------------- D.6 the syndrome-extraction circuit
STIM_ORDER = {"X": [(1, 1), (-1, 1), (1, -1), (-1, -1)], "Z": [(1, 1), (1, -1), (-1, 1), (-1, -1)]}


def cx_layers(circuit):
    """The first round's four CX layers as lists of (measure-qubit coordinate, data coordinate, type)."""
    coords = surface.qubit_coordinates(circuit)
    flat = circuit.without_noise().flattened()
    d = int(round(math.sqrt(sum(1 for (x, y) in coords.values() if x % 2 and y % 2))))
    L = surface.rotated_layout(d)
    layers = []
    for ins in flat:
        if ins.name == "MR":
            break
        if ins.name == "CX":
            t = [x.value for x in ins.targets_copy()]
            layer = []
            for a, b in zip(t[0::2], t[1::2]):
                if coords[a] in L.x_checks:
                    layer.append((coords[a], coords[b], "X"))
                else:
                    layer.append((coords[b], coords[a], "Z"))
            layers.append(layer)
    return L, layers


for d in (3, 5, 7):
    L, layers = cx_layers(surface.memory_circuit(d, 1))
    ok = len(layers) == 4
    for k, layer in enumerate(layers):
        offs = {(t, (q[0] - m[0], q[1] - m[1])) for m, q, t in layer}
        ok &= offs <= {("X", STIM_ORDER["X"][k]), ("Z", STIM_ORDER["Z"][k])}
        touched = [q for pair in layer for q in pair[:2]]
        ok &= len(touched) == len(set(touched))          # no qubit in two CNOTs of one layer
    n_cx = sum(len(l) for l in layers)
    ok &= n_cx == 4 * (d - 1) ** 2 + 2 * 2 * (d - 1)      # one CNOT per (check, data qubit) incidence = 4d(d-1)
    check(f"D.6 d = {d}: 4 CX layers, each one offset per type (Stim's order), no qubit used twice per layer, "
          f"{4 * d * (d - 1)} CNOTs per round", ok, f"{n_cx} CNOTs")

# Collision rule (derived): in a layer with offsets oX, oZ, an X check at c and a Z check at c' hit the same data qubit
# iff c' - c = oX - oZ; opposite-type checks differ by (+-2, 0) or (0, +-2), so a layer is collision-free iff oZ = +-oX.
check("D.6 Stim's layers satisfy oZ = +-oX in every layer",
      all(STIM_ORDER["Z"][k] in (STIM_ORDER["X"][k], tuple(-v for v in STIM_ORDER["X"][k])) for k in range(4)))


def consistent(order):
    """Derived condition: for every neighbouring X check (at c) and Z check (at c + delta), the X check acts before the Z
    check on both shared qubits, or after on both."""
    for delta in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        shared = [o for o in order["X"] if (o[0] - delta[0], o[1] - delta[1]) in order["Z"]]
        if len(shared) != 2:
            return None
        first = [order["X"].index(o) < order["Z"].index((o[0] - delta[0], o[1] - delta[1])) for o in shared]
        if first[0] != first[1]:
            return False
    return True


# The identity behind the rule (qubits a = X-type measure qubit, q = shared data qubit, b = Z-type measure qubit):
# doing CNOT(a->q) then CNOT(q->b) equals doing CNOT(a->b), then CNOT(q->b), then CNOT(a->q). So swapping the order on
# one shared qubit costs one extra CNOT(a->b); CNOT(a->b) commutes with all CNOTs a->q and q->b, so two swaps cancel.
T = lambda text: stim.Circuit(text).to_tableau()
check("D.6 identity: [CX a q; CX q b] = [CX a b; CX q b; CX a q] (a=0, q=1, b=2), and CX a b commutes with CX a q, CX q b",
      T("CX 0 1\nCX 1 2") == T("CX 0 2\nCX 1 2\nCX 0 1") and T("CX 0 2\nCX 0 1") == T("CX 0 1\nCX 0 2")
      and T("CX 0 2\nCX 1 2") == T("CX 1 2\nCX 0 2") and T("CX 0 1\nCX 1 2") != T("CX 1 2\nCX 0 1"))

INCONSISTENT = {"X": STIM_ORDER["X"], "Z": [(-1, -1), (1, -1), (-1, 1), (1, 1)]}   # oZ = -oX in every layer
VARIANTS = {"Stim": STIM_ORDER, "bad X (A10)": {"X": STIM_ORDER["Z"], "Z": STIM_ORDER["Z"]},
            "bad Z (A10)": {"X": STIM_ORDER["X"], "Z": STIM_ORDER["X"]}, "inconsistent": INCONSISTENT}
# Predictions: Stim, bad X, bad Z consistent (A10 found them valid); "inconsistent": X first on the lower-right shared
# qubit of a Z check to its right (step 1 vs 3) but Z first on the upper-right one (step 3 vs 1) -> inconsistent.
check("D.6 consistency rule: Stim's order and both A10 variants consistent; the reversed Z order is not",
      [consistent(VARIANTS[k]) for k in VARIANTS] == [True, True, True, False])


def reorder(circuit, order):
    """Noiseless flattened circuit with each round's four CX layers rebuilt in `order` (TICKs inside rounds dropped)."""
    flat = circuit.without_noise().flattened()
    coords = surface.qubit_coordinates(circuit)
    d = int(round(math.sqrt(sum(1 for (x, y) in coords.values() if x % 2 and y % 2))))
    L = surface.rotated_layout(d)
    out, buf, n = stim.Circuit(), [], 0
    for ins in flat:
        if ins.name == "CX":
            t = [x.value for x in ins.targets_copy()]
            buf += list(zip(t[0::2], t[1::2]))
            n += 1
            if n == 4:
                layers = [[] for _ in range(4)]
                for a, b in buf:
                    m, q, kind = (a, b, "X") if coords[a] in L.x_checks else (b, a, "Z")
                    layers[order[kind].index((coords[q][0] - coords[m][0], coords[q][1] - coords[m][1]))].append((a, b))
                for k, layer in enumerate(layers):
                    out.append("CX", [x for pair in layer for x in pair])
                    if k < 3:
                        out.append("TICK")   # the original TICK after the 4th layer is kept below
                buf, n = [], 0
            continue
        if ins.name == "TICK" and n > 0:     # TICKs between the four layers are re-inserted above
            continue
        out.append(ins)
    return out


base = surface.memory_circuit(3, 3)
# (Without the TICKs between layers, stim.Circuit.append merges consecutive CX lines into one; a first version of this
# check compared texts without TICKs and failed for that reason only.)
check("D.6 rebuilding d = 3 with Stim's order reproduces Stim's noiseless circuit exactly",
      reorder(base, STIM_ORDER) == base.without_noise().flattened())
bad_c = reorder(base, INCONSISTENT)
try:
    bad_c.detector_error_model()
    raised = False
except ValueError as e:
    raised = "non-deterministic" in str(e)
det_b = bad_c.compile_detector_sampler(seed=16).sample(4000)
rates = det_b.mean(axis=0)
check("D.6 inconsistent order: Stim reports non-deterministic detectors; all 24 fire at rate ~1/2 without noise",
      raised and det_b.shape[1] == 24 and (abs(rates - 0.5) < 0.04).all(), f"rates {rates.min():.3f}..{rates.max():.3f}")

# Why it measures the check: the measured qubit's final Z, propagated BACKWARDS through the round, is Z(ancilla) times
# Z on the support (Z-type) or Z(ancilla) times X on the support (X-type). Check with PauliString.after on the inverse.
# (Hand prediction corrected after the first run: I had written X on the ancilla for X-type checks. Backwards: Z_a
# -> H -> X_a -> CNOTs (a control) -> X_a X_supp -> H -> Z_a X_supp. Both H gates act on the ancilla.)
c1 = surface.memory_circuit(3, 1).without_noise().flattened()
names = [i.name for i in c1]
round_ops = stim.Circuit()
for ins in c1[names.index("H"):names.index("MR")]:
    round_ops.append(ins)
idx = {xy: q for q, xy in surface.qubit_coordinates(c1).items()}
ok = True
for letter, checks in (("X", L3.x_checks), ("Z", L3.z_checks)):
    for m, sup in checks.items():
        ps = stim.PauliString(26)
        ps[idx[m]] = "Z"
        back = ps.after(round_ops.inverse())       # = U^dagger Z U for the round's unitary U
        want = stim.PauliString(26)
        want[idx[m]] = "Z"
        for q in sup:
            want[idx[q]] = letter
        ok &= back == want
check("D.6 d = 3: Z on each measure qubit at the end of the round = Z(ancilla) x (check) at its start", ok)

# Hook errors. Predictions: an X fault on an X-type measure qubit after CX layer k spreads to the data qubits of layers
# k+1..4 (ancilla is the control). After layer 2: offsets (1,-1), (-1,-1) = upper right + upper left, a horizontal pair
# (same row). A Z fault on a Z-type measure qubit after layer 2 spreads (backwards through CX, target -> control) to
# (-1,1), (-1,-1) = lower left + upper left, a vertical pair (same column). After layer 1: three data qubits (= the check
# times one qubit, equivalent to weight 1 up to the stabilizer); after layer 3: one.
for d in (3, 5):
    c = surface.memory_circuit(d, 1).without_noise().flattened()
    names = [i.name for i in c]
    cx_pos = [i for i, n in enumerate(names) if n == "CX"][:4]
    coords = surface.qubit_coordinates(c)
    idx = {xy: q for q, xy in coords.items()}
    L = surface.rotated_layout(d)
    data = set(L.data)
    ok, shapes = True, set()
    for letter, checks in (("X", L.x_checks), ("Z", L.z_checks)):
        for m, sup in checks.items():
            if len(sup) != 4:
                continue
            for k in range(1, 4):
                rest = stim.Circuit()
                for i in cx_pos[k:]:
                    rest.append(c[i])
                ps = stim.PauliString(c.num_qubits)
                ps[idx[m]] = letter
                out = ps.after(rest)
                hit = sorted(coords[q] for q in range(c.num_qubits) if out[q] and coords.get(q) in data
                             and coords[q] in sup)
                want = sorted((m[0] + o[0], m[1] + o[1]) for o in STIM_ORDER[letter][k:])
                ok &= hit == want
                if k == 2:
                    shapes.add((letter, "row" if hit[0][1] == hit[1][1] else "column"))
    check(f"D.6 d = {d}: hook errors on weight-4 checks: after layer k the fault spreads to the data qubits of layers k+1..4; "
          "after layer 2: X type -> pair in a row, Z type -> pair in a column", ok and shapes == {("X", "row"), ("Z", "column")},
          str(sorted(shapes)))

# The first round prepares the code state: from |0..0>, after one noiseless round, every Z check is +1, every X check
# equals (-1)^(its result), logical Z = +1. The 4 X results (d = 3) are uniform over the 16 patterns (each X check
# anticommutes with some Z on the initial state's stabilizer; DERIVED in the chapter).
c = surface.memory_circuit(3, 1).flattened()
names = [i.name for i in c]
upto = c[:names.index("MR") + 1]
mq = [t.value for t in c[names.index("MR")].targets_copy()]
idx = {xy: q for q, xy in surface.qubit_coordinates(c).items()}
ok = True
for seed in range(12):
    sim = stim.TableauSimulator(seed=seed)
    sim.do(upto)
    rec = dict(zip(mq, sim.current_measurement_record()))
    for letter, checks in (("X", L3.x_checks), ("Z", L3.z_checks)):
        for m, sup in checks.items():
            ps = stim.PauliString(26)
            for q in sup:
                ps[idx[q]] = letter
            ok &= sim.peek_observable_expectation(ps) == (-1 if rec[idx[m]] else 1)
            if letter == "Z":
                ok &= rec[idx[m]] == 0
    zl = stim.PauliString(26)
    for q in ((1, 1), (3, 1), (5, 1)):
        zl[idx[q]] = "Z"
    ok &= sim.peek_observable_expectation(zl) == 1
check("D.6 after one noiseless round (12 seeds): Z checks +1, X checks = (-1)^result, logical Z = +1", ok)
samp = stim.Circuit()
for ins in upto:
    samp.append(ins)
meas = samp.compile_sampler(seed=1616).sample(16000)
xcols = [mq.index(idx[m]) for m in L3.x_checks]
pattern = meas[:, xcols].astype(int) @ (1 << np.arange(4))
counts = np.bincount(pattern, minlength=16)
check("D.6 d = 3 first-round X results: all 16 patterns, each within 5 sigma of 1000 (16,000 shots)",
      (abs(counts - 1000) < 5 * math.sqrt(1000 * 15 / 16)).all(), f"counts {counts.min()}..{counts.max()}")

# ---------------------------------------------------------------- D.7 Phase 7 checks re-run (cheap ones)
for d in (3, 5):
    for basis in ("z", "x"):
        x_c, z_c = surface.checks_from_circuit(surface.memory_circuit(d, 1, basis))
        L = surface.rotated_layout(d)
        same = ({k: set(v) for k, v in x_c.items()} == {k: set(v) for k, v in L.x_checks.items()}
                and {k: set(v) for k, v in z_c.items()} == {k: set(v) for k, v in L.z_checks.items()})
        check(f"D.7 d = {d}, basis {basis}: checks read from Stim's CNOTs = our layout", same)
for d in (3, 5):
    for basis in ("z", "x"):
        n = len(surface.memory_circuit(d, d, basis, p=0.001).shortest_graphlike_error())
        check(f"D.7 d = {d}, basis {basis}, {d} rounds: Stim's shortest graph-like logical error has {d} faults", n == d)
obs_d3 = surface.memory_circuit(3, 1).without_noise()
last = obs_d3[len(obs_d3) - 1]
print("     observable line:", last)
check("D.7 memory_z observable = the final measurements of the top row (1,1), (3,1), (5,1)",
      last.name == "OBSERVABLE_INCLUDE" and sorted(t.value for t in last.targets_copy()) == [-9, -8, -7])

# ---------------------------------------------------------------- exercises
# Ex 16.4: d = 5 numbers: 25 data, 24 measure, 49 qubits; X: 8 squares + 4 sides; incidences 80; CNOTs per round 80.
L = surface.rotated_layout(5)
check("Ex 16.4 d = 5: 12 X checks = 8 squares + 4 side checks; 80 CNOTs per round; 49 qubits",
      len(L.x_checks) == 12 and sum(len(s) == 4 for s in L.x_checks.values()) == 8 and
      sum(len(s) for s in L.x_checks.values()) + sum(len(s) for s in L.z_checks.values()) == 80
      and surface.expected_counts(5, 1)["qubits"] == 49)
# Ex 16.6: weight-5 Z-type logicals of d = 5 (computed, no hand prediction; the solution derives the d = 3 count only)
cnt5 = 0
for supp in itertools.combinations(range(25), 5):
    v = np.zeros(25, dtype=np.uint8)
    v[list(supp)] = 1
    if not ((hx5.astype(int) @ v) % 2).any() and not in_rowspace(hz5, v):
        cnt5 += 1
print(f"     Ex 16.6 (computed): d = 5 has {cnt5} weight-5 Z-type logical operators")
check("Ex 16.6 d = 5: more than the 5 rows (bent paths exist)", cnt5 > 5, str(cnt5))
# Ex 16.8: the qubit-count ratio rotated / unrotated -> 1/2 for large d: d^2 / (2d^2 - 2d + 1)
check("Ex 16.8 d = 3, 5, 25: d^2 / (2d^2-2d+1) = 9/13, 25/41, 625/1201", [d * d / (2 * d * d - 2 * d + 1) for d in (3, 5, 25)]
      == [9 / 13, 25 / 41, 625 / 1201])
# Ex 16.9: Y error on the centre (3,3) of d = 3: Z checks (2,2), (4,4) and X checks (4,2), (2,4)
v = np.zeros(9, dtype=np.uint8)
v[col[(3, 3)]] = 1
check("Ex 16.9 d = 3: Y on (3,3) fires Z checks (2,2), (4,4) and X checks (4,2), (2,4)",
      sorted(z_syndrome([(3, 3)])) == [(2, 2), (4, 4)] and
      sorted(k for k, s in zip(L3.x_checks, (hx3.astype(int) @ v) % 2) if s) == [(2, 4), (4, 2)])

# Ex 16.5: the Z-type checks of band j (between rows j-1 and j) multiply to Z on rows j-1 and j (d = 3, 5, 7)
ok = True
for d in (3, 5, 7):
    L = surface.rotated_layout(d)
    for j in range(1, d):
        prod = set()
        for (x, y), sup in L.z_checks.items():
            if y == 2 * j:
                prod ^= set(sup)
        ok &= prod == {q for q in L.data if q[1] in (2 * j - 1, 2 * j + 1)}
check("Ex 16.5 d = 3, 5, 7: the Z checks of each band multiply to Z on the two rows of the band", ok)
# Ex 16.6(b): d = 5, top row x Z(10,2) = Z on (1,1),(3,1),(5,1),(7,1),(9,3), a weight-5 logical that is not a row
v = np.zeros(25, dtype=np.uint8)
col5 = {q: i for i, q in enumerate(L5.data)}
v[[col5[q] for q in [(1, 1), (3, 1), (5, 1), (7, 1), (9, 3)]]] = 1
check("Ex 16.6(b) d = 5: Z(10,2) is on (9,1), (9,3); top row x Z(10,2) passes all X checks and is not a stabilizer",
      set(L5.z_checks[(10, 2)]) == {(9, 1), (9, 3)} and not ((hx5.astype(int) @ v) % 2).any() and not in_rowspace(hz5, v))
# Ex 16.11: order of surface.stabilizer_code(3)'s stabilizers: the X rows of parity_matrices first, then the Z rows
want = ["".join("X" if b else "I" for b in row) for row in hx3] + ["".join("Z" if b else "I" for b in row) for row in hz3]
check("Ex 16.11 stabilizer_code(3).stabilizers = X rows of parity_matrices, then Z rows (as labels)",
      [str(sx).lstrip("+") for sx in code3.stabilizers] == want, str(list(code3.stabilizers)[:2]))

print()
if bad:
    print(f"{len(bad)} check(s) FAILED:", bad)
    sys.exit(1)
print("All checks passed.")
