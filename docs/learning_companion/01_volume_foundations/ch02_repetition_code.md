# Chapter 2. The Repetition Code: Redundancy, Majority Vote and the First Logical Error Rate

*Volume I, Chapter 2. Version 1 (2026-11-25). Status: drafted and checked. Estimated study time:
3–5 hours. Target levels: L2, L3.*

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** encoding, decoding, and logical (block) failure for the repetition code.
2. **Derive** $P_L = 3p^2 - 2p^3$ for the 3-bit code in two ways, and $P_L = 10p^3 - 15p^4 + 6p^5$ for
   the 5-bit code.
3. **Prove** that the 3-bit code helps exactly when $p < 1/2$, using the factorisation
   $p - P_L = p(1-p)(1-2p)$.
4. **Explain** why, at small $p$, the failure probability of an $n$-bit code behaves like
   $\binom{n}{(n+1)/2}\,p^{(n+1)/2}$, and read this as a slope on a log-log plot.
5. **Describe** the repetition code by parity checks ("do neighbouring bits agree?"), the form the
   quantum three-qubit code will copy.
6. **Read** experiment E1.1 (`results/phase1_classical_mc.csv`) and say what it tests and what it
   does not.

## B. Prerequisite check

| You need | Where |
|---|---|
| Binomial distribution, $P(W \ge t)$, small-$p$ approximation | Chapter 1, D.2–D.3 |
| Monte Carlo estimate, Wilson interval | Chapter 1, D.5–D.7 |
| *Not needed:* quantum mechanics, matrices | — |

If you can reproduce Example 1.1 of Chapter 1 ($P(W\ge2) = 0.028$ at $p = 0.1$), you are ready.

## C. Motivation and intuition

You have to store one bit for a while, and storage is unreliable: by the time you read it, it has
flipped with probability $p$. Nothing about the storage can be improved. What can you do?

Use more storage: write the bit three times. When you read, take the majority. A single flip is
outvoted by the other two copies. You fail only if at least two of the three copies flipped, and if
flips are rare and independent, two flips are much rarer than one.

This is the oldest idea in error correction and the template for everything in this book:

1. **Encode** a small amount of information into a larger, redundant object.
2. Let **noise** act on the larger object.
3. **Decode**: make the best guess of the original information from the noisy object.
4. **Failure** (a *logical error*) is when the guess is wrong.

The price is more storage (three bits instead of one) and the hope is a much smaller failure
probability. The whole field is about making this trade as good as possible, and, for qubits, about
making it possible at all.

## D. Formal theory

### D.1 Encoding, codewords, rate

The **repetition code of length $n$** encodes one bit $b$ as $n$ copies:

$$
0 \mapsto \underbrace{00\cdots0}_{n}, \qquad 1 \mapsto \underbrace{11\cdots1}_{n}.
$$

The two strings $00\cdots0$ and $11\cdots1$ are the **codewords**. Any other $n$-bit string is not a
codeword; seeing one tells you an error happened.

The **rate** of a code is (information bits)/(stored bits) $= 1/n$ here. A low rate means lots of
redundancy. (Chapter 4 meets codes with better rates, such as Hamming(7,4) with rate $4/7$.)

Two codewords differ in all $n$ positions, so it takes $n$ flips to turn one codeword into the other
without leaving a trace. This number is the **distance** $d$ of the code (formal definition in Chapter
4): for the repetition code, $d = n$.

### D.2 Decoding by majority vote

