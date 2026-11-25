# Chapter 12. Paulis as Bits: Check Matrices and the Symplectic Product

*Volume II, Chapter 12. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 5–7 hours.
Target levels: L2 (derive the symplectic commutation rule; compute rank, null space and logical operators by hand for
small codes), L3 (read and explain `src/qec/stabilizer.py` line by line). This chapter is where Chapter 3's GF(2)
linear algebra pays off.*

*Section numbering.* The syllabus outline numbers this chapter's topics 12.1–12.7; here they are D.1–D.7 in the same
order.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Translate** any Pauli string into its $2n$-bit row $(x\vert z)$ and back, and explain what is lost (the phase).
2. **Show** that multiplying Pauli strings is XOR of their rows, up to a phase.
3. **Derive** the symplectic product $\langle a,b\rangle = x_a\cdot z_b + z_a\cdot x_b \pmod 2$ from $ZX = -XZ$, and explain why
   the plain dot product is the wrong rule.
4. **Build** the check matrix $H$ of a code, test commutation with $H\Lambda H^{T} = 0$, and compute syndromes as
   $s = H\Lambda e^{T}$.
5. **Decide** independence and compute $k$ from the GF(2) rank, and test whether a string is in the stabilizer group.
6. **Find** all strings that commute with every check as a null space, prove $|N(\mathcal S)| = 2^{2n-r}$, and run the
   repository's pairing algorithm (`stabilizer.logical_operators`) by hand on a small code.
7. **Explain** how `stabilizer.distance` computes the distance, and estimate why the method is hopeless beyond small
   codes.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| XOR, GF(2) vectors, dot product mod 2 | Chapter 3 §D.1–D.3 | D.1–D.3 |
| Matrix–vector products mod 2 | Chapter 3 §D.4 | D.4 |
| Row reduction, rank | Chapter 3 §D.6 | D.5 |
| Null space, counting $2^{n-r}$ solutions | Chapter 3 §D.7 | D.6 |
| ⭑ Vector spaces over GF(2), dimension | Chapter 3 §D.8 | D.5–D.6 |
| Classical syndromes $s = He$ | Chapter 4 §D.3 | D.4 |
| Binary form preview, Table 6.3, formula (6.14) | Chapter 6 §D.8 | D.1–D.4 |
| Stabilizer group, $k = n - m$, normalizer, $4^k$ classes, distance | Chapter 11 §D.3–D.8 | throughout |

If Chapter 3 §D.6–D.7 (rref, null space) feels rusty, redo Exercises 3.5–3.8 first: this chapter uses those two
procedures on every page.

## C. Motivation and intuition

Chapter 11 answered every question about a code by reasoning with letters: count clashes, multiply strings, check
whether a product of checks gives a string. That works for five-qubit examples by hand. For a computer, and for
codes with 49 or 121 qubits, we want something mechanical.

The trick has two halves.

1. **A Pauli string, ignoring its phase, is just two bit vectors.** Does it flip bits on qubit $j$ ($x_j$)? Does it
   flip phases on qubit $j$ ($z_j$)? `XZIY` is $x = 1001$, $z = 0101$ (Chapter 6 §D.8).
2. **Every question becomes linear algebra mod 2.** Products are XOR; commutation is one particular bilinear form;
   "is this generator redundant?" is "are these rows linearly dependent?"; "which strings commute with all checks?"
   is "solve a homogeneous linear system".

This is the same move as in classical coding (Chapter 4), where a code is the null space of its parity-check matrix.
The quantum version has one new ingredient, the **symplectic product**, whose crossed form $x\cdot z + z\cdot x$ is the
algebraic fingerprint of $ZX = -XZ$. Once you have it, the repository's whole `stabilizer` module (170 lines) is a
sequence of rank and null-space computations, and you can read it line by line.

## D. Formal theory

### D.1 From Pauli strings to bit vectors

**Definition (binary form).** For a Pauli string $P = P_0P_1\cdots P_{n-1}$ define $x, z\in\mathbb F_2^n$ by

$$
(x_j, z_j) = \begin{cases} (0,0) & P_j = I\\ (1,0) & P_j = X\\ (0,1) & P_j = Z\\ (1,1) & P_j = Y\end{cases}
\qquad\text{and write}\qquad P \leftrightarrow (x\vert z)\in\mathbb F_2^{2n}. \tag{12.1}
$$

The row has the $x$ part first, then the $z$ part. Example: `XZIY` $\leftrightarrow (1001\vert0101)$; the three-qubit code's
checks are `ZZI` $\leftrightarrow (000\vert110)$ and `IZZ` $\leftrightarrow (000\vert011)$. (Verified with
`pauli.label_to_xz` and `stabilizer.check_matrix`.)

**Why $Y \leftrightarrow (1,1)$.** Up to a phase, $Y$ is "a bit flip and a phase flip": $XZ = -iY$. So, up to phase, every
single-qubit Pauli is $X^{x}Z^{z}$ with $x, z\in\{0,1\}$:
$X^0Z^0 = I$, $X^1Z^0 = X$, $X^0Z^1 = Z$, $X^1Z^1 = XZ = -iY$. Formula (12.1) just records the exponents.

