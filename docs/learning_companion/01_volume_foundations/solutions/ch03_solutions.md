# Solutions to Chapter 3 exercises

*Numerical answers checked by `verification/verify_ch03_ch04.py` (run 2026-11-25; all checks passed).*

---

**3.1** Because $1 + 1 = 0$, every element is its own negative ($-x = x$), so $a - b = a + (-b) = a + b$. For
codes: received $r$ = sent $c$ + error $e$, so $e = r - c = r + c$ and $c = r + e$. "Undoing" an error is
the same operation as applying it again: flip the same bits.

**3.2** Self-orthogonal: any even-weight vector, e.g. $110000$ ($1+1 = 0$). Not self-orthogonal: any
odd-weight vector, e.g. $100000$. Rule: $u\cdot u = \mathrm{wt}(u) \bmod 2$, because $u_i u_i = u_i$.

**3.3** $2^{9-3} = 64$ solutions of $Ax = 0$. $Ax = b$ has either no solution or $2^{9-3} = 64$ solutions,
never exactly one: that would need $n - r = 0$, i.e. rank 9, impossible with only 5 rows.

**3.4** $u + v = 1100011$; $\mathrm{wt} = 4$, so $d(u,v) = 4$. Overlap: $u$ has 1s at positions 1, 3, 4, 7
and $v$ at 2, 3, 4, 6; common positions 3, 4 (size 2), so $u\cdot v = 0$.

**3.5** Rows $R_1 = 10110$, $R_2 = 11011$, $R_3 = 01101$.
Column 1: pivot $R_1$; $R_2 \leftarrow R_2 + R_1 = 01101$.
Column 2: pivot $R_2 = 01101$; $R_1$ has 0 there; $R_3 \leftarrow R_3 + R_2 = 00000$.
Columns 3–5: no rows left; free.

$$\mathrm{rref}(B) = \begin{pmatrix}1&0&1&1&0\\0&1&1&0&1\\0&0&0&0&0\end{pmatrix},\quad r = 2,\ \text{pivots } 1,2,\ \text{free } 3,4,5.$$

Equations $x_1 + x_3 + x_4 = 0$, $x_2 + x_3 + x_5 = 0$. Basis (one free variable set to 1 at a time):
$11100$ ($x_3$), $10010$ ($x_4$), $01001$ ($x_5$). All $2^3 = 8$ null-space vectors: $00000, 00111, 01001,
01110, 10010, 10101, 11011, 11100$. (`gf2.nullspace` returns the same three basis rows.)

**3.6** $b = (1,1,0)$: the operations give $b_2 \leftarrow 1 + 1 = 0$, then $b_3 \leftarrow 0 + 0 = 0$:
consistent. Free variables 0 give $x = 10000$. All solutions: $10000$ + each null-space vector:
$00010, 00101, 01011, 01100, 10000, 10111, 11001, 11110$.
$b = (1,0,0)$: $b_2 \leftarrow 0 + 1 = 1$, $b_3 \leftarrow 0 + 1 = 1$: the zero row reads $0 = 1$. No
solution. (Original reason: $R_3 = R_1 + R_2$, so $b_3$ must equal $b_1 + b_2$.)

**3.7** $(u+v)_i = 1$ exactly when $u_i \ne v_i$, so $\mathrm{wt}(u+v)$ counts the differing positions, which is
$d(u,v)$. Triangle inequality: $u + w = (u+v) + (v+w)$ because $v + v = 0$. A position where $u+w$ has a 1
must have a 1 in at least one of $u+v$, $v+w$ (if both were 0 there, their sum would be 0). So
$\mathrm{wt}(u+w) \le \mathrm{wt}(u+v) + \mathrm{wt}(v+w)$.

**3.8** If $Ax = 0$ and $Ay = 0$ then $A(x + y) = Ax + Ay = 0$ (matrix multiplication distributes over
addition mod 2 as over the integers). If $Ax_0 = b$ and $Ay = 0$, then $A(x_0+y) = b$. Conversely, if
$Ax = b$, then $y = x + x_0$ satisfies $Ay = b + b = 0$, so $x = x_0 + y$.

**3.9** `repetition_code(5).H` is the $4\times5$ matrix of neighbour checks; its rank is 4, so the null space
has $2^{5-4} = 2$ elements, $00000$ and $11111$. `k` is the dimension of the null space, $5 - 4 = 1$: one
message bit.

**3.10** The $(i,j)$ entry of $HH^T$ is (row $i$)·(row $j$) = parity of their overlap. All entries zero means
every pair of distinct rows overlaps evenly ($i \ne j$) and every row has even weight ($i = j$). For the
repetition code $H = \begin{pmatrix}1&1&0\\0&1&1\end{pmatrix}$: each row has weight 2 (even), but the two rows
overlap in one position (bit 2), so $HH^T = \begin{pmatrix}0&1\\1&0\end{pmatrix} \ne 0$. The repetition code's
checks could *not* be reused as both X- and Z-type checks of a quantum code. (Chapter 13 makes this precise.)

**3.11** Your own work. Reference: the verification script ran the same three property checks on 500 random
matrices (seed 311) against `gf2`, all passing. If your rref differs from `gf2.rref` on some matrix, check
that you (i) clear the pivot column both above and below the pivot, (ii) choose pivots in left-to-right
column order, (iii) advance the pivot row only when a pivot was found.
