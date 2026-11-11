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

## Phase 1 (2026-11-11)

**D1.1 A phase with simulation results gets more than one commit: code first, results after.**
Why: honesty rule 5 wants each result to state its git commit. That only means
something if the commit exists and contains exactly the code that ran, so the code
must be committed before the run. Phase 1 has three commits: code (`7883653`), main
result plus follow-up plan (`a1fd524`), follow-up results plus docs. This departs from
"one commit per phase". Alternative: one commit and a "dirty tree" flag in the metadata.

**D1.2 Experiments live in `scripts/`, which is not in the plan's layout list.**
Why: they are entry points, not library code or tests. Each writes a CSV and a JSON
metadata file to `results/` and a figure to `figures/`. Alternative: notebooks only.

**D1.3 One generic `LinearCode` class built from the parity-check matrix.**
The generator matrix comes from `gf2.nullspace(H)`, so message bits sit at the free
columns. The decoder is a lookup table of minimum-weight errors. Why: repetition and
Hamming share every line, and it reuses Phase 0. A separate `majority_vote` function
is the independent cross-check. Alternative: two hand-written codes.

**D1.4 The Monte Carlo sends random messages through encode, channel, decode.**
Why: it exercises the whole pipeline. Alternative: the all-zeros shortcut, which is
valid for linear codes but would not catch an encoding bug.

**D1.5 Agreement rule: exact binomial test with a Bonferroni correction, fixed before running.**
Why: "every point inside its 95% interval" would fail a correct simulation 84% of the
time with 36 points (1 - 0.95^36). The 95% Wilson intervals are still shown for every
point. Alternative: a chi-square test over all points; rejected as harder to explain.

**D1.6 Shot counts are fixed in advance from the formula (about 1000 expected failures, clamped to 1e6..2e7).**
Why: a fixed sample size keeps the failure count exactly binomial. Alternative:
"sample until 1000 failures", which changes the statistics of the estimate.

**D1.7 Unplanned follow-up runs (E1.2, E1.3) after 5 of 36 intervals missed in E1.1.**
Why: 3.2% is unusual enough that a small real bug was worth excluding before building
on this Monte Carlo code. Each follow-up had its decision rule written before it ran,
and every run is kept. Alternative: accept the pre-registered PASS and move on.

**D1.8 Shared figure style in `src/qec/plotting.py`.**
A fixed colour order checked for colour-blind separation, direct labels plus a legend,
and a second panel of standardised differences so agreement is visible. Why: on a
log-log plot alone, points simply sit on lines and a 2% error would be invisible.

**D1.9 The metric is block error rate per shot, not message-bit error rate.**
Why: it has a simple exact formula and matches the "logical error per shot" used for
quantum codes later.

**Schedule.** Phases 0 and 1 were finished on day 1 (2026-11-11). The plan puts
Phases 0 to 2 on day 1, so Phase 2 is still due.

## Phase 2 (2026-11-11)

**D2.1 Qubit order: qubit 0 is the leftmost bit (most significant).**
Why: it matches textbook kets and `np.kron(A, B)`, so hand calculations and code read
the same. Alternative: qubit 0 as the rightmost bit, which is my recollection of
Qiskit's convention (UNVERIFIED until Phase 4). Any cross-check against another tool
must convert explicitly.

**D2.2 Plain functions on NumPy arrays; a circuit is a list of `(gate, targets)` pairs.**
Why: a state is just an array you can print and inspect. Alternative: `Statevector`
and `Circuit` classes, which hide the array this phase is meant to teach.

**D2.3 `apply_gate` uses tensor contraction instead of building 2^n x 2^n matrices.**
Why: later phases need up to about 17 qubits (Shor code with ancillas), where full
matrices are impossible. Risk: axis bookkeeping is easy to get wrong, so the tests
rebuild the full matrix independently from the bit-level definition.

**D2.4 Pauli strings are text labels ("XIZ"); a product returns `(phase, label)`.**
Why: readable, and the letter rules can be tested one by one against matrices.
Phase 5 will add the binary (check-matrix) form on top of GF(2). The phase is tracked
as a power of i so the result is always exactly 1, i, -1 or -i.

**D2.5 Gate constants are read-only arrays.**
Why: they are shared by every caller; an accidental in-place edit would silently
corrupt later results.

**D2.6 Three measurement functions: `project` (chosen outcome), `measure` (one random
qubit, returns the collapsed state), `sample_bitstrings` (all qubits, many shots).**
Why: codes need mid-circuit measurement with collapse; experiments need many shots.

**D2.7 The existing `test_hadamard_twice_is_identity` is unchanged.**
New gate tests are appended to the same file under a marker comment.

**D2.8 A mutation check was added (`scripts/mutation_check.py`).**
Why: for the third phase in a row every test passed on the first run of the
implementation, which says nothing about whether the tests can fail. The script
plants six hand-picked bugs in a temporary copy. Alternative: a mutation-testing
package; not installed, to keep dependencies small.

**D2.9 No density matrices in this phase.**
Pure states are enough for the plan's Phase 2 list. Whether Phase 3 needs density
matrices or only random Pauli sampling is decided there.

**Schedule.** Phases 0, 1 and 2 were all finished on day 1 (2026-11-11), as planned.
