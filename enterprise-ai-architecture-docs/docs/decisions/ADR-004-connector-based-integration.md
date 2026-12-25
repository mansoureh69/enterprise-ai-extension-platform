# ADR-004: Connector-Based Integration

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

Commercial and custom enterprise applications expose different APIs, data models, and authentication methods.

## Decision

Use connectors as adapters around canonical platform contracts. Keep AI logic in the platform core.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Reusable AI capabilities and isolated target-specific complexity; connector maintenance remains product-specific.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
