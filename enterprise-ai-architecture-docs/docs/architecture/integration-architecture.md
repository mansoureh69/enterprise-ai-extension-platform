# Integration Architecture

## 1. Objective

Expose reusable platform capabilities to different enterprise applications without embedding AI business logic inside each connector.

## 2. Integration modes

### API integration

Preferred first integration path. External applications call versioned REST APIs and receive synchronous acknowledgements or asynchronous job results.

### Webhook integration

The platform notifies external applications about job and workflow events. Delivery is at-least-once; consumers must deduplicate events.

### Native extension

A platform-specific extension embeds actions and review experiences into a target application's UI. It consumes the same public APIs as other clients.

### Custom/legacy integration

Use a generic REST, webhook, file-based, or scheduled adapter depending on the capabilities and constraints of the customer's system. Direct database integration is exceptional and must be read-only by default, explicitly scoped, and documented.

## 3. Connector responsibilities

A connector may:
- Authenticate to the target system.
- Translate target-specific fields into canonical platform contracts.
- Map approved platform results back to target fields.
- Handle pagination, rate limits, and target API errors.
- Maintain external identifiers and synchronization cursors.
- Implement target-specific event subscriptions.

A connector must not:
- Reimplement OCR or LLM orchestration.
- Own platform tenant authorization.
- Make unapproved business decisions.
- Bypass the platform's audit and workflow controls.
- Access another connector's private state.

## 4. Canonical contract principles

- Use explicit schema versions.
- Avoid target-product-specific fields in core domain contracts.
- Preserve source-system IDs and provenance.
- Include tenant and integration context from trusted authentication/configuration.
- Represent optional and unknown values explicitly.
- Keep confidence separate from validation status and approval status.

## 5. API shape (illustrative)

`POST /api/v1/documents/extractions`

Request metadata:
- `documentType`
- `extractionProfile`
- `sourceSystem`
- `sourceRecordId`
- document bytes or a secure upload reference

Response:
- `jobId`
- `status`
- `correlationId`

Status:
- `GET /api/v1/jobs/{jobId}`

Result:
- `GET /api/v1/jobs/{jobId}/result`

Webhook events:
- `document.extraction.completed`
- `document.extraction.failed`
- `document.review.required`
- `document.review.completed`

The exact schemas must be defined in OpenAPI and contract-tested before external release.

## 6. Webhook requirements

- HMAC signature or equivalent verifiable authentication.
- Timestamp and event ID.
- Replay protection.
- Retry with bounded exponential backoff.
- Delivery status and operational visibility.
- Secret rotation.
- Consumer deduplication.
- No sensitive document content in event payloads unless explicitly required and protected.

## 7. Native plugin strategy

Build native plugins only after:
1. A real customer or validated market segment identifies the target platform.
2. Core API contracts are stable enough.
3. The target platform's extension model and licensing constraints are understood.
4. Authentication, permissions, and upgrade compatibility are designed.

The first plugin should be a thin UI/workflow adapter, not a second implementation of the platform.

## 8. Connector lifecycle

Each connector should define:
- Connector ID and version.
- Supported target product and versions.
- Required permissions/scopes.
- Configuration schema.
- Authentication method.
- Supported capabilities.
- Health-check behavior.
- Rate-limit handling.
- Upgrade and compatibility policy.
- Data mapping documentation.

## 9. Initial implementation

Start with:
- Generic REST connector.
- Generic webhook receiver/delivery.
- One customer-like test application or sandbox.
- Contract tests and a fake target-system test double.

Do not implement several ERP connectors before validating the first target with a real integration opportunity.
