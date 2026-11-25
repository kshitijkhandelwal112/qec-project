# Solutions to Chapter 15 exercises

*Numerical answers are checked by `docs/learning_companion/verification/verify_ch15.py` (checks named after the
section or exercise). Try each exercise before reading its solution.*

---

**15.1** (Model answer.) "A decoder must find out what the noise did, not what was stored. If the code stored $|111\rangle$, the raw data
measurements and the raw observable are 1 even with no noise at all. Reporting each detector and observable relative to its value
in the noiseless circuit removes everything that is not caused by noise: in the $|111\rangle$ example every detector and the observable
flip are 0, exactly as for $|000\rangle$."

**15.2** In round 1 the data are in $|0\cdots0\rangle$, which is a $+1$ eigenstate of every $Z$-type check but not of the $X$-type checks; an
$X$-type check anticommutes with some $Z_j$ that stabilizes the state, so its first result is a fair coin flip (Chapter 14,
Theorem 14.1) and cannot be a detector on its own. In the final readout the data are measured in the $Z$ basis; that gives the value
of every $Z$-type check (a product of $Z$'s) but no information about an $X$-type check, so only the $Z$-type checks get final
detectors.

**15.3** A pair in space: two different checks fire in the same round because one data error touches both (an $X$ on data 1 before
round 1 fires $D_0$ and $D_1$). A pair in time: the same check fires in two consecutive comparisons because its measurement was wrong
once (a measurement error on ancilla 3 in round 1 fires $D_0$ and $D_2$).

**15.4** $X$ on data 2 before round 2: CNOT $2\to4$ flips $m_3$; the final readout flips $m_6$. $D_3 = m_3\oplus m_1$ fires; $D_5 = m_5\oplus m_6\oplus
m_3$ has two flips and cancels; the observable ($m_4$) is unchanged. DEM line `error(p) D3`. Measurement error on ancilla 4 in round 1:
flips $m_1$ only. $D_1 = m_1$ and $D_3 = m_3\oplus m_1$ fire: `error(q) D1 D3`.

**15.5** For three independent mechanisms, $(1-2q_1)(1-2q_2)(1-2q_3) = \prod\big((1-q_i) - q_i\big) = P(\text{even}) - P(\text{odd})$, and
$P(\text{even}) + P(\text{odd}) = 1$, so $P(\text{odd}) = \frac12\big(1 - \prod(1-2q_i)\big)$. $D_1$ is touched by data 1 and data 2 in round 1 and the
round-1 measurement error on ancilla 4: $\frac12(1 - 0.98^2\cdot0.96) = 0.039008$. $D_3$: data 1 and data 2 in round 2 and both measurement
errors of ancilla 4: $\frac12(1 - 0.98^2\cdot0.96^2) = 0.057448$. They equal $P(D_0)$, $P(D_2)$ because the circuit is symmetric under swapping
data $0\leftrightarrow2$ and ancillas $3\leftrightarrow4$ (data 1 touches both ancillas).

**15.6** Two mechanisms with the same effect produce it iff exactly one happens: $p_1(1-p_2) + p_2(1-p_1)$. Equivalently
$1 - 2p_{12} = 1 - 2p_1 - 2p_2 + 4p_1p_2 = (1-2p_1)(1-2p_2)$. In this form merging is clearly associative and commutative: merging $k$
mechanisms gives $1 - 2p_{\rm tot} = \prod(1-2p_i)$; for three equal $p$, $p_{\rm tot} = \frac12(1-(1-2p)^3)$ (the same formula as (15.1),
for the same reason).

**15.7** There are $(d^2-1)/2$ checks of each type. First round: only $Z$-type, $(d^2-1)/2$ detectors. Rounds 2 to $r$: all $d^2-1$ checks
compared with the previous round, $(r-1)(d^2-1)$. Final readout: $Z$-type again, $(d^2-1)/2$. Total $r(d^2-1)$. Measurements: $d^2-1$ per
round plus $d^2$ data measurements: $r(d^2-1)+d^2$. For $d = r = 5$: 120 detectors, 145 measurements. For $d = r = 7$: 336 and 385.

**15.8** On the surface code, $X$, $Y$ and $Z$ on a data qubit in the middle of the circuit fire different detector sets ($Z$-type only,
both types, $X$-type only), so they cannot be merged. Stim writes the channel as three independent mechanisms of equal probability
$q$; independence requires that "the $X$ part happens" (exactly one of the $X$ and $Y$ mechanisms) has probability $2q(1-q) = 2r/3$,
so $q = \frac12\big(1-\sqrt{1-4r/3}\big)$. For $r = 0.03$: $q = 0.010102$, slightly more than $r/3 = 0.01$ (verified in Stim's DEM).
(Compare D.5: in the repetition code $X$ and $Y$ have the same symptoms and Stim lists a single mechanism with $2r/3$.)

**15.9** The circuit resets all 17 qubits, applies one round (7 steps), declares 4 first-round detectors (the $Z$-type checks), measures
the 9 data qubits with `M`, declares 4 final detectors (each $Z$-type check recomputed from the data, XOR its round-1 result), and
`OBSERVABLE_INCLUDE(0)` with three `rec` indices of the final `M`. They point at the data qubits $(1,1)$, $(3,1)$, $(5,1)$: the row $y = 1$,
the "top row" carrying logical $Z$ in Chapter 16's layout (verified).

**15.10** For an $X$ error on a data qubit at the first noise location (the `X_ERROR` after the reset, or the round-1
`DEPOLARIZE1`), `run_once(with_fault(...))` returns the $Z$-type first-round detectors next to that qubit (one or two, depending on
whether the qubit is on the boundary), plus `L0` if the qubit is in the observable's row. The matching DEM line has the same detectors;
its probability is the merged probability of all faults with those symptoms (15.2), so it is larger than the single fault's
probability.

**15.11** `fault_list` returns 219 mechanisms, 113 of which fire more than two detectors (verified). The large ones come from faults
whose Pauli has both an $X$ part and a $Z$ part on the data ($Y$ errors from `DEPOLARIZE1`, many two-qubit Paulis from `DEPOLARIZE2` after
CNOTs) and from faults on a measure qubit in the middle of its CNOT sequence, which spread to several data qubits (hook errors,
Chapter 16). A full classification is not needed here.

**15.12** *Acceptance criteria* are in the exercise (decision L12). For (b): a distance-5 repetition code has 4 checks; the data start in
$|00000\rangle$, which is an eigenstate of all of them, so round 1 has 4 detectors; each later round adds 4; the final readout recomputes all
4 checks: $4 + 4(r-1) + 4 = 4r + 4$. Your mechanism count for (c): $5r$ data mechanisms (one per data qubit per round, if none merge) plus
$4r$ measurement mechanisms; check which of them Stim merges, if any, and why.
