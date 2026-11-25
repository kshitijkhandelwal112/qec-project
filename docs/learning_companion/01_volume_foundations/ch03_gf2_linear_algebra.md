# Chapter 3. Arithmetic with Bits: GF(2), Binary Vectors and Matrices

*Volume I, Chapter 3. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time:
5–7 hours. Target levels: L2, L3. Gets easier after your linear algebra course (✔).*

---

## A. Learning objectives

After this chapter you should be able to:

1. **Compute** sums, dot products and matrix–vector products of bit vectors mod 2, and explain why
   subtraction equals addition.
2. **Explain** the dot product mod 2 as "the parity of the overlap", and why a non-zero vector can be
   "orthogonal to itself".
3. **Row-reduce** a binary matrix by hand to reduced row echelon form (rref), and read off its rank,
   pivot and free columns.
4. **Find** a basis of the null space $\{x : Ax = 0\}$ and the number of solutions $2^{n-r}$; decide
   whether $Ax = b$ has a solution.
5. **Use** the repository's `gf2` module and verify its outputs by brute force.

## B. Prerequisite check

| You need | Where |
|---|---|
| Binary numbers; XOR | School / programming |
| Parity checks as XORs | Chapter 2, §D.7 |
| Matrices and vectors (multiplying a matrix by a vector) | QFF P1 §3.1 shows matrices acting on kets; any school-level matrix introduction |
| *Not needed:* vector spaces, determinants | — |

## C. Motivation and intuition

Chapter 2 described the repetition code by two parity checks, "bit 1 XOR bit 2" and "bit 2 XOR bit 3".
Every code in this book is described the same way, by a list of parity checks. For a code with 7 bits
and 3 checks (Hamming, Chapter 4), or 49 data qubits and 48 checks (the distance-7 surface code,
Chapter 16), we need a systematic way to:

- compute all checks at once (a matrix–vector product),
- know whether some checks are redundant (rank),
- list all the words that pass every check, i.e. the codewords (null space),
- find an error that explains a given syndrome (solving equations).

These are the standard questions of linear algebra, asked in a world where numbers are only 0 and 1 and
$1 + 1 = 0$. That world is called **GF(2)**, the Galois field with two elements. Everything you will
learn in your linear algebra course about real numbers has a GF(2) version, and the row-reduction
algorithm is the same; only the arithmetic changes.

## D. Formal theory

### D.1 The two-element field

GF(2) is the set $\{0, 1\}$ with these operations:

| $+$ | 0 | 1 |
|---|---|---|
| **0** | 0 | 1 |
| **1** | 1 | 0 |

| $\cdot$ | 0 | 1 |
|---|---|---|
| **0** | 0 | 0 |
| **1** | 0 | 1 |

Addition is **XOR** ($\oplus$), multiplication is **AND**. Equivalently: do ordinary integer arithmetic
and keep the remainder after dividing by 2 ("mod 2").

Consequences:

- $1 + 1 = 0$, so every element is its own negative: $-x = x$. **Subtraction is the same as addition.**
- Every non-zero element (only 1) has a multiplicative inverse ($1 \cdot 1 = 1$), so division by 1 is
  allowed. That is what makes GF(2) a **field**, the property row reduction needs.

### D.2 Binary vectors, weight and Hamming distance

A **binary vector** of length $n$ is a list $u = (u_1, \dots, u_n)$ of bits. We often write it as a
string, `1011001`. The set of all of them is written $\mathbb{F}_2^n$ (there are $2^n$).

- **Sum**: $u + v$ is bitwise XOR. Example: $1011001 + 0111010 = 1100011$.
- **Weight** $\mathrm{wt}(u)$: the number of 1s.
- **Hamming distance** $d(u, v)$: the number of positions where $u$ and $v$ differ. Because XOR is 1
  exactly where they differ,
  $$
  d(u, v) = \mathrm{wt}(u + v). \tag{3.1}
  $$

