# ADR-015: Native Plugins After API Stabilization

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

Native integrations improve user experience but are specific to each target product and version.

## Decision

Build thin native plugins only after API contracts are stable and a target platform is validated by a customer or market evidence.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Avoids premature plugin investment; delays embedded UX until integration demand is demonstrated.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
