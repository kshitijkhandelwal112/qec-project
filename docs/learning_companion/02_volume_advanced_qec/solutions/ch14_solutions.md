# Solutions to Chapter 14 exercises

*Numerical answers are checked by `docs/learning_companion/verification/verify_ch14.py` (checks named after the
section or exercise). Try each exercise before reading its solution.*

---

**14.1** (Model answer.) "The starting state $|0\cdots0\rangle$ is fixed by $n$ independent commuting Pauli strings $Z_0,\dots,Z_{n-1}$. If
$g$ fixes $|\psi\rangle$ then $UgU^\dagger$ fixes $U|\psi\rangle$, and for a Clifford gate $UgU^\dagger$ is again a signed Pauli string, so after
every gate the state is still described by $n$ signed Pauli strings, which fix a unique state. After a $T$ gate, $TXT^\dagger =
(X+Y)/\sqrt2$ is not a Pauli string, so the list would have to contain sums of Paulis and the short description is lost."

**14.2** Which measurement a frame flips depends only on whether the frame commutes or anticommutes with the measured
observable, and $-P$ commutes with exactly the same strings as $P$. A tableau describes the *state*: $+ZZ$ and $-ZZ$ are different
states and give different measurement outcomes, so the sign must be kept.

**14.3** All possible records are equally likely: each has probability $1/16 = 2^{-4}$, so 4 of the 6 outcomes were coin flips and
the other 2 were determined by earlier outcomes.

**14.4** $HXH^\dagger = Z$, $HZH^\dagger = X$, so $HYH^\dagger = H(iXZ)H^\dagger = i(HXH^\dagger)(HZH^\dagger) = iZX = i(iY) = -Y$. For $S$:
$SYS^\dagger = i(SXS^\dagger)(SZS^\dagger) = iYZ = i(iX) = -X$.

**14.5** $X_aY_b$: $(x_a,z_a,x_b,z_b) = (1,0,1,1)$. Bits: $x_b \oplus= x_a$ gives $x_b = 0$; $z_a \oplus= z_b$ gives $z_a = 1$. Result
$(1,1,0,1)$ = $Y_aZ_b$. Sign: $x_az_b(x_b\oplus z_a\oplus1) = 1\cdot1\cdot(1\oplus0\oplus1) = 0$. So $X_aY_b\mapsto+YZ$.
$Y_aZ_b$: $(1,1,0,1)\mapsto(1, 1\oplus1, 0\oplus1, 1) = (1,0,1,1)$ = $X_aY_b$; sign $1\cdot1\cdot(0\oplus1\oplus1) = 0$. So $Y_aZ_b\mapsto+XY$.
(The two map to each other, as they must: CNOT is its own inverse.)

**14.6** Start $+ZII$, $+IZI$, $+IIZ$. $H_0$: $+XII$, $+IZI$, $+IIZ$. CNOT $0\to1$: $XII\mapsto XXI$; $IZI\mapsto ZZI$; $IIZ$ unchanged. CNOT
$0\to2$: $XXI\mapsto XXX$; $ZZI$ unchanged; $IIZ\mapsto ZIZ$. Result $+XXX$, $+ZZI$, $+ZIZ$, as the repository prints (no signs change:
none of the rows is $X_aZ_b$ or $Y_aY_b$ on the CNOT's qubits). Measuring qubit 2: $Z_2$ anticommutes with $XXX$, so the outcome is
random. With outcome 1 the list becomes $-IIZ$, $+ZZI$, $+ZIZ$; then $Z_0 = ZIZ\cdot IIZ$ has sign $(+1)(-1) = -1$ and
$Z_1 = ZZI\cdot ZIZ\cdot IIZ$ has sign $-1$: both qubits give 1 with certainty.

**14.7** A stabilizer state has $m = n$, so $N(\mathcal S)$ has $4^n/2^n = 2^n$ strings (phases ignored), and $\mathcal S$ itself has $2^n$
elements, all with different strings (Chapter 11 §D.3). Since $\mathcal S\subseteq N(\mathcal S)$ and both have $2^n$ strings, they are the same
set of strings. If $Z_a$ commutes with all of $\mathcal S$, it is in $N(\mathcal S)$, hence $Z_a$ or $-Z_a$ is in $\mathcal S$ (not both: their
product would be $-I$). The measured value is $+1$ (outcome 0) if $+Z_a\in\mathcal S$ and $-1$ (outcome 1) otherwise.

**14.8** $V(EF)V^\dagger = (VEV^\dagger)(VFV^\dagger)$ (insert $V^\dagger V$ in the middle). Up to phase, a product of Pauli strings is the XOR of
their binary forms (Chapter 12 §D.2), and phases never affect which measurements flip. So the frame of several errors is the XOR of
their individual frames, and Stim can add each sampled error into the frame with an XOR.

**14.9** (a) 13. (b) Circuits 55, 81, 105, 181, 210, 295 have `expected` between $0.9999999999999989$ and $0.9999999999999998$. (c)
Among the 287 circuits with more than one possible record, 14 intervals miss; `stats.binomial_tail(14, 287, 0.05)` $\approx 0.576$
(the repository's summary, with 293, gave 0.607). No conclusion changes: the verdict depends on p-values (smallest 0.0017, far above
$3.3\times10^{-5}$), and the follow-up rule fires only below 0.01.

**14.10** The circuit ends with `MPP Z0*Z1 Z1*Z2 X0*X1*X2*X3 Z0*Z3`: the two checks, then $\bar X X_{\rm ref}$ (`XXX`$\cdot X_3$) and
$\bar Z Z_{\rm ref}$ (`ZII`$\cdot Z_3$). The error `ZII` commutes with both checks (syndrome `00`), anticommutes with `XXX` and commutes with
`ZII`: the third measurement (first final check) flips, the fourth does not. For syndrome `00` the table's correction is `III`, which
flips nothing, so the third result stays wrong: the shot is a failure (a logical $Z$). Control: `XII` gives syndrome `10`, flips the
$\bar Z$ check, and the correction `XII` would flip it back: no failure. (Both verified with Stim and `stim_tools.failed_shots`.)

**14.11** A negative control is a deliberately broken version of the code (here, a wrong phase rule) that the test must reject. If
the test passed on the broken version too, it could not detect that bug, so a pass on the real code would mean nothing; the
negative control shows the test has the power to fail.

**14.12** *Acceptance criteria* are in the exercise (decision L12). Why $x$ bits suffice: the only errors are $X$ errors and every
measurement is a $Z$ (or $ZZ$) measurement; CNOTs move $x$ bits only among themselves (control to target), so the $z$ part of the
frame is never created and never read. What it leaves out: $Z$ and $Y$ errors, $X$-type checks, measurement of random (non-deterministic)
observables, and two-qubit correlated noise such as `DEPOLARIZE2`.
