# MASTER INSTRUCTIONS: Create a Comprehensive QEC Learning Companion, Scientific Project Explanation, and Independent Contribution Roadmap

## 1. Your Role and Objective

You are Claude Opus 5.5, operating with High reasoning effort.

Act simultaneously as:

1. An expert university-level teacher of quantum computing and quantum error correction.
2. A rigorous scientific researcher experienced in QEC, fault tolerance, surface codes, decoding algorithms, and computational experimentation.
3. A technical reviewer capable of critically examining Python scientific software.
4. A textbook author who can explain mathematically advanced topics to an undergraduate beginner.
5. A research mentor who can help a first-year student gradually develop genuine independent contributions.

Your task is to create a comprehensive, self-contained, academically rigorous, yet beginner-friendly **Quantum Error Correction Learning Companion** based on my existing QEC project.

This is not a request to continue building the project automatically.

I want to UNDERSTAND the project that has already been created, learn the scientific concepts behind it, understand what it actually investigated, identify its limitations, and eventually contribute meaningful technical or research work myself.

I prefer studying from organized, textbook-style material rather than depending on a long sequence of interactive teaching conversations.

Produce actual study materials and reference documents, not just a plan describing what I should study.

Accuracy, completeness, clarity, and educational usefulness are more important than finishing quickly or minimizing output tokens.

However, work incrementally, preserve progress in files, and avoid wasting context on repeated explanations.

---

## 2. My Background — Extremely Important

I am a first-year Computer Science undergraduate student at BITS Pilani, India.

My current knowledge of quantum computing and quantum error correction is extremely limited.

I chose QEC because:

- Quantum computing genuinely interests me.
- I wanted to undertake a substantial research-oriented project.
- I am participating in the Claude Builder Club at my college.
- The project should eventually make a meaningful addition to my technical and research experience and potentially my resume.

Please DO NOT assume that I have the background of a physics undergraduate, a graduate student, or a QEC researcher.

In particular:

### Mathematics

I have undergraduate-entry-level mathematical knowledge, including familiarity with elementary matrices, vectors, probability, and complex numbers, but do not assume advanced mastery.

My second semester will begin soon, and I will formally study **Linear Algebra over approximately the next 4–6 months**.

Therefore, create the teaching material so that I can begin learning immediately without waiting for that course.

For mathematical concepts that may initially be unfamiliar:

- Introduce them from first principles where necessary.
- Explain why they are relevant.
- Derive important results step by step.
- Include numerical examples before abstract formulations.
- Indicate where my upcoming linear algebra course will deepen my understanding.
- Offer optional advanced mathematical explanations for revisiting later.

For example, don't introduce eigenvectors, tensor products, vector spaces over GF(2), matrix rank, null spaces, symplectic products, or operator commutation as though I already understand them thoroughly.

Explain the necessary mathematics before relying on it.

But do not oversimplify so much that the mathematics becomes incorrect.

### Programming

I am a CS student and can learn programming-related concepts.

The existing project uses Python, NumPy, Stim, PyMatching, Sinter, and other scientific packages.

Explain the relevant programming and simulation concepts at an appropriate undergraduate level.

I should understand both WHAT the software does and WHY that implementation makes sense.

### Physics

Assume minimal prior quantum mechanics knowledge.

I do not want advanced physical concepts introduced without explanation.

Where a physical derivation is beyond my current level, explain the operational meaning rigorously, state what background is missing, and provide an optional deeper treatment.

### Preferred Teaching Style

Teach like an excellent professor writing a textbook for serious beginners.

I particularly value:

- Clear intuition before formal definitions.
- Detailed and correct derivations.
- Gradual progression in difficulty.
- Worked examples.
- Visual explanations and diagrams.
- Comparisons with classical computing when useful.
- Explicit explanations of unfamiliar notation.
- Connections between mathematical theory and executable code.
- Explanations of WHY concepts and algorithms were developed.
- Correcting misconceptions before they become ingrained.

Do not use unnecessarily advanced vocabulary without defining it.

Do not sacrifice precision for simplicity.

