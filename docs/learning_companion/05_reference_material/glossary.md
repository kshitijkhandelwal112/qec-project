# Glossary

*Version 1 (2026-11-25). Terms in alphabetical order, with the chapter that defines them ([Ch n]) or the project
explanation ([PE §n]). Terms from chapters not yet written are given a short provisional definition, marked
(prov.), to be checked when the chapter is written.*

| Term | Definition | Where |
|---|---|---|
| Ancilla (measure qubit) | Helper qubit used to measure a check without measuring data qubits directly | [Ch 8], [PE §8] |
| Augmented matrix $[A \mid b]$ | Matrix with the right-hand side appended, row-reduced to solve $Ax = b$ | [Ch 3 §D.7] |
| Basis (linear algebra) | Independent set of vectors whose sums give every vector of a subspace | [Ch 3 §D.8] |
| Basis (quantum) | Pair of orthogonal states used for measuring, e.g. Z basis $\{\lvert0\rangle,\lvert1\rangle\}$, X basis $\{\lvert\pm\rangle\}$ | [Ch 5], QFF P1 §2.2 |
| Binary symmetric channel BSC($p$) | Each bit flips independently with probability $p$ | [Ch 1 §D.4] |
| Binomial distribution | $P(W = w) = \binom nw p^w(1-p)^{n-w}$, number of successes in $n$ independent trials | [Ch 1 §D.2] |
| Block error | Decoded codeword differs from the sent codeword | [Ch 2], [Ch 4] |
| Bonferroni correction | Divide the significance level by the number of tests to control false alarms over many points | [Ch 10], [Ch 21] |
| Bootstrap | Estimate uncertainty by recomputing an estimate on resampled data | [Ch 22], [PE §3.2] |
| Break-even (pseudo-threshold) | Error rate below which one particular code beats an unprotected (qu)bit; not a threshold | [Ch 2 §D.4], [Ch 9] |
| Circuit-level noise | Every gate, reset, measurement and idle step can fail | [Ch 7 §7.7], [Ch 20] |
| Clopper–Pearson interval | Confidence interval for a proportion built from exact binomial tails | [Ch 1 §D.7] |
| Code capacity | Only data qubits fail, once; checks are perfect | [Ch 7], [Ch 20] |
| Code distance $d$ | Smallest weight of a non-zero codeword (classical) / of an undetectable logical error (quantum) | [Ch 4 §D.4], [Ch 11] |
| Codeword | A word passing every parity check of a code | [Ch 2], [Ch 4] |
| Coset (of a code) | Set of all errors with the same syndrome; any two differ by a codeword | [Ch 4 §D.3] |
| Coset leader | A minimum-weight error in a coset, stored by the lookup decoder | [Ch 4 §D.7] |
| Confidence interval (95%) | Range from a recipe that contains the true value in 95% of repetitions | [Ch 1 §D.7] |
| Correlated matching | PyMatching variant (two passes) that exploits the link between X and Z errors | [Ch 24], [PE §4.2] |
| Coverage | Fraction of repeated experiments whose interval contains the true value | [Ch 1, Ex. 1.13] |
| Crossing | Error rate at which the logical-error curves of two distances meet | [Ch 22], [PE §4.1] |
| Decoder | Classical algorithm from syndrome (or detection events) to a correction | [Ch 2], [Ch 18] |
| Detector / detection event | Parity of measurements fixed in the absence of errors / one that came out wrong | [Ch 17], [PE §3.1] |
| Depolarizing noise (repo convention) | With probability $p$, apply X, Y or Z, each with $p/3$ | [Ch 7] |
| DEP / TWIN | Phase 10's reduced noise models: linked / independent X and Z errors with equal rates | [Ch 20], [PE §3.3] |
| Dot product mod 2 | Parity of the overlap of two bit vectors | [Ch 3 §D.3] |
| Encoding | Map from information to a codeword (classical) or code state (quantum) | [Ch 2], [Ch 8] |
| Error pattern | List of which bits (qubits) were hit by an error | [Ch 1 §D.2] |
| GF(2) | The field $\{0,1\}$ with XOR as addition and AND as multiplication | [Ch 3 §D.1] |
| Generator matrix $G$ | Rows form a basis of a linear code; encoding $c = mG$ | [Ch 4 §D.2] |
| Hamming distance | Number of positions where two words differ: $d(u,v) = \mathrm{wt}(u + v)$ | [Ch 3 §D.2] |
| Hamming(7,4) | $[7,4,3]$ code whose parity-check columns are the numbers 1–7 in binary | [Ch 4 §D.5] |
| Independence | $P(E \text{ and } F) = P(E)P(F)$ | [Ch 1 §D.1] |
| Linear code $[n,k,d]$ | Subspace of $\mathbb F_2^n$ of dimension $k$ and distance $d$ | [Ch 4 §D.1] |
| Logical error | Decoding leaves the encoded information changed | [Ch 2], [Ch 8], [PE §1.4] |
| Logical qubit | Protected qubit stored in many physical qubits | [PE §1.4], [Ch 8] |
| Majority vote | Output the value held by more than half of the copies | [Ch 2 §D.2] |
| McNemar's test | Paired test using only the samples where exactly one of two methods fails | [Ch 24], [PE §4.2] |
| Memory experiment | Store a known logical state, run rounds of error correction, check it at the end | [Ch 17], [PE §3.1] |
| Monte Carlo simulation | Estimating a probability by repeating a random experiment many times | [Ch 1 §D.5] |
| MWPM | Minimum-weight perfect matching: pair detection events with minimum total weight | [Ch 19] |
| No-cloning theorem | An unknown quantum state cannot be copied | [Ch 5 §5.9], QFF P3 §1.5 |
| Null space | All $x$ with $Ax = 0$; has $2^{n - \mathrm{rank}}$ elements over GF(2) | [Ch 3 §D.7] |
| Paired comparison | Two methods evaluated on exactly the same samples | [Ch 24] |
| Parity check | XOR of a subset of bits; 0 for every codeword | [Ch 2 §D.7], [Ch 3] |
| Parity-check matrix $H$ | Rows are parity checks; codewords satisfy $Hc = 0$ | [Ch 4 §D.2] |
| Pauli operators $X, Y, Z$ | Bit flip, both, phase flip; the error basis of QEC | [Ch 6] |
| Per-shot / per-round rate | Failures per experiment of $d$ rounds / converted via $s = \frac12(1-(1-2e)^d)$ | [Ch 22], [PE §3.1] |
| Perfect code | Uses every syndrome for a correctable error; Hamming codes are perfect | [Ch 4 §D.7] |
| Phenomenological noise | Data errors before each round plus measurement errors; gates perfect | [Ch 7], [Ch 20] |
| Pivot / free column | Columns with / without a leading 1 after row reduction | [Ch 3 §D.6] |
| Pre-registration (pass rule) | Analysis and success criterion fixed before seeing data | [Ch 10], [PE §3.4] |
| Rank | Number of independent rows = number of pivots | [Ch 3 §D.6] |
| Rate (of a code) | $k/n$, information bits per stored bit | [Ch 2 §D.1] |
| Reduced row echelon form (rref) | Matrix form with leading 1s, each alone in its column | [Ch 3 §D.6] |
| Repetition code | Encode one bit as $n$ copies; $[n,1,n]$ | [Ch 2] |
| Seed | Starting value of a pseudo-random generator; same seed, same numbers | [Ch 1 §D.9] |
| Shot | One complete run of a simulated experiment | [Ch 1 §D.5], [PE §3.1] |
| Stabilizer | Check operator equal to $+1$ on every code state (prov.) | [Ch 11] |
| Standard error | Typical size of the error of an estimate; $\sqrt{p(1-p)/n}$ for a proportion | [Ch 1 §D.6] |
| Surface code (rotated) | Code on a $d\times d$ grid of data qubits with local checks; $2d^2 - 1$ qubits (prov.) | [Ch 16] |
| Syndrome | The list of check results; depends only on the error | [Ch 2 §D.7], [Ch 4 §D.3] |
| Threshold | Error rate below which growing the code makes logical errors vanish (prov.) | [Ch 22], [PE §3.1] |
| Union-find decoder | Fast decoder growing clusters around detection events, then peeling a correction (prov.) | [Ch 19] |
| Wald interval | $\hat p \pm 1.96\sqrt{\hat p(1-\hat p)/n}$; fails when failures are rare | [Ch 1 §D.7] |
| Weight | Number of 1s in a bit vector (number of non-identity letters in a Pauli string) | [Ch 3 §D.2], [Ch 6] |
| Wilson interval | Confidence interval for a proportion that behaves well with few failures | [Ch 1 §D.7] |
| XOR ($\oplus$) | Addition mod 2 | [Ch 3 §D.1] |
