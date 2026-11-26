# Chapter 18. Decoding I: The Decoding Problem, Lookup Tables and Decoding Graphs

*Volume II, Chapter 18. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 4–6 hours.
Target levels: L2 (derive what any decoder can and cannot achieve, and the failing counts of the $d = 3$ surface code) and L3 (build and
query the repository's lookup decoder and decoding graph yourself).*

*Section numbering.* The syllabus outline numbers this chapter's topics 18.1–18.5; here they are D.1–D.5 in the same order. Chapter 19
continues with matching and union-find.

*Qubit numbering.* As in `src/qec/decoders.py` and `tests/test_decoders.py`: data qubits $0,\dots,d^2-1$ row by row from the top, so for
$d = 3$ qubit $3r + c$ is the data qubit $(2c+1, 2r+1)$ of Chapter 16. The four $Z$-type checks of $d = 3$ get letters, in the order of
`surface.parity_matrices` (the $X$-type checks are $a, b, c, e$, skipping $d$, which is the distance):

```
   qubits   0 1 2       Z-type checks (they see X errors)        X-type checks (they see Z errors)
            3 4 5       A = Z(2,2) = {0,1,3,4}   B = Z(6,2) = {2,5}   a = X(2,0) = {0,1}       b = X(4,2) = {1,2,4,5}
            6 7 8       C = Z(0,4) = {3,6}       D = Z(4,4) = {4,5,7,8}   c = X(2,4) = {3,4,6,7}   e = X(4,6) = {7,8}
   logical Z = top row {0,1,2} (what X errors can flip);   logical X = left column {0,3,6} (what Z errors can flip)
```

---

## A. Learning objectives

After this chapter you should be able to:

1. **State** precisely what a decoder receives and returns, and when decoding has *succeeded* (the residual error is a stabilizer) or *failed*
   (it is a logical operator).
2. **Prove** that every decoder fails on exactly half of all one-letter error patterns of the surface code (three quarters of all Pauli errors), and
   explain why that does not make decoding pointless.
3. **Distinguish** the most likely *error* (minimum weight, under independent noise) from the most likely *class* (the optimal decoder), and give a
   surface-code syndrome where they differ.
4. **Build** a lookup table by hand for $d = 3$, compute its size for any $d$, and explain why it stops at $d = 5$ in the repository.
5. **Draw** the decoding graph of a CSS code (checks as nodes, qubits as edges, one boundary node) and read a syndrome as the set of odd-degree nodes.
6. **Derive** the failing counts $N_2 = 18$ (one letter), $144$ (letters decoded apart) and explain why the full Pauli lookup does better (132).

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Syndrome (lookup-table) decoding of a classical linear code; cosets and coset leaders | Chapter 4 §D.3, §D.7 | D.1, D.3 |
| Degeneracy: different errors, same correction | Chapter 9 §D.5 | D.1–D.2 |
| Stabilizers, logical classes, $4^k$ classes per syndrome | Chapter 11 §D.6–D.7 | D.1 |
| Null space and rank over GF(2) | Chapter 3; Chapter 12 §D.5–D.6 | D.1 |
| CSS codes, decoding $X$ and $Z$ apart, joint vs separate tables | Chapter 13 §D.4–D.5 | D.5 |
| The surface code's checks, logicals, weight-3 logicals of $d = 3$ | Chapter 16 §D.2–D.5, Example 16.3 | D.4–D.5 |
| Binomial probabilities $p^w(1-p)^{n-w}$; exact rates from failing counts $N_w$ | Chapter 1 §D.2; Chapter 10 §D.1 | D.2, D.5 |
| Detection events and the space-time graph | Chapter 17 §D.4 | D.4 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch18.py` (repository functions plus my own brute-force code);
see the verification record at the end.

## C. Motivation and intuition

A syndrome tells you *which checks fired*. It does not tell you *which qubits went wrong*. For the $d = 3$ code there are $2^9 = 512$ possible patterns
of $X$ errors but only $2^4 = 16$ syndromes, so 32 different error patterns produce every syndrome. Somebody has to choose what to do about each
syndrome. That somebody is the **decoder**: a classical algorithm that reads the syndrome (or, with noisy measurements, the detection events) and
outputs a correction.

The surprising part is that the decoder does not have to find *the* error. Many of the 32 candidates differ from each other by a stabilizer, which does
nothing to the stored state (Chapter 9 §D.5). They fall into just **two classes**. Any correction in the right class works. A correction in the wrong
class completes a logical operator and silently corrupts the data. So decoding is a bet on the class, and the best a decoder can do is to bet on the
class that is most likely under the noise.

This chapter sets up that problem precisely and solves it in the most direct way, a **lookup table**: precompute the best answer for every syndrome. That
works for $d = 3$ and 5 and then explodes. The way out, a **decoding graph** on which corrections become paths, is the subject of the second half and of
Chapter 19.

## D. Formal theory

### D.1 What a decoder gets, what it returns, and what success means

**Code capacity, one letter.** Take a CSS code and only $X$ errors (Chapter 13 §D.4; the $Z$ half is the same with the roles swapped). The repository
packages this as a `decoders.Problem`:
- `checks`: the matrix $H$ whose rows are the $Z$-type checks (for the surface code $H = H_Z$ from `surface.parity_matrices`);
- `logical`: the support $\ell$ of the logical operator that $X$ errors can flip ($\bar Z$, the top row).

An error is a bit vector $e \in \mathbb F_2^n$. Its **syndrome** is $s = He \bmod 2$ (Chapter 12, (12.5)). A **decoder** is a function $D$ from syndromes to
corrections $c = D(s)$ with $Hc = s$. The **residual** $r = e \oplus c$ then has $Hr = 0$: it passes every check. Two cases (Chapter 11 §D.7):

$$
r \in \text{rowspace}(H_X) \;\Rightarrow\; \textbf{success}\ (r \text{ is a stabilizer}),\qquad
r \notin \text{rowspace}(H_X) \;\Rightarrow\; \textbf{failure}\ (r \text{ is a logical } X). \tag{18.1}
$$

For the surface code, failure is detected by one parity: $\ell\cdot r \equiv 1 \pmod 2$, i.e. $r$ anticommutes with $\bar Z$ (`Problem.logical_flips`). That works
because every $X$-type stabilizer meets the top row in an even number of qubits (Chapter 17 §D.5).

**Theorem 18.1 (every decoder fails on half; DERIVED).** For a one-letter surface-code problem with $n = d^2$ qubits and $m = (d^2-1)/2$ independent checks,
the $2^n$ error patterns split into $2^m$ syndromes with $2^{n-m}$ patterns each, and each syndrome's patterns split **equally** into the two classes.
Hence every decoder whose output depends only on the syndrome fails on exactly $2^{n-1}$ patterns.

*Proof.* The patterns with syndrome $s$ form a coset $e_0 + \ker H$, and $\ker H$ has $2^{n - \operatorname{rank} H} = 2^{n-m}$ elements (Chapter 3). The kernel is
"everything that passes all $Z$-type checks": the $2^{m}$ $X$-type stabilizers (rank of $H_X$ is also $m$) and the same number of logical operators, $\bar X$ times
a stabilizer. So half of the coset is in each class. Whatever single correction $c$ the decoder picks for $s$, exactly the patterns of the other class fail. $\square$

| | $d = 3$ | $d = 5$ |
|---|---|---|
| patterns $2^n$ | 512 | 33,554,432 |
| syndromes $\times$ patterns each | $16\times32$ | $4096\times8192$ |
| per class | 16 | 4096 |
| failures of **any** decoder | 256 | 16,777,216 |

(Verified with `decoders.class_weights` and for the lookup and union-find decoders.) For Pauli errors on $d = 3$ there are four classes per syndrome ($I$,
$\bar X$, $\bar Y$, $\bar Z$), so any decoder fails on $\frac34\cdot4^9 = 196{,}608$ (verified for both the separate and the full lookup).

*Why decoding is still worth it.* The theorem counts patterns, not probabilities. Under weak noise the light patterns are overwhelmingly likely; a good
decoder puts all its failures on heavy patterns. The failing counts by weight make this visible: for the $d = 3$ lookup, $N = (N_0, \dots, N_9) = (0, 0,
18, 56, 57, 69, 28, 18, 9, 1)$, so nothing of weight 0 or 1 fails and the rate is $P_L = \sum_w N_w\,p^w(1-p)^{9-w} \approx 18p^2$.

**A symmetry that holds for every decoder.** $X$ on *all* qubits passes every $Z$-type check (each check has even weight) and has odd weight $d^2$, so it is a
logical operator. Flipping every bit of $e$ keeps the syndrome and changes the class. So a pattern fails iff its complement succeeds:

$$
N_w + N_{n-w} = \binom nw \qquad\text{for every decoder} \tag{18.2}
$$

(check: $18 + 18 = 36 = \binom92$, $56 + 28 = 84$, $57 + 69 = 126$; verified for $d = 3$ and 5).

**With noisy measurements** (Chapter 17) the decoder receives detection events instead of a syndrome and returns a *prediction* of the observable flip $L$
instead of a correction. Success means "prediction = $L$". The structure is the same: events determine a set of explanations, which fall into classes "flips
$L$" and "does not". Chapters 19–21 work in that setting; this chapter stays at code capacity, where everything can be counted.

### D.2 Minimum weight, most likely error, most likely class

**Most likely error = minimum weight (DERIVED).** Under independent bit flips with probability $p < \tfrac12$, a pattern of weight $w$ has probability

$$
P(e) = p^w (1-p)^{n-w} = (1-p)^n\, x^w,\qquad x = \frac{p}{1-p} < 1, \tag{18.3}
$$

which decreases with $w$. So the single most likely error with syndrome $s$ is a lightest one. A **minimum-weight decoder** returns a lightest
pattern with syndrome $s$. (For $p > \frac12$ it would be the heaviest; nobody encodes then.)

**Most likely class (the optimal decoder; ESTABLISHED idea).** What actually matters is the class. The probability that the error lies in class $b$ given
syndrome $s$ is proportional to

$$
P(b \mid s) \propto \sum_{e:\ He = s,\ \text{class}(e) = b} P(e) = (1-p)^n \sum_w A_{s,b}(w)\, x^w , \tag{18.4}
$$

where $A_{s,b}(w)$ counts the patterns of weight $w$ in that class (`decoders.class_weights` computes exactly this table). The decoder that picks the larger
of the two is called **maximum-likelihood** (or degenerate) decoding; no decoder can fail less often under that noise. Minimum weight looks only at the
lightest member of each class; maximum likelihood also counts how *many* members there are. They can disagree when the lighter class is thin and the other
class is crowded.

**Do they disagree for the surface code? (computed, not predicted; scratchpad first, decision L30.)** With (18.4) evaluated exactly from `class_weights`:
- $d = 3$, $X$ errors: maximum likelihood equals minimum weight on all 16 syndromes for every $p$ on a grid from 0.005 to 0.495 (so the lookup is optimal for
  this noise; checked on the grid, not proved).
- $d = 5$, $X$ errors: they agree up to $p \approx 0.0264$. Above it they differ on a few syndromes (24 of 4096 at $p = 0.05$, 181 at $p = 0.1$), and the optimal
  decoder fails slightly less often: $2.4528\times10^{-2}$ against $2.4532\times10^{-2}$ at $p = 0.05$, and $1.2390\times10^{-1}$ against $1.2442\times10^{-1}$
  at $p = 0.1$.

*The first syndrome where they differ* has, in the minimum-weight class, **one** pattern of weight 5 (then 122 of weight 7, 567 of weight 9, …), and in the other
class **40** patterns of weight 6 (then 265 of weight 8, …). To leading order the classes are equally likely when $x^5 = 40x^6$, i.e. $x = 1/40$, $p = 1/41 =
0.0244$; the higher terms move the exact crossing to 0.0264. Above it, forty slightly heavier explanations outweigh one light one. This is degeneracy at work
in the surface code: a decoder that counts errors instead of classes leaves a little performance on the table, here a fraction of a percent of $P_L$ in the
range studied.

*Status.* The two exact comparisons are SIMULATED in the sense of "computed by enumeration"; the leading-order estimate is DERIVED. That maximum-likelihood
decoding is optimal, and that it can be computed efficiently for the surface code under independent noise, is ESTABLISHED (Bravyi, Suchara and Vargo, §K;
content recalled, UNVERIFIED). None of the repository's decoders is a maximum-likelihood decoder; the companion's check was done with the repository's
`class_weights`, outside the decoders.

### D.3 Lookup tables and their exponential cost

**The idea (Chapter 4 §D.7, now for a quantum code).** For each syndrome store one correction; decoding is a table look-up. With the lightest correction stored,
it is the minimum-weight decoder.

**How the repository builds it** (`decoders.LookupDecoder`). List patterns in order of weight $0, 1, 2, \dots$; the first time a syndrome is reached, store that
pattern. Ties among equally light patterns go to the first in dictionary order of their qubits; for example syndrome $\{A\}$ alone is reached by qubits 0 and 1, and
the table stores $\{0\}$ (verified). It stops when every syndrome has an entry. It also records `min_weight` (the lightest weight per syndrome) and `ambiguous`
(whether lightest patterns of *both* classes exist). `ambiguous` is false for every syndrome of $d = 3$ and 5, so for these codes the tie-break never changes a
verdict (D.5 explains why).

*Worked numbers.* $d = 3$: lightest weights 0 / 1 / 2 for 1 / 7 / 8 syndromes. Only 7 of the 9 single errors give different syndromes, because qubits 0 and 1
share $\{A\}$ and qubits 7 and 8 share $\{D\}$. $d = 5$: 1, 21, 186, 796, 1560, 1196, 336 syndromes with lightest weight 0, 1, …, 6 (verified), so the table is
complete after patterns of weight 6.

**The cost.** One row per syndrome: $2^m$ rows with $m = (d^2-1)/2$.

| $d$ | 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|
| rows $2^m$ | 16 | 4,096 | 16,777,216 | $2^{40}\approx1.1\times10^{12}$ | $2^{60}\approx1.2\times10^{18}$ |

At $d = 7$ a table of `uint8` corrections (49 bytes per row) already needs 822 MB, and building it means enumerating many millions of patterns. From $d = 9$ on it
is out of reach of any computer. Phase 9 uses $d$ up to 11 with $d$ rounds and noisy measurements, where the number of distinct *detection-event* patterns is
astronomically larger still. So the lookup table is the repository's **reference** decoder for $d \le 5$ at code capacity (exactly minimum weight, exactly
countable), not a practical one.

**The full Pauli table.** For $d = 3$ the repository also has Phase 4's joint table, `surface.stabilizer_code(3)`: $2^8 = 256$ syndromes of all $4^9$ Pauli errors,
storing the lightest *Pauli* error with $Y$ counted as one error. It cannot be built for $d = 5$ ($4^{25}$ patterns), and the function refuses.

### D.4 The decoding graph

**Construction.** For one letter of the surface code every qubit is in **one or two** checks of the relevant type (verified for $d = 3,5,7,9$; Chapter 16 §D.4).
Draw:
- one **node** per check, plus one extra **boundary node** $b$;
- one **edge** per qubit: between its two checks, or between its one check and $b$.

For $X$ errors on $d = 3$ (`_require_graph` in `decoders.py` checks the "one or two" condition):

```
         b ─0─┐                                   edges:  0 A-b   1 A-b   2 B-b
         b ─1─ A ─3─ C ─6─ b                              3 A-C   4 A-D   5 B-D
               │                                          6 C-b   7 D-b   8 D-b
               4
               │
    b ─2─ B ─5─ D ─7─ b                  (every "b" is the same boundary node; drawn several times for clarity)
                │
                8
                │
                b
```

There are $2d$ boundary edges in each graph (the $d$ top-row and $d$ bottom-row qubits for $X$ errors; the left and right columns for $Z$ errors). The single node
$b$ stands for *both* boundaries of that type.

**Syndromes are odd-degree nodes (DERIVED, verified on all 512 patterns).** An error $e$ is a set of edges. Check $c$ fires iff an odd number of error edges touch
it, since that is $(He)_c$. So:
- a single error edge fires its two end checks, or one check if the other end is $b$;
- a **chain** of error edges fires only its two ends, because every inner node is touched twice. X on $\{3, 7\}$ fires $A, C$ (edge 3) and $D$ (edge 7);
- a chain from $b$ to $b$ fires nothing. X on $\{0, 3, 6\}$ (the left column) is such a chain, $b\!-\!A\!-\!C\!-\!b$: no syndrome, and it flips $\bar Z$, a logical
  error.

The syndrome is therefore the **boundary** (in the graph sense) of the error edge set, and decoding becomes: *given the odd nodes, choose an edge set with exactly
those odd nodes*. The residual $e\oplus c$ has no odd nodes: it is a union of cycles and $b$-to-$b$ paths. Cycles and paths that return to the same physical side are
stabilizers; a path that crosses from top to bottom is a logical $\bar X$. Because $b$ merges both sides, the graph alone cannot tell the two apart. That is why the
`Problem` carries the logical vector $\ell$ and failure is read as $\ell\cdot r$.

**With noisy measurements** the same construction applies to detectors (Chapter 17 §D.4): nodes are detectors $(x, y, t)$ plus a boundary, edges are error mechanisms
from Stim's detector error model, including time-like edges for measurement errors. Chapter 17 counted 40 + 18 edges for $d = 3$, $r = 3$ in the phenomenological
model. Every decoder of Chapter 19 works on such graphs.

### D.5 Decoding $X$ and $Z$ separately, and the cost of ignoring $Y$

**Separate decoding.** A CSS code lets us decode the $X$ part of an error with the $Z$-type checks and the $Z$ part with the $X$-type checks, independently
(Chapter 13 §D.4). `decoders.surface_problems(d)` returns the two `Problem`s; `pauli_failures` runs one decoder on each part and declares failure if *either*
part fails. A $Y$ error is then counted as an $X$ *and* a $Z$, that is, as two errors.

**$N_2 = 18$ for one letter (DERIVED, verified).** Which pairs of $X$ errors make the minimum-weight decoder fail? If pair $\{a, b\}$ fails, the residual is a
logical, so it has odd weight (all $X$-type stabilizers have even weight and $\bar X$ has odd weight $d$). Then the correction has odd weight; being lightest, it has
weight 1. So the residual is a weight-3 logical containing $a$ and $b$. Conversely, if $\{a, b\} \subset L$ for a weight-3 logical $L = \{a, b, c\}$, the pair has the
syndrome of $c$ alone, the decoder returns a weight-1 correction with that syndrome, and the residual is a weight-3 logical. Chapter 16 (Example 16.3, Exercise 16.6)
found exactly **8** weight-3 logicals of each letter; in this numbering the $X$ ones are

$$
\{0,4,7\}\ \{0,4,8\}\ \{1,4,7\}\ \{1,4,8\}\ \{2,5,7\}\ \{2,5,8\}\ \{0,3,6\}\ \{1,3,6\}.
$$

Each contains 3 pairs, $8\times3 = 24$, but some pairs are shared (e.g. $\{0,4\}$ lies in two triples). The number of **distinct** pairs is 18 (verified, and equal
to the set of failing pairs found by running the decoder). The same holds for $Z$ errors with the triples $\{2,3,4\}, \{3,4,5\}, \{2,4,6\}, \{4,5,6\}, \{0,1,2\},
\{0,1,5\}, \{3,7,8\}, \{6,7,8\}$. The two sets of 18 pairs are **disjoint and together form all 36 pairs** (verified).

**$N_2 = 144$ for Pauli errors decoded apart (DERIVED, verified).** A weight-2 Pauli error on qubits $\{a,b\}$ has 9 letter combinations. Its $X$ part is a pair iff
both letters are $X$ or $Y$ (4 combinations); its $Z$ part is a pair iff both are $Z$ or $Y$ (4 combinations). Every pair is in exactly one of the two failing sets, so
it fails in exactly 4 of its 9 combinations: $N_2 = 36\times4 = 144$.

**The full lookup: $N_2 = 132$ (verified).** Phase 4's joint table counts $Y$ as one error. Among the 324 weight-2 Pauli errors it succeeds on **50** where
separate decoding fails and fails on **38** where separate decoding succeeds: $144 - 50 + 38 = 132$. Of the 50, 24 are $YY$ errors (separate decoding fails on *all*
36 $YY$ pairs, since each pair lies in one of the two failing sets). The other 26 are mixed ($YX$ 13, $ZY$ 6, $XY$ 5, $YZ$ 2). The 38 losses are ties: for example $Z_0X_2$
and $Z_1Y_2$ have the same syndrome and the same weight but differ by $\bar Z = Z_0Z_1Z_2$, so each decoder gets exactly one of the two right (verified). Net effect on
the rate at $p = 0.001$: separate decoding fails $1.091$ times as often (exact; the leading-order ratio is $144/132 = 1.0909$). The gap is small but real, and it is the
first appearance of the theme of Chapters 24–25: **$X$ and $Z$ errors are correlated** through $Y$, and a decoder that ignores the link pays for it.

*Contrast with the Steane code.* For the Steane code the joint and separate decoders fail on exactly the same number of errors at every weight, because of a tie
symmetry (Chapter 13 §D.5, open question D8, closed). For the surface code the counts differ, so the joint table is better at weight 2 as promised in Chapter 13.

**Why the minimum-weight tie-break never matters here (DERIVED; the repository's test plan C).** Two lightest corrections for the same syndrome have equal
weight, so their XOR has even weight and no syndrome. Every logical $\bar X$ has odd weight. So their XOR is a stabilizer, and both corrections are in the same class.
That is why `ambiguous` is false everywhere, and why *any* minimum-weight decoder (the lookup, PyMatching with equal weights, Chapter 19) gives the same verdict on
every error for this code. The argument needs odd $d$ and even-weight checks; it fails for codes without those properties (Exercise 18.9).

**Exact rates and one crossing.** For bit flips, $P_L = \sum_w N_w p^w(1-p)^{n-w}$ with the lookup's counts gives at $p = 0.01$: $1.73\times10^{-3}$ for $d = 3$
($\approx 18p^2$) and $2.71\times10^{-4}$ for $d = 5$ ($N_3 = 292$, $\approx 292p^3$). The two exact curves cross at $p = 0.0925$; below it the larger code is
better (verified). This is one crossing of two code-capacity curves with a minimum-weight decoder, not a threshold estimate (Chapter 22).

## E. Worked examples

### Example 18.1 (introductory): one syndrome, two failing pairs

*Question.* Only check $C = \{3, 6\}$ fires ($d = 3$, $X$ errors). What does the lookup flip? Which weight-2 errors have this syndrome, and what happens to them?

*Answer.* Qubit 6 is the only single qubit that fires $C$ alone, so the lookup returns $\{6\}$ (verified). Pairs with syndrome $\{C\}$: qubit 3 fires $A$ and $C$, so
pairing it with a qubit that fires $A$ alone, 0 or 1, leaves $\{C\}$. After the correction they become $\{0,3,6\}$ and $\{1,3,6\}$: both weight-3 logicals, both
failures (verified). They are two of the 18 pairs. (This is question 1 of `docs/study/phase8.md`.)

### Example 18.2 (introductory): reading a syndrome off the graph

*Question.* $X$ errors on qubits 3 and 7. Which checks fire? Find two lightest corrections and show they are equivalent.

*Answer.* Edge 3 joins $A$ and $C$, edge 7 joins $D$ and $b$: odd nodes $A, C, D$. Corrections of weight 2 with these odd nodes: $\{3, 7\}$, $\{3, 8\}$ (edge 8 is also
$D$–$b$), and $\{4, 6\}$ ($A$–$D$ plus $C$–$b$). Their pairwise XORs are $\{7, 8\}$ and $\{3, 4, 6, 7\}$, both $X$-type checks ($e$ and $c$), so all three are in one class. The
lookup stores $\{3,7\}$ (dictionary order) and PyMatching returns $\{4,6\}$ (Chapter 19): different qubits, same verdict.

### Example 18.3 (project-related): the decoder's bet at $d = 5$

*Question.* Explain, with the syndrome of D.2, why the minimum-weight decoder is not optimal at $p = 0.05$.

*Answer.* Class 1 has one member of weight 5; class 2 has 40 of weight 6. With $x = p/(1-p) = 0.0526$, the leading terms are class 1 $\approx x^5$ and class 2 $\approx
40x^6 = 2.1\,x^5$. The next terms ($122x^7 \approx 0.34\,x^5$ for class 1, $265x^8 \approx 0.04\,x^5$ for class 2) narrow the gap but do not close it. Summing all
weights exactly, class 1 has posterior probability 0.385 (verified). The minimum-weight decoder bets on class 1 and is therefore wrong 61.5% of the time on this
syndrome. The overall effect on $P_L$ is small because such syndromes are rare.

### Example 18.4 (project-related): how big is the table the project would need?

*Question.* Phase 9 runs $d = 11$ with 11 rounds. How many syndromes would a one-letter code-capacity lookup table have, and how many detection-event patterns does
the circuit have?

*Answer.* Code capacity: $2^{60} \approx 1.2\times10^{18}$ rows. Circuit: $r(d^2-1) = 1320$ detectors (Chapter 15, Example 15.4), so $2^{1320}$ patterns. Tables are
out of the question; Chapter 19's decoders work on the graph instead.

## F. Visual summary

```
  DECODER:  syndrome s = He  ──►  correction c with Hc = s   residual r = e ⊕ c passes all checks:
            stabilizer → success;  logical → failure (l·r = 1, l = logical vector)                     (18.1)
  COUNTING: 2^n patterns = 2^m syndromes × 2^(n−m);  each syndrome: half per class
            ⇒ ANY decoder fails on 2^(n−1) patterns (d=3: 256 of 512);  N_w + N_(n−w) = C(n,w)        (18.2)
  WHICH CLASS?  most likely error = lightest (p<½, (18.3))   vs   most likely class = Σ over the class (18.4)
            d=3: identical;  d=5: differ above p ≈ 0.0264  (1 pattern of weight 5 vs 40 of weight 6)
  LOOKUP:   2^((d²−1)/2) rows: 16, 4096, 16.8 M, 2^40, 2^60  → reference decoder only
  GRAPH:    checks = nodes, qubits = edges, + boundary node;  syndrome = odd-degree nodes; chains fire their ends
  d=3 COUNTS: weight-3 logicals (8 per letter) → 18 failing pairs per letter (disjoint, all 36)
            letters apart: 36 × 4 = 144;  full Pauli lookup (Y once): 132  (wins 50, loses 38)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| One-letter problem | `decoders.Problem` (`checks`, `logical`, `syndromes`, `logical_flips`, `syndrome_index`) in `src/qec/decoders.py` | first check = most significant bit of the index |
| Surface code / other CSS codes as problems | `decoders.surface_problems`, `decoders.code_problems` | `code_problems` also serves Shor and Steane |
| Lookup decoder | `decoders.LookupDecoder` (`table`, `min_weight`, `ambiguous`) | built by weight; dictionary-order ties |
| Failure test and exact counts | `decoders.failures`, `decoders.failing_counts`, `decoders.class_weights`, `decoders.all_patterns` | (18.1), Theorem 18.1 |
| Pauli errors, letters apart | `decoders.pauli_failures`, `decoders.pauli_failing_counts`; `noise.has_x`, `noise.has_z` | Y = X and Z |
| Full Pauli lookup ($d = 3$) | `surface.stabilizer_code`, `StabilizerCode.count_failing_patterns_by_weight`, `StabilizerCode.failures` | Phase 4's joint table |
| Exact rates, break-even | `decoders.rate_from_counts`, `decoders.break_even` | Chapter 19 §D.6 |
| Tests | `tests/test_decoders.py`: `test_counts_that_hold_for_any_decoder`, `test_minimum_weight_decoders_fail_on_exactly_the_hand_derived_pairs`, `test_the_two_sets_of_failing_pairs_split_all_pairs`, `test_no_syndrome_has_lightest_corrections_of_both_logical_classes`, `test_exact_counts_for_depolarizing_noise_are_pinned` | the test file's docstring is a hand-written verification plan (parts A–H) worth reading |
| Study note | `docs/study/phase8.md` | |

**Annotated excerpt** (`failing_counts`, which turns Theorem 18.1's bookkeeping into an exact count):

```python
syndromes = all_patterns(problem.m)                    # every possible syndrome, once
corrections = decoder.decode(syndromes)                # the decoder's single answer for each
wrong_class = 1 - problem.logical_flips(corrections)   # the class the decoder did NOT bet on
return class_weights(problem)[np.arange(len(syndromes)), wrong_class].sum(axis=0).tolist()
#      ^ A[s, b, w]: patterns with syndrome s, class b, weight w   -> N_w = sum over s of A[s, wrong class, w]
```

Algorithmic purpose: exact failing counts by weight from $2^m$ decoder calls instead of $2^n$. Scientific purpose: these counts are the *predictions* that E8.1
compares its samples with (Chapter 19 §D.6), and the input of every exact rate and break-even point in Phase 8.

## H. Common misconceptions

1. **"The decoder must find the error that happened."** It must find a correction in the right *class*; many different corrections are equally good (D.1).
2. **"A better decoder fails on fewer patterns."** Every decoder fails on exactly half the patterns; a better one fails on *less likely* patterns (Theorem 18.1).
3. **"Minimum weight is optimal."** It finds the most likely *error*; the optimal decoder finds the most likely *class*, and for $d = 5$ they differ above
   $p \approx 0.026$ (D.2).
4. **"The lookup table is the best decoder, so use it everywhere."** It is minimum weight, not optimal, and its size is $2^{(d^2-1)/2}$ (D.3).
5. **"In the decoding graph, the boundary node is one physical boundary."** It merges both boundaries of the type, so the graph cannot by itself say whether a
   residual is logical (D.4).
6. **"Decoding $X$ and $Z$ separately loses nothing for a CSS code."** It treats $Y$ as two errors; for $d = 3$ that costs 144 vs 132 failing weight-2 errors (D.5).
7. **"The full Pauli lookup is better on every error."** It wins 50 weight-2 errors and loses 38 (D.5).
8. **"Different lightest corrections can give different verdicts."** Not for odd-$d$ surface codes: they always differ by a stabilizer (D.5).

## I. Exercises

Solutions: [solutions/ch18_solutions.md](solutions/ch18_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**18.1** Explain in your own words why no decoder can avoid failing on half of all $X$-error patterns, and why decoding still reduces the error rate.

**18.2** Why is the lightest error the most likely one under independent bit flips with $p < \frac12$? What would change for $p > \frac12$?

**18.3** What is the difference between the most likely error and the most likely class? Describe a situation (not necessarily a real code) where they disagree.

### Mathematical and computational

**18.4** For $d = 5$ and $X$ errors: how many patterns share each syndrome, how many of them are in each class, and on how many patterns does every decoder fail?

**18.5** Prove (18.2). Check it on the union-find counts $(0, 0, 21, 49, 63, 63, 35, 15, 9, 1)$.

**18.6** Compute the number of rows of a one-letter lookup table for $d = 7$ and its size in bytes if each row stores a 49-bit correction packed into 7 bytes
instead of 49.

**18.7** Draw the decoding graph for $Z$ errors of $d = 3$ (nodes $a, b, c, e$ and the boundary). Which qubits are boundary edges?

**18.8** For the example syndrome of D.2 ($d = 5$), find the leading-order crossing including the next term of each class: solve $x^5 + 122x^7 = 40x^6 + 265x^8$
numerically. Is it closer to the exact 0.0264?

**18.9** Give a small CSS code (or a graph) in which two lightest corrections for the same syndrome differ by a logical operator. Which assumption of the D.5 argument
fails?

### Project-related

**18.10** Using `decoders.LookupDecoder(decoders.surface_problems(5)[0])`, reproduce the distribution of `min_weight` (1, 21, 186, 796, 1560, 1196, 336) and check that
`ambiguous` is never true.

**18.11** Using `decoders.class_weights`, write a function that returns the exact failure probability of the maximum-likelihood decoder for a `Problem` and a bit-flip
probability $p$. Confirm the $d = 3$ result of D.2 at $p = 0.1$.

### Substantial independent exercise

**18.12** *How much does optimal decoding buy?* For the $d = 5$ surface code under bit flips, compute the exact failure rates of the minimum-weight and the
maximum-likelihood decoders for $p$ from 0.01 to 0.3. *Acceptance criteria*, fixed before running: (a) your minimum-weight rates equal
`decoders.rate_from_counts(decoders.failing_counts(...), p, 1 - p)` to $10^{-12}$; (b) you locate the smallest $p$ where the two decoders differ to 3 decimals and compare
with 0.0264; (c) you plot the ratio of the two rates and state its largest value in the range; (d) you say what your result implies, and does not imply, for the
circuit-level experiments of Phase 9.

### Hints

- 18.1: count patterns per syndrome and per class; then think about probabilities.
- 18.2: write $P(e)$ as $(1-p)^n x^w$.
- 18.3: picture one light error against many slightly heavier ones.
- 18.4: Theorem 18.1 with $n = 25$, $m = 12$.
- 18.5: what is the syndrome and the class of the complement of $e$?
- 18.6: $2^{24}$ rows.
- 18.7: Exercise 18.7 of the script's output lists the boundary qubits; derive them from the four $X$-type checks.
- 18.8: bisection on $x$, then $p = x/(1+x)$.
- 18.9: what if a logical operator had even weight?
- 18.10: `numpy.bincount(decoder.min_weight)`.
- 18.11: (18.4); take the larger class for each syndrome.
- 18.12: start from your 18.11 function.

## J. Chapter summary

**Main concepts.**
- A decoder maps syndromes to corrections; success means the residual is a stabilizer, failure that it is a logical.
- Errors with one syndrome split equally into two classes (one letter), so every decoder fails on half the patterns; good decoders fail on unlikely ones.
- Minimum weight = most likely error; the optimal decoder picks the most likely class. For $d = 3$ they coincide; for $d = 5$ they differ slightly above
  $p\approx0.026$.
- Lookup tables are exact minimum-weight decoders with $2^{(d^2-1)/2}$ rows: a reference, not a practical method.
- The decoding graph turns syndromes into odd-degree nodes and corrections into edge sets with those odd nodes.
- Separate $X$/$Z$ decoding of $d = 3$ fails on 144 weight-2 Pauli errors, the full Pauli lookup on 132.

**Important formulas.** (18.1) success/failure · Theorem 18.1 · (18.2) complement symmetry · (18.3) $P(e) = (1-p)^n x^w$ · (18.4) class probability.

**Key conclusions.** The repository's Phase 8 decoders are all minimum-weight or approximations to it; their failure counts are exact predictions; the optimal decoder
would do slightly better at $d = 5$ and moderate $p$, and noticeably better when $Y$ errors are taken into account.

**Connections.** Chapter 19 finds lightest corrections on the graph without a table (matching) or approximately and fast (union-find), and reads E8.1–E8.2; Chapters
24–25 return to $X$/$Z$ correlations.

**Readiness checklist.**
- [ ] I can say what a decoder returns and when it fails.
- [ ] I can prove that every decoder fails on half the patterns.
- [ ] I can explain minimum weight vs most likely class with the $d = 5$ example.
- [ ] I can build the $d = 3$ lookup table and the decoding graph by hand.
- [ ] I can derive $N_2 = 18$ and 144 and explain 132.

**Next:** Chapter 19, matching and union-find.

## K. References

- S. Bravyi, M. Suchara, A. Vargo, "Efficient algorithms for maximum likelihood decoding in the surface code", *Phys. Rev. A* **90**, 032326 (2014), arXiv:1405.4883
  (citation verified in session 6 via the arXiv record and DOI). Maximum-likelihood (degenerate) decoding of the surface code; content recalled, UNVERIFIED.
- E. Dennis, A. Kitaev, A. Landahl, J. Preskill, *J. Math. Phys.* **43**, 4452 (2002) (verified in session 5). Decoding the surface code as a matching problem; the
  optimal decoder and its relation to a statistical-mechanics model (recalled, UNVERIFIED).
- Chapter 4's references for syndrome decoding of classical codes (MacWilliams–Sloane, recalled).
- Repository: `src/qec/decoders.py`, `tests/test_decoders.py`, `docs/study/phase8.md`.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch18.py` (53 checks, all PASS on 2026-11-26; deterministic, about 3 s; output saved next to the script).
The script was written before the text; its first 47 checks passed on the first run. Six checks were added with the text and solutions. One hand prediction among them was wrong
and corrected: the two-term crossing of Exercise 18.8 (I guessed $x = 0.0270$, $p = 0.0263$; it is $x = 0.0271$, $p = 0.0264$). Also corrected before it reached the
checks: my "wrong two times in three" in Example 18.3 had ignored the next terms (the exact figure is 61.5%). Hand predictions that held: the checks and logical of the $d = 3$ problem; Theorem 18.1's counts for
$d = 3, 5$ and for Pauli errors; (18.2) for $d = 3, 5$; valid corrections of all three decoders; my own brute-force minimum-weight decoder against the lookup; the
lightest-weight distribution and absence of ambiguous syndromes; the table sizes; the tie-break; the decoding graphs and boundary-edge counts; odd-degree syndromes;
the 8 + 8 triples, 18 + 18 pairs, 144, 132, 50/38, the $YY$ count and the tie example; the ratio 1.091; the $d = 3$/$d = 5$ crossing 0.0925. The
maximum-likelihood comparison of D.2 was explored in the scratchpad before the check was written and is labelled "computed, not predicted"; its leading-order estimate
1/41 was derived afterwards.

| Item | How checked | Result |
|---|---|---|
| D.1 Theorem 18.1 ($d = 3, 5$; Pauli $d = 3$), (18.2), correction validity (3 decoders, all syndromes) | `class_weights`, `failing_counts`, enumeration | PASS |
| D.2 own minimum-weight decoder; maximum-likelihood vs minimum weight ($d = 3$ grid, $d = 5$ values, first difference, example syndrome) | own code, `class_weights` | PASS |
| D.3 table sizes, `min_weight` distributions, tie-break | `LookupDecoder` | PASS |
| D.4 graph edges ($d = 3$, both letters), boundary edges ($d \le 9$), odd-degree syndromes (512 patterns) | enumeration | PASS |
| D.5 weight-3 logicals, failing pairs, 144, 132, 50/38, $YY$, tie example, ratios, small-$p$ rates, crossing | enumeration, `StabilizerCode` | PASS |
| Examples 18.1, 18.3; Exercises 18.4, 18.6, 18.7, 18.8 | enumeration, bisection | PASS |
| Theorem 18.1, (18.1)–(18.4), the $N_2$ arguments, the tie-break argument | by hand | DERIVED |
