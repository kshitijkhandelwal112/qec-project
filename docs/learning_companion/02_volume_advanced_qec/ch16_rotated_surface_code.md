# Chapter 16. The Rotated Surface Code: Layout, Checks, Logical Operators, Distance and the Syndrome Circuit

*Volume II, Chapter 16. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 6–8 hours.
Target level: L2 (derive the code's properties yourself: why the checks commute, why $k = 1$, why the distance is $d$, and why the
CNOT order matters).*

*Section numbering.* The syllabus outline numbers this chapter's topics 16.1–16.7; here they are D.1–D.7 in the same order. Earlier
chapters' references to "Chapter 16 §16.6" (hook errors) point to D.6.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Draw** the rotated surface code of distance 3 in the repository's coordinates: data qubits, measure qubits, the eight checks and
   their supports, and say which checks are $X$-type and which $Z$-type.
2. **Prove** that every $X$-type check commutes with every $Z$-type check (they share 0 or 2 data qubits), and explain why each side of
   the patch carries checks of only one type.
3. **Count** the qubits and checks for any odd $d$ ($d^2$ data, $d^2-1$ checks) and explain why the code stores $k = 1$ logical qubit.
4. **Find** the logical operators ($\bar Z$ along a row, $\bar X$ along a column) and **prove** that the distance is $d$ with the
   "one per column" argument.
5. **Explain** how one round of the syndrome-extraction circuit measures every check, why the four CNOT layers must be ordered
   consistently, and how a badly chosen order lets a single "hook" fault reduce the circuit's fault distance from $d$ to
   $(d+1)/2$.
6. **Name** the repository functions and tests that implement and check all of this (`surface.rotated_layout`, `parity_matrices`,
   `logical_labels`, `stabilizer_code`, `checks_from_circuit`; `tests/test_surface.py`).

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Stabilizer codes, $[[n,k,d]]$, logical operators, $k = n - m$ | Chapter 11 §D.3–D.8 | D.3–D.5 |
| Two Paulis commute iff they clash on an even number of qubits | Chapter 6 §D.5 (Theorem 6.2); Chapter 12 §D.3 | D.3 |
| Syndrome formula $s = H_X z_e + H_Z x_e$ (12.5); rank over GF(2) | Chapter 12 §D.4–D.5; Chapter 3 | D.4, E |
| CSS codes: $X$-type and $Z$-type checks, $H_X H_Z^T = 0$, the $X$ and $Z$ parts of an operator are separate | Chapter 13 §D.1–D.2, §D.4 | D.3, D.5 |
| Measuring a check with an ancilla; error propagation through CNOT; $H$ turns a CNOT round | Chapter 6 §D.6–D.7, Examples 6.3–6.4; Chapter 8 §D.4 | D.6 |
| Conjugation rules of $H$ and CNOT; Pauli frames | Chapter 14 §D.2, §D.6 | D.6 |
| Measurement in a Clifford circuit is certain or 50/50 | Chapter 14 §D.5 | D.6 |
| Reading the generated Stim circuit | Chapter 15 §D.7 | D.6–D.7 |
| QFF §4.2 "Hadamards reverse a CNOT" | `../05_reference_material/qff_textbook_mapping.md` | D.6 |

Every printed number and table in this chapter was recomputed by `docs/learning_companion/verification/verify_ch16.py` (Stim 1.16.0,
project environment); see the verification record at the end.

## C. Motivation and intuition

The codes of Chapters 8–13 have a fixed size. The Shor code has distance 3, the Steane code has distance 3, and that is the end: if
the physical error rate is $p$, they fail with probability about $c\,p^2$, and nothing in their construction tells you how to get
$p^3$, $p^4$, … .

The research question of this repository (Phase 9: does the logical error rate *fall* as the code grows?) needs a **family** of codes
with a distance $d$ you can turn up. And it needs a family that real hardware could build: on a chip, qubits sit on a flat grid and can
only interact with neighbours. A check like the Steane code's $X_3X_4X_5X_6$ ties together qubits that need not be close to each other.

The surface code meets both needs:
- every check acts on **at most four neighbouring qubits** on a square grid, whatever $d$ is;
- the distance is the **side length** of the grid, so making the grid bigger makes the code stronger;
- every check is all-$X$ or all-$Z$ (a CSS code, Chapter 13), so bit flips and phase flips can be handled separately.

The price: it stores only **one** logical qubit, using $d^2$ data qubits and $d^2-1$ helper (measure) qubits. For $d = 3$ that is 17
physical qubits for one logical qubit; for $d = 11$ (the largest size of Phase 9) it is 241.

## D. Formal theory

### D.1 Why a family of codes on a grid

**The idea in one sentence (ESTABLISHED).** Put qubits on a grid; give every small square a check; logical operators are then strings
of Paulis that stretch from one side of the grid to the other, and the shortest such string is as long as the grid is wide.

A brief history, at the level of citations (details in §K): Kitaev's *toric code* put the qubits on a grid wrapped around a torus,
so that there are no edges. Bravyi and Kitaev, and independently Freedman and Meyer (recalled, not checked), cut the torus open into a flat
patch with two kinds of **boundary**, which is what hardware can build: the *planar* surface code. Dennis, Kitaev, Landahl and
Preskill analysed it as a quantum memory and estimated its threshold; Fowler and co-authors wrote the standard practical introduction.

**Rotated versus unrotated.** There are two common flat layouts with distance $d$:

| Layout | Data qubits | Checks | Distance-3 example |
|---|---|---|---|
| Unrotated planar code | $d^2 + (d-1)^2 = 2d^2 - 2d + 1$ | $d(d-1)$ of each type | $[[13, 1, 3]]$ |
| **Rotated** surface code (this repository) | $d^2$ | $(d^2-1)/2$ of each type | $[[9, 1, 3]]$ |

(Both rows checked for $d = 3$ and $5$: I built the unrotated code myself in the verification script, found $k = 1$ and, for $d = 3$,
distance 3 by brute force; SIMULATED.) The rotated code uses about half as many data qubits for the same distance. Its name comes from
the picture: draw the unrotated lattice, turn it by 45°, and keep a $d\times d$ diamond-shaped part (ESTABLISHED as a description;
Bombín and Martin-Delgado compare the qubit cost $n/d^2$ of such layouts and report 1 as the optimum for planar surface codes,
abstract-level, §K). Everything from here on is about the rotated code, which is what Stim generates and what the repository uses.

