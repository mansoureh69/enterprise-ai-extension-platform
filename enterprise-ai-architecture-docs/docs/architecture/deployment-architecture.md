# Deployment Architecture

## 1. Deployment goals

- Same application codebase across Azure and customer-managed environments.
- Explicit infrastructure adapters and configuration.
- Reproducible container builds.
- Documented operational prerequisites.
- Secure secrets and data handling.

## 2. Azure reference profile

Candidate components:
- Web frontend: container hosting appropriate to the application.
- Enterprise API: Azure Container Apps or another managed container runtime.
- AI service: separate container workload, independently scalable where justified.
- PostgreSQL: Azure Database for PostgreSQL.
- Object storage: Azure Blob Storage.
- Messaging: Azure Service Bus.
- Secrets: Azure Key Vault.
- Telemetry: OpenTelemetry with Azure-compatible backend.

Select final services after workload, networking, data residency, availability, and cost requirements are known.

## 3. On-premises reference profile

Initial supported baseline:
- Linux host or VM with Docker Engine and Docker Compose.
- Enterprise API container.
- AI service container.
- Web frontend container.
- PostgreSQL with pgvector.
- RabbitMQ if asynchronous messaging is enabled.
- S3-compatible object storage where needed.
- OpenTelemetry Collector.
- Customer-managed TLS certificates and secrets.

A local filesystem may be used for development only; production storage must have backup and durability characteristics defined.

## 4. Configuration

Configuration must be externalized:
- Environment variables for non-secret runtime settings.
- Secret manager or protected secret files for credentials.
- Separate profiles for cloud and on-prem.
- No secrets committed to source control.
- Validate required settings at startup.

## 5. Networking

Document:
- Inbound ports and TLS termination.
- Outbound access to model providers, if permitted.
- Database and broker network boundaries.
- Proxy support where enterprise networks require it.
- Private networking options for Azure.
- Whether the deployment supports fully disconnected operation.

Do not claim air-gapped support until model distribution, image distribution, licensing, telemetry, updates, and all external dependencies have been addressed.

## 6. Operations

Every supported deployment needs:
- Health and readiness checks.
- Structured logs.
- Metrics and distributed traces.
- Backup and restore instructions.
- Upgrade and rollback procedures.
- Data retention and deletion procedures.
- Capacity and resource guidance.
- Incident and support runbooks.

## 7. First 90-day scope

- Local Docker Compose development environment.
- One Azure proof of concept.
- One documented on-premises reference deployment.
- Basic backup/restore validation.
- No Kubernetes requirement.
- No promise of zero-downtime upgrades in the MVP.
