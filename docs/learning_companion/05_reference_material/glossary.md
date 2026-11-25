# Glossary

*Version 1.4 (2026-11-25; Chapter 11–13 terms added, session 4). Terms in alphabetical order, with the chapter that defines them ([Ch n]) or the project
explanation ([PE §n]). Terms from chapters not yet written are given a short provisional definition, marked
(prov.), to be checked when the chapter is written.*

| Term | Definition | Where |
|---|---|---|
| Ancilla (measure qubit) | Helper qubit used to measure a check without measuring data qubits directly: $\lvert0\rangle$ and CNOTs onto it for Z-type checks, $\lvert+\rangle$ and CNOTs from it for X-type checks | [Ch 6 §D.7], [Ch 8 §D.4], [PE §8] |
| Anticommute | $AB = -BA$; two different non-identity Paulis on one qubit do | [Ch 6 §D.2] |
| Augmented matrix $[A \mid b]$ | Matrix with the right-hand side appended, row-reduced to solve $Ax = b$ | [Ch 3 §D.7] |
| Basis (linear algebra) | Independent set of vectors whose sums give every vector of a subspace | [Ch 3 §D.8] |
| Basis (quantum) | Pair of orthogonal states used for measuring, e.g. Z basis $\{\lvert0\rangle,\lvert1\rangle\}$, X basis $\{\lvert\pm\rangle\}$ | [Ch 5], QFF P1 §2.2 |
| Binary $(x\|z)$ form of a Pauli | Two bit vectors marking bit-flip and phase-flip parts: X=(1\|0), Z=(0\|1), Y=(1\|1) | [Ch 6 §D.8], [Ch 12] |
| Binary symmetric channel BSC($p$) | Each bit flips independently with probability $p$ | [Ch 1 §D.4] |
| Binomial distribution | $P(W = w) = \binom nw p^w(1-p)^{n-w}$, number of successes in $n$ independent trials | [Ch 1 §D.2] |
| Block error | Decoded codeword differs from the sent codeword | [Ch 2], [Ch 4] |
| Bonferroni correction | Compare each of $m$ p-values with $\alpha/m$; by the union bound the chance of any false alarm is at most $\alpha$ | [Ch 10 §D.4], [Ch 21] |
| Bootstrap | Estimate uncertainty by recomputing an estimate on resampled data | [Ch 22], [PE §3.2] |
| Break-even (pseudo-threshold) | Error rate below which one particular code beats an unprotected (qu)bit; not a threshold (Shor code: 0.1049 under code-capacity depolarizing noise) | [Ch 2 §D.4], [Ch 9 §D.8] |
| Check matrix $H = (H_X\|H_Z)$ | One row $(x\|z)$ per stabilizer generator; rank gives $k = n - \operatorname{rank}H$, $H\Lambda H^T = 0$ tests commutation, $s = H\Lambda e^T$ gives syndromes | [Ch 12 §D.4–D.5] |
| Circuit-level noise | Every gate, reset, measurement and idle step can fail | [Ch 7 §7.7], [Ch 20] |
| Clash (Pauli strings) | Position where both strings are non-identity and different; strings commute iff the number of clashes is even | [Ch 6 §D.5] |
| Clifford gate | Gate that maps every Pauli string to a Pauli string (up to sign) under conjugation; e.g. H, S, CNOT | [Ch 6 §D.7], [Ch 14] |
| Clopper–Pearson interval | Confidence interval for a proportion built from exact binomial tails | [Ch 1 §D.7] |
| Code capacity | Only data qubits fail, once; checks are perfect | [Ch 7], [Ch 20] |
| Code distance $d$ | Smallest weight of a non-zero codeword (classical) / of a logical operator, i.e. a string in $N(\mathcal S)$ outside $\mathcal S$ (quantum) | [Ch 4 §D.4], [Ch 11 §D.8] |
| Code space | The states on which every stabilizer is $+1$; dimension $2^{n-r}$ for $r$ independent checks on $n$ qubits | [Ch 8 §D.1] |
| Codeword | A word passing every parity check of a code | [Ch 2], [Ch 4] |
| Commute | $AB = BA$ | [Ch 6 §D.2] |
| Concatenation | Building a code by encoding each qubit of an outer code with an inner code (Shor = phase-flip code of bit-flip codes) | [Ch 9 §D.2] |
| Confidence interval (95%) | Range from a recipe that contains the true value in 95% of repetitions | [Ch 1 §D.7] |
| Conjugate transpose $A^\dagger$ | Transpose and complex-conjugate every entry | [Ch 6 §D.1] |
| Conjugation $UPU^\dagger$ | The error after gate $U$ equivalent to error $P$ before it | [Ch 6 §D.7] |
| Correlated matching | PyMatching variant (two passes) that exploits the link between X and Z errors | [Ch 24], [PE §4.2] |
| Coset (of a code) | Set of all errors with the same syndrome; any two differ by a codeword | [Ch 4 §D.3] |
| Coset leader | A minimum-weight error in a coset, stored by the lookup decoder | [Ch 4 §D.7] |
| Coverage | Fraction of repeated experiments whose interval contains the true value | [Ch 1, Ex. 1.13] |
| Crossing | Error rate at which the logical-error curves of two distances meet | [Ch 22], [PE §4.1] |
| CSS code | Stabilizer code whose checks are all-$X$ (rows of $H_X$) or all-$Z$ (rows of $H_Z$); valid iff $H_XH_Z^T = 0$; $k = n - \operatorname{rank}H_X - \operatorname{rank}H_Z$, $d = \min(d_X, d_Z)$ | [Ch 13 §D.1–D.2] |
| Decoder | Classical algorithm from syndrome (or detection events) to a correction | [Ch 2], [Ch 18] |
| Degenerate code | Different correctable errors share a syndrome because they differ by a stabilizer, so one correction fixes all of them | [Ch 9 §D.5] |
| Density matrix $\rho$ | $\sum_k q_k\lvert\psi_k\rangle\langle\psi_k\rvert$; describes a random mixture of states; diagonal = Z-basis probabilities | [Ch 7 §D.5] |
| DEP / TWIN | Phase 10's reduced noise models: linked / independent X and Z errors with equal rates | [Ch 20], [PE §3.3] |
| Depolarizing noise (repo convention) | With probability $p$, apply X, Y or Z, each with $p/3$; flips a given readout with $2p/3$; fully mixing at $p = 3/4$ | [Ch 7 §D.2–D.5] |
| Detector / detection event | Parity of measurements fixed in the absence of errors / one that came out wrong | [Ch 17], [PE §3.1] |
| Discretisation of errors | Measuring the syndrome turns any single-qubit error into one Pauli on that qubit, with probability $\lvert c_P\rvert^2$; so correcting $X, Y, Z$ suffices | [Ch 9 §D.6] |
| Distance (quantum code) | Smallest weight of a logical operator; $[[n,k,d]]$ notation. Three-qubit code: 1 (3 against bit flips only); Shor code: 3 | [Ch 8 §D.5], [Ch 9 §D.3] |
| Dot product mod 2 | Parity of the overlap of two bit vectors | [Ch 3 §D.3] |
| Eigenvector / eigenvalue | $Av = \lambda v$ with $v \ne 0$; Paulis have eigenvalues $\pm1$ only | [Ch 6 §D.3], QFF P1 §3.5 |
| Encoding | Map from information to a codeword (classical) or code state (quantum) | [Ch 2], [Ch 8] |
| Error pattern | List of which bits (qubits) were hit by an error | [Ch 1 §D.2] |
| Exact two-sided p-value | $2\min(\Pr(X\le k), \Pr(X\ge k))$ for $X \sim$ Binomial($n$, prediction), capped at 1 (`stats.binomial_two_sided_p_value`) | [Ch 10 §D.4] |
| Expectation value $\langle P\rangle$ | Average measurement result $\langle\psi\rvert P\lvert\psi\rangle$; $\Pr(+1) = (1+\langle P\rangle)/2$ | [Ch 6 §D.3] |
| Failing-pattern counts $N_w$ | Number of weight-$w$ Pauli errors the decoder fails on; $P_L = \sum_w N_w (p/3)^w(1-p)^{n-w}$ under depolarizing noise | [Ch 8 §D.7], [Ch 10 §D.1] |
| Fast route | Monte Carlo that samples error patterns and applies the algebraic failure rule, without a state vector (`StabilizerCode.sample_failures`) | [Ch 10 §D.2] |
| Fault distance | Smallest number of circuit faults that cause an undetected logical error; equals $d$ for the repository's Stim circuits, $(d+1)/2$ with a hook-aligned CNOT order | [Ch 2 §D.5], [Ch 16] |
| Fidelity | $\lvert\langle\psi\vert\phi\rangle\rvert^2$; 1 for equal states (up to phase). The simulation route counts a failure below $1 - 10^{-9}$ | [Ch 10 §D.2] |
| Five-qubit code $[[5,1,3]]$ | Smallest code correcting any single-qubit error; generators are the cyclic shifts of `XZZXI`; not CSS; perfect | [Ch 11 §D.9] |
| Follow-up rule | Replicate a run if the number of 95% interval misses is improbably large (chance below 1%) | [Ch 10 §D.4] |
| Generator matrix $G$ | Rows form a basis of a linear code; encoding $c = mG$ | [Ch 4 §D.2] |
| Generators (of a group) | A list whose products give the whole group; $m$ independent commuting self-inverse generators give $2^m$ elements | [Ch 11 §D.3] |
| GF(2) | The field $\{0,1\}$ with XOR as addition and AND as multiplication | [Ch 3 §D.1] |
| Hamming distance | Number of positions where two words differ: $d(u,v) = \mathrm{wt}(u + v)$ | [Ch 3 §D.2] |
| Hamming(7,4) | $[7,4,3]$ code whose parity-check columns are the numbers 1–7 in binary | [Ch 4 §D.5] |
| Hermitian | $A^\dagger = A$; describes an observable (measurement) | [Ch 6 §D.1], QFF P1 §3.6 |
| Hook error | One fault on a syndrome-measurement ancilla that spreads to two or more data qubits through the remaining CNOTs (prov.) | [Ch 8 §D.4], [Ch 16] |
| Independence | $P(E \text{ and } F) = P(E)P(F)$ | [Ch 1 §D.1] |
| Joint vs separate decoding | Joint: one table over all Pauli errors (a $Y$ is one error). Separate: decode the $x$ and $z$ parts with two classical decoders. Same counts for Steane; joint better at weight 2 for the $d=3$ surface code | [Ch 13 §D.4–D.5], [Ch 18] |
| Knill–Laflamme condition ⭑ | Necessary and sufficient condition for a set of errors to be correctable: $\langle i_L\vert E_a^\dagger E_b\vert j_L\rangle = C_{ab}\delta_{ij}$ | [Ch 9 §D.6] |
| Kraus operators | Matrices $K_j$ with $\rho\mapsto\sum_j K_j\rho K_j^\dagger$ and $\sum_j K_j^\dagger K_j = I$; for a Pauli channel $\sqrt{p_P}\,P$ | [Ch 7 §D.5] |
| Linear code $[n,k,d]$ | Subspace of $\mathbb F_2^n$ of dimension $k$ and distance $d$ | [Ch 4 §D.1] |
| Logical class | Set $L\mathcal S$ of Pauli strings with the same action on the code space; $N(\mathcal S)$ splits into $4^k$ classes (for $k = 1$: $I$, $\bar X$, $\bar Y$, $\bar Z$) | [Ch 11 §D.7] |
| Logical error rate $P_L$ | Probability that a shot ends in a logical error (per shot). Chapter 1 writes it $p_L$; same quantity | [Ch 1 §D.5], [Ch 2], [Ch 8 §D.6] |
| Logical error | Decoding leaves the encoded information changed; silent, because the residual has a trivial syndrome | [Ch 2], [Ch 8 §D.3], [PE §1.4] |
| Logical operator | Pauli string that commutes with every stabilizer but is not one; acts on the encoded qubit (e.g. $\bar X$ = `XXX`, $\bar Z$ = `ZII`) | [Ch 8 §D.5] |
| Logical qubit | Protected qubit stored in many physical qubits | [PE §1.4], [Ch 8] |
| Majority vote | Output the value held by more than half of the copies | [Ch 2 §D.2] |
| Maximally mixed state $I/2$ | Gives 50/50 results in every basis; depolarizing(3/4) sends every qubit state there | [Ch 7 §D.5] |
| McNemar's test | Paired test using only the samples where exactly one of two methods fails | [Ch 24], [PE §4.2] |
| Memory experiment | Store a known logical state, run rounds of error correction, check it at the end | [Ch 17], [PE §3.1] |
| Monte Carlo simulation | Estimating a probability by repeating a random experiment many times | [Ch 1 §D.5] |
| MWPM | Minimum-weight perfect matching: pair detection events with minimum total weight | [Ch 19] |
| $[[n,k,d]]$ | Quantum code with $n$ physical qubits, $k$ logical qubits, distance $d$ | [Ch 11 §D.8] |
| No-cloning theorem | An unknown quantum state cannot be copied | [Ch 5 §5.9], QFF P3 §1.5 |
| Noise model | Assumption stating which Pauli errors occur where, and how often; every simulated result is conditional on it | [Ch 7 §D.1] |
| Normalizer $N(\mathcal S)$ | Pauli operators commuting with every stabilizer (zero syndrome); $4^n/2^m$ strings; the null space of $H\Lambda$ | [Ch 11 §D.7], [Ch 12 §D.6] |
| Null space | All $x$ with $Ax = 0$; has $2^{n - \mathrm{rank}}$ elements over GF(2) | [Ch 3 §D.7] |
| Paired comparison | Two methods evaluated on exactly the same samples | [Ch 24] |
| Parity check | XOR of a subset of bits; 0 for every codeword | [Ch 2 §D.7], [Ch 3] |
| Parity-check matrix $H$ | Rows are parity checks; codewords satisfy $Hc = 0$ | [Ch 4 §D.2] |
| Pauli channel | Applies $I, X, Y, Z$ with probabilities $p_I, p_X, p_Y, p_Z$; stored in the repository as a dict | [Ch 7 §D.2] |
| Pauli group $\mathcal P_n$ | All $i^c P_0\otimes\cdots\otimes P_{n-1}$; $4^{n+1}$ elements; closed under products; any two elements commute or anticommute | [Ch 11 §D.2] |
| Pauli operators $X, Y, Z$ | Bit flip, both ($Y = iXZ$), phase flip; the error basis of QEC | [Ch 6 §D.2] |
| Pauli string | Tensor product of single-qubit Paulis, written as a label such as `"ZZI"` (letter $q$ on qubit $q$) | [Ch 6 §D.4] |
| Per-shot / per-round rate | Failures per experiment of $d$ rounds / converted via $s = \frac12(1-(1-2e)^d)$ | [Ch 22], [PE §3.1] |
| Perfect code | Uses every syndrome for a correctable error; Hamming codes are perfect | [Ch 4 §D.7] |
| Phase-flip code | Bit-flip code in the $\lvert\pm\rangle$ basis: checks `XXI`, `IXX`; corrects one $Z$, blind to $X$ | [Ch 9 §D.1] |
| Phenomenological noise | Data errors before each round plus measurement errors; gates perfect | [Ch 7], [Ch 20] |
| Pivot / free column | Columns with / without a leading 1 after row reduction | [Ch 3 §D.6] |
| Pre-registration (pass rule) | Analysis and success criterion fixed before seeing data | [Ch 10 §D.4], [PE §3.4] |
| Projector $(I \pm P)/2$ | Keeps the part of a state with $P = \pm1$; used to compute Pauli measurements | [Ch 6 §D.6] |
| Quantum Hamming bound | For a non-degenerate code correcting $t$ errors: $\sum_{j\le t}\binom nj3^j\,2^k \le 2^n$; for $t = k = 1$ it forces $n \ge 5$ | [Ch 11 §D.9] |
| Rank | Number of independent rows = number of pivots | [Ch 3 §D.6] |
| Rate (of a code) | $k/n$, information bits per stored bit | [Ch 2 §D.1] |
| Reduced row echelon form (rref) | Matrix form with leading 1s, each alone in its column | [Ch 3 §D.6] |
| Repetition code | Encode one bit as $n$ copies; $[n,1,n]$ | [Ch 2] |
| Residual error | Error times correction, $R = CE$; always has trivial syndrome; success iff $R$ is a stabilizer | [Ch 8 §D.3] |
| Seed | Starting value of a pseudo-random generator; same seed, same numbers | [Ch 1 §D.9] |
| Shor code | $[[9,1,3]]$ code: six ZZ checks inside three blocks, two six-qubit X checks between blocks; corrects any single-qubit error | [Ch 9] |
| Shot | One complete run of a simulated experiment | [Ch 1 §D.5], [PE §3.1] |
| Simulation route | Monte Carlo with every shot on the statevector simulator (random stored state, measured stabilizers, fidelity test); independent of the failure rule | [Ch 10 §D.2] |
| Stabilizer group | All products of the stabilizer generators (with $I$); every element acts as $+1$ on code states | [Ch 8 §D.1], [Ch 11] |
| Stabilizer state | Code with $k = 0$ ($m = n$ independent generators): a single fixed state, e.g. a Bell pair $\langle XX, ZZ\rangle$ | [Ch 11 §D.5] |
| Stabilizer | Pauli check equal to $+1$ on every code state; the generators are the measured checks | [Ch 8 §D.1], [Ch 11] |
| Standard error | Typical size of the error of an estimate; $\sqrt{p(1-p)/n}$ for a proportion | [Ch 1 §D.6] |
| Steane code $[[7,1,3]]$ | CSS code with $H_X = H_Z =$ Hamming(7,4); $\lvert0_L\rangle$ = uniform superposition of the 8 even Hamming words; 147 failing weight-2 errors; break-even 0.0811 | [Ch 13 §D.3–D.5] |
| Surface code (rotated) | Code on a $d\times d$ grid of data qubits with local checks; $2d^2 - 1$ qubits (prov.) | [Ch 16] |
| Symplectic Gram–Schmidt | Procedure that sorts a basis of $N(\mathcal S)$ into anticommuting logical pairs and stabilizers (`stabilizer.logical_operators`) | [Ch 12 §D.6] |
| Symplectic product | $x_A\cdot z_B + z_A\cdot x_B \bmod 2$; equals 1 iff the Paulis anticommute | [Ch 6 §D.8], [Ch 12] |
| Syndrome | The list of check results; depends only on the error | [Ch 2 §D.7], [Ch 4 §D.3] |
| Three-qubit bit-flip code | $\alpha\lvert000\rangle + \beta\lvert111\rangle$ with checks $Z_0Z_1$, $Z_1Z_2$; $[[3,1,1]]$; $P_L = 3p^2 - 2p^3$ under bit flips, $\approx 2p$ under depolarizing noise | [Ch 8] |
| Threshold | Error rate below which growing the code makes logical errors vanish (prov.) | [Ch 22], [PE §3.1] |
| Transversal gate | Gate applied qubit by qubit to a code block; $H^{\otimes7}$ is a logical Hadamard of the Steane code | [Ch 13 §D.3] |
| Two-qubit depolarizing($p$) | One of the 15 non-identity two-qubit Paulis with $p/15$ each; each qubit sees depolarizing($4p/5$) but the two are correlated | [Ch 7 §D.6] |
| Union bound | $\Pr(A_1\cup\dots\cup A_m) \le \sum_i \Pr(A_i)$; the reason Bonferroni works | [Ch 10 §D.4] |
| Union-find decoder | Fast decoder growing clusters around detection events, then peeling a correction (prov.) | [Ch 19] |
| Unitary | $U^\dagger U = I$; every gate is unitary and can be undone | [Ch 6 §D.1] |
| Wald interval | $\hat p \pm 1.96\sqrt{\hat p(1-\hat p)/n}$; fails when failures are rare | [Ch 1 §D.7] |
| Weight | Number of 1s in a bit vector (number of non-identity letters in a Pauli string) | [Ch 3 §D.2], [Ch 6] |
| Wilson interval | Confidence interval for a proportion that behaves well with few failures | [Ch 1 §D.7] |
| XOR ($\oplus$) | Addition mod 2 | [Ch 3 §D.1] |
