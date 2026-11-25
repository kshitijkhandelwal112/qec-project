# Solutions to Chapter 16 exercises

*Back to [the chapter](../ch16_rotated_surface_code.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch16.py` unless marked "by hand". Try each exercise before reading its solution.*

**16.1** From the rules: positions $(2i,2j)$, $0\le i,j\le 3$; $X$-type iff $i+j$ odd; drop $X$-type positions with $i \in\{0,3\}$ and $Z$-type positions with
$j\in\{0,3\}$ (this removes all four corners). What is left: $X$ at $(2,0), (4,2), (2,4), (4,6)$ and $Z$ at $(2,2), (6,2), (0,4), (4,4)$, with the supports in the table of
D.2: weight 4 for the four squares $(2,2), (4,2), (2,4), (4,4)$, weight 2 for the four side checks. If your picture has a check at a corner, or a $Z$ check on
the top side, re-apply rule 2.

**16.2** The Steane code is one fixed code built from one classical code; nothing in it has a size to turn up. The surface code is a family: for each odd $d$ the same three
rules give a code, and its distance is the side length (Theorem 16.2). What stays the same as $d$ grows: every check acts on at most four qubits, all neighbours on the grid,
so the circuit that measures a check does not get harder.

**16.3** An $X$-type side check on the top meets a $Z$ *column* in one qubit, so it anticommutes and detects it. Every $X$-type check meets a $Z$ *row* in 0 or 2 qubits (there are
no $X$-type checks on the left and right sides), so a row commutes with all checks; and it is not a stabilizer because it anticommutes with $\bar X$.

**16.4** $d = 7$: 49 data qubits, 48 measure qubits (97 in all); $(d-1)^2 = 36$ squares, 18 of each type; $2(d-1) = 12$ side checks, 6 of each type; so 24 checks of each type.
Pairs sharing two qubits: $2(d-1)^2 = 72$. CNOTs per round: $4d(d-1) = 168$ ($= 4\cdot36 + 2\cdot12$). All verified.

**16.5** Call "band $j$" ($1\le j\le d-1$) the strip between data rows $j-1$ and $j$. Its $Z$-type positions $(2i, 2j)$ have $i \equiv j \pmod 2$; together with the side check
at the left or right end (if the parity puts one there), their supports cover each of the $2d$ qubits of rows $j-1$ and $j$ exactly once. So the product of the $Z$-type
checks of band $j$ is $Z(\text{row } j-1)\,Z(\text{row } j)$. Multiplying bands $1,\dots,r$, every inner row appears twice and cancels: $Z(\text{row }0)\,Z(\text{row }r)$.
*$d = 3$, $r = 1$:* band 1 has $Z(2,2)$ on $(1,1),(3,1),(1,3),(3,3)$ and $Z(6,2)$ on $(5,1),(5,3)$; their product is $Z$ on rows 0 and 1 (by hand; the general statement is
verified for $d\le 11$).

**16.6** (a) An $X$-type weight-3 logical has exactly one qubit in each **row**; call their columns $(c_0, c_1, c_2)$ for rows 0, 1, 2. The $Z$-type checks give:
$Z(6,2)$ on $(5,1),(5,3)$: $c_0 = 2 \iff c_1 = 2$; $Z(0,4)$ on $(1,3),(1,5)$: $c_1 = 0 \iff c_2 = 0$; the two squares repeat these. Count: $c_1 = 0$: $c_2 = 0$, $c_0\in\{0,1\}$: 2;
$c_1 = 1$: $c_0 \in\{0,1\}$, $c_2\in\{1,2\}$: 4; $c_1 = 2$: $c_0 = 2$, $c_2\in\{1,2\}$: 2. Total **8**, as the brute force finds.
(b) Take a row and a weight-2 side check of type $Z$ (left or right side) that has exactly one of its qubits on that row. Their product still has weight $d$, is still
equivalent to $\bar Z$ (it differs by a stabilizer), and is not a row. For $d = 5$, e.g., the top row times $Z(10,2)$ on $(9,1),(9,3)$ gives $Z$ on $(1,1),(3,1),(5,1),(7,1),(9,3)$.
So there are more than five weight-5 $Z$ logicals. (For $d = 3$ the same move gives the bent path $(1,1),(3,1),(5,3)$ of Example 16.3.) The script counts 52 for $d = 5$.

**16.7** In a layer, an $X$-type check at $c$ uses data qubit $c + o_X$ and a $Z$-type check at $c'$ uses $c' + o_Z$. They collide iff $c' - c = o_X - o_Z$. Each component of $o_X - o_Z$ is
$0$ or $\pm 2$. Two checks of opposite type sit at $c = (2i, 2j)$, $c' = (2i', 2j')$ with $(i'-i) + (j'-j)$ odd, so $c' - c$ has components that are multiples of 2 with an odd
sum of halves; among the vectors with components in $\{0,\pm2\}$ only $(\pm2, 0)$ and $(0,\pm2)$ qualify. Such a difference $o_X - o_Z$ occurs iff $o_X$ and $o_Z$ agree in one
component and are opposite in the other. The remaining cases are $o_Z = o_X$ (difference 0) and $o_Z = -o_X$ (difference $(\pm2,\pm2)$, both components nonzero, so the sum of
halves is even): no collision. So collision-free iff $o_Z = \pm o_X$.

**16.8** $\dfrac{d^2}{2d^2 - 2d + 1} = \dfrac{1}{2 - 2/d + 1/d^2} \to \dfrac12$. Values: $9/13 = 0.692$, $25/41 = 0.610$, $625/1201 = 0.520$. For large $d$ the rotated layout needs
about half the data qubits of the unrotated one for the same distance. Counting measure qubits too: rotated $2d^2-1$, unrotated $(2d^2-2d+1) + 2d(d-1) = (2d-1)^2$, again a
ratio tending to $1/2$. For $d = 3$ these are 17 and 25 qubits, two of the three layout sizes compared by Tomita and Svore (§K) (by hand).

**16.9** On $\lvert a, q, b\rangle$: left side, CNOT($a\to q$) first gives $\lvert a, q\oplus a, b\rangle$, then CNOT($q\to b$) gives $\lvert a, q\oplus a, b\oplus q\oplus a\rangle$. Right side,
CNOT($a\to b$) first: $\lvert a, q, b\oplus a\rangle$; CNOT($q\to b$): $\lvert a, q, b\oplus a\oplus q\rangle$; CNOT($a\to q$): $\lvert a, q\oplus a, b\oplus a\oplus q\rangle$. Equal for all
eight basis states, so the two unitaries are equal (by hand; verified with Stim tableaux). *Two swaps:* each leaves an extra CNOT($a\to b$). CNOT($a\to b$) commutes with every
CNOT that has $a$ as its control (same control) and every CNOT that has $b$ as its target (same target), and inside the CNOT layers $a$ and $b$ take part in no other kind of
gate. So the two extra gates can be moved next to each other, and CNOT$^2 = I$.

**16.10** ⭑ Suppose a nonempty set $S$ of $Z$-type checks has product $I$, i.e. every data qubit is covered an even number of times by $S$. Take a check $(2i, 2j) \in S$ whose row
index $j$ is the smallest among the checks of $S$. ($j \ge 1$, because $Z$-type checks are never on the top side.) Its two upper corners are $(2i\pm1, 2j-1)$; at least one of them
is a data qubit (if $i = 0$, take $(1, 2j-1)$; if $i = d$, take $(2d-1, 2j-1)$; otherwise either). A corner $(2i-1, 2j-1)$ lies in the four positions $(i-1, j-1), (i, j-1),
(i-1, j), (i, j)$; the $Z$-type ones are those with the parity of $i + j$, namely $(i, j)$ and $(i-1, j-1)$. The second has row index $j-1 < j$, so it is not in $S$. (The upper
right corner works the same with $(i+1, j-1)$.) So this corner is covered exactly once by $S$, a contradiction. Hence no nonempty subset multiplies to $I$: the $(d^2-1)/2$ $Z$-type
checks are independent. The $X$-type checks: the same argument with columns, using a check of $S$ with the smallest column index and its two left corners. (By hand; consistent with
the rank computations for $d\le 11$.)

**16.11** Outline: build `hx, hz = surface.parity_matrices(layout)`; for a label, set `x[k] = 1` where the letter is `X` or `Y` and `z[k] = 1` where it is `Z` or `Y` (qubit $k$ in
`layout.data` order); the fired $Z$-type checks are the rows of `hz @ x % 2` equal to 1, the $X$-type checks the rows of `hx @ z % 2`. Expected: `IIIIXIIII` (centre) fires $Z(2,2), Z(4,4)$;
`IIIIZIIII` fires $X(4,2), X(2,4)$; `XIIXIIIII` and `IIIIIIXII` both fire only $Z(0,4)$. To compare with `surface.stabilizer_code(3)`, map your check order to the order of its
stabilizer list: it is built by `stabilizer.css_stabilizers` from `parity_matrices`, the $X$-type rows first, then the $Z$-type rows (verified).

**16.12** The test reads the four CNOT layers of Stim's first round and checks that every $X$-type (and every $Z$-type) measure qubit visits its data qubits in the fixed order of
offsets given in the test. "OBSERVED, not predicted" means the order was written into the test *after* printing Stim's circuit, so the test pins down what Stim does
(and would catch a change in a future Stim version); it is not evidence that this order is good. Evidence for that came later and separately (A10; D.6), with a prediction
written before running.

**16.13** No model solution (decision L12); the acceptance criteria are in the question. What you should find, if your code is right: (a) equality once `TICK`s separate the
layers; (b) reversing the $Z$-type order (Rule 1 kept, Rule 2 broken) makes `detector_error_model()` raise "non-deterministic detectors", and noiseless detectors fire about half
the time; (c) giving the $X$-type checks the $Z$-type order gives a graph-like fault distance of 2 for the $Z$-basis memory, while the $X$-basis memory keeps 3 (the companion's A10
script found exactly this); (d) the explanation is Rule 2 for (b) and the row/column argument of D.6 for (c).
