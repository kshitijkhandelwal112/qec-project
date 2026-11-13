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

## Phase 3 (2026-11-11)

**D3.1 A channel is a plain dictionary from Pauli label to probability, in the order I, X, Y, Z.**
Why: it can be printed and checked by eye, and a sampled error is just the position
of the label. Alternative: a `Channel` class or Kraus operators as the primary form.

**D3.2 depolarizing(p) means X, Y, Z with probability p/3 each.**
Why: it is the convention Stim documents, which Phases 5 to 10 depend on.
Alternative: "replace by a random state with probability L". The relation L = 4p/3
is derived in the study note and tested.

**D3.3 Density matrices exist only as an exact reference in tests (up to 3 qubits).**
Simulations sample one Pauli per shot. Why: sampling is what scales, and the tests
show the two pictures agree.

**D3.4 Experiment E3.1 turns each sampled Pauli into "flip / no flip" by rule instead
of simulating every shot.**
Why: 42 million statevector shots in pure Python would take hours. The rule is
verified exactly against the simulator, and a slow end-to-end test (5,000 shots) is
kept. Stated in the experiment log.

**D3.5 New module `qec.experiment` for comparison, summary and results files.**
Why: the Phase 1 script had this logic inline and untested. It is now tested and
reused. The Phase 1 script is left as it was, as the record of what ran.

**D3.6 The follow-up trigger is fixed in code before any run.**
`summarise` asks for a replication when the chance of the observed number of 95%
misses is below 1%. Why: in Phase 1 the decision to follow up was made after seeing
the data; a rule set in advance removes that judgement call.

**D3.7 Phase 0 code changed: binomial tails are summed directly, away from the mean.**
Why: the old version computed small tails as "1 minus almost 1", which returned 0 for
tails below about 1e-16, and it needed up to n/2 terms. The new version keeps
relative precision and needs a few standard deviations' worth of terms. This closes
the Phase 0 "Unclear" item about Clopper-Pearson at large counts (now checked against
SciPy up to n = 1e7). Earlier logged p-values are unaffected: they were all above
0.008, where the old method was accurate.

**D3.8 Calibration check E3.2 was run although no single run's rule asked for it.**
Why: the two planned runs each stayed inside their own rule, but together (and with
the Phase 1 follow-ups) 12 of 106 intervals missed, a 0.7% event. A problem in the
samplers would undermine every later Monte Carlo result, and 6,000 repeats can
decide the question where a few dozen points cannot. Alternative: accept each run's
own verdict.

**D3.9 Stim's built-in help was read in this phase; Stim was not run for any result.**
Why: honesty rule 3 forbids inventing API behaviour, and the noise conventions and
parameter names in `docs/noise_models.md` had to be right. Stim is still introduced
in Phase 5.

**D3.10 The mutation check now plants 17 bugs across Phases 0 to 3 and runs the whole suite for each.**

**D3.11 Comparisons of tiny numbers use `abs=0`.**
`pytest.approx` adds a default absolute tolerance of 1e-12, which silently accepts 0
for any expected value below that. Found when a new test passed against code that
returned 0. One Phase 0 comparison had the same weakness (the code was right; the
test could not have shown otherwise). Seven Phase 1 comparisons were tightened from
`abs=1e-12` to `rel=1e-9, abs=1e-18`.

**Schedule.** Phase 3 was finished on day 1 (2026-11-11); the plan has it on day 2.

## Phase 4 (2026-11-11)

**D4.1 One generic `StabilizerCode` class for both codes.**
A code is its stabilizers, two logical operators and an encoding circuit; the decoder
is a minimum-weight lookup table built by listing all 4^n Pauli errors. Why: the
3-qubit code and the Shor code then share every line, and Phase 5's Steane code can
reuse it. Limit: 4^n rows, so n = 9 is about the largest it should be used for.

**D4.2 Stabilizers are measured directly on the state vector (`measure_pauli`), not through helper qubits.**
Why: the Shor code with helper qubits would need 17 qubits per shot. For the 3-qubit
code the helper-qubit circuit is also implemented and tested to give the same result.
Alternative: helper qubits everywhere, which is what circuit-level noise needs (Phase 7).

**D4.3 The decoder minimises Pauli weight over X, Y and Z together.**
Why: under depolarizing noise a Y is one error, not two. It fails on 117 of the 324
weight-2 errors on the Shor code; a decoder treating bit flips and phase flips
separately would fail on 144 (hand-derived only, not implemented). Ties between
equally light errors are broken by listing order.

**D4.4 The binary (x, z) form of a Pauli string is introduced here, one phase early.**
`pauli.label_to_xz` and the commutation formula x1·z2 + z1·x2 are needed to classify
all 262,144 error patterns quickly. Phase 5 builds the check-matrix formalism on it.
The letter-based rule from Phase 2 remains the independent reference in the tests.

**D4.5 Two simulation methods, reported separately.**
"simulation": every shot on the statevector simulator. "fast": sampled pattern plus
the algebraic failure rule. Why: full simulation is the convincing check but costs
0.2 ms (3 qubits) to 0.7 ms (9 qubits) per shot; the fast path gives the statistics.
The log says for each arm which of the two it is and what it can show.

**D4.6 The Shor prediction is written into the experiment script as numbers.**
Why: if it were read from the library at run time, a change in the decoder would move
prediction and simulation together and the comparison would pass regardless.

**D4.7 "Failure" in a simulated shot means overlap with the original below 1 - 1e-9, with a random stored state.**
Why: a logical X leaves |+> unchanged and would be missed on that input. A random
state shows any logical error except with negligible probability.

**D4.8 Pseudo-threshold from the exact formula, by bisection.**
The value 0.1049 is the root of P_fail(p) = p for the Shor code, code-capacity
depolarizing noise and this decoder. It is not a threshold in the sense of honesty
rule 6 (no family of code sizes is involved) and is labelled as such.

**D4.9 Qiskit is used in one optional test file.**
When and why: Phase 4, as the plan allows, as an independent simulator for the
3-qubit code circuit (five qubits). It was already installed, so there was no heavy
install to skip. It also verified the bit-order recollection left open in Phase 2.
It is pinned in `requirements-optional.txt`; the test is skipped without it.

**D4.10 The demo notebook is generated once and committed with its outputs; a test re-executes it.**
`tests/test_notebook.py` runs `notebooks/demo_mvp.ipynb` in a fresh kernel, which is
the exit criterion "runs end to end". `nbclient` and `nbformat` were added to
`requirements.txt` for that. The notebook is plain cells and can be edited by hand.

**D4.11 Recheck E4.2 although the pre-set rules did not ask for it.**
Why: one point was 3.2 standard errors off in the regime that tests the Shor code's
p² behaviour, and 60,000,000 fast-path shots cost seconds. Its decision rule was
committed before it ran. My reading of the earlier lesson (D3.8) is that a cheap,
decisive, pre-declared check is worth it; repeated reruns of a whole experiment are not.

**Schedule.** Phase 4 was finished on day 1 (2026-11-11); the plan has it on day 2.
The MVP (Phases 0 to 4) is complete.

## Phase 5 (2026-11-11)

**D5.1 The check matrix is a plain `uint8` array with rows [ x part | z part ]; phases are dropped.**
Why: every question this phase asks (commute, independent, in the group, logical
operators, distance) is then a call to the Phase 0 GF(2) routines. Signs are not
needed for those questions. Where signs matter (which state is stabilized), the tests
use expectation values and Stim instead. Alternative: a Pauli class carrying a phase.

**D5.2 `stabilizer.py` is a new module of functions; `StabilizerCode` in `codes.py` is unchanged apart from one option.**
Why: the formalism is useful without a decoder or a simulator. `StabilizerCode` gained
only `data_qubit`, because the Steane encoding circuit stores the qubit on wire 2.

**D5.3 Logical operators are found by pairing up the strings that commute with all checks.**
Why: it works for any stabilizer code and any k, including the non-CSS five-qubit code
and the [[4,2,2]] code with two stored qubits. The result is valid but not unique and
not always the lightest, and which member of a pair is called "X" is a convention.
The tests check only the defining properties and that the textbook operators are
generated.

**D5.4 Distance by brute force over all Pauli strings in order of weight.**
Why: correct and short. It is exponential, so it is only for the small codes here.

**D5.5 The Steane code is built with the CSS routine from the Hamming(7,4) matrix of Phase 1.**
Its encoding circuit was derived by hand (data qubit spread over a weight-3 logical X,
then one Hadamard and three CNOTs per X check) and is verified three ways: against
the hand-written list of basis states, against a projector construction that uses
only the stabilizers, and against Stim.

**D5.6 Stim is used here only as a second opinion, in one test file.**
Six deterministic comparisons and one sampled result. Stim-based experiments start in
Phase 6. Stim's conventions (identity written `_`, big-endian option for state
vectors, result 1 meaning -1) were confirmed by running it, not assumed.

**D5.7 Experiment E5.1 repeats the Phase 4 design for the Steane code, with a fully simulated point at lower p.**
Phase 4's independent arm stopped at p = 0.05; this one includes p = 0.02 with 170,000
shots so that the fully simulated check reaches further into the p² regime.

**D5.8 The five-qubit code was added to the tests after the first green run.**
It is the smallest code that is not CSS, so it exercises the general formulas. This
test was written after the implementation existed (the others were written first).

**Schedule.** Phase 5 was finished on day 1 (2026-11-11); the plan has it on day 3.

## Phase 6 (2026-11-12)

**D6.1 One circuit format for three simulators: a list of (name, targets), with "M" for a measurement.**
Why: the statevector simulator, the tableau simulator and the translation to Stim all
read the same list, so a comparison cannot be spoiled by two different descriptions
of "the same" circuit.

**D6.2 Our side of the comparison is the exact distribution of measurement records, not samples.**
`clifford.record_distribution` follows every outcome on the statevector simulator.
Why: it allows exact checks (no impossible record, every possible record seen)
alongside the sampled one. Cost: it is exponential, so circuits stop at 6 qubits.

**D6.3 Logical errors are detected in Stim with an entangled reference qubit.**
Why: Stim returns measurement results, not errors, and a single prepared state shows
only one kind of logical error. With the reference qubit one shot shows any of them,
which matches the failure definition used in Phases 4 and 5. The decoder's correction
is not applied as gates; its effect on the two final checks is computed from the table.
Alternative: two separate experiments, one per measurement basis.

**D6.4 E6.1 uses our lookup table on Stim's samples, and says so.**
The predictions are counts of that same table's failures, so the run tests the
sampling, the circuit translation and the bookkeeping, not the table.

**D6.5 E6.2 tests one record per circuit, chosen before sampling.**
Why: one count per circuit gives 300 independent tests that fit the existing pass
rule. All records of a circuit would be dependent counts. The exact checks cover the
full set of possible records.

**D6.6 The shot cap for Stim runs is 1e8 per point (it was 2e7 for NumPy sampling).**
Why: Stim sampled about a million shots of these circuits in 0.03 s, so reaching 1000
failures at p = 0.001 costs seconds.

**D6.7 The optional tableau simulator was written, after the required results were committed.**
Why: it shows how a stabilizer simulator works and brings signs back in after Phase 5
dropped them. It is written for clarity and is not used in any experiment. E6.1 and
E6.2 record commit `3534516`, which does not contain it; they do not use it.

**D6.8 Three tableau tests were written after the implementation, because the planted-bug check found a gap.**
A wrong sign rule for products starting with Y survived 276 tests. Only about 1 random
circuit in 300 exercises it. Added: the rule against Pauli products for all 16 pairs,
a 9-gate circuit found by search with a negative control, and 150 longer random
circuits in place of 30. The implementation was correct and did not change.

**D6.9 The planted-bug script now runs a module's own test file first.**
Why: with 40 bugs and a 20-second suite it had become slow. A bug its own tests miss
is still run against everything.

**Schedule.** Phase 6 was finished on day 2 (2026-11-12); the plan has it on day 3.

## Phase 7 (2026-11-12)

**D7.1 The layout is built by our own code and compared with Stim's circuit.**
Why: PLAN.md asks for Stim-generated circuits, but wrapping the generator alone would
verify nothing about what the circuit measures. `rotated_layout` gives check matrices
that Phase 5's tools can test (commutation, one stored qubit, distance), and the same
object predicts which detectors a given error fires. Alternative: trust the generator.

**D7.2 Coordinates, sides and the observable copy Stim's conventions, from memory.**
A convention cannot be derived. I wrote down what I recalled (data qubits at odd
coordinates, X-type checks on top and bottom, observable = top row, qubit number =
x + (2d+1)(y // 2)) and let the tests decide. All held on the first run.

**D7.3 A single error is put in as an error with probability 1 (`X_ERROR(1)`), at one of Stim's own noise positions.**
Why: Stim's detector sampler reports events relative to the circuit as written, so a
plain X gate is not an error. Using Stim's noise positions means the tests describe
the errors the noise model can actually produce. Alternative: simulate measurement
records and recompute the detectors ourselves.

**D7.4 Exact firing probabilities come from listing every single error (15 per CNOT), one circuit per error.**
Why: it is the definition, with no shortcut to get wrong. It costs about 2 s for
distance 5 with 3 rounds. Alternatives: use the fact that effects add (4 runs per
CNOT instead of 15), or read Stim's detector error model. The second is used only in
a test, as a cross-check; that model is introduced properly in Phase 8.

**D7.5 An experiment (E7.1) was added although PLAN.md lists none for Phase 7.**
Why: Phase 9 depends on what Stim's four noise settings do, and
`docs/noise_models.md` carried an UNVERIFIED statement about them. E7.1 samples each
setting alone and all four together. It reports detection fractions, not logical
error rates.

**D7.6 E7.1 tests one detector of each kind, each with its own sample.**
Why: detectors in the same shot are correlated, and the follow-up rule (number of 95%
misses) assumes independent points. Cost: all but one column of every sample is
thrown away, and 240 of 960 detectors are tested. Alternative: all detectors from one
sample per circuit, keeping only the Bonferroni rule.

**D7.7 For gate noise and for all four settings, E7.1's prediction is computed at run time. This is an exception to D4.6.**
There is no formula to write into the script. The enumeration is tested against the
hand formulas and against Stim's error analysis, and the script says which
predictions are formulas and which are computed.

**D7.8 The distance is searched up to d = 5 only, and for d = 5 only over X-only and Z-only strings.**
Why: the search of Phase 5 over all Pauli strings is too slow beyond 9 qubits. For a
CSS code one letter is enough (argument in the test). d = 7 would need about 16
million subsets per letter. Stim's `shortest_graphlike_error` (3, 5, 7) is recorded as
a further check and labelled as Stim's.

**D7.9 `mutation_check.py` accepts file names, to run only the bugs planted in those files.**
Why: the full check now plants 53 bugs. The full run is still done at the end of a phase.

**D7.10 Five tests were added after the experiment's code commit.**
E7.1 records commit `6728390`. The tests added later (equivalent rows and columns,
CNOT order) do not touch the library or the script.

**Schedule.** Phase 7 was finished on day 2 (2026-11-12); the plan has it on day 3.

## Phase 8 (2026-11-12)

**D8.1 Decoding is organised as "one kind of error at a time" (`decoders.Problem`), and every decoder returns a correction.**
Why: MWPM and union-find work on one letter of a CSS code. With the same input
(syndrome) and output (qubits to flip) for all three, they can be compared like for
like, and a correction can be checked directly (does it explain the syndrome, how
heavy is it). Alternative: only predicted flips of the observable, as Stim does; that
is used for Stim's route only.

**D8.2 A lookup decoder per letter was written; the full Pauli lookup of Phase 4 stays as a fourth, separate decoder.**
PLAN.md asks that "MWPM matches lookup where both apply". They both apply to one
letter at a time. For Pauli errors with Y the Phase 4 table is a different decoder
(Y counted once) and is reported as such, not forced to agree.

**D8.3 "Matches" is tested per syndrome and exhaustively, not only through sampled rates.**
For every syndrome (16 at d = 3, 4096 at d = 5, both letters): PyMatching's correction
explains the syndrome, has the lookup's weight, and has the lookup's logical effect.
A parity argument that ties can never matter was written into the test file before
anything was run.

**D8.4 The optional union-find decoder was built, in a simple form.**
All odd clusters grow together by half an edge; there is no "smallest cluster first"
rule; the peeling tree is found breadth-first, rooted at one boundary edge per
cluster. A first version rooted every boundary edge of a cluster at one shared
boundary node. It was replaced before any result was recorded, because the published
peeling rule uses one root per cluster. The choice changes the numbers: the first
version failed on 24 weight-2 errors at d = 3 (both letters) where the final one
fails on 21 (X) and 18 (Z); at d = 5 the first version disagreed with the lookup on
530 of 4096 syndromes, the final one on 692 (X) and 609 (Z). I chose by fidelity to
the published rule, not by these numbers, and did not compare the two versions'
logical error rates at d = 5.

**D8.5 Distance 5 was added to the comparison, with exact predictions.**
PLAN.md names d = 3. At d = 3 the decoders barely differ, and the per-letter lookup,
MWPM and union-find all run at d = 5. Exact failure counts there come from counting
all 2^25 error patterns by syndrome, logical parity and weight (`class_weights`),
about a second per letter.

**D8.6 E8.1 samples errors with the project's NumPy sampler, not with Stim.**
Why: the comparison with the full lookup under depolarizing noise needs the X part
and the Z part of the same shot. Stim's generated memory circuits show one basis at
a time. Stim's route has its own experiment (E8.2).

**D8.7 E8.1's pass rule is applied per series, with the 1% split over the ten series.**
Decoders in one arm see the same samples, so their points are dependent; points
within one series are independent, which the follow-up rule needs.

**D8.8 E8.2 was added: Stim's route to MWPM, run where an exact answer exists.**
Phase 9 will use circuit -> error list -> PyMatching with no exact answer to compare
with. At code capacity the answer is known.

**D8.9 Two matchers are kept apart: `MatchingDecoder` (equal weights) and `stim_matching` (weights from probabilities).**
They are different decoders. For d = 3 at code capacity they first differ at
p = 0.34 (derived by hand before running, then tested at p = 0.36).

**D8.10 The distance-3 surface code is a `StabilizerCode` with an empty encoding circuit.**
Only its algebraic methods are used (table, failure rule, exact rate). `encode()` would
not produce a code state.

**D8.11 Two tests were added after the experiments' code commit.**
E8.1 and E8.2 record commit `dbc4f1b`. The later tests pin one union-find example and
the break-even points; they do not touch the library or the scripts.

**Schedule.** Phase 8 was finished on day 2 (2026-11-12); the plan has it on day 4.

## Phase 9 (2026-11-12)

**D9.1 An exact check with noisy checks was added (E9.1): bounds from sets of faults.**
Why: Phase 9 uses circuit -> error list -> PyMatching where no formula exists, and
project-state listed "no exact answer to compare with" as a weakness. Stim's faults are
independent, so every set of at most three of them can be given to the decoder
(`decoders.fault_set_terms`, 1.7 million sets at distance 3, about 3 s). That gives a
lower and an upper bound that are 0.2% to 4% apart for p from 0.0002 to 0.001.
Alternative: only compare Sinter with our own pipeline, which shows that two programs
agree but not that either is right.

**D9.2 The sweep is sampled twice: by Sinter, and by our own seeded pipeline.**
PLAN.md asks for a Sinter sweep and, in rule 5, for a seed. Sinter 1.16.0 has no seed
argument (its source never mentions one), so a Sinter run cannot be repeated shot for
shot. The seeded sample (`threshold.seeded_sweep`) is an independent second sample of
every fit point; the two are compared point by point with Fisher's exact test.
Sinter's sample is the primary one, as PLAN.md says. Alternatives: Sinter alone, or a
custom sampler inside Sinter (its workers would still need distinct seeds).

**D9.3 Sinter is given the error list explicitly.**
By default Sinter builds it with `approximate_disjoint_errors=True` as well. For these
circuits the two lists are equal (tested), but passing ours makes Sinter's decoder the
one that `decoders.stim_matching` builds and that E8.2 and E9.1 checked.

**D9.4 Fixed number of shots per point; Sinter's `max_errors` is not used.**
Why: stopping when enough failures have been seen makes the number of shots depend on
the data, and the binomial intervals and tests assume it does not. Near the crossing a
million shots give 15,000 or more failures anyway. Cost: points at small p and large
distance have few failures; they are marked and used in no estimate.

**D9.5 A pilot (E9.2) chose the p values and fit windows, by a rule written before it ran.**
Where the curves cross was not known (the 1% recollection is UNVERIFIED). The rule is
in `scripts/phase9_pilot.py`. The pilot's counts are not used in any estimate, so the
choice of window and the estimate do not share noise. Alternative: one wide sweep with
windows chosen after looking at it.

**D9.6 Two estimators: pair crossings and a scaling fit. Both were library code before the pilot ran.**
Pair crossing: quadratic in log-log for each of two neighbouring distances, inside a
window of 15% on each side; simple, and it shows how the crossing moves with distance.
On the exact code-capacity curves of Phase 8 it is off by 1e-6 (0.001%). Scaling fit:
rate = a + b x + c x², x = (p - p_th) d^(1/nu), all distances at once; this is the
"documented fit with at least three distances" of rule 6 and the form I recall from
the literature (Wang, Harrington and Preskill 2003; UNVERIFIED reference). Its
chi-square says whether the form describes the data.

**D9.7 Per shot and per round are both analysed, and the wording of the result was fixed in advance.**
A shot has d rounds. If each round flips the stored bit with chance e, the shot fails
with (1 - (1 - 2e)^d)/2, roughly d times e. So per shot the larger code is charged for
its extra rounds, and the per-shot curves cross at a smaller p than the per-round
curves. I found this on paper while writing a test (my first version of the test
assumed both cross at the same p) and the pilot confirmed it: about 0.006 to 0.0075
per shot, 0.012 to 0.0095 per round. The script therefore states before the run:
the scaling fit (Z basis, Sinter, per shot) is reported as "the crossing of these five
curves" and is called a threshold estimate only if chi-square/dof < 2 and the two
largest pairs agree. Alternative: report one of the two definitions only.

**D9.8 Uncertainty: every count is redrawn as Binomial(shots, count/shots), 2000 times, and the whole estimate is repeated.**
95% percentile interval. A unit test checks that such intervals contain the true
crossing in at least 51 of 60 synthetic experiments; it got exactly 51, which is low
for a 95% interval, so a larger calibration was made a recorded experiment (E9.4, see
the experiment log). The interval covers sampling noise only: not the model, the
window or the set of distances.

**D9.9 The two bases are analysed separately; no combined logical error rate.**
A memory experiment in one basis sees one kind of logical error. Combining them would
need both kinds in the same shot, which Stim's generated circuits do not give.

**D9.10 Distance 11 is included.**
PLAN.md says "add 9 if affordable". The pilot rule allowed 11 at up to 150
core-seconds per million shots; it cost 134. Five distances give four pairs, which is
what shows the drift.

**D9.11 `stats.two_sample_p_value` is written with the standard library only; `threshold.py` uses SciPy.**
`stats.py` promises to use only the standard library, so Fisher's test sums the two
tails directly (checked against `scipy.stats.fisher_exact` on 200 tables).
`threshold.scaling_fit` uses `scipy.optimize.least_squares`: the first use of SciPy in
the library (it was already in `requirements.txt`).

**D9.12 The main script reads the git commit and the "dirty" flag before sampling starts.**
Earlier scripts read them at the end. During the pilot I edited library files; the
pilot would have recorded "dirty" although it ran the committed code. I set the edits
aside (`git stash`) until it finished, so its record is correct, and changed the main
script. Rule from now on: do not edit `src/` or `scripts/` while an experiment runs.

**D9.13 Two small additions were not written tests-first.**
`threshold.batch_size` (memory limit for distance 11) and the checkpoint file of
`seeded_sweep` were written together with their tests, after E9.1 and the pilot.
Neither changes what earlier runs computed (distance 3 keeps its batch size; tested).

**D9.14 E9.1's bounds are written into the script as numbers and recomputed at run time (D4.6).**
The script stops if the library no longer reproduces them.

**D9.15 The points outside the fit windows are sampled by Sinter only.**
They are for the figure and are used in no estimate.

**D9.16 The result of Phase 9 is the list of crossings, and no threshold value is claimed.**
The rule written into the main script before the run allowed the words "threshold
estimate" only if the scaling fit had chi-square/dof below 2 and the intervals of the
two largest pairs overlapped. The run gave 86 and no overlap (Z basis, Sinter, per
shot), so the rule decides: the README, the study note and the figure give the
crossings and how they move. A range "between the per-shot and per-round crossings of
the largest pair" is given only as a HYPOTHESIS. Alternative not taken: quote the
scaling fit without distance 3 (chi-square/dof 6 to 56, still not a fit), or
extrapolate the crossings in 1/d (a new estimator chosen after seeing the data).

**D9.17 The rule was written for the Z basis; the X basis is reported next to it.**
In the X basis, per shot, the intervals of the pairs 7, 9 and 9, 11 overlap. The rule
would still fail there on chi-square (41), and per round the same pairs are 0.0005
apart. This is reported in E9.3 and not used to soften D9.16.

**D9.18 The figure of E9.3 was redrawn once from the saved results.**
The legend of the crossing panel covered one data point (X basis, per round, pair
9, 11). Only the legend position changed (`--plot-only`, commit `618d76e`); the counts
and estimates are those of the run at commit `87a6b14`. Alternative: leave it, with a
point hidden in the main figure.

**D9.19 The raw counts of both samplers are kept in the repository.**
`results/phase9_threshold_sinter_raw.csv` (1.9 MB, Sinter's own save file) and
`results/phase9_threshold_seeded_raw.jsonl`. The sweep takes 93 minutes and half of it
cannot be regenerated shot for shot; with the raw files every estimate can be redone
without sampling.

**Schedule.** Phase 9 was finished on day 2 (2026-11-12); the plan has it on day 4.

## Phase 10 (2026-11-13)

**D10.1 The question of Phase 10: does correlated matching beat plain MWPM on the same shots, and is the gain caused by the link between X and Z errors?**
Why: it follows directly from Phase 9 (caveat 7 of E9.3: one decoder, without
correlations); it has a clear baseline (the Phase 9 decoder on the same shots), an
exact check at distance 3 (sets of faults, as in E9.1), and a control experiment with
a prediction that can fail (a noise model with the same error rates but no link, in
which plain MWPM must do exactly as well and correlated matching should gain nothing).
Alternatives not taken: the plan's own candidate (lookup, MWPM and union-find under a
changed noise model): our union-find and lookup work at code capacity only, so it
would repeat Phase 8 with another channel; the X-against-Z asymmetry and the
dependence on the number of rounds: no control experiment as clean.
The direction of the main effect is expected (PyMatching's documentation calls the
method more accurate), so no novelty is claimed; the plan says which parts are
"expected", which are "reproduced" and which are new to this repo only.

**D10.2 `docs/experiment_plan.md` is committed alone, before any Phase 10 code.**
The git history then shows that hypotheses, rules, shots and cuts were fixed first.
Before writing it I read only the signatures and documentation of PyMatching's
`enable_correlations` option and Sinter's list of decoders; nothing was decoded.

**D10.3 Both decoders see the same shots, and the comparison is paired.**
The test is McNemar's exact test on the shots where exactly one decoder fails, and
the main number is the ratio of failure counts with a delta-method interval. Two
independent samples would need many more shots to see the same difference.

**D10.4 The shots of part B were chosen from E9.3's plain-MWPM rates; the p values of part A come from a pilot that runs the baseline decoder only.**
No correlated failure count is looked at before the main run.

**D10.5 A wrong expectation in a test is pinned as found, with its history, and not deleted.**
My test said "one fault never fools the correlated matcher at distance 3 (expected, not
derived)". It failed on the first run (6 and 4 single faults). After checking two other
routes (one syndrome at a time; Sinter's own decoder) the test now asserts what was
found, names the library versions, and its docstring keeps the wrong expectation.
The plan got an amendment in its own commit before any experiment ran. Alternative:
quietly drop the test, which would hide the most important finding of the phase.

**D10.6 All Phase 10 tests are in one file, `tests/test_correlated.py`.**
The phase adds a little to five modules for one question; the verification plan reads
better in one place. The planted-bug check runs all tests when a module's own test
file passes, so these tests are used for all five modules.

**D10.7 New options default to the old behaviour.**
`stim_matching`, `count_stim_failures`, `fault_set_terms`, `failure_bounds` take
`correlated=False`; `threshold.task` takes `decoder="pymatching"`. Phase 9's counts
must stay reproducible: tested (`test_count_stim_failures_is_unchanged_by_default`,
`test_paired_sweep_on_the_circuit_model_reproduces_the_seeded_sweep`), and E10.1
reproduced E9.1's six bounds.

**D10.8 E10.1's bounds for the correlated decoder are computed in the run, not written into the script first.**
They are the result, not a prediction (exception to D4.6, like D7.7). Only E9.1's
numbers are constants in the script, and the run stops if they are not reproduced.

**D10.9 Two decoders on the same shots are judged as two series, each with half of the 1%** (as D8.7).
Their counts are strongly dependent, so "number of 95% misses" would be counted twice
if they were pooled.

**D10.10 Parts A and B of E10.3 are sampled in pieces of 1,000,000 shots with their own seeds; part C is not.**
One point of 100,000,000 shots on one core would take over an hour while nine cores
idle. Part C keeps E9.3's points whole, because only the same seed with the same
batches gives the same shots.

**D10.11 Budget rule: DEP was not timed, so part A is costed with CIRCUIT timings at p = 0.008.**
Written into the pilot script before it ran. A stand-in, said as such in the log.

**D10.12 The explanation of why one fault fools correlated matching is labelled HYPOTHESIS.**
It is a reading of the edges PyMatching returns in three cases, not of its source.

**D10.13 The crossings of the correlated decoder are not estimated again with new windows.**
With correlated matching the per-shot curves cross above Phase 9's windows at 5 of 6
pairs, so the pre-set rule gives "no estimate". Choosing new windows now, after seeing
the counts, would turn a planned estimate into an exploratory one, and a proper one
needs its own pilot. Reported instead: "no estimate", the rough grid crossings without
intervals, and the one estimate the rule accepts. Alternative rejected: widen the
windows and report the fits as if planned.

**D10.14 Two experiments were added after the main run (E10.4, E10.5), labelled post hoc and exploratory.**
Three things in E10.3 deserved a look: one of four comparisons with Sinter had a
p-value of 0.0089 (the pre-set rule did not ask for a follow-up); R at distance 3 in
DEP has a step; and E10.4 then showed that one sample of E10.3 was low. Each check got
its own script with rules in the docstring, committed before it ran, and each is
recorded in the plan as amendment 2. They change no verdict of E10.3. Alternative:
mention the oddities as caveats only. Rejected: both checks were cheap (3 minutes and
under a second), and "our correlated decoder is Sinter's" is a claim the phase rests on.

**D10.15 The low sample of E10.3 stays in its table.**
E10.5 found the point X basis, distance 7, p = 0.004 low by about three standard
deviations, and part B as a whole in agreement with Phase 9's independent samples.
The count is not replaced by E10.4's and the two are not pooled: E10.3's table is
what the planned run sampled. The entry of E10.5 says which point to read with care.

**D10.16 E10.5 checks part B against counts that already existed.**
E9.3 had sampled every point of part B with Sinter, 10,000,000 shots each, for its
figure. That is an independent sample of the same circuits with the same plain
decoder, so no new shots were needed. The correlated counts cannot be checked this
way; for them there are the exact bounds at distance 3 and the comparisons with
Sinter's own correlated decoder (E10.3, E10.4).

**D10.17 The figure of E10.3 was redrawn once from the saved results** (as D9.18).
The curve of distance 9 in the lower left panel rose above the last labelled tick.
One line of plotting code changed (`--plot-only`, commit `0526036`); the counts and
verdicts are those of the run at commit `9033d74`.

**D10.18 Unfinished documents were committed before E10.4 ran.**
A run records whether the tree is clean. The log entries and half of the study note
existed but were not committed, so they went in as "docs, in progress" (commit
`a8ff184`) rather than letting the run record a dirty tree or leaving them out of git.

**D10.19 E10.4 and E10.5 add no library code.**
Both scripts only call functions that already have tests and planted bugs
(`fault_set_terms`, `paired_sweep`, `compare_counts`, `summarise_comparisons`,
`evaluate_bounds`, `paired_ratio_interval`). The number of planted bugs stays 109.

**Schedule.** Phase 10 was finished on day 3 (2026-11-13); the plan has it on day 5.

## Phase 11 (2026-11-13)

**D11.1 The report is built from a template and the saved results; it is not written by hand.**
`docs/report_template.md` holds the prose with `{{placeholders}}`, `qec.report.build_context` reads
`results/` and the learning log, `scripts/build_report.py` writes `REPORT.md`, and a test fails if the
file differs from what the builder gives. Reason: a number copied by hand can drift (Phase 9's "58 of 60";
and the union-find ratio, which is 1.166 as an exact ratio and 1.146 as a ratio of sampled counts, found
while building the decoder table). Alternative: a hand-written report with numbers pasted from output.
Rejected: it repeats the slip the project has already made once.

**D11.2 The builder is library code (`qec.report`), the script is thin.**
So that its functions can be tested on made-up data and given planted bugs, like every other module.
The tests of the real files are skipped where the files are absent (the planted-bug runner copies only
`src/` and `tests/`).

**D11.3 Two tables of the report are cross-checked against tables made earlier by other code.**
The table of R must appear line for line in `logs/experiment_log.md` (generated in Phase 10 by a
throwaway script), the crossing table must equal the one typed into `docs/study/phase9.md` in Phase 9. Two
independent routes to the same numbers; a disagreement would show a bug in one of them.

**D11.4 The milestone table covers Phases 0 to 10, not 11.**
The report cannot attest its own milestone, and adding the Phase 11 entry to the log would otherwise change
the report. The status of Phase 11 is in `logs/learning_log.md`.

**D11.5 No count of tests or planted bugs in the report.**
They change in every phase and would go stale. The README keeps the count of planted bugs (updated at each phase end); the learning log has the real output.

**D11.6 One reproduce script with two tiers; quick is the default.**
Quick: tests, every experiment of a few minutes run again, the two long sweeps (E9.3, 93 minutes; E10.3, 80 minutes) and
the pilots only redrawn or printed from their saved results. Full: those sampled again (about three hours).
`--mutation` adds the planted-bug check. Alternative: always run everything. Rejected: nobody would run it.

**D11.7 A reproduction writes only into its own folder (default `scratch/reproduced`), and refuses the repository's folders.**
The committed results are the record of what ran at which commit. A reproduction that overwrote them would make
them "whatever ran last". `check_output_dir` refuses `results/`, `figures/`, `src/`, `tests/`, `scripts/`, `docs/`, `logs/`,
`notebooks/` and the repository itself.

**D11.8 Steps with a seed are judged on their CSV (see D11.15 for how); steps that use Sinter by their own pass rule.**
Timing columns (names containing "seconds") are ignored. When a CSV differs, the report names the columns. Alternative for Sinter steps:
a Fisher test of every row against the saved one. Rejected: each script already compares its sample with an exact
prediction under a rule written beforehand; a second family of tests would be a second set of limits.

**D11.9 E10.3 to E10.5 read earlier results from `results/`, not from the output folder.**
A truly from-scratch reproduction in a clean folder would need an `--inputs-dir` option on three scripts whose results
are already recorded at their commits. I did not change them; the report says so. In the full tier, E10.3 therefore
compares with the committed E9.3 raw counts, which is the check it was designed to make.

**D11.10 A second notebook instead of a longer first one.**
`demo_mvp.ipynb` was saved and tested at the end of Phase 4. `demo_surface_code.ipynb` covers Phases 5 to 10: small live computations
(seeds fixed, a few seconds) and the saved results of the long experiments shown from `results/` by the same functions the
report uses. Saved figures are linked, not embedded (a notebook with the figures embedded would be several megabytes).

**D11.11 The README lost its per-phase result paragraphs.**
They carried numbers typed in earlier phases, and the report now holds the results with numbers built from the data. The README
keeps qualitative statements and points to the report. The old text is in git history (commit `c50dd23`).

**D11.12 The report is in my voice ("I" = Claude Code), the README in Kshitij's.**
`PLAN.md` wants the README to say "not my claimed research" in his voice; the report would be confusing if it switched person.
The report says "not claimed as research" and names who wrote it.

**D11.13 The arXiv identifiers were checked against the arXiv listings; the papers were not read.**
Nine identifiers (title, authors and year matched what I recalled), and PyMatching 2.4.0's own docstring was searched locally: it cites
arXiv:1310.0863 for correlated matching. The report says what was checked and what not. The "around 1%" figure, the scaling formula and the journal references
for the binomial intervals stay UNVERIFIED. Searching for them is a task for Kshitij (PLAN.md says he will check the 1%).

**D11.14 `compare_csv` names the columns that differ.**
Added after the tests of the first version, before the first real reproduction: if a seeded step comes back "UNEXPECTED DIFFERENCE", which columns changed
is the first thing needed to find out why.

**D11.15 The judge accepts floats that differ in their last digits; this was decided after the first real reproduction.**
The first version compared text exactly. The first reproduction (commit `5309f68`, clean tree) reported "UNEXPECTED DIFFERENCE" for Phase 1:
every count, rate and interval was identical, but the exact prediction (`formula`), `expected_failures` and `p_value` differed in the 11th digit
and beyond. Cause, checked in the git history: Phase 3 (`4abdf21`) made the binomial tails more accurate after Phase 1's results had been saved (`7883653`).
Change: integer and text cells must be identical, float cells may differ by a relative 1e-6, and such a step is "agrees to rounding", with the columns named.
This tolerance was chosen *after* seeing the result; it is not a rule that was fixed beforehand, and the log says so. Alternatives: regenerate the saved Phase 1 files
(rejected: it would rewrite a record of what was run at an earlier commit), or leave the strict comparison and accept a permanent false alarm
(rejected: a check that always fails is not read). The first run's report is kept in the learning log.

**D11.16 A reproduction clears the raw-count files of an earlier one before a "run" step.**
Found by reading the code while the first reproduction ran, not by a failure: `phase9_threshold.py` and `phase10_compare.py` refuse to start if their raw-count file
exists, so a second full-tier reproduction into the same folder would have stopped there. `stale_files` lists every file of the step's experiment in the output folder.
Tested; the full tier itself was not run.

**Schedule.** Phase 11 was finished on day 3 (2026-11-13); the plan has it on day 5.
