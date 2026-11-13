"""qec: an AI-built learning prototype for quantum error correction.

Modules are added phase by phase (see PLAN.md):
  gf2    - linear algebra over GF(2)                      (Phase 0)
  stats  - binomial probabilities, confidence intervals   (Phase 0)
  classical   - linear codes, syndrome decoding, bit-flip channel   (Phase 1)
  provenance  - run metadata for results files                     (Phase 1)
  plotting    - shared figure style                                (Phase 1)
  statevector - gates, states, measurement                         (Phase 2)
  pauli       - Pauli strings: products, commutation, expectation  (Phase 2)
  noise       - Pauli noise channels: exact action and sampling    (Phase 3)
  experiment  - compare counts with theory, save results           (Phase 3)
  codes       - 3-qubit, Shor and Steane codes, lookup decoder     (Phases 4-5)
  stabilizer  - check matrices, commutation and logicals via GF(2) (Phase 5)
  clifford    - random Clifford circuits, exact measurement records  (Phase 6)
  stim_tools  - translation to Stim, Stim sampling with our decoder  (Phase 6)
  tableau     - our own stabilizer simulator (signed stabilizers)    (Phase 6)
  surface     - rotated surface code layout, Stim memory circuits,   (Phase 7)
                detection events and single errors;
                noise models CIRCUIT, DEP and TWIN (Phase 10)
  decoders    - lookup, MWPM (PyMatching) and union-find decoders    (Phase 8)
                for one kind of error on a CSS code; exact failure counts;
                sets of faults and exact bounds with noisy checks (Phase 9);
                correlated matching, both decoders on the same shots (Phase 10)
  threshold   - Sinter sweeps, per-round rates, crossing fits, bootstrap  (Phase 9);
                sweeps with both decoders on the same shots (Phase 10)
"""