### D.2 The rotated layout for $d = 3$, in the repository's coordinates

The repository (`surface.rotated_layout`) copies the coordinates that Stim gives its generated circuits. With $x$ growing to the right
and **$y$ growing downwards**:

- **Data qubits** sit at odd coordinates $(2c+1,\ 2r+1)$, $0 \le c, r \le d-1$: a $d\times d$ grid. They are listed **row by row from the
  top** (`layout.data`), so data qubit $(2c+1, 2r+1)$ is number $k = r\,d + c$ in every bit vector and Pauli label.
- **Measure qubits** sit at even coordinates $(2i,\ 2j)$, $0 \le i, j \le d$: at the centres of the squares between four data qubits,
  and half-way along the sides.

The rule that decides which even positions get a check, and of which type:

1. **Chessboard.** Position $(2i, 2j)$ is $X$-type if $i + j$ is odd, $Z$-type if $i+j$ is even.
2. **Sides.** On the left and right sides ($i = 0$ or $i = d$) only $Z$-type checks are kept; on the top and bottom ($j = 0$ or $j = d$)
   only $X$-type checks. Corner positions are therefore never used.
3. **Support.** A check acts on those of its four diagonal neighbours $(2i\pm1,\ 2j\pm1)$ that are data qubits: four for a check in
   the interior (a "square" or plaquette), two for a check on a side.

