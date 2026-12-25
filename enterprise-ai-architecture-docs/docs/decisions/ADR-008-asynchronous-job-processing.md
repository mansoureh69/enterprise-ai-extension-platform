# ADR-008: Asynchronous Processing for Long-Running Work

- Status: Accepted as initial architecture baseline
- Date: 2026-12-19
- Decision owners: AI Engineering / Architecture

## Context

Document and AI workflows can exceed normal HTTP request durations and need retries.

## Decision

Use job-based asynchronous processing with a broker for long-running work; return job identifiers and expose status/result APIs.

## Alternatives considered

- Implementing the capability independently inside every customer integration.
- Choosing a different architectural approach with more coupling or operational complexity.
- Deferring the decision until later, which would risk inconsistent implementation.

## Consequences

Resilient user experience; requires idempotency, outbox, dead-letter, retry, and operational tooling.

## Implementation notes

- Add automated tests for the relevant boundary.
- Document configuration and operational behavior.
- Revisit this ADR if customer requirements or measured production evidence materially change the trade-offs.
