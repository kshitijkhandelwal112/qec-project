# Open questions, unresolved checks and known issues

*Living document. Add to it whenever something cannot be verified or looks contradictory. Each item says
what is open, why it matters, and who can close it.*

## A. Items you (the student) should verify yourself

| # | Item | Where used | How to close it |
|---|---|---|---|
| A1 | "Circuit-level surface-code thresholds are around 1%" | `PLAN.md`, `REPORT.md` §4.3, project explanation §4.1 | Find a primary source (e.g. the papers listed in `REPORT.md` §8; read the relevant section, not just the abstract); record the noise model and decoder it assumes |
| A2 | Recalled thresholds: ~10% code capacity, ~3% phenomenological, 0.5–1% circuit level | `docs/noise_models.md` | Same; note that the numbers depend on the noise model's conventions |
| A3 | Scaling-fit formula $a + bx + cx^2$, $x = (p - p_{th})d^{1/\nu}$, attributed to Wang, Harrington and Preskill 2003 | Phase 9 | Read arXiv:quant-ph/0207088 and check the form |
| A4 | What arXiv:1310.0863 (Fowler 2013) describes, and whether PyMatching's `enable_correlations` implements it | Phase 10 | Read the paper and PyMatching's documentation/source |
| A5 | Whether Phase 10's effects (size of $R$, the $d = 3$ exception, the TWIN control) are published | Phase 10 | Literature search; never claim novelty before this |
| A6 | Journal references for Wilson (1927), Clopper–Pearson (1934), Brown–Cai–DasGupta (2001), Hamming (1950), Shannon (1948) | Chapters 1, 2, 4 | **Closed (session 3):** all five verified against publisher/library records; full details in the bibliography |
| A7 | Textbook section numbers cited from memory (e.g. Nielsen & Chuang §10.4.1) | Chapters 2, 4 | Check against the book |
| A8 | Stim's authorship/affiliation remark in the 2-minute pitch | Project explanation §7.3 | **Closed (session 3):** the Stim paper (Quantum 5, 497, 2021) has one author, affiliation Google Inc., Santa Barbara; the remark was rewritten accordingly |
| A9 | Gottesman's thesis identifier arXiv:quant-ph/9705052, and Nielsen & Chuang chapter locations for Pauli matrices / stabilizers | Chapter 6 §K | **Partly closed (session 3):** the thesis identifier is verified (arXiv and Caltech records). N&C: a course handout places the basic codes and QEC conditions in §10.1–10.4 and stabilizers in §10.5; exact subsection and theorem numbers remain for you to check in the book |
| A10 | "A badly chosen CNOT order can reduce the circuit's fault distance below $d$; Stim's generated rotated circuits preserve it" | Chapter 2 §D.5 | **Closed (session 3), SIMULATED with Stim's own searches:** Stim's circuits have fault distance $d$ for $d = 3, 5, 7$, both bases (hyperedges included for $d = 3, 5$); re-ordering the CNOT layers so that hooks lie along a logical operator gives $(d+1)/2$. `docs/learning_companion/verification/investigate_a10_cnot_order.py` (82 checks). The literature references for the idea are still to be added in Chapter 16 |
| A11 | Knill–Laflamme citation: the APS record is *Phys. Rev. A* 55, 900 (1997), but the arXiv page of quant-ph/9604034 gives the journal reference "Phys.Rev.Lett.84:2525-2528,2000" | Chapter 9 §K, bibliography | Open. Probably an arXiv metadata error (the PRL record was not checked), but do not assume it: compare the arXiv text with the PRA paper, and look up PRL 84, 2525 |
| A13 | Content claims of Chapters 16–17's citations: that Dennis et al. (2002) contains repeated syndrome measurement and the space-time picture in the form used; that Tomita–Svore (2014) discusses the hook-avoiding CNOT order; that Bombín–Martin-Delgado's "optimal $n/d^2 = 1$" planar layout is the rotated code; the parallel Freedman–Meyer work | Chapter 16 §D.1, §K; Chapter 17 §D.1, §K | Read the papers. Nothing in the chapters depends on these: every technical statement is checked by the companion's own scripts |
| A14 | Content claims of Chapters 18–19's citations and recalled facts: blossom running time $O(n^3)$; Sparse Blossom's sub-microsecond speed (abstract); Delfosse–Nickerson's $O(n\alpha(n))$ and weighted growth (abstract); efficient exact maximum-likelihood decoding (Bravyi–Suchara–Vargo); PyMatching's fault-id tracking; "about 1 µs per round" for real-time decoding | Chapter 18 §D.2; Chapter 19 §D.3–D.5, §D.7 | Read the sources. The chapters' own numbers rest on the companion's scripts, not on these claims |
| A12 | Content claims for verified citations: e.g. that Peres (1985) contains the quantum repetition idea; that Bonferroni (1936) is the right attribution | Chapter 8 §K, Chapter 10 §K | Read the sources; the citations themselves are verified where the bibliography says so **Session 10:** the Bonferroni (1936) citation is now verified (S10, via encyclopedia records); who first used the inequality as a multiple-testing correction is still recalled. Fisher (1922) added: citation verified, that the exact test is in this paper is recalled |
| A17 | Recalled claims of Chapters 25–27: that "reproduce" and "replicate" are used the other way round in some fields; mutation testing and the plan-design principles as standard software/statistics practice; that commit timestamps give no outside proof of time (true of git, but no source cited) | Chapter 26 §D.1, §K; Chapter 27 §K | Find one standard reference for each (e.g. a reproducibility glossary, a mutation-testing survey) or keep them labelled recalled |
| A16 | Content and recalled claims of Chapters 22–24: that finite-size scaling analyses usually add correction terms for small $d$ (Chapter 23 §D.5); that PyMatching's `enable_correlations` performs the two-pass procedure of Chapter 24 §D.2 (the study note's description; see A4); that Knill–Laflamme–Zurek and Kitaev gave independent threshold proofs; the journal version of Wang–Harrington–Preskill (*Annals of Physics* 303, 31) | Chapter 22 §K, Chapter 23 §D.5, Chapter 24 §D.2 | Read the sources; for A3, read Wang–Harrington–Preskill and check the scaling form |
| A15 | Content claims of Chapters 20–21: the list of what the noise models omit (leakage, coherent errors, crosstalk, drift) is recalled with no specific source; that Brown–Cai–DasGupta (2001) discuss the oscillating coverage of Wilson's interval; that Fowler et al. (2012) and Dennis et al. (2002) describe circuit-level and phenomenological noise in the form used | Chapter 20 §D.6, §K; Chapter 21 §D.2, §K | Read the sources; for D.6, find a review of hardware noise in surface-code experiments |

