# ADR-010: Human-in-the-Loop for Consequential Decisions

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

Extraction and model outputs can be uncertain and must not be mistaken for business approval.

## Decision

Represent AI results, validation status, and approval status separately. Require configured human approval for consequential workflows in the MVP.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Improves accountability and trust; adds review UX and workflow state.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
