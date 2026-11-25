# Bibliography

*Status legend:* **ID-checked** = the AI builder of the repository checked the arXiv identifier against the
arXiv listing on 2026-11-13 (title, authors, year matched), as recorded in `REPORT.md` §8; nobody has
confirmed what the paper says. **Recalled** = from memory, UNVERIFIED. **Official docs** = software
documentation; check the version.

## Quantum error correction: papers

| Reference | Used for | Status |
|---|---|---|
| E. Dennis, A. Kitaev, A. Landahl, J. Preskill, "Topological quantum memory", arXiv:quant-ph/0110143 (2001) | Surface code, thresholds | ID-checked |
| A. G. Fowler, M. Mariantoni, J. M. Martinis, A. N. Cleland, "Surface codes: Towards practical large-scale quantum computation", arXiv:1208.0928 (2012) | Surface code, syndrome circuits | ID-checked |
| C. Wang, J. Harrington, J. Preskill, "Confinement-Higgs transition in a disordered gauge theory and the accuracy threshold for quantum memory", arXiv:quant-ph/0207088 (2002) | Scaling form used in Phase 9 | ID-checked; formula UNVERIFIED |
| A. G. Fowler, "Optimal complexity correction of correlated errors in the surface code", arXiv:1310.0863 (2013) | Correlated matching (cited by PyMatching 2.4.0's docstring) | ID-checked |
| N. Delfosse, N. H. Nickerson, "Almost-linear time decoding algorithm for topological codes", arXiv:1709.06218 (2017) | Union-find decoder | ID-checked |
| O. Higgott, "PyMatching: A Python package for decoding quantum codes with minimum-weight perfect matching", arXiv:2105.13082 (2021) | MWPM software | ID-checked |
| O. Higgott, C. Gidney, "Sparse Blossom: correcting a million errors per core second with minimum-weight matching", arXiv:2303.15933 (2023) | PyMatching 2 algorithm | ID-checked |
| C. Gidney, "Stim: a fast stabilizer circuit simulator", arXiv:2103.02202 (2021) | Stim | ID-checked |
| S. Aaronson, D. Gottesman, "Improved simulation of stabilizer circuits", arXiv:quant-ph/0406196 (2004) | Tableau simulation | ID-checked |
| P. W. Shor, "Scheme for reducing decoherence in quantum computer memory" (1995) | Shor code (Chapter 9) | Recalled; journal details UNVERIFIED |
| A. M. Steane, "Error correcting codes in quantum theory" (1996) | Steane code (Chapter 13) | Recalled; UNVERIFIED |
| D. Gottesman, "Stabilizer codes and quantum error correction", PhD thesis, Caltech (1997), arXiv:quant-ph/9705052 | Stabilizer formalism (Chapter 11) | Recalled; ID UNVERIFIED |

## Textbooks and lecture notes

| Reference | Used for | Status |
|---|---|---|
| M. A. Nielsen, I. L. Chuang, *Quantum Computation and Quantum Information*, 10th anniversary ed., Cambridge University Press (2010) | Standard textbook; Chapter 10 is QEC | Recalled; section numbers UNVERIFIED |
| J. Preskill, Lecture notes for Physics 219 (Caltech), chapter on quantum error correction | Free, rigorous; available on his website | Recalled; URL UNVERIFIED |
| D. J. C. MacKay, *Information Theory, Inference, and Learning Algorithms*, Cambridge University Press (2003) | Repetition code, BSC, Hamming code (Chapters 1–4) | Recalled |
| F. J. MacWilliams, N. J. A. Sloane, *The Theory of Error-Correcting Codes*, North-Holland (1977) | Linear codes | Recalled |
| S. Ross, *A First Course in Probability* | Probability (Chapter 1) | Recalled; edition UNVERIFIED |
| G. Strang, *Introduction to Linear Algebra* | Row reduction, rank (Chapter 3) | Recalled; edition UNVERIFIED |

## Classical papers (statistics and coding)

| Reference | Status |
|---|---|
| C. E. Shannon, "A Mathematical Theory of Communication", *Bell System Technical Journal* (1948) | Recalled |
| R. W. Hamming, "Error detecting and error correcting codes", *Bell System Technical Journal* (1950) | Recalled |
| E. B. Wilson, *Journal of the American Statistical Association* (1927) — score interval | Recalled; UNVERIFIED |
| C. J. Clopper, E. S. Pearson, *Biometrika* (1934) — exact binomial interval | Recalled; UNVERIFIED |
| L. D. Brown, T. T. Cai, A. DasGupta, *Statistical Science* (2001) — comparison of binomial intervals | Recalled; UNVERIFIED |

## Software documentation

| Software | Version in this repo | Notes |
|---|---|---|
| Stim | 1.16.0 | Built-in help (`stim.Circuit.generated`, gate docs) was read by the AI builder; e.g. `DEPOLARIZE1` convention (`docs/noise_models.md`) |
| PyMatching | 2.4.0 | `enable_correlations` documented in its docstring |
| Sinter | 1.16.0 | `sinter.collect` has no seed argument |
| NumPy | 2.5.4 | `numpy.random.default_rng` |

## Course material

| Reference | Status |
|---|---|
| Qiskit Fall Fest 2026 (BITS Pilani), combined notes Parts 1–4 (`Qiskit_fest_notes/`, local only) | Read for the mapping (headings plus the sections marked Required/Supplementary) |
