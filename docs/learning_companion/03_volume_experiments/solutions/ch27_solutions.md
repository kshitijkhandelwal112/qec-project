# Solutions to Chapter 27 exercises

*Back to [the chapter](../ch27_designing_followups.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch27.py` unless marked "by hand". Try each exercise before reading its solution. Every design here is a plan; nothing was run.*

**27.1** For example: "At $d = 3$, $r = 3$, $p = 0.001$, by how much does the ratio of $X$-basis to $Z$-basis exact failure probabilities (E9.1: about 1.13) change when the depolarizing noise after the H gates of the
$X$-type measure qubits is removed in both circuits?" The answer is a number with an exact range, using E9.1's fault-set bounds (Chapter 21 §D.8). If the ratio falls to about 1, the H-gate noise explains the gap
(B1's hypothesis). If it barely moves, it does not.

**27.2** The $r = d$ arm is the same circuits, decoder and estimator, and every point can be regenerated from its stored seed, so it is a valid, reproducible baseline. The new arm must:
- change only $r$;
- use the same noise convention, Stim and PyMatching versions, seeding scheme and batch sizes, and the same estimator;
- get its windows by Phase 9's written rule from its own pilot.

Otherwise a difference could come from any of those changes, not from $r$.

**27.3** With a rule "intervals of $R$ at $d = 11$ and $d = 13$":
- *Supported:* "In this setting, $R$ at $d = 13$ was larger than at $d = 11$ (intervals ...)."
- *Growth slows:* "$R_{13}/R_{11}$ was smaller than the previous step ratio (intervals apart)."
- *Undecided:* "No change in $R$ between $d = 11$ and 13 was detected at this precision."

Not allowed in any case:
- "$R$ grows without limit";
- "$R$ grows exponentially";
- any statement about $d > 13$;
- any novelty claim without the literature check of D.6.

**27.4** $134.2\times(13/11)^{4.09}\times88/3600 \approx 6.5$ core-hours (verified; the 88 is 44 points × 2 bases at $10^6$ shots each). This is HYPOTHESIS: an extrapolation of the cost curve, to be replaced by a pilot measurement.

**27.5** The sd of a crossing scales like $1/\sqrt{\text{shots}}$, so halving the detectable shift ($1.4\times10^{-4} \to 7.1\times10^{-5}$) needs **4 times** the shots per point. That is also four times the cost: about
17.4 core-hours for design A (verified arithmetic).

**27.6** ⭑ Toy model: $e_d = A\,x^{(d+1)/2}$, and for small $e$, $s_d \approx r_d\,e_d$.
- *$r_d = c\,d$:* the crossing of $d$ and $d+2$ solves $c\,d\,A\,x^{(d+1)/2} = c\,(d+2)\,A\,x^{(d+3)/2}$. Divide by $c\,d\,A\,x^{(d+1)/2}$: $1 = \frac{d+2}{d}x$, so $x = d/(d+2)$, independent of $c$.
- *$r_d = r$ for all $d$:* $r\,A\,x^{(d+1)/2} = r\,A\,x^{(d+3)/2}$ gives $x^{1} = 1$, so $x = 1$, the per-round crossing, for every pair.

With the exact conversion (22.3) the toy crossings agree with these to within 1% for $A = 0.002$ (verified).

**27.7** Half-width ±10% means $\mathrm{se} = \ln 1.1/1.96 = 0.0486$. With correlated failures $C = a + c$, plain failures $\approx 6C$ and $a \approx 0.55\,C$ (as at $d = 11$, where $a = 271$ of 491), we get $b + c \approx 6C + C - 2a = 5.9\,C$. So
$\mathrm{se}^2 \approx 5.9\,C/(6C\cdot C)$, i.e. $C \approx 5.9/(6\times0.0486^2) \approx 420$ correlated failures (verified). The estimate depends on the assumed cell proportions; a pilot would measure them.

**27.8** For example:
- one noise model (Stim's four settings equal $p$); other circuit models may behave differently;
- distances 3–9 only ($d = 11$ dropped for cost);
- windows from a pilot of limited size, so a crossing near a window's end may be missed (Chapter 25 §D.5);
- a "no dependence detected" result says nothing about shifts below about $1.4\times10^{-4}$;
- plain MWPM only; the correlated decoder and other decoders are not covered; one seed per arm.

**27.9** From `settings_for_main_run.correlated_over_plain_decoding_time`: 3.32, 2.46, 2.83, 2.57, 2.45, 2.41, 2.56, 2.25, 2.48, 2.30 for ($d$, $p$) = (3, 0.004) … (11, 0.008): between 2.2 and 3.3 (verified). Design B (both decoders, large
$d$) is the most sensitive. Design A uses plain decoding only and does not depend on them.

**27.10** No model solution (decision L12); the acceptance criteria are in the question. Guidance: start from the consolidated document's entry for your item. For R14 (calibration at small rates), the hardest part is (d):
compute your rule's false-alarm rate two ways, as Chapter 21 §D.7 did for E3.2. Ask before committing anything (`CLAUDE.md`).