For $d = 3$ this gives (the module docstring's picture; `o` = data qubit, `X`/`Z` = measure qubit of that type):

```
        x =  0   1   2   3   4   5   6
    y = 0            X                         X(2,0) : (1,1) (3,1)
    y = 1        o       o       o             X(4,2) : (3,1) (5,1) (3,3) (5,3)
    y = 2            Z       X       Z         X(2,4) : (1,3) (3,3) (1,5) (3,5)
    y = 3        o       o       o             X(4,6) : (3,5) (5,5)
    y = 4    Z       X       Z
    y = 5        o       o       o             Z(2,2) : (1,1) (3,1) (1,3) (3,3)
    y = 6                    X                 Z(6,2) : (5,1) (5,3)
                                               Z(0,4) : (1,3) (1,5)
                                               Z(4,4) : (3,3) (5,3) (3,5) (5,5)
```

The eight supports were worked out by hand from the rule and agree with `rotated_layout(3)` (verified). The repository's figure
`figures/phase7_layout.png` draws the same layout for $d = 3$ and $5$.

**Stim's qubit numbers.** Stim numbers each qubit as $x + (2d+1)\lfloor y/2\rfloor$ (verified for every qubit of $d = 3, 5, 7$). For $d = 3$:
$(1,1)\to1$, $(2,0)\to2$, $(1,3)\to8$, $(2,2)\to9$, …, $(4,6)\to25$. That is why `circuit.num_qubits` is 26 for a 17-qubit circuit
(Chapter 15 §D.7).

### D.3 $X$- and $Z$-type checks, and why they commute

**Theorem 16.1.** Every $X$-type check of the rotated surface code commutes with every $Z$-type check.

*Proof (DERIVED).* An $X$-type and a $Z$-type Pauli string clash on every qubit where both act, so they commute iff they share an
**even** number of qubits (Chapter 6 §D.5, Theorem 6.2). Take an $X$-type check at $(2i, 2j)$ and a $Z$-type check at $(2i', 2j')$. Their
types differ, so $\Delta i + \Delta j$ is odd, where $\Delta i = i' - i$ and $\Delta j = j' - j$.

- If $|\Delta i| + |\Delta j| = 1$, the checks are **neighbours** across one edge of the data grid. Their corner sets
  $\{(2i\pm1, 2j\pm1)\}$ and $\{(2i'\pm1, 2j'\pm1)\}$ overlap in exactly the two end points of that edge. Both points are data qubits (the
  edge belongs to the grid), so if both checks exist they both contain them: overlap 2.
- If $|\Delta i| + |\Delta j| \ge 3$, the two corner sets are disjoint: overlap 0.

So the overlap is always 0 or 2. $\square$

Two checks of the *same* type always commute (they are both all-$X$ or all-$Z$); diagonal neighbours of the same type share one qubit,
which does no harm. In matrix language (Chapter 13 §D.2): $H_X H_Z^T = 0 \pmod 2$ (verified for $d = 3, 5, 7, 9$).

**How many neighbouring pairs?** Every edge of the $d\times d$ data grid with a check on both sides contributes one pair with overlap 2.
The grid has $2d(d-1)$ edges, of which $4(d-1)$ lie on the outside. Interior edges have a square on both sides: $2(d-1)(d-2)$ pairs.
Half of the $4(d-1)$ outside edges carry a side check, which shares that edge with the square inside it: $2(d-1)$ more. Total

$$
\#\{(X\text{-check}, Z\text{-check}) \text{ sharing two qubits}\} = 2(d-1)(d-2) + 2(d-1) = 2(d-1)^2, \tag{16.1}
$$

8 for $d = 3$ (you can find all eight in the table of D.2), 32 for $d = 5$ (DERIVED; counted by the script for $d = 3, 5, 7, 9$).

**Why each side carries only one type.** Suppose we also put a $Z$-type check in a gap of the top side, say at $(4, 0)$ for $d = 3$, on
$(3,1), (5,1)$. Its neighbour along the side, the $X$-type check $(2,0)$ on $(1,1),(3,1)$, shares just **one** qubit, $(3,1)$: they would
anticommute. The same happens for every excluded side position, for $d = 3, 5, 7$ (verified). So along a side the checks must all have the
same type, and they fill every second gap. The two $X$-type sides (top and bottom) and the two $Z$-type sides (left and right) are the two
kinds of **boundary** mentioned in D.1.

### D.4 Counting: $d^2$ data qubits, $d^2-1$ checks, one logical qubit

**Checks (DERIVED).** There are $(d-1)^2$ interior squares (one per $2\times2$ block of data qubits). Each side has $d-1$ gaps between
neighbouring data qubits, and every second one, $(d-1)/2$, carries a check: $2(d-1)$ side checks in all. Total

$$
(d-1)^2 + 2(d-1) = d^2 - 1 \quad\text{checks}, \qquad \tfrac{d^2-1}{2} \text{ of each type.} \tag{16.2}
$$

(Half of each type: the chessboard gives the squares $\frac{(d-1)^2}{2}$ of each type, because $(d-1)$ is even, and the sides give
$d-1$ of each.) With one measure qubit per check, the patch has $d^2 + (d^2-1) = 2d^2-1$ qubits: 17, 49, 97 for $d = 3, 5, 7$.

**Each data qubit sits in 2, 3 or 4 checks.** Interior qubits are corners of four squares (two of each type); a qubit on a side but not at
a corner is in three checks; a corner qubit is in two (one of each type). For $d = 3$ the table is

```
   2 3 2
   3 4 3        (sum 24 = 4d(d-1): the sum of all check weights, 4(d-1)^2 + 2*2(d-1))
   2 3 2
```

(verified). The same total, $4d(d-1)$, is the number of CNOTs in one round of the syndrome circuit (D.6): 24, 80, 168 for $d = 3, 5, 7$.

**One logical qubit.** By Chapter 11 §D.5, $k = n - (\text{number of independent checks})$. The $X$-type checks are independent of each
other and so are the $Z$-type ones: $\operatorname{rank}_{\mathrm{GF}(2)} H_X = \operatorname{rank} H_Z = (d^2-1)/2$ (computed with my own
row reduction for $d = 3, 5, 7, 9, 11$, SIMULATED; for $d = 3$ also with the repository's `stabilizer.is_independent`). Hence

$$
k = d^2 - (d^2 - 1) = 1 . \tag{16.3}
$$

*Why are the checks independent?* I do not give a general proof here; Exercise 16.10 ⭑ asks for one (hint there). For the sizes the
project uses, the rank computation is a complete check.

### D.5 Logical operators along a row or a column; distance $d$

**The logical operators (DERIVED, verified for $d = 3, 5, 7, 9, 11$).**
- $\bar Z$ = $Z$ on the **top row** of data qubits, $(1,1), (3,1), \dots, (2d-1, 1)$. Every $X$-type check meets a row in 0 or 2 qubits: a
  square meets the two rows it touches in two qubits each, and a top or bottom side check lies entirely in the top or bottom row (2 qubits).
  No $X$-type check sits on the left or right side, where it would meet a row in one qubit. So $\bar Z$ commutes with every check.
- $\bar X$ = $X$ on the **left column**: the same argument with the roles of rows and columns, and $X$ and $Z$, exchanged.
- $\bar X$ and $\bar Z$ share exactly one qubit, $(1,1)$, so they **anticommute**, as the $X$ and $Z$ of one qubit must.
- Neither is a stabilizer: if $\bar Z$ were a product of checks it would commute with $\bar X$ (which commutes with every check).

`surface.logical_labels(layout)` returns exactly these, as strings: for $d = 3$, $\bar X$ = `XIIXIIXII` (qubits 0, 3, 6 = the left column in
row-by-row order) and $\bar Z$ = `ZZZIIIIII`. Stim's `memory_z` circuit reads its observable from the top row's final measurements (verified,
Chapter 15 Exercise 15.9).

**Every row is $\bar Z$, every column is $\bar X$.** The product of all $Z$-type checks between row 0 and row $r$ equals $Z$ on row 0 times $Z$
on row $r$ (verified for all rows and columns, $d \le 11$). So $Z$ on any row is the *same logical operator* as $\bar Z$ (Chapter 11 §D.7:
logical operators that differ by a stabilizer act identically on the code space). A $Z$ string along a **column** is *not* a logical operator: the
top $X$ side check $(2,0)$ meets column $x = 1$ in the single qubit $(1,1)$ and detects it (verified).

**Theorem 16.2 (distance).** Every nontrivial logical operator of the rotated surface code has weight at least $d$; so the code is
$[[d^2, 1, d]]$.

*Proof (DERIVED).* *Step 1: $Z$-type operators.* Let $Z(v)$ be a $Z$-type operator that commutes with every check but is not a stabilizer.
With $k = 1$, the $Z$-type logical classes are only "trivial" and "$\bar Z$" (the classes $\bar X$, $\bar Y$ contain $X$ parts), so $Z(v) = \bar Z
\cdot S$ for a stabilizer $S$, and therefore $Z(v)$ anticommutes with every operator equivalent to $\bar X$. In particular it anticommutes with
$X$ on column $c$, for each of the $d$ columns. Anticommuting with an $X$-type string means sharing an odd number of qubits with it. So $v$ has
**at least one qubit in every column**. The columns are disjoint, so $|v| \ge d$.

*Step 2: $X$-type operators.* The same argument with rows: at least one qubit in every row, weight $\ge d$.

*Step 3: general Paulis.* Write a Pauli as $P = X(a)Z(b)$ (up to phase). For a CSS code, $P$ commutes with all checks iff $X(a)$ commutes with
the $Z$-type checks and $Z(b)$ with the $X$-type checks (Chapter 13 §D.4). If $P$ is a nontrivial logical, $X(a)$ and $Z(b)$ cannot both be
stabilizers, so one of them is a nontrivial logical of one letter, of weight $\ge d$ by Steps 1–2. And $|P| \ge \max(|a|, |b|)$.

The top row has weight exactly $d$, so the distance is $d$. $\square$

**Checks by brute force (SIMULATED).** $d = 3$: all $4^9 = 262{,}144$ Pauli strings with my own symplectic code: the normalizer has
$32\times32 = 1024$ elements (= 4 logical classes × 256 stabilizers, Chapter 11 §D.7), and the lightest nontrivial logical has weight 3.
The repository's `stabilizer.distance` also gives 3. $d = 5$: no one-letter logical of weight $\le 4$ for either letter. (The repository's
own tests do the same: `test_distance_three_over_all_pauli_strings`, `test_distance_is_d_for_one_letter_operators`.)

**Minimum-weight logicals are not only rows.** For $d = 3$ there are exactly **8** weight-3 $Z$-type logical operators (hand count in
Example 16.3, confirmed by the brute force). Only three are rows; the other five are "bent" paths such as $Z$ on $(1,1),(3,1),(5,3)$.
Counting all letters there are 24 weight-3 nontrivial logicals (8 $Z$-type, 8 $X$-type, 8 mixed; computed, not derived). For $d = 5$ the script
finds 52 weight-5 $Z$-type logicals. These numbers matter for decoding: the more minimum-weight logicals there are, the more ways $(d+1)/2$
errors can combine with a wrong correction into a logical error (Chapter 18).

### D.6 The syndrome-extraction circuit and the CNOT order

The code's checks must be **measured**, over and over, by circuits that are themselves noisy. One round of Stim's circuit (printed in
Chapter 15 §D.7) has seven steps:

```
   H on X-type measure qubits | CX layer 1 | CX layer 2 | CX layer 3 | CX layer 4 | H on X-type measure qubits | MR all measure qubits
```

**How one check is measured (DERIVED, verified).**
- *$Z$-type check* (Chapter 8 §D.4): the measure qubit $a$ starts in $\lvert0\rangle$; each data qubit $q$ of the support does CNOT($q\to a$); then
  $a$ is measured. Propagate the measured operator $Z_a$ **backwards** through the round with Chapter 14's rules (CNOT: $Z_t \mapsto Z_cZ_t$):
  it becomes $Z_a\,Z_{q_1}Z_{q_2}Z_{q_3}Z_{q_4}$. At the start $Z_a = +1$ (the qubit is in $\lvert0\rangle$), so the result is the eigenvalue of the
  check $Z_{q_1}\cdots Z_{q_4}$.
- *$X$-type check*: $H$ on $a$, CNOT($a\to q$) for each $q$, $H$ on $a$, measure. Backwards: $Z_a \xrightarrow{H} X_a \xrightarrow{\text{CNOTs}}
  X_a X_{q_1}\cdots X_{q_4} \xrightarrow{H} Z_a X_{q_1}\cdots X_{q_4}$. Again $Z_a = +1$ at the start, so the result is the eigenvalue of $X_{q_1}\cdots
  X_{q_4}$. (This is QFF §4.2's "Hadamards reverse a CNOT" in action. My first hand prediction for this case wrote $X_a$ instead of $Z_a$, forgetting the
  second $H$; the script caught it.)

Both statements were checked for all eight checks of $d = 3$ with Stim's `PauliString.after` on the inverse of the round.

**Four layers, all checks at once.** A CNOT layer can use each qubit only once. Stim's schedule (read from its circuits for $d = 3, 5, 7$ by
`tests/test_surface.py::test_order_of_the_cnots_as_read_from_stim`; offsets $(\Delta x, \Delta y)$ from measure qubit to data qubit, $y$ down):

