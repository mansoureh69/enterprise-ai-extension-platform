---
id: "DI-002"
title: "Pydantic v2"
type: "dependency-interface"
status: "review"
version: "1.0"
created: "2026-12-20"
author: "component-spec-author-agent"
package: "pydantic"
version_constraint: ">=2.14.4"
satisfies_fr: ["FR-005", "FR-006"]
satisfies_nfr: ["NFR-004", "NFR-008", "NFR-009"]
constrained_by_adrs: ["ADR-004", "ADR-007"]
---

# DI-002: pydantic

**Status:** declared, locked at 2.14.4 (pydantic-core 2.50.5), not yet imported. API names are standard Pydantic v2 and were NOT re-verified against current docs (Context7 unavailable); confirm before implementation.

## Purpose
Schemas and validation for the HTTP contract (CS-005), settings validation (CS-008) and the RFC 9457 Problem Details model.

## Classes/Methods/Functions Used (planned)
- `BaseModel`, `ConfigDict(extra="forbid", frozen=True)`, `Field(ge=0)`.
- `BaseModel.model_validate`, `model_dump`, `model_dump_json`, `model_json_schema` (snapshot test).
- `ValidationError`.
- `StrEnum`/`Literal` types for error codes and statuses.
- Optional `pydantic-settings` (separate package, NOT in manifest, unverified); proposal avoids it by validating `os.environ` through `BaseModel`.

## Data Exchanged
Python dicts and datetimes in; validated model instances and JSON out. Timestamps are `datetime` values serialised to ISO-8601; the exact UTC suffix (`+00:00` vs `Z`) must be pinned by a test.

## Why This Dependency
Required by FastAPI and chosen as the single contract source (ADR-007). To replace: dataclasses plus hand-written validation and a hand-maintained OpenAPI schema; FastAPI itself requires Pydantic, so replacement implies replacing DI-001 too.