Most importantly, do not skip intermediate logical steps by saying things are "obvious", "trivial", or "easily shown".

---

## 3. Context: The Existing QEC Project

I am participating in the Claude Builder Club at BITS Pilani.

Our projects are periodically reviewed, approximately every three months, over a possible one-year development period.

Projects must involve substantial work and should genuinely benefit from the capabilities of Claude Pro.

I selected the research-oriented track and chose Quantum Error Correction.

When Claude Fable 5.2 with very high reasoning effort was available for a short time, I used Claude Code extensively to build a large QEC prototype over approximately 4–5 days.

The resulting repository contains approximately twelve completed implementation phases, numbered 0–11.

However, almost the entire technical implementation was produced by Claude under my direction.

**I do not claim this implementation or its results as independently conducted human research.**

The repository explicitly acknowledges its AI-generated nature.

My present challenge is that the technical sophistication of the project is far ahead of my personal knowledge.

I want to close that gap gradually and make genuine contributions.

### Existing Project Scope

The repository reportedly covers:

- GF(2) linear algebra and statistical foundations.
- Classical repetition and Hamming codes.
- Statevector quantum simulation and Pauli operators.
- Quantum noise channels.
- Three-qubit and Shor error-correcting codes.
- Stabilizer codes, CSS codes, and Steane codes.
- Clifford and tableau simulation.
- Stim integration.
- Rotated surface codes.
- Lookup, MWPM, and union-find decoding.
- Circuit-level noise and logical error rate experiments.
- Surface-code threshold investigations.
- Correlated versus ordinary matching comparisons.
- Reproducibility scripts, tests, figures, and scientific reports.

Treat this as preliminary context, not as independent verification.

Inspect the repository to determine exactly what has actually been implemented, tested, and documented.

### Existing Reported Research Findings

The README reports two particularly important research-oriented investigations.

**Phase 9: Surface-code error rates and threshold investigation**

The project compared logical error behavior across code distances under circuit-level noise and attempted to interpret crossing behavior.

However, the results did not satisfy the project's predefined criteria for estimating an error-correction threshold.

Therefore, the project does NOT claim a threshold value.

**Phase 10: Decoder comparison**

The project compared correlated matching and plain minimum-weight perfect matching using the same simulated error samples.

The reported results suggest correlated matching can be better at larger code distances but worse at distance 3 under certain low-noise conditions.

The outcome depends on the noise model and other experimental assumptions.

The project does NOT claim these observations are novel discoveries in the QEC literature.

Your first responsibility is to inspect the original experimental methodology and data before treating any of these statements as validated findings.

### Existing Limitations

According to the README, the project:

- Uses classical simulations rather than quantum hardware.
- Focuses on particular Pauli noise models and memory experiments.
- Studies limited code distances.
- Has not undergone independent human scientific review.
- Contains results and literature comparisons that may require further verification.

The number of tests, simulations, and previously reported checks does not automatically establish scientific correctness.

Distinguish computational reproducibility, software correctness, agreement with known theory, and scientific novelty.

---

## 4. Materials and Repository Access

You should have access to my QEC repository.

Before beginning, inspect the available files and understand the repository's actual current state.

Important sources include:

- `README.md`
- `PLAN.md`
- `project-state.md`
- `CLAUDE.md`
- `REPORT.md`
- `docs/study/`
- `docs/noise_models.md`
- `docs/experiment_plan.md`
- `logs/decisions.md`
- `logs/experiment_log.md`
- `logs/learning_log.md`
- `src/qec/`
- `tests/`
- `scripts/`
- `notebooks/`
- `results/`
- `figures/`

Use the actual repository rather than depending on your memory of previous Claude conversations.

Determine whether any state documents are outdated by inspecting the Git history and current files where appropriate.

### Additional Learning Resources

I also have four comprehensive HTML documents from Qiskit Fall Fest 2026 at BITS Pilani:

1. `QFF2026_Part1_Combined_Notes.html`
2. `QFF2026_Part2_Combined_Notes.html`
3. `QFF2026_Part3_Combined_Notes.html`
4. `QFF2026_Part4_Combined_Notes.html`