| Layer | $X$-type checks | $Z$-type checks |
|---|---|---|
| 1 | $(+1,+1)$ lower right | $(+1,+1)$ lower right |
| 2 | $(-1,+1)$ lower left | $(+1,-1)$ upper right |
| 3 | $(+1,-1)$ upper right | $(-1,+1)$ lower left |
| 4 | $(-1,-1)$ upper left | $(-1,-1)$ upper left |

Drawn as paths, the $X$-type order traces a "Z" shape and the $Z$-type order an "N" shape:

```
   X-type check:  4 . 3        Z-type check:  4 . 2         (numbers = layer in which the CNOT to that corner happens)
                  . X .                       . Z .
                  2 . 1                       3 . 1
```

Two rules must hold, and Stim's schedule satisfies both (verified for $d = 3, 5, 7$):

*Rule 1: no collisions (DERIVED).* In a layer where all $X$-type checks use offset $o_X$ and all $Z$-type checks $o_Z$, an $X$-type check at $c$ and
a $Z$-type check at $c'$ reach the same data qubit iff $c' - c = o_X - o_Z$. The components of $o_X - o_Z$ are $0$ or $\pm2$, and the positions
of two checks of opposite type differ by $(2\Delta i, 2\Delta j)$ with $\Delta i + \Delta j$ odd; the only such vectors with components in $\{0, \pm2\}$ are
$(\pm2, 0)$ and $(0, \pm2)$, which arise exactly when $o_X$ and $o_Z$ differ in one component. So a layer is collision-free iff $o_Z = \pm o_X$. Stim's layers: equal, opposite, opposite, equal.

*Rule 2: consistent interleaving (DERIVED, verified).* An $X$-type check (measure qubit $a$) and a neighbouring $Z$-type check (measure qubit $b$)
share two data qubits $q_1, q_2$. On each shared qubit there are two CNOTs, $a\to q$ and $q\to b$, and they do **not** commute:

$$
\text{CNOT}(q\to b)\,\text{CNOT}(a\to q) = \text{CNOT}(a\to q)\,\text{CNOT}(q\to b)\,\text{CNOT}(a\to b) \tag{16.4}
$$

(operators written right to left: on the left, $a\to q$ happens first; verified with Stim tableaux). So swapping the order on one shared qubit costs an
extra CNOT($a\to b$). That extra gate commutes with every CNOT $a\to q$ and $q\to b$, and two of them cancel. Conclusion: the circuit measures both checks
correctly iff, on the two shared qubits, the $X$-type check acts first on **both** or second on **both**. If the orders disagree, one CNOT($a\to b$)
survives. It copies the $Z$-basis value of the $X$-type measure qubit, which is random mid-round, onto the $Z$-type result, and the detectors become coin
flips. *Check:* reversing the $Z$-type order (layer offsets $(-1,-1), (+1,-1), (-1,+1), (+1,+1)$, which still obeys Rule 1) breaks Rule 2. Stim then
refuses to build an error model ("non-deterministic detectors"), and in a **noiseless** run all 24 detectors of $d = 3$, $r = 3$ fire with rate
0.486–0.516 in 4,000 shots (SIMULATED).

**Hook errors: why the order also matters for the distance.** A fault on a measure qubit *during* the round spreads to the data qubits that this check
still has to visit (Chapter 6 §D.7, Application 1; Chapter 8 §D.4 for the three-qubit case):
- an $X$ error on an $X$-type measure qubit after layer $k$ is copied (control → target) onto the data qubits of layers $k+1, \dots, 4$;
- a $Z$ error on a $Z$-type measure qubit after layer $k$ is copied backwards (target → control) onto the data qubits of layers $k+1, \dots, 4$.

(Both verified with `PauliString.after` for every weight-4 check of $d = 3, 5$.) After layer 3 this is one data qubit, an ordinary single error. After
layer 1 it is three, which equals the check itself times one qubit, so again effectively one error. **After layer 2 it is two data qubits**: a single fault
that acts like a weight-2 data error. With Stim's order:

