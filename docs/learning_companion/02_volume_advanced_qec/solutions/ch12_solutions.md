# Solutions to Chapter 12 exercises

*Numerical answers are checked by `docs/learning_companion/verification/verify_ch12.py` (checks named after the
section or exercise). Try each exercise before reading its solution.*

---

**12.1** `YYI` $= (110\vert110)$, `IXZ` $= (010\vert001)$. XOR: $(100\vert111)$. Per qubit: $(1,1) = Y$, $(0,1) = Z$, $(0,1) = Z$:
`YZZ`. `pauli_multiply` returns $(-i,$ `YZZ`$)$: qubit 1 is $Y\cdot X = -iZ$. The binary computation lost exactly the phase
$-i$; the string is right.

**12.2** $x_A = 10010$, $z_A = 01100$; $x_B = 01001$, $z_B = 00110$. $x_A\cdot z_B = 1\cdot0+0\cdot0+0\cdot1+1\cdot1+0\cdot0 = 1$;
$z_A\cdot x_B = 0\cdot0+1\cdot1+1\cdot0+0\cdot0+0\cdot1 = 1$. Sum $2\equiv0$: they commute. Clashes: qubit 1 ($Z$ vs $X$) and qubit 3
($X$ vs $Z$); qubit 2 is $Z$ vs $Z$, not a clash. Two clashes, even. Agreed.

**12.3** $\langle a,a\rangle = x_a\cdot z_a + z_a\cdot x_a = 2(x_a\cdot z_a) \equiv 0$: every Pauli commutes with itself.
$\langle a,b\rangle = x_a\cdot z_b + z_a\cdot x_b$ and $\langle b,a\rangle = x_b\cdot z_a + z_b\cdot x_a$ are the same two terms in the
other order: "$A$ commutes with $B$" and "$B$ commutes with $A$" are the same statement.

**12.4** On one qubit with the check $Z = (0\vert1)$: $\langle Z, e\rangle = 0\cdot z_e + 1\cdot x_e = x_e$. So the check fires exactly when
the error has an $x$ part, i.e. is $X$ or $Y$: a bit flip. Physically, $Z$ measures the bit value, which a bit flip
changes and a phase flip does not (Chapter 7 §D.3).

**12.5** $H = \begin{pmatrix}\mathbf h & 0\\ 0 & \mathbf h\end{pmatrix}$ with
$\mathbf h = \begin{pmatrix}0001111\\0110011\\1010101\end{pmatrix}$, so $H_X = \binom{\mathbf h}{0}$, $H_Z = \binom{0}{\mathbf h}$ and
$H_XH_Z^{T} = \begin{pmatrix}0 & \mathbf h\mathbf h^{T}\\ 0 & 0\end{pmatrix}$. Each entry of $\mathbf h\mathbf h^{T}$ is the overlap of two
rows mod 2: every row has 4 ones and any two rows share exactly 2 positions, so all entries are even: $\mathbf h\mathbf h^{T} = 0$.
The property used is that the Hamming code's check rows are orthogonal to each other and to themselves (Chapter 13 explains
why that is what a CSS code needs).

**12.6** Rows $(000\vert110)$, $(000\vert011)$, $(000\vert101)$. Add row 1 and row 2 to row 3: $101 + 110 + 011 = 000$. Two pivots: rank 2,
so $k = 3 - 2 = 1$; the third check is redundant.

**12.7** If $p = \sum a_ih_i$, then in row reduction of $\binom{H}{p}$ you can subtract (= add) those rows from $p$ and get a zero
row; the number of pivots is that of $H$. Conversely, if $p$ is *not* a combination of the rows, take $r$ independent rows of
$H$; adding $p$ gives $r+1$ independent vectors (a dependency would have to involve $p$, which would then be a combination
of the others), so the rank becomes $r+1$. In words: the rank counts the dimension of the row space, and it grows exactly when $p$ points in a new direction.

**12.8** (a) $H\Lambda = (H_Z\vert H_X) = \left(\begin{smallmatrix}110\\011\end{smallmatrix}\middle|\begin{smallmatrix}000\\000\end{smallmatrix}\right)$.
(b) The equations constrain only the first three unknowns, which are the $x$ part of $\ell$: $x_0 + x_1 = 0$, $x_1 + x_2 = 0$, so
$x\in\{000, 111\}$. The $z$ part is free (3 free variables). Basis: $x = 111$, $z = 0$ (`XXX`), and $x = 0$ with $z = 100$, $010$,
$001$ (`ZII`, `IZI`, `IIZ`): exactly the library's output. $2^4 = 16$ strings. (c) $H\Lambda$ has the same columns as $H$ in a
different order, and permuting columns does not change the number of independent rows.

