# Chapter 4. Classical Linear Codes: Parity Checks, Generator Matrices, Syndromes, Distance and the Hamming Code

*Volume I, Chapter 4. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time:
5–7 hours. Target levels: L2, L3. ✔ revisit after linear algebra.*

---

## A. Learning objectives

After this chapter you should be able to:

1. **Define** a linear code by a parity-check matrix $H$ (codewords: $Hc = 0$) and by a generator matrix
   $G$ (codewords: $mG$), and explain why both describe the same set.
2. **Compute** syndromes $s = Hr = He$ and explain why they depend only on the error.
3. **Prove** that a linear code's distance is the minimum weight of a non-zero codeword, and that a code of
   distance $d$ detects $d - 1$ errors and corrects $\lfloor (d-1)/2 \rfloor$.
4. **Encode and decode** with Hamming(7,4) by hand, and explain why "the syndrome spells the position".
5. **Build** a minimum-weight lookup-table decoder and compute its exact block error rate.
6. **Map** these ideas onto `classical.LinearCode` and the Hamming rows of experiment E1.1.

## B. Prerequisite check

| You need | Where |
|---|---|
| Binomial distribution | Chapter 1 |
| Parity checks and the syndrome table of the repetition code | Chapter 2, §D.7 |
| GF(2): matrix–vector products, rref, rank, null space, $2^{n-r}$ | Chapter 3 |
| Supplementary: QFF P4 §8.3 (parity comparisons in QKD) | after this chapter |

## C. Motivation and intuition

The repetition code is wasteful: to protect 4 bits against one error each, you need 12 stored bits. Can
we protect 4 bits with fewer?

Richard Hamming's idea (ESTABLISHED; around 1950, date recalled): use a few parity checks, each covering
a cleverly chosen *subset* of the bits, so that every single-bit error breaks a *different* combination of
checks. With 3 checks there are $2^3 - 1 = 7$ non-zero combinations, so 3 checks can locate one error among
7 bits. Use 4 of the 7 bits for data and 3 for checks: **Hamming(7,4)**, rate $4/7$ instead of $1/3$.

The design is beautiful: if bit $j$ is covered by exactly the checks whose positions are the 1s in the
binary representation of $j$, then the syndrome of an error on bit $j$ *is* $j$ written in binary.

Everything in this chapter carries over to quantum codes. A quantum stabilizer code is described by a
check matrix (Chapter 12); its syndrome depends only on the error; its distance governs how many errors it
corrects; and the Steane code (Chapter 13) is built from two copies of exactly this Hamming code.

## D. Formal theory

### D.1 Linear codes

A **binary linear code** $C$ of length $n$ is a set of $n$-bit words (codewords) that contains $0$ and is
closed under addition: the sum of two codewords is a codeword. Equivalently (Chapter 3 §D.8), it is a
subspace of $\mathbb{F}_2^n$. If it has dimension $k$, it has $2^k$ codewords and can carry $k$ message bits.
Its **rate** is $k/n$.

Notation: an $[n, k, d]$ code has length $n$, dimension $k$ and distance $d$ (§D.4). The repetition code is
$[n, 1, n]$; Hamming(7,4) is $[7, 4, 3]$. (Quantum codes use double brackets $[[n, k, d]]$; Chapter 11.)

### D.2 Two descriptions: parity checks and generators

**Parity-check matrix.** An $m\times n$ matrix $H$ defines

$$
C = \{c \in \mathbb{F}_2^n : Hc = 0\}, \tag{4.1}
$$

the words passing every check: the null space of $H$. By (3.4), $k = n - \mathrm{rank}(H)$. If the rows of $H$
are independent, $m = n - k$ checks.

**Generator matrix.** A $k\times n$ matrix $G$ whose rows form a basis of $C$. Encoding a message $m$ (a row
vector of $k$ bits) means

$$
c = mG = \sum_{i:\ m_i = 1} (\text{row } i \text{ of } G), \tag{4.2}
$$

so every codeword is a sum of rows of $G$. The two descriptions fit together through

$$
H G^T = 0, \tag{4.3}
$$

because every row of $G$ is a codeword and passes every check. Given $H$, a valid $G$ is any basis of its null
space; `gf2.nullspace(H)` gives one (Chapter 3 §D.7).

