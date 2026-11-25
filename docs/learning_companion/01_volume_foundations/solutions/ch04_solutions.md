# Solutions to Chapter 4 exercises

*Numerical answers checked by `verification/verify_ch03_ch04.py` (run 2026-11-25; all checks passed).*

---

**4.1** A linear code is closed under addition, so with any codeword $c$ it contains $c + c = 0$. (Or:
$H\cdot0 = 0$ for any $H$.)

**4.2** Around each codeword draw the ball of words within distance 1. With $d = 3$, two balls of radius 1
cannot share a word (a shared word would be within $1 + 1 = 2 < 3$ of both codewords). So any word with one
error lies in exactly one ball and is decoded correctly. Balls of radius 2 *would* overlap ($2 + 2 \ge 3$), so a
word with two errors may be closer to a different codeword: it is then decoded wrongly.

**4.3** Two errors produce the syndrome column $i$ + column $j$, which is the column of a third position, so the
decoder flips that third bit and lands on a weight-3 codeword away from the one sent.

**4.4** $H = \begin{pmatrix}1&1&0\\0&1&1\end{pmatrix}$ has rank 2, so $k = 1$; the null space is
$\{000, 111\}$, so $G = (1\ 1\ 1)$. $HG^T = (1+1,\ 1+1)^T = (0, 0)^T$ ✓. (`repetition_code(3).G` is `111`.)

**4.5**

| Received | Syndrome | Position | Corrected | Message (positions 3,5,6,7) |
|---|---|---|---|---|
| 1111111 | 000 | none | 1111111 | 1111 |
| 1011000 | 001⊕011⊕100 = 110 | 6 | 1011010 | 1010 |
| 0000011 | 110⊕111 = 001 | 1 | 1000011 | 0011 |

`1111111` is a codeword because the sum of all seven columns is zero (each of the three bit positions is 1 in
exactly four of the numbers 1–7).

**4.6** $p = 0.05$: $1 - 0.95^7 - 0.35\times0.95^6 = 0.04438$. $p = 0.01$: $0.00203$.
Table at $p = 0.01$ (4 message bits): no code $1 - 0.99^4 = 0.0394$; Hamming(7,4) $0.00203$ with 7 bits;
repetition-3 on each bit $1 - (1-0.000298)^4 = 0.00119$ with 12 bits.

**4.7** The decoder outputs $\hat c = r + \hat e(s) = c + e + \hat e(He)$. This equals $c$ iff
$e + \hat e(He) = 0$ iff $e = \hat e(He)$. So decoding succeeds exactly for the errors that are stored leaders,
one per syndrome. Grouping the errors by weight: of the $\binom nw$ errors of weight $w$, exactly $L_w$ are leaders
and succeed; each has probability $p^w(1-p)^{n-w}$ (Chapter 1, (1.2)). Summing the failing ones gives (4.5).

**4.8** For single-error correction, the zero error and the $n$ single-bit errors must all have *different*
syndromes (if two had the same syndrome the decoder could not correct both). That needs $n + 1$ distinct
syndromes among the $2^m$ available: $2^m \ge n + 1$. Equality: $m = 2 \Rightarrow n = 3$ (the Hamming(3,1)
code, which is the 3-bit repetition code!), $m = 3 \Rightarrow 7$, $m = 4 \Rightarrow 15$, $m = 5 \Rightarrow 31$:
the Hamming codes $[2^m - 1,\ 2^m - 1 - m,\ 3]$.

**4.9** All nine Hamming points are inside their Wilson intervals. The smallest p-value is 0.058 (at $p = 0.3$).
If all nine are correct, the chance that the smallest of nine independent p-values is at most 0.058 is
$1 - (1 - 0.058)^9 \approx 0.42$. Not surprising at all. (The p-values here are exact two-sided binomial
tests, Chapter 21.)

**4.10** The repository reads the syndrome as a binary number with the first check as the most significant
bit:

| Syndrome | Index | Stored correction |
|---|---|---|
| 00 | 0 | 000 |
| 01 | 1 | 001 |
| 10 | 2 | 100 |
| 11 | 3 | 010 |

Syndrome `01` means "check 1 happy, check 2 unhappy": bits 2 and 3 disagree but 1 and 2 agree, so bit 3 is the
odd one out.

**4.11** Reference facts (yours must come from your own code): $n = 15$, $k = 11$, $d = 3$. Coset leaders: zero and
the 15 single errors, so $P = 1 - (1-p)^{15} - 15p(1-p)^{14}$, which is $0.00963$ at $p = 0.01$ (equal to
`exact_block_error_rate(0.01)`). Compared with Hamming(7,4) at $p = 0.01$ ($0.00203$ per block of 4 message
bits), Hamming(15,11) carries 11 message bits per block at rate $0.73$ instead of $0.57$, but a block fails
about 4.7 times as often because more bits share one single-error budget. Higher rate, lower reliability: the
basic trade-off of coding.
