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
| A6 | Journal references for Wilson (1927), Clopper–Pearson (1934), Brown–Cai–DasGupta (2001), Hamming (1950), Shannon (1948) | Chapters 1, 2, 4 | Look up volume/pages in a library database |
| A7 | Textbook section numbers cited from memory (e.g. Nielsen & Chuang §10.4.1) | Chapters 2, 4 | Check against the book |
| A8 | Stim's authorship/affiliation remark in the 2-minute pitch | Project explanation §7.3 | Check the Stim paper's author line, or drop the remark |
| A9 | Gottesman's thesis identifier arXiv:quant-ph/9705052, and Nielsen & Chuang chapter locations for Pauli matrices / stabilizers | Chapter 6 §K | Look both up |
| A10 | "A badly chosen CNOT order can reduce the circuit's fault distance below $d$; Stim's generated rotated circuits preserve it" | Chapter 2 §D.5 (added in session 2) | Check Stim's documentation or the gate-order discussion in the literature (Chapter 16 §16.6 will need it) |

## B. Questions about the repository that the companion could not settle

| # | Question | Status |
|---|---|---|
| B1 | Why does the X-basis experiment fail more often and cross at lower $p$ than the Z basis? | HYPOTHESIS in the repo (extra H gates); untested |
| B2 | Why does PyMatching's correlated decoder fail on 6 single faults at $d = 3$? | HYPOTHESIS in the repo; would need reading PyMatching's algorithm |
| B3 | How fast does $R$ grow with $d$; is $\ln R$ roughly linear in $d$? | HYPOTHESIS (project explanation §4.2, Level 3); untested |
| B4 | Do the Phase 9 crossings depend on the number of rounds? | Not studied (rounds = $d$ fixed) |
| B5 | Is there an independent check of the decoding pipeline at $d \ge 5$ under circuit noise? | None exists; only two samplers with the same decoder |
| B6 | Does the full reproduction tier work end to end? | Never run (about 3.5 h) |

## C. Documentation issues found (proposed fixes, not applied)

See `../00_project_explained/01_repository_audit.md`, section 5: four stale statements in `project-state.md`
(CLAUDE.md "does not exist"; "nothing has been pushed"; the name in `PLAN.md`; `enable_correlations` "seen in
the signature only") and one qualification missing in `README.md` ("tested at d = 3 and 5"). Per the master
prompt, these are proposals; tell Claude if you want them applied.

## D. Companion-internal issues

| # | Issue | Status |
|---|---|---|
| D1 | No LaTeX engine installed, so PDFs with rendered mathematics cannot be built yet | Options: install a TeX distribution (e.g. `brew install --cask mactex-no-gui`, large) or `tectonic`; or build HTML with pandoc + KaTeX and print to PDF from a browser. Decide in a later session |
| D2 | Chapter numbers in the audit and project explanation refer to the syllabus v1; if the syllabus changes, update the references | Watch |
| D3 | The QFF mapping judged Optional/Skip sections from headings and keyword searches, not full reading | Acceptable for planning; revise if you find a skipped section is needed |
| D4 | Qubit numbering: from Chapter 6 on, subscripts start at 0 as in the repository ($Z_0Z_1$ = `ZZI`). Chapter 2 numbers *classical* bits 1–3, and solution 5.2 says "qubits 1 and 2" | Harmless but inconsistent; harmonise if it confuses you (the syllabus was switched to 0-based subscripts in session 2) |
| D5 | Section numbering: the syllabus outlines number sections 6.1, 6.2, …, while chapters use A–K with D.1, D.2, … for the theory; forward references such as "Chapter 9 §9.6" refer to the syllabus outline numbers | Map them when each chapter is written; consider renumbering at final integration (Stage 8) |
| D6 | External review (2026-11-25) corrections applied in session 2: Ch 2 §D.5 (repetition-code exponent is not a proof of surface-code scaling; depends on noise model, decoder, fault mechanisms) and Ch 5 §D.6 (eight non-zero amplitudes only when $\alpha\beta \ne 0$). A matching one-sentence caveat was added to the project explanation §4.1 | Closed |