```
   X-type check, X fault after layer 2:   X X   <- upper right + upper left: a pair in one ROW
                                          . .
   Z-type check, Z fault after layer 2:   Z .   <- lower left + upper left: a pair in one COLUMN
                                          Z .
```

Now use Theorem 16.2's argument. An $X$-type logical (which breaks a $Z$-basis memory) must contain at least one qubit in **every row**. A horizontal hook
pair lies in one row, so it helps no more than a single error: you still need $d$ faults. Likewise a vertical $Z$ hook pair helps a $Z$-type logical
(which needs a qubit in every column) no more than a single error. **Stim's order points every hook "across" the logical operator it could help build.**

Had the $X$-type checks used the $Z$-type order (the hook pair in a column), $(d+1)/2$ hook faults could cover a whole column, so the fault distance of the
$Z$-basis memory would drop to $(d+1)/2$. This was tested in companion session 3 (open question A10, `verification/investigate_a10_cnot_order.py`, SIMULATED with
Stim's own searches): with Stim's order the fault distance is $d$ for $d = 3, 5, 7$ in both bases; with the "bad $X$ order" the $Z$-basis memory drops to 2, 3, 4 =
$(d+1)/2$, while the $X$-basis memory keeps distance $d$, exactly as the argument predicts. In a small illustration (no pass rule) at $p = 0.001$ and $d$ rounds,
the bad order raised PyMatching's failure count about tenfold (146 → 1544 of 200,000 shots at $d = 3$; 21 → 232 at $d = 5$).

*Scope of the argument.* The row/column argument covers data errors and hook errors. That *no* combination of fewer than $d$ circuit faults of *any* kind
causes an undetected logical error rests on Stim's searches (graph-like for $d = 3, 5, 7$; with hyperedges for $d = 3, 5$), not on a proof here.

**The first round prepares the code state.** The data qubits start in $\lvert0\cdots0\rangle$. That state is a $+1$ eigenstate of every $Z$-type check and of
$\bar Z$, but not of the $X$-type checks. Measuring the checks in round 1 projects it into the code space (Chapter 6, Example 6.3, did this for one $Z_0Z_1$
measurement): after the round, every $Z$-type check is $+1$, every $X$-type check equals $(-1)^{\text{its result}}$, and $\bar Z = +1$ (verified with Stim's
tableau simulator, 12 seeds). The $X$-type results are uniformly random: all 16 patterns of the four $X$-type results of $d = 3$ appeared, 962 to 1058 times
each in 16,000 shots (SIMULATED; by Chapter 14 §D.5 the records of a Clifford circuit are uniform over the possible ones, here all 16, so each has probability $1/16$). So the encoder of the surface code is just "reset and measure
once". The random signs are harmless because later rounds only *compare* with them (Chapter 17).

### D.7 What Phase 7 checked, and what it did not

`tests/test_surface.py` is organised in parts A–G. The parts that belong to this chapter:

| Part | What is checked | Example test |
|---|---|---|
| A | Hand-derived counts ($d^2$, $d^2-1$, $r(d^2-1)$, …) equal Stim's circuit; Stim's numbering with gaps | `test_stim_circuit_has_the_derived_counts`, `test_stim_numbers_qubits_on_a_grid_with_gaps` |
| B | The layout is a valid code: check counts, the $d = 3$ layout by hand, commutation, independence, $k = 1$, logical operators, every row/column equivalent, distance | `test_layout_d3_by_hand`, `test_layout_checks_commute_are_independent_and_store_one_qubit`, `test_every_row_is_the_same_logical_z_and_every_column_the_same_logical_x` |
| C | Stim's circuit measures exactly these checks; the CNOT order (observed); measured bits equal the check operators on the simulated state | `test_checks_read_from_stim_equal_our_layout`, `test_order_of_the_cnots_as_read_from_stim`, `test_measured_bits_equal_the_check_operators_on_the_simulated_state` |
| D | No noise, no detection events; Stim's shortest graph-like logical error has $d$ faults | `test_noiseless_run_has_no_detection_events`, `test_stim_finds_no_undetected_logical_error_from_fewer_than_d_errors` |

Parts E–G (single errors, exact detection probabilities, sampled counts) belong to Chapter 17. This chapter's script re-ran the cheap ones independently:
`checks_from_circuit` equals the layout for $d = 3, 5$ in both bases, and `shortest_graphlike_error` has length $d$ for $d = 3, 5$ in both bases.

**What is not checked by the repository.**
- *Distance for $d = 7$ and larger* rests on the proof of Theorem 16.2, which the repository's study note does not give, and on Stim's searches. The repository's
  own brute force stops at $d = 5$ (one-letter operators).
- *Fault distance with hyperedges* (faults firing more than two detectors) is not searched by the repository; the companion's A10 script did it for $d = 3, 5$.
- *Why Stim's order is good* was "recalled from the literature, UNVERIFIED" in `docs/study/phase7.md`; the A10 investigation and D.6 now support it (open questions,
  proposal C2 of session 3).

## E. Worked examples

### Example 16.1 (introductory): syndromes on the $d = 3$ layout

*Question.* Which checks detect $X$ on the centre qubit $(3,3)$? $Z$ on it? $Y$ on it?

*Answer.* $X$ errors are seen by $Z$-type checks containing the qubit ((12.5): $s = H_Z x_e$ for the $Z$ part of the syndrome). From the table of D.2, $(3,3)$ is
in $Z(2,2)$ and $Z(4,4)$: those two fire. $Z$ errors are seen by $X$-type checks containing it: $X(4,2)$ and $X(2,4)$. $Y = iXZ$ has both parts, so all four
fire. (Verified.)

### Example 16.2 (introductory): why distance 3 corrects only one error

*Question.* Find the $Z$-type syndrome of $X_{(1,1)}X_{(1,3)}$ and of $X_{(1,5)}$.