**The map is a bijection between strings and bit vectors.** There are $4^n$ strings and $2^{2n} = 4^n$ vectors, and
different strings give different vectors (each letter has its own pair of bits). So nothing is lost *except the
phase*: $X$, $-X$, $iX$, $-iX$ all map to $(1\vert0)$. `pauli.xz_to_label` goes back, using the lookup
`"IXZY"[x + 2*z]` per qubit. You cannot even write a sign: `stabilizer.check_matrix(["-ZZ"])` raises a `ValueError`
(verified).

**When the phase matters.** For syndromes, independence, logical classes and distance, never (Chapter 11 §D.2). For the
*signs of the checks*, which decide which of the $2^m$ rooms is the code space (Chapter 11 §D.10), yes. The binary
picture therefore describes all rooms at once; Chapter 14's tableau and Stim keep an extra sign bit per row.

### D.2 Products become XOR

**Claim (DERIVED).** *If $A\leftrightarrow(x_A\vert z_A)$ and $B\leftrightarrow(x_B\vert z_B)$, then $AB \leftrightarrow (x_A\oplus x_B \mid z_A\oplus z_B)$
up to a phase.*

*Proof.* Qubit by qubit, up to phase $A_j = X^{x_{A,j}}Z^{z_{A,j}}$ and $B_j = X^{x_{B,j}}Z^{z_{B,j}}$. Then

$$
A_jB_j = X^{x_A}Z^{z_A}X^{x_B}Z^{z_B} = \pm\, X^{x_A}X^{x_B}Z^{z_A}Z^{z_B} = \pm\, X^{x_A+x_B}Z^{z_A+z_B},
$$

where moving $Z^{z_A}$ past $X^{x_B}$ costs at most a sign ($ZX = -XZ$). Since $X^2 = Z^2 = I$, only the exponents mod 2
matter. ∎

Examples: $X\cdot Z$: $(1\vert0)\oplus(0\vert1) = (1\vert1) = Y$, and indeed $XZ = -iY$. `YYI`$\cdot$`IXZ`:
$(110\vert110)\oplus(010\vert001) = (100\vert111)$ = `YZZ`, while `pauli.pauli_multiply` gives $(-i,$ `YZZ`$)$: same string,
phase lost. (XOR rule checked against `pauli_multiply` for all 256 pairs of two-qubit strings.)

**Consequence.** A product of generators $g_1^{a_1}\cdots g_m^{a_m}$ corresponds to the GF(2) combination
$a_1h_1 + \cdots + a_mh_m$ of their rows $h_i$. *The stabilizer group, ignoring signs, is the row space of the check
matrix.* This one sentence is behind D.5.

### D.3 The symplectic product decides commutation

**Theorem 12.1 (DERIVED; ESTABLISHED).** *Two Pauli strings $A\leftrightarrow(x_A\vert z_A)$ and $B\leftrightarrow(x_B\vert z_B)$
satisfy $AB = (-1)^{\langle A,B\rangle}BA$, where*

$$
\langle A, B\rangle = x_A\cdot z_B + z_A\cdot x_B \pmod 2 = \sum_{j}\big(x_{A,j}z_{B,j} + z_{A,j}x_{B,j}\big) \bmod 2. \tag{12.2}
$$

*So they commute iff $\langle A,B\rangle = 0$.*

*Proof.* One qubit first. Write $a = X^{x_a}Z^{z_a}$, $b = X^{x_b}Z^{z_b}$ (phases are numbers and do not affect
commutation). Moving each $Z$ past each $X$ costs a factor $-1$:

$$
ab = X^{x_a}Z^{z_a}X^{x_b}Z^{z_b} = (-1)^{z_ax_b}\,X^{x_a+x_b}Z^{z_a+z_b},\qquad
ba = (-1)^{z_bx_a}\,X^{x_a+x_b}Z^{z_a+z_b}.
$$

Dividing, $ab = (-1)^{z_ax_b + x_az_b}\,ba$. (All 16 single-qubit cases checked with matrices.) For strings, $AB$ and $BA$
factor qubit by qubit, so the signs multiply and the exponents add: $AB = (-1)^{\sum_j(\cdots)}BA$. ∎

This is a second proof of the clash rule (Theorem 6.2): at one qubit, $x_az_b + z_ax_b = 1$ exactly for the six clashing
pairs (Table 6.3). (Checked against `paulis_commute` for all 256 two-qubit pairs, and against matrices for 500 random
7-qubit pairs.)

**Why the cross?** Because the sign comes from *a $Z$ of one meeting an $X$ of the other*. Two $X$'s never produce a
sign. The plain dot product $x_A\cdot x_B + z_A\cdot z_B$ is wrong: for $A = B = X$ it gives 1, yet $X$ commutes with
itself (verified). This is the most common bug in hand calculations and in code; the repository's study note lists it
first among the pitfalls.

**Matrix form.** Define the $2n\times2n$ matrix $\Lambda = \begin{pmatrix}0 & I_n\\ I_n & 0\end{pmatrix}$. Then
$\langle a,b\rangle = a\,\Lambda\,b^{T}$ for rows $a, b$: multiplying by $\Lambda$ swaps the halves of $b$, turning
$(x_b\vert z_b)$ into $(z_b\vert x_b)$, and the ordinary dot product with $(x_a\vert z_a)$ is then $x_a\cdot z_b + z_a\cdot x_b$. The
repository implements exactly this, with a function that swaps the halves:

```python
def _swap_halves(matrix):                       # src/qec/stabilizer.py
    """[ x | z ] -> [ z | x ]."""
    n = matrix.shape[1] // 2
    return np.concatenate([matrix[:, n:], matrix[:, :n]], axis=1)

def commutation_matrix(a, b=None):
    a = gf2.as_gf2(a)
    b = a if b is None else gf2.as_gf2(b)
    return gf2.matmul(a, _swap_halves(b).T)     # entry (i, j) = <row i of a, row j of b>
```

(Checked against $a\Lambda b^{T}$ computed directly, on 50 random pairs of matrices.)

**Properties, and the name.** The form (12.2) is

- *bilinear*: $\langle a, b\oplus c\rangle = \langle a,b\rangle + \langle a,c\rangle$ (it is a matrix product);
- *symmetric*: $\langle a,b\rangle = \langle b,a\rangle$ (swap the two terms);
- *alternating*: $\langle a,a\rangle = 2\,x_a\cdot z_a = 0$: every Pauli commutes with itself.

A bilinear form with $\langle a,a\rangle = 0$ for every $a$ is called **symplectic** (over GF(2), symmetric and antisymmetric are the
same thing, since $-1 = 1$). That is the whole origin of the word; nothing from physics' "symplectic geometry" is
needed here. (All three properties checked.)

### D.4 The check matrix, the commutation test, and syndromes

**Definition (check matrix).** For generators $g_1,\dots,g_m$ on $n$ qubits, the **check matrix** is the $m\times2n$
binary matrix whose row $i$ is the binary form of $g_i$:

$$
H = \big(\,H_X \;\big|\; H_Z\,\big),\qquad H_X, H_Z\in\mathbb F_2^{m\times n}. \tag{12.3}
$$

For the three-qubit code, $H = \left(\begin{smallmatrix}0&0&0\\0&0&0\end{smallmatrix}\,\middle|\,
\begin{smallmatrix}1&1&0\\0&1&1\end{smallmatrix}\right)$: $H_X = 0$ and $H_Z$ is the repetition code's parity-check matrix.

**Commutation test.** All generators commute iff every entry of $H\Lambda H^{T}$ is 0:

$$
H\Lambda H^{T} = H_XH_Z^{T} + H_ZH_X^{T} = 0 \pmod 2. \tag{12.4}
$$

(Expand $H\Lambda H^{T}$ in blocks: $\Lambda H^{T}$ is $H^{T}$ with its two blocks of rows swapped.) It is enough to test the
generators: if they commute pairwise, so do all their products. `stabilizer.all_commute(H)` returns
`not commutation_matrix(H).any()`. For the codes in this project (12.4) holds (verified for all five codes).

**Syndromes.** By Theorem 12.1 the syndrome bit $s_i$ of an error $e = (x_e\vert z_e)$ is $\langle g_i, e\rangle$. Stacking the
rows:

$$
s = H\Lambda e^{T} = H_X z_e + H_Z x_e \pmod 2. \tag{12.5}
$$

This is Chapter 6's (6.14). Read it as: **$Z$-type parts of the checks ($H_Z$) see the bit-flip part $x_e$ of the error;
$X$-type parts ($H_X$) see the phase-flip part $z_e$.** For the three-qubit code $H_X = 0$, so $z_e$ is invisible: the
code is blind to phase flips, as Chapter 8 found by letters. (Formula (12.5) checked against
`StabilizerCode.syndrome_of` for all $4^7 = 16{,}384$ errors on the Steane code.)

In the repository the shots are rows, so (12.5) appears transposed:

```python
def _syndrome_bits(self, codes):          # src/qec/codes.py, StabilizerCode
    x = noise.has_x(codes).astype(np.int64)      # one row per shot: the x part of each error
    z = noise.has_z(codes).astype(np.int64)
    return (x @ self._stab_z.T + z @ self._stab_x.T) % 2     # (H_Z x + H_X z)^T, one row per shot
```

### D.5 Independence is rank; $k = n - \operatorname{rank}$; membership

**Independence.** By D.2, "$g_j$ is a product of the other generators (up to phase)" is the same as "row $h_j$ is a sum of
other rows". So **the generators are independent iff the rows of $H$ are linearly independent over GF(2), iff
$\operatorname{rank}H = m$**. More generally, the number of independent generators among the rows is
$r = \operatorname{rank}H$, and Chapter 11's counting gives

$$
k = n - \operatorname{rank}H. \tag{12.6}
$$

The repository's `num_logical_qubits` is literally `matrix.shape[1] // 2 - gf2.rank(matrix)`. Ranks of the project's
codes: 2, 8, 6, 2, 4 for three-qubit, Shor, Steane, $[[4,2,2]]$, five-qubit, each equal to the number of generators
(verified). Adding the redundant check `ZIZ` to the three-qubit list leaves the rank at 2: `is_independent` becomes
`False`, $k$ stays 1.

**A subtlety the rank cannot see.** Suppose the rows are dependent, so some product of generators has binary form 0:
it is $\pm I$ (the phase is $\pm1$, not $\pm i$, because a product of commuting Hermitian Paulis is Hermitian;
verified on random pairs). If it is $+I$, a generator is redundant and harmless. If it is $-I$, the group contains $-I$
and the code space is empty (Chapter 11 §D.3). The check matrix cannot tell these apart: `ZZ` and $-$`ZZ` have the same
row, rank 1, yet together they fix no state (verified). The repository never meets this case, because every check it
uses has sign $+$ and its codes come with known code spaces; the tests confirm the code spaces numerically. Keep it in
mind when you build codes yourself.