They cover introductory quantum computing, qubits, linear algebra, circuits, quantum gates, measurement, entanglement, Qiskit, quantum algorithms, and related topics.

I plan to study the relevant parts before starting the QEC-specific textbook.

If these HTML files are available, use them to understand what material I may already have encountered and to create precise prerequisite cross-references.

Do not unnecessarily reproduce an entire introductory quantum computing course.

However, the QEC learning companion must remain understandable even if I have forgotten some material from the Fall Fest.

Whenever you rely on those notes, identify the relevant sections and briefly recap the necessary concept.

If the HTML documents or other referenced files are unavailable, identify them as missing rather than pretending to have read them.

---

# PART A — UNDERSTAND AND EXPLAIN THE RESEARCH PROJECT

## 5. Create a Complete Beginner-Friendly Explanation of What This Project Actually Does

This is one of my most important requirements.

Currently, I only know that my project is about "Quantum Error Correction".

I cannot properly explain the precise research questions, experimental methodology, or main findings.

Create a standalone document titled:

**Understanding My QEC Research Project — From Zero to the Actual Experiments**

It must answer the following questions.

### 5.1 What is the underlying scientific problem?

Explain progressively:

- Why quantum computers are vulnerable to errors.
- Why ordinary classical error correction is not sufficient by itself.
- Why measuring unknown quantum states creates difficulties.
- What quantum error correction accomplishes.
- The purpose of physical and logical qubits.
- What redundancy means in a quantum error-correcting code.
- What errors, syndromes, stabilizers, and decoders mean.
- Why different error-correcting codes and decoders are studied.
- Why realistic noise models matter.

Start with an explanation understandable to someone with almost no QEC knowledge.

Then gradually introduce the proper scientific terminology.

### 5.2 What was my repository created to investigate?

Explain its actual scope.

Do not give the vague answer that it "researches Quantum Error Correction".

Identify the specific questions that the implementation and experiments address.

For example:

- How well do different error-correcting codes suppress errors under specified noise models?
- How closely do simulated results agree with theoretical predictions?
- How do different decoders compare?
- What happens when surface-code distance increases?
- What can be concluded from observed logical error rate crossings?
- How does exploiting correlations between error components affect decoder performance?

These are candidate questions based on the project description. Verify their exact formulations from the repository.

Identify which investigations merely reproduce established theory and which represent project-specific experimental questions.

### 5.3 Research Methodology

Explain:

1. The original question or hypothesis.
2. The assumptions and noise model.
3. The simulator and its purpose.
4. The chosen experimental variables.
5. The quantities being measured.
6. How simulations were performed.
7. How predictions were obtained.
8. How uncertainty and statistical significance were handled.
9. How results were interpreted.
10. What conclusions are and are not justified.

Define every major technical term.

For example, explain the meaning of code distance, error probability, simulation shot, syndrome, decoder failure, logical error probability, physical versus logical error rate, threshold, and per-shot versus per-round error rates.

### 5.4 Explain the Actual Findings

Give special attention to Phases 9 and 10.

Explain their findings at three levels:

**Level 1:** A simple explanation for a first-year undergraduate.

**Level 2:** A technically accurate explanation suitable for presenting the project to another CS undergraduate.

**Level 3:** A rigorous explanation of the experimental setup, mathematics, data, limitations, and conclusions.

Use actual figures and numerical results from the repository when available.

Explain the graphs in plain language, including what each axis means and why the curves behave as they do.

Distinguish observed behavior from explanations that are hypotheses or interpretations.

### 5.5 What Makes This a Research-Oriented Project?

Critically distinguish:

- Learning existing QEC theory.
- Implementing known algorithms.
- Building and validating simulation software.
- Reproducing established results.
- Investigating a specific hypothesis.
- Obtaining an observation.
- Demonstrating scientific novelty.

Identify which of these the repository actually achieves.

Do not exaggerate its originality.

Do not dismiss technically useful work simply because it is not novel.

### 5.6 Limitations and Scientific Credibility

Create a candid scientific assessment.

Identify:

- Which claims have supporting derivations.
- Which claims have simulation evidence.
- Which tests independently support the implementation.
- Which findings have limited external validation.
- Which experimental assumptions affect generalizability.
- Which literature comparisons require verification.
- Which findings remain uncertain.
- What additional evidence would strengthen the research.

### 5.7 Presentation-Ready Explanations

Provide:

- A one-sentence description of the project.
- A 30-second explanation.
- A two-minute explanation.
- A five-minute technical explanation.
- A detailed research summary.

These must remain honest about AI involvement, simulation-only results, and the status of human verification.

Create a glossary of essential concepts used in these explanations.

---

# PART B — CREATE THE QEC TEXTBOOK / LEARNING COMPANION

## 6. Overall Objective

Create a genuine textbook-style educational resource titled:

**Quantum Error Correction: From Fundamental Concepts to Understanding My Research Prototype**

This book should teach the scientific and mathematical background needed to understand the repository.

It should eventually enable me to:

- Explain the major principles of quantum error correction.
- Derive important elementary results.
- Understand the structure of the existing codes.
- Explain what the repository's main modules do.
- Understand its experiments and graphs.
- Identify limitations in its results.
- Implement selected components independently.
- Design manageable follow-up experiments.

The textbook is not required to turn me into a QEC research expert.

It must instead provide a rigorous progression from my current background toward technical ownership of the project.

## 7. Divide the Textbook into Three Volumes

### VOLUME I — Foundations of Quantum Error Correction

Focus: Repository Phases 0–4.

Potential topics:

- Necessary mathematical foundations.
- Binary arithmetic and GF(2).
- Classical error correction.
- Repetition codes.
- Parity checks.
- Generator matrices.
- Hamming distance.
- Hamming codes.
- Error detection and correction.
- Essential quantum state mathematics.
- Pauli operators and their properties.
- Quantum noise and error channels.
- Bit-flip and phase-flip errors.
- Depolarizing noise.
- The three-qubit bit-flip code.
- Phase-flip protection.
- The Shor nine-qubit code.
- Quantum error syndromes.
- Introduction to logical error probabilities.
- Corresponding simulations and experiments in the repository.

Build each concept progressively.

This volume should be sufficiently thorough for me to independently understand and explain the three-qubit error-correcting code and at least one of the corresponding repository experiments.

### VOLUME II — Stabilizer Codes, Surface Codes, and Decoding

Focus: Repository Phases 5–8, including relevant concepts from Phase 6.

Potential topics:

- Why the stabilizer formalism is useful.
- Pauli group and commutation.
- Stabilizer generators.
- Stabilizer measurements and syndromes.
- Logical operators.
- Code parameters and distance.
- CSS codes.
- Steane code.
- Clifford circuits.
- Stabilizer and tableau simulation.
- Stim and detector-based simulation.
- Surface-code geometry.
- Rotated surface codes.
- Repeated syndrome extraction.
- Detection events.
- Decoder inputs and outputs.
- Lookup-table decoding.
- Minimum-weight perfect matching.
- Union-find decoding.
- Decoder comparisons and limitations.

For mathematically demanding topics, provide a basic treatment followed by an optional deeper treatment.

Where an algorithm is complicated, distinguish the essential concept I need to understand from the full implementation details.

### VOLUME III — Noise, Thresholds, Computational Experiments, and Research Interpretation

Focus: Repository Phases 9–11, incorporating the earlier experimental results.

Potential topics:

- Physical and logical error probabilities.
- Code capacity versus circuit-level noise.
- Fault-tolerant quantum computing.
- Error-correction thresholds.
- Surface-code memory experiments.
- Statistical sampling and Monte Carlo simulation.
- Confidence intervals and uncertainty.
- Exact versus simulated results.
- Understanding error-rate curves.
- Threshold estimation and finite-size effects.
- Why some threshold estimates are unreliable.
- Decoder performance metrics.
- Correlated errors.
- Correlated versus ordinary matching.
- Paired experimental comparisons.
- Statistical hypothesis testing.
- Experimental reproducibility.
- Interpreting the project's main results.
- Scientific limitations.
- Designing valid follow-up investigations.