In the language of Chapter 2: if $c$ is sent and $r$ received, the error is $e = r + c$ (subtraction is
addition), and the number of flips is $\mathrm{wt}(e) = d(r, c)$.

### D.3 The dot product mod 2 is a parity

$$
u \cdot v = u_1 v_1 + u_2 v_2 + \dots + u_n v_n \pmod 2. \tag{3.2}
$$

Each product $u_i v_i$ is 1 exactly when both vectors have a 1 at position $i$. So $u\cdot v$ counts the
positions where both are 1 (the **overlap**) and keeps only whether that count is odd:

$$
u \cdot v = (\text{size of the overlap}) \bmod 2 .
$$

A parity check is a dot product: "bit 1 XOR bit 2" for the word $r$ is $(1,1,0)\cdot r$.

**A surprise compared with real vectors.** Over the real numbers, $u\cdot u = u_1^2 + \dots + u_n^2 > 0$
for $u \ne 0$. Over GF(2), $u \cdot u = \mathrm{wt}(u) \bmod 2$, which is 0 for every vector of even
weight. Example: $1100\cdot1100 = 1 + 1 = 0$. A non-zero vector can be "orthogonal to itself". This is
not a curiosity: the Steane code (Chapter 13) exists *because* the rows of the Hamming matrix are
orthogonal to each other and to themselves, and in Chapter 6 you will see that two Pauli operators
commute exactly when a certain GF(2) dot product is 0.

### D.4 Matrices and the matrix–vector product

A binary matrix $A$ with $m$ rows and $n$ columns ($m\times n$) acts on a vector $x \in \mathbb{F}_2^n$:

$$
(Ax)_i = (\text{row } i \text{ of } A)\cdot x \pmod 2 . \tag{3.3}
$$

So **$Ax$ is the list of all parity checks of $x$**, one per row. For the 3-bit repetition code,

$$
H = \begin{pmatrix}1&1&0\\0&1&1\end{pmatrix},\qquad
H\begin{pmatrix}0\\1\\0\end{pmatrix} = \begin{pmatrix}1\\1\end{pmatrix}:
$$

the error `010` has syndrome `11`, as in Chapter 2's table.

Equivalently, $Ax$ is the sum of the **columns** of $A$ selected by the 1s of $x$:
$H(0,1,0)^T$ is column 2 of $H$. This "sum of columns" view is how the Hamming code works (Chapter 4).

Matrix–matrix products $AB$ and transposes $A^T$ work as usual, with every entry reduced mod 2. The
repository computes them by multiplying as ordinary integers and reducing at the end
(`gf2.matmul`), which gives the same answer because "mod 2" can be applied at any stage.

### D.5 Linear equations mod 2

Finding an error with a given syndrome means solving $He = s$: a system of linear equations mod 2. As
with real numbers, there may be no solution, one, or many. To decide which, we simplify the system
without changing its solutions, using **row operations**:

1. **Swap** two rows.
2. **Add** one row to another (bitwise XOR). This replaces equation $i$ by (equation $i$) + (equation $j$);
   any solution of the old system satisfies the new one and vice versa, because adding equation $j$ again
   undoes it.

(Over the reals there is a third operation, multiplying a row by a non-zero number; over GF(2) the only
non-zero number is 1, so it does nothing.)

### D.6 Reduced row echelon form (rref)

A matrix is in **reduced row echelon form** when:

- each non-zero row has a leading 1 (its **pivot**), further right than the pivot of the row above;
- each pivot is the only 1 in its column;
- all-zero rows are at the bottom.

**Algorithm** (as in `gf2.rref`): go through the columns from left to right. In the current column, find
a row at or below the "next pivot row" with a 1. If there is none, the column is **free**; move on.
Otherwise swap that row into place and add it to **every other row** with a 1 in this column (above and
below), clearing the column. Advance to the next pivot row.

The number of pivots is the **rank** $r$ of the matrix: the number of independent rows (rows none of
which is a sum of the others).

### D.7 Null space, counting solutions, and solving $Ax = b$

