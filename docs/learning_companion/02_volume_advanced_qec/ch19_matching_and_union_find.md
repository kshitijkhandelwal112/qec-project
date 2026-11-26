# Chapter 19. Decoding II: Minimum-Weight Perfect Matching and Union-Find (Experiments E8.1, E8.2)

*Volume II, Chapter 19. Version 1 (2026-11-26). Status: drafted and checked. Estimated study time: 6–8 hours.
Target levels: L1 (explain what matching and union-find do and why), L3 (run both decoders, and the Stim-to-PyMatching pipeline, yourself);
⭑ sections give the algorithms' inner workings at the level of ideas only.*

*Section numbering.* The syllabus outline numbers this chapter's topics 19.1–19.7; here they are D.1–D.7 in the same order. Qubit numbering,
check names ($A, B, C, D$ for the $Z$-type checks of $d = 3$) and the decoding graph are those of Chapter 18.

---

## A. Learning objectives

After this chapter you should be able to:

1. **Explain** why decoding on the graph is a *pairing* problem, and **prove** that the lightest correction equals a minimum-weight pairing of the
   fired checks with each other or with the boundary.
2. **Derive** the edge weights $\log\frac{1-P}{P}$ from "most likely set of errors", and say when the weighted and unweighted matchers differ.
3. **Explain** the role of the boundary node, and why a single fired check is not an error in the decoder.
4. **Describe** what PyMatching does with a Stim detector error model (`decoders.stim_matching`), separating the essential idea (blossom algorithm,
   ⭑) from implementation details.
5. **Run** the union-find decoder by hand: growth, merging, peeling; and explain why the repository's version is not always minimum weight.
6. **Read** E8.1 and E8.2 critically: what was predicted, what agreed, and what the comparisons do and do not show.
7. **Compare** the decoders on accuracy and cost, using exact failing counts.

## B. Prerequisite check

| Topic | Source | Used in |
|---|---|---|
| Decoder input/output, classes, Theorem 18.1, failing counts $N_w$ | Chapter 18 §D.1, §D.5 | all |
| Decoding graph; syndrome = odd-degree nodes | Chapter 18 §D.4 | D.1, D.3, D.5 |
| Most likely error vs most likely class | Chapter 18 §D.2 | D.2 |
| Detector error models, merging (15.2), `decompose_errors` | Chapter 15 §D.5–D.6 | D.2, D.4 |
| Space-time decoding graphs | Chapter 17 §D.4 | D.4 |
| Graphs: nodes, edges, paths, shortest paths (breadth-first search) | first-year CS; reviewed in D.1 | D.1, D.5 |
| Exact p-values, Wilson intervals, Bonferroni, shared samples | Chapter 1 §D.7; Chapter 10 §D.3–D.4 | D.6 |

Every number below was recomputed by `docs/learning_companion/verification/verify_ch19.py` (repository functions, PyMatching 2.4.0, Stim 1.16.0, SciPy, and
my own matcher); E8.1 and E8.2 were re-derived from `results/phase8_decoders.csv`, `results/phase8_stim_matching.csv` and their JSON files.

## C. Motivation and intuition

Look again at Chapter 18's decoding graph. An $X$ error is a set of edges; the fired checks are the *ends* of the chains those edges form. So the fired checks
always come **in pairs**: the two ends of a chain, or one end and the boundary.

That turns decoding into a pairing puzzle. The decoder sees a handful of lit-up nodes. It must pair them up with each other, or with the boundary, and draw a
path for each pair. The flipped qubits along those paths are the correction. Short paths mean few errors, so the best pairing is the one with the smallest total
length. That is **minimum-weight perfect matching** (MWPM). It is exactly the lightest correction (D.1), it scales to large codes, and it is what Phase 9 runs on
every shot.

Matching takes polynomial time, but the polynomial is not small. **Union-find** is a cruder, faster idea: grow a blob around every lit node until the blobs can
be resolved locally, then clear each blob with a simple tree walk. It is almost linear in the size of the graph, and slightly less accurate. The repository has
both, plus the lookup table as a referee, and Phase 8 (E8.1) measured exactly how much accuracy union-find gives up.

## D. Formal theory

### D.1 Matching: pairing up the detection events

**Definitions.** Let $G$ be the decoding graph (checks + one boundary node $b$; one edge per qubit, Chapter 18 §D.4) and $S$ the set of fired checks
("**defects**"). Write $\operatorname{dist}(u, v)$ for the number of edges on a shortest path between nodes $u$ and $v$. A **pairing** of $S$ is a split of $S$ into
pairs $\{u, v\}$ and singletons $\{u\}$; each singleton is matched to the boundary. Its weight is $\sum_{\text{pairs}}\operatorname{dist}(u,v) +
\sum_{\text{singletons}}\operatorname{dist}(u, b)$. (In graph-theory language: add a copy of the boundary for every defect and ask for a **perfect matching**, every
node matched exactly once, of minimum total weight. Hence the name.)

**Theorem 19.1 (DERIVED; ESTABLISHED in the literature).** The weight of the lightest correction for syndrome $S$ equals the weight of a minimum-weight pairing of $S$.

*Proof.* ($\ge$) Take any correction $c$ with odd nodes exactly $S$ (Chapter 18 §D.4). In the subgraph formed by its edges, every node outside $S\cup\{b\}$ has even
degree. Starting from a defect, follow unused edges of $c$; you can only get stuck at another defect or at $b$. So $c$ contains a path from each defect to a partner
defect or to $b$, the paths can be chosen edge-disjoint, and what remains has only even nodes. Each path is at least as long as the distance between its ends, so
$|c| \ge$ the weight of the pairing these paths define $\ge$ the minimum pairing weight. ($\le$) Take a minimum pairing and a shortest path for each pair; their XOR
is a correction with odd nodes $S$, of weight at most the sum of the path lengths (overlapping edges cancel). $\square$

