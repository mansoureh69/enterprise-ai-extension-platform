# Enterprise AI Extension Platform — Architecture Pack

This package contains the initial architecture baseline for the Enterprise AI Extension Platform.

## Contents

- `docs/technology-constitution.md` — engineering principles, approved stack, and constraints.
- `docs/architecture/system-architecture-specification.md` — system boundaries, components, flows, contracts, and deployment model.
- `docs/architecture/integration-architecture.md` — API-first integration, connector responsibilities, and plugin strategy.
- `docs/architecture/deployment-architecture.md` — Azure and customer-managed deployment profiles.
- `docs/security/security-architecture.md` — security baseline and threat areas.
- `docs/decisions/ADR-001-...md` through `ADR-015-...md` — architecture decision records.

## Status and interpretation

These documents establish a **proposed baseline** for the first 90-day implementation. They are not a claim that every listed capability already exists. Features such as production-grade multi-tenancy, native ERP plugins, full on-premises lifecycle management, and marketplace distribution require implementation and verification.

## First implementation slice

Build a vertical slice before broadening the platform:

1. Python document extraction service with typed request/response contracts.
2. ASP.NET Core enterprise API that owns tenants, jobs, workflow state, authorization, and audit.
3. Asynchronous document-processing flow with idempotency.
4. Generic REST connector and webhook callback.
5. Docker Compose deployment for local development.
6. Automated unit, integration, and contract tests.

Choose the first commercial ERP or business application only after customer discovery confirms the target platform.