The **null space** of $A$ is the set of all $x$ with $Ax = 0$. In rref, each pivot row reads
"pivot variable + (some free variables) = 0", so:

- the **free variables** can be chosen arbitrarily ($n - r$ of them, $2^{n-r}$ choices),
- each choice determines the pivot variables uniquely.

Hence

$$
\#\{x : Ax = 0\} = 2^{\,n - r}. \tag{3.4}
$$

A **basis** of the null space: for each free variable, set it to 1 and the other free variables to 0,
and compute the pivot variables. Every solution is a sum of a subset of these basis vectors (which is
the GF(2) version of "a linear combination"). This is exactly the recipe in `gf2.nullspace`.

**Solving $Ax = b$.** Row-reduce the **augmented matrix** $[A \mid b]$. If some row becomes
$[0\ 0 \cdots 0 \mid 1]$, it reads $0 = 1$: no solution. Otherwise set the free variables to 0 and read off
the pivot variables to get one solution $x_0$. All solutions are $x_0 + y$ with $y$ in the null space
(because $A(x_0 + y) = Ax_0 + Ay = b + 0$). So a consistent system has exactly $2^{n-r}$ solutions too.

In coding terms: if the syndrome is $s$, the errors with that syndrome are one particular error plus any
codeword. That fact underlies the lookup-table decoder (Chapter 4 §D.7).

### D.8 ⭑ Vector spaces over GF(2) (what your linear algebra course will add)

A **subspace** of $\mathbb{F}_2^n$ is a non-empty set closed under addition (over GF(2), closure under
"multiplying by a number" is automatic). Examples: the null space of any matrix; the set of all sums of
some given vectors (their **span**, or **row space** if they are the rows of a matrix). A **basis** is a
set of independent vectors that spans the subspace; every basis has the same size, the **dimension**. A
subspace of dimension $k$ has exactly $2^k$ elements.

The **rank–nullity theorem** says $\text{rank}(A) + \dim(\text{null space of } A) = n$, which is (3.4)
in logarithmic form. Your course will prove it over the real numbers; the same proof works over any field.

Two genuine differences from real vector spaces, both relevant to QEC:

1. There is no notion of length or angle; $u\cdot u = 0$ is possible for $u \ne 0$ (§D.3). In particular, a
   subspace and its "orthogonal complement" can overlap, even coincide. CSS codes (Chapter 13) rely on this.
2. Everything is finite: you can always check a statement by listing all $2^n$ vectors when $n$ is small.
   The repository's tests do exactly this (e.g. against brute-force enumeration).

## E. Worked examples

### Example 3.1 (introductory): row reduction by hand

$$
A = \begin{pmatrix}1&1&0&1\\0&1&1&1\\1&0&1&0\end{pmatrix}, \qquad \text{rows } R_1 = 1101,\ R_2 = 0111,\ R_3 = 1010.
$$

**Column 1.** $R_1$ has a 1: it is the first pivot row. $R_3$ also has a 1 in column 1, so
$R_3 \leftarrow R_3 + R_1 = 1010 + 1101 = 0111$.

**Column 2.** Next pivot row is row 2: $R_2 = 0111$ has a 1 here. Clear column 2 in the other rows:
$R_1 \leftarrow R_1 + R_2 = 1101 + 0111 = 1010$; $R_3 \leftarrow R_3 + R_2 = 0111 + 0111 = 0000$.

**Columns 3, 4.** No rows left below row 2 with a 1 (row 3 is zero): both are free.

$$
\mathrm{rref}(A) = \begin{pmatrix}1&0&1&0\\0&1&1&1\\0&0&0&0\end{pmatrix},\quad \text{pivots in columns 1, 2},\quad r = 2 .
$$

The third original row was redundant: $R_3 = R_1 + R_2$ ($1101 + 0111 = 1010$ ✓).

**Null space.** The equations are $x_1 + x_3 = 0$ and $x_2 + x_3 + x_4 = 0$, free variables $x_3, x_4$.

