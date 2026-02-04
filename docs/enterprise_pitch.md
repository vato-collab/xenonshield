# Enterprise Pitch: XenonShield

## Why Fortune 500 Buyers Care
- Near real-time anomaly detection with explainable risk scoring.
- Multi-tenant isolation for business units or subsidiaries.
- Built-in case management for security operations workflows.
- Demo mode runs on commodity hardware but scales vertically and horizontally.

## Scaling Path (Enterprise-Grade)
- **Kafka / Kinesis**: Replace REST ingest with streaming topics for high volume.
- **Redis / Stream Cache**: Use Redis for rate limiting, websocket fan-out, and low-latency model state.
- **Postgres / Aurora**: Swap SQLite with Postgres using the provided SQLAlchemy models + Alembic migrations.
- **Vector DB**: Store embeddings for entity resolution and behavior similarity search (Pinecone, pgvector).
- **SIEM / SOAR**: Export alerts to Splunk, Sentinel, or Chronicle via webhook connectors.
- **Model Ops**: Serve models using a separate inference service with model registry + A/B testing.

## Compliance & Security Alignment
- SOC 2 control mapping for audit logging and RBAC.
- Data residency with tenant partitioning.
- Ready for token-based auth and SSO providers (OIDC/SAML).
