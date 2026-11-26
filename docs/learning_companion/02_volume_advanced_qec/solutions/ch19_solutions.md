# Solutions to Chapter 19 exercises

*Back to [the chapter](../ch19_matching_and_union_find.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch19.py` unless marked "by hand". Try each exercise before reading its solution.*

**19.1** An error is a set of edges; a check fires iff an odd number of error edges touch it. Along a chain, inner nodes are touched twice and stay silent, so each chain
lights up its two end nodes: defects come in pairs. A chain that ends at the edge of the patch has only one end on a check, so the number of defects can be odd. The
boundary node is that missing end: a defect can be paired with it, and every syndrome then has a pairing.

**19.2** By (19.1), $\Pr(E)$ is a constant times $\prod_{e\in E} P_e/(1-P_e)$. Taking $-\log$ turns the product into the sum $\sum_{e\in E}\log\frac{1-P_e}{P_e}$, so the most likely set
of edges is the one of smallest total weight: exactly what a minimum-weight matcher finds.

**19.3** The published algorithm grows the smallest odd cluster first ("weighted growth") and is designed so that its results stay close to matching. The repository grows
all odd clusters at once and peels each cluster from the first boundary edge in qubit order. E8.1's union-find results therefore describe the repository's
implementation, not the algorithm in general (decision D8.4 of the build; `docs/study/phase8.md`).

**19.4** Take a minimum-weight pairing and, for each pair (or defect–boundary pair), one shortest path $\pi_i$. Let $c = \pi_1 \oplus \pi_2 \oplus\cdots$ (XOR of edge sets). The odd
nodes of a path are its two ends, and the odd nodes of an XOR are the XOR of the odd-node sets. Each defect is an end of exactly one path; the boundary's parity does not
matter. So the odd check nodes of $c$ are exactly $S$, and $c$ is a valid correction. If two paths share an edge, it appears twice and cancels, so $|c| \le \sum_i |\pi_i|$ =
the pairing weight. Hence lightest correction $\le$ minimum pairing; with the other half, equality (by hand).

**19.5** Consider the last of $k$ items: either it is a singleton (matched to the boundary), leaving $I(k-1)$ pairings of the rest, or it is paired with one of the $k-1$ others,
leaving $I(k-2)$ pairings of the remaining $k-2$. So $I(k) = I(k-1) + (k-1)I(k-2)$, with $I(0) = I(1) = 1$. Values: 1, 1, 2, 4, 10, 26, 76, …; $I(4) = 10$, $I(6) = 76$,
$I(12) = 140{,}152$ (verified).

**19.6** Distances in the $X$-error graph of $d = 3$: $A$–$C$ 1, $A$–$D$ 1, $B$–$D$ 1, $A$–$B$ 2, $C$–$D$ 2, $B$–$C$ 2 (via the boundary), and 1 from each check to $b$. The 10 pairings have
weights 2, 3, 3, 3, 3, 4, 4, 4, 4, 4. The unique minimum is $A$–$C$ + $B$–$D$, weight 2, via edges 3 and 5: correction $\{3, 5\}$, which is also what the lookup stores (verified).
$B$–$C$ "via the boundary" has length 2, the same as matching $B$ and $C$ to the boundary separately; a pairing never needs to route through $b$.

**19.7** The function $g(q) = 2\log\frac{1-2q(1-q)}{2q(1-q)} - \log\frac{1-q}{q}$ is positive at $q = 0.1$ and negative at $0.45$; bisection gives $q^* = 0.22816$, so $p^* = 1.5\,q^* =
0.34223$ (verified). The project's largest code-capacity $p$ is 0.3, below it.

**19.8** *$C$ alone.* Step 1: $C$ grows edges 3 ($C$–$A$) and 6 ($C$–$b$) by half. Step 2: both become fully grown; the cluster absorbs $A$ and the boundary; stop. Peeling starts from the
boundary node of edge 6, the first *fully grown* boundary edge (edges 0 and 1 at $A$ were never grown). The leaf $A$ is not a defect; $C$ is, so edge 6 is flipped: correction $\{6\}$,
the lookup's answer. *$B$ and $D$.* Step 1: $B$ grows edges 2, 5; $D$ grows edges 4, 5, 7, 8. Edge 5 is grown from both sides: the clusters merge into $\{B, D\}$ with two defects,
even: stop. Peeling: no boundary edge is fully grown; the tree is $B$–$D$ via edge 5; $D$ is a defect, so edge 5 is flipped: $\{5\}$, again the lookup's answer (verified). Union-find
goes wrong only when an odd cluster must choose an exit (the $A, C, D$ trace).

**19.9** Separate decoding fails on a weight-2 Pauli error iff its $X$ part is a failing $X$ pair or its $Z$ part is a failing $Z$ pair. With union-find: $X$-failing pairs 21, $Z$-failing pairs
18. Letter combinations: $XX, XY, YX$ fail on the 21 $X$ pairs ($3\times21 = 63$); $ZZ, ZY, YZ$ fail on the 18 $Z$ pairs ($3\times18 = 54$); $YY$ fails on a pair if it is in *either* set.
The two sets overlap in exactly the 3 extra pairs $\{3,7\}, \{3,8\}, \{4,6\}$ and together cover all 36, so $YY$ adds 36. Total $63 + 54 + 36 = 153$ (verified).

**19.10** Arm C, $p = 0.01$, one shared sample of 3,685,305 shots: lookup 980 failures, union-find 1,547, and the two disagree on 599 shots. So union-find alone fails on $u$ shots, the
lookup alone on $\ell$, both on $b$, with $b + u = 1547$, $b + \ell = 980$, $u + \ell = 599$: $u = 583$, $\ell = 16$, $b = 964$ (by hand from the CSV). Sampled ratio $1547/980 = 1.579$.
Because the shots are shared, the meaningful uncertainty comes only from the shots where the decoders differ. `stats.paired_ratio_interval(964, 583, 16)` gives a 95% interval of
$[1.518, 1.641]$, which contains the exact ratio 1.558 (verified). Treating the two counts as independent would overstate the uncertainty (Chapter 24 explains the paired method).

**19.11** With `decoders.count_stim_failures(surface.memory_circuit(3, 3, "z", p=0.001), 20000, seed=1919, batch_size=20000)` you get 10 failures (printed by the script; an
illustration, not a result). Other seeds give other small counts; at about $5\times10^{-4}$ per shot, 20,000 shots give roughly 10 ± 3 failures, so differences of a few are noise.

**19.12** No model solution (decision L12); the acceptance criteria are in the question. Guidance: make variant (i) first. The hand trace of Chapter 19 §D.5 suggests that peeling from the
boundary edge nearest to a defect would have sent $D$ out through edge 7 and given $\{3, 7\}$, a success. Check it on that syndrome before computing counts. Whatever you find, record it as
a proposal with the test that would come first (decision L25); do not edit `src/qec/decoders.py`.