- $x_3 = 1, x_4 = 0$: $x_1 = 1$, $x_2 = 1$ → $1110$.
- $x_3 = 0, x_4 = 1$: $x_1 = 0$, $x_2 = 1$ → $0101$.

All $2^{4-2} = 4$ solutions: $0000, 1110, 0101, 1011$ (the last is $1110 + 0101$).

**Solving $Ax = (1,0,1)^T$.** The same row operations on the right-hand side: $b_3 \leftarrow b_3 + b_1 = 0$,
$b_1 \leftarrow b_1 + b_2 = 1$, $b_3 \leftarrow b_3 + b_2 = 0$. The zero row has right-hand side 0, so the system
is consistent. With free variables 0: $x_1 = 1$, $x_2 = 0$, so $x = 1000$. (Check: column 1 of $A$ is
$(1,0,1)^T$ ✓.)

**Solving $Ax = (1,0,0)^T$.** Now the zero row ends with $0 + 1 + 0 = 1$: it reads $0 = 1$. No solution. The
reason is visible in the original matrix: $R_3 = R_1 + R_2$ forces $b_3 = b_1 + b_2$, and $0 \ne 1 + 0$.

(All of this is confirmed by `gf2.rref`, `gf2.nullspace`, `gf2.solve` and brute force in
`verification/verify_session1.py` and `verify_ch03_ch04.py`.)

### Example 3.2 (project-related): the Hamming rows are orthogonal to each other and to themselves

The Hamming(7,4) parity-check matrix used in the repository (`classical.hamming_7_4`, Chapter 4) is

$$
H = \begin{pmatrix}0&0&0&1&1&1&1\\0&1&1&0&0&1&1\\1&0&1&0&1&0&1\end{pmatrix}.
$$

Overlap sizes (computed as ordinary integers, i.e. the entries of $HH^T$ before reducing mod 2):

| | row 1 | row 2 | row 3 |
|---|---|---|---|
| **row 1** | 4 | 2 | 2 |
| **row 2** | 2 | 4 | 2 |
| **row 3** | 2 | 2 | 4 |

Every entry is even, so $HH^T = 0$ over GF(2). In words: every two rows share an even number of 1s,
and every row has even weight. This single fact is why, in Chapter 13, the same three rows can be used
both as X-type and as Z-type checks of the Steane code: the repository's `codes.steane_code` docstring
says "That works because any two rows overlap on an even number of positions."

### Example 3.3 (computational): checking the library against brute force

```python
import itertools
import numpy as np
from qec import gf2

A = [[1, 1, 0, 1], [0, 1, 1, 1], [1, 0, 1, 0]]
print(gf2.rref(A))        # (array([[1,0,1,0],[0,1,1,1],[0,0,0,0]]), [0, 1])  - pivots are 0-based
print(gf2.nullspace(A))   # rows 1110 and 0101
print([x for x in itertools.product([0, 1], repeat=4) if not gf2.matmul(A, x).any()])
```

Note the 0-based column indices in Python (pivots `[0, 1]` are columns 1 and 2 in the text).

## F. Visual explanation: what the matrix does

```
           x  (n bits: a word or an error pattern)
           │
           ▼
   ┌──────────────────┐   each row = one parity check
   │  A  (m × n)      │   (A x)_i = parity of the overlap of row i with x
   └──────────────────┘
           │
           ▼
       A x  (m bits: the syndrome)

   rank r  = number of independent checks
   n − r   = number of free bits  →  2^(n−r) words pass every check (the null space)
```

## G. Connection to the repository

`src/qec/gf2.py` (126 lines) is the whole chapter in code:

