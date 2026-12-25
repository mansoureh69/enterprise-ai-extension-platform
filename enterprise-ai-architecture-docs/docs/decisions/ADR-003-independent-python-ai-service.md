# ADR-003: Independent Python AI Service

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

AI libraries and model workflows are strongest in Python, while enterprise business capabilities align with the existing C# expertise and stack.

## Decision

Deploy Python/FastAPI as a separate AI execution service. Keep tenant, workflow, approval, and audit ownership in ASP.NET Core.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Independent AI iteration and scaling; introduces service-to-service contracts, failure handling, and deployment overhead.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