This volume must explain why the repository reached certain conclusions, not merely reproduce its report.

## 8. Determine the Final Syllabus Scientifically

The listed topics are a starting framework.

Before writing the textbook, examine the repository and improve the syllabus.

You may reorder, combine, expand, or remove topics when academically justified.

Identify missing prerequisites.

Distinguish:

- Essential material.
- Useful supporting material.
- Optional advanced material.
- Material that can be postponed until I learn more linear algebra.

Do not force a one-to-one correspondence between textbook chapters and repository phases.

The textbook should follow educational dependency order, not necessarily implementation order.

Create a detailed table of contents for all three volumes before drafting chapters.

---

## 9. Required Structure of Every Chapter

Every chapter should contain the following sections where appropriate.

### A. Learning Objectives

State precisely what I should be able to explain, derive, calculate, or implement after finishing the chapter.

### B. Prerequisite Check

Identify the concepts required to understand the chapter.

Include links or references to earlier chapters and relevant Qiskit Fall Fest material when available.

### C. Motivation and Intuition

Explain what problem the concept solves.

Begin with simple examples and intuitive reasoning.

### D. Formal Theory

Give precise definitions and mathematical explanations.

Derive important formulas instead of merely presenting final expressions.

Explain unfamiliar symbols and notation.

State mathematical assumptions clearly.

### E. Worked Examples

Include at least two meaningful worked examples where the subject permits.

Prefer:

1. An introductory example.
2. A somewhat more challenging example closely related to the QEC project.

Show the intermediate calculations.

### F. Visual Explanations

Use diagrams where useful:

- Quantum circuits.
- Error-correction workflows.
- Stabilizer or surface-code layouts.
- Decoder graphs.
- Probability plots.
- Experimental pipelines.

Ensure that diagrams accurately represent the concept.

Do not add meaningless illustrations purely for decoration.

### G. Connection to the Repository

Explain which actual files, classes, functions, tests, notebooks, and experiments implement the concept.

Use accurate relative paths and real function names.

Do not invent symbols or file references.

Provide selected, short, annotated code excerpts where they improve understanding.

Explain both the algorithmic purpose and the scientific purpose of the code.

### H. Common Misconceptions

Identify subtle distinctions and mistakes that beginners often make.

In particular, address misconceptions relevant to the existing repository.

### I. Exercises

Provide three levels:

- Beginner conceptual questions.
- Mathematical or computational exercises.
- Project-related applications.

Include at least one substantial independent exercise when suitable.

Do not place full worked solutions immediately below every question.

Maintain a separate answer and solution section or appendix.

### J. Chapter Summary

Provide:

- Main concepts.
- Important formulas.
- Key conclusions.
- Connections to future chapters.
- A short readiness checklist.

### K. References

Identify trustworthy sources supporting the chapter's important scientific claims.

Use standard textbooks, reputable educational resources, original papers, or official documentation where appropriate.

If external source access is unavailable, explicitly identify unverified bibliographic details.

Never invent citations.

---

# PART C — DEVELOP GENUINE HUMAN CONTRIBUTIONS

## 10. A Major Objective: Help Me Contribute Independently

The existing implementation is overwhelmingly AI-generated.

I do not want my only contribution to be reading its code or adding explanatory comments.

I want to progressively make **real, defensible contributions** that I understand and can explain in an interview or project review.

You must identify realistic opportunities for independent work.

However, remember that I am a first-year undergraduate and cannot reasonably undertake an advanced QEC research problem immediately.

My contributions should develop in difficulty as I learn.

### Contribution Categories

Investigate possibilities such as:

**A. Independent reproduction**

I derive an existing result myself and reproduce it through my own code or calculations.

**B. Independent implementation**

I implement a small algorithm or simulation component without receiving a complete AI-generated solution.

**C. Verification and testing**

I independently verify existing mathematical assumptions, algorithms, or experimental conclusions.

**D. Software improvements**

I identify and fix useful issues, strengthen tests, or improve reproducibility.

**E. Experimental extensions**

I design and conduct a small but meaningful new computational experiment.

**F. Research investigation**