**Membership.** A string $P$ (ignoring phase) is in the group iff its row is in the row space of $H$, iff appending it
does not increase the rank:

$$
P\in\mathcal S \iff \operatorname{rank}\begin{pmatrix}H\\ p\end{pmatrix} = \operatorname{rank}H. \tag{12.7}
$$

(If $p$ is a combination of the rows, the extra row reduces to zero during row reduction; if not, it adds a pivot.) This is
`stabilizer.in_group`. Examples for the three-qubit code: `ZIZ` yes, `ZII` no, `XXX` no (verified). Like everything in the
binary picture, it ignores the phase: it answers "is $\pm P$ in the group?".

### D.6 Logical operators as a null space problem

**The normalizer is a null space.** A string $\ell = (x\vert z)$ commutes with every generator iff
$\langle h_i, \ell\rangle = 0$ for every row, i.e.

$$
H\Lambda\,\ell^{T} = 0 \iff \ell \in \operatorname{null}(H\Lambda),\qquad H\Lambda = (H_Z\mid H_X). \tag{12.8}
$$

So $N(\mathcal S)$ (ignoring phases) is the null space of the matrix $H\Lambda$, which is $H$ with its halves swapped.
`stabilizer.normalizer` is one line: `gf2.nullspace(_swap_halves(matrix))`.

