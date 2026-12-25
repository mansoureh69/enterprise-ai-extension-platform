---
id: "ADR-013"
title: "Keep personal files out of the package and repo"
type: "adr"
status: "proposed"
version: "1.1"
created: "2026-12-20"
updated: "2026-12-20"
author: "adr-author-agent"
supersedes: []
superseded_by: ""
satisfies_nfr: ["NFR-005", "NFR-009"]
satisfies_fr: ["FR-006"]
evidence: "inferred"
---

# ADR-013: Keep personal files out of the package and repo

## Status
PROPOSED (revised 2026-12-20 per user direction: MOVE, never delete). The human accepts or redirects it at the Design sign-off.

## Context
`src/document_intelligence_ai/docs/` holds a personal resume PDF. It is inside the package, so `uv_build` would ship it in the wheel and sdist (UNVERIFIED: not built to confirm), and it is not gitignored (CLAUDE.md gotcha; NFR-005; US-011). The repo has zero commits, so history is still clean. Agents are deliberately not allowed to open, move or delete the file, so its contents are unverified.

## Decision
We will MOVE the file outside the repository; it is NOT deleted. A human performs the move; agents never open, move or delete personal documents.
- Exact current path: `D:\Projects\source\document-intelligence-ai\src\document_intelligence_ai\docs\mansoureh-esmaeili-resume.pdf`
- Required manual action: the human moves this file to a location outside `D:\Projects\source\document-intelligence-ai` (for example their personal documents folder), then confirms to the orchestrator. Do this before the first commit.
We will also keep the ignore rules: `.gitignore` entries for `local/` and package-level `*.pdf`, synthetic test fixtures only under `tests/fixtures/` with a `!tests/fixtures/*.pdf` exception, and a CI/build check that lists the wheel and sdist contents and fails if a PDF is present (ADR-014). `.dockerignore` mirrors the rules (ADR-015).

## Alternatives considered
- Delete it: rejected by the user; the owner needs the document.
- Move to a gitignored `local/` folder in the repo: convenient, but one `git add -f` or Docker `COPY .` away from leaking; second choice only.
- Exclude via uv_build config only: insufficient; the file stays committable and the rule is easy to break.

## Consequences
- Easier: packaging stays clean and the check is automated.
- Accepted cost: manual move by the human now; a `.gitignore` PDF rule needs the fixture exception; `.dockerignore` must mirror it.
- NFR-005 is currently NOT met until the file is moved (FUTURE action by the human, blocking the first commit).

## Open questions for the human
Answered by the user and removed: delete vs move (move).
1. UNRESOLVED: destination of the moved file (human's choice; nothing in the repo depends on it).
2. UNRESOLVED: confirmation that the move happened; the wheel/sdist content check can only be run after Develop adds the build step (FUTURE).
