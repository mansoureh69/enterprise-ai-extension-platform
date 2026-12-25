# Sample end-to-end workflow

Example task: **"Add `GET /health/live` and `GET /health/ready` endpoints"** (FR-006, ADR-006, CS-006). Task id `20261221-health-endpoints`.

## 0. Start

Human: `/engineering-workflow add health endpoints per ADR-006`

Orchestrator:
- Runs `python .claude/scripts/gate.py status` -> e.g. all `not-approved`.
- Creates `docs/engineering/reports/20261221-health-endpoints/progress.md`.

## 1. Requirements (GATE 1)

- Delegates to `software-architect`: "Analyse FR-006 and US-007/US-008 for the health endpoints; list gaps and measurable criteria; return drafts."
- Architect notes FR-006.1 still says health is under `/api/v1` while ADR-006 moves it to `/health/*` (known conflict, design-revision item 1).
- Orchestrator updates FR-006 text and acceptance criteria, then:
  `python .claude/scripts/gate.py request G1 --out docs/engineering/reports/20261221-health-endpoints/gate-G1.md`
- **STOP.** Human reviews and runs `python .claude/scripts/gate.py approve G1 --by "Name"` in their terminal.

## 2. Architecture and threat model (GATE 2), in parallel

- `software-architect` (architecture-design): confirms ADR-006 covers the decision; no new ADR needed; flags that ADR-006 is `proposed`.
- `security-engineer` (eng-security-review, threat-model): readiness endpoint must not reveal internal paths or dependency versions; unauthenticated probes acceptable inside the cluster only.
- Orchestrator consolidates; disagreement example: architect wants readiness to check temp-dir writability, security wants no filesystem detail in the response. Resolution recorded: check it, return only `{"status": "ready"|"not_ready"}`.
- Human accepts ADR-006 by editing its status themselves (agents cannot), then the orchestrator requests G2. **STOP** for `gate.py approve G2`.

## 3. Technical design (GATE 3)

- Architect writes `docs/engineering/specs/20261221-health-endpoints.md` (routes, response models, status codes, readiness checks, tests) and updates CS-006.
- Orchestrator runs design-review; saves `design-review.md`.
- Request G3. **STOP** for approval.

## 4. Implementation

- `python-developer` implements `src/document_intelligence_ai/api/health.py` and app factory wiring per the spec. `format_python.py` formats each file; the Stop hook runs pytest/pyright/ruff.
- Developer reports one DEVIATION: spec named `create_app(settings)` but settings module (CS-008) does not exist yet; used defaults. Orchestrator classifies it as a spec change and asks the architect to amend the spec -> G3 becomes `stale` -> re-request G3.

## 5. Verification, in parallel

- `qa-engineer`: tests for 200 responses, response schema, no path leakage, readiness failure when temp dir unwritable; reports `DEF-001` (readiness returns 500 instead of 503).
- `code-reviewer`: `REV-001` major, same root cause; `REV-002` nit naming.
- `security-engineer`: no blocking findings.
- Orchestrator routes DEF-001/REV-001 to the developer, re-runs QA; closes both with evidence (test id passing).

## 6. Implementation approval (GATE 4)

```
python .claude/scripts/gate.py request G4 --evidence docs/engineering/reports/20261221-health-endpoints/qa.md docs/engineering/reports/20261221-health-endpoints/code-review.md docs/engineering/reports/20261221-health-endpoints/security-code.md --out docs/engineering/reports/20261221-health-endpoints/gate-G4.md
```
**STOP.** Human approves G4 with the same `--evidence` list.

## 7. Release (GATE 5)

- Orchestrator runs release-review: G1..G4 valid, `uv build` (prompted), wheel listing by name shows `document_intelligence_ai/docs/...` -> **blocker** (ADR-013: personal files must be moved out by the human first).
- After the human moves the files and G4 is re-approved, release checklist `docs/engineering/release/0.2.0.md` is written; request G5. **STOP.**
- Human approves G5, then commits, tags and pushes themselves.