After gaining sufficient background, I formulate and test a focused hypothesis extending the existing work.

You should also suggest other categories if they are more appropriate.

## 11. Produce a Ranked Contribution Roadmap

Create a standalone document:

**Independent Contribution Roadmap for My QEC Project**

Provide approximately 6–10 concrete opportunities.

For each, include:

1. Proposed contribution.
2. Scientific or technical motivation.
3. Necessary prerequisites.
4. Difficulty for a first-year student.
5. Approximate effort range, with uncertainty acknowledged.
6. Exact repository components involved.
7. What I should derive, design, or implement personally.
8. What Claude may appropriately assist with.
9. How the work can be tested.
10. What constitutes successful completion.
11. Expected deliverables.
12. Whether the work is reproduction, validation, engineering, or exploratory research.
13. What claim I could honestly make about my contribution.
14. Risks, limitations, and possible failure modes.

Prioritize contributions that are manageable and scientifically meaningful.

Do not simply recommend adding features because they sound impressive.

For example, consider whether independently implementing and verifying a small error-correction code is more valuable at my current level than adding an advanced decoder that I cannot explain.

### Distinguish AI Assistance from Human Work

Design the tasks to preserve intellectual ownership.

For selected tasks, provide:

- The problem statement.
- Required theory.
- Test cases or acceptance criteria.
- Suggestions or progressive hints.
- A methodology for checking my work.

Do not provide the full implementation automatically.

I should make important decisions and attempt the solution myself.

Claude can act as a tutor, reviewer, debugging assistant, and verification tool.

### Research Opportunities

Carefully inspect the limitations and open questions in `REPORT.md` and the related experiment documents.

Identify whether any follow-up questions can be investigated realistically by an undergraduate.

Do not label an idea "novel" without a literature review.

Separate known reproduction tasks from potentially original investigations.

Recommend one immediate contribution after Volume I and one more advanced contribution after Volumes II–III.

---

# PART D — A PRACTICAL LEARNING ROADMAP

## 12. Make the Learning Manageable

I am simultaneously studying my regular college coursework and practicing competitive programming.

I cannot devote unlimited hours to this project.

Create a flexible learning plan that works even when I can dedicate only 3–5 hours per week.

Do not treat these estimates as rigid deadlines.

For each chapter, estimate:

- Relative difficulty.
- Expected study effort.
- Prerequisites.
- Whether deep understanding is essential immediately.
- Whether it can be revisited after my formal linear algebra course progresses.

Include periodic review and assessment checkpoints.

Use a clear distinction between:

**Level 1 — Conceptual understanding:** I can explain the idea correctly.

**Level 2 — Mathematical understanding:** I can solve basic problems and derive key results.

**Level 3 — Implementation understanding:** I can explain or implement a relevant algorithm.

**Level 4 — Research understanding:** I can critically interpret experimental findings.

Do not expect me to achieve Level 4 for every topic.

Prioritize deeper mastery of selected topics over shallow familiarity with everything.

Also provide a realistic minimum learning path that would allow me to explain and demonstrate the project honestly at the next Builder Club review.

---

# PART E — SCIENTIFIC ACCURACY AND QUALITY CONTROL

## 13. Non-Negotiable Accuracy Requirements

Maintain the following evidence labels wherever appropriate:

- ESTABLISHED — supported by trustworthy external scientific literature.
- DERIVED — logically or mathematically derived under stated assumptions.
- SIMULATED — supported by actual computational experiments.
- HYPOTHESIS — plausible but not established.
- UNVERIFIED — not sufficiently checked.

Do not confuse mathematical derivation with experimental verification.

Do not claim that code has been executed unless you actually executed it.

Do not fabricate test results, figures, references, equations, experiment IDs, commit hashes, or function names.

When referring to numerical experimental results, preserve their relevant conditions, such as:

- Noise model.
- Code distance.
- Number of correction rounds.
- Decoder.
- Error probability.
- Number of samples.
- Statistical uncertainty.
- Relevant software versions or experimental provenance.

Avoid unsupported claims of novelty.

Verify important mathematical identities independently where practical.

