# Architecture Overview

```
                    +-------------------------+
                    |     Ops Console UI     |
                    |  Next.js + Tailwind    |
                    +-----------+-------------+
                                |
                                | REST / WebSocket
                                v
+-------------+       +-------------------------+       +---------------------+
|  Client SDK |-----> |  FastAPI Gateway        |-----> |  SQL Database       |
|  (future)   |       |  Auth / RBAC / Audit    |       |  SQLite -> Postgres |
+-------------+       +-----+-------------------+       +---------------------+
                            |
                            v
                  +-------------------------+
                  | Detection Pipeline      |
                  | Rules + Models + Scoring|
                  +-------------------------+
                            |
                            v
                  +-------------------------+
                  | Alerts / Cases          |
                  | Live Risk Stream        |
                  +-------------------------+
```

## Threat Model (High-Level)
- Spoofing: JWT validation, strong password hashing, role-based access checks.
- Tampering: Input validation + schema enforcement, audit logging on sensitive actions.
- Repudiation: Immutable audit logs for auth + case operations.
- Information disclosure: Tenant-scoped queries, least-privilege roles, avoid PII in logs.
- Denial of service: Rate limiting middleware; recommend WAF + queueing in production.
- Elevation of privilege: Role hierarchy checks, separate admin endpoints.
