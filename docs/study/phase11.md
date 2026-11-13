# Phase 11 study note: a write-up you can trust (a report built from data, and a script that reproduces)

Written by Claude Code for Kshitij. Claim labels as in the README. Every number below was
printed by the code in this repo on 2026-11-13.

Code: `qec.report` (the report builder), `qec.reproduce` (the plan and the judge of a reproduction).
Scripts: `scripts/build_report.py`, `scripts/reproduce_all.py`. Tests: `tests/test_report.py`,
`tests/test_reproduce.py`, `tests/test_notebook.py`.
Documents: `REPORT.md`, `docs/report_template.md`, `notebooks/demo_surface_code.ipynb`.

Phase 11 adds no physics and no experiment. Its question is: **could someone else (or you in
six months) check what was found, and would they find the same thing?**

## Prerequisites

- Phases 9 and 10: a results file holds the counts of a run, with its seed, versions and git commit.
- Phase 0: what a p-value is, and why "the same" in a random experiment needs a definition.

## The idea in plain language

**1. A report whose numbers you cannot mistype.** A report written by hand has numbers copied
from output into text. Copies drift. This project has two examples of its own:

- A number was once written into a log from memory ("58 of 60"); the real figure was 51 of 60.
- Earlier notes say the simple union-find decoder fails "17% more often" than MWPM at distance 3
  (ratio 1.166). Computing the ratio of the *sampled counts* at the same point gives 1.146. Both
  are right, about different things: 1.166 is the exact ratio of failure probabilities
  (DERIVED), 1.146 is what one random sample showed (SIMULATED). A person copying "the
  ratio" from a table would not know which one they had.

So `REPORT.md` is not written, it is *built*:

1. `docs/report_template.md` is the prose, with holes such as `{{r_z003_d11}}`.
2. `qec.report.build_context` reads `results/` and the learning log and says what goes into
   each hole, with the number formatted.
3. `qec.report.render` fills the holes. It refuses a hole it has no text for.
4. A test builds the report again and compares it with `REPORT.md` character by character. If
   the results change (or someone edits the report by hand), the test fails.

