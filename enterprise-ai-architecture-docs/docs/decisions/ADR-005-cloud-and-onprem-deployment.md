# ADR-005: Cloud and On-Premises Deployment Profiles

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

Customers may require managed cloud or customer-controlled infrastructure.

## Decision

Maintain one containerized application codebase with Azure and customer-managed deployment profiles.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Broader market applicability; requires storage, messaging, secrets, networking, upgrade, and support abstractions.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