So a minimum-weight matching decoder *is* a minimum-weight decoder. Once it has the pairing, it flips the qubits along the chosen paths.

*Check (SIMULATED).* My own matcher (breadth-first distances plus a dynamic programme over subsets of defects; about 30 lines, independent of PyMatching) gives the
lookup table's `min_weight` on all 16 syndromes of $d = 3$ and all 4,096 of $d = 5$, for both letters. So does the weight of PyMatching's correction.

**Worked case: defects $A$, $C$, $D$** (the syndrome of $X$ on $\{3, 7\}$). Distances: $A$–$C$ 1 (edge 3), $A$–$D$ 1 (edge 4), $C$–$D$ 2, and each of $A$, $C$, $D$ is
1 from $b$. With three defects, one of them must go to the boundary. The four pairings and their weights:

| Pairing | Weight | Correction |
|---|---|---|
| $A$–$C$, $D$–$b$ | $1 + 1 = 2$ | $\{3, 7\}$ or $\{3, 8\}$ |
| $A$–$D$, $C$–$b$ | $1 + 1 = 2$ | $\{4, 6\}$ |
| $C$–$D$, $A$–$b$ | $2 + 1 = 3$ | e.g. $\{3, 4, 0\}$ |
| all three to $b$ | 3 | e.g. $\{0, 6, 7\}$ |

The lookup stores $\{3, 7\}$; PyMatching returns $\{4, 6\}$ (verified). They differ by the $X$-type check $\{3,4,6,7\}$, so the verdict is the same (Chapter 18 §D.5).