## B. Questions about the repository that the companion could not settle

| # | Question | Status |
|---|---|---|
| B1 | Why does the X-basis experiment fail more often and cross at lower $p$ than the Z basis? | HYPOTHESIS in the repo (extra H gates); untested |
| B2 | Why does PyMatching's correlated decoder fail on 6 single faults at $d = 3$? | HYPOTHESIS in the repo; would need reading PyMatching's algorithm |
| B3 | How fast does $R$ grow with $d$; is $\ln R$ roughly linear in $d$? | HYPOTHESIS (project explanation §4.2, Level 3); untested |
| B4 | Do the Phase 9 crossings depend on the number of rounds? | Not studied (rounds = $d$ fixed) |
| B5 | Is there an independent check of the decoding pipeline at $d \ge 5$ under circuit noise? | None exists; only two samplers with the same decoder |
| B6 | Does the full reproduction tier work end to end? | Never run (about 3.5 h) |
| B7 | `StabilizerCode`'s lookup table breaks ties by listing order (I < X < Y < Z, qubit 0 most significant), not by the noise model. Harmless for the repository's codes under depolarizing noise, but a phase-flip code built with it gets a Y-table and fails on every phase flip ($P_L = 0.271$ at $p = 0.1$) | Found in session 3 (Chapter 9 §D.1 box; Exercises 8.13, 9.13). Not a bug in any reported result; a limitation of the class. A noise-aware table is a possible contribution (proposal only) |
| B8 | Which simplification of the repository's union-find (growing all odd clusters at once, or peeling from the first boundary edge) causes its extra failures (21 vs 18 at $d = 3$, 473 vs 292 at $d = 5$)? The $A, C, D$ trace points at the peeling root | Open; Chapter 19 Exercise 19.12 sets it up. Would need a modified copy outside `src/` |
| B9 | Is maximum-likelihood decoding *exactly* equal to minimum weight for the $d = 3$ surface code under bit flips for every $p < \frac12$? Checked on a grid of 99 values only (Chapter 18 §D.2) | Open; a proof would compare the two class enumerators syndrome by syndrome |

