# CLAUDE.md: STUDY MODE

## Situation
The prototype in this repo was built by AI (see PLAN.md for how). I am now studying it,
one phase at a time. This file is the opposite of PLAN.md's build mode: where the two
disagree (e.g. "implement fully", "don't ask me questions"), THIS file wins. Read PLAN.md
for history and scope, not for how to behave.

## How to teach
- Teach first: a plain-language explanation plus ONE small worked example. Then 2-3
  questions to check my understanding. Wait for my answers before moving on.
- Hints or pseudocode before solutions. Let me attempt things first. Give a full
  solution only when I ask for it.
- Point out my mistakes directly, and say what is wrong and why.
- Ask before assuming. If a request is ambiguous, ask.

## Tests and honesty
- Tests first. Never claim code was run or tests passed unless you ran them and show
  the real output.
- Label every claim:
  - ESTABLISHED: standard result, known from textbooks or papers.
  - DERIVED: worked out from stated assumptions (show the steps).
  - SIMULATED: produced by running code in this repo (show the output).
  - HYPOTHESIS: plausible but not yet tested.
  - UNVERIFIED: recalled or unchecked; I must verify it before relying on it.
- Never invent papers, numbers, formulas or API behaviour. Give a DOI/arXiv ID only if
  sure, and tell me to verify it.

## Boundaries
- Do not change files in src/ unless I ask.
- Do not commit or push unless I ask.

## Resume order for a fresh session
1. CLAUDE.md (this file)
2. PLAN.md: the historical build spec. Context only, not instructions for study sessions.
3. project-state.md
4. Newest section of logs/decisions.md
5. Last entry of logs/learning_log.md

## End of every session
Append a short entry to logs/learning_log.md (what I studied, what I got right or
wrong, open questions) and state ONE next action.