**Its size (this proves Chapter 11's (11.9)).** Swapping columns does not change the rank, so
$\operatorname{rank}(H\Lambda) = \operatorname{rank}H = r$. A homogeneous system with rank $r$ in $2n$ unknowns has a null space of
dimension $2n - r$ (Chapter 3 §D.7), hence

$$
|N(\mathcal S)| = 2^{2n-r}\ \text{strings},\qquad \dim N(\mathcal S) = 2n - r. \tag{12.9}
$$

With $r = m$ this is $4^n/2^m$. Library output: 4, 10, 8, 6, 6 basis rows for three-qubit, Shor, Steane, $[[4,2,2]]$,
five-qubit (verified). The rows of $H$ lie inside (every check commutes with every check), so the stabilizer space
($\dim r$) sits inside the normalizer ($\dim 2n - r$), and the "extra" dimensions number $2n - 2r = 2k$: one $\bar X$ and
one $\bar Z$ direction per logical qubit (verified: $(\dim N - r)/2 = k$ for all five codes).

**Picking logical pairs: the repository's algorithm.** A basis of $N(\mathcal S)$ mixes stabilizers and logical
operators. `stabilizer.logical_operators` sorts it into anticommuting pairs. In words:

```
candidates = a basis of N(S)
while candidates is not empty:
    first = take the first candidate
    look for a candidate that anticommutes with first
    if none: first commutes with all of N(S), so it is a stabilizer -> drop it, continue
    second = that candidate (remove it)
    for every other candidate c:            # make c commute with the new pair
        if c anticommutes with second: c = c * first
        if c anticommutes with first:  c = c * second
    record the pair (call the one with more X letters "logical X")
```

*Why the fix-up step works.* Suppose $\langle f, s\rangle = 1$ (the pair anticommutes) and $c$ is another candidate. Replace
$c$ by $c' = c + \langle c, s\rangle f + \langle c, f\rangle s$ (addition = XOR = multiplication up to phase). Then, using bilinearity
and $\langle f,f\rangle = \langle s,s\rangle = 0$:

$$
\langle c', f\rangle = \langle c,f\rangle + \langle c,s\rangle\cdot 0 + \langle c,f\rangle\langle s,f\rangle = \langle c,f\rangle + \langle c,f\rangle = 0,
$$

and similarly $\langle c', s\rangle = \langle c,s\rangle + \langle c,s\rangle\langle f,s\rangle = 0$. So after the step, every remaining candidate
commutes with both members of the pair, and later pairs will commute with earlier ones. (Mathematicians call this
*symplectic Gram–Schmidt*, after the similar procedure for orthogonal vectors that you will meet in your linear algebra
course.) A candidate with no anticommuting partner commutes with the whole normalizer; such strings are exactly the
stabilizers (ESTABLISHED; checked here by `in_group` on the outputs).

**Trace on the three-qubit code** (the library's basis is `XXX`, `ZII`, `IZI`, `IIZ`; verified):
1. `first` = `XXX`. The first candidate that anticommutes with it is `ZII`: `second` = `ZII`.
2. Fix up `IZI`: it commutes with `ZII`, anticommutes with `XXX`, so it becomes `IZI`$\cdot$`ZII` = `ZZI`. Likewise
   `IIZ` becomes `ZIZ`.
3. Record the pair (`XXX`, `ZII`).
4. `ZZI` has no anticommuting partner (only `ZIZ` is left, which commutes): dropped. `ZIZ`: dropped.

Result: one pair, $\bar X$ = `XXX`, $\bar Z$ = `ZII`, and the two dropped strings are the stabilizers. (Re-implemented step by
step in the verification script; same result as the library.)

**What the algorithm does not do.** It returns *a* valid set of pairs, not the lightest. For the five-qubit code it
returns (`XXXXX`, `ZIXXI`); for Shor (`XXXIIIIII`, `ZIIZIIZII`) (verified). Note the naming: the library calls the
member with more $X$ letters "logical X", so for Shor it names `XXXIIIIII` logical X, while `codes.shor_code()` names
`ZIIZIIZII` logical X (Chapter 9 §D.3). Both are legitimate: swapping the names of $\bar X$ and $\bar Z$ is a relabelling of
the stored qubit's basis (a logical Hadamard), and nothing in the failure rule depends on which is which (it tests both).

### D.7 Computing the distance by search

`stabilizer.distance` lists Pauli strings in order of weight, $w = 1, 2, \dots$, and returns the first $w$ at which some
string commutes with every row (12.8) but is not in the group (12.7):

```python
for weight in range(1, n + 1):                           # src/qec/stabilizer.py, distance (abridged)
    for positions in itertools.combinations(range(n), weight):
        for letters in itertools.product("XYZ", repeat=weight):
            ...build the label, then its row...
            if not commutation_matrix(row, matrix).any() and gf2.rank(np.vstack([matrix, row])) > rank:
                return weight
```

It is correct by definition (Chapter 11 §D.8). Its cost is the number of strings it may examine before reaching weight
$d$: there are $\binom{n}{w}3^w$ strings of weight $w$, so

$$
\#\{\text{strings of weight} \le w\} = \sum_{j=1}^{w}\binom{n}{j}3^j . \tag{12.10}
$$

| Code | $n$ | strings of weight $< d$ to rule out | then weight $d$ |
|---|---|---|---|
| Steane | 7 | 210 | up to 945 |
| Shor | 9 | 351 | up to 2,268 |
| Rotated surface code $d = 5$ | 25 | 1,089,525 | up to 12,910,590 |
| Rotated surface code $d = 7$ | 49 | 10,675,244,811 (weights $\le 6$) | … |

(Numbers from (12.10), verified.) Each candidate needs a small rank computation, so at $d = 7$ the search is far too slow
for this Python code. Computing the minimum distance of a general code is believed to be hard: for *classical* linear
codes it is known to be NP-hard (A. Vardy, 1997; citation verified, see K). That is why the repository uses
`stabilizer.distance` only for small codes, and why the surface code's distance is established instead from its
geometry (Chapter 16) and, for the circuits actually simulated, by Stim's own searches (open question A10, closed in
Volume I).

A second, independent route for small codes: combine the basis of $N(\mathcal S)$ in all $2^{2n-r}$ ways, drop the
combinations in the row space, and take the minimum weight. For Steane that is $2^8 - 1 = 255$ combinations and gives 3,
in agreement with the library (verified). This route is exponential in $2n - r$ instead of in $n$.

## E. Worked examples

### Example 12.1 (introductory): two strings, three ways

*Question.* Do `XYZI` and `ZZXI` commute?

*Binary form.* `XYZI` $= (1100\vert0110)$; `ZZXI` $= (0010\vert1100)$.

*Symplectic product.* $x_A\cdot z_B = (1,1,0,0)\cdot(1,1,0,0) = 2$; $z_A\cdot x_B = (0,1,1,0)\cdot(0,0,1,0) = 1$. Sum $3 \equiv 1$:
**anticommute**.

*Clash count (Chapter 6).* Position 0: $X$ vs $Z$, clash. 1: $Y$ vs $Z$, clash. 2: $Z$ vs $X$, clash. 3: $I$. Three clashes, odd:
anticommute. Same answer.

*With the library.* `commutation_matrix(check_matrix(["XYZI", "ZZXI", "XXXX"]))` returns
`[[0,1,0],[1,0,0],[0,0,0]]`: the first two anticommute, and both commute with `XXXX` (two clashes each). The matrix is
symmetric with zero diagonal, as D.3 says it must be. (All verified.)

### Example 12.2 (project-related): the Steane code's syndrome of a $Y$ error, by (12.5)

The Steane check matrix (Chapter 13 builds it) has $H_X = \left(\begin{smallmatrix}\mathbf h\\ 0\end{smallmatrix}\right)$,
$H_Z = \left(\begin{smallmatrix}0\\ \mathbf h\end{smallmatrix}\right)$, where $\mathbf h$ is the Hamming matrix of Chapter 4 and the
X-type checks come first. For $e = Y_2$ (`IIYIIII`): $x_e = z_e = 0010000$, the indicator of qubit 2.

- $H_Xz_e$: the top three rows give column 2 of $\mathbf h$, which is $(0,1,1)^{T}$; the bottom three rows give 0.
- $H_Zx_e$: top three 0; bottom three column 2 of $\mathbf h$: $(0,1,1)^{T}$.

So $s = (0,1,1,0,1,1)$: both halves point to position $011_2 = 3$, i.e. qubit 2 counting from 0. A $Y$ trips both kinds of
check (verified; this is also question 3 of `docs/study/phase5.md`).

### Example 12.3 (project-related): classifying a string for the Shor code

*Question.* Is `XXXXXXXXX` a stabilizer, a logical operator, or detectable?

1. *Commutation (12.8):* it commutes with every check (each $ZZ$ check meets it in 2 positions; the two $X$ checks never
   clash with it). So it is in $N(\mathcal S)$: zero syndrome.
2. *Membership (12.7):* the X-type part of the group is spanned by `XXXXXXIII` and `IIIXXXXXX`, whose sum is `XXXIIIXXX`.
   None of `XXXXXXIII`, `IIIXXXXXX`, `XXXIIIXXX` is `XXXXXXXXX`, and the $Z$ checks cannot help an all-$X$ string. So it is
   not in the group; `in_group` agrees.
3. *Which logical?* `XXXXXXXXX` $\cdot$ `XXXIIIIII` $=$ `IIIXXXXXX`, a generator. So `XXXXXXXXX` $\sim$ `XXXIIIIII`, which
   `codes.shor_code()` calls logical Z. X on all nine qubits is logical Z (Chapter 9 §D.3 noticed this). (All verified.)

### Example 12.4 (computational): how far the brute-force distance reaches

```python
import math
upto = lambda n, w: sum(math.comb(n, j) * 3**j for j in range(1, w + 1))
print(upto(7, 2), upto(9, 2), upto(25, 4), upto(49, 6))
# 210 351 1089525 10675244811
```

(Output of a real run on 2026-11-25, also in the verification script.) Even at an optimistic million candidates per
second, ruling out weights $\le 6$ for $n = 49$ would take about three hours; this Python code is far slower than that.

## F. Visual summary

```
  PAULI  ──(12.1)──►  ROW (x|z) ∈ F2^(2n)          X=(1|0)  Z=(0|1)  Y=(1|1)  I=(0|0)   phase dropped
  product            XOR of rows                    (12.2 below decides the sign that is lost)
  commute?           <a,b> = x_a·z_b + z_a·x_b = a Λ b^T,   Λ = [[0, I],[I, 0]]      (cross!)

  CHECK MATRIX  H = [ H_X | H_Z ]   (m × 2n)
     all commute     ⇔  H Λ Hᵀ = H_X H_Zᵀ + H_Z H_Xᵀ = 0
     syndrome        s = H Λ eᵀ = H_X z_e + H_Z x_e        (Z-type parts see bit flips)
     independent     ⇔  rank H = m ;     k = n − rank H
     P ∈ S           ⇔  rank [H ; p] = rank H
     N(S)            =  null( H Λ ) = null( [H_Z | H_X] ),  dim 2n − r  ⊇  rowspace(H), dim r
     logical pairs   =  symplectic Gram–Schmidt on a basis of N(S): 2k extra dimensions → k pairs
     distance        =  first weight with a string in N(S) \ S   (Σ C(n,j) 3^j candidates)
```

## G. Connection to the repository

`src/qec/stabilizer.py`, function by function:

| Function | Mathematics | Section |
|---|---|---|
| `check_matrix(labels)` | rows (12.1), via `pauli.label_to_xz` | D.1 |
| `labels_of(matrix)` | inverse, via `pauli.xz_to_label` | D.1 |
| `_swap_halves(matrix)` | multiplication by $\Lambda$ | D.3 |
| `commutation_matrix(a, b)` | $a\Lambda b^{T}$ | D.3 |
| `all_commute(matrix)` | (12.4) | D.4 |
| `is_independent(matrix)` | $\operatorname{rank} = m$ | D.5 |
| `num_logical_qubits(matrix)` | (12.6) | D.5 |
| `in_group(matrix, label)` | (12.7), phase ignored | D.5 |
| `normalizer(matrix)` | (12.8) via `gf2.nullspace` | D.6 |
| `logical_operators(matrix)` | symplectic Gram–Schmidt | D.6 |
| `distance(matrix)` | search by weight | D.7 |
| `css_check_matrix`, `css_stabilizers` | Chapter 13 | — |

Underneath: `gf2.rank` (number of pivots of `gf2.rref`) and `gf2.nullspace` (one basis vector per free column) from
`src/qec/gf2.py`, the Phase 0 code that Chapter 3 explained. Tests: `tests/test_stabilizer.py`, in particular
`test_check_matrix_by_hand`, `test_commutation_matrix_by_hand`, `test_gf2_commutation_matches_the_letter_rule` (all 256
two-qubit pairs), `test_group_membership_matches_brute_force`,
`test_normalizer_has_the_right_size_and_commutes_with_everything`,
`test_found_logical_operators_have_the_defining_properties`, `test_distances_of_the_known_codes`.

**Scientific purpose.** The module is the project's machine-checkable statement of the facts in Chapter 11. The tests
compare it against an independent route (letters and matrices from Phase 2) rather than against itself, which is what
makes the agreement meaningful. Its limits are deliberate: phases are dropped, distance is brute force, so it is a tool
for understanding and testing small codes, not for the surface-code experiments (those use Stim).

## H. Common misconceptions

1. **"Commutation is the dot product of the rows."** It is the *crossed* product $x\cdot z + z\cdot x$ (D.3).
2. **"The check matrix describes the code completely."** It describes it up to the signs of the checks, i.e. all $2^m$
   rooms at once (D.1, D.5).
3. **"Dependent rows just mean a redundant check."** Or an inconsistent one ($-I$ in the group); the rank cannot tell
   (D.5).
4. **"$H_Z$ sees $Z$ errors."** The other way round: $Z$-type parts of the checks detect the $x$ (bit-flip) part of an
   error, by (12.5). That is why the three-qubit code, all $Z$ checks, catches bit flips.
5. **"`in_group` says the operator acts as $+I$."** It says $\pm P$ is in the group; the sign is not checked.
6. **"`logical_operators` gives the lightest logical operators."** It gives a valid set; the distance needs the search
   of D.7.
7. **"Logical X is always the operator made of X's."** Naming is a convention; the library and `codes.shor_code()` name the
   Shor pair oppositely (D.6).
8. **"Brute-force distance is fine for the surface code."** Already at $d = 7$ it means about $10^{10}$ candidates (D.7).

## I. Exercises

Solutions: [solutions/ch12_solutions.md](solutions/ch12_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**12.1** Write the rows of `YYI` and `IXZ`, XOR them, and turn the result back into a label. Compare with
`pauli.pauli_multiply("YYI", "IXZ")`. What exactly did the binary computation lose?

**12.2** Compute $\langle$`XZZXI`, `IXZZX`$\rangle$ by (12.2), showing both dot products. Confirm by counting clashes.

**12.3** Show from (12.2) that $\langle a,a\rangle = 0$ and $\langle a,b\rangle = \langle b,a\rangle$. What does each property say about Pauli
operators?

**12.4** In (12.5), why do the $Z$-type parts of the checks detect *bit* flips? Answer using one qubit and the check
$Z$.

### Mathematical and computational

**12.5** Write the $6\times14$ check matrix of the Steane code (X-type checks first). Compute the block $H_XH_Z^{T}$ by hand
and show it is zero. Which property of the Hamming matrix did you use?

**12.6** Row-reduce the check matrix of `ZZI`, `IZZ`, `ZIZ` by hand. What is its rank, and what is $k$?

**12.7** Prove (12.7): appending a row $p$ to $H$ leaves the rank unchanged iff $p$ is a GF(2) combination of the rows of
$H$.

**12.8** For the three-qubit code: (a) write $H\Lambda$; (b) find a basis of its null space by hand and compare with the
library's `XXX`, `ZII`, `IZI`, `IIZ`; (c) explain why $\operatorname{rank}(H\Lambda) = \operatorname{rank}H$ for any $H$.

**12.9** Run the pairing algorithm of D.6 by hand on $[[4,2,2]]$, starting from the library's normalizer basis
`XXII`, `XIXI`, `XIIX`, `ZZII`, `ZIZI`, `ZIIZ` (in this order). Show the candidates after each pair is chosen, and
confirm the output (`XXII`, `ZIZI`), (`XIXI`, `ZZII`).

**12.10** Prove that after the fix-up step of D.6 every remaining candidate commutes with both members of the pair,
using only bilinearity and $\langle a,a\rangle = 0$.

### Project-related

**12.11** Using only `check_matrix`, `commutation_matrix` and `in_group`, classify each of `XXXXXXXXX`, `ZZZZZZZZZ`,
`ZIIIIIIII` and `XIIIIIIII` for the Shor code as stabilizer, logical operator, or detectable error (non-zero syndrome).
For the detectable ones, give the syndrome.

**12.12** Show that `StabilizerCode._syndrome_bits`, `(x @ stab_z.T + z @ stab_x.T) % 2`, is (12.5) with errors as rows.
Which array plays the role of $H_X$?

**12.13** For the Shor code, `stabilizer.logical_operators` names `XXXIIIIII` "logical X", while `codes.shor_code()` names
it `logical_z`. Would `StabilizerCode.failures` give different answers if you swapped the two names in `shor_code()`?
Justify with the four-class argument of Chapter 11 §G.

### Substantial independent exercise

**12.14** *Your own logical-operator finder.* Write a function `find_logicals(H)` that, given a check matrix, returns $k$
logical pairs, using your own GF(2) row reduction and null space (do not call `qec.gf2` or `qec.stabilizer`). Then write a
test that does *not* trust your function: for each returned operator check (12.8), check that it is not in the row space,
check the pairing conditions, and check that $H$ together with all $2k$ operators has rank $r + 2k$.
*Acceptance criteria:* correct $k$ and valid pairs for the five codes of Chapter 11 (including $k = 2$ for $[[4,2,2]]$);
your null-space dimensions are 4, 10, 8, 6, 6; and your function raises a clear error when the rows do not commute.
Optional: for the codes with $n \le 7$, search each logical class for its lightest member and report the minimum
weights per class.

### Hints

- 12.1: (12.1) per letter; the phase of $Y\cdot X$.
- 12.2: $x_A = 10010$, $z_A = 01100$.
- 12.3: write $\langle a,a\rangle = x_a\cdot z_a + z_a\cdot x_a$.
- 12.4: which single-qubit errors anticommute with $Z$, and what are their $x$ bits?
- 12.5: each entry of $H_XH_Z^{T}$ is the overlap of two Hamming rows mod 2.
- 12.6: the third row is the sum of the first two.
- 12.7: row reduction of $\begin{pmatrix}H\\p\end{pmatrix}$ can use $H$'s rows to clear $p$.
- 12.8(b): $H\Lambda = (H_Z \mid 0)$; the $z$ part of a solution is unconstrained.
- 12.9: `ZIZI` is the first candidate that anticommutes with `XXII`.
- 12.10: expand $\langle c + \alpha f + \beta s, f\rangle$ with $\alpha = \langle c,s\rangle$, $\beta = \langle c,f\rangle$.
- 12.11: zero syndrome and not in the group means logical.
- 12.13: the test is "anticommutes with either of the two".
- 12.14: build the null space of $H$ with halves swapped; follow D.6 for the pairing.

## J. Chapter summary

**Main concepts.**
- Ignoring phases, an $n$-qubit Pauli string is a vector $(x\vert z)$ in $\mathbb F_2^{2n}$; products are XOR.
- Commutation is the symplectic product $\langle a,b\rangle = x_a\cdot z_b + z_a\cdot x_b = a\Lambda b^{T}$, derived from $ZX = -XZ$; it is
  bilinear, symmetric and alternating.
- A code's check matrix $H = (H_X\vert H_Z)$ answers: commutation ($H\Lambda H^{T} = 0$), syndromes ($s = H_Xz_e + H_Zx_e$),
  independence (rank), $k = n - \operatorname{rank}H$, membership (rank test).
- The normalizer is the null space of $H\Lambda$, of dimension $2n - r$, which proves $|N(\mathcal S)| = 4^n/2^m$; logical pairs
  are found by symplectic Gram–Schmidt.
- Distance by brute force costs $\sum_j\binom nj3^j$ candidates: fine for $n\le 9$, hopeless at $n = 49$.

**Important formulas.** (12.1) binary form · (12.2) symplectic product · (12.4) commutation test · (12.5) syndrome ·
(12.6) $k = n - \operatorname{rank}H$ · (12.7) membership · (12.8)–(12.9) normalizer and its size · (12.10) search cost.

**Key conclusions.** Every statement of Chapter 11 is a GF(2) linear-algebra computation, and `src/qec/stabilizer.py` is
exactly those computations. What the binary form cannot see is the sign of each check.

**Connections.** Chapter 13 specialises to checks that are all-$X$ or all-$Z$, where $H$ splits into two classical matrices
and (12.4) becomes $H_XH_Z^{T} = 0$. Chapter 14 adds a sign bit to each row (the tableau) to follow states through
circuits. Chapter 16 uses (12.5) to compute surface-code syndromes.

**Readiness checklist.**
- [ ] I can convert between labels and $(x\vert z)$ rows without notes.
- [ ] I can derive the symplectic product from $ZX = -XZ$ and say why the plain dot product fails.
- [ ] I can compute a syndrome with $s = H_Xz_e + H_Zx_e$ and explain which half sees which error.
- [ ] I can get $k$ and test membership by rank, and I know what the rank cannot see.
- [ ] I can find $N(\mathcal S)$ as a null space and run the pairing algorithm on a small code.
- [ ] I can explain how `stabilizer.distance` works and why it does not scale.

**Next:** Chapter 13, where two classical codes combine into a quantum one and the Steane code appears.

## K. References

- D. Gottesman, *Stabilizer Codes and Quantum Error Correction*, PhD thesis, Caltech (1997), arXiv:quant-ph/9705052
  (verified citation): the binary representation of Pauli operators and the commutation form. Section numbers not checked.
- A. R. Calderbank, E. M. Rains, P. W. Shor, N. J. A. Sloane, "Quantum error correction via codes over GF(4)", *IEEE
  Transactions on Information Theory* 44(4), 1369 (1998), arXiv:quant-ph/9608006. Citation verified in session 4 (arXiv
  record and a scan of the journal's first page). Its use here (the binary/symplectic description) is recalled; the
  paper's own formulation is over GF(4), which we do not use.
- M. A. Nielsen and I. L. Chuang (2010), Chapter 10, the stabilizer-code section, which uses a check matrix of the form
  $[\,G_1 \mid G_2\,]$ and a $\Lambda$-type matrix. Recalled, UNVERIFIED in detail (notation may differ from ours).
- A. Vardy, "The intractability of computing the minimum distance of a code", *IEEE Transactions on Information Theory*
  43(6), 1757–1766 (1997), doi:10.1109/18.641542. Citation verified in session 4 (indexing records); the NP-hardness
  statement is taken from its abstract as reported by those records, not from the full text.
- Repository: `src/qec/stabilizer.py`, `src/qec/gf2.py`, `tests/test_stabilizer.py`, `docs/study/phase5.md`.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch12.py` (65 checks, all PASS on 2026-11-25; deterministic;
output saved next to the script). The script was written before the text. Every hand prediction passed on the first run;
one expected value (the $n = 49$ count in D.7) was first entered as a placeholder and replaced by a hand computation
(10,675,244,811) *before* the first run.

| Item | How checked | Result |
|---|---|---|
| (12.1) examples, round trip, bijection for $n = 3$, signs not representable | library | PASS |
| D.2 XOR rule | all 256 two-qubit pairs vs `pauli_multiply`; Exercise 12.1 | PASS |
| Theorem 12.1 single-qubit derivation | all 16 cases with matrices | PASS |
| (12.2) vs letters and matrices | 256 pairs; 500 random 7-qubit pairs | PASS |
| $a\Lambda b^{T}$ = `commutation_matrix`; bilinear, symmetric, alternating; plain dot product fails | random matrices; all vectors $n = 3$ | PASS |
| (12.4) for five codes; Hamming $HH^{T} = 0$ | library | PASS |
| (12.5) vs `syndrome_of` | all 16,384 Steane errors; all 64 three-qubit errors | PASS |
| Ranks, redundancy, $k$, membership examples, the $\pm$`ZZ` case | library, matrices | PASS |
| (12.8)–(12.9): null-space sizes, containment of the row space, $2k$ extra dimensions | library, five codes | PASS |
| Pairing algorithm traces (three-qubit, $[[4,2,2]]$); validity of the library's pairs; Shor naming | re-implementation + library | PASS |
| Examples 12.1–12.3 | library | PASS |
| (12.10) counts; Steane distance by normalizer combinations | arithmetic; enumeration | PASS |
| Exercises 12.8, 12.11, 12.13 (null space of $H\Lambda$; Shor classifications; swapped logical names give the same counts) | library | PASS |
| Proofs of Theorem 12.1, (12.7), (12.9), the fix-up step | by hand | DERIVED |
