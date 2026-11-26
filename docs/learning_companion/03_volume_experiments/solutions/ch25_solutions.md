# Solutions to Chapter 25 exercises

*Back to [the chapter](../ch25_phase10_critical.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch25.py` unless marked "by hand". Try each exercise before reading its solution.*

**25.1** Changing a hypothesis after learning something that makes it likely to fail would let the author keep only the hypotheses that the data will support. The rules would then decide nothing.
By leaving H3 as written and *recording* the changed expectation in a dated amendment, the plan kept its rules binding. The prediction "H3 will fail at $d = 3$" became a second, checkable
statement, made before any sampled run. That the exception then appeared exactly where predicted makes it more credible.

**25.2** Together they allow: *for data-qubit noise (DEP), the gain of correlated matching is caused by the $X$/$Z$ link*. Plain matching sees no difference when the link is removed (H0), correlated
matching gains nothing without it (H1), and gains with it (H2). They do not allow:
- the same statement for circuit-level noise (no twin exists there, R12);
- a proof that the two decoders are identical under TWIN (H1 is a sample of 90 million shots);
- any statement about how much of the CIRCUIT gain comes from the link.

**25.3** For example: "In simulations of the rotated surface code under one circuit-level noise model ($p = 0.003$, rounds $= d$), PyMatching 2.4.0's correlated matching failed 4.1 ($Z$ basis) to 4.9
($X$ basis) times less often than plain matching at distance 11, on the same shots (95% intervals 3.75–4.47 and 4.51–5.30). At distance 3 and small $p$ it failed more often."

**25.4** For the eight $d = 3$ rows (limit $0.01/34 = 2.9\times10^{-4}$):
- $Z$: 0.001, 0.002, 0.003 contradicted (McNemar $p$ $3\times10^{-202}$, $8\times10^{-39}$, $7\times10^{-18}$; correlated fails more); 0.004 supported ($6.5\times10^{-6}$; correlated fewer).
- $X$: 0.001 contradicted; 0.002 undecided ($p = 0.02$); 0.003 and 0.004 supported.

Total: 4 contradicted, 1 undecided, 3 supported (verified).

**25.5** Mid-values $X$: 0.4267 at 0.0002 and 0.6877 at 0.0005. The fit gives $\alpha = 2.97\times10^{-4}$, $\beta = 0.861$, so $R(0.001) = 1/(0.297 + 0.861) = 0.864$, inside the exact range 0.8404–0.8934
(verified). The two-term model works in both bases at $p = 0.001$.

**25.6** ⭑ $c = (4.092/1.358)^{1/3} = 1.444$ per step of 2 in $d$; "prediction" for $d = 13$: $4.09\times1.444 = 5.91$ (verified arithmetic). It is not a result for three reasons:
- the model $R \propto c^{d/2}$ has no derivation;
- it was fitted to two points chosen after seeing the data;
- the growth may change at larger $d$ (the steps already vary between 1.39 and 1.51).

Reported, it would need its own plan and data at $d = 13$.

**25.7** $\Pr(\ge 2) = 0.51$ and $\Pr(\ge 5) = 0.026$ (verified; my first hand value for the second, 0.093, was wrong). E10.5's 2 small $p$-values are entirely ordinary. Five would have been suspicious
but would not reach the 1% follow-up limit.

**25.8** The output shows the plan (01:04:17), amendment 1 (01:11:59), the first commit of `tests/test_correlated.py` (01:21:23), and amendment 2 later. It proves:
- that the plan and amendment 1 were committed before the tests and code;
- that amendment 1 was committed before E10.1's results.

It does not prove when the tests were written. Amendment 1 already reports their results, so they existed before they were committed. Commit timestamps come from the author's machine, so there is no
outside timestamp either.

**25.9** Failed redraws (of 2,000) and rough grid crossings of the correlated decoder, per shot:

| Pair | $Z$: failed redraws | rough crossing | $X$: failed redraws | rough crossing |
|---|---|---|---|---|
| (3,5) | 2000 | 0.0076 | 2000 | 0.0077 |
| (5,7) | 2000 | 0.0086 | 1998 | 0.0083 |
| (7,9) | 963 | 0.0088 | 0 | 0.0084 (estimated: 0.00840) |

The closest miss is $Z$ (7,9): 963 of 2,000 failed (48%, far above the 5% allowed), and its value sits on the window's end (verified).

**25.10** With $d = 7$ as baseline, for the 6 (basis, $p$) combinations that have a larger $d$ ($p = 0.002$–0.004): the interval of $R$ at the largest $d$ lies above that at $d = 7$ in all 6 (verified).
The growth is not an artefact of the $d = 3$ exception.

**25.11** No model solution (decision L12); the acceptance criteria are in the question. Guidance:
- Copy the structure of `scripts/phase9_pilot.py`'s rule, but run the pilot with the correlated decoder.
- Budget with the pilot costs of E10.2 (correlated decoding 2.2–3.3 times plain).
- Write the headline rule before the pilot, and state explicitly that "raises the threshold" will not be claimed unless the crossings stop drifting.