*Answer.* $(1,1)$ is in $Z(2,2)$ only; $(1,3)$ is in $Z(2,2)$ and $Z(0,4)$; together $Z(2,2)$ fires twice and cancels: syndrome $\{Z(0,4)\}$. And $(1,5)$ is in
$Z(0,4)$ only (the bottom side has no $Z$-type checks): syndrome $\{Z(0,4)\}$ as well (verified). A decoder that picks the lightest explanation answers
$X_{(1,5)}$ in both cases. For the weight-2 error, the residual is $X_{(1,1)}X_{(1,3)}X_{(1,5)} = \bar X$: a logical error. This is the general rule
"distance $d$ corrects $\lfloor (d-1)/2\rfloor$ errors" seen on the grid.

### Example 16.3 (project-related): all lightest $Z$ logicals of $d = 3$

*Question.* How many weight-3 $Z$-type logical operators does the $d = 3$ code have?

*Answer.* By Step 1 of Theorem 16.2, such an operator has **exactly one** qubit in each column. Call the rows of the chosen qubits in columns 0, 1, 2 $(r_0, r_1, r_2)$, with
$r = 0, 1, 2$ from the top. Now impose the four $X$-type checks (even overlap):
- $X(2,0)$ on $(1,1),(3,1)$: $r_0 = 0 \iff r_1 = 0$;
- $X(4,6)$ on $(3,5),(5,5)$: $r_1 = 2 \iff r_2 = 2$;
- $X(4,2)$ on rows 0–1 of columns 1–2: $[r_1 \le 1] = [r_2 \le 1]$, the same condition as $X(4,6)$;
- $X(2,4)$ on rows 1–2 of columns 0–1: the same condition as $X(2,0)$.

Count: $r_1 = 0$ forces $r_0 = 0$ and allows $r_2 \in \{0, 1\}$: 2. $r_1 = 1$: $r_0 \in\{1,2\}$, $r_2 \in \{0,1\}$: 4. $r_1 = 2$: $r_0 \in \{1,2\}$, $r_2 = 2$: 2. **Total 8.**
Each has odd overlap with every column, so each anticommutes with $\bar X$ and is a nontrivial logical. The brute force over all $2^9$ $Z$-type strings finds exactly
these eight (verified): the three rows and five bent paths such as $(1,3),(3,3),(5,1)$.

### Example 16.4 (project-related): the sizes of a distance-5 patch

*Question.* For $d = 5$: how many checks of each type and weight, qubits, and CNOTs per round?

