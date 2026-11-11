# PLAN.md: QEC prototype build (instructions for Claude Code)

## Context
I'm Kshitij, a first-year CS student. This repo (qec-project) is a PROTOTYPE of the
project "QEC: From Basic Codes to Surface-Code Simulation and Decoder Comparison".
It is built mostly by you under my direction, so it can be demoed (e.g. at the Claude
Builder Club) and then studied properly by me later. It is NOT my claimed research
and must say so in the README.
First read CLAUDE.md, README.md, logs/, tests/ and git log. Build on what exists
(e.g. the Hadamard-twice-is-identity test); don't redo it.

## Mode
This overrides my usual "teach first / hints only" rule. Implement fully, but:
- Decide yourself; don't ask me questions unless truly blocked. Log each
  non-obvious decision in logs/decisions.md (what, why, alternative).
- After each phase: commit, write the study note (below), append to logs/learning_log.md,
  then STOP and tell me what to run next.

## Tiers (if time runs short, protect them in this order)
MVP = Phases 0-4. Target = Phases 5-9. Stretch = Phases 10-11.
The repo must be demoable after every phase. Never leave main broken.

## Environment
- Python venv in .venv (gitignored), pinned requirements.txt (record versions).
- NumPy, Matplotlib, pytest, Stim, PyMatching, Sinter. Qiskit only in Phase 4 as an
  optional cross-check; say when and why you use it, and skip it if the install is
  heavy or flaky.
- Layout: src/qec/ (library), tests/, notebooks/, logs/, docs/, results/ (raw data +
  JSON metadata), figures/. scratch/ stays gitignored.

## Honesty rules (non-negotiable)
1. Never claim code was run, or tests pass, unless you ran it and saw the output.
   Paste the real pytest summary into the phase log.
2. Tests first: write the verification plan and tests (analytic result, hand-computed
   case, or cross-check against Stim/PyMatching) BEFORE the implementation.
3. Label every claim in docs and logs: ESTABLISHED / DERIVED / SIMULATED / HYPOTHESIS /
   UNVERIFIED. Never invent papers, numbers, formulas, API behaviour or citations.
   Give DOI/arXiv IDs only if sure, and tell me to verify them. Numbers recalled from
   literature are UNVERIFIED until checked.
4. These are simulations, never hardware results.
5. Every logical-error result states: code distance, rounds, noise model, decoder,
   shots, failures, uncertainty (binomial/Wilson interval), per-shot or per-round,
   seed, library versions, git commit.
6. Never declare a threshold from an eyeballed plot. Estimate the crossing by a
   documented fit with a bootstrap or similar uncertainty, using at least 3 distances
   (d = 3, 5, 7; add 9 if affordable) and enough shots that curves are not noise
   (target >= 1000 failures per point near threshold, or say why not).
7. If a test fails or an assumption is unresolved, mark the milestone INCOMPLETE in the
   log. Do not paper over it.
8. Point out weak baselines, unfair comparisons and too-few-shot results yourself.

## Per-phase deliverables
Each phase produces: code in src/qec/, tests, a short docs/study/phaseN.md for me
(prerequisites, plain-language concept, one worked example, 3 questions to check my
understanding, common pitfalls), a learning-log entry (learned / verified / unclear /
next step), and one commit with a clear message.

## Phases and exit criteria
Phase 0: Foundations
 GF(2) linear algebra (rank, rref, nullspace, solve, products) + probability helpers
 (binomial/Wilson CIs). Tests vs hand-computed cases and numpy over integers mod 2.
 Exit: pytest green, CI-interval tests pass.
Phase 1: Classical error correction
 Repetition code and Hamming(7,4) with syndrome decoding. Monte Carlo logical error
 rate vs the analytic formula for majority vote. Exit: simulated and analytic agree
 within the stated uncertainty across a range of p.
Phase 2: Quantum basics in NumPy
 Statevector simulator: gates (H, X, Y, Z, S, T, CNOT), tensor products, measurement,
 Pauli algebra. Tests: H^2 = I, Bell state, Pauli anticommutation, norm preservation.
 Exit: all tests green.
Phase 3: Noise models
 Bit-flip/depolarizing channels in NumPy. Written definitions of code-capacity,
 phenomenological and circuit-level noise, saying which phase uses which.
 Exit: sampled channel statistics match theory.
Phase 4: First quantum codes
 3-qubit bit-flip and Shor 9-qubit code in NumPy. Verify logical error 3p^2 - 2p^3
 for the 3-qubit code (DERIVED, then SIMULATED). Shor code corrects every single-qubit
 Pauli error (exhaustive test). Optional Qiskit cross-check of the 3-qubit circuit.
 Exit: MVP complete; the demo notebook runs end to end.
Phase 5: Stabilizer formalism and CSS
 Check-matrix representation, commutation tests via GF(2), Steane [[7,1,3]] code.
 Introduce Stim; cross-check own results on small circuits. Exit: stabilizers commute,
 logicals commute with stabilizers, Steane corrects all single-qubit errors.
Phase 6: Stabilizer simulation
 Stim sampling for the earlier codes; compare against the NumPy simulator on small
 random Clifford circuits (own tableau simulator optional). Exit: agreement checks pass.
Phase 7: Surface code
 Stim-generated rotated surface-code memory circuits. Verify: noiseless run gives zero
 detection events; detector and qubit counts match the expected formulas for d = 3, 5,
 7 (derive the formulas first). Explain the layout in the study note.
Phase 8: Decoders
 Lookup-table decoder (d = 3, code capacity) vs PyMatching MWPM. Optional simple
 union-find, validated on all errors of weight <= (d-1)/2. Fair comparison: same
 samples, same shots. Exit: MWPM matches lookup where both apply.
Phase 9: Threshold experiments
 Sinter sweep over d and p, rounds = d, circuit-level depolarizing noise, MWPM.
 Raw data to results/ with metadata. Plot with error bars, estimate crossing with
 uncertainty per rule 6, state per-shot vs per-round. Compare against my recollection
 that circuit-level surface-code thresholds are around 1% (UNVERIFIED, I'll check it).
Phase 10: One original question (write it down BEFORE running anything)
 docs/experiment_plan.md with: hypothesis, baseline, variables, noise model, decoder,
 metric, uncertainty plan. Candidate: decoder comparison (MWPM vs union-find vs
 lookup) under a changed noise model. Do not promise novelty. Distinguish
 "reproduced" from "new". Negative results are fine.
Phase 11: Write-up and repo
 REPORT.md (method, results, limitations), README with a quickstart and "AI-built
 prototype" disclosure, a reproduce-everything script, a demo notebook, and a
 limitations list including every INCOMPLETE milestone.

## Time plan (about 5 days; adjust and log if behind)
Day 1: Phases 0-2. Day 2: Phases 3-4. Day 3: Phases 5-7. Day 4: Phases 8-9.
Day 5: Phases 10-11 and polish. Long simulations run in the background with
checkpointed results; don't block the session on them.

## Efficiency (my usage limit is finite)
Keep chat output concise. Don't re-read files unnecessarily. Prefer small, targeted
test runs while developing and one full run at each phase end.