| Function | Chapter section | Notes |
|---|---|---|
| `as_gf2(a)` | D.1 | Reduces integers mod 2, **rejects floats** (a deliberate safety choice), returns `uint8` |
| `add(a, b)` | D.2 | `^` (XOR) |
| `matmul(a, b)` | D.3–D.4 | Integer product, then `% 2` |
| `rref(a)` | D.6 | Returns `(r, pivots)` with 0-based pivot columns |
| `rank(a)` | D.6 | `len(pivots)` |
| `nullspace(a)` | D.7 | One basis row per free column, exactly as in Example 3.1 |
| `solve(a, b)` | D.7 | Row-reduces `[a | b]`; returns `None` if a row reads 0 = 1 |

Annotated core of `rref` (from `gf2.py`):

```python
for col in range(n_cols):
    if row == n_rows:
        break
    candidates = np.nonzero(r[row:, col])[0]
    if candidates.size == 0:
        continue                       # no 1 available: a free column
    pivot_row = row + int(candidates[0])
    if pivot_row != row:
        r[[row, pivot_row]] = r[[pivot_row, row]]   # swap
    others = np.nonzero(r[:, col])[0]
    others = others[others != row]
    r[others] ^= r[row]                # clear the column above and below (row addition = XOR)
    pivots.append(col)
    row += 1
```

**Where GF(2) is used later:** `classical.LinearCode` (codewords = `nullspace(H)`, Chapter 4);
`stabilizer.py` (commutation, independence, logical operators, Chapter 12); the decoders' problem
matrices (Chapter 18). Tests: `tests/test_gf2.py` compares with hand-computed cases and with NumPy
integer arithmetic mod 2.

**A NumPy pitfall the repository met** (`project-state.md` §9): `uint8` arithmetic wraps around (e.g.
`np.uint8(0) - np.uint8(1)` is 255) and large integer multiples can overflow. Convert to a signed type
before arithmetic that is not XOR/AND.

## H. Common misconceptions

1. **"$1 + 1 = 2$."** Not in GF(2): $1 + 1 = 0$. Mixing ordinary sums and mod-2 sums is the most common
   source of errors in hand calculations. Decide which you mean, and write "mod 2" when it matters.
2. **"A vector orthogonal to itself must be zero."** False over GF(2) (§D.3).
3. **"Rank is the number of non-zero rows of the original matrix."** It is the number of non-zero rows
   *after* row reduction. In Example 3.1, three non-zero rows but rank 2.
4. **"Row operations change the solutions."** Swaps and additions never do; they are reversible.
5. **"`nullspace` returns all solutions."** It returns a *basis* ($n - r$ vectors); all $2^{n-r}$ solutions
   are sums of subsets of it.
6. **"0-based and 1-based columns are the same."** Python reports column indices from 0; textbooks
   (including this one) usually count from 1.

## I. Exercises

Solutions: [solutions/ch03_solutions.md](solutions/ch03_solutions.md).

### Beginner (conceptual)

**3.1** Why is subtraction the same as addition in GF(2)? What does this mean for the equation
"received = sent + error"?

**3.2** Give a non-zero vector of length 6 that is orthogonal to itself, and one that is not. State the
general rule.

**3.3** A $5 \times 9$ binary matrix has rank 3. How many vectors $x$ satisfy $Ax = 0$? Can $Ax = b$ have
exactly one solution?

### Mathematical and computational

**3.4** For $u = 1011001$ and $v = 0111010$, compute $u + v$, $\mathrm{wt}(u+v)$, $d(u, v)$ and $u\cdot v$.

**3.5** Row-reduce by hand
$$B = \begin{pmatrix}1&0&1&1&0\\1&1&0&1&1\\0&1&1&0&1\end{pmatrix}.$$
Give the rank, the pivot and free columns, a basis of the null space, and list all null-space vectors.
Check with `gf2.rref` and `gf2.nullspace`.

**3.6** Using Exercise 3.5, solve $Bx = (1,1,0)^T$ and $Bx = (1,0,0)^T$. For the consistent one, list all
solutions.

**3.7** Prove (3.1): $d(u,v) = \mathrm{wt}(u+v)$. Then prove the triangle inequality
$d(u, w) \le d(u, v) + d(v, w)$.