*Answer.* By (16.2): $(d-1)^2 = 16$ squares, 8 of each type, and $2(d-1) = 8$ side checks, 4 of each type: 12 + 12 = 24 checks, 24 measure qubits, 49 qubits in all. CNOTs
per round = sum of the weights = $4\cdot16 + 2\cdot8 = 80 = 4d(d-1)$. (Verified with `rotated_layout(5)` and Stim's circuit.)

## F. Visual summary

```
  LAYOUT (d=3, y down)            RULES                                   NUMBERS (odd d)
        X                         data (odd,odd), measure (even,even)      d^2 data, d^2-1 checks, (d^2-1)/2 per type
    o   o   o                     X-type iff i+j odd (position (2i,2j))    2d^2-1 qubits; k = 1        (16.2), (16.3)
      Z   X   Z                   sides: top/bottom X only, left/right Z   X/Z pairs sharing 2: 2(d-1)^2   (16.1)
    o   o   o                     support = data corners                   CNOTs per round: 4d(d-1)
  Z   X   Z
    o   o   o                     Zbar = Z on a ROW (top row in the code)  distance d: a Z logical needs a qubit in
        X                         Xbar = X on a COLUMN (left column)        every column (each column ~ Xbar)
  SYNDROME CIRCUIT   H | CX x4 | H | MR       Z-check: data -> ancilla;  X-check: H, ancilla -> data, H
     order X: LR LL UR UL ("Z")   order Z: LR UR LL UL ("N")   layers collision-free iff oZ = +-oX
     shared qubits of an X/Z pair must be visited in the same relative order, else detectors become random   (16.4)
     hook after layer 2: X-type -> row pair, Z-type -> column pair = across the logical  => fault distance d (not (d+1)/2)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Layout, coordinates, the three placement rules | `surface.rotated_layout`, `surface.Layout` in `src/qec/surface.py` | module docstring draws $d = 3$ |
| $H_X$, $H_Z$ (rows in the order of the checks, columns in `layout.data` order) | `surface.parity_matrices` | used by Phase 8 decoders (Chapter 18) |
| $\bar X$ (left column), $\bar Z$ (top row) as labels | `surface.logical_labels` | |
| The $d = 3$ code with the full lookup table of Phase 4 | `surface.stabilizer_code` (refuses $d \neq 3$) | built from `stabilizer.css_stabilizers` |
| Generated circuit, checks read back from its CNOTs | `surface.memory_circuit`, `surface.checks_from_circuit`, `surface.qubit_coordinates` | Chapter 15 §D.7 |
| Sizes | `surface.expected_counts`, `surface.circuit_counts` | Chapter 17 §D.3 |
| Tests | `tests/test_surface.py` parts A–D (D.7 above) | |
| Study note, figure | `docs/study/phase7.md`, `figures/phase7_layout.png` | |
| CNOT-order investigation | `docs/learning_companion/verification/investigate_a10_cnot_order.py` | companion, session 3 |

**Annotated excerpt** (`surface.rotated_layout`, the whole placement rule in six lines):

```python
for j in range(d + 1):
    for i in range(d + 1):
        is_x = (i + j) % 2 == 1               # chessboard colouring             (rule 1)
        if is_x and i in (0, d):              # left and right sides: Z checks only  (rule 2)
            continue
        if not is_x and j in (0, d):          # top and bottom sides: X checks only  (rule 2)
            continue
        corners = [(2 * i + dx, 2 * j + dy) for dy in (-1, 1) for dx in (-1, 1)]
        support = tuple(corner for corner in corners if corner in is_data)   # (rule 3)
```

Algorithmic purpose: produce, for each check, its support. Scientific purpose: the repository builds its *own* description of the code and then tests that Stim's
generated circuit measures exactly these checks (`checks_from_circuit`, part C of the tests). The decoders of Phase 8 use `parity_matrices`, and the
simulations of Phases 7–10 use Stim's circuit. That test is what makes the two consistent.

## H. Common misconceptions

1. **"The surface code has $2d^2$ data qubits."** That is roughly the *unrotated* code; the rotated code has $d^2$ data and $d^2-1$ measure qubits (D.1, D.4).
2. **"Checks commute because they are far apart."** Neighbouring checks of opposite type *overlap*, in exactly two qubits; that evenness is the reason (D.3).
3. **"Any arrangement of check types on the sides works."** Mixing types along a side creates an anticommuting pair (D.3).
4. **"$\bar Z$ is the top row."** $\bar Z$ is a whole class: any row, and bent paths, are equivalent (D.5, Example 16.3). The top row is the representative the
   repository and Stim happen to use.
5. **"A $Z$ string along a column is also a logical $Z$."** It is detected by the side checks; $Z$ logicals run left–right, $X$ logicals top–bottom (D.5).
6. **"Distance $d$ for the code means fault distance $d$ for the circuit."** Only if the CNOT order makes hook errors harmless; a bad order gives $(d+1)/2$ (D.6, A10).
7. **"Any CNOT order is fine as long as no qubit is used twice per layer."** The order must also be consistent on shared qubits, or the checks are not measured
   at all (D.6, Rule 2).
8. **"The first round's $X$-type results are errors."** They are fair coins even without noise; measuring them is what prepares the code state (D.6).
9. **"`num_qubits` = 26 means 26 qubits."** Stim's numbering has gaps; 17 are used for $d = 3$ (D.2).

## I. Exercises

Solutions: [solutions/ch16_solutions.md](solutions/ch16_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**16.1** Draw the $d = 3$ layout from the three rules of D.2 without looking at the picture. Label every check with its type and support.

**16.2** Why can the surface code's distance be increased while the Steane code's cannot? What stays the same about each check when $d$ grows?

**16.3** Explain in two sentences why $Z$ along a column is not a logical operator but $Z$ along a row is.

### Mathematical and computational

**16.4** For $d = 7$: compute the numbers of data qubits, measure qubits, square and side checks of each type, $X/Z$ pairs sharing two qubits (16.1), and CNOTs per
round.

**16.5** Prove that $Z$ on row $r$ equals $Z$ on row 0 times a product of $Z$-type checks. Which checks? (Do it for $d = 3$, $r = 1$ first.)

**16.6** (a) Redo Example 16.3 for the $X$-type logicals of $d = 3$. (b) Without enumerating, explain why $d = 5$ must have more than five weight-5 $Z$-type logicals.
(The script finds 52.)

**16.7** Prove the collision rule of D.6: a layer with offsets $o_X$, $o_Z$ is collision-free iff $o_Z = \pm o_X$.

**16.8** Show that $d^2/(2d^2 - 2d + 1) \to 1/2$ as $d\to\infty$, and evaluate it for $d = 3, 5, 25$. What does it say about the rotated and unrotated layouts?

**16.9** Verify identity (16.4) on the computational basis states $\lvert a, q, b\rangle$. Then explain why two swaps cancel.

**16.10** ⭑ Prove that the $(d^2-1)/2$ $Z$-type checks are independent. *(Hint below.)*

### Project-related

**16.11** Using `surface.rotated_layout`, `surface.parity_matrices` and (12.5), write a function that returns the set of checks fired by a given Pauli label on the $d = 3$ code,
and reproduce Examples 16.1 and 16.2. Then check it against `surface.stabilizer_code(3)`.

**16.12** Read `tests/test_surface.py::test_order_of_the_cnots_as_read_from_stim`. Explain in your own words what it checks and why the comment says "OBSERVED, not
predicted".

### Substantial independent exercise

**16.13** *Your own bad schedule.* Write a function that rebuilds the noiseless `memory_circuit(3, 3)` with a CNOT order of your choice (keep every other instruction).
*Acceptance criteria*, fixed before running: (a) with Stim's order your rebuild equals Stim's noiseless circuit exactly (watch out: `stim.Circuit.append` merges
consecutive `CX` lines unless a `TICK` separates them); (b) for an order that obeys Rule 1 but breaks Rule 2, Stim's `detector_error_model()` raises an error and a
noiseless run fires detectors; (c) for an order that obeys both rules but puts the $X$-type hook pair in a column, `shortest_graphlike_error()` of the noisy circuit
($p = 0.001$, 3 rounds, $Z$ basis) has length 2; (d) you explain each result with D.6. Compare with the companion's `investigate_a10_cnot_order.py` only afterwards.

### Hints

- 16.1: rule 2 removes the four corners and half of the side positions.
- 16.2: count qubits per check, and ask what limits the distance.
- 16.3: count the overlap of each with the top $X$-type side check.
- 16.4: (16.1), (16.2) and $4d(d-1)$.
- 16.5: multiply the $Z$-type checks whose squares lie between the two rows, including the side checks on the left and right.
- 16.6: (a) swap rows and columns. (b) Rows are five; can a weight-5 path bend once, like the $d = 3$ ones?
- 16.7: what vectors separate an $X$-type and a $Z$-type check?
- 16.8: divide numerator and denominator by $d^2$.
- 16.9: track $(a, q, b) \mapsto$ ? on both sides.
- 16.10: suppose a nonempty set $S$ of $Z$-type checks multiplies to $I$. Take a check of $S$ in the top-most row that $S$ uses, and look at its two upper corners.
  Which other $Z$-type check could contain such a corner?
- 16.11: the $Z$ part of the syndrome is $H_Z x_e$, the $X$ part $H_X z_e$.
- 16.12: compare with how the A10 prediction in the companion was written *before* running.
- 16.13: start from the `reorder` function idea in `verify_ch16.py`, but write your own.

## J. Chapter summary

**Main concepts.**
- The rotated surface code puts $d^2$ data qubits on a grid; each of its $d^2-1$ checks acts on 2 or 4 neighbouring qubits; $X$- and $Z$-type checks alternate like
  a chessboard, and each side of the patch carries one type.
- Opposite-type checks overlap in 0 or 2 qubits, so all checks commute; the checks are independent, so $k = 1$.
- $\bar Z$ runs along a row and $\bar X$ along a column; any nontrivial logical must cross every column (or row), so the distance is $d$.
- One round of four CNOT layers measures every check; the order must avoid collisions and interleave consistently. With Stim's order the dangerous hook faults lie
  across the logical operators, which keeps the circuit's fault distance at $d$.
- The first noiseless round projects $\lvert0\cdots0\rangle$ into the code space, with random $X$-type signs.

**Important formulas.** (16.1) $2(d-1)^2$ overlapping pairs · (16.2) $d^2-1$ checks · (16.3) $k = 1$ · Theorem 16.2: $[[d^2, 1, d]]$ · (16.4) the CNOT swap identity.

**Key conclusions.** The repository uses this code because it is local, scalable and CSS; it trusts Stim's circuit because its own description of the code and the
checks read back from Stim's CNOTs agree, and because Stim's searches find fault distance $d$.

**Connections.** Chapter 17 repeats the round $r$ times and turns the results into detection events; Chapter 18 decodes $X$ and $Z$ errors separately with
`parity_matrices`; Chapter 19 matches detection events; Chapter 20 adds Stim's four noise settings; Chapters 22–23 ask whether the failure rate falls with $d$.

**Readiness checklist.**
- [ ] I can draw the $d = 3$ code from its rules and list every support.
- [ ] I can prove that the checks commute and count them for any $d$.
- [ ] I can give $\bar X$, $\bar Z$ and prove the distance is $d$.
- [ ] I can explain the four CNOT layers, the two ordering rules and what a hook error is.
- [ ] I can say which tests check which property, and what is not checked.

**Next:** Chapter 17, repeated rounds and detection events.

## K. References

- A. Yu. Kitaev, "Fault-tolerant quantum computation by anyons", *Annals of Physics* **303**, 2–30 (2003), doi:10.1016/S0003-4916(02)00018-0,
  arXiv:quant-ph/9707021 (citation verified in session 5 against the arXiv record). The toric code.
- S. B. Bravyi, A. Yu. Kitaev, "Quantum codes on a lattice with boundary", arXiv:quant-ph/9811052 (1998) (arXiv record verified in session 5; journal version not
  checked). Planar codes with two kinds of boundary. The parallel work by Freedman and Meyer is recalled only, UNVERIFIED.
- E. Dennis, A. Kitaev, A. Landahl, J. Preskill, "Topological quantum memory", *J. Math. Phys.* **43**, 4452–4505 (2002), doi:10.1063/1.1499754,
  arXiv:quant-ph/0110143 (journal reference verified in session 5). Surface codes as a quantum memory; repeated measurement; thresholds (Chapter 17).
- A. G. Fowler, M. Mariantoni, J. M. Martinis, A. N. Cleland, "Surface codes: Towards practical large-scale quantum computation", *Phys. Rev. A* **86**, 032324 (2012),
  doi:10.1103/PhysRevA.86.032324, arXiv:1208.0928 (journal reference verified in session 5). Practical introduction; syndrome circuits.
- H. Bombín, M. A. Martin-Delgado, "Optimal resources for topological two-dimensional stabilizer codes: Comparative study", *Phys. Rev. A* **76**, 012305 (2007),
  arXiv:quant-ph/0703272 (verified in session 5 via the arXiv journal-reference field). Its abstract reports a qubit cost $n/d^2$ of 1 as optimal for planar surface
  codes (typical: 2); that this is the rotated layout of D.1 is my reading, UNVERIFIED.
- Y. Tomita, K. M. Svore, "Low-distance surface codes under realistic quantum noise", *Phys. Rev. A* **90**, 062320 (2014), doi:10.1103/PhysRevA.90.062320,
  arXiv:1404.3747 (citation verified in session 5). Compares 25-, 17- and 13-qubit distance-3 layouts. That it discusses the hook-avoiding CNOT order is recalled,
  UNVERIFIED; the companion's evidence for that order is its own Stim check (A10), not this paper.
- Stim 1.16.0 (`stim.Circuit.generated`, `PauliString.after`, `shortest_graphlike_error`), run in the project environment.
- Repository: `src/qec/surface.py`, `tests/test_surface.py`, `docs/study/phase7.md`.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch16.py` (65 checks, all PASS on 2026-11-25; deterministic, about 1 s; output saved next to the
script). The script was written before the text. Hand predictions that held: the $d = 3$ supports; Stim's numbering; (16.1) for $d = 3$–9; the side-type argument;
(16.2), (16.3) for $d = 3$–11; the degree table; $[[13,1,3]]$ for the unrotated code; the logical operators and their equivalences; the count of 8 weight-3 $Z$
logicals and the list itself; Example 16.2; the CNOT layers, Rule 1, Rule 2 for Stim's order and both A10 variants; the inconsistent order's random detectors; the
hook shapes; the first-round state. Wrong at first, corrected after re-deriving: (1) the backward image of $Z_a$ for an $X$-type check (I wrote $X_a X_{\text{supp}}$;
it is $Z_a X_{\text{supp}}$, because the round has two $H$ gates); (2) a bug in my own check, not in a prediction: comparing circuit texts without `TICK`s failed
because Stim merges consecutive `CX` lines; the rebuild equals Stim's circuit exactly once the `TICK`s are kept.

| Item | How checked | Result |
|---|---|---|
| D.2 supports, data order, Stim numbering ($d = 3, 5, 7$) | `rotated_layout`, Stim coordinates | PASS |
| D.3 overlaps 0/2, (16.1), $H_XH_Z^T = 0$, excluded side checks | enumeration, $d$ up to 9 | PASS |
| D.4 (16.2), ranks, $k = 1$ ($d$ up to 11), degrees, repository `stabilizer` route, unrotated planar code | own GF(2) rank, brute force | PASS |
| D.5 logicals, equivalences, Theorem 16.2 by brute force ($d = 3$ all Paulis; $d = 5$ one letter), Example 16.3 list | own symplectic code | PASS |
| D.6 layers, Rules 1–2, identity (16.4), rebuild = Stim, inconsistent order, backward images, hooks ($d = 3, 5$), first-round state and uniform $X$ results | Stim tableaux, `PauliString.after`, sampling | PASS |
| D.7 `checks_from_circuit`, `shortest_graphlike_error` = $d$ ($d = 3, 5$, both bases), observable = top row | Stim | PASS |
| Exercises 16.4, 16.5 (band products), 16.6 (52; the bent path of (b)), 16.8, 16.11 (stabilizer order), Example 16.1 ($Y$) | enumeration | PASS |
| Theorems 16.1–16.2, (16.1)–(16.4), Rules 1–2, the hook argument | by hand | DERIVED |
| Fault distance $d$ of Stim's circuits; $(d+1)/2$ for the bad order | `investigate_a10_cnot_order.py` (session 3) | SIMULATED |
