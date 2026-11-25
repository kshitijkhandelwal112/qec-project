# Chapter 13. CSS Codes and the Steane Code

*Volume II, Chapter 13. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time: 4–6 hours.
Target level: L2 (derive the CSS condition, $k$ and $d$ of a CSS code, the Steane code's states and failing counts),
with L3/L4 for experiment E5.1. This chapter closes repository Phase 5.*

*Section numbering.* The syllabus outline numbers this chapter's topics 13.1–13.6; here they are D.1–D.6 in the same
order.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** how a quantum code can be built from classical parity-check matrices $H_X$ and $H_Z$, and why $X$-type
   checks detect phase flips while $Z$-type checks detect bit flips.
2. **Derive** the CSS condition $H_XH_Z^{T} = 0$ from the symplectic test of Chapter 12, and the formulas
   $k = n - \operatorname{rank}H_X - \operatorname{rank}H_Z$ and $d = \min(d_X, d_Z)$.
3. **Construct** the Steane $[[7,1,3]]$ code from the Hamming(7,4) code; write its logical states as sums over
   classical codewords; explain its encoding circuit and its transversal Hadamard.
4. **Decode** the Steane code as two Hamming decoders, and compare with the repository's joint lookup table.
5. **Derive by hand** the 147 failing weight-2 errors, and explain the break-even point $p = 0.0811$.
6. **Read** experiment E5.1: its arms, its pass rule, its numbers, and what it does and does not show.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Parity-check matrix, codewords $= \{c : Hc = 0\}$, generator view | Chapter 4 §D.1–D.2 | D.1 |
| Hamming(7,4): columns are the numbers 1–7 in binary; syndrome = position | Chapter 4 §D.5–D.6 | D.3, D.4 |
| Row space, null space, rank over GF(2) | Chapter 3 §D.6–D.7 | D.2, D.3 |
| Check matrix $H = (H_X\vert H_Z)$, commutation test (12.4), syndrome (12.5), $k = n - \operatorname{rank}$ | Chapter 12 §D.4–D.5 | D.1, D.2 |
| Normalizer, logical operators, distance, (11.11) | Chapter 11 §D.7–D.8 | D.2, D.5 |
| Exact $P_L = \sum_w N_w(p/3)^w(1-p)^{n-w}$; break-even is not a threshold | Chapter 10 §D.1; Chapter 9 §D.8 | D.5 |
| Pass rules fixed in advance, Bonferroni, Wilson intervals, two arms | Chapter 10 §D.2–D.4 | D.6 |
| Hadamard swaps $X$ and $Z$: $HXH = Z$ | Chapter 6 §D.7 | D.3 |

## C. Motivation and intuition

The Shor code (Chapter 9) protected against bit flips with one classical code and against phase flips with another,
nested inside each other. It worked, but it used 9 qubits, and its two layers looked rather different.

Calderbank, Shor and Steane (1996; ESTABLISHED) found a cleaner recipe. Take two classical parity-check matrices:

- Use the rows of $H_Z$ as **$Z$-type checks** (a $Z$ on every position where the row has a 1). By Chapter 12's (12.5),
  they see only the bit-flip part $x_e$ of an error: $s_Z = H_Zx_e$. This is exactly classical syndrome decoding of the
  bit-flip pattern.
- Use the rows of $H_X$ as **$X$-type checks**. They see only the phase-flip part: $s_X = H_Xz_e$. Classical decoding
  again, of the phase-flip pattern.

The only thing that can go wrong is that the checks fail to commute. An $X$-type check and a $Z$-type check clash at
every position where both have a 1, so they commute iff they overlap on an **even** number of positions. That single
condition, $H_XH_Z^{T} = 0$, is all a pair of classical codes has to satisfy.

The most famous example uses the *same* matrix twice: the Hamming(7,4) matrix of Chapter 4, whose rows overlap
pairwise on 2 positions and have 4 ones each. The result is Steane's $[[7,1,3]]$ code: one logical qubit in seven
physical ones, correcting any single-qubit error, and decodable by running the Hamming decoder of Chapter 4 twice. The
repository implements it in `codes.steane_code()` with `stabilizer.css_stabilizers(hamming, hamming)` and tests it in
experiment E5.1.

The rotated surface code of Chapter 16 is also a CSS code; so everything in this chapter about separate $X$ and $Z$
decoding carries over to the project's main experiments.

## D. Formal theory

### D.1 Building quantum codes from two classical codes

**Definition (CSS code).** Let $H_X\in\mathbb F_2^{m_X\times n}$ and $H_Z\in\mathbb F_2^{m_Z\times n}$ be binary matrices with
$H_XH_Z^{T} = 0$. The **CSS code** $\mathrm{CSS}(H_X, H_Z)$ is the stabilizer code with generators

$$
X^{\mathbf r} = \bigotimes_j X^{r_j}\ \ (\mathbf r \text{ a row of } H_X), \qquad
Z^{\mathbf r} = \bigotimes_j Z^{r_j}\ \ (\mathbf r \text{ a row of } H_Z), \tag{13.1}
$$

that is, with check matrix

$$
H = \begin{pmatrix} H_X & 0\\ 0 & H_Z\end{pmatrix}. \tag{13.2}
$$

Example: the row $0001111$ of $H_X$ becomes the check `IIIXXXX`; the same row in $H_Z$ becomes `IIIZZZZ`. The
repository's `stabilizer.css_check_matrix(hx, hz)` builds (13.2), and `css_stabilizers` lists the labels, $X$-type
checks first.

**Syndromes split.** With (13.2), Chapter 12's syndrome formula $s = H_Xz_e + H_Zx_e$ separates into two independent
pieces:

$$
s_X = H_X\, z_e \quad(\text{the } X\text{-type checks see phase flips}),\qquad
s_Z = H_Z\, x_e \quad(\text{the } Z\text{-type checks see bit flips}). \tag{13.3}
$$

So the quantum decoding problem splits into two **classical** decoding problems: find the bit-flip pattern from $s_Z$ with
the classical code $\ker H_Z$, and find the phase-flip pattern from $s_X$ with the classical code $\ker H_X$. A $Y$ error
has both parts and appears in both halves. (This is the sense in which a CSS code is "two classical codes".)

**Many codes in this project are CSS.** The three-qubit code has no $X$-type checks ($H_X$ empty, $H_Z$ = the
repetition-code matrix). The Shor code has $H_Z$ = three copies of the repetition matrix, one per block, and
$H_X = \left(\begin{smallmatrix}111111000\\000111111\end{smallmatrix}\right)$ (verified: `css_stabilizers` on these matrices gives
the eight Shor checks). $[[4,2,2]]$ has $H_X = H_Z = (1111)$. The five-qubit code is **not** CSS: its checks mix $X$ and
$Z$ (Chapter 11 §D.9). The rotated surface code is CSS (Chapter 16).

### D.2 The CSS condition, $k$ and $d$

**The condition (DERIVED).** For the check matrix (13.2), Chapter 12's commutation test (12.4) reads

$$
H\Lambda H^{T} = \begin{pmatrix} 0 & H_XH_Z^{T}\\ H_ZH_X^{T} & 0\end{pmatrix} = 0
\iff H_XH_Z^{T} = 0 \pmod 2. \tag{13.4}
$$

(The diagonal blocks vanish because two $X$-type checks never clash, nor do two $Z$-type checks.) Entry $(i,j)$ of
$H_XH_Z^{T}$ is the overlap of $X$-row $i$ and $Z$-row $j$ mod 2. So: **every $X$-type check must overlap every $Z$-type
check on an even number of qubits.** If not, `css_check_matrix` raises `ValueError` (verified on $H_X = (110)$,
$H_Z = (100)$, i.e. `XXI` with `ZII`, which clash once).

An equivalent way to say it, useful for the Steane code: $H_ZH_X^{T} = 0$ means every row of $H_X$ is a codeword of the
classical code $\ker H_Z$. In words, *the $X$-type checks, read as bit strings, must themselves pass the $Z$-type parity
checks.*

**Number of logical qubits.** The rank of the block matrix (13.2) is $\operatorname{rank}H_X + \operatorname{rank}H_Z$ (the two
blocks occupy different columns, so no row of one can help reduce a row of the other). By (12.6):

$$
k = n - \operatorname{rank}H_X - \operatorname{rank}H_Z. \tag{13.5}
$$

Steane: $7 - 3 - 3 = 1$. Shor: $9 - 2 - 6 = 1$. $[[4,2,2]]$: $4 - 1 - 1 = 2$ (all verified).

**Logical operators and distance (DERIVED).**
- A pure-$X$ string $X^{\mathbf a}$ commutes with all $X$ checks automatically, and with all $Z$ checks iff $H_Z\mathbf a = 0$.
  It is a stabilizer iff $\mathbf a$ is in the row space of $H_X$. So the $X$-type logical operators are
  $X^{\mathbf a}$ with $\mathbf a \in \ker H_Z \smallsetminus \operatorname{row}(H_X)$, and similarly $Z^{\mathbf b}$ with
  $\mathbf b\in\ker H_X\smallsetminus\operatorname{row}(H_Z)$.
- Let $d_X$ be the smallest weight of such an $\mathbf a$ and $d_Z$ that of such a $\mathbf b$. Then

$$
d = \min(d_X, d_Z). \tag{13.6}
$$

*Proof.* Pure strings give $d\le\min(d_X,d_Z)$. Conversely, any logical operator is, up to phase, $X^{\mathbf a}Z^{\mathbf b}$ with
$H_Z\mathbf a = 0$ and $H_X\mathbf b = 0$ (zero syndrome, by (13.3)). If it is not a stabilizer, then $\mathbf a\notin\operatorname{row}H_X$
or $\mathbf b\notin\operatorname{row}H_Z$. In the first case $X^{\mathbf a}$ alone is a logical operator, of weight
$\le$ the weight of $X^{\mathbf a}Z^{\mathbf b}$; in the second case, $Z^{\mathbf b}$ alone. So no mixed logical operator is
lighter than the lightest pure one. ∎ (Checked: $(d_X, d_Z) = (3,3)$ for Steane and Shor, $(2,2)$ for $[[4,2,2]]$, matching
`stabilizer.distance`.)

Note the asymmetry this allows: a code can be much better against one kind of error than the other. The three-qubit code
is the extreme case: $d_X = 3$ (the lightest pure-$X$ logical is `XXX`) but $d_Z = 1$ (`ZII`), so $d = 1$.

### D.3 The Steane $[[7,1,3]]$ code from Hamming(7,4)

**The matrix.** The repository uses the Hamming(7,4) check matrix of Chapter 4, whose column $j$ (counting from 0) is
the number $j+1$ in binary, top row most significant:

$$
\mathbf h = \begin{pmatrix} 0&0&0&1&1&1&1\\ 0&1&1&0&0&1&1\\ 1&0&1&0&1&0&1\end{pmatrix}.
$$

**Why $\mathbf h$ can be used twice.** Each row has 4 ones, and any two rows share exactly 2 positions (verified). So
every entry of $\mathbf h\mathbf h^{T}$ is even: $\mathbf h\mathbf h^{T} = 0$, and (13.4) holds with $H_X = H_Z = \mathbf h$. The six
generators are

$$
\texttt{IIIXXXX},\ \texttt{IXXIIXX},\ \texttt{XIXIXIX},\ \texttt{IIIZZZZ},\ \texttt{IZZIIZZ},\ \texttt{ZIZIZIZ}, \tag{13.7}
$$

exactly `steane_code().stabilizers` (verified). $k = 7 - 3 - 3 = 1$.

**Two classical codes hidden inside.** Two sets of 7-bit words matter (both verified by listing):

| Set | Size | Weights | Name |
|---|---|---|---|
| $\ker\mathbf h$ (the Hamming code) | 16 | 0 (×1), 3 (×7), 4 (×7), 7 (×1) | $[7,4,3]$ |
| $\operatorname{row}\mathbf h$ (sums of rows) | 8 | 0 (×1), 4 (×7) | $[7,3,4]$, the "dual" |

The row space sits inside the Hamming code ($\mathbf h\mathbf h^{T} = 0$ says exactly that). The words in $\ker\mathbf h$ but not
in $\operatorname{row}\mathbf h$ are the eight **odd-weight** Hamming codewords: seven of weight 3 and $1111111$.

**Logical operators and distance.** By D.2, $X$-type logicals are $X^{\mathbf a}$ with $\mathbf a$ an odd-weight Hamming codeword.
The lightest have weight 3, e.g. $\mathbf a = 1110000$ (`XXXIIII`, which `stabilizer.logical_operators` returns) or
$0010110$; the repository chooses the symmetric representative $\bar X =$ `XXXXXXX`. Since $H_X = H_Z$, the same holds for
$Z$: $\bar Z =$ `ZZZZZZZ` $\sim$ `ZZZIIII`. So $d_X = d_Z = 3$ and $d = 3$: **$[[7,1,3]]$**. (Equivalence:
`XXXXXXX`$\cdot$`XXXIIII` $=$ `IIIXXXX`, a generator; verified.)

**The logical states (DERIVED).** Let $W = \operatorname{row}\mathbf h$, the 8 words of even weight. Then

$$
|0_L\rangle = \frac{1}{\sqrt8}\sum_{\mathbf c\in W}|\mathbf c\rangle, \qquad
|1_L\rangle = \bar X|0_L\rangle = \frac{1}{\sqrt8}\sum_{\mathbf c\in W}|\mathbf c\oplus1111111\rangle. \tag{13.8}
$$

*Why.* (i) Each $|\mathbf c\rangle$ with $\mathbf c\in W\subseteq\ker\mathbf h$ passes every $Z$-type check: $Z^{\mathbf r}|\mathbf c\rangle =
(-1)^{\mathbf r\cdot\mathbf c}|\mathbf c\rangle = |\mathbf c\rangle$. (ii) An $X$-type check $X^{\mathbf r}$ maps $|\mathbf c\rangle$ to
$|\mathbf c\oplus\mathbf r\rangle$; as $\mathbf c$ runs over $W$, so does $\mathbf c\oplus\mathbf r$ ($W$ is closed under XOR), so the sum is
unchanged. (iii) $\bar Z = Z^{1111111}$ gives $(-1)^{\text{weight of }\mathbf c} = +1$ on every term of $|0_L\rangle$ (weights 0 and
4) and $-1$ on every term of $|1_L\rangle$ (weights 7 and 3). So $|0_L\rangle$ is the $\bar Z = +1$ code state. The eight words of
$W$ are $0000000, 0001111, 0110011, 0111100, 1010101, 1011010, 1100110, 1101001$, the list in `docs/study/phase5.md`.
(Both states in (13.8) equal `steane.encode([1, 0])` and `steane.encode([0, 1])` exactly; verified, and
`tests/test_codes.py::test_steane_encoding_by_hand` asserts the same.)

**The encoding circuit, in outline.** `codes.steane_code()` places the data qubit on qubit 2 and applies:

1. $\text{CNOT}(2\to4)$, $\text{CNOT}(2\to5)$: spreads $\alpha|0\rangle + \beta|1\rangle$ into
   $\alpha|0000000\rangle + \beta|0010110\rangle$. The word $0010110$ (support $\{2,4,5\}$) is a weight-3 logical $X$ support, so the
   two branches already differ by a logical $X$.
2. $H$ on qubits 3, 1, 0, then CNOTs from each of them to the other qubits of "its" check (3 to 4, 5, 6; 1 to 2, 5, 6;
   0 to 2, 4, 6). Qubits 3, 1, 0 are the positions where exactly one row of $\mathbf h$ has a 1 (columns 3, 1, 0 are unit
   vectors; verified). A Hadamard puts such a qubit in $|+\rangle = (|0\rangle+|1\rangle)/\sqrt2$, and the CNOTs then add "this
   check's row, or not" to every branch. After all three, each branch is summed over $W$: (13.8).

(The repository checks the circuit two ways: against (13.8), and against a construction that only uses the stabilizers,
`test_steane_circuit_matches_the_projector_construction`. Chapter 14 shows how to verify such circuits without state
vectors.)

**A bonus: the transversal Hadamard (ESTABLISHED).** Apply $H$ to all seven qubits. Since $HXH = Z$ and $HZH = X$, this maps
the $X$-type checks $X^{\mathbf r}$ to $Z^{\mathbf r}$ and vice versa; because $H_X = H_Z$, the set of checks is unchanged, so the
code space is mapped to itself. It also maps $\bar X = X^{\otimes7}$ to $Z^{\otimes7} = \bar Z$ and back. So $H^{\otimes7}$ acts as a
logical Hadamard (verified with the statevector simulator; `test_steane_hadamard_on_every_qubit_is_a_logical_hadamard`).
Gates that act qubit by qubit like this cannot spread one error to several qubits of the same block, which is why they are
prized in fault-tolerant computing. The project does not use logical gates; this is context only.

### D.4 Decoding $X$ and $Z$ errors separately

**The syndrome is two Hamming syndromes.** By (13.3), the six syndrome bits are $(s_X\vert s_Z) = (\mathbf hz_e\mid\mathbf hx_e)$, the
$X$-check half first as in the repository. Each half is a Hamming(7,4) syndrome, and by Chapter 4 §D.6 a single flip at
qubit $j$ produces column $j$, the binary number $j+1$.

*Example.* $X$ on qubit 4: $s_X = 000$, $s_Z =$ column 4 $= 101 = 5$, "position 5", i.e. qubit 4. $Y$ on qubit 2:
$s_X = s_Z = 011 = 3$, both halves point at qubit 2: the syndrome is $(0,1,1,0,1,1)$ (verified).

**The separate decoder.** Decode each half with the Hamming rule of Chapter 4: if $s_Z\neq0$, apply $X$ to the qubit it names;
if $s_X\ne0$, apply $Z$ to the qubit it names. A $Y$ error gets both an $X$ and a $Z$ correction on the same qubit, i.e. a
$Y$ (up to phase). All 21 single-qubit errors have 21 different non-zero syndromes and are corrected (verified; this is
`test_steane_syndromes` and `test_steane_corrects_every_single_qubit_pauli_error`).

**When does separate decoding fail? (DERIVED).** After correction, the $x$ part of the residual has zero $Z$-syndrome, so it
is a Hamming codeword; it is a stabilizer iff it has *even* weight ($\in W$) and a logical $X$ iff it has *odd* weight
(D.3). The same holds for the $z$ part. A Hamming decoder corrects a single flip and turns any two flips into a weight-3
codeword (it "corrects" the third bit of a line). So, for an error of weight 2, separate decoding fails iff **both qubits
have an $X$ part, or both have a $Z$ part.**

**The repository does something different: a joint table.** `StabilizerCode` stores, for each of the $2^6 = 64$ syndromes,
the lightest *Pauli* error with that syndrome, $Y$ errors included, chosen by the tie-break of Chapter 8 §D.3. This
"joint" decoder knows that a $Y$ is one error, not two. For the surface code this matters (Chapter 18: E8.1 finds 132
failing weight-2 errors for the joint table against 144 for separate decoding at $d = 3$). For the Steane code, D.5
shows that it makes no difference to the counts.

### D.5 The failing counts: 147 of weight 2, and break-even at 0.0811

**Weight 2, by hand.** There are $\binom72 = 21$ pairs of qubits and $3\times3 = 9$ letter pairs: 189 errors.

| Letters | Errors | Joint table fails | Separate decoder fails | Why |
|---|---|---|---|---|
| $X$ and $X$ | 21 | 21 | 21 | two bit flips look like one flip on a third qubit; "fixing" it completes a weight-3 logical $X$ |
| $Z$ and $Z$ | 21 | 21 | 21 | the same for phase flips |
| $Y$ and $Y$ | 21 | 21 | 21 | both at once |
| mixed ($XZ$, $XY$, $YZ$ in either order) | 126 | 84 | 84 | see below |
| **total** | 189 | **147** | **147** | |

*The mixed errors (DERIVED).* Take $X_iZ_j$ with $i \ne j$. Its syndrome is $(s_X, s_Z) = (\mathbf h_j, \mathbf h_i)$ (columns of
$\mathbf h$), two different non-zero halves. Let $\ell$ be the qubit with $\mathbf h_\ell = \mathbf h_i\oplus\mathbf h_j$ (the third point of the
"line" $i, j, \ell$; $\{i,j,\ell\}$ is the support of a weight-3 codeword). Two other weight-2 errors have the same syndrome:
$Y_iZ_\ell$ ($x$ part at $i$; $z$ part $\mathbf h_i\oplus\mathbf h_\ell = \mathbf h_j$) and $X_\ell Y_j$ ($z$ part at $j$; $x$ part
$\mathbf h_\ell\oplus\mathbf h_j = \mathbf h_i$). These three differ pairwise by $Z_iZ_jZ_\ell$ or $X_iX_jX_\ell$ (up to phase), which are logical
operators. So the 126 mixed errors fall into **42 triples** sharing a syndrome, and any decoder can save at most one per
triple: at least 84 fail. Both decoders save exactly one (verified: 42 syndromes, three errors each, products logical; one
saved per triple).

*Which one is saved differs.* The separate decoder always saves $X_iZ_j$ (it treats the two halves independently). The
joint table saves whichever error comes first in its listing order. Example: $X_0Z_5$, $Y_0Z_6$ and $X_6Y_5$ share a syndrome
($\mathbf h_0\oplus\mathbf h_5 = 001\oplus110 = 111 = \mathbf h_6$); the joint table stores and saves $X_6Y_5$ (`IIIIIYX`), the separate
decoder saves $X_0Z_5$ (verified). Same count, different survivors.

The separate-decoder count 147 was derived by hand in the repository's study note and labelled "DERIVED by hand only";
it is now confirmed by two implementations (this companion's own Hamming decoder, and
`decoders.pauli_failing_counts` with `decoders.LookupDecoder`, which `tests/test_decoders.py::test_separate_decoding_of_the_shor_and_steane_codes` also asserts).

**All weights (SIMULATED by exhaustive enumeration).** Listing all $4^7 = 16{,}384$ errors:

$$
N_w = 0,\ 0,\ 147,\ 693,\ 2226,\ 3822,\ 3675,\ 1725 \qquad (w = 0,\dots,7). \tag{13.9}
$$

for the joint table (`count_failing_patterns_by_weight`, also pinned in `scripts/phase5_steane.py`). The separate
decoder gives **the same counts at every weight** (verified with both implementations; total 12,288 for each).

**Why the counts coincide (open question D8, settled in companion session 4).** The two decoders do *not* fail on the same
errors: they disagree on 3,584 of the 16,384 errors, 1,792 each way (10,496 errors defeat both). A decoder that applies $C$ for a
syndrome succeeds exactly on the 64 errors of the coset $C\mathcal S$ (Chapter 11 §D.7). The two decoders choose different logical
classes in 28 of the 64 syndromes, all of them "mixed" syndromes; and in every one of those 28, the two chosen cosets contain the
**same number of errors of each weight** (in fact, in each of the 42 mixed syndromes, three of the four classes have identical weight
counts: the ties of the triples above). So, syndrome by syndrome, both decoders save the same number of errors of each weight, and the
totals by weight must agree. (Verified by exhaustive enumeration: `docs/learning_companion/verification/investigate_d8_steane_decoders.py`.)

What follows, and what does not:
- *Established by the data (exhaustive enumeration, not sampling):* identical $N_w$, hence identical $P_L$ under any noise in which an
  error's probability depends only on its weight, such as code-capacity depolarizing noise. At $p = 0.001, 0.01, 0.05, 0.1, 0.2$ both
  decoders choose a most-likely logical class in every syndrome, so both achieve the best possible (degenerate maximum-likelihood)
  failure rate for this code and noise model.
- *Not general:* the equality is a tie between equally likely choices. Under a noise model that is not a function of weight alone the
  tie breaks: with $P(X) = 0.08$, $P(Y) = P(Z) = 0.01$, the joint table's exact $P_L$ is 0.1227 and separate decoding's 0.1160. This
  is the noise-unaware tie-break of open question B7 again. For the surface code the two decoders also differ (Chapter 18).
- *Not a discovery:* that decoders differing only in how they break exact ties perform identically is elementary. The interesting
  part is only *where* the ties are; we make no claim of novelty.

**The exact rate.** With the depolarizing convention of Chapter 7 (each qubit $X$, $Y$, $Z$ with probability $p/3$), Chapter 10's
formula gives

$$
P_L(p) = \sum_{w=0}^{7} N_w\left(\frac p3\right)^w(1-p)^{7-w} \;=\; \frac{147}{9}\,p^2 + O(p^3) \approx 16.3\,p^2. \tag{13.10}
$$

| $p$ | bare qubit | Steane (7 qubits) | Shor (9 qubits) |
|---|---|---|---|
| 0.001 | $1.0\times10^{-3}$ | $1.6\times10^{-5}$ | $1.3\times10^{-5}$ |
| 0.01 | $1.0\times10^{-2}$ | $1.6\times10^{-3}$ | $1.3\times10^{-3}$ |
| 0.05 | $5.0\times10^{-2}$ | $3.4\times10^{-2}$ | $2.8\times10^{-2}$ |
| 0.1 | $1.0\times10^{-1}$ | $1.2\times10^{-1}$ | $9.7\times10^{-2}$ |

(DERIVED: exact values from (13.10) and Chapter 9's Shor counts; verified.)

**Break-even.** $P_L(p) = p$ at $p^\star = 0.0811$ (bisection on (13.10) by `codes.pseudo_threshold`; the JSON of E5.1 stores
0.08108). Below it the Steane code beats a bare qubit; above it, it is worse (at $p = 0.1$: $0.115 > 0.1$). For the Shor code
the same calculation gives 0.1049 (Chapter 9 §D.8).

**Not a ranking.** Shor's curve lies below Steane's everywhere in the table. It would be wrong to conclude "Shor is the
better code". The comparison uses one noise model (code capacity: perfect checks, independent depolarizing errors), one
decoder, and codes of different sizes (7 vs 9 qubits); and break-even is not a threshold (Chapter 9 §D.8). With noisy
syndrome measurements, the Steane code's smaller weight-4 checks (against Shor's weight-6 $X$ checks) could matter; this
project did not test that.

### D.6 Experiment E5.1, read critically

**The plan** (fixed before the run, in the docstring of `scripts/phase5_steane.py`, commit `69bc393`; log entry E5.1 in
`logs/experiment_log.md`):

| Item | Value |
|---|---|
| Code, noise | Steane $[[7,1,3]]$; code-capacity depolarizing noise, one round, perfect checks |
| Decoder | joint minimum-weight lookup table (`StabilizerCode`) |
| Metric | logical error rate per shot |
| Arm F ("fast") | sampled errors + the algebraic failure rule; $p$ = 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3; shots $\lceil 1000/P_L\rceil$, clamped to $[10^6, 2\times10^7]$ |
| Arm S ("simulation") | every shot on the statevector simulator (random stored state, sampled error, measure six checks, correct, compare); $p$ = 0.02 (170,000 shots), 0.05, 0.1, 0.2 (40,000 each) |
| Prediction | (13.10) with the counts (13.9) |
| Pass rule | a point disagrees if its exact two-sided binomial p-value is below $0.01/11 = 9.1\times10^{-4}$ (Bonferroni); PASS iff no point disagrees |
| Follow-up rule | replicate with seed + 1 if the chance of the observed number of 95% misses is below 1% |
| Seed | 20261111 |

**What each arm can show.** This is the same logic as E4.1 (Chapter 10 §D.2). Arm F uses the failure rule that also
produced $N_w$, so agreement checks only that the error *sampling* is right. Arm S never uses that rule: it encodes a
random state with the circuit of D.3, measures the six checks as Pauli observables, applies the table's correction and
compares states. Its agreement is the independent check that the decoder and the failure rule are right.

**The result** (SIMULATED; numbers from `results/phase5_steane.csv`, all recomputed):

| arm | $p$ | shots | failures | rate | 95% Wilson interval | prediction | p-value | $z$ |
|---|---|---|---|---|---|---|---|---|
| F | 0.005 | 2,491,354 | 1027 | $4.122\times10^{-4}$ | [3.878, 4.382]$\times10^{-4}$ | $4.014\times10^{-4}$ | 0.401 | 0.85 |
| F | 0.01 | 1,000,000 | 1564 | $1.564\times10^{-3}$ | [1.488, 1.643]$\times10^{-3}$ | $1.578\times10^{-3}$ | 0.733 | −0.36 |
| F | 0.02 | 1,000,000 | 6112 | $6.112\times10^{-3}$ | [5.961, 6.267]$\times10^{-3}$ | $6.099\times10^{-3}$ | 0.873 | 0.16 |
| F | 0.05 | 1,000,000 | 34353 | 0.03435 | [0.03400, 0.03471] | 0.03436 | 0.968 | −0.04 |
| F | 0.1 | 1,000,000 | 115803 | 0.1158 | [0.1152, 0.1164] | 0.1154 | 0.234 | 1.19 |
| F | 0.2 | 1,000,000 | 324569 | 0.3246 | [0.3237, 0.3255] | 0.3242 | 0.420 | 0.81 |
| F | 0.3 | 1,000,000 | 511585 | 0.5116 | [0.5106, 0.5126] | 0.5113 | 0.538 | 0.62 |
| S | 0.02 | 170,000 | 1026 | $6.035\times10^{-3}$ | [5.678, 6.415]$\times10^{-3}$ | $6.099\times10^{-3}$ | 0.750 | −0.34 |
| S | 0.05 | 40,000 | 1374 | 0.03435 | [0.03261, 0.03618] | 0.03436 | 1.000 | −0.01 |
| S | 0.1 | 40,000 | 4661 | 0.1165 | [0.1134, 0.1197] | 0.1154 | 0.494 | 0.69 |
| S | 0.2 | 40,000 | 12914 | 0.3229 | [0.3183, 0.3275] | 0.3242 | 0.571 | −0.57 |

- **Verdict: PASS** by the rule fixed in advance. The smallest p-value is 0.234 (arm F, $p = 0.1$), far above $9.1\times10^{-4}$.
  The largest $|z|$ is 1.19, at the same point.
- All 11 predictions lie inside their 95% Wilson intervals. About $11\times0.05 = 0.55$ misses were expected by chance; the
  chance of none is $0.95^{11} \approx 0.57$, so "zero misses" is ordinary, not suspicious and not extra evidence (the log's
  caveat 1 says the same).
- Shots: arm F used the 1000-failure rule, which only exceeded the $10^6$ floor at $p = 0.005$
  ($\lceil 1000/4.0139\times10^{-4}\rceil = 2{,}491{,}354$); arm S used fixed counts, the first chosen to give about 1000 expected
  failures ($170{,}000\times6.10\times10^{-3}\approx1037$; observed 1026). Total 8,781,354 shots. Provenance: commit `69bc393`, Python
  3.14.7, numpy 2.5.4 (from `results/phase5_steane.json`).

**The figure.** `figures/phase5_steane.png`: the top panel shows logical error rate per shot against $p$ on log–log axes, with
the exact Steane curve (13.10), the exact Shor curve (not re-simulated), the bare-qubit line $P_L = p$, dots for arm F and rings
for arm S. The Steane curve has slope 2 at small $p$ (it is $\approx16.3p^2$) and crosses the bare-qubit line at 0.081. The bottom
panel plots each point's $z$-score; a shaded band marks $|z| < 2$, where about 95% of points should fall. All eleven do.

**What E5.1 shows and does not show.**
- *Shows* (SIMULATED): the statevector simulation of encoding, measurement and correction agrees with the exact rate built
  from (13.9) at $p = 0.02$–0.2, and the fast sampler agrees down to $p = 0.005$.
- *Does not show:* anything about $p < 0.02$ from an independent route (below that, the $p^2$ behaviour rests on the
  enumeration and the exhaustive tests; log caveat 4); anything about noisy syndrome measurement, circuit-level noise, or
  hardware; a ranking of Steane against Shor (log caveat 3; D.5).
- *What a reader might wrongly infer:* that "PASS" makes the decoder optimal. It only shows the implementation matches its
  own specification (minimum-weight lookup). Whether a different decoder could do better is a separate question; for this
  code under this noise, separate decoding does exactly as well (D.5).

## E. Worked examples

### Example 13.1 (introductory): is this pair of classical codes a valid CSS pair?

*Question.* $n = 4$, $H_X = (1\,1\,1\,1)$, $H_Z = \left(\begin{smallmatrix}1&1&0&0\\0&0&1&1\end{smallmatrix}\right)$. Valid? Find $k$ and $d$.

*Condition.* $H_XH_Z^{T} = (1\cdot1+1\cdot1+0+0,\ 0+0+1\cdot1+1\cdot1) = (2, 2) \equiv (0,0)$. Valid: `XXXX` overlaps `ZZII` and `IIZZ`
on two qubits each.

*$k$.* $4 - 1 - 2 = 1$.

*$d_X$.* $X^{\mathbf a}$ needs $H_Z\mathbf a = 0$: $a_0 = a_1$ and $a_2 = a_3$. Non-zero solutions: $1100, 0011, 1111$; $1111\in\operatorname{row}H_X$,
so the logical ones are $1100$ and $0011$: $d_X = 2$.

*$d_Z$.* $Z^{\mathbf b}$ needs $H_X\mathbf b = 0$: even weight. Not in $\operatorname{row}H_Z = \{0000, 1100, 0011, 1111\}$: e.g. $1010$, weight 2;
no even-weight word has weight 1. $d_Z = 2$. So $d = 2$: a $[[4,1,2]]$ code. (This is $[[4,2,2]]$ with one more $Z$ check, which
turns one of its logical qubits into a stabilizer.)

### Example 13.2 (project-related): three errors, one syndrome

*Question.* On the Steane code, the error is $X_0Z_5$ (`XIIIIZI`). What does the joint table do, what does the separate
decoder do, and does either fail?

*Syndrome.* $s_X = \mathbf hz_e =$ column 5 $= 110$; $s_Z = \mathbf hx_e =$ column 0 $= 001$.

*Separate decoder.* $s_Z = 001$ names qubit 0: apply $X_0$. $s_X = 110 = 6$ names qubit 5: apply $Z_5$. Residual: identity.
**Success.**

*Joint table.* Its stored correction for this syndrome is the first lightest error in listing order. The candidates of
weight 2 are $X_0Z_5$, $Y_0Z_6$ and $X_6Y_5$, since $\mathbf h_0\oplus\mathbf h_5 = 111 = \mathbf h_6$. The table stores `IIIIIYX`
($X_6Y_5$). Residual: $X_0Z_5\cdot Y_5X_6 \propto X_0Z_5Y_5X_6 \propto X_0X_5X_6$, the $X$-string on $\{0,5,6\}$, whose word $1000011$
is a weight-3 Hamming codeword: a logical $X$. **Failure.**

*Lesson.* Each decoder fails on two of these three errors and saves one; they save different ones. The total count is the
same (D.5). (All verified.)

### Example 13.3 (project-related): one E5.1 point, recomputed

*Arm S, $p = 0.1$:* 40,000 shots, 4661 failures. Rate $= 4661/40000 = 0.1165$. Prediction from (13.10): $0.11542$. Standard
error $\sqrt{0.11542\times0.88458/40000} = 1.597\times10^{-3}$, so $z = (0.11653 - 0.11542)/0.001597 = 0.69$. The two-sided exact
p-value is 0.494, far above the threshold $9.1\times10^{-4}$: no disagreement. The 95% Wilson interval [0.1134, 0.1197] contains
the prediction. (Verified with `stats.wilson_interval` and `stats.binomial_two_sided_p_value`.)

### Example 13.4 (computational): the chapter's numbers from the repository

```python
import numpy as np
from qec import codes, decoders, noise, stabilizer

h = [[0,0,0,1,1,1,1], [0,1,1,0,0,1,1], [1,0,1,0,1,0,1]]
print(stabilizer.css_stabilizers(h, h))
steane = codes.steane_code()
print(steane.count_failing_patterns_by_weight())          # joint table
xp, zp = decoders.code_problems(steane)
print(decoders.pauli_failing_counts(xp, zp, decoders.LookupDecoder(xp), decoders.LookupDecoder(zp)))  # separate
print(round(codes.pseudo_threshold(steane, noise.depolarizing), 4))
# ['IIIXXXX', 'IXXIIXX', 'XIXIXIX', 'IIIZZZZ', 'IZZIIZZ', 'ZIZIZIZ']
# [0, 0, 147, 693, 2226, 3822, 3675, 1725]
# [0, 0, 147, 693, 2226, 3822, 3675, 1725]
# 0.0811
```

(Each printed value is produced and checked in `verify_ch13.py`; run on 2026-11-25.)

## F. Visual summary

```
  CLASSICAL                     QUANTUM (CSS)
  H_X  (rows → X-type checks)   checks  X^r  : see phase flips    s_X = H_X z_e
  H_Z  (rows → Z-type checks)   checks  Z^r  : see bit flips      s_Z = H_Z x_e
  condition  H_X H_Zᵀ = 0  (every X check overlaps every Z check evenly)
  k = n − rank H_X − rank H_Z          d = min(d_X, d_Z)
       d_X = min wt of ker H_Z \ row H_X      d_Z = min wt of ker H_X \ row H_Z

  STEANE  H_X = H_Z = Hamming h (h hᵀ = 0)          [[7,1,3]]
     row h  = 8 even words (weights 0,4)  → |0_L> = Σ_{c ∈ row h} |c> / √8
     ker h  = 16 Hamming words; odd ones (3 ×7, 7 ×1) → logical X / Z supports
     X̄ = XXXXXXX ~ XXXIIII     Z̄ = ZZZZZZZ ~ ZZZIIII     H^⊗7 = logical H
  WEIGHT-2 FAILURES   XX 21 + ZZ 21 + YY 21 + mixed 84 (42 triples, one saved each) = 147
  P_L ≈ 16.3 p²       break-even 0.0811        E5.1: 11 points, PASS, arm S = independent check
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| CSS check matrix (13.2), condition (13.4) | `stabilizer.css_check_matrix`, `stabilizer.css_stabilizers` in `src/qec/stabilizer.py` | raises `ValueError` if $H_XH_Z^{T}\ne0$ |
| The Steane code | `codes.steane_code()` in `src/qec/codes.py` | Hamming matrix used twice; data on qubit 2; $\bar X$ = `XXXXXXX` |
| Joint lookup decoding | `codes.StabilizerCode` | all $4^7$ errors listed; tie-break of Chapter 8 §D.3 |
| Separate decoding | `decoders.code_problems`, `decoders.LookupDecoder`, `decoders.pauli_failing_counts` in `src/qec/decoders.py` | Phase 8 code; Chapter 18 explains it |
| Exact rate, break-even | `StabilizerCode.exact_logical_error_rate`, `codes.pseudo_threshold` | (13.10) |
| Tests | `tests/test_codes.py` (`test_steane_definition`, `test_steane_encoding_by_hand`, `test_steane_circuit_matches_the_projector_construction`, `test_steane_hadamard_on_every_qubit_is_a_logical_hadamard`, `test_steane_syndromes`, `test_steane_failing_patterns_by_weight`, `test_steane_monte_carlo`); `tests/test_stabilizer.py` (`test_hamming_check_matrix_is_orthogonal_to_itself`, `test_css_construction_gives_the_steane_code`, `test_css_construction_rejects_checks_that_do_not_commute`); `tests/test_decoders.py::test_separate_decoding_of_the_shor_and_steane_codes` | |
| Experiment | `scripts/phase5_steane.py`; `results/phase5_steane.csv`, `.json`; `figures/phase5_steane.png`; log entry E5.1 | D.6 |
| Study note | `docs/study/phase5.md` | the project's short version of Chapters 11–13 |

```python
def css_check_matrix(hx, hz):                       # src/qec/stabilizer.py (abridged)
    hx, hz = gf2.as_gf2(hx), gf2.as_gf2(hz)
    if gf2.matmul(hx, hz.T).any():                  # condition (13.4)
        raise ValueError("some X check anticommutes with some Z check: hx @ hz.T is not zero")
    return np.vstack([np.hstack([hx, np.zeros_like(hx)]),     # [ Hx | 0  ]
                      np.hstack([np.zeros_like(hz), hz])])    # [ 0  | Hz ]   = (13.2)
```

**A note for future work.** `docs/study/phase5.md` labels the separate-decoder count 147 for the Steane code as "DERIVED by
hand only". The Phase 8 test `test_separate_decoding_of_the_shor_and_steane_codes` already confirms it, and this chapter adds
that the counts agree at every weight, and why. Updating the study note would be a documentation fix, proposed here and not
applied (open questions, section C, items 4–5).

## H. Common misconceptions

1. **"The CSS condition is $H_X = H_Z$."** It is $H_XH_Z^{T} = 0$. Steane is the special case where the two are equal (D.2).
2. **"$X$-type checks detect $X$ errors."** They detect $Z$ errors (phase flips); $Z$-type checks detect $X$ errors (13.3).
3. **"A $Y$ error is invisible to separate decoding."** It appears in both halves; what separate decoding ignores is that the
   two halves come from *one* error (D.4).
4. **"Joint decoding is always better than separate decoding."** Not for the Steane code under depolarizing noise: the counts
   are identical (D.5). For the surface code the joint table is better at weight 2 (Chapter 18).
5. **"The Steane code is worse than the Shor code."** Under one noise model with perfect checks, its break-even is lower;
   that is not a general ranking (D.5).
6. **"Break-even 0.0811 is the Steane code's threshold."** Break-even compares one code size with a bare qubit; a threshold
   needs a family of growing codes (Chapter 9 §D.8, Chapter 22).
7. **"E5.1 PASS means the decoder is optimal."** It means the implementation agrees with its exact model (D.6).
8. **"$|0_L\rangle$ is $|0000000\rangle$."** It is an equal superposition of 8 words (13.8).

## I. Exercises

Solutions: [solutions/ch13_solutions.md](solutions/ch13_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**13.1** Explain in three sentences why $X$-type checks detect phase flips. Use the single-qubit fact that $X$ anticommutes
with $Z$.

**13.2** Why must every $X$-type check overlap every $Z$-type check on an even number of qubits? What goes wrong with
`XXI` and `ZII`?

**13.3** A friend says: "The Steane code uses the Hamming code, which corrects one bit flip; so the Steane code corrects one bit
flip but not phase flips." Correct the statement.

### Mathematical and computational

**13.4** View the three-qubit code as a CSS code. What are $H_X$ and $H_Z$? Compute $k$ by (13.5), $d_X$ and $d_Z$, and $d$ by
(13.6).

**13.5** Verify the CSS condition for the Shor code with $H_X = \left(\begin{smallmatrix}111111000\\000111111\end{smallmatrix}\right)$ and the
block-repetition $H_Z$. Compute $k$ by (13.5).

**13.6** The Steane stabilizer group has 64 elements $X^{\mathbf a}Z^{\mathbf b}$ with $\mathbf a, \mathbf b\in W$. Show that their weights are 0 (once),
4 (21 times) and 6 (42 times). Which elements are $Y$-type?

**13.7** Using (13.8), show directly that $Z^{\mathbf r}|1_L\rangle = |1_L\rangle$ for every row $\mathbf r$ of $\mathbf h$. (Hint: what is
$\mathbf r\cdot(\mathbf c\oplus1111111)$?)

**13.8** (a) From (13.9), compute $P_L(0.01)$ to 4 significant figures and the ratio $P_L/p$. (b) Show that the leading term is
$\frac{147}{9}p^2$ and estimate the $p$ at which the next term, $693(p/3)^3$, is 10% of it.

**13.9** For the triple of Example 13.2, compute the three pairwise products and show each is a logical operator. Which
logical operator ($\bar X$, $\bar Y$ or $\bar Z$ class) is each?

### Project-related

**13.10** Open `results/phase5_steane.csv`. For the four arm-S rows, recompute the rate, the Wilson interval, the p-value and
$z$. Which arm-S point is furthest from its prediction?

**13.11** Explain to a classmate, in five sentences, why arm S of E5.1 is the independent check and arm F is not. What would
change if the failure rule in `StabilizerCode.failures` had a bug that also affected the counts (13.9)?

**13.12** Run Example 13.4. Then change the tie-break: build a `StabilizerCode` with the Steane checks but with the stabilizer
list in a different order (e.g. $Z$-type first). Do the failing counts change? Why or why not?

### Substantial independent exercise

**13.13** *Your own CSS code: the $[[15,7,3]]$ quantum Hamming code.* (a) Write the $4\times15$ check matrix $\mathbf h_{15}$ of the
Hamming(15,11) code (column $j$ = the number $j+1$ in binary, as in Chapter 4). *Before running anything*, predict by hand:
whether $\mathbf h_{15}\mathbf h_{15}^{T} = 0$ (count row weights and pairwise overlaps), $k$ by (13.5), and $d$ by (13.6) (what are the
weights of the words in $\operatorname{row}\mathbf h_{15}$?). Write the predictions down. (b) Build $\mathrm{CSS}(\mathbf h_{15},\mathbf h_{15})$ with
`stabilizer.css_check_matrix` and check $n$, $k$, $d$ with `num_logical_qubits` and `distance`. (c) Name one logical operator
of minimum weight and explain why it is not a stabilizer. (d) How many single-qubit errors does the code correct, and how
many logical qubits does it store per physical qubit, compared with Steane? (e) *Twist:* the $[8,4,4]$ extended Hamming code
(append a parity bit to every Hamming(7,4) codeword) also satisfies $\mathbf h'\mathbf h'^{T} = 0$. Predict $k$ for
$\mathrm{CSS}(\mathbf h',\mathbf h')$ and explain the answer.
*Acceptance criteria:* every prediction in (a) and (e) is written before the run; your hand values agree with the library or
you can explain the discrepancy; (c) names a concrete string and a reason; your code checks (13.4) explicitly.

### Hints

- 13.1: what is the syndrome bit of $Z_j$ for an $X$-type check that contains qubit $j$?
- 13.2: Theorem 6.2.
- 13.3: two classical decoders, one for each half of the syndrome.
- 13.4: (13.6) and Chapter 11 §D.9.
- 13.5: each $X$ row covers whole blocks; each $Z$ row sits inside one block.
- 13.6: $\operatorname{wt}(X^{\mathbf a}Z^{\mathbf b}) = \vert\operatorname{supp}\mathbf a\cup\operatorname{supp}\mathbf b\vert$; two different non-zero words of $W$ overlap on 2 positions.
- 13.7: $\mathbf r\cdot1111111$ is the weight of $\mathbf r$ mod 2.
- 13.8(b): set $693(p/3)^3(1-p)^4 = 0.1\cdot147(p/3)^2(1-p)^5$ and ignore the $(1-p)$ factors first.
- 13.9: multiply position by position; then ask which of $\bar X$, $\bar Z$ each product anticommutes with.
- 13.10: Example 13.3 shows the method.
- 13.12: does the order of the checks change which errors have the same syndrome?
- 13.13: every non-zero word of $\operatorname{row}\mathbf h_{15}$ has weight 8; for (e), how does $\operatorname{rank}\mathbf h'$ compare with $n/2$?

## J. Chapter summary

**Main concepts.**
- A CSS code uses classical matrices $H_X$, $H_Z$ as $X$-type and $Z$-type checks; it is valid iff $H_XH_Z^{T} = 0$.
- Syndromes split: $s_X = H_Xz_e$ (phase flips), $s_Z = H_Zx_e$ (bit flips), so decoding is two classical problems.
- $k = n - \operatorname{rank}H_X - \operatorname{rank}H_Z$; $d = \min(d_X, d_Z)$, and no mixed logical is lighter than the lightest pure one.
- Steane $[[7,1,3]]$ = CSS(Hamming, Hamming); $|0_L\rangle$ is the uniform superposition of the 8 even Hamming words; $H^{\otimes7}$ is a
  logical Hadamard.
- Weight-2 failures: 147 (21 + 21 + 21 + 84), the 84 coming from 42 triples of mixed errors that share a syndrome and differ by
  logical operators. Joint and separate decoding fail on the same number of errors at every weight for this code.
- $P_L\approx16.3p^2$, break-even 0.0811; E5.1 passed its pre-registered rule, with arm S as the independent check.

**Important formulas.** (13.2) check matrix · (13.3) split syndromes · (13.4) CSS condition · (13.5) $k$ · (13.6) $d$ · (13.8)
Steane states · (13.9) counts · (13.10) exact rate.

**Key conclusions.** The stabilizer formalism of Chapters 11–12 turns two classical codes into a quantum one with a single
orthogonality condition. For the Steane code under code-capacity depolarizing noise, the simulation agrees with the exact
prediction, and the question "joint or separate decoding?" makes no difference; for the surface code it will.

**Connections.** Chapter 14 shows how circuits like the Steane encoder are simulated without state vectors (tableaux, Stim);
Chapter 16 builds the rotated surface code as a CSS code on a grid; Chapters 18–19 develop separate $X$/$Z$ decoding into
matching; Chapter 20 replaces code-capacity noise by circuit-level noise.

**Readiness checklist.**
- [ ] I can state and derive the CSS condition and test a pair of matrices.
- [ ] I can compute $k$ and $d$ of a CSS code from its two matrices.
- [ ] I can write the Steane checks, its logical operators and $|0_L\rangle$, and explain each.
- [ ] I can decode a Steane syndrome by hand with two Hamming lookups.
- [ ] I can derive the 147 failing weight-2 errors and explain the triples.
- [ ] I can explain E5.1's design, verdict and limits, and recompute one of its points.

**Next:** Chapter 14 explains why circuits made of Clifford gates and Pauli measurements, like every circuit in this
project, can be simulated efficiently, and what Stim does.

## K. References

- A. M. Steane, "Error correcting codes in quantum theory", *Phys. Rev. Lett.* 77, 793 (1996). Citation verified in session 3
  (bibliography). The Steane code.
- A. R. Calderbank and P. W. Shor, "Good quantum error-correcting codes exist", *Phys. Rev. A* 54, 1098–1105 (1996),
  doi:10.1103/PhysRevA.54.1098, arXiv:quant-ph/9512032; and A. M. Steane, "Multiple particle interference and quantum error
  correction", *Proc. R. Soc. Lond. A* 452, 2551–2577 (1996), doi:10.1098/rspa.1996.0136, arXiv:quant-ph/9601029. Both
  citations verified in session 4 (APS/OSTI, arXiv and Royal Society records). That they are the origin of the CSS
  construction is ESTABLISHED in standard accounts; the papers themselves were not read.
- D. Gottesman (1997), thesis (verified citation): CSS codes as stabilizer codes; transversal gates.
- M. A. Nielsen and I. L. Chuang (2010), Chapter 10, the sections on CSS codes and the Steane code (section numbers
  UNVERIFIED).
- Repository: `src/qec/stabilizer.py`, `src/qec/codes.py`, `src/qec/decoders.py`, `tests/test_codes.py`,
  `tests/test_stabilizer.py`, `scripts/phase5_steane.py`, `docs/study/phase5.md`, `logs/experiment_log.md` (entry E5.1).

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch13.py` (64 checks, all PASS on 2026-11-25; deterministic; reads
`results/phase5_steane.csv` and `.json`; output saved next to the script). The script was written before the text. Before the first
run, two checks in the draft script were found to be badly specified and were rewritten (one compared a list with itself and
could not fail; one asked for a $z$-score to two decimals that had only been estimated by hand to one). After that, every hand
prediction passed on the first run, including the hand derivation of the 42 triples. One result was not predicted: that joint
and separate decoding give identical counts at *every* weight (the prediction covered weight 2 only); in session 4 it was explained
by equal coset weight enumerators (D.5; `investigate_d8_steane_decoders.py`, 19 checks). Eight checks for the worked examples and exercises were added after the text was drafted;
while writing them, the first draft of Exercise 13.13 was found to be wrong (it suggested CSS of the self-dual extended Hamming
code, which has $k = 0$, yet asked for a logical operator); the exercise was rebuilt around the $[[15,7,3]]$ code, with the
self-dual case kept as a deliberate twist.

| Item | How checked | Result |
|---|---|---|
| (13.2) Steane via `css_stabilizers`; rejection of a non-commuting pair; Shor as CSS | library | PASS |
| $\mathbf h\mathbf h^{T} = 0$, row weights and overlaps; (13.4) block form | arithmetic | PASS |
| (13.5) for Steane, Shor, $[[4,2,2]]$; (13.6) with own $d_X$, $d_Z$ vs `stabilizer.distance` | enumeration | PASS |
| Hamming code and its dual: sizes and weight distributions; odd words = logical supports | enumeration | PASS |
| (13.8) vs `encode`; $\bar Z$ eigenvalues; stabilizers fix both states; word list of the study note | statevector | PASS |
| Transversal $H$; encoder structure | statevector; circuit list | PASS |
| Syndromes of $Y_2$, $X_4$; 21 distinct single-error syndromes | library | PASS |
| Separate decoding counts (own decoder and `decoders`); equality with the joint counts | enumeration of all 16,384 errors | PASS |
| D.5 table of weight-2 categories; 42 triples; one saved per triple; Example 13.2 | enumeration | PASS |
| (13.10) values, leading term, break-even 0.0811 and Shor 0.1049 | library | PASS |
| E5.1: predictions, Wilson intervals, p-values, $z$-scores, shots rule, totals, JSON provenance | `results/` + `stats` | PASS |
| Examples 13.1–13.3; Exercises 13.4, 13.6, 13.8, 13.9, 13.12, 13.13 ($[[15,7,3]]$; extended Hamming gives $k = 0$) | enumeration, library | PASS |
| Proofs of (13.4)–(13.6), (13.8), the separate-decoding failure rule, the triple structure | by hand | DERIVED |
