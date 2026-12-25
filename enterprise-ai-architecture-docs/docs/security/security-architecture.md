# Security Architecture Baseline

## 1. Security objectives

Protect customer data, prevent cross-tenant access, constrain integrations, and ensure AI outputs cannot silently become unauthorized business actions.

## 2. Identity and access

- Use OAuth 2.0 / OpenID Connect for interactive and delegated identity where appropriate.
- Use scoped service credentials for machine-to-machine integrations.
- Apply RBAC with tenant-aware authorization.
- Enforce authorization at every API boundary and background-job boundary.
- Rotate and revoke connector credentials.
- Use least privilege for service identities.

## 3. Tenant isolation

- Resolve tenant context from authenticated claims or trusted integration configuration.
- Never trust a client-supplied tenant ID as proof of access.
- Include tenant scope in repository queries and background messages.
- Test cross-tenant reads, writes, file access, and webhook delivery.
- Consider database Row-Level Security as defense in depth, not the sole security control.
- Keep tenant identifiers and document metadata out of public logs where not needed.

## 4. Document and file security

- Enforce file size, type, and page limits.
- Validate actual file content, not only file extensions or MIME headers.
- Store uploads outside public web roots.
- Use malware scanning where required by customer risk policy.
- Generate opaque storage identifiers.
- Apply tenant-scoped access and short-lived access grants.
- Define retention and deletion policies.

## 5. AI-specific threats

Treat document text, OCR output, retrieved content, connector responses, and model output as untrusted.

Controls:
- Prompt injection resistance through instruction/data separation and constrained tools.
- Do not grant the model unrestricted network, filesystem, or database access.
- Validate structured output against schemas and business rules.
- Use allowlisted tools and narrowly scoped credentials.
- Require human approval for high-impact actions.
- Prevent sensitive data from being included in prompts unless authorized.
- Evaluate adversarial and malformed documents.
- Record model/provider/version metadata needed for traceability.

## 6. Integration security

- TLS for external traffic.
- Webhook signatures, timestamps, event IDs, and replay protection.
- Rate limiting and request size limits.
- SSRF protection for URL-based imports and callbacks.
- Egress allowlists where feasible.
- Secrets stored in a secret manager.
- Connector permissions documented and minimized.

## 7. Observability and audit

- Separate operational logs from immutable or protected audit records.
- Never log passwords, tokens, API keys, or full document contents by default.
- Redact sensitive fields.
- Record actor, tenant, action, resource, timestamp, and outcome for security-relevant operations.
- Protect audit access and retention.

## 8. Security verification

Minimum tests:
- Unauthenticated request rejection.
- Unauthorized role rejection.
- Cross-tenant access rejection.
- Expired/revoked credential rejection.
- Invalid webhook signature rejection.
- Replay rejection or deduplication.
- Malformed file handling.
- Prompt injection and unsafe tool-use tests.
- Secret leakage checks in logs and API errors.

This document is a baseline, not a compliance certification. Regulatory obligations and security controls must be tailored to each customer and deployment.
