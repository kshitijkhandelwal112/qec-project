# Solutions to Chapter 9 exercises

*Numerical answers are checked by `docs/learning_companion/verification/verify_ch09.py` (checks named after the
section or exercise). Try each exercise before reading its solution.*

---

**9.1** (Model answer.) "A phase flip $Z$ looks like a bit flip if we look in the $|\pm\rangle$ basis, because $HZH = X$. So
if we encode $|0\rangle \mapsto |{+}{+}{+}\rangle$ and $|1\rangle \mapsto |{-}{-}{-}\rangle$, a single $Z$ turns one $|+\rangle$
into $|-\rangle$, and the checks `XXI`, `IXX` (the old `ZZI`, `IZZ` seen through $H$) locate it, exactly as before. But an
$X$ does nothing to $|+\rangle$ and only gives $|-\rangle$ a sign, so an X on one qubit changes the encoded state in a way
the X checks cannot see: the code is blind to bit flips."

**9.2** (Model answer.) "The outer code is the phase-flip code on three block qubits, and its logical X is $Z$ on all
three block qubits. Each block qubit is stored in the inner bit-flip code, where a block qubit's $Z$ is the inner
logical $\bar Z = Z$ on one qubit of the block. So the Shor code's logical X is one $Z$ per block: `ZIIZIIZII`."

**9.3** A code is degenerate when different correctable errors have the same syndrome because they differ by a
stabilizer. Example: $Z_0$, $Z_1$, $Z_2$ all have syndrome `000000 10`. The table corrects all three with $Z_2$; the
residuals $Z_0Z_2$, $Z_1Z_2$, $Z_2Z_2 = I$ are all stabilizers, which act as $+1$ on every encoded state, so nothing has
changed.

**9.4** (Model answer.) "0.1049 is a break-even point (pseudo-threshold): below it, this one nine-qubit code with this
decoder fails less often than a single unprotected qubit, under perfect syndrome measurement. A threshold is a
property of a *growing family* of codes (below it, bigger codes are better), which a single code cannot have."

**9.5** (a) $H^{\otimes3}|000\rangle = |+\rangle|+\rangle|+\rangle$ and $H^{\otimes3}|111\rangle = |-\rangle|-\rangle|-\rangle$, since
$H|0\rangle = |+\rangle$, $H|1\rangle = |-\rangle$. (b) The new code space is $H^{\otimes3}$ applied to the old one. If
$S|\psi\rangle = |\psi\rangle$ then $(H^{\otimes3}SH^{\otimes3})(H^{\otimes3}|\psi\rangle) = H^{\otimes3}|\psi\rangle$ (using $H^2 = I$),
so the new checks are the old ones conjugated by $H$ on every qubit: `ZZI` $\mapsto$ `XXI` and `IZZ` $\mapsto$ `IXX`
(qubit by qubit, $HZH = X$, $HIH = I$).

**9.6** Data $|1\rangle$ on qubit 0. Step 1: $\text{CNOT}(0\to3)$, $\text{CNOT}(0\to6)$ give $|100\,100\,100\rangle$. Step 2: $H$ on
qubits 0, 3, 6 gives $|{-}00\rangle|{-}00\rangle|{-}00\rangle$, with $|{-}00\rangle = (|000\rangle - |100\rangle)/\sqrt2$. Step 3: in each
block, CNOTs from the first qubit to the other two turn $|100\rangle$ into $|111\rangle$ and leave $|000\rangle$: each block
becomes $(|000\rangle - |111\rangle)/\sqrt2$. The product of the three blocks is $|1_L\rangle$ of (9.2).

**9.7** (a) A Z check is $Z_aZ_b$ with $a$, $b$ in the same block. An X check covers either both of them (if their block
is one of its two blocks) or neither. So the overlap is 2 or 0 positions, each a clash between X and Z: an even number,
so they commute (Theorem 6.2). (b) It is the only generator with any X on qubits 0, 1 or 2. A product of the others
has no X there, so it cannot equal `XXXXXXIII`.

**9.8** (a) $U = \cos\frac\theta2\,I - i\sin\frac\theta2\,Z_7$: $c_I = \cos\frac\theta2$, $c_Z = -i\sin\frac\theta2$, $c_X = c_Y = 0$.
(b) Syndrome all zeros (the $I$ term) with probability $\cos^2\frac\theta2$, and the syndrome of $Z_7$, i.e. "block 3's phase",
`000000 01`, with probability $\sin^2\frac\theta2$. (c) $\theta = 0.2$: $\cos^2(0.1) = 0.990033$, $\sin^2(0.1) = 0.009967$. In both
cases recovery returns the stored state exactly; in the second, the table applies $Z_8$, and $Z_7Z_8$ is a stabilizer.

**9.9** *Same block, both with an X part* (e.g. $X_0X_1$, $X_0Y_2$, $Y_1Y_2$, …; 9 position pairs × 4 letter pairs = 36).
The block's two Z checks see two flipped qubits; the syndrome is that of a single flip of the *third* qubit (e.g.
$X_0X_1$ gives `01` = "qubit 2"). The decoder flips the third qubit, so the block's X part becomes `XXX`, which is
$\bar Z$ (up to stabilizers). Any Z parts carried by $Y$'s are in one block: two Z's in one block form a stabilizer,
one Z changes the block phase and is detected and corrected by the X checks. Either way the remaining `XXX` on the
block makes the decoding fail: 36 of 36.
*Different blocks, both $Z$* (27 position pairs, letter pair $ZZ$). The X checks see two blocks with the wrong phase.
"Blocks $i$ and $j$ flipped" has the same syndrome as "the third block flipped", because the X checks only compare
neighbouring blocks. The weight-1 explanation wins, so the decoder applies a $Z$ to the third block. Now every block
has one Z: the residual is `ZIIZIIZII` up to stabilizers, which is $\bar X$. 27 of 27 fail.