### D.3 Syndromes

Send $c$, receive $r = c + e$. The **syndrome** of $r$ is

$$
s = Hr = Hc + He = He. \tag{4.4}
$$

It depends only on the error. Two consequences:

1. **$s = 0$ means "looks fine"**: $r$ is a codeword. Either no error happened, or the error is itself a
   non-zero codeword (an *undetectable* error).
2. **Errors with the same syndrome differ by a codeword**: $He = He'$ iff $H(e + e') = 0$ iff $e + e' \in C$.
   The set of errors with a given syndrome is called a **coset** of $C$; it has $2^k$ members.

### D.4 Distance

The **(minimum) distance** of a code is the smallest Hamming distance between two different codewords:
$d = \min_{c \ne c'} d(c, c')$.

**Theorem 4.1 (DERIVED; ESTABLISHED).** *For a linear code, $d$ equals the smallest weight of a non-zero
codeword.*

*Proof.* For codewords $c \ne c'$, $d(c, c') = \mathrm{wt}(c + c')$ by (3.1), and $c + c'$ is a non-zero
codeword. So every distance is the weight of some non-zero codeword. Conversely, the weight of a non-zero
codeword $c$ is its distance from the codeword $0$. The two minima are over the same set of numbers. ∎

**Theorem 4.2 (detection and correction).** *A code of distance $d$*

- *(a) detects every non-zero error of weight at most $d - 1$;*
- *(b) lets the minimum-distance decoder correct every error of weight at most $t = \lfloor (d-1)/2\rfloor$.*

*Proof.* (a) An error $e$ goes undetected iff $He = 0$, i.e. $e$ is a codeword. Non-zero codewords have
weight $\ge d$, so errors of weight $1, \dots, d-1$ are always detected.
(b) Suppose $c$ was sent and $\mathrm{wt}(e) \le t$, so $d(r, c) \le t$. For any other codeword $c'$, by the
triangle inequality (Exercise 3.7), $d(r, c') \ge d(c, c') - d(r, c) \ge d - t \ge 2t + 1 - t = t + 1 > t$.
So $c$ is the unique closest codeword, and the decoder that picks the closest codeword returns $c$. ∎

Pictorially: draw a "ball" of radius $t$ around each codeword; for $d \ge 2t + 1$ the balls do not overlap,
so every received word within $t$ of a codeword is decoded to it.

```
   c ●───── t ─────○ r            ○ ───── t ───── ● c'
     └────────────── d(c, c') ≥ 2t + 1 ─────────────┘
   r is within t of c, hence at least t + 1 from c'.
```

For $d = 3$: detect 2 errors, correct 1. For the repetition code of length $n$ (odd): correct $(n-1)/2$,
which is why majority vote fails exactly at $(n+1)/2$ flips (Chapter 2).

### D.5 The Hamming(7,4) code

The repository's parity-check matrix (`classical.hamming_7_4`):

$$
H = \begin{pmatrix}
0&0&0&1&1&1&1\\
0&1&1&0&0&1&1\\
1&0&1&0&1&0&1
\end{pmatrix}
\qquad\text{column } j \text{ is } j \text{ in binary (top bit first)}.
$$

**Syndrome = position.** A single flip at position $j$ has $e$ = the $j$-th unit vector, and $He$ = column
$j$ = the binary representation of $j$. (Checked for all 7 positions in `verify_session1.py`.)

**Distance 3.** By Theorem 4.1 we need the smallest weight of a non-zero codeword, i.e. the smallest
number of columns of $H$ that add to zero.
- One column: no column is zero, so no weight-1 codeword.
- Two columns: two *different* columns never add to zero (over GF(2), $a + b = 0$ iff $a = b$). No weight-2
  codeword.
- Three columns: columns 1, 2, 3 are $001, 010, 011$, and $001 + 010 + 011 = 000$. So $1110000$ is a
  codeword of weight 3.
Hence $d = 3$. (`ham.distance()` returns 3.)

**Size.** $H$ has rank 3, so $k = 7 - 3 = 4$: 16 codewords. Their weights: one of weight 0, seven of weight
3, seven of weight 4, one of weight 7 (enumerated by the verification script).

**A generator matrix.** The repository computes $G$ = `gf2.nullspace(H)`:

$$
G = \begin{pmatrix}
1&1&1&0&0&0&0\\
1&0&0&1&1&0&0\\
0&1&0&1&0&1&0\\
1&1&0&1&0&0&1
\end{pmatrix}.
$$

Each row has a 1 in one of the free columns 3, 5, 6, 7 and 0 in the other three, so the message bits appear
unchanged at positions 3, 5, 6, 7 of the codeword (`data_positions = [2, 4, 5, 6]`, 0-based). Positions 1,
2, 4 (the pivot columns, i.e. the powers of two) hold the check bits. Many textbooks instead write $G$ in
"systematic" form $[I_4 \mid P]$ with the message first; that is the same code with the bit positions
permuted. Always check which convention a source uses.

### D.6 Decoding Hamming(7,4)

1. Compute $s = Hr$.
2. If $s = 0$, accept $r$.
3. Otherwise flip bit number $s$ (read as a binary number).
4. Read the message from positions 3, 5, 6, 7.

This corrects every single error (Theorem 4.2 with $t = 1$). What about two errors at positions $i \ne j$?
The syndrome is column $i$ + column $j$, which is non-zero (detected) and equals some *third* column $\ell$
(the binary XOR of $i$ and $j$). The decoder flips bit $\ell$, producing a word with three flips, which is a
weight-3 codeword away from what was sent: a **block error**. Every one of the 21 weight-2 errors fails this
way (verified). The decoder is "wrong but confident": it cannot detect 2 errors *and* correct 1 at the same
time.

### D.7 Lookup-table (syndrome) decoding for any linear code

For a general $H$ there is no "spells the position" trick. The general method:

- There are $2^{m}$ possible syndromes (if the $m$ rows are independent; $2^{\mathrm{rank}(H)}$ otherwise).
- For each syndrome, store **one error of minimum weight** with that syndrome, its **coset leader**.
  Under the BSC with $p < 1/2$ that is a most likely error for the syndrome (Chapter 2, §D.2).
- To decode: compute $s$, look up the leader $\hat e(s)$, output $r + \hat e(s)$.

**When does it succeed?** The output is $c + e + \hat e(s)$. It equals $c$ iff $e = \hat e(s)$, i.e. iff the
actual error *is* the stored leader. (If $e \ne \hat e(s)$, then $e + \hat e(s)$ is a non-zero codeword: a
block error.) So with $L_w$ = number of stored leaders of weight $w$:

$$
P_{\text{block error}} = \sum_{w=0}^{n} \left(\binom{n}{w} - L_w\right) p^w (1-p)^{n-w}. \tag{4.5}
$$

For Hamming(7,4) the leaders are the zero word ($L_0 = 1$) and the seven single-bit errors ($L_1 = 7$):

$$
P_{\text{block error}} = 1 - (1-p)^7 - 7p(1-p)^6 = P(W \ge 2). \tag{4.6}
$$

At $p = 0.01$: $0.00203104$; at $p = 0.1$: $0.149694$. (DERIVED; verified against the repository's
`exact_block_error_rate` and `hamming_7_4_failure_probability`.)

**A perfect code.** Hamming(7,4) uses its $2^3 = 8$ syndromes for exactly the $1 + 7$ errors of weight
$\le 1$; none is wasted. In general a code correcting one error with $m$ checks needs $2^m \ge n + 1$ (the
**Hamming bound** for $t = 1$; ESTABLISHED), and Hamming codes of length $2^m - 1$ meet it with equality.

**Cost.** The table has $2^{n-k}$ rows and building it by listing errors costs up to $2^n$ steps. For the
surface code with hundreds of checks that is impossible, which is why Chapters 18–19 need cleverer
decoders. The repository's `decoders.LookupDecoder` is the quantum analogue, used only at distance 3 and 5.

### D.8 Comparing codes fairly

A tempting comparison at $p = 0.05$ for 4 message bits:

| Scheme | Stored bits | P(some message bit wrong) |
|---|---|---|
| No code | 4 | $1 - 0.95^4 = 0.1855$ |
| Hamming(7,4) | 7 | $0.0444$ |
| Repetition-3 on each bit | 12 | $1 - (1 - 0.00725)^4 = 0.0287$ |

(DERIVED; numbers from `verify_ch03_ch04.py`.) Repetition wins on reliability but uses 12 bits instead
of 7. "Which code is better" depends on what you hold fixed (stored bits, rate, reliability target). The
repository's E1.1 log warns about exactly this (caveat 4: "The four curves are not a fair 'which code is
better' comparison"). The same issue reappears with quantum codes of different sizes and in Phase 9's per-shot
versus per-round rates.

## E. Worked examples

### Example 4.1 (introductory): encode, corrupt, decode

Message $m = 1011$. Encoding (4.2): rows 1, 3, 4 of $G$:
$1110000 + 0101010 + 1101001 = 0110011$. Check: positions 3, 5, 6, 7 read $1, 0, 1, 1$ ✓, and
$H(0110011)^T = 0$ (columns 2, 3, 6, 7: $010+011+110+111 = 000$ ✓).

Flip position 5: $r = 0110111$. Syndrome $= Hr$ = column 5 $= 101 = 5$. Flip bit 5 back: $0110011$; message
$1011$. ✓

### Example 4.2 (two errors defeat the decoder)

Sent $0000000$, errors at positions 2 and 5: $r = 0100100$. Syndrome = column 2 + column 5 $= 010 + 101 = 111
= 7$. The decoder flips bit 7: output $0100101$. Is that a codeword? Columns 2, 5, 7: $010 + 101 + 111 = 000$ ✓.
So the decoder outputs a *valid* codeword, $0100101$, carrying message bits (positions 3, 5, 6, 7) $= 0, 1, 0, 1$
instead of $0000$. A block error that no check reveals.

### Example 4.3 (project-related): E1.1's Hamming points

From `results/phase1_classical_mc.csv` (SIMULATED; $10^6$ shots per point):

| $p$ | failures | formula (4.6) | inside 95% Wilson? | exact p-value |
|---|---|---|---|---|
| 0.01 | 1996 | 0.002031 | yes | 0.444 |
| 0.05 | 44544 | 0.044381 | yes | 0.429 |
| 0.1 | 149363 | 0.14969 | yes | 0.354 |
| 0.3 | 669691 | 0.67058 | yes | 0.058 |
| 0.5 | 937622 | 0.9375 | yes | 0.616 |

(Five of the nine rows; all nine are inside their intervals.) At $p = 0.5$ the formula gives $1 - 0.5^7 -
7\times0.5^7 = 1 - 8/128 = 0.9375$: with random bits, the block is decoded correctly only if the error happens
to be one of the 8 leaders out of 128 equally likely patterns.

### Example 4.4 (the repetition code as a linear code)

`classical.repetition_code(3)` builds $H = \begin{pmatrix}1&1&0\\0&1&1\end{pmatrix}$, rank 2, $k = 1$, $G = (1\,1\,1)$.
Its decoding table (index = syndrome read as a binary number, first check = most significant bit, as in the
repository):

| Syndrome (check 1, check 2) | Index | Leader stored |
|---|---|---|
| 00 | 0 | 000 |
| 01 | 1 | 001 |
| 10 | 2 | 100 |
| 11 | 3 | 010 |

This is Chapter 2's table, produced automatically by the general algorithm.

## F. Visual explanation: Hamming(7,4) as three overlapping circles

Textbooks often draw Hamming(7,4) as three overlapping circles, one per check. The same information as an
exact table (● = the bit is covered by that check; read each column top to bottom as a binary number):

| Bit position | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Check "4s" (row 1 of $H$) | | | | ● | ● | ● | ● |
| Check "2s" (row 2) | | ● | ● | | | ● | ● |
| Check "1s" (row 3) | ● | | ● | | ● | | ● |
| Syndrome if this bit flips | 001 | 010 | 011 | 100 | 101 | 110 | 111 |

Bit 7 sits inside all three circles; bits 3, 5, 6 inside two; bits 1, 2, 4 inside one (these are the check
bits). A single flipped bit breaks exactly the checks that cover it, and no two bits are covered by the same
combination of checks. That is why one error can be located. Two flipped bits break the XOR of their two
combinations, which is the combination of a third bit (Example 4.2).

## G. Connection to the repository

`src/qec/classical.py`, class `LinearCode` (read the docstring at the top of the file first: "A linear code
is described by a parity-check matrix H…").

| Attribute / method | Section | What it does |
|---|---|---|
| `LinearCode(parity_check)` | D.2 | Stores `H`; computes `G = gf2.nullspace(H)`, `k`, `data_positions` (free columns of $H$) |
| `encode(message)` | D.2 | `gf2.matmul(message, G)`, i.e. (4.2) |
| `extract_message(codeword)` | D.5 | Reads `data_positions` |
| `codewords()`, `distance()` | D.4 | Lists all $2^k$ codewords; minimum non-zero weight (Theorem 4.1) |
| `syndrome(word)` | D.3 | `gf2.matmul(word, H.T)` |
| `_build_decoding_table(rank)` | D.7 | Tries errors in order of increasing weight; the first error seen for each syndrome is a coset leader; stops when all $2^{\mathrm{rank}}$ syndromes are filled |
| `correction(syndrome)`, `decode(received)` | D.7 | Look up the leader; `received ^ correction(syndrome(received))` |
| `exact_block_error_rate(p)` | D.7 | Formula (4.5) from the weights of the stored leaders |
| `hamming_7_4()`, `repetition_code(n)` | D.5, Ex. 4.4 | The two codes of Phase 1 |

The heart of the table builder (annotated):

```python
for weight in range(self.n + 1):                        # lightest errors first
    for positions in itertools.combinations(range(self.n), weight):
        error = np.zeros(self.n, dtype=np.uint8)
        error[list(positions)] = 1
        index = self._syndrome_index(self.syndrome(error))
        if not found[index]:                             # first (= lightest) error for this syndrome
            found[index] = True
            leaders[index] = error
            missing -= 1
            if missing == 0:
                return leaders, found
```

**Scientific purpose in the project:** Phase 1 checks that this general decoder, sampled by Monte Carlo,
reproduces the exact formulas (E1.1). The same "minimum-weight lookup" idea becomes the quantum lookup decoder
of Phase 4 (`codes.StabilizerCode`, over all $4^n$ Pauli errors) and of Phase 8 (`decoders.LookupDecoder`).

## H. Common misconceptions

1. **"The syndrome tells you which codeword was sent."** It tells you only about the error.
2. **"A distance-3 code corrects 2 errors because it detects 2."** It detects 2 *or* corrects 1, not both:
   with the correcting decoder, 2 errors cause a confident wrong answer (Example 4.2).
3. **"Zero syndrome means no error."** It means the error is a codeword (possibly zero). Undetectable
   errors have weight $\ge d$.
4. **"The coset leader is the error that happened."** It is the most likely error *given the syndrome*.
   Decoding fails exactly when the actual error was a different member of the coset.
5. **"$G$ is unique."** Any basis of the code works; different $G$s give different message-to-codeword maps
   for the same code.
6. **"More checks always means a better code."** Redundant (dependent) checks add nothing; only the rank
   matters for $k$, and only the structure matters for $d$.

## I. Exercises

Solutions: [solutions/ch04_solutions.md](solutions/ch04_solutions.md).

### Beginner (conceptual)

**4.1** Why does every linear code contain the all-zero word?

**4.2** Explain with the "balls" picture why distance $d = 3$ allows correcting 1 error but not 2.

**4.3** In one sentence: why does every weight-2 error defeat the Hamming(7,4) decoder?

### Mathematical and computational

**4.4** Find a generator matrix for the repetition code of length 3 from its $H$, and verify $HG^T = 0$.

**4.5** Decode the received Hamming words `1111111`, `1011000`, `0000011` (syndrome, corrected word, message
bits at positions 3, 5, 6, 7).

**4.6** Compute the Hamming(7,4) block error rate at $p = 0.05$ and $p = 0.01$, and complete the comparison
table of §D.8 for $p = 0.01$.

**4.7** Prove that the minimum-weight lookup decoder succeeds *iff* the error equals the stored leader of
its syndrome, and derive (4.5).

**4.8** Show that a code of length $n$ with $m$ independent checks that corrects every single error must
satisfy $2^m \ge n + 1$. Which lengths meet it with equality for $m = 2, 3, 4, 5$?

### Project-related

**4.9** From `results/phase1_classical_mc.csv`, list all nine Hamming rows. Are any outside their Wilson
interval? Which has the smallest p-value? Is that surprising given nine points?

**4.10** Using `classical.repetition_code(3).correction`, print the stored correction for each of the four
syndromes, and match the index order with the repository's convention "first check = most significant bit".

### Substantial independent exercise

**4.11** *Hamming(15,11).* Build the $4\times15$ matrix whose column $j$ is $j$ in binary.
1. With `classical.LinearCode`, confirm $n = 15$, $k = 11$, $d = 3$.
2. Derive its exact block error rate under the BSC by the reasoning of §D.7, and check it against
   `exact_block_error_rate` at $p = 0.01$.
3. Write your own Monte Carlo (seeded) for $p \in \{0.005, 0.01, 0.02\}$ with about 1000 expected failures
   each, and report Wilson intervals.
4. Compare its rate $11/15$ and reliability with Hamming(7,4) at $p = 0.01$. What do you trade?

### Hints

- 4.4: the null space of $H$ has dimension 1.
- 4.5: compute the syndrome as the XOR of the columns at the positions of the 1s.
- 4.7: the decoder's output is $c + e + \hat e(He)$; when is $e + \hat e(He)$ zero?
- 4.8: count the syndromes that the $n + 1$ errors of weight $\le 1$ need.
- 4.9: with 9 points, the smallest of 9 p-values is often below 0.1 by chance.

## J. Chapter summary

- Linear code = null space of $H$ = row space of $G$; $k = n - \mathrm{rank}(H)$; $HG^T = 0$.
- Syndrome $s = He$, independent of the codeword; errors with equal syndromes differ by a codeword.
- Distance = minimum non-zero codeword weight; detect $d-1$, correct $\lfloor(d-1)/2\rfloor$.
- Hamming(7,4): $[7,4,3]$, columns = binary positions, syndrome = position; perfect code.
- Lookup decoding stores a minimum-weight error per syndrome; exact rate (4.5); exponential cost.
- Comparisons between codes must say what is held fixed.

**Readiness checklist.**
- [ ] I can encode and decode a Hamming word by hand.
- [ ] I can prove Theorems 4.1 and 4.2.
- [ ] I can explain why two errors defeat Hamming(7,4).
- [ ] I can read `LinearCode` and explain each method.

**Next:** Volume I now turns quantum (Chapters 5–7), then builds the three-qubit code (Chapter 8) on the
syndrome-table idea of Chapters 2 and 4.

## K. References

- R. W. Hamming (1950), "Error detecting and error correcting codes", *Bell System Technical Journal*
  (recalled; UNVERIFIED).
- MacWilliams and Sloane (1977), Chapter 1; MacKay (2003), Chapter 1 (both recalled; UNVERIFIED).
- Nielsen and Chuang (2010), §10.4.1 "Classical linear codes" (section number recalled; UNVERIFIED).
- Repository: `src/qec/classical.py`, `tests/test_classical.py`, `docs/study/phase1.md` ("Worked example:
  Hamming(7,4)"), E1.1 in `logs/experiment_log.md`.
- QFF P4 §8.3: parity comparisons with binary search in QKD error correction (supplementary).

---

### Verification record

| Item | How checked | Result |
|---|---|---|
| Syndromes of all single errors | `verify_session1.py` | PASS |
| Weight distribution 1/7/7/1, $d = 3$, $k = 4$ | Enumeration; `ham.distance()` | PASS |
| $G$ rows and data positions | Printed from `ham.G`, `ham.data_positions`; $GH^T = 0$ | PASS |
| Example 4.1 | Encode/flip/decode in `verify_ch03_ch04.py` | PASS |
| Example 4.2 | Hand calculation; all weight-2 errors fail (21 of 21) by enumeration | PASS |
| (4.6) at $p = 0.01, 0.1$ | Against `exact_block_error_rate` | PASS |
| §D.8 table | `verify_ch03_ch04.py` | 0.1855, 0.0444, 0.0287 |
| Example 4.3 rows | Read from `results/phase1_classical_mc.csv` | as printed |
| Example 4.4 table | `repetition_code(3).correction` | PASS |
| Hamming(15,11) facts (Ex. 4.11) | `LinearCode` and formula | PASS |
