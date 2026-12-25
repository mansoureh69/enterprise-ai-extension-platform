---
name: architecture-design
description: Design or change the architecture for approved requirements: module boundaries, data flow, technology choices and ADRs (Nygard format, local ADR-nnn series), consistent with the enterprise ADRs. Prepares GATE 2. Use after GATE 1 is valid.
argument-hint: "<task-id>"
---

# Architecture design

## Purpose
Produce the architecture and decision records the human approves at GATE 2.

## Required inputs
- GATE 1 `valid` (`gate.py status`).
- Approved FR/NFR/US for the task.
- `docs/design/architecture-overview.md`, `data-flow.md`, `adrs/README.md` and ADRs, `enterprise-ai-architecture-docs/` (technology constitution, ENT-ADRs, security architecture).
- Threat model from `security-engineer` (run in parallel by the orchestrator).

## Execution steps
1. Identify which requirements need architectural decisions versus component-level design.
2. For each decision: context, at least two real alternatives (including "do nothing / boring option"), decision, consequences, costs accepted, related FR/NFR and ENT-ADR.
3. Write each as a new ADR in `docs/design/adrs/` with the next free number and `status: "proposed"`. Never edit an accepted ADR; to change one, write a superseding ADR and note the supersession as pending.
4. Update `architecture-overview.md` and `data-flow.md` where the structure or flows change. Mark unverified third-party claims `UNVERIFIED` and out-of-increment items `FUTURE`.
5. Update `adrs/README.md` index.
6. Cross-check against the security threat model; list every unaddressed threat.
7. Return to the orchestrator: file list, decisions summary, open questions. Orchestrator requests G2 and stops.

## Expected outputs
Proposed ADRs, updated architecture overview and data flow, ADR index, decision summary in the task folder, G2 request.

## Acceptance criteria
- Each ADR has one decision, real alternatives and stated costs.
- No contradiction with accepted ADRs (ADR-001..004) or ENT-ADRs without an explicit superseding proposal.
- Every new FR/NFR is addressed by an ADR, the overview or a planned CS.
- Security threats from the threat model are mitigated or listed as accepted risks for the human.

## Failure conditions
- GATE 1 not valid.
- Requirement cannot be met within the enterprise constraints: stop and escalate.
- Hook denies a write (for example to an accepted ADR): do not work around it; report it.