The prose is still mine and can be wrong. What the construction rules out is a *typed number* that
disagrees with the data. (And two tests cross-check the generated tables against the tables that
Phases 9 and 10 produced by other code: the report's table of R must appear line for line in the
experiment log; the report's crossing table must equal the one in the Phase 9 note.)

**2. Reproduce, replicate, confirm.** Three different things, often called by one name:

| Word | What is done | What it shows |
|---|---|---|
| reproduce | the same code, the same seed | the same numbers: the result does not depend on luck of the day, on a forgotten manual step, or on a file that exists only on one machine |
| replicate | the same code, another seed (or fresh Sinter samples) | numbers inside the statistical noise of each other: the result does not depend on one lucky sample |
| confirm | other code, other people | the idea, not only the program, holds |

`scripts/reproduce_all.py` does the first for every step that has a seed (the new results file
must equal the committed one, apart from timing columns). Sinter has no seed, so a Sinter step cannot
be reproduced shot for shot; it is judged by its *own* pass rule, which compares the new run with an
exact prediction. Replicating a main run with another seed, and confirming by someone else, were not done.

Two design rules follow from "committed results are the record of what ran at which commit":

- A reproduction writes only into a separate folder and refuses `results/` and `figures/`.
- The quick tier does not repeat the two long sweeps (93 and 80 minutes); it redraws their
  figures from the saved counts. `--tier full` samples them again.

**3. A limitations list is part of the result.** The plan asks for "every INCOMPLETE milestone".
The report builds its table from the status line of every phase in the learning log, so a phase
marked INCOMPLETE could not be left out. None is. That does **not** mean there are no limits:
"COMPLETE" means the tasks of the plan were carried out, not that the question is settled. Phase 9 says
so itself ("COMPLETE as to the plan's tasks; the threshold value is open"). Section 6 of the report
lists what the simulations, the statistics and the checks do not cover.

**4. Saying what it is.** The README, the report and both notebooks begin by saying that this is
an AI-built prototype, a classical simulation, not claimed research and not a hardware result. A test
checks that those words are there.

## Worked example 1: follow one number from the report to its raw data

The report says: at p = 0.003, Z basis, plain matching fails 4.09 times as often as correlated
matching at distance 11.

1. **Template.** The sentence has the hole `{{r_z003_d11}}`.
2. **Builder.** `build_context` fills it with the `ratio` of the row (part B, basis z, p = 0.003, distance 11) of `results/phase10_compare.csv`, written with two decimals.
3. **The row** (E10.3): 10,000,000 shots; plain fails 2,009 times, correlated 491; only plain
   fails on 1,738 shots, only correlated on 220 (so both fail on 2,009 − 1,738 = 271 shots, and 271 + 220 = 491).
   R = 2,009 / 491 = 4.09, 95% interval 3.75 to 4.47 (computed as in worked example 2 of the Phase 10 note).
4. **Raw data.** `results/phase10_compare_raw.jsonl` has the ten pieces of 1,000,000 shots that make
   up the row, each with its Stim seed. `python scripts/phase10_compare.py` with the same seeds
   would give them again (this is what the full tier does).
5. **Log.** `logs/experiment_log.md`, E10.3, shows the same table, made by another program.

A reader who doubts the 4.09 can stop at any of these steps and check it.

## Worked example 2: how a reproduction is judged (a real case)

The first time `scripts/reproduce_all.py` ran, one seeded step came back "UNEXPECTED DIFFERENCE":
the Phase 1 experiment (repetition codes and Hamming(7,4)). The step runs the same code with the same seed, so the new CSV
should equal the saved one. Comparing them cell by cell:

| Cell (repetition n = 3, p = 0.01) | Saved in Phase 1 | New |
|---|---|---|
| `failures` (a count) | the same | the same |
| `rate`, `wilson_low`, `wilson_high` | the same | the same |
| `formula` (the exact prediction) | 0.00029799999999990945 | 0.0002980000000000002 |
| `p_value` | 0.26091988376023795 | 0.26091988375639386 |

In all 102 differing cells the count of failures is the same, so the experiment reproduced. What differs is the
exact prediction and the p-value built from it, in the 11th digit and beyond. The cause (checked in the git history):
Phase 3 replaced the function that sums binomial tails by a more accurate one, after Phase 1's results had been saved. The old
file holds the less accurate numbers. It is not chance, and it is not a change in the experiment.

The first version of the judge compared text exactly and called this a failure. I then changed it: integer and text cells must
still be identical, but a float cell may differ in its last digits (relative 1e-6), which is reported as "agrees to rounding" with
the columns named. **That change was made after seeing this result**, so it is recorded as such (decision D11.15). The
rule still catches what matters: a count that differs by one in a billion is a failure, and so is a rate that differs in the fourth digit.

## Three questions

1. Why cannot a step that uses Sinter be reproduced cell by cell? What does the reproduction
   check for such a step instead, and what does that check *not* tell you?
2. A seeded step comes back with "UNEXPECTED DIFFERENCE" in two columns of its CSV, both derived
   from the counts (a rate and an interval), while the count column is identical. Give two possible
   causes, and say what you would look at first. (Example 2 is one real instance.)
3. The report says "No milestone is marked INCOMPLETE". Does that mean the project has no
   limitations? Name two limitations from section 6 that are not milestones.

## Pitfalls

- **Treating "the tests pass" as "the report is right".** The test only says the numbers match the data. It cannot say the sentence around them is true.
- **Copying a number from a table you did not generate.** Two different ratios can both be called "the ratio" (example above).
- **Reproduction that overwrites the originals.** Then the committed results are whatever ran last. Output goes to another folder.
- **Calling a run "reproduced" when only the figure was redrawn.** Redrawing shows that the plotting code works on the saved counts. It does not run the experiment.
- **Saying "reproducible" for Sinter runs.** They have no seed. They can be *replicated*, not reproduced.
- **A limitations list that is only a list of failures.** Include what the checks do not cover, even where every check passed.
- **Tuning the checker to the result.** If a reproduction disagrees, find out why before changing what counts as agreement. Here the cause was found first (the binomial tails), and the change to the judge was written down as made after the fact.

## Answers

1. Sinter chooses its own random seeds, so two runs sample different shots and give different
   counts. The reproduction checks the new run against its own pass rule (a comparison with an exact
   prediction, such as the exact bounds of E9.1). That says the new run is consistent with the
   mathematics. It does not say the new run is consistent with *the old one*: two runs that differ by
   luck both pass, and so would two runs of a decoder that is wrong in the same small way each time, if the
   exact prediction was not tight enough to see it.
2. (a) The code that turns counts into rates and intervals changed after the results were saved
   (a bug fix, a better formula). (b) The CSV was written by an older version of the script, and the saved file was
   never regenerated. Look first at the git history of the functions that compute those columns, and at the commit
   recorded in the saved results file. Check that counts are identical, then recompute the columns from the
   saved counts by hand for one row.
3. No. "COMPLETE" means the tasks of the plan were carried out. Two limitations that are not
   milestones: the main runs have one seed each and were not replicated; the intervals are statistical only
   (the choice of window, fit and set of distances is not included). Also: Phase 10's windows for the crossings
   were fixed for plain matching, so five of six per-shot crossings of the correlated decoder have no estimate.

## Run it yourself

    pytest tests/test_report.py tests/test_reproduce.py -q
    python scripts/build_report.py --check          # is REPORT.md up to date?
    python scripts/reproduce_all.py --list          # the steps, with rough times
    python scripts/reproduce_all.py --only phase10_crosscheck phase7_layout_figure   # two short steps, about a second each

The quick tier (`python scripts/reproduce_all.py`) took about a quarter of an hour on this machine; the full tier takes about three hours and was not run in Phase 11.
