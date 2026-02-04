# XenonShield — Alien-Grade Fraud Anomaly Detection

XenonShield is a production-minded, enterprise-style fraud anomaly platform with a cinematic, real-time Ops Console. It runs locally on macOS (Apple Silicon) with demo data and no paid services required.

## Features
- Real-time ingest + websocket live alert feed.
- Rule engine (velocity, amount threshold, device mismatch, impossible travel).
- Unsupervised models (IsolationForest + RobustScaler).
- Time-series anomalies (rolling z-score + change-point detection).
- Risk scoring 0–100 with explainability reasons and severity mapping.
- Multi-tenant data isolation.
- Case management with notes and CSV export.
- JWT auth with RBAC, refresh tokens, audit logging, rate limiting, metrics + health.

## Architecture
See `docs/architecture.md` for the ASCII diagram and threat model.

## Security Notes
- JWT tokens are used via Authorization header, so CSRF is not applicable (no cookies).
- If you switch to cookie-based auth, enable CSRF protection on state-changing endpoints.
- Login lockout and password policy settings are configurable via `.env`.

## Quickstart (macOS)

### 1) Backend (FastAPI)
```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --app-dir backend
```
If you are upgrading the schema, remove the local SQLite file first:
```bash
rm -f xenonshield.db
```
For enterprise defaults, copy `.env.enterprise` to `.env` before starting.

### 2) Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```

### 3) Seed demo data
```bash
. .venv/bin/activate
python scripts/seed_demo.py --tenant orion-bank --count 400 --fraud 0.3 --seed 7
```

### Credentials
Demo credentials are only created when `DEMO_MODE=true`. In enterprise mode, create users via your IAM/SSO flow.

### URLs
- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`

## Docker Compose
```bash
docker compose up --build
```

## Enterprise Docker Compose (Postgres + Redis)
```bash
docker compose -f docker-compose.enterprise.yml up --build
```

## API Highlights
- `POST /api/events` (ingest)
- `POST /api/demo/attack?tenant_id=orion-bank` (sample attack)
- `GET /api/alerts?tenant_id=orion-bank`
- `POST /api/cases`
- `POST /api/auth/refresh`
- `GET /api/audit` (admin only)
- `GET /api/triage?tenant_id=...`
- `POST /api/triage/auto-assign?tenant_id=...`
- `GET /api/graph?tenant_id=...`
- `GET /api/analytics/calibration?tenant_id=...`
- `GET /metrics` and `GET /health`

## Postgres Path
Switch `DATABASE_URL` to a Postgres URL and run Alembic:
```bash
. .venv/bin/activate
alembic -c backend/alembic.ini upgrade head
```

## Observability
- Prometheus metrics: `GET /metrics`
- Optional OpenTelemetry: set `OTEL_ENABLED=true` and `OTEL_EXPORTER_OTLP_ENDPOINT`.

## Enterprise Integrations (stubs)
- Kafka: set `KAFKA_ENABLED=true`
- SIEM webhook: set `SIEM_WEBHOOK_URL=...`
- Snowflake: set `SNOWFLAKE_DSN=...`

## Non-Docker Commands (Makefile)
```bash
make backend-install
make backend-run
make frontend-install
make frontend-run
make seed
make backend-test
make backend-lint
```
