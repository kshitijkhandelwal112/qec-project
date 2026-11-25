# Bibliography

*Status legend:*
- **Verified (S3)**: author, title, journal, volume, pages and year checked against a publisher, arXiv or library
  record on 2026-11-25 (session 3, web search; sources listed at the end). This confirms the *citation*, not what the
  paper says; content claims are labelled separately in the chapters.
- **ID-checked**: the AI builder of the repository checked the arXiv identifier against the arXiv listing on
  2026-11-13 (title, authors, year matched), as recorded in `REPORT.md` §8; nobody has confirmed what the paper says.
- **Recalled**: from memory, UNVERIFIED.
- **Official docs**: software documentation; check the version.

## Quantum error correction: papers

| Reference | Used for | Status |
|---|---|---|
| P. W. Shor, "Scheme for reducing decoherence in quantum computer memory", *Phys. Rev. A* **52**, R2493–R2496 (1995), doi:10.1103/PhysRevA.52.R2493 | Shor code (Chapter 9) | **Verified (S3)** |
| E. Knill, R. Laflamme, "Theory of quantum error-correcting codes", *Phys. Rev. A* **55**, 900 (1997), doi:10.1103/PhysRevA.55.900; preprint arXiv:quant-ph/9604034 ("A Theory of Quantum Error-Correcting Codes", submitted 26 April 1996) | Knill–Laflamme conditions (Chapter 9 §D.6 ⭑) | **Verified (S3)** for the PRA record. **Discrepancy:** the arXiv page's "Journal reference" field reads "Phys.Rev.Lett.84:2525-2528,2000", a different paper's citation as far as the records show. Cite the PRA version; open question A11 |
| A. Peres, "Reversible logic and quantum computers", *Phys. Rev. A* **32**, 3266–3276 (1985), doi:10.1103/PhysRevA.32.3266 | Early three-qubit repetition idea (Chapter 8 §K) | **Citation verified (S3)**; *that it contains the quantum repetition idea is recalled, UNVERIFIED* (no abstract or full text was read) |
| A. M. Steane, "Error correcting codes in quantum theory", *Phys. Rev. Lett.* **77**, 793 (1996), doi:10.1103/PhysRevLett.77.793 | Steane code (Chapter 13) | **Verified (S3)** |
| D. Gottesman, *Stabilizer Codes and Quantum Error Correction*, PhD thesis, Caltech (1997), arXiv:quant-ph/9705052, doi:10.7907/rzr7-dt72 | Stabilizer formalism (Chapters 6, 9, 11) | **Verified (S3)** (arXiv record and Caltech thesis record) |
| C. Gidney, "Stim: a fast stabilizer circuit simulator", *Quantum* **5**, 497 (2021), doi:10.22331/q-2021-07-06-497, arXiv:2103.02202 | Stim | **Verified (S3)**; sole author, affiliation Google Inc., Santa Barbara (closes A8) |
| E. Dennis, A. Kitaev, A. Landahl, J. Preskill, "Topological quantum memory", arXiv:quant-ph/0110143 (2001) | Surface code, thresholds | ID-checked |
| A. G. Fowler, M. Mariantoni, J. M. Martinis, A. N. Cleland, "Surface codes: Towards practical large-scale quantum computation", arXiv:1208.0928 (2012) | Surface code, syndrome circuits | ID-checked |
| C. Wang, J. Harrington, J. Preskill, "Confinement-Higgs transition in a disordered gauge theory and the accuracy threshold for quantum memory", arXiv:quant-ph/0207088 (2002) | Scaling form used in Phase 9 | ID-checked; formula UNVERIFIED |
| A. G. Fowler, "Optimal complexity correction of correlated errors in the surface code", arXiv:1310.0863 (2013) | Correlated matching (cited by PyMatching 2.4.0's docstring) | ID-checked |
| N. Delfosse, N. H. Nickerson, "Almost-linear time decoding algorithm for topological codes", arXiv:1709.06218 (2017) | Union-find decoder | ID-checked |
| O. Higgott, "PyMatching: A Python package for decoding quantum codes with minimum-weight perfect matching", arXiv:2105.13082 (2021) | MWPM software | ID-checked |
| O. Higgott, C. Gidney, "Sparse Blossom: correcting a million errors per core second with minimum-weight matching", arXiv:2303.15933 (2023) | PyMatching 2 algorithm | ID-checked |
| S. Aaronson, D. Gottesman, "Improved simulation of stabilizer circuits", arXiv:quant-ph/0406196 (2004) | Tableau simulation | ID-checked |

## Textbooks and lecture notes

| Reference | Used for | Status |
|---|---|---|
| M. A. Nielsen, I. L. Chuang, *Quantum Computation and Quantum Information*, 10th anniversary ed., Cambridge University Press (2010) | Standard textbook; Chapter 10 is QEC | Recalled. Partly supported (S3): a university course page states that §10.1–10.4 (pp. 425–453) cover the basic codes and QEC conditions and that §10.5 introduces stabilizers. Exact subsection numbers (10.1.1, Theorem 10.1) remain UNVERIFIED |
| J. Preskill, *Lecture Notes for Physics 219: Quantum Computation*, Caltech, Chapter 7 "Quantum Error Correction", https://www.preskill.caltech.edu/ph219/ | Free, rigorous | **Verified (S3)**: the course page lists Chapter 7, "Quantum Error Correction" (current version dated 2026; older versions also posted) |
| D. J. C. MacKay, *Information Theory, Inference, and Learning Algorithms*, Cambridge University Press (2003) | Repetition code, BSC, Hamming code (Chapters 1–4) | Recalled |
| F. J. MacWilliams, N. J. A. Sloane, *The Theory of Error-Correcting Codes*, North-Holland (1977) | Linear codes | Recalled |
| S. Ross, *A First Course in Probability* | Probability (Chapter 1) | Recalled; edition UNVERIFIED |
| G. Strang, *Introduction to Linear Algebra* | Row reduction, rank (Chapter 3) | Recalled; edition UNVERIFIED |

## Classical papers (statistics and coding)

| Reference | Status |
|---|---|
| C. E. Shannon, "A Mathematical Theory of Communication", *Bell System Technical Journal* **27**, 379–423 and 623–656 (1948) | **Verified (S3)** |
| R. W. Hamming, "Error detecting and error correcting codes", *Bell System Technical Journal* **29**(2), 147–160 (1950) | **Verified (S3)** |
| E. B. Wilson, "Probable inference, the law of succession, and statistical inference", *Journal of the American Statistical Association* **22**(158), 209–212 (1927), doi:10.1080/01621459.1927.10502953 | **Verified (S3)** |
| C. J. Clopper, E. S. Pearson, "The use of confidence or fiducial limits illustrated in the case of the binomial", *Biometrika* **26**(4), 404–413 (1934), doi:10.2307/2331986 | **Verified (S3)** |
| L. D. Brown, T. T. Cai, A. DasGupta, "Interval estimation for a binomial proportion", *Statistical Science* **16**(2), 101–133 (2001), doi:10.1214/ss/1009213286 | **Verified (S3)** |
| C. E. Bonferroni (1936), the usual attribution of the Bonferroni correction (Chapter 10) | Recalled; UNVERIFIED |
| A. Gelman, E. Loken (2013), "The garden of forking paths" (working paper; Chapter 10) | Recalled; UNVERIFIED |

## Software documentation

| Software | Version in this repo | Notes |
|---|---|---|
| Stim | 1.16.0 | Built-in help (`stim.Circuit.generated`, gate docs) was read by the AI builder; e.g. `DEPOLARIZE1` convention (`docs/noise_models.md`). In session 3 the companion also used Stim's own search functions `shortest_graphlike_error` and `search_for_undetectable_logical_errors` (open question A10) |
| PyMatching | 2.4.0 | `enable_correlations` documented in its docstring |
| Sinter | 1.16.0 | `sinter.collect` has no seed argument |
| NumPy | 2.5.4 | `numpy.random.default_rng` |

## Course material

| Reference | Status |
|---|---|
| Qiskit Fall Fest 2026 (BITS Pilani), combined notes Parts 1–4 (`Qiskit_fest_notes/`, local only) | Read for the mapping (headings plus the sections marked Required/Supplementary) |

## Sources used for the session-3 checks (2026-11-25)

APS abstract pages for Phys. Rev. A 52, R2493 and Phys. Rev. A 55, 900; arXiv abstract pages quant-ph/9604034,
quant-ph/9705052, 2103.02202; Caltech thesis record 2900; Quantum journal page q-2021-07-06-497; DOI records for
Phys. Rev. Lett. 77, 793, Statistical Science 16(2) and Biometrika 26(4); IEEE Xplore and Internet Archive records of
BSTJ 29(2) 147; library and Wikipedia records of BSTJ 27 and JASA 22(158); Preskill's Ph219 course page; a Cambridge
University lecture handout (Quantum Computing, Lecture 13) for the Nielsen–Chuang section range. Where two records
disagreed (Knill–Laflamme), both are reported.
