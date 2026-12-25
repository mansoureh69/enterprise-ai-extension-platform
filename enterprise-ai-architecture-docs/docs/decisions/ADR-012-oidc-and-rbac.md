# ADR-012: OIDC and Tenant-Aware RBAC

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

Human users and service integrations require secure, auditable access.

## Decision

Use OAuth 2.0/OIDC where appropriate, scoped machine credentials, and tenant-aware RBAC.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Standard identity model; customer identity federation and permission mapping require connector-specific configuration.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