**9.10** (a) At $p = 0.05$: $13p^2 = 0.0325$ against $P_L = 0.02807$, ratio $1.158$. At $p = 0.1$: $0.13$ against $0.09676$, ratio
$1.344$. (b) $13p^2$ overestimates $P_L$ at these $p$: it ignores the factor $(1-p)^7 \approx 0.48$ at $p = 0.1$, which is only
partly compensated by the higher-weight terms. A curve that is too high crosses the line $p$ too early, so $1/13 = 0.077$
is below the true crossing 0.1049.

**9.11** ⭑ (a) X parts: one flip in block 1 (qubit 0) and one in block 3 (qubit 6), both corrected by the in-block majority
vote. Z parts: blocks 1 and 3 each have an odd number of Z parts, so their phases are flipped. Majority over block phases
says "block 2 is the odd one out", and the decoder applies a Z to block 2. Now all three blocks carry a phase flip: the
residual is $\bar X$ (up to stabilizers). Failure. (The joint decoder explains the whole syndrome by $Y_0Y_6$, weight 2,
and succeeds.)
(b) Compare category by category with the joint decoder's table in D.7. Same block, two X parts: 36 (both fail). Two
$Z$'s in different blocks: 27 (both fail). Mixed $Z$ + $X/Y$ in different blocks: the separate decoder fails on exactly the
54 with a $Y$ (the $Y$ adds a second phase flip, as in (a)) and on none with an $X$; the joint decoder also fails on 54
of these 108, but a different 54 (36 with $Y$, 18 with $X$). Two X parts in different blocks: the separate decoder fails
on the 27 $YY$ ones, the joint decoder on none. Totals: $36 + 27 + 54 + 27 = 144$ against $36 + 27 + 54 = 117$.
(c) $144\,(p/3)^2 = 16p^2$.

**9.12** Output: `(0, 0, 0, 0, 0, 0, 1, 1) IIIIIZIII`; the failing counts; `0.0012627`; `0.10488`; `21`. For the second part:
$Z_0$, $Z_1$, $Z_2$ share a syndrome; the table keeps the one listed first in its enumeration (smallest base-4 index,
qubit 0 most significant), which is $Z_2$. It is not a bug because $Z_aZ_2$ is a stabilizer for $a = 0, 1$: all three
errors are corrected (D.5).

**9.13** (a) The table is `YII`, `IYI`, `IIY` for syndromes `10`, `11`, `01`; `exact_logical_error_rate(noise.phase_flip(0.1))`
returns $0.271 = 1 - 0.9^3$. (b) Tie-break: `YII` (letter code 2) is listed before `ZII` (code 3). Under pure phase flips,
a single `ZII` is "corrected" with `YII`, leaving $YZ \propto X$ on qubit 0, which is the phase-flip code's logical Z. Every
non-identity pattern fails. (c) One design (your own may differ): give `StabilizerCode` an optional `channel` argument and
build the table by choosing, for each syndrome, the error of *highest probability under that channel* rather than lowest
weight. For depolarizing noise this coincides with minimum weight; for phase flips it picks `ZII`. First test: for the
phase-flip code under `noise.phase_flip(p)`, the exact rate must equal $3p^2 - 2p^3$ (it currently does not). Second
test: the existing codes' tables and rates under depolarizing noise must not change. (This is a proposal to discuss;
`src/` is not modified.)

**9.14** (1) `fidelity(damaged, encoded) < 0.999`: the random unitary really changed the state, so the test is not
passing trivially. (2) `fidelity(recovered, encoded) == pytest.approx(1.0)`: after syndrome measurement and correction the
encoded state is back exactly. (3) `len(seen_syndromes) > 9`: over 36 trials the syndromes were not always the same. A
random unitary has non-zero $c_X, c_Y, c_Z$, so the measurement should produce different Pauli syndromes at random; if it
always gave, say, the trivial syndrome, the "discretisation" would not actually have been exercised.

**9.15** No model solution; this is your own decoder. Acceptance criteria:

1. Before computing anything else: none of the 27 single errors fails, and exactly 144 of the 324 weight-2 errors fail.
   Also check by hand that `YIIIIIYII` fails and `ZIIXIIIII` does not.
2. Failing counts by weight: $0, 0, 144, 1464, 8028, 26460, 56520, 75600, 57996, 19548$ (sum over all weights must be checked
   against $4^9 = 262{,}144$ patterns in total).
3. Exact $P_L$ under depolarizing($p$): separate $1.5433\times10^{-3}$, $3.3424\times10^{-2}$, $1.1197\times10^{-1}$ at
   $p = 0.01, 0.05, 0.1$, against the joint decoder's $1.2627\times10^{-3}$, $2.8071\times10^{-2}$, $9.6755\times10^{-2}$
   (ratios 1.22, 1.19, 1.16).
4. Break-even by bisection: 0.0846 (joint: 0.1049).
5. The closing paragraph links the result to Phase 10 carefully: under depolarizing noise a $Y$ is one fault that
   produces correlated X and Z parts, and a decoder that uses this does better. It should *not* claim that this
   nine-qubit, code-capacity result says anything quantitative about surface codes under circuit-level noise.

Ask Claude to review your code against these criteria rather than to write it.