**Why not try all pairings?** With $k$ defects and a boundary, the number of pairings is the involution number $I(k)$ ($I(k) = I(k-1) + (k-1)I(k-2)$): 4 for three
defects, 140,152 for twelve; and a $d = 11$, 11-round shot with all four noise settings at $p = 0.001$ has on average 22.5 detection events among its 1320 detectors
(computed from Stim's error model as in Chapter 17, Example 17.4; my first estimate of 20 was low).
Brute force is hopeless. Edmonds' **blossom algorithm** (1965, §K) finds a minimum-weight perfect matching in polynomial time (D.4 ⭑).

### D.2 Weights $\log\frac{1-P}{P}$: the most likely set of errors

When error mechanisms have different probabilities, "fewest edges" is the wrong goal. If edge $e$ fires independently with probability $P_e$, a set $E$ of edges
happens with probability

$$
\Pr(E) = \prod_{e\in E} P_e \prod_{e\notin E}(1-P_e) = \Big(\prod_{\text{all } e}(1-P_e)\Big)\prod_{e\in E}\frac{P_e}{1-P_e}. \tag{19.1}
$$

The first factor is the same for every $E$. Taking $-\log$, maximising $\Pr(E)$ is the same as **minimising**

$$
\sum_{e\in E} w_e, \qquad w_e = \log\frac{1-P_e}{P_e}. \tag{19.2}
$$

So the matching decoder with these weights finds the **most likely set of errors** consistent with the events (DERIVED). It does not find the most likely *class*
(Chapter 18 §D.2). Likelier edges are cheaper; with all $P_e$ equal and below $\frac12$, (19.2) is a constant times the number of edges, which brings back minimum weight.
An edge with $P_e > \frac12$ would get a negative weight (e.g. $w(0.6) = -0.405$). That is a sign the noise model is unusual; it does not arise in this project.

**`decoders.stim_matching` uses exactly (19.2).** It calls `pymatching.Matching.from_detector_error_model` on Stim's error model, and each mechanism becomes an edge
with weight $\log\frac{1-P}{P}$. (The repository's docstring states this; the companion checks its consequences below: the $q^*$ crossing and Example 15.3.)

**Example: one round, data noise only ($d = 3$).** With depolarizing $p = 0.03$ before a single perfect round, each $Z$-type check sees flips with $q = 2p/3 = 0.02$. Stim
lists 7 mechanisms, not 9: qubits 0 and 1 have the same symptoms (they fire $A$ and flip $\bar Z$), and so do 7 and 8 ($D$ only). Each such pair merges into one edge of
probability $2q(1-q) = 0.0392$ (Chapter 15, (15.2)). So five edges have $q = 0.02$ ($w = \ln 49 = 3.892$) and two have $0.0392$ ($w = 3.199$): the merged edges are
**cheaper** (all verified). The unweighted graph treats them as single edges.

**When weighted and unweighted matching differ.** Two merged edges cost less than one single edge when $2w(2q(1-q)) < w(q)$. That happens for $q > 0.228$, i.e. $p >
0.342$ (DERIVED in the repository's test plan; root recomputed here: $q^* = 0.22816$, $p^* = 0.34223$). Then the weighted matcher may prefer two "merged" errors to
one single error. Check: on all 16 syndromes the weighted matcher has the lookup's verdict for $p = 0.001, 0.1, 0.3, 0.33$ and differs on one syndrome at $p = 0.35$
and $0.36$ (verified). Below that, for all $p$ the project uses, the two decoders are the same *in effect* at code capacity.

**Example 15.3, made systematic.** Chapter 15's repetition-code circuit had detection events $D_0, D_2$, explained either by one measurement error ($q = 0.02$,
weight $\ln(0.98/0.02) = 3.89$) or by two data errors ($p = 0.01$ each, weight $2\ln(0.99/0.01) = 9.19$). PyMatching, built from that circuit's error model, matches
$D_0$ with $D_2$, the single measurement error, and predicts no observable flip (verified).

### D.3 Boundaries

Half of all syndromes have an **odd** number of defects (8 of the 16 for $d = 3$, $X$ errors). Without a boundary they could not be paired at all. The boundary node
represents "a chain that ends at the edge of the patch". A lone defect is matched to it, and the correction is the shortest path from that check to the edge: for
defect $A$ alone, one of qubits 0, 1 (verified). In the space-time graphs of Chapter 17 there are also **time boundaries** for the checks that have no detector in
the first or last slice; Stim's error model encodes them as single-detector mechanisms, which PyMatching turns into boundary edges.

*Two technical remarks.* (1) PyMatching supports boundary edges directly. The textbook construction with one boundary copy per defect, joined to each other at zero
cost, is equivalent (ESTABLISHED; recalled). (2) Because the boundary node merges two physical sides, the decoder does not know by itself which corrections cross
from one side to the other. PyMatching therefore tracks **fault ids** (here: the observable $L$) along edges and returns the predicted flip of $L$ directly (recalled
from PyMatching's documentation; the API has `num_fault_ids`). That is
what `decode_batch` returns for Stim-built matchers.

### D.4 MWPM in practice: PyMatching

**What the repository builds.**
- `decoders.MatchingDecoder(problem)`: PyMatching from the check matrix (`pymatching.Matching(problem.checks)`), all weights equal, returns corrections. Used in Phase 8 at
  code capacity.
- `decoders.stim_matching(circuit)`: PyMatching from `circuit.detector_error_model(decompose_errors=True)`, weighted by (19.2), returns observable predictions via
  `decoders.predict`. Used from Phase 8 (E8.2) on, and in every circuit-level experiment of Phases 9–10. For the $d = 3$, 3-round circuit at $p = 0.001$: 24 detectors,
  286 decomposed error-model entries, 78 edges in PyMatching's graph (printed by the script; noiseless input gives no flip, verified). That entries are split into their
  `^` components and components with the same end points merged into one edge is my reading of why 286 becomes 78, not checked.

**Why `decompose_errors=True`.** Matching needs every mechanism to be an edge, with at most two detectors. Circuit faults and $Y$ errors fire more (Chapter 15 §D.6),
so Stim splits them into graph-like pieces. The decomposition is an approximation: the pieces are then treated as independent. `stim_matching(..., correlated=True)`
asks PyMatching to remember which pieces came from one mechanism (correlated matching, Phase 10; Chapters 24–25).

**⭑ The blossom algorithm, in one paragraph (the essential idea; ESTABLISHED, recalled).** Matching in a *bipartite* graph can be done by repeatedly finding
"augmenting paths": paths that alternate between unmatched and matched edges, so that flipping them adds one more pair. In a general graph, odd cycles break this
search. Edmonds' insight was to shrink such an odd cycle, a "blossom", into a single node, continue the search, and expand it again later. With weights, the
algorithm also maintains dual variables (a linear-programming certificate) that prove optimality when it stops. The running time is polynomial (the classic bound is
$O(n^3)$ in the number of nodes; recalled). PyMatching 2 uses **Sparse Blossom** (Higgott and Gidney, §K): it never builds the complete graph of distances between
defects, but grows regions on the decoding graph itself, much like union-find's clusters, and detects when they collide. Its authors report sub-microsecond decoding per
round for $d = 17$ at 0.1% circuit noise on one core (abstract-level claim, UNVERIFIED by the companion). You do not need the details to use or to judge the decoder;
you need to know that it returns an exactly minimum-weight (most likely) set of edges for the graph it was given.

**What "exact" does not cover.** MWPM is exact *for its graph and weights*. Errors are wrong only where the graph is: decomposition discards correlations; merged
mechanisms are approximations at high $p$; and it finds the most likely error set, not the most likely class. Each of these is a limitation of the model the decoder is
given, not of the algorithm.

### D.5 Union-find: cluster growth, merging, peeling

**The essential idea** (Delfosse and Nickerson, §K). Instead of searching for a globally best pairing, grow a **cluster** around each defect until every cluster can be
fixed on its own. A cluster can be fixed if it contains an *even* number of defects (pair them inside) or touches the boundary (send the odd one out). Then fix each
cluster by **peeling** a spanning tree.

**The repository's version** (`decoders.UnionFindDecoder`, docstring and code; plain Python):
- *Grow.* In each step, every cluster that has an odd number of defects and does not touch the boundary grows by **half an edge** along every edge at every one of its
  nodes. An edge grown from both ends, or twice from one, is **fully grown** and joins the clusters at its ends ("union"; each cluster is a set in a union-find
  data structure, hence the name). Repeat until no odd, boundary-free cluster remains.
- *Peel.* For each cluster take a spanning tree of fully grown edges, rooted at a boundary edge if it has one. Work from the leaves inwards: if a leaf is a defect, flip
  the qubit on its edge, clear the leaf, and toggle its parent. A *peeling lemma* (DERIVED): after this pass, the flipped edges have exactly the defects as odd nodes,
  with any leftover parity absorbed by the boundary root. Verified indirectly: union-find's corrections explain the syndrome exactly on all 16 and 4,096 syndromes,
  both letters.

**Hand trace: $X$ on $\{3, 7\}$, defects $A$, $C$, $D$** (verified result).
1. *Step 1.* Three odd clusters $\{A\}, \{C\}, \{D\}$ each grow half an edge on all their edges. Edge 3 ($A$–$C$) and edge 4 ($A$–$D$) are grown from both ends: fully
   grown. Edges 0, 1, 5, 6, 7, 8 are half grown. Unions: one cluster $\{A, C, D\}$ with **3 defects**, odd, not yet at the boundary.
2. *Step 2.* It grows again: edges 0, 1 (to $b$), 5 (to $B$), 6, 7, 8 (to $b$) become fully grown. The cluster now contains $B$ and the boundary. Stop.
3. *Peel.* The tree is rooted at the first boundary edge in qubit order, edge 0 ($A$–$b$). Leaves first: $D$ is a defect, so flip edge 4 ($D$–$A$), toggling $A$ from defect
   to clear; $C$ is a defect, so flip edge 3 ($C$–$A$), making $A$ a defect again; $A$ is a defect, so flip edge 0 ($A$–$b$) into the boundary.
4. *Result* $\{0, 3, 4\}$, weight 3. Residual $\{3,7\}\oplus\{0,3,4\} = \{0, 4, 7\}$, a weight-3 logical: **failure**, where MWPM (weight 2) succeeds.

What went wrong: the cluster was correct, but the defect sent to the boundary was chosen by the tree's root (edge 0 at $A$), not by the shortest exit ($D$'s edge 7).
The repository's docstring says exactly this: "which defect of an odd cluster is sent to the boundary depends on the tree".

**Counting the cost (verified).** For $X$ errors on $d = 3$, union-find fails on the 18 minimum-weight pairs **plus exactly three more**, $\{3,7\}$, $\{3,8\}$, $\{4,6\}$: the three
weight-2 patterns with syndrome $A, C, D$ (it depends only on the syndrome). So $N_2 = 21$, and the full counts are $(0, 0, 21, 49, 63, 63, 35, 15, 9, 1)$. For $Z$ errors the
same graph shape is visited in a different qubit order, and the failing pairs are exactly the 18 minimum-weight ones (verified). At $d = 5$: $N_3 = 473$ ($X$) and 452 ($Z$), against 292 for
minimum weight. With Pauli errors decoded apart, $d = 3$: $N_2 = 153 = 3\cdot21 + 3\cdot18 + 36$ ($XX, XY, YX$ on the 21 $X$-pairs; $ZZ, ZY, YZ$ on the 18 $Z$-pairs; $YY$ on all 36).
It still corrects **every** error of weight up to $(d-1)/2$ (verified for $d = 3, 5$, both letters; the repository's tests also cover $d = 7$).

**Repository version vs the published algorithm.** Delfosse and Nickerson grow the *smallest* odd cluster first ("weighted growth"), which they show keeps the decoder
accurate, and they report a worst-case running time $O(n\,\alpha(n))$ with $\alpha$ the inverse Ackermann function (abstract-level, §K). The repository's version grows
all odd clusters at once and peels from an arbitrary root, and its speed was never measured against the published one (`docs/study/phase8.md` says so). So E8.1's
union-find numbers describe **this implementation**, not union-find in general. Which of the two differences causes the extra failures above is not established here
(open question B8). The trace suggests the peeling root, not the growth rule, in this case.

### D.6 Experiments E8.1 and E8.2: what the comparison shows

**E8.1 plan** (`scripts/phase8_decoders.py`, fixed before the run; `logs/experiment_log.md`, entry E8.1). Code capacity, NumPy sampler (no Stim). Arm A: $d = 3$, bit flip;
arm B: $d = 3$, depolarizing (adds the full Pauli lookup); arm C: $d = 5$, bit flip. Every decoder of an arm is called on the **same** sampled errors. Predictions are exact:
$P_L = \sum_w N_w\,h^w(1-p)^{n-w}$ with $h = p$ (bit flip) or $p/3$ (one particular Pauli letter, depolarizing), from the failing counts of Chapter 18 and D.5. A point
disagrees if its exact two-sided binomial p-value is below $(0.01/10)/(\text{points in its series})$; PASS also needs MWPM and the lookup to judge every shot alike.

**Result (SIMULATED by the repository; every number below re-derived by me from the raw CSV and JSON, decision L24).** 181,021,936 sampled errors (78,035,564 + 94,301,067
+ 8,685,305 for arms A, B, C), 637,366,875 decoder verdicts. **PASS**:
- all 81 predictions equal the exact rates from failing counts that I recomputed (relative error 0);
- smallest p-value 0.0099, above every series threshold ($1.1\times10^{-4}$ for 9 points, $1.7\times10^{-4}$ for 6); all 81 p-values (SciPy) and Wilson intervals (own formula)
  reproduced;
- MWPM judged **0** shots differently from the lookup, in every row;
- **4 of 81** intervals miss (4.05 expected), all in arm C: union-find at $p = 0.02$, and lookup, MWPM and union-find at $p = 0.1$. Those three share **one** sample, as the
  log's caveat 2 says. No follow-up was triggered.

Selected rows (failures in the same shots; full tables in the log, all 24 rows checked against the CSV):

| Arm, $p$ | Shots | Lookup = MWPM | Union-find | Full lookup | Shots where UF ≠ lookup |
|---|---|---|---|---|---|
| A, 0.001 | 55,772,141 | 1,018 | 1,167 | — | 149 |
| A, 0.01 | 1,000,000 | 1,745 | 1,991 | — | 278 |
| B, 0.01 | 1,000,000 | 1,520 | 1,602 | 1,374 | — |
| C, 0.01 | 3,685,305 | 980 | 1,547 | — | 599 |
| C, 0.1 | 1,000,000 | 123,565 | 149,834 | — | 48,591 |

**What the comparison shows** (exact ratios of the predictions; the samples agree with them):
- *Lookup ≡ MWPM.* Predicted by the tie-break argument of Chapter 18 §D.5 and confirmed on every one of 181 million errors.
- *Union-find vs minimum weight, bit flip:* 1.166× the failures at $d = 3$, $p = 0.001$; **1.558×** at $d = 5$, $p = 0.01$; the gap closes towards $p = 0.3$ (1.014 and 1.009). At
  small $p$ the ratio tends to the ratio of the first nonzero counts: $21/18 = 1.17$ and $473/292 = 1.62$. The gap *grows with $d$*: bigger codes have more ways for union-find's
  arbitrary peeling root to pick a long exit.
- *Letters apart vs full lookup, depolarizing $d = 3$:* 1.091× at $p = 0.001$, 1.016× at $p = 0.3$: the cost of ignoring $Y$ (Chapter 18 §D.5).
- *Break-even points* (exact; below them the encoded qubit beats a bare one): bit flip $d = 3$: lookup 0.0753, union-find 0.0646; $d = 5$: lookup 0.0826, union-find 0.0676;
  depolarizing $d = 3$: full lookup 0.0899, letters apart 0.0828, union-find 0.0777 (all verified with `decoders.break_even`).

**What it does not show.** (1) The predictions come from the same decoders that were run, so agreement checks the sampling and bookkeeping, not the decoders. The decoders
are checked by the hand counts (18, 144) and the exhaustive tests. (2) Code capacity only. With noisy measurements, union-find and MWPM work on different graphs, and
nothing here predicts their gap. (3) Shared samples make the 81 points dependent; the lookup and MWPM series are literally the same numbers. (4) The union-find numbers
describe the repository's simple implementation.

**E8.2: Stim's pipeline in a case with a known answer.** One noiseless-measurement round of Stim's memory circuit with only data depolarizing $p$ is code capacity with
flip probability $q = 2p/3$ per basis. The weighted matcher from Stim's error model has the lookup's logical effect on all 16 syndromes for $p \le 0.3$ (D.2), so the
prediction is $\sum_w N_w q^w(1-q)^{9-w}$ with the lookup's $N$. Result (re-derived): 18 points, 336,170,970 shots; all predictions equal this formula (relative error
below $10^{-12}$); smallest p-value 0.014 (threshold $0.01/18 = 5.6\times10^{-4}$); **1 of 18** intervals misses (Z basis, $p = 0.001$; 0.9 expected; chance of at least one
0.603). PASS. The weighted matcher also has the lookup's effect on all 4,096 syndromes of $d = 5$ at $p = 0.01$ (re-run of the repository's test). What E8.2 shows is that the
pipeline *circuit → error model → PyMatching → prediction* is wired correctly. Its numbers count one kind of logical error per basis, so they are lower than arm B's,
which counts any.

### D.7 Speed and accuracy trade-offs

| Decoder | Accuracy at code capacity (this project) | Cost | Limits |
|---|---|---|---|
| Lookup (one letter) | exactly minimum weight | $O(1)$ per shot after building a $2^{(d^2-1)/2}$-row table | $d \le 5$ |
| Full Pauli lookup | minimum weight with $Y$ counted once; best of all at $d = 3$ depolarizing | $2^{d^2-1}$ rows | $d = 3$ |
| MWPM (equal weights) | exactly minimum weight; equals the lookup in effect | polynomial (blossom) | none in this project |
| MWPM (Stim weights) | most likely error set for its graph; equals the lookup in effect for $p \le 0.34$ | polynomial; Sparse Blossom is fast in practice | graph-like errors only (decomposition) |
| Union-find (repository) | corrects all errors of weight $\le (d-1)/2$; 1.17× (d=3) to 1.56× (d=5) the failures at small $p$ | almost linear in principle (published version) | simple variant; plain Python, slow here |
| Maximum likelihood (none in the repo) | optimal; beats minimum weight slightly at $d = 5$ for $p > 0.026$ (Chapter 18 §D.2) | efficient algorithms exist for the surface code under independent noise (Bravyi et al.; recalled) | — |

The costs are ESTABLISHED in the literature (recalled, §K), not measured by the companion. The repository's union-find is plain Python and decodes each distinct syndrome
once (`decode` caches by syndrome), so its speed says nothing about the algorithm's. Real-time decoding on hardware needs decoders that keep up with one round of
measurements every microsecond or so (a commonly quoted figure, recalled); this is why accuracy alone does not settle the choice.

## E. Worked examples

### Example 19.1 (introductory): a matching by hand

*Question.* $d = 3$, $X$ errors, fired checks $A$ and $D$ only. Find the minimum-weight pairings and the correction.

*Answer.* $\operatorname{dist}(A, D) = 1$ (edge 4); $A$–$b$ + $D$–$b$ costs 2. So pair $A$ with $D$, flip qubit 4. This is the syndrome of $X$ on the centre: everyone
succeeds (Chapter 18, `docs/study/phase8.md` worked example).

### Example 19.2 (introductory): weights change the answer

*Question.* At $p = 0.36$ (code capacity, $d = 3$), why may the weighted matcher prefer two merged edges to one single edge?

*Answer.* $q = 0.24 > 0.228$. A single edge costs $w(0.24) = \ln(0.76/0.24) = 1.15$; a merged edge has $P = 2(0.24)(0.76) = 0.365$ and costs $w(0.365) = 0.554$, so two of them
cost 1.11 < 1.15 (by hand). The most likely explanation is now two (merged) errors rather than one. On one of the 16 syndromes this changes the verdict compared with the
lookup (verified at $p = 0.35$ and $0.36$).

### Example 19.3 (project-related): one E8.1 prediction from counts

*Question.* Recompute the predicted lookup failure rate of arm A at $p = 0.01$ from $N = (0,0,18,56,57,69,28,18,9,1)$.

*Answer.* $P_L = \sum_w N_w\,0.01^w\,0.99^{9-w}$. Leading term $18\times10^{-4}\times0.99^7 = 1.678\times10^{-3}$; with all terms, $1.731\times10^{-3}$. The run saw 1,745 failures in
$10^6$ shots, rate $1.745\times10^{-3}$ (CSV; the prediction there is the same number to full precision, verified).

### Example 19.4 (project-related): union-find against MWPM at $d = 5$

*Question.* Why is union-find's disadvantage larger at $d = 5$ than at $d = 3$?

*Answer.* At small $p$, $P_L \approx N_{t+1}p^{t+1}$ with $t = (d-1)/2$, so the ratio tends to $N^{\text{UF}}_{t+1}/N^{\text{MW}}_{t+1}$: $21/18 = 1.17$ for $d = 3$, $473/292 = 1.62$ for
$d = 5$. Exact ratios at the sampled points: 1.166 ($p = 0.001$) and 1.558 ($p = 0.01$). In a larger patch, an odd cluster that grows to the boundary has more possible
exits, and the arbitrary tree root more often picks a long one.

## F. Visual summary

```
  MATCHING          fired checks come in pairs (chain ends) or pair with the boundary
                    lightest correction  =  minimum-weight pairing of the defects (Theorem 19.1)
                    weights w = log((1−P)/P):  most likely SET of errors (19.1)–(19.2); not the most likely class
                    PyMatching: blossom (⭑ shrink odd cycles) / Sparse Blossom; boundary edges; observable via fault ids
  UNION-FIND        grow odd, boundary-free clusters by ½ edge → merge on full edges → stop when all clusters even or at b
                    peel a tree from the leaves: defect leaf → flip its edge, pass parity to the parent
                    repository: all clusters grow at once, root = first boundary edge → not always lightest
  d = 3 example     defects A, C, D:  MWPM {4,6} (weight 2) ✓   union-find {0,3,4} (weight 3) ✗
  E8.1              lookup ≡ MWPM on 181,021,936 errors;  UF/MW = 1.166 (d=3, p=0.001), 1.558 (d=5, p=0.01)
                    letters apart / full lookup = 1.091;  4/81 interval misses; PASS
  E8.2              Stim → DEM → PyMatching: 18 points, 336 M shots, PASS (pipeline wired correctly)
```

## G. Connection to the repository

| Concept | Where | Notes |
|---|---|---|
| Equal-weight matching | `decoders.MatchingDecoder` (`pymatching.Matching(problem.checks)`) in `src/qec/decoders.py` | needs every qubit in 1–2 checks (`_require_graph`) |
| Weighted matching from Stim | `decoders.stim_matching`, `decoders.predict`, `decoders.count_stim_failures` | (19.2); `correlated=True` for Phase 10 |
| Union-find | `decoders.UnionFindDecoder` (`_decode_one`: grow, then peel) | simplified; plain Python |
| Exact counts and rates | `decoders.failing_counts`, `decoders.pauli_failing_counts`, `decoders.rate_from_counts`, `decoders.break_even` | Chapter 18 |
| Experiments | `scripts/phase8_decoders.py` (E8.1), `scripts/phase8_stim_matching.py` (E8.2); `results/phase8_decoders.csv`, `results/phase8_stim_matching.csv` and JSON; `figures/phase8_decoders.png`, `figures/phase8_stim_matching.png` | D.6 |
| Tests | `tests/test_decoders.py`: `test_mwpm_equals_the_lookup_on_every_syndrome`, `test_union_find_by_hand`, `test_union_find_is_not_always_lightest_an_example`, `test_union_find_counts_are_pinned`, `test_every_error_of_weight_up_to_half_the_distance_is_corrected`, `test_stims_error_list_for_code_capacity_noise`, `test_matching_built_from_stim_differs_from_the_lookup_at_very_strong_noise`, `test_break_even_points_are_pinned` | |
| Study note | `docs/study/phase8.md` | |

**Annotated excerpt** (`UnionFindDecoder._decode_one`, the growth loop):

```python
while True:
    growing = [cluster for cluster in members if odd[cluster] and not at_boundary[cluster]]
    if not growing:
        break                                         # every cluster is even or touches the boundary
    for cluster in growing:
        for node in members[cluster]:
            for edge in self._edges_at[node]:
                growth[edge] = min(2, growth[edge] + 1)      # half an edge per step; 2 = fully grown
    for edge, (a, b) in enumerate(self._ends):
        first, second = find(a), find(b)
        if growth[edge] == 2 and first != second:     # a fully grown edge joins two clusters ("union")
            root[second] = first
            ...                                       # merge member lists, parities, boundary flags
```

Algorithmic purpose: build clusters that can each be cleared locally. Scientific purpose: a second, structurally different decoder to compare with matching on exactly
the same errors (E8.1). Note that an edge can be grown twice *from the same side* in two steps: that is how a cluster reaches a node no other cluster grows towards.

## H. Common misconceptions

1. **"Matching pairs up errors."** It pairs up *defects* (fired checks); the correction is the paths between them (D.1).
2. **"MWPM finds the most likely class."** With weights (19.2) it finds the most likely *set of errors* for its graph (D.2).
3. **"Weighted matching is always better than unweighted."** At code capacity they are the same in effect for all $p \le 0.34$ (D.2); weights matter when probabilities differ
   (circuit noise).
4. **"A single defect means a measurement error."** At code capacity it means a chain ending at the boundary (D.3).
5. **"PyMatching is approximate."** It is exact for its graph; the approximations are in the graph (decomposition, merging) (D.4).
6. **"Union-find is an approximation to MWPM that fails on a fixed fraction of errors."** It corrects every error up to weight $(d-1)/2$; its losses are at weight $(d+1)/2$
   and above, and depend on the implementation (D.5).
7. **"E8.1 proves the decoders correct."** Its predictions come from the decoders themselves; correctness rests on the hand counts and the exhaustive tests (D.6).
8. **"E8.1's union-find gap will hold under circuit noise."** Nothing in E8.1 says so (D.6).

## I. Exercises

Solutions: [solutions/ch19_solutions.md](solutions/ch19_solutions.md). Hints are at the end of this section.

### Beginner (conceptual)

**19.1** Why do fired checks come in pairs? What breaks the pairing, and how does the boundary repair it?

**19.2** Explain in two sentences why weights $\log\frac{1-P}{P}$ turn "most likely" into "lightest".

**19.3** What is the difference between the repository's union-find and the published algorithm, and why does it matter for reading E8.1?

### Mathematical and computational

**19.4** Prove the $(\le)$ half of Theorem 19.1 carefully, including what happens when two shortest paths overlap.

**19.5** Show that the involution numbers satisfy $I(k) = I(k-1) + (k-1)I(k-2)$, and compute $I(4)$, $I(6)$, $I(12)$.

**19.6** For $d = 3$, $X$ errors, list all pairings of the defects $A, B, C, D$ (all four fired) and their weights. Which corrections are lightest?

**19.7** Find $q^*$ from $2\log\frac{1-2q(1-q)}{2q(1-q)} = \log\frac{1-q}{q}$ by bisection, and convert it to $p$.

**19.8** Run union-find by hand on defects $C$ alone and on $B, D$. Compare with MWPM.

**19.9** Derive the 153 of union-find's Pauli $N_2$ from the one-letter pair sets.

### Project-related

**19.10** Using `results/phase8_decoders.csv`, recompute the union-find/lookup ratio at arm C, $p = 0.01$ from the *sampled* counts, with a rough uncertainty. (The rows share
shots, so think about which uncertainty is meaningful; Chapter 24 returns to paired comparisons.)

**19.11** Build `decoders.stim_matching(surface.memory_circuit(3, 3, "z", p=0.001))` and decode 20,000 shots with seed 1919. Reproduce the failure count printed by the
chapter's script, then change the seed and see how it moves.

### Substantial independent exercise

**19.12** *Which part of union-find costs accuracy?* Modify a *copy* of `UnionFindDecoder` (in your own folder, not in `src/`) in two ways: (i) peel each odd cluster from the
boundary edge nearest (fewest edges) to one of its defects instead of the first boundary edge in qubit order; (ii) grow only the smallest odd cluster in each step.
*Acceptance criteria*, fixed before running: (a) both variants return valid corrections on all 16 / 4,096 syndromes; (b) you report $N_2$ ($d = 3$) and $N_3$ ($d = 5$) for each
variant, for both letters, computed with `decoders.failing_counts`; (c) you state which change moves the counts towards the minimum-weight values (18, 292); (d) you propose,
but do not apply, a change to the repository's decoder, with the test that would have to be written first.

### Hints

- 19.1: chain ends; odd numbers.
- 19.2: take $-\log$ of (19.1).
- 19.3: the growth order and the peeling root.
- 19.4: XOR of edge sets; what does an overlap do to weight and to odd nodes?
- 19.5: the last element is either a singleton or paired with one of the $k-1$ others.
- 19.6: there are $I(4) = 10$ pairings.
- 19.7: the function changes sign once in $(0.1, 0.45)$.
- 19.8: a lone defect grows until it reaches $b$; $B$ and $D$ are joined by edge 5.
- 19.9: Chapter 18 §D.5's argument with 21 instead of 18 for $X$.
- 19.10: the same shots: count only the shots where the two decoders differ.
- 19.11: `decoders.count_stim_failures` with `batch_size=20000`.
- 19.12: begin with variant (i), guided by the hand trace of D.5.

## J. Chapter summary

**Main concepts.**
- On the decoding graph, defects are chain ends; the lightest correction is a minimum-weight pairing of defects with each other or the boundary (Theorem 19.1).
- Weights $\log\frac{1-P}{P}$ make matching find the most likely set of errors; with equal probabilities they reduce to minimum weight.
- PyMatching (Sparse Blossom) computes exact matchings fast; the approximations sit in the graph Stim gives it.
- Union-find grows clusters until each can be cleared locally, then peels trees; the repository's simple version corrects all errors up to $(d-1)/2$ but loses some at $(d+1)/2$.
- E8.1: lookup ≡ MWPM on 181 million errors; union-find 1.17× to 1.56× the failures; separate decoding 1.09× the full lookup. E8.2: the Stim pipeline is wired correctly.

**Important formulas.** Theorem 19.1 · (19.1)–(19.2) weights · $q^* = 0.228$ · involution numbers $I(k)$.

**Key conclusions.** The project's circuit-level decoder (Phase 9) is weighted MWPM on Stim's graph. At code capacity it is provably the minimum-weight decoder and the
experiments confirm it; how well it does under circuit noise is a separate, empirical question (Chapters 21–23).

**Connections.** Chapter 20 explains the noise models that define the graphs; Chapter 21 the exact bounds of E9.1 for the matcher with noisy checks; Chapters 22–23
thresholds; Chapters 24–25 correlated matching.

**Readiness checklist.**
- [ ] I can find a minimum-weight pairing by hand and turn it into a correction.
- [ ] I can derive the weights and say when they matter.
- [ ] I can run union-find by hand on the $A, C, D$ example and explain its failure.
- [ ] I can recompute an E8.1 prediction from failing counts and read the comparison critically.
- [ ] I can compare the decoders on accuracy and cost, with the right caveats.

**Next:** Volume III, starting with Chapter 20 (noise models), when you are ready.

## K. References

- J. Edmonds, "Paths, trees, and flowers", *Canadian Journal of Mathematics* **17**, 449–467 (1965), doi:10.4153/CJM-1965-045-4 (citation verified in session 6).
  The blossom algorithm; the content summary in D.4 is recalled, UNVERIFIED.
- O. Higgott, "PyMatching: A Python package for decoding quantum codes with minimum-weight perfect matching", arXiv:2105.13082 (2021) (verified in session 4).
- O. Higgott, C. Gidney, "Sparse Blossom: correcting a million errors per core second with minimum-weight matching", *Quantum* **9**, 1600 (2025),
  doi:10.22331/q-2025-01-20-1600, arXiv:2303.15933 (journal version verified in session 6). The algorithm in PyMatching 2; the speed figure in D.4 is abstract-level.
- N. Delfosse, N. H. Nickerson, "Almost-linear time decoding algorithm for topological codes", *Quantum* **5**, 595 (2021), doi:10.22331/q-2021-12-02-595,
  arXiv:1709.06218 (verified in session 6). Union-find decoding; the complexity and the weighted-growth rule as stated in D.5 are from the abstract and recalled.
- E. Dennis, A. Kitaev, A. Landahl, J. Preskill, *J. Math. Phys.* **43**, 4452 (2002) (verified in session 5): matching as the surface-code decoder (recalled).
- S. Bravyi, M. Suchara, A. Vargo, *Phys. Rev. A* **90**, 032326 (2014) (verified in session 6): maximum-likelihood decoding (recalled).
- PyMatching 2.4.0 and Stim 1.16.0, run in the project environment.
- Repository: `src/qec/decoders.py`, `tests/test_decoders.py`, `scripts/phase8_decoders.py`, `scripts/phase8_stim_matching.py`, `logs/experiment_log.md`, `docs/study/phase8.md`.

---

### Verification record

All checks in `docs/learning_companion/verification/verify_ch19.py` (52 checks, all PASS on 2026-11-26; deterministic, a few seconds; output saved next to the script).
The script was written before the text. Hand predictions that held: Theorem 19.1 on all syndromes ($d = 3, 5$, both letters; own matcher and PyMatching); the four
pairings of $A, C, D$; the involution numbers; MWPM ≡ lookup in effect; Stim's 7 mechanisms and their weights; $q^* = 0.228$; equality up to $p = 0.33$ and difference
at 0.35–0.36; the Example 15.3 matching; boundary matching of a lone defect; the union-find trace result $\{0,3,4\}$; the three extra failing pairs; all union-find
counts; correction of all errors up to $(d-1)/2$; every E8.1 and E8.2 number re-derived from `results/`, including the log's three tables and the location of the four
misses; the ratios and break-even points. Faults in my own script: unpacking `stats.paired_ratio_interval` as two values (it returns three); and I first called `decoders.break_even` with its default upper end 0.5. For one-letter bit-flip
rates that is refused, because every decoder has rate exactly $\frac12$ at $p = \frac12$ (Theorem 18.1); the repository's test passes `high=0.4`, and so does the script
now. Wrong at first: my estimate of 20 detection events per $d = 11$ shot (D.1; the error model gives 22.5). Not checked by script: the hand derivation of the union-find trace's intermediate growth states (only the final result is
checked).

