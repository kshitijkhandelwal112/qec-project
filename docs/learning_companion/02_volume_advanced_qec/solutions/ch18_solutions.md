# Solutions to Chapter 18 exercises

*Back to [the chapter](../ch18_decoding_problem.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch18.py` unless marked "by hand". Try each exercise before reading its solution.*

**18.1** The 512 $X$-error patterns of $d = 3$ share 16 syndromes, 32 patterns each, and the 32 split 16/16 into two classes that differ by a logical operator. A
decoder sees only the syndrome, so it can serve only one class per syndrome: the other 16 patterns fail, whatever it does. In all, $16\times16 = 256$ of 512. This
counts patterns, not probabilities. At small $p$ almost all the probability sits on the light patterns, and a good decoder (minimum weight) puts every failure
on patterns of weight $\ge 2$. So $P_L \approx 18p^2 \ll p$.

**18.2** $P(e) = p^w(1-p)^{n-w} = (1-p)^n x^w$ with $x = p/(1-p)$. For $p < \frac12$, $x < 1$, so $x^w$ falls as $w$ grows: lighter is likelier. For $p > \frac12$, $x > 1$ and the
heaviest pattern is likeliest. Then flipping every bit first turns the problem back into one with $p' = 1-p < \frac12$; in practice nobody encodes at such noise.

**18.3** The most likely error is the single most probable pattern; the most likely class adds up the probabilities of all patterns in a class. They disagree when one
class has a single light member and the other many slightly heavier ones. Toy example: class 1 = {one pattern of weight 2}, class 2 = {10 patterns of weight 3}. At
$x = 0.2$, class 1 $\propto x^2 = 0.04$ and class 2 $\propto 10x^3 = 0.08$: class 2 is twice as likely, though its members are heavier. The $d = 5$ syndrome of D.2 is a real
instance (1 vs 40).

**18.4** $n = 25$, $m = 12$: $2^{25} = 33{,}554{,}432$ patterns, $2^{12} = 4096$ syndromes, $2^{13} = 8192$ patterns per syndrome, 4096 in each class, so every decoder
fails on $4096 \times 4096 = 2^{24} = 16{,}777{,}216$ patterns (verified).

**18.5** Let $\mathbf 1$ be the all-ones pattern. Every $Z$-type check has even weight, so $H\mathbf 1 = 0$; and $\mathbf 1$ has odd weight $d^2$, so it is not an $X$-type stabilizer
(all of those have even weight): it is a logical. Hence $e$ and $\bar e = e\oplus\mathbf 1$ have the same syndrome, so the decoder gives them the same correction $c$, but
residuals differing by a logical: exactly one of them fails. The map $e\mapsto\bar e$ is a bijection from weight $w$ to weight $n-w$, so $N_w + N_{n-w} = \binom nw$ (by
hand). Union-find: $0+1 = 1$, $0+9 = 9$, $21+15 = 36$, $49+35 = 84$, $63+63 = 126$; all equal $\binom9w$ (verified for the lookup at $d = 3$ and 5 in the script; the
union-find numbers by hand).

**18.6** $2^{24} = 16{,}777{,}216$ rows. Packed into 7 bytes per row: $117{,}440{,}512$ bytes $\approx 117$ MB, against 822 MB unpacked (verified). Feasible in memory, but
building it means enumerating patterns up to a weight where all $2^{24}$ syndromes are reached. At $d = 9$ ($2^{40}$ rows of 81 bits = 11 bytes) even the packed table is about 12 TB (verified).

**18.7** $X$-type checks $a = \{0,1\}$, $b = \{1,2,4,5\}$, $c = \{3,4,6,7\}$, $e = \{7,8\}$. Edges: 0: $a$–$b_{\partial}$; 1: $a$–$b$; 2: $b$–$b_\partial$; 3: $c$–$b_\partial$; 4: $b$–$c$;
5: $b$–$b_\partial$; 6: $c$–$b_\partial$; 7: $c$–$e$; 8: $e$–$b_\partial$ ($b_\partial$ = the boundary node). Boundary edges: qubits 0, 2, 3, 5, 6, 8, the left and right columns
(verified). $Z$ errors run from left to right to make a logical ($\bar Z$ class); the boundary node merges the left and right sides.

**18.8** Divide $x^5 + 122x^7 = 40x^6 + 265x^8$ by $x^5$: $1 + 122x^2 = 40x + 265x^3$. Its smallest positive root is $x = 0.0271$, so $p = x/(1+x) = 0.0264$, which already
equals the exact crossing to four decimals (verified; my own first guess, 0.0263, was off by one in the last digit). The leading-order estimate $p = 1/41 = 0.0244$
is noticeably lower: the second term of class 1 ($122x^7$) matters, the second term of class 2 hardly does.

**18.9** Two qubits with the single check $Z_0Z_1$. It stores one logical qubit with $\bar X = X_0X_1$ (weight 2: even!) and $\bar Z = Z_0$. $X_0$ and $X_1$ both have syndrome 1
and weight 1, so both are lightest corrections, and they differ by $X_0X_1 = \bar X$. Which one a minimum-weight decoder picks decides success, so its tie-break matters.
The D.5 argument fails because it needs every logical to have *odd* weight, which comes from odd $d$ and even-weight checks. For even-$d$ codes, ties between classes
appear (by hand).

**18.10** `np.bincount(LookupDecoder(surface_problems(5)[0]).min_weight)` gives `[1, 21, 186, 796, 1560, 1196, 336]` (sum 4096), and `ambiguous.any()` is `False`
(verified). The 21: 25 single errors, but in the top row qubits 0, 1 and 2, 3 share one $Z$-type check each, and so do two pairs in the bottom row: $25 - 4 = 21$
distinct syndromes.

**18.11** One way:

```
cw = decoders.class_weights(problem)                         # cw[s, b, w]
x  = [p**w * (1 - p)**(problem.n - w) for w in range(problem.n + 1)]
P  = cw @ x                                                 # P[s, b] = probability of class b with syndrome s
ml_failure = 1 - P.max(axis=1).sum()
```

For $d = 3$ at $p = 0.1$ it gives the same value as the lookup, $1.196946\times10^{-1}$ (computed in the chapter's script on a grid of $p$).

**18.12** No model solution (decision L12); the acceptance criteria are in the question. What you should find if your code is right: equality with
`rate_from_counts` (a); the first difference at $p = 0.0264$ (b); a rate ratio MW/ML that grows from 1 below $p = 0.026$ to 1.0042 at $p = 0.1$ and 1.0119 at
$p = 0.2$ (verified from the chapter's values; compute the maximum yourself) (c). For (d): this is code capacity with independent bit flips. It says nothing directly about
circuit noise, where Phase 9's decoder is weighted matching on a different graph, but it shows the size of what degeneracy-aware decoding can gain in the simplest
setting.