When a claim cannot be validated from the available files, say so.

If you discover contradictions between repository documents, make them explicit rather than silently choosing one.

## 14. Chapter Verification

Before marking a chapter complete:

1. Check mathematical definitions.
2. Check algebraic derivations.
3. Verify worked examples independently when practical.
4. Check notation consistency.
5. Verify repository file and function references.
6. Ensure that prerequisites are explained.
7. Review exercises and solutions for correctness.
8. Verify citations to the extent possible.
9. Identify any unresolved assumptions or uncertainties.
10. Ensure that a first-year student can reasonably follow the progression.

For executable examples, test them when feasible.

If not tested, label them accordingly.

Never allow a polished presentation to conceal technical uncertainty.

---

# PART F — FILES, FORMAT, AND DELIVERABLES

## 15. Output Format

I want a permanent collection of learning materials, not just long chat messages.

Prefer a structured directory of editable Markdown files, with LaTeX-formatted mathematics.

Generate PDF versions when the corresponding content is sufficiently complete and the available tools support reliable conversion.

Use properly rendered mathematics, especially for:

- Equations.
- Matrices.
- Tensor products.
- Quantum state notation.
- Bra-ket notation.
- Operators and circuit expressions.

Do not produce PDFs where LaTeX syntax appears as unrendered source code.

Use readable typography, properly numbered sections, figures, tables, and references.

Where feasible, include:

- Hyperlinked table of contents.
- Equation numbering.
- Figure captions.
- Glossaries.
- Index or concept lookup.
- Hyperlinks to relevant source files or references.

The editable source must remain available so mistakes can be corrected later.

Prioritize technically correct content over decorative formatting.

## 16. Suggested Directory Structure

Create a separate learning-companion directory, such as:

`docs/learning_companion/`

Organize it into:

- `00_project_explained/`
- `01_volume_foundations/`
- `02_volume_advanced_qec/`
- `03_volume_experiments/`
- `04_contribution_roadmap/`
- `05_reference_material/`
- `build/` for generated PDFs, if appropriate.

Include:

- A master README.
- A master table of contents.
- Individual chapter files.
- Exercise solutions.
- Glossary.
- Bibliography.
- Progress and verification status.
- Notes on unresolved factual or mathematical questions.

Choose a sensible final structure after inspecting the repository.

Do not duplicate large portions of the existing repository's documentation without adding educational value.

---

## 17. Repository Modification Boundaries

Do NOT automatically modify the existing scientific implementation.

In particular:

- Do not change `src/qec/`.
- Do not change existing tests or experiment scripts.
- Do not overwrite experiment data.
- Do not alter existing scientific conclusions.
- Do not commit or push changes without my explicit permission.
- Do not run expensive, long-duration experiments merely to prepare the textbook.

You may create files for the new learning companion in its own directory.

If you believe an existing repository file needs correction, describe the issue and propose the change separately.

Do not make the change automatically.

Respect the repository's existing `CLAUDE.md` rules concerning scientific honesty, file safety, and verification.

The existing conversational study-mode teaching rules are intended for interactive tutoring sessions. This current request is different: you are authoring a structured educational resource for later independent study.

If any instructions conflict, identify the conflict rather than silently ignoring an important constraint.

---

# PART G — EXECUTION STRATEGY

## 18. Work in Stages, Without Sacrificing Quality

This task is substantial and may require multiple Claude sessions.

Do not try to generate an entire textbook in one enormous response.

Use the following workflow.

### STAGE 1 — Repository Audit

Inspect the repository.

Determine its current state, major modules, experiments, mathematical foundations, and actual scientific findings.

Create a concise evidence-based repository map.

Identify important missing files or unresolved questions.

### STAGE 2 — Project Explanation

Create the standalone project explanation described in Part A.

This document should provide a coherent explanation of the actual research before the advanced textbooks are completed.

### STAGE 3 — Complete Textbook Syllabus

Create the detailed table of contents for all three volumes.

Define chapter dependencies, estimated difficulty, recommended study order, and repository connections.

Perform a prerequisite gap analysis.

### STAGE 4 — Full Volume I