## C. Documentation issues found (proposed fixes, not applied)

See `../00_project_explained/01_repository_audit.md`, section 5: four stale statements in `project-state.md`
(CLAUDE.md "does not exist"; "nothing has been pushed"; the name in `PLAN.md`; `enable_correlations` "seen in
the signature only") and one qualification missing in `README.md` ("tested at d = 3 and 5"). Per the master
prompt, these are proposals; tell Claude if you want them applied.

Session 3 adds three proposals (none applied):
1. `docs/study/phase4.md`, Shor weight-2 table, row "different blocks, one Z, one X or Y: 108, 54": the reason "two
   different errors share each syndrome" is loose. Precisely, the 108 errors form 18 groups of six sharing a
   syndrome, each group two stabilizer-equivalent triples differing by a logical operator; the table corrects one
   triple. The count 54 is right (Chapter 9 §D.7).
2. `docs/study/phase7.md` says the CNOT-order reasoning is "recalled from the literature, UNVERIFIED by us". The
   companion's A10 investigation now supports it with Stim's own searches; the study note could cite that check.
3. `docs/study/phase4.md` side remark "a decoder that handles bit flips and phase flips separately would fail on 144":
   confirmed by two implementations (Chapter 9 §D.7 ⭑); it could be marked as checked.

Session 4 adds four proposals. **None is applied; items 4–5 concern `docs/study/phase5.md` and wait for the student's
permission (requested again in session 4b).**
4. `docs/study/phase5.md`, side remark on the Steane code ("a decoder that treats bit flips and phase flips separately also
   fails on exactly 147 weight-2 errors", labelled "DERIVED by hand only"): already confirmed by
   `tests/test_decoders.py::test_separate_decoding_of_the_shor_and_steane_codes`, and by the companion's own implementation,
   which also finds the same failing counts as the joint table at *every* weight (Chapter 13 §D.5; explained in session 4b by
   equal coset weight enumerators, see D8). The label could be updated to "confirmed by enumeration".
5. `docs/study/phase5.md`, the weight-2 table's "mixed" row: the reason can be made precise. The 126 mixed errors form 42
   triples $X_iZ_j$, $Y_iZ_\ell$, $X_\ell Y_j$ (with $\{i,j,\ell\}$ a weight-3 Hamming codeword) that share a syndrome and differ by
   logical operators (Chapter 13 §D.5). The note's count and reason are right; this only names the triples.
6. `logs/experiment_log.md`, entry E6.2: "7 circuits have a single possible record" should read 13. In 6 of the 13 the stored
   probability of the only record is $0.99999999999999xx$ (floating-point rounding), so the summary in
   `results/phase6_random_clifford.json` counts 293 "points with random outcome" instead of 287, 14.65 expected misses instead
   of 14.35, and a chance of $\ge 14$ misses of 0.607 instead of 0.576. Verdict and follow-up decision unchanged (Chapter 14 §D.7,
   `verify_ch14.py`). A results file must not be edited after the fact; the proposal is a note in the log, not a change to the JSON.
7. `src/qec/experiment.py`, `summarise`: points are classed as random by `0.0 < row["expected"] < 1.0` with no tolerance, which
   caused item 6. A tolerance (e.g. `1e-12 < expected < 1 - 1e-12`) would fix it for future runs. This is a change to the scientific
   implementation and needs the student's permission and a test written first; it would not change any reported verdict.

Session 5 adds two proposals for `docs/study/phase7.md`. **None is applied.**
8. *The "unexplained" part of the $X$/$Z$ firing gap.* The note says $X$-type square detectors fire more often than $Z$-type ones, attributes $4\times2p/3 \approx 0.0027$ of the
   0.0037 gap (gates only, $p = 0.001$, $d = 5$) to the two extra $H$ gates, and leaves the rest unexplained. Chapter 17 §D.6 (SIMULATED, first-order enumeration with the
   repository's own `surface` functions, `verify_ch17.py`) finds that the compared detectors $X(4,2)$ and $Z(2,2)$ are in different positions. Their own-CNOT terms are equal
   ($64\,p/15$), but the neighbouring-CNOT terms are $88$ vs $72\,p/15$; the difference, $16\,p/15 = 0.00107$, is the unexplained part. For two checks in equivalent positions
   (interior of $d = 7$, or the $d = 3$ pair) the whole first-order gap is the $H$ term. Proposed wording: "the rest is a position effect: $(4,2)$ has more neighbouring checks of
   its own type than $(2,2)$". The reason "diagonal neighbours of the same type" is the companion's reading, not yet decomposed fault by fault (Exercise 17.12).
9. *Distance for $d \ge 7$.* The note says "For $d = 7$ our own search was not run". Chapter 16 §D.5 gives a short proof that the distance is $d$ for every odd $d$ (a $Z$-type logical
   must meet every column, because each column is equivalent to $\bar X$; the repository's tests check that equivalence). The note could cite it.

Session 6 adds three proposals. **None is applied.**
10. `docs/study/phase8.md` cites PyMatching, Sparse Blossom and Delfosse–Nickerson as "recalled and to be verified". The companion verified them: Sparse Blossom is
    *Quantum* 9, 1600 (2025); Delfosse–Nickerson is *Quantum* 5, 595 (2021); Higgott's PyMatching paper has no journal version found (bibliography). The note could cite
    the journal versions.
11. `docs/study/phase8.md`, pitfall "Minimum weight is not most likely class … None of ours does that": correct, and it can now be quantified (Chapter 18 §D.2,
    `verify_ch18.py`). For $d = 3$ under bit flips the two coincide on all 16 syndromes for every $p$ tested (0.005–0.495). For $d = 5$ they first differ at $p = 0.0264$; at
    $p = 0.1$ the optimal decoder fails $1.2390\times10^{-1}$ against $1.2442\times10^{-1}$ (ratio 1.004), at $p = 0.2$ ratio 1.012.
12. `src/qec/decoders.py`, `break_even(rate, low=1e-6, high=0.5)`: for any one-letter code-capacity rate, rate(0.5) = 0.5 exactly (Theorem 18.1: every decoder fails on half the
    patterns, and at $p = \frac12$ all patterns are equally likely). So the default `high=0.5` always raises "no crossing", and the repository's own test passes `high=0.4`. A
    docstring note (or a default below 0.5) would prevent the trap the companion fell into. This is a change to the scientific implementation: it needs the student's permission
    and a test written first; no reported number would change.

13. `scripts/phase3_calibration.py` (docstring, "about 2% of the time over all nine checks") and `logs/experiment_log.md` E3.2 ("False alarm" row): the false-alarm
    rate of E3.2's rule for three correct samplers is about **1.1%**, not 2%. Union bound with normal/chi-square/binomial tails: per sampler $3.5\times10^{-4}$
    (mean z) + $1.6\times10^{-3}$ (mean z²) + $1.8\times10^{-3}$ (misses); times 3 = 1.13%. A simulation of 6,000 complete calibrations with exact binomial counts
    gives 67/6000 = 1.12% (95% interval 0.88%–1.42%) (`verify_ch21.py`, Chapter 21 §D.7). "About 2%" is conservative; the verdict CALIBRATED is unaffected.
    **Applied (session 11, 2026-11-26, at the student's request):** a dated correction note was added below the plan in the docstring of
    `scripts/phase3_calibration.py` and below the plan table of E3.2 in `logs/experiment_log.md`. The original wording is kept word for word, both notes say they
    were written after the experiment, and no result, verdict or code changed (the script's code is identical apart from its docstring, checked by comparing the
    parsed code; `pytest -q` 716 passed).
14. Same docstring ("mean z^2 would be about 8 standard deviations above the limit") and log ("Power" row): with $\sigma = \sqrt{2/2000} = 0.0316$, 1.27 is 8.5σ
    above **1.0** but 5.4σ above the **limit 1.1** (4.2σ with an over-dispersed sampler's larger spread). Detection is still essentially certain, so the power
    conclusion stands; only "above the limit" is inexact (`verify_ch21.py`, Chapter 21 §D.7). **Applied (session 11)** in the same two notes as item 13.
15. `docs/noise_models.md` ("DERIVED and tested: the fired Z-type detectors together with the logical outcome have the same probabilities in both models"): correct.
    The companion adds the mechanism-level reason (Chapter 20 Theorem 20.1): Stim represents `DEPOLARIZE1(p)` by three independent mechanisms with
    $3q_1(1-q_1) = p$, so DEP's X-part edges have probability exactly $2p/3$ and plain matching's Z-type graph is identical in DEP and TWIN (40 equal edges; identical
    predictions on 20,000 shots; plain DEP vs plain TWIN counts in E10.3 agree, smallest Fisher p 0.021 of 18). An optional one-sentence addition; nothing is wrong.

16. `docs/study/phase10.md`, worked example 3 ("Six of the 219 single faults do this in the Z basis"): the example fault flips the observable and correlated matching
    misses it. Of the six single faults that fool correlated matching ($d = 3$, $Z$, $p = 0.001$), only **one** flips the observable. On the other **five**, correlated
    matching predicts a flip that did not happen (a false alarm), so "do this" describes only one of them. Shapes (#Z-type, #X-type detectors, flips): (1,2,True), (1,2,False),
    4 × (2,2,False) (`verify_ch24.py`; Chapter 24 §D.2, computed, not predicted). Nothing is wrong in the numbers; the sentence could say "fool correlated matching, one
    of them in this way". Optional wording change; no result changes.

*Session 12 (Chapters 25–27 and the Volume III review): no new documentation errors were found in the repository. Two observations are recorded in the chapters
rather than as proposals, because nothing in the repository is wrong:*
- H4's rule uses $d = 3$ as its baseline, exactly where single faults make correlated matching anomalously bad. Re-checked with $d = 5$ (and $d = 7$) as the baseline,
  the conclusion holds at 8 of 8 (6 of 6) (Chapter 25 §D.2).
- The dirty flag covers `src/`, `scripts/` and `pyproject.toml` only (Chapter 26 §D.2). This is consistent with the docstring of `provenance.git_is_dirty`.

## D. Companion-internal issues

| # | Issue | Status |
|---|---|---|
| D1 | No LaTeX engine installed, so PDFs with rendered mathematics cannot be built yet | **Closed (2026-11-25):** Tectonic installed with the student's permission; Volume I PDF built and checked (`docs/learning_companion/build/README.md`) |
| D2 | Chapter numbers in the audit and project explanation refer to the syllabus v1; if the syllabus changes, update the references | Watch. **Session 14:** every chapter reference in the audit and project explanation resolves (`docs/learning_companion/verification/qc_integration.py`) |
| D3 | The QFF mapping judged Optional/Skip sections from headings and keyword searches, not full reading | Acceptable for planning; revise if you find a skipped section is needed |
| D4 | Numbering and notation: from Chapter 6 on, qubit subscripts start at 0 as in the repository ($Z_0Z_1$ = `ZZI`). Chapter 2 numbers *classical* bits 1–3, and solution 5.2 says "qubits 1 and 2". Chapter 9 numbers the Shor code's *blocks* 1–3 (now stated explicitly there). Chapter 1 writes the logical failure probability $p_L$, later chapters $P_L$ (now noted in the glossary) | Harmless but inconsistent; harmonise at final integration (Stage 8) if it confuses you. **Session 14:** left unchanged in the chapters (harmonising edits chapter sources: your decision); explained in the glossary and in `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` §H. The project explanation's and the roadmap's 1-based three-qubit checks were renumbered from 0. **Session 15 (student's decision: keep the conventions, explain them where they occur):** Chapter 1 now says that later chapters write $P_L$; Chapter 2 §D.7 has a numbering note (bits 1–3; NumPy column 0 is bit 1; 0-based from Chapter 6); solution 5.2 says "the first two qubits". No convention changed |
| D5 | Section numbering: the syllabus outlines number sections 6.1, 6.2, …, while chapters use A–K with D.1, D.2, … for the theory. Chapters 8–10 use D.k = syllabus k (stated at the top of each), so references such as "Chapter 9 §9.6" resolve to §D.6. For Chapters 1–7 the two numberings differ; the one syllabus-style reference found ("Chapter 4 §4.4" in Chapter 6) was corrected to §D.3 in session 3. `verification/qc_volume1.py` now checks all "Chapter N §D.k" references | Mostly resolved; renumbering is still an option at Stage 8. **Session 14:** checked across all companion files, not only chapters: Chapters 5–27 use D.k = syllabus k; the only syllabus-style references into Chapters 1–4 outside historical records were two in the QFF mapping (fixed, D14) |
| D6 | External review (2026-11-25) corrections applied in session 2: Ch 2 §D.5 (repetition-code exponent is not a proof of surface-code scaling; depends on noise model, decoder, fault mechanisms) and Ch 5 §D.6 (eight non-zero amplitudes only when $\alpha\beta \ne 0$). A matching one-sentence caveat was added to the project explanation §4.1 | Closed |
| D7 | Volume II PDF not built yet. The Volume I pipeline (`docs/learning_companion/build/volume1/`) is volume-specific | **Closed (session 7, 2026-11-26):** built with `docs/learning_companion/build/volume2/build_volume2.py` (copy-and-adapt, Volume I untouched) and checked with `check_volume2_pdf.py`: no HARD problems; see `docs/learning_companion/build/README.md` |
| D8 | Chapter 13 §D.5: joint and separate decoding of the Steane code give identical failing counts at every weight | **Closed (session 4b), by exhaustive enumeration** (`docs/learning_companion/verification/investigate_d8_steane_decoders.py`, 19 checks): the decoders disagree on 3,584 errors (1,792 each way), but in each of the 28 syndromes where they choose different logical classes, the two cosets have identical weight enumerators (three of four classes tie in every mixed syndrome), so the counts by weight must agree. Both decoders pick a most-likely class at all five tested $p$ (code-capacity depolarizing); under a biased channel the tie breaks (joint 0.1227 vs separate 0.1160 at $P(X)=0.08$, $P(Y)=P(Z)=0.01$). Not a new result: equal performance of decoders that differ only in tie-breaking is elementary. **Note:** the figure "11,638 errors" quoted in the session-4b request matches no quantity in the data or the companion (16,384 errors; 12,288 failures per decoder; 10,496 both; 1,792 each way; 3,584 disagreements; 2,304 neither) |
| D9 | Overfull boxes in the Volume II smoke tests (482) were not assessed | **Closed (session 7):** the 482 came from the scratchpad smoke test, which skipped the pipeline's code-block sizing and inline-code breaks; the real build had 38, and after build-level fixes (content-based table widths, ragged code breaks) 1 (4.6 pt). Remaining cosmetic issue: 9 of 38 code blocks at 6 pt or smaller |
| D10 | Volume I PDF: (a) lists written directly under a line of text are merged into the paragraph (12 places); (b) "How to use this volume" is numbered 1, like Chapter 1 (the build README's "front matter numbered i, ii" holds only for cover and contents). Found while building Volume II | **Closed (session 15, approved by the student):** both rules ported to `docs/learning_companion/build/volume1/build_volume1.py` (transformation 8); 41 lists fixed (the "12" above was an undercount); front matter now numbered viii; Volume I rebuilt, `check_volume1_pdf.py`: no HARD problems (`docs/learning_companion/build/README.md`, last section) |
| D11 | All three PDFs are older than the current glossary and bibliography (Appendices B and C): Volume I and II were built before later glossary/bibliography edits, and session 14 changed the glossary again (one duplicate entry merged). No chapter source changed after its PDF was built | **Closed (session 15):** all three PDFs rebuilt after D10 and the session-15 source notes; every checker: no HARD problems (204, 192 and 143 pages) |
| D12 | The syllabus's dependency graph and its two shortcuts were planned before the chapters existed. The chapters' own prerequisite tables show that Chapter 26 needs Chapters 21, 23 and 25 (not an early "statistics track"), that only Chapter 21 §D.1–D.7 can be read early, and that Chapters 15–17 use Chapter 14 §D.2 and §D.5–D.7 | **Closed (session 14):** dated correction note under the graph in `docs/learning_companion/SYLLABUS.md`; verified chains in `docs/learning_companion/MASTER_NAVIGATION_GUIDE.md` §B |
| D13 | The syllabus planned Appendix A (mathematics refresher) and Appendix B (Python for this repository); neither was written. In the PDFs, "Appendix A/B/C" means solutions, glossary, bibliography | **Session 15 inspection** (`docs/learning_companion/CROSS_VOLUME_INTEGRATION_REPORT.md` §11): Appendix A's and B's planned topics are already taught in chapters or in the QFF Required sections, except the trace (D17). **Closed (session 15, approved):** not written; `docs/learning_companion/SYLLABUS.md` now has a table "Refresher material: where the planned appendix topics are taught", including the trace |
| D14 | QFF mapping v1: Chapter 1's "at least one error" formula cited by its syllabus number (twice; it is §D.3); "Ch 5 §5.2 cites" Stern–Gerlach and "Ch 8 §8.3 mentions" teleportation (neither chapter does); P4 §8.7 Homework 2 called "a classical analogue of a threshold" (the notes show a secrecy limit, not a threshold) | **Closed (session 14):** mapping v1.1; `QFF_STUDY_GUIDE.md` §6 explains the Homework 2 correction |
| D15 | Stale or inconsistent navigation text: the companion README (Volumes II–III "not started", no PDFs); the project context's header and chapter count; the roadmap's minimum path (skipped Chapter 3 §D.1–D.4, Chapter 4 §D.3/§D.7, Chapter 6 §D.7, Chapter 7 §D.4, which Chapter 8 uses), its Checkpoint B and the project explanation's 1-based checks, a pointer to a non-existent "roadmap item A1/B1", McNemar placed in Chapter 21; a duplicate glossary entry; the project explanation's §5 "~1%" without the UNVERIFIED label its §4.3 gives it | **Closed (session 14):** all fixed; listed in `docs/learning_companion/CROSS_VOLUME_INTEGRATION_REPORT.md` §3 |
| D16 | Chapter 14 §D.5 is marked ⭑ (optional), but Chapters 15, 16 and 17 all use its result, Theorem 14.1 (a Clifford measurement is certain or 50/50) | **Closed (session 15, approved):** a prerequisite note under Chapter 14 §D.5's heading and one clause in the chapter's header; Volume II PDF rebuilt and the page looked at |
| D17 | The trace of a matrix is used in the core track from Chapter 8, equation (8.2) ("the trace of a projector is the dimension of the space it projects onto"), and in Chapter 11 §D.5, but is defined only in Chapter 11 §D.5 ("sum of diagonal entries"). Chapter 11's prerequisite table gives its source as "QFF Part 1 linear-algebra recap; Chapter 8 §D.1": none of the four QFF parts mentions the trace (searched), and Chapter 8 §D.1 uses it without defining it. Found in session 15 while checking whether Appendix A is needed | **Closed (session 15, approved):** definition, the projector fact and a worked mini-example (traces of $I$, $Z$, $\lvert0\rangle\langle0\rvert$ and the non-diagonal $\lvert+\rangle\langle+\rvert$) added after (8.2) in Chapter 8 §D.1, with five checks written first in `verify_ch08.py` (81 checks, all PASS); Chapter 11's prerequisite source corrected; glossary entry "Trace". Basis independence is stated, not proved (checked numerically). Volumes I–III rebuilt |