For odd $n$, the **majority-vote decoder** outputs 1 if more than half the received bits are 1, and 0
otherwise. (For even $n$, a tie is possible, e.g. `0011`, and the decoder must guess; this is why the
repository's `majority_vote` raises an error for even $n$.)

Majority vote outputs the codeword *closest* to the received string, i.e. the one that needs the
fewest flips to explain what was received. Under the BSC with $p < 1/2$, fewer flips are more likely
than more flips (by Chapter 1's formula (1.2), a pattern of weight $w$ has probability
$p^w(1-p)^{n-w}$, which decreases as $w$ increases exactly when $p/(1-p) < 1$, i.e. $p < 1/2$). So
majority vote picks the **most likely** codeword. This principle, *decode to the most likely
explanation*, returns in every decoder of this book (lookup tables, matching).

### D.3 The 3-bit code: deriving $P_L = 3p^2 - 2p^3$

Sent: $000$ (by symmetry, sending $111$ gives the same failure probability). Each bit flips
independently with probability $p$.

**Method 1: list the failing patterns.** Majority vote fails when the received word has two or three
1s. The failing error patterns are:

| Pattern | Weight | Probability |
|---|---|---|
| `110`, `101`, `011` | 2 | $p^2(1-p)$ each |
| `111` | 3 | $p^3$ |

Adding:

$$
P_L = 3p^2(1-p) + p^3 = 3p^2 - 3p^3 + p^3 = 3p^2 - 2p^3. \tag{2.1}
$$

**Method 2: use the binomial tail.** Failure means $W \ge 2$ where $W \sim \mathrm{Binomial}(3, p)$:

$$
P_L = P(W \ge 2) = \binom{3}{2}p^2(1-p) + \binom{3}{3}p^3 ,
$$

the same expression. (DERIVED; confirmed in `verification/verify_session1.py` by enumerating all 8
patterns at $p = 0.01, 0.1, 0.2, 0.5$, and against the repository's
`classical.repetition_failure_probability(3, p)`.)

Numbers: at $p = 0.1$, $P_L = 0.03 - 0.002 = 0.028$; at $p = 0.01$, $P_L = 0.000298$; at
$p = 0.001$, $P_L = 2.998\times10^{-6}$.

### D.4 When does the code help? The break-even point

The code helps when $P_L < p$, i.e. the encoded bit fails less often than an unencoded one.
Compute the difference and factorise:

$$
p - P_L = p - 3p^2 + 2p^3 = p\,(1 - 3p + 2p^2) = p\,(1-p)(1-2p). \tag{2.2}
$$

(Check the factorisation: $(1-p)(1-2p) = 1 - 2p - p + 2p^2 = 1 - 3p + 2p^2$. ✓)

For $0 < p < 1$ the factors $p$ and $1-p$ are positive, so the sign of $p - P_L$ is the sign of
$1 - 2p$:

- $p < 1/2$: $p - P_L > 0$, the code **helps**;
- $p = 1/2$: $P_L = p = 1/2$, the code makes no difference;
- $p > 1/2$: the code **hurts**.

The value $p = 1/2$ is the code's **break-even point**. (Careful: in the quantum chapters you will meet
"break-even" or "pseudo-threshold" for single codes (e.g. the Shor code's 0.1049), and the
**threshold** of a code *family*. They are different things; Chapter 9 §9.8 and Chapter 22.)

**How much does it help?** Divide by $p$:

$$
\frac{P_L}{p} = 3p - 2p^2 \approx 3p \quad (p \ll 1).
$$

At $p = 0.001$ the encoded bit fails about $3 \times 0.001 = 0.003$ times as often, roughly 333 times
less often than a bare bit. The improvement factor grows as the hardware gets better: that is the
general shape of error correction.

### D.5 General odd $n$

For odd $n$, majority vote fails when more than half the bits flip, i.e. when $W \ge t$ with

$$
t = \frac{n+1}{2}.
$$

By Chapter 1, (1.6):

$$
P_L(n) = \sum_{w=(n+1)/2}^{n} \binom{n}{w}\,p^w(1-p)^{n-w}. \tag{2.3}
$$

**Example: $n = 5$** ($t = 3$):

$$
\begin{aligned}
P_L(5) &= \binom{5}{3}p^3(1-p)^2 + \binom{5}{4}p^4(1-p) + \binom55 p^5 \\
&= 10p^3(1 - 2p + p^2) + 5p^4(1-p) + p^5 \\
&= 10p^3 - 20p^4 + 10p^5 + 5p^4 - 5p^5 + p^5 \\
&= 10p^3 - 15p^4 + 6p^5. 
\end{aligned} \tag{2.4}
$$

(DERIVED; checked by enumeration of all 32 patterns.) At $p = 0.1$: $0.01 - 0.0015 + 0.00006 = 0.00856$,
against 0.028 for $n = 3$.

**Small-$p$ behaviour.** By Chapter 1, (1.7), the first term dominates:

$$
P_L(n) \approx \binom{n}{(n+1)/2}\,p^{(n+1)/2}. \tag{2.5}
$$

Taking logarithms, $\log P_L \approx \log\binom{n}{t} + t\log p$: on a log-log plot the curve is a
straight line of **slope $t = (n+1)/2$**. Slope 2 for $n = 3$, 3 for $n = 5$, 4 for $n = 7$. Figure 2.1
shows this.

Note on the general statement: a code of distance $d$ can correct up to $\lfloor (d-1)/2 \rfloor$ errors,
so it fails only when at least $\lfloor (d-1)/2\rfloor + 1$ errors occur. For odd $d$ that is $(d+1)/2$.
The surface-code curves of Phase 9 have small-$p$ slopes close to this value: 1.96, 2.95, 4.03, 4.87, 5.96
for $d = 3, \dots, 11$ (SIMULATED: slopes between $p = 0.001$ and $0.002$ from E9.3's saved counts, Z basis;
project explanation §4.1).

**What this comparison does and does not show.** The derivation of (2.5) is a proof for *one* setting only:
the repetition code, independent bit flips of equal probability $p$, and majority-vote decoding. It is **not**
a general proof of how the surface code scales. For the surface code, the exponent $(d+1)/2$ is expected only
when several further conditions hold:

1. **Noise model.** Every elementary fault (a gate error, a measurement flip, …) has probability proportional
   to $p$, and faults happen independently. Under a different noise model (for example, strongly correlated
   errors or very unequal error rates) the exponent can change.
2. **Fault mechanisms.** Under circuit-level noise a *single* fault inside the syndrome-measurement circuit can
   spread to several data qubits (so-called "hook" errors, Chapters 16 and 20). What matters is the **fault
   distance**: the smallest number of faults that produce an undetected logical error. A badly chosen gate
   order can make the fault distance smaller than $d$ (ESTABLISHED idea; references will be given in Chapter 16,
   bibliographic details UNVERIFIED). The repository uses Stim's built-in generator
   (`stim.Circuit.generated("surface_code:rotated_memory_z", …)` in `src/qec/surface.py`). *Checked in session 3
   (SIMULATED, using Stim's own search functions):* for $d = 3, 5, 7$ in both bases, the circuits the repository uses
   have fault distance exactly $d$ (with hyperedges included for $d = 3, 5$); the same circuits with the CNOT layers
   re-ordered so that a mid-circuit ancilla fault spreads *along* a logical operator have fault distance only
   $(d+1)/2$ (2, 3, 4), and fail about 10 times more often at $p = 0.001$. Script and output:
   `docs/learning_companion/verification/investigate_a10_cnot_order.py` (open question A10, now closed). So the
   first condition-2 worry does not apply to the repository's circuits; conditions 1, 3 and 4 still do.
3. **Decoder.** The decoder must actually correct *every* combination of up to $\lfloor(d-1)/2\rfloor$
   faults. A decoder that falls short of this (or a mismatch between the decoder's error model and the true
   noise) gives a smaller exponent.
4. **Small enough $p$.** The leading term must dominate. Near the threshold it does not.

So the agreement of the Phase 9 slopes with 2, 3, 4, 5, 6 is an *observation* (SIMULATED) that is consistent
with the standard expectation for this noise model, circuit and decoder. The repetition code is the simplest
place to understand *why* the exponent grows with distance. It does not *prove* the surface-code result;
Chapters 20 and 22 return to this.

**Break-even for every odd $n$ is $p = 1/2$.** At $p = 1/2$ every pattern is equally likely, and by
symmetry exactly half of the $2^n$ patterns have weight $\ge (n+1)/2$ (each such pattern's complement has
weight $\le (n-1)/2$), so $P_L = 1/2$. For $p < 1/2$ a longer code is better; for $p > 1/2$, worse. All the
curves pass through the same point. (DERIVED. A proof that the crossing is *only* at $1/2$ for all $n$ is
exercise 2.10 ⭑.)

![Figure 2.1](../figures/fig2_1_repetition_codes.png)

*Figure 2.1 (generated by `docs/learning_companion/figures/make_figures.py` from the exact formula (2.3), DERIVED; no
simulation). Left: log-log axes; each code is a straight line of slope $(n+1)/2$ at small $p$; the "no
code" line has slope 1. Right: linear axes; all curves meet at $p = 1/2$, and below it longer codes are
lower (better).*

Read the left panel at $p = 10^{-3}$: no code $10^{-3}$; $n=3$: $3\times10^{-6}$; $n=5$: $10^{-8}$; $n=7$:
$3.5\times10^{-11}$. Each extra two bits buys about a factor of 300–1000 here. **Compare with the shape of
the Phase 9 figure**: the same fan of straight lines at small $p$, but there the lines cross at a much
smaller $p$ (around 0.006–0.008) rather than all at one point; Chapter 22 explains why.

### D.6 The cost: rate and the classical "limit"

The $n$-bit repetition code has rate $1/n$, which goes to 0 as $n$ grows: you pay more and more storage
per bit. Classical information theory shows that much better trade-offs exist (codes whose rate stays
fixed while the error goes to zero, below the channel's capacity; ESTABLISHED, Shannon 1948, details
UNVERIFIED). For quantum codes the same tension exists: the surface code is, like the repetition code,
a low-rate code (one logical qubit per $2d^2-1$ physical qubits), chosen for other virtues (local checks).

### D.7 The repetition code as parity checks

*Numbering.* In this chapter the bits are numbered 1, 2, 3 ($b_1, b_2, b_3$); in the Python code below, NumPy column 0 is
bit 1. From Chapter 6 on, qubits are numbered from 0, as in the repository, so these checks become $Z_0Z_1$ and $Z_1Z_2$.

Majority vote reads all the bits. The quantum version cannot do that (reading qubits destroys their
superposition; Chapter 5). So here is a second way to decode the 3-bit code that never looks at the
bits' *values*, only at whether they *agree*:

- Check 1: is $b_1 \oplus b_2 = 0$? (Do bits 1 and 2 agree?)
- Check 2: is $b_2 \oplus b_3 = 0$? (Do bits 2 and 3 agree?)

Here $\oplus$ is XOR (addition mod 2; Chapter 3). For both codewords `000` and `111`, both checks give 0.
The pair of check results, the **syndrome**, depends only on the error, not on which codeword was
sent:

| Error pattern $e$ | Check 1 $e_1\oplus e_2$ | Check 2 $e_2\oplus e_3$ | Syndrome | Most likely error (correction) |
|---|---|---|---|---|
| `000` | 0 | 0 | `00` | none |
| `100` | 1 | 0 | `10` | flip bit 1 |
| `010` | 1 | 1 | `11` | flip bit 2 |
| `001` | 0 | 1 | `01` | flip bit 3 |
| `110` | 0 | 1 | `01` | flip bit 3 (wrong: result `111`) |
| `101` | 1 | 1 | `11` | flip bit 2 (wrong) |
| `011` | 1 | 0 | `10` | flip bit 1 (wrong) |
| `111` | 0 | 0 | `00` | none (wrong, undetected) |

Why does the syndrome depend only on the error? If the sent codeword is $c$ and the error is $e$, the
received word is $r = c \oplus e$ (bitwise). Then $r_1 \oplus r_2 = (c_1 \oplus c_2) \oplus (e_1 \oplus
e_2) = 0 \oplus (e_1\oplus e_2)$, because the codeword's own checks are 0. The same for check 2.

Decoding = look up the syndrome in the table, flip the indicated bit. This decoder fails on exactly the
same four patterns as majority vote (the last four rows), so it has the same $P_L = 3p^2 - 2p^3$.

**Why this matters.** In Chapter 8, the three-qubit code measures exactly these two checks, written as
the quantum operators $Z_1Z_2$ and $Z_2Z_3$, and uses exactly this table. Learning the table here, where
everything is classical, removes half of the difficulty of Chapter 8.

In matrix form (Chapter 4), the checks are the rows of the **parity-check matrix**

$$
H = \begin{pmatrix} 1 & 1 & 0 \\ 0 & 1 & 1 \end{pmatrix},
$$

and the syndrome is $H e$ computed mod 2. The repository builds exactly this matrix in
`classical.repetition_code(3)` ("Check $i$ compares bit $i$ with bit $i+1$"), confirmed in
`verify_session1.py`.

### D.8 Experiment E1.1: what the repository simulated

From `logs/experiment_log.md` (E1.1) and `scripts/phase1_classical_mc.py`:

| Item | Value |
|---|---|
| Codes | repetition $n = 3, 5, 7$; Hamming(7,4) (Chapter 4) |
| Noise | BSC($p$), nine values of $p$ from 0.01 to 0.5 |
| Decoder | minimum-weight syndrome lookup (equals majority vote for repetition codes) |
| Metric | block error rate per shot |
| Shots | about 1000 expected failures per point, clamped to $[10^6, 2\times10^7]$ |
| Uncertainty | 95% Wilson interval per point |
| Pass rule (fixed before the run) | a point disagrees if its exact two-sided binomial p-value is below $0.01/36$ (Bonferroni; Chapter 21). PASS = no point disagrees |
| Seed | 20261111; point (code $i$, $p_j$) uses `default_rng([seed, i, j])` |
| Result | PASS: 0 of 36 points disagree; smallest p-value 0.019; 111,404,989 shots in 22 s (SIMULATED) |

The log states four caveats itself; two are worth learning from now:

- **5 of 36 Wilson intervals missed the formula where about 1.8 were expected.** That alone has a 3.2%
  chance, so the builder ran a follow-up with new seeds (E1.2, E1.3), which found 2 of 36 misses. The
  combined reading: chance. (Lesson: with many points, some intervals miss; a pre-set rule decides what
  counts as a real disagreement. Chapter 10.)
- **The run tests the sampler more than the formulas.** The formulas had already been checked exactly by
  enumerating all error patterns in the tests. A Monte Carlo agreement mostly shows the random sampling
  and counting pipeline has no detectable error.

## E. Worked examples

### Example 2.1 (introductory): the 3-bit code at $p = 0.2$

$P_L = 3(0.04) - 2(0.008) = 0.12 - 0.016 = 0.104$. The bare bit fails with probability 0.2; encoding
almost halves it. Using (2.2): $p - P_L = 0.2 \times 0.8 \times 0.6 = 0.096$, and indeed
$0.2 - 0.104 = 0.096$. ✓

Saved simulation (E1.1, `results/phase1_classical_mc.csv`): at $p = 0.2$, 103,996 failures in
1,000,000 shots, Wilson interval $[0.10340, 0.10460]$, containing 0.104. (SIMULATED)

### Example 2.2 (project-related): how many shots for 1000 failures?

E1.1's rule: shots ≈ 1000 / (predicted rate), clamped to $[10^6, 2\times10^7]$.

- $n = 3$, $p = 0.01$: $P_L = 2.98\times10^{-4}$, so $1000 / 2.98\times10^{-4} = 3{,}355{,}705$ shots
  (rounded up). That is exactly the number in the CSV row of Chapter 1, Example 1.2.
- $n = 5$, $p = 0.01$: $P_L = 10(10^{-6}) - 15(10^{-8}) + 6(10^{-10}) = 9.8506\times10^{-6}$; 1000 failures
  would need $1.015\times10^8$ shots, above the $2\times10^7$ cap. So the run used $2\times10^7$ shots and
  expected $197$ failures; it observed 184. The log marks it "below target". By Chapter 1, (1.10), its
  relative standard error is about $1/\sqrt{197} \approx 7\%$, a weaker check than the others (3%).
- $n = 7$, $p = 0.01$: $P_L \approx \binom74 p^4 = 35\times10^{-8}$; the log reports 11 failures at the cap,
  and notes that the 1000-failure target "would need about $3\times10^9$ shots". Check: $1000 / (3.4\times10^{-7})
  \approx 2.9\times10^9$. ✓ (The exact $P_L(7)$ at 0.01 is slightly below $35\times10^{-8}$; computing it is
  exercise 2.6.)

### Example 2.3 (computational): simulate the 3-bit code with parity checks

```python
import numpy as np
from qec import stats

rng = np.random.default_rng(7)
shots, p = 200_000, 0.05
e = (rng.random((shots, 3)) < p).astype(np.uint8)        # error patterns (sent word 000)
s1, s2 = e[:, 0] ^ e[:, 1], e[:, 1] ^ e[:, 2]            # the two parity checks
correction = np.zeros_like(e)
correction[(s1 == 1) & (s2 == 0), 0] = 1                 # syndrome 10 -> flip bit 1
correction[(s1 == 1) & (s2 == 1), 1] = 1                 # syndrome 11 -> flip bit 2
correction[(s1 == 0) & (s2 == 1), 2] = 1                 # syndrome 01 -> flip bit 3
residual = e ^ correction                                # 000 or 111 after correction
failures = int(residual.any(axis=1).sum())               # 111 means a logical error
print(failures, failures / shots, stats.wilson_interval(failures, shots), 3 * p**2 - 2 * p**3)
```

Note the line `residual = e ^ correction`: after a correction, the residual is always a codeword (`000`
or `111`), never a mixed pattern. That fact is general (the correction always has the same syndrome as
the error, so their XOR has syndrome `00`) and returns in Chapter 8 as "error times correction is a
stabilizer or a logical operator". Running this snippet is exercise 2.8.

## F. Visual summary

```
 1 bit ──encode──▶ 3 bits ──noise (BSC p)──▶ 3 noisy bits ──decode──▶ 1 bit
   b                bbb         e₁e₂e₃          r = bbb ⊕ e      majority / syndrome table
                                                                   │
                         fails  ⇔  at least 2 of e₁,e₂,e₃ are 1   ◀┘
                         P_L = 3p² − 2p³  (≈ 3p² for small p)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Repetition code as a linear code | `src/qec/classical.py`: `repetition_code(n)` | Builds the $(n-1)\times n$ matrix of neighbour checks |
| Majority vote | `classical.majority_vote` | Refuses even $n$ (ties) |
| Exact formula | `classical.repetition_failure_probability(n, p)` = `stats.binomial_tail((n+1)//2, n, p)` | Formula (2.3) in one line |
| Monte Carlo | `classical.count_block_errors(code, p, shots, rng)` | Random message → encode → flip → decode → compare |
| Experiment | `scripts/phase1_classical_mc.py`; results `results/phase1_classical_mc.csv`, figure `figures/phase1_classical_mc.png` | Plan and pass rule in the docstring |
| Follow-ups | E1.2, E1.3 in `logs/experiment_log.md` | Replication with new seeds |
| Study note | `docs/study/phase1.md` | A shorter version of this chapter plus Hamming |

The repository decodes the repetition code with the *general* syndrome-lookup decoder of `LinearCode`
(Chapter 4), not with majority vote, and checks in its tests that the two agree. Excerpt
(`classical.py`):

```python
def repetition_failure_probability(n, p):
    """Majority vote over n bits (n odd) fails when (n + 1) / 2 or more bits flip."""
    if n < 1 or n % 2 == 0:
        raise ValueError("the majority-vote formula needs an odd n")
    return stats.binomial_tail((n + 1) // 2, n, p)
```

## H. Common misconceptions

1. **"Three copies protect against any one error, so the code never fails when $p$ is small."** It fails
   whenever two errors happen, which has probability $\approx 3p^2 > 0$.
2. **"More redundancy always helps."** Only below break-even ($p < 1/2$ here). Above it, more copies make
   the majority *more* reliably wrong. In quantum codes break-even is far lower (e.g. 0.1049 for Shor),
   and under circuit-level noise the analogous point for the surface code is lower still.
3. **"Majority vote and syndrome decoding are different decoders."** For the repetition code they fail on
   exactly the same patterns.
4. **"The syndrome tells you the bit values."** It tells you only which neighbours disagree. For `000` and
   `111` it is the same. This is the property that makes quantum syndrome measurement possible.
5. **"The four curves of `figures/phase1_classical_mc.png` show which code is best."** No: they have
   different rates (1/3, 1/5, 1/7, 4/7) and Hamming's block carries 4 message bits (E1.1, caveat 4).
6. **"Agreement between simulation and formula proves the formula."** The formula is proved by the
   derivation; agreement shows the *simulation* has no detectable bug.

## I. Exercises

Solutions: [solutions/ch02_solutions.md](solutions/ch02_solutions.md).

### Beginner (conceptual)

**2.1** Why does majority vote choose the *most likely* codeword when $p < 1/2$, and what goes wrong
when $p > 1/2$?

**2.2** The 3-bit code fails on `110`. Explain in words why a decoder that only sees the syndrome cannot
avoid this failure.

**2.3** Explain why the syndrome of the received word equals the syndrome of the error.

### Mathematical and computational

**2.4** Derive $P_L$ for $n = 3$ if the channel is *not* symmetric: 0 flips to 1 with probability $q$ but
1 never flips to 0. Sending `000`, what is $P_L$? Sending `111`?

**2.5** Verify the expansion (2.4) for $n = 5$ and evaluate it at $p = 0.01$ and $p = 0.2$.

**2.6** Derive $P_L(7)$ as a polynomial in $p$ and evaluate it at $p = 0.01$. Compare with
the approximation $35p^4$.

**2.7** Using (2.5), at what $p$ does the $n = 3$ code give $P_L = 10^{-9}$? And $n = 7$?
(Use the approximation; then check numerically with `classical.repetition_failure_probability`.)

**2.8** Run Example 2.3. Report the count, the interval and whether it contains the exact value. Then
change the seed three times and record how often the interval contains the exact value.

### Project-related

**2.9** Open `results/phase1_classical_mc.csv`. For repetition $n = 5$, list the nine points whose
`inside_wilson` column is `False`, if any, and compute how many standard errors each lies from the
formula. Compare with the log's statement "5 of the 36 95% intervals miss the formula" (all codes).

### ⭑ Harder

**2.10** Prove that for odd $n \ge 3$, $P_L(n) < p$ for all $0 < p < 1/2$. (Hint: compare $P_L(n)$ with
$P_L(n-2)$ by conditioning on the last two bits.)

### Substantial independent exercise

**2.11** *Your own repetition-code experiment.* Without copying from `scripts/phase1_classical_mc.py`,
write a script that, for $n \in \{3, 5\}$ and $p \in \{0.01, 0.02, 0.05, 0.1, 0.2\}$:

1. chooses shots for about 1000 expected failures (cap $10^7$),
2. simulates majority-vote decoding with a seeded generator,
3. prints a table: $n$, $p$, shots, failures, rate, Wilson interval, exact $P_L$, and whether the interval
   contains it,
4. counts how many of the 10 intervals miss, and says whether that number is surprising (use the binomial
   distribution with 10 trials and probability 0.05).

Acceptance: you wrote every line yourself; the table is reproducible from your seed; you can explain each
column. Compare one of your rows with the repository's row for the same $(n, p)$: they should agree within
their intervals, not exactly (different seeds and shot numbers). This is a candidate first entry in your
contribution log.

### Hints

- 2.4: list which patterns of flips (only 0→1 possible) make the majority wrong for each codeword.
- 2.6: $P_L(7) = \sum_{w=4}^{7}\binom7w p^w(1-p)^{7-w}$; expand or evaluate numerically.
- 2.7: solve $3p^2 = 10^{-9}$ and $35p^4 = 10^{-9}$.
- 2.9: standard error $=\sqrt{P_L(1-P_L)/\text{shots}}$ with the formula value.
- 2.10: the last two bits either agree (then they cancel in the vote) or disagree.

## J. Chapter summary

- Repetition: encode 1 bit as $n$ copies; distance $n$; rate $1/n$.
- Majority vote = most likely codeword (for $p < 1/2$) = syndrome-table decoding with neighbour parity checks.
- $P_L(3) = 3p^2 - 2p^3$; $P_L(5) = 10p^3 - 15p^4 + 6p^5$; general: binomial tail from $(n+1)/2$.
- Small $p$: $P_L \approx \binom{n}{(n+1)/2}p^{(n+1)/2}$, slope $(n+1)/2$ on a log-log plot; the same law
  explains the small-$p$ slopes of the surface code in Phase 9.
- Break-even at $p = 1/2$ for all odd $n$; below it, bigger is better.
- The syndrome depends only on the error, not on the encoded data: the key to quantum codes.

**Readiness checklist.**
- [ ] I can derive $3p^2 - 2p^3$ in two ways.
- [ ] I can prove the code helps exactly when $p < 1/2$.
- [ ] I can write the syndrome table from memory.
- [ ] I can explain what E1.1 tested and its two main caveats.
- [ ] I can explain why "slope $(n+1)/2$" appears on log-log plots.

**Next:** Chapter 3 introduces the arithmetic (GF(2)) that turns parity checks into matrices; Chapter 4
generalises the syndrome table to any linear code.

## K. References

- Repetition codes and majority voting: any coding-theory text (ESTABLISHED), e.g. R. W. Hamming,
  *Coding and Information Theory*, or the opening chapter of D. J. C. MacKay, *Information Theory,
  Inference, and Learning Algorithms* (Cambridge University Press, 2003), which treats exactly the
  repetition code on a binary symmetric channel. Both recalled; edition details UNVERIFIED. MacKay's book
  is, to my knowledge, freely available from the author's website (UNVERIFIED; check).
- Shannon's channel coding theorem: C. E. Shannon (1948), "A Mathematical Theory of Communication", *Bell
  System Technical Journal* (recalled; UNVERIFIED).
- Quantum preview: M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information*
  (Cambridge University Press, 10th anniversary edition 2010), Chapter 10 begins with the classical
  repetition code. Chapter number recalled; UNVERIFIED.
- Repository: `docs/study/phase1.md`, `src/qec/classical.py`, E1.1–E1.3 in `logs/experiment_log.md`.

---

### Verification record for this chapter

| Item | How checked | Result |
|---|---|---|
| (2.1) $3p^2-2p^3$ | Enumeration of 8 patterns at 4 values of $p$; repository formula | PASS |
| (2.2) factorisation | Algebra; numerical check at 499 points | PASS |
| (2.4) $n=5$ polynomial | Enumeration of 32 patterns; repository formula | PASS |
| Example 2.1 E1.1 numbers | Copied from `logs/experiment_log.md` E1.1 table | as logged |
| Example 2.2 shot numbers | 3,355,705 from the CSV; $9.8506\times10^{-6}$ from (2.4) | PASS |
| Parity-check matrix of `repetition_code(3)` | `verify_session1.py` | PASS |
| Figure 2.1 | Generated from `classical.repetition_failure_probability`; inspected visually | slopes 1, 2, 3, 4 visible |
| Example 2.3 code | Run as part of `verification/verify_ch01_ch02_solutions.py` (exercise 2.8) | see that output |