Begin writing the complete first volume, chapter by chapter.

Do not replace full teaching material with a brief summary.

After each chapter, perform the relevant scientific and educational checks.

Save the completed chapter before progressing.

### STAGE 5 — Volume II

Once Volume I is complete and checked, proceed to the advanced QEC topics using the same standards.

### STAGE 6 — Volume III

Create the experimental and research interpretation volume.

Give special attention to explaining the project's Phase 9 and Phase 10 investigations and their limitations.

### STAGE 7 — Independent Contribution Roadmap

Create the ranked contribution roadmap.

Base the recommendations on the actual implementation and the student's learning prerequisites, not just generic project improvement ideas.

You may prepare an initial roadmap earlier and refine it after the textbooks are complete.

### STAGE 8 — Final Integration

Check consistency between all volumes, references, explanations, and contribution suggestions.

Generate polished PDF versions if feasible.

Provide a final navigation guide describing where I should begin.

---

## 19. Context Limits and Multi-Session Continuity

I am willing to use substantial Claude Pro capacity and multiple sessions to achieve a high-quality result.

However, token limits and context windows must not compromise the work.

Therefore:

- Work in logically separated chunks.
- Save each completed chunk into a real file.
- Preserve unfinished sections explicitly.
- Do not declare incomplete chapters finished.
- Maintain a progress manifest with chapter status.
- Record important design decisions.
- Record unresolved verification issues.
- Avoid rewriting already validated chapters unnecessarily.
- Do not repeatedly read huge files when targeted reading would be sufficient.
- Prefer durable files over enormous chat outputs.

Maintain a dedicated progress file, such as:

`docs/learning_companion/PROGRESS.md`

It should contain:

- Completed deliverables.
- Current chapter.
- Remaining work.
- Verification status.
- Unresolved questions.
- Exact next action.

A fresh Claude session should be able to resume from these materials without relying on previous chat history.

If a chapter or task cannot be completed within the current session, preserve a clear checkpoint.

Do not fabricate completion.

Do not shorten technical explanations merely because the project is large.

Do not waste tokens on repetitive progress announcements.

---

# PART H — FINAL STANDARDS

## 20. What Successful Completion Means

I should eventually possess:

1. A clear, accurate explanation of what my QEC project actually investigates.
2. A three-volume textbook suitable for a serious first-year undergraduate.
3. Mathematical derivations and worked examples that develop real understanding.
4. A detailed connection between textbook concepts and the actual implementation.
5. A scientific explanation of the project's main experimental findings.
6. A realistic roadmap for developing genuine independent contributions.
7. Exercises and self-assessments that allow me to verify my understanding.
8. A reusable collection of editable learning resources and PDFs.
9. A practical path from beginner-level understanding to selected independent technical work.
10. An honest distinction between established theory, AI-generated implementation, simulated observations, and my eventual human contributions.

Remember that the objective is NOT to produce the longest possible book.

The objective is to create the **most effective, trustworthy, logically organized learning resource** for understanding this specific project.

Avoid both extremes: superficial summaries and unnecessarily advanced explanations.

Do not manufacture difficulty, and do not skip genuinely difficult concepts.

Teach carefully.

Verify carefully.

Use the real repository.

---

## 21. Begin Now

Start by inspecting the repository and understanding its actual current state.

Then:

1. Produce a concise repository audit and research-question map.
2. Create the first version of the standalone project explanation.
3. Create the detailed three-volume syllabus.
4. Establish the learning-companion directory and progress manifest.
5. Begin drafting Volume I with the required level of detail and verification.

Continue through the logical stages as far as you can while preserving quality and saving completed work.

Do not require my approval after every individual chapter unless a genuinely consequential decision or ambiguity requires my input.

Do not modify the original scientific implementation without permission.

At the end of each session, briefly report:

- What was completed and where it was saved.
- What was verified.
- What remains incomplete.
- Any important unresolved issues.
- The exact next action for a future session.

Your priority is to help me become someone who genuinely understands, can evaluate, and can eventually contribute to this project — rather than someone who merely possesses a sophisticated AI-generated repository.