# Glossary

*Version 1.2 (2026-11-25; Chapter 6 and 7 terms added). Terms in alphabetical order, with the chapter that defines them ([Ch n]) or the project
explanation ([PE §n]). Terms from chapters not yet written are given a short provisional definition, marked
(prov.), to be checked when the chapter is written.*

| Term | Definition | Where |
|---|---|---|
| Ancilla (measure qubit) | Helper qubit used to measure a check without measuring data qubits directly | [Ch 8], [PE §8] |
| Anticommute | $AB = -BA$; two different non-identity Paulis on one qubit do | [Ch 6 §D.2] |
| Augmented matrix $[A \mid b]$ | Matrix with the right-hand side appended, row-reduced to solve $Ax = b$ | [Ch 3 §D.7] |
| Basis (linear algebra) | Independent set of vectors whose sums give every vector of a subspace | [Ch 3 §D.8] |
| Basis (quantum) | Pair of orthogonal states used for measuring, e.g. Z basis $\{\lvert0\rangle,\lvert1\rangle\}$, X basis $\{\lvert\pm\rangle\}$ | [Ch 5], QFF P1 §2.2 |
| Binary $(x\|z)$ form of a Pauli | Two bit vectors marking bit-flip and phase-flip parts: X=(1\|0), Z=(0\|1), Y=(1\|1) | [Ch 6 §D.8], [Ch 12] |
| Binary symmetric channel BSC($p$) | Each bit flips independently with probability $p$ | [Ch 1 §D.4] |
| Binomial distribution | $P(W = w) = \binom nw p^w(1-p)^{n-w}$, number of successes in $n$ independent trials | [Ch 1 §D.2] |
| Block error | Decoded codeword differs from the sent codeword | [Ch 2], [Ch 4] |
| Bonferroni correction | Divide the significance level by the number of tests to control false alarms over many points | [Ch 10], [Ch 21] |
| Bootstrap | Estimate uncertainty by recomputing an estimate on resampled data | [Ch 22], [PE §3.2] |
| Break-even (pseudo-threshold) | Error rate below which one particular code beats an unprotected (qu)bit; not a threshold | [Ch 2 §D.4], [Ch 9] |
| Circuit-level noise | Every gate, reset, measurement and idle step can fail | [Ch 7 §7.7], [Ch 20] |
| Clash (Pauli strings) | Position where both strings are non-identity and different; strings commute iff the number of clashes is even | [Ch 6 §D.5] |
| Clifford gate | Gate that maps every Pauli string to a Pauli string (up to sign) under conjugation; e.g. H, S, CNOT | [Ch 6 §D.7], [Ch 14] |
| Clopper–Pearson interval | Confidence interval for a proportion built from exact binomial tails | [Ch 1 §D.7] |
| Code capacity | Only data qubits fail, once; checks are perfect | [Ch 7], [Ch 20] |
| Code distance $d$ | Smallest weight of a non-zero codeword (classical) / of an undetectable logical error (quantum) | [Ch 4 §D.4], [Ch 11] |
| Codeword | A word passing every parity check of a code | [Ch 2], [Ch 4] |
| Commute | $AB = BA$ | [Ch 6 §D.2] |
| Conjugate transpose $A^\dagger$ | Transpose and complex-conjugate every entry | [Ch 6 §D.1] |
| Conjugation $UPU^\dagger$ | The error after gate $U$ equivalent to error $P$ before it | [Ch 6 §D.7] |
| Coset (of a code) | Set of all errors with the same syndrome; any two differ by a codeword | [Ch 4 §D.3] |
| Coset leader | A minimum-weight error in a coset, stored by the lookup decoder | [Ch 4 §D.7] |
| Confidence interval (95%) | Range from a recipe that contains the true value in 95% of repetitions | [Ch 1 §D.7] |
| Correlated matching | PyMatching variant (two passes) that exploits the link between X and Z errors | [Ch 24], [PE §4.2] |
| Coverage | Fraction of repeated experiments whose interval contains the true value | [Ch 1, Ex. 1.13] |
| Crossing | Error rate at which the logical-error curves of two distances meet | [Ch 22], [PE §4.1] |
| Decoder | Classical algorithm from syndrome (or detection events) to a correction | [Ch 2], [Ch 18] |
| Density matrix $\rho$ | $\sum_k q_k\lvert\psi_k\rangle\langle\psi_k\rvert$; describes a random mixture of states; diagonal = Z-basis probabilities | [Ch 7 §D.5] |
| Detector / detection event | Parity of measurements fixed in the absence of errors / one that came out wrong | [Ch 17], [PE §3.1] |
| Depolarizing noise (repo convention) | With probability $p$, apply X, Y or Z, each with $p/3$; flips a given readout with $2p/3$; fully mixing at $p = 3/4$ | [Ch 7 §D.2–D.5] |
| DEP / TWIN | Phase 10's reduced noise models: linked / independent X and Z errors with equal rates | [Ch 20], [PE §3.3] |
| Dot product mod 2 | Parity of the overlap of two bit vectors | [Ch 3 §D.3] |
| Eigenvector / eigenvalue | $Av = \lambda v$ with $v \ne 0$; Paulis have eigenvalues $\pm1$ only | [Ch 6 §D.3], QFF P1 §3.5 |
| Encoding | Map from information to a codeword (classical) or code state (quantum) | [Ch 2], [Ch 8] |
| Error pattern | List of which bits (qubits) were hit by an error | [Ch 1 §D.2] |
| Expectation value $\langle P\rangle$ | Average measurement result $\langle\psi\rvert P\lvert\psi\rangle$; $\Pr(+1) = (1+\langle P\rangle)/2$ | [Ch 6 §D.3] |
| GF(2) | The field $\{0,1\}$ with XOR as addition and AND as multiplication | [Ch 3 §D.1] |
| Generator matrix $G$ | Rows form a basis of a linear code; encoding $c = mG$ | [Ch 4 §D.2] |
| Hamming distance | Number of positions where two words differ: $d(u,v) = \mathrm{wt}(u + v)$ | [Ch 3 §D.2] |
| Hamming(7,4) | $[7,4,3]$ code whose parity-check columns are the numbers 1–7 in binary | [Ch 4 §D.5] |
| Hermitian | $A^\dagger = A$; describes an observable (measurement) | [Ch 6 §D.1], QFF P1 §3.6 |
| Independence | $P(E \text{ and } F) = P(E)P(F)$ | [Ch 1 §D.1] |
| Kraus operators | Matrices $K_j$ with $\rho\mapsto\sum_j K_j\rho K_j^\dagger$ and $\sum_j K_j^\dagger K_j = I$; for a Pauli channel $\sqrt{p_P}\,P$ | [Ch 7 §D.5] |
| Linear code $[n,k,d]$ | Subspace of $\mathbb F_2^n$ of dimension $k$ and distance $d$ | [Ch 4 §D.1] |
| Logical error | Decoding leaves the encoded information changed | [Ch 2], [Ch 8], [PE §1.4] |
| Logical qubit | Protected qubit stored in many physical qubits | [PE §1.4], [Ch 8] |
| Majority vote | Output the value held by more than half of the copies | [Ch 2 §D.2] |
| Maximally mixed state $I/2$ | Gives 50/50 results in every basis; depolarizing(3/4) sends every qubit state there | [Ch 7 §D.5] |
| McNemar's test | Paired test using only the samples where exactly one of two methods fails | [Ch 24], [PE §4.2] |
| Memory experiment | Store a known logical state, run rounds of error correction, check it at the end | [Ch 17], [PE §3.1] |
| Monte Carlo simulation | Estimating a probability by repeating a random experiment many times | [Ch 1 §D.5] |
| MWPM | Minimum-weight perfect matching: pair detection events with minimum total weight | [Ch 19] |
| No-cloning theorem | An unknown quantum state cannot be copied | [Ch 5 §5.9], QFF P3 §1.5 |
| Noise model | Assumption stating which Pauli errors occur where, and how often; every simulated result is conditional on it | [Ch 7 §D.1] |
| Null space | All $x$ with $Ax = 0$; has $2^{n - \mathrm{rank}}$ elements over GF(2) | [Ch 3 §D.7] |
| Paired comparison | Two methods evaluated on exactly the same samples | [Ch 24] |
| Parity check | XOR of a subset of bits; 0 for every codeword | [Ch 2 §D.7], [Ch 3] |
| Parity-check matrix $H$ | Rows are parity checks; codewords satisfy $Hc = 0$ | [Ch 4 §D.2] |
| Pauli channel | Applies $I, X, Y, Z$ with probabilities $p_I, p_X, p_Y, p_Z$; stored in the repository as a dict | [Ch 7 §D.2] |
| Pauli operators $X, Y, Z$ | Bit flip, both ($Y = iXZ$), phase flip; the error basis of QEC | [Ch 6 §D.2] |
| Pauli string | Tensor product of single-qubit Paulis, written as a label such as `"ZZI"` (letter $q$ on qubit $q$) | [Ch 6 §D.4] |
| Per-shot / per-round rate | Failures per experiment of $d$ rounds / converted via $s = \frac12(1-(1-2e)^d)$ | [Ch 22], [PE §3.1] |
| Perfect code | Uses every syndrome for a correctable error; Hamming codes are perfect | [Ch 4 §D.7] |
| Phenomenological noise | Data errors before each round plus measurement errors; gates perfect | [Ch 7], [Ch 20] |
| Pivot / free column | Columns with / without a leading 1 after row reduction | [Ch 3 §D.6] |
| Pre-registration (pass rule) | Analysis and success criterion fixed before seeing data | [Ch 10], [PE §3.4] |
| Projector $(I \pm P)/2$ | Keeps the part of a state with $P = \pm1$; used to compute Pauli measurements | [Ch 6 §D.6] |
| Rank | Number of independent rows = number of pivots | [Ch 3 §D.6] |
| Rate (of a code) | $k/n$, information bits per stored bit | [Ch 2 §D.1] |
| Reduced row echelon form (rref) | Matrix form with leading 1s, each alone in its column | [Ch 3 §D.6] |
| Repetition code | Encode one bit as $n$ copies; $[n,1,n]$ | [Ch 2] |
| Seed | Starting value of a pseudo-random generator; same seed, same numbers | [Ch 1 §D.9] |
| Shot | One complete run of a simulated experiment | [Ch 1 §D.5], [PE §3.1] |
| Stabilizer | Check operator equal to $+1$ on every code state (prov.) | [Ch 11] |
| Standard error | Typical size of the error of an estimate; $\sqrt{p(1-p)/n}$ for a proportion | [Ch 1 §D.6] |
| Surface code (rotated) | Code on a $d\times d$ grid of data qubits with local checks; $2d^2 - 1$ qubits (prov.) | [Ch 16] |
| Symplectic product | $x_A\cdot z_B + z_A\cdot x_B \bmod 2$; equals 1 iff the Paulis anticommute | [Ch 6 §D.8], [Ch 12] |
| Syndrome | The list of check results; depends only on the error | [Ch 2 §D.7], [Ch 4 §D.3] |
| Threshold | Error rate below which growing the code makes logical errors vanish (prov.) | [Ch 22], [PE §3.1] |
| Two-qubit depolarizing($p$) | One of the 15 non-identity two-qubit Paulis with $p/15$ each; each qubit sees depolarizing($4p/5$) but the two are correlated | [Ch 7 §D.6] |
| Union-find decoder | Fast decoder growing clusters around detection events, then peeling a correction (prov.) | [Ch 19] |
| Unitary | $U^\dagger U = I$; every gate is unitary and can be undone | [Ch 6 §D.1] |
| Wald interval | $\hat p \pm 1.96\sqrt{\hat p(1-\hat p)/n}$; fails when failures are rare | [Ch 1 §D.7] |
| Weight | Number of 1s in a bit vector (number of non-identity letters in a Pauli string) | [Ch 3 §D.2], [Ch 6] |
| Wilson interval | Confidence interval for a proportion that behaves well with few failures | [Ch 1 §D.7] |
| XOR ($\oplus$) | Addition mod 2 | [Ch 3 §D.1] |