| Item | How checked | Result |
|---|---|---|
| D.1 Theorem 19.1 (own matcher, PyMatching, 8,224 syndromes); pairings; involution numbers; MWPM ≡ lookup; events per $d = 11$ shot | own code, PyMatching, Stim | PASS |
| Examples 19.2, 19.3; Exercises 19.5–19.10 (pairings, union-find by hand, 153, the paired interval) | arithmetic, enumeration, `stats` | PASS |
| D.2 Stim's 7 mechanisms, weights, $q^*$, weighted vs unweighted at six $p$, Example 15.3, negative weight | Stim, PyMatching | PASS |
| D.3 lone defect to the boundary; odd syndromes | PyMatching | PASS |
| D.4 circuit-level graph (24 detectors), noiseless input, `count_stim_failures` reproducibility | Stim, PyMatching | PASS |
| D.5 trace result, extra pairs, counts ($d = 3, 5$, both letters), weight $\le (d-1)/2$, peeling validity, Pauli 153 | `UnionFindDecoder` | PASS |
| D.6 E8.1: 81 predictions, totals, MWPM differences, misses, p-values, Wilson, log tables, ratios, break-even, JSON; E8.2: predictions, totals, misses, spot counts; $d = 5$ weighted matcher | CSV, JSON, SciPy, Stim | PASS |
| Theorem 19.1, (19.1)–(19.2), the peeling lemma, the hand trace, Example 19.2 | by hand | DERIVED |
