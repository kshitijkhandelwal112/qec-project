# Solutions to Chapter 20 exercises

*Back to [the chapter](../ch20_noise_models.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch20.py` unless marked "by hand". Try each exercise before reading its solution.*

**20.1** (by hand)
- *Code capacity:* allows an $X$ on a data qubit before the single round; does not allow a wrong measurement result.
- *DEP:* allows a wrong measurement result in round 2; does not allow a fault on a CNOT.
- *Circuit level:* allows a two-qubit Pauli after a CNOT (and hence hook faults); does not allow leakage, coherent rotations or idle errors on measure qubits
  (D.6).

**20.2** 197 locations have 1,307 possible single-fault Paulis (51 × 3 + 72 × 15 + 74). Of these, 141 do nothing, and many have identical symptoms and are merged,
leaving 219 mechanisms. In DEP each data `DEPOLARIZE1` location produces three mechanisms with *different* symptoms ($X$: Z-type detectors; $Z$: X-type detectors;
$Y$: both, except in the first round, where $Y$ and $X$ coincide). So the count goes up: 60 locations, 76 mechanisms (verified).

**20.3** Correlated matching gains by using the link between X and Z errors that $Y$ creates. TWIN keeps the rate of each kind of error and removes the link. Plain
matching sees only one kind at a time, so it fails exactly as often in TWIN as in DEP (Theorem 20.1); correlated matching has nothing to exploit in TWIN and
behaves like plain matching there (E10.3: identical predictions on 90,000,000 shots). A gain that appears in DEP and vanishes in TWIN must come from the link.

**20.4** Three independent mechanisms $X$, $Y$, $Z$ with probability $q_1$ each. Net $I$: none happens, $(1-q_1)^3$, or all three happen, $q_1^3$ (since $XYZ \propto I$).
So $\Pr(I) = 1 - 3q_1 + 3q_1^2$. Setting this to $1-p$ gives $3q_1(1-q_1) = p$, whose smaller root is $q_1 = \frac12(1-\sqrt{1-4p/3})$. Net $X$ then has probability
$q_1(1-q_1)^2 + q_1^2(1-q_1) = q_1(1-q_1) = p/3$. At $p = 0.001$: $q_1 = 3.3344\times10^{-4}$ (verified). At $p = 0.3$: $\sqrt{0.6} = 0.7746$, so
$q_1 = 0.1127$, against $p/3 = 0.1$ (by hand).

**20.5** Per round: $d^2-1$ H-noise locations (two H gates on each of $(d^2-1)/2$ X-type measure qubits), $4d(d-1)$ CNOT pairs, $d^2$ data depolarizing, $d^2-1$
measurement flips and $d^2-1$ reset flips after the measure-and-reset. Once: $2d^2-1$ initial reset flips and $d^2$ flips before the final readout. Sum:
$r[3(d^2-1) + 4d(d-1) + d^2] + 3d^2 - 1$. For $d = r = 7$: $7(144 + 168 + 49) + 146 = 7\cdot361 + 146 = 2673$ (verified).

**20.6** The number of *locations* is the same: the $X$-basis circuit has the same gates, resets and measurements. Which faults are harmless, and which have equal
symptoms, differs between the bases. The $X$-basis memory has detectors on the X-type checks in its first and last slices, prepares the data in $\lvert+\rangle$ and
reads them in the $X$ basis. So a different set of faults merges or drops out: 221 mechanisms instead of 219 (verified; E9.1 lists 221 and 219). The exact
bookkeeping is left open here.

**20.7** ⭑ Write each two-qubit Pauli (up to phase) as a 4-bit vector $g$, multiplied by XOR. For each 4-bit $s$, let $\chi_s(g) = (-1)^{s\cdot g}$. Then
$\mathbb E[\chi_s(\text{net})] = \prod_{g\neq0}\big(1 - 2q_2\,[\chi_s(g) = -1]\big)$. For $s \ne 0$ exactly 8 of the 15 non-zero $g$ have $\chi_s(g) = -1$, so this is
$(1-2q_2)^8$; for $s = 0$ it is 1. Since $\Pr(\text{net} = 0) = \frac1{16}\sum_s \mathbb E[\chi_s]$, we get $\frac1{16}(1 + 15(1-2q_2)^8) = 1-p$, i.e. (20.3). For small $p$:
$(1 - 16p/15)^{1/8} \approx 1 - 2p/15$, so $q_2 \approx p/15$ (by hand).

**20.8** The X part and the Z part are independent "no" events of probability $1 - 2p/3$ each: $(1-2p/3)^2$. At $p = 0.03$: $0.98^2 = 0.9604$, against DEP's $0.97$. TWIN
has slightly more error events in total, but exactly the same rate of each kind (verified as an identity).

**20.9** In the second round $Z(2,2)$'s CNOTs come from $(3,3)$ (layer 1), $(3,1)$ (layer 2), $(1,3)$ (layer 3) and $(1,1)$ (layer 4). A $Z$ on the measure qubit (the CNOT
target) after layer 2 is copied back to the controls of the remaining CNOTs: $(1,3)$ and $(1,1)$.
- $Z$ errors are seen by X-type checks. $X(2,4)$ visits $(1,3)$ in layer 4, after the error appears, so it sees it now: event $(2,4,1)$.
- $X(2,0)$ visited $(1,1)$ in layer 2, before the error, so it sees it next round: event $(2,0,2)$.
- The $Z$-type check's own result is unchanged (a $Z$ on its measure qubit commutes with the $Z$ measurement).

Events $(2,0,2)$ and $(2,4,1)$, observable unchanged (verified).

**20.10** Find each fault's position as the verification script does: `[p for p, name, qs, _ in surface.noise_locations(c) if name == "DEPOLARIZE2" and qs == pair][1]`
for the second round. Then call `surface.run_once(surface.with_fault(c, position, pair, letters))` with letters `"IX"` (pair (11, 10)), `"XI"` (pair (16, 15)) and `"IZ"`
(pair (3, 9)). The fired detectors, mapped through `surface.detector_table`, are those of D.3 and 20.9.

**20.11** The Z-type edges (both ends Z-type detectors, or one end and the boundary) are the same 40 edges with the same `error_probability` in both graphs (verified).
The X-type parts differ in where their information comes from. In DEP, the X-type edges carry the Z components of $Z$ and $Y$ mechanisms, and the $Y$ mechanisms
are what correlated matching links to Z-type edges. In TWIN the X-type edges come from independent `Z_ERROR`s, and nothing is linked. For a $Z$-basis memory the
X-type part does not affect the prediction of plain matching.

**20.12** No model solution (decision L12); the acceptance criteria are in the question. Guidance: with two independent samples of $n$ shots each and a true rate near
the same value, Fisher's test should give a p-value that is roughly uniform on $[0,1]$. Decide the level (e.g. 0.01) before running. A significant difference would
contradict Theorem 20.1, so it would point to a mistake: in your code, in the circuits (did you build TWIN from DEP?), or in an assumption of the proof, such as both
models using the same measurement flips.
