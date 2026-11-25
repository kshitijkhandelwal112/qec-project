# Solutions to Chapter 17 exercises

*Back to [the chapter](../ch17_detection_events.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch17.py` unless marked "by hand". Try each exercise before reading its solution.*

**17.1** If the data are fine but the result of $Z(0,4)$ is flipped, the one-round syndrome is $\{Z(0,4)\}$. The lightest error with that syndrome is $X_{(1,5)}$, so a decoder
that trusts the round applies $X_{(1,5)}$ and creates a real error. With a second round, $Z(0,4)$ most likely reads $+1$ again. A change that reverts at once is what a
measurement error looks like (a pair in time); a data error would have kept $Z(0,4)$ at $-1$ in the second round. The decoder now compares the probability of "one measurement
error" with that of "a data error and then a second one that undid it" and chooses the former.

**17.2** The history lists every check's result in every round; the detection events list where and when a check *changed* (plus the comparisons with the known start
and with the final readout). From events to history: running XOR, $s_t = D_0 \oplus\dots\oplus D_t$ for the basis-type checks; for the other type only $s_t\oplus s_0$ is
recovered, because the first result is a random sign. That missing bit is a fair coin unrelated to the noise, so no information about errors is lost.

**17.3** In a $Z$-basis memory an $X$-type check has no slice-0 detector (its first result is random), so $s_0$ of that check appears only in $D_1 = s_1\oplus s_0$. Flipping $s_0$
therefore fires $D_1$ alone. It is a pair with the time boundary, as a lone data-error event is a pair with a space boundary.

**17.4** A middle-slice detector is $s_t\oplus s_{t-1}$, two results each wrong with probability $p$ independently. It fires iff exactly one is wrong: $2p(1-p) = 0.0198$ at $p = 0.01$
(verified). Not $p$, because there are two chances to be wrong; and slightly less than $2p$, because both being wrong cancels.

**17.5** At $t = 0$ the detector is $s_0$. It is flipped by the initial reset flip of each of the check's $w$ data qubits and by its own measure qubit's reset flip: $w + 1$
independent flips. Weight 2: $\operatorname{odd}(0.001, 3) = 0.002994$; weight 4: $\operatorname{odd}(0.001, 5) = 0.004980$ (verified). The second is the largest prediction of the `reset`
arm at $p = 0.001$ in the log (0.00498).

**17.6** The $X$-type checks of each data qubit ($Z$ errors are seen by $X$-type checks): $(1,1)$: $\{X(2,0)\}$; $(3,1)$: $\{X(2,0), X(4,2)\}$; $(5,1)$: $\{X(4,2)\}$; $(1,3)$: $\{X(2,4)\}$;
$(3,3)$: $\{X(4,2), X(2,4)\}$; $(5,3)$: $\{X(4,2)\}$; $(1,5)$: $\{X(2,4)\}$; $(3,5)$: $\{X(2,4), X(4,6)\}$; $(5,5)$: $\{X(4,6)\}$. Equal sets: $(5,1) = (5,3)$ and $(1,3) = (1,5)$ (and $Z$ errors never flip
$\bar Z$, so the observable does not separate them). That leaves **7** distinct sets per slice. $Z$ errors before round 1 fire nothing (D.4), so only slices 1 and 2 count: 14
mechanisms. Measurement flips of the four $X$-type checks: in round 2, $(c,1)$–$(c,2)$, 4 time-like edges; in round 1 a single event $(c,1)$, and in round 3 a single event $(c,2)$. Each
$X$-type check has a single-detector data set ($(1,1)\to X(2,0)$, $(5,1)\to X(4,2)$, $(1,3)\to X(2,4)$, $(5,5)\to X(4,6)$), so these 8 merge with existing mechanisms. Total $14 + 4 = 18$, matching
Stim (by hand; the total and its 14 + 4 split verified).

**17.7** $Y = iXZ$. Before round 1 its $Z$ part is absorbed (no slice-0 $X$-type detectors, and later rounds compare with a first result that already includes it), so a $Y$ there has the
same symptoms as an $X$ there and merges with it. Before rounds 2 and 3 the $Z$ part fires the qubit's $X$-type checks in that slice, so the symptom set is the union of the $X$-part set and the
$Z$-part set. All 9 unions are different from each other and from every one-type set, so each slice adds 9. Sizes: corners $(1,1), (5,1), (1,5), (5,5)$ have one check of each type, so 2 detectors;
side qubits $(3,1), (1,3), (5,3), (3,5)$ have 3; the centre has 4. Per slice 4 + 4 + 1, over two slices **8 + 8 + 2** = 18 (counts verified; the attribution to corners/sides/centre by hand).

**17.8** $L$ is the parity of the number of $X$ flips on the top-row qubits. Multiplying the net error by an $X$-type stabilizer changes the flips on the top row by the stabilizer's
overlap with the top row. Every $X$-type check overlaps the top row in 0 or 2 qubits (top side checks: 2; squares of the first band: 2; all others: 0), so every product of $X$-type checks
overlaps it in an even number, and the parity, hence $L$, is unchanged. (By hand; this is the same fact that makes the top row commute with all $X$-type checks.)

**17.9** For an $X$-type check, a data qubit's depolarizing error flips the result if it is $Z$ or $Y$: probability $2p/3$. The slice-1 detector compares rounds 1 and 2 (counted from 1). Between
them lies exactly one data-noise location per qubit, the one "before round 2". So $w$ independent flips of probability $2p/3$: $\operatorname{odd}(2p/3, w)$. The final slice compares the last
round with the readout. Stim's `before_round_data_depolarization` acts only at the *start* of each round, so no data noise lies between the last round and the readout, and the final-slice
detectors never fire in this arm (and indeed fired 0 times in $8\times10^5$ shots).

**17.10** Example with the row of Example 17.3 ($d = 5$, `measure`, $p = 0.01$, detector $(2,2,3)$): prediction $\operatorname{odd}(0.01, 5) = 0.0480396$; 4,732 events in 100,000 shots, rate
0.04732; $z = (4732 - 4803.96)/\sqrt{100000\cdot0.04804\cdot0.95196} = -1.06$; exact two-sided p-value 0.29, far above $0.01/240$, so `disagrees` is `False`; the 95% Wilson interval
$[0.04602, 0.04865]$ contains the prediction (`inside_wilson` is `True`). All verified. For your own row, follow the same steps; for `gates`/`all` rows use `surface.detection_probabilities`
or Stim's error model for the prediction.

**17.11** One possible choice: $X$ on the centre data qubit $(5,5)$ of $d = 5$ before round 2. Prediction: the $Z$-type checks containing $(5,5)$ are $(4,4)$ and $(6,6)$, so events $(4,4,1)$ and
$(6,6,1)$; not on the top row, so no observable flip. Stim agrees (verified). Do two more yourself, e.g. a measurement flip of a side check and a final-readout flip of a top-row qubit, and
predict them with D.4's rules before running.

**17.12** No model solution (decision L12); the acceptance criteria are in the question. Guidance: classify each single fault by whether its qubits include the detector's own measure qubit
(`H` faults only ever involve it); work in units of $p/15$ so that every count is an integer ($2p/3 = 10\,p/15$). For (c), list the `DEPOLARIZE2` locations with one data qubit of the detector's
support and a measure qubit of a *diagonal* neighbour of the same type, and the Paulis among their 15 that fire the detector. If your list does not account for the 16, the "diagonal
neighbours" reading of D.6 is wrong or incomplete: report that as a finding (open question C8).
