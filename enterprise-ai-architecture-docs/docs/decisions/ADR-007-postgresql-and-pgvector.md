# ADR-007: PostgreSQL and pgvector

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

The platform needs reliable operational persistence and vector retrieval without unnecessary infrastructure.

## Decision

Use PostgreSQL as the default operational database and pgvector for initial vector workloads.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Fewer moving parts; evaluate dedicated vector infrastructure only when measured scale or retrieval requirements justify it.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
