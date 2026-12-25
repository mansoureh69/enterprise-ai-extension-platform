# ADR-013: OpenTelemetry Observability

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

Distributed workflows span API, queue, AI service, providers, and connectors.

## Decision

Use OpenTelemetry-compatible traces, metrics, and logs with correlation across services and jobs.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Vendor-neutral instrumentation and better diagnosis; telemetry must be redacted and tenant-safe.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