**3.8** Prove that the set of solutions of $Ax = 0$ is closed under addition, and that the solutions of
$Ax = b$ (if any) are $x_0 + y$ with $y$ in the null space.

### Project-related

**3.9** Using `classical.repetition_code(5).H`, compute its rank with `gf2.rank`. How many codewords does
the code have, and why does that agree with `repetition_code(5).k`?

**3.10** Explain, using Example 3.2, why $H H^T = 0$ means "every row has even weight and every two rows
overlap evenly". Then check whether the same is true for the repetition code's $H$ for $n = 3$.

### Substantial independent exercise

**3.11** *Your own GF(2) toolkit.* Without reading `gf2.py`:

1. Implement `my_rref(A)` returning the reduced matrix and pivot list.
2. Implement `my_nullspace(A)` from it.
3. Test on 500 random matrices (sizes up to $5\times6$, seeded): your rref equals `gf2.rref`; every
   null-space vector satisfies $Ax = 0$; and the number of solutions found by brute force equals
   $2^{n - r}$.
4. Write down one bug you made along the way and how a test caught it.

Acceptance: all tests pass; your code is yours; you can explain each line.

### Hints

- 3.3: use (3.4). For "exactly one solution", think about what $n - r$ must be.
- 3.5: column 1 has 1s in rows 1 and 2; after clearing, look at column 2.
- 3.7: XOR is 1 exactly where bits differ. For the triangle inequality, note $u + w = (u + v) + (v + w)$ and
  that the weight of a sum is at most the sum of the weights.
- 3.10: the $(i, j)$ entry of $HH^T$ is (row $i$)·(row $j$).

## J. Chapter summary

- GF(2): bits with XOR and AND; $1+1 = 0$; subtraction = addition.
- Weight, Hamming distance $d(u,v) = \mathrm{wt}(u+v)$; dot product = parity of overlap.
- $Ax$ = all parity checks of $x$ at once = sum of the selected columns.
- Row reduction (swap, add) gives rref, rank $r$, pivots and free columns.
- $Ax = 0$ has $2^{n-r}$ solutions; $Ax = b$ has none or $2^{n-r}$.
- Over GF(2), non-zero vectors can be self-orthogonal; Hamming's rows are mutually and self-orthogonal.

**Readiness checklist.**
- [ ] I can row-reduce a $3\times5$ binary matrix by hand.
- [ ] I can find a null-space basis and count all solutions.
- [ ] I can decide whether $Ax = b$ is consistent.
- [ ] I know what each function in `gf2.py` does and can check it by brute force.

**Next:** Chapter 4 uses all of this to define linear codes by a parity-check matrix.

## K. References

- Linear algebra over finite fields and its use for codes: F. J. MacWilliams and N. J. A. Sloane, *The
  Theory of Error-Correcting Codes* (North-Holland, 1977), Chapter 1 (recalled; UNVERIFIED). A gentler
  source: the coding-theory chapters of MacKay (Chapter 2 references).
- Row reduction and rank over the real numbers: your linear algebra course text (e.g. G. Strang,
  *Introduction to Linear Algebra*; recalled, edition UNVERIFIED). The algorithm transfers unchanged.
- Repository: `src/qec/gf2.py`, `tests/test_gf2.py`, `docs/study/phase0.md` (Part A, "Worked example A: one
  matrix, three answers").

---

### Verification record

| Item | How checked | Result |
|---|---|---|
| Example 3.1, each row operation and the final rref | `verify_ch03_ch04.py`, step by step and `gf2.rref` | PASS |
| Null space and solutions of Example 3.1 | Brute force over 16 vectors | PASS (`verify_session1.py`) |
| Example 3.2 overlap table | Integer $HH^T$ printed by `verify_ch03_ch04.py` | 4/2/2 table, PASS |
| $1100\cdot1100 = 0$ | `gf2.matmul` | PASS |
| (3.4) on 500 random matrices | Brute force | PASS |
| Exercise answers | `verify_ch03_ch04.py` output | see solutions |
