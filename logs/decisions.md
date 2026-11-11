# Decisions log

Non-obvious decisions made by Claude Code while building the prototype (PLAN.md, "Mode").
Format: what / why / alternative.

## Phase 0 (2026-11-11)

**D0.1 The pasted plan is saved as `PLAN.md` in the repo root.**
Why: each phase ends with a STOP, so later sessions need the plan on disk; the README
disclosure links to it. Alternative: keep it only in chat (lost between sessions).

**D0.2 No `CLAUDE.md` exists, and I did not create one.**
The plan says to read it first; it is not in the repo or in `~/.claude/`. PLAN.md is
treated as the governing document. Alternative: write a CLAUDE.md myself, but its
content (the usual "teach first" rule) is Kshitij's to write.

**D0.3 "The phase log" means that phase's entry in `logs/learning_log.md`.**
Each entry is marked as written by Claude Code so it is not mistaken for Kshitij's own
notes, and it carries the real pytest summary. `logs/experiment_log.md` is reserved
for simulation runs (honesty rule 5). Alternative: a separate log file per phase.

**D0.4 Package layout: `src/qec/` + `pyproject.toml`, with pytest `pythonpath = ["src"]`.**
Why: tests run straight after cloning, without installing; `pip install -e .` makes
`import qec` work in notebooks. Alternative: `sys.path` edits in every test and notebook.

**D0.5 Kept the existing `.venv` (Python 3.14.7); `requirements.txt` pins direct dependencies only.**
Why: the versions are exactly what the tests ran against. Alternative: a full
`pip freeze` lock file; skipped because the venv also holds unrelated packages
(qiskit and its dependencies), which would make a fresh install heavy.

**D0.6 GF(2) arrays are dense `uint8` NumPy arrays; integer input is reduced mod 2; floats raise `TypeError`.**
Why: readable, and rejecting floats catches the classic mistake of passing `np.eye(n)`
or using real-number linear algebra by accident. Alternatives: bit-packed rows
(faster, harder to read) or the `galois` package (hides the algorithm this phase is
meant to teach).

**D0.7 Conventions: `nullspace` returns basis vectors as rows, one per free column;
`solve` returns the solution with all free variables 0, or `None` if none exists.**
Why: a fixed convention makes hand-computed tests possible. Alternative: raise an
exception for "no solution"; `None` is simpler to branch on in a decoder.

**D0.8 Wilson is the default confidence interval; Clopper-Pearson is the conservative
cross-check; Wald is kept only as a baseline to show why it fails.**
Why: logical-error experiments often see very few failures, where Wald collapses to
zero width. Wilson needs only a closed formula. Clopper-Pearson is implemented by
bisection on exact binomial sums, so its cost grows with min(k, n-k). Alternative:
call `scipy.stats` directly; rejected so the formulas are visible in our own code.

**D0.9 SciPy is a test-only dependency.**
Why: `scipy.stats.binomtest(...).proportion_ci` is an independent implementation to
check ours against. The library itself uses only the standard library and NumPy.
The plan's package list does not name SciPy, but PyMatching and Sinter install it anyway.

**D0.10 Interval tests use exact coverage sums, not Monte Carlo.**
Why: coverage is a finite sum over k, so the test is deterministic and cannot be flaky.
Monte Carlo with fixed seeds starts in Phase 1, where it is the thing being tested.
