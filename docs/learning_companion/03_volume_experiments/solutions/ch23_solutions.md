# Solutions to Chapter 23 exercises

*Back to [the chapter](../ch23_phase9_critical.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch23.py` unless marked "by hand". Try each exercise before reading its solution.*

**23.1** (by hand) Condition (i) asks whether one formula with a single meeting point describes *all* the curves. Condition (ii) asks whether the *largest* crossings have stopped moving.
- *(i) passes, (ii) fails:* the scaling form fits well (for example with large error bars, or with a correction term), but the crossings of the largest codes still move by more than their
  intervals.
- *(ii) passes, (i) fails:* the two largest crossings happen to overlap, perhaps because their intervals are wide, while the small codes are far off the common curve.

Each alone can be fooled; together they demand both a coherent model and no detectable drift.

**23.2** If the rule had been chosen after seeing the data, it could have been tuned until some number qualified. Examples: dropping $d = 3$, relaxing the $\chi^2$ limit to 100, or using the
$X$ basis, where two intervals happen to overlap. Each choice looks reasonable on its own. Together they inflate the chance of a "result" (Chapter 21 §D.6). Writing the rule first makes the
wording of the result a consequence of the data, not of the analyst's hopes.

**23.3** The middle-left panel (the per-shot window on linear axes, with the scaling fit). The fitted curves meet at one point by construction, and the data visibly do not follow them.
Every $d = 3$ point lies below its curve and every $d = 5$ and $d = 7$ point above (verified from the residuals). Better still, the bottom-left panel shows the crossings drifting.

**23.4** $\Pr(\ge 30 \mid \mathrm{Bin}(440, 0.05)) = 0.055$ (verified). Even 30 would not have triggered the follow-up rule (limit 1%). The observed 21 is unremarkable.

**23.5** $x = d/(d+2)$ with $p_{th} = 0.0103$: (9,11) at $0.0103\times9/11 = 0.00843$, (11,13) at 0.00872 (verified). The data give 0.00777 for (9,11). The toy model, anchored at the
per-round value, puts the per-shot crossing too high. It explains the direction of the drift, not its size (Chapter 22 §D.3).

**23.6** The width scales like $1/\sqrt{\text{shots}}$ (Chapter 21 (21.1)), so halving it needs **4 times** the shots: $4\times10^6$ per point (by hand). The drift (16 full widths) would then
be 32 widths: more significant, not less (D.5).

**23.7** ⭑ Through (5,7) and (7,9): $A = (0.011676 - 0.010886)/(1/5 - 1/7) = 0.01384$ and $c_\infty = 0.00891$. The fit predicts 0.01045 for (9,11), against 0.01029 measured. Through (7,9) and
(9,11) instead: $c_\infty = 0.00819$ (verified). The "limit" moves by 0.0007, more than seven times the width of one crossing interval, depending on which two points are used. So the
$1/d$ form does not describe the drift well either.

Is it a legitimate threshold estimate? No, not as a result of E9.3. Extrapolating in $1/d$ is a new estimator chosen after seeing the data, which D9.16 explicitly declined. It would need its
own plan and, ideally, new data at larger $d$ to test the prediction.

**23.8** Per shot at $p = 0.0074$: 0.034927, 0.040452, 0.040587, 0.039624, 0.037835 for $d = 3$ to 11. Per round: 0.01192, 0.00837, 0.00601, 0.00457, 0.00356 (verified).
- *Per shot:* the rates rise up to $d = 7$ and then fall, because 0.0074 is above the (3,5) and (5,7) per-shot crossings (0.00624, 0.00740) but below (7,9) and (9,11) (0.00759, 0.00777).
- *Per round:* every larger code is better, because 0.0074 is below every per-round crossing (0.0103 and up).

The same counts tell two different stories depending on the metric.

**23.9** Basis $z$ has number 0, $d = 11$ has number 4 (in 3, 5, 7, 9, 11), and $p = 0.005$ is fit point 0:
$20261112\times100000 + 92000 + 0 + 400 + 0 = 2{,}026{,}111{,}292{,}400$, the value stored in the CSV (verified). Regenerating the count (4,555 in the raw seeded file) needs the same Stim version,
batch size and machine conventions (`threshold.seeded_sweep`'s docstring); this optional step was not run here.

**23.10** At $d = 3$ the ratio of $X$ to $Z$ failures stays between 1.08 and 1.13 over all 50 values of $p$ (verified). It is largest at $p = 0.003$ (1.133) and smallest at $p = 0.016$ (1.077), drifting down at large $p$ (computed). At
small $p$ it is close to E9.1's exact ratio of about 1.13. The gap is not a fluke of one $p$.

**23.11** No model solution (decision L12); the acceptance criteria are in the question. Guidance for (c): candidate objections include
- that $r = d$ mixes code size and duration;
- that only one noise model, with all four settings equal, was used;
- that the windows came from a pilot of only $10^5$ shots;
- that the bootstrap ignores the window choice.

Pick one, explain why it matters, and propose how to test it.