**12.9** Basis in order: `XXII`, `XIXI`, `XIIX`, `ZZII`, `ZIZI`, `ZIIZ`.
1. `first` = `XXII`. Its first anticommuting candidate: `XIXI` (0 clashes), `XIIX` (0), `ZZII` (2) commute; `ZIZI` (1 clash)
   anticommutes: `second` = `ZIZI`.
2. Fix up the rest against the pair: `XIXI` commutes with both, unchanged. `XIIX` anticommutes with `ZIZI` (qubit 0), so it
   becomes `XIIX`$\cdot$`XXII` = `IXIX`. `ZZII` commutes with both, unchanged. `ZIIZ` anticommutes with `XXII` (qubit 0), so it
   becomes `ZIIZ`$\cdot$`ZIZI` = `IIZZ`. Candidates: `XIXI`, `IXIX`, `ZZII`, `IIZZ`. Pair (`XXII`, `ZIZI`).
3. `first` = `XIXI`; `IXIX` commutes; `ZZII` anticommutes (qubit 0): `second` = `ZZII`.
4. Fix up: `IXIX` anticommutes with `ZZII` (qubit 1), becomes `IXIX`$\cdot$`XIXI` = `XXXX`. `IIZZ` anticommutes with `XIXI`
   (qubit 2), becomes `IIZZ`$\cdot$`ZZII` = `ZZZZ`. Pair (`XIXI`, `ZZII`).
5. `XXXX` and `ZZZZ` commute with each other: both dropped. They are the stabilizers.
Output: (`XXII`, `ZIZI`), (`XIXI`, `ZZII`), as the library returns.

**12.10** Let $\langle f,s\rangle = 1$, $\alpha = \langle c,s\rangle$, $\beta = \langle c,f\rangle$ and $c' = c + \alpha f + \beta s$. Then
$\langle c',f\rangle = \beta + \alpha\langle f,f\rangle + \beta\langle s,f\rangle = \beta + 0 + \beta = 0$ and
$\langle c',s\rangle = \alpha + \alpha\langle f,s\rangle + \beta\langle s,s\rangle = \alpha + \alpha + 0 = 0$ (mod 2). Also $c'$ still commutes with every
earlier pair, because $c$, $f$ and $s$ all do. ∎

**12.11** `XXXXXXXXX`: zero syndrome, not in the group: **logical** ($\sim$ `XXXIIIIII`, Example 12.3). `ZZZZZZZZZ`: commutes
with every $ZZ$ check (no clashes) and with each $X$ check (6 clashes); not in the group (within a block, the $Z$ part of
group elements has even weight, and `ZZZ` has weight 3): **logical**, equivalent to `ZIIZIIZII` (multiply by `IZZ` on each
block). `ZIIIIIIII`: anticommutes with `XXXXXXIII` only: **detectable**, syndrome $(0,0,0,0,0,0,1,0)$. `XIIIIIIII`:
anticommutes with `ZZIIIIIII` only: **detectable**, syndrome $(1,0,0,0,0,0,0,0)$.

**12.12** `x` and `z` hold the errors' $x$ and $z$ parts as rows (one shot per row); `self._stab_x` is $H_X$ and
`self._stab_z` is $H_Z$. Then `x @ stab_z.T` is $(H_Zx_e)^{T}$ and `z @ stab_x.T` is $(H_Xz_e)^{T}$; their sum mod 2 is
$(H_Xz_e + H_Zx_e)^{T}$, i.e. (12.5) transposed.

**12.13** No. `failures` reports a failure when the residual anticommutes with *either* stored string, and the four-class
argument (Chapter 11 §G) uses only "commutes with both" versus "not". That test is symmetric in the two names. (Verified:
the failing counts by weight, $0, 0, 117, 1437, \dots$, are identical after swapping.) The names would matter only if you
asked *which* logical error happened.

**12.14** *Acceptance criteria* are in the exercise (decision L12: no model implementation). Signs that your
implementation is right beyond the criteria: your pairing reproduces the trace of Exercise 12.9 when you feed it the same
basis order; and when you shuffle the basis order the pairs change but stay valid. A common bug to test for: using the
plain dot product instead of the symplectic one, which makes `XXXX` look like it anticommutes with itself.
