# Solutions to Chapter 26 exercises

*Back to [the chapter](../ch26_reproducibility_evidence.md). Numerical answers were checked by
`docs/learning_companion/verification/verify_ch26.py` unless marked "by hand". Try each exercise before reading its solution.*

**26.1** (a) **Reproduce**: the same code with the same seeds gave identical plain counts at 352 of 352 points. (b) **Replicate**: the same circuits and decoder with independent random numbers (Sinter has no seed),
compared within statistical noise. (c) **Confirm**, partially: other code by another person gets the same exact numbers. That confirms the *method* of the bounds. It still relies on Stim's fault list, so
it does not confirm Stim itself.

**26.2** `docs/` holds committed study notes, the report template and this companion: records of what was written when. A reproduction that wrote there could silently replace a committed document or figure
with one produced by different library versions, and the history would no longer describe what was run (D11.7). The same holds more strongly for `results/`: an over-eager reproduction with a newer Stim could
overwrite the counts that every chapter quotes.

**26.3** Check whether the *counts* are identical. If they are, the difference is in a derived column, and the likely causes are:
- a formula that changed after the file was saved (Phase 1's case: a more accurate binomial tail);
- a file written by an older version of the script.

Then look at the git history of the function that computes that column and at the commit recorded in the results file, and recompute the column by hand for one row. Only after the cause is understood should
anyone decide whether it "agrees to rounding" (`docs/study/phase11.md`, worked example 2).

**26.4** $5\times10^{-7} < 10^{-6}$: agrees to rounding. $2\times10^{-6} > 10^{-6}$: differs (by hand, from `reproduce.REL_TOL = 1e-6`).

**26.5** $0.97^{140} = 0.014$ (verified). If each planted bug had a 3% chance of slipping through, a perfect score would be rare. So "140 of 140" is evidence that the catch probability for *bugs like these*
is high. It says nothing about bugs unlike them (for example, an edge case such as C7 that the author never imagined).

**26.6** ⭑ $1 - (1 - 10^{-6})^{716} \approx 716\times10^{-6} = 7.2\times10^{-4}$ (verified). A suite whose tests fail at random cannot be trusted ("flaky"). Every random test in the repository fixes its seed, so a
failure always means a change in the code (or the libraries), never bad luck.

**26.7** `--list` prints the 22 steps of the quick tier with rough times. `--dry-run --only phase3_calibration` prints a command of the form
`python scripts/phase3_calibration.py --results-dir <out>/results --figures-dir <out>/figures` (by hand, from `reproduce.command`). The script runs with its default seed and writes into the output folder, never into
`results/` or `figures/`.

**26.8** For example, in a file in your own folder:

```python
from qec import experiment
rows = [{"expected": 0.5, "p_value": 0.5, "inside_wilson": True, "shots": 1000} for _ in range(20)]
rows.append({"expected": 1 - 1e-16, "p_value": 1.0, "inside_wilson": True, "shots": 1000})
assert experiment.summarise(rows)["points_with_random_outcome"] == 20      # fails today: 21
```

It fails today (verified: 21). The fix (a tolerance) is proposal C7, to be made test-first, and only with your decision.

**26.9** Example: `{{r_z003_d11}}` is filled by `report.build_context` from `results/phase10_compare.csv`, part B, basis z, $p = 0.003$, distance 11, column `ratio`, written with two decimals (Example 26.3). Any other
hole can be traced the same way by searching `build_context` for its name.

**26.10** No model solution (decision L12); the acceptance criteria are in the question. Guidance: choose a function whose behaviour you can predict exactly, e.g. `stats.paired_ratio_interval`. Plant a bug
such as dropping `only_second` from the numerator of the variance, and predict the test that should fail before you run anything. Work in a temporary copy, as `scripts/mutation_check.py` does.
