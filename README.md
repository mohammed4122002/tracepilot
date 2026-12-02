# TracePilot

**AI observability and evaluation for LLM applications and agents.**

MVP foundation (v0.1.0). This is an actively developed portfolio project, not yet a hosted production service.

## Features
- User registration and JWT authentication
- Project isolation and project-scoped API keys (only SHA-256 hashes are persisted)
- Trace/span ingestion with idempotency support
- Trace listing and detail APIs
- Token usage and estimated model cost summaries
- Evaluation records
- Next.js dashboard shell
- Docker Compose and GitHub Actions CI

## Architecture
```text
AI application -- X-API-Key --> FastAPI modular monolith
                                  |-- Auth / Projects
                                  |-- Trace ingestion / Spans
                                  |-- Cost estimation / Evaluations
                                  +-- SQLAlchemy --> PostgreSQL
Next.js dashboard -------- REST API (JWT)
```

A modular monolith is intentional: clear domain boundaries without premature microservice operations.

## Run locally
Requirements: Docker Engine and Docker Compose.
1. Copy `.env.example` to `.env`.
2. Replace `JWT_SECRET` and the database password with unique values.
3. Run `docker compose up --build`.
4. API docs: http://localhost:8000/docs
5. Dashboard: http://localhost:3000

## API
- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`
- `GET|POST /api/v1/projects`
- `POST /api/v1/projects/{project_id}/keys`
- `POST /api/v1/ingest/traces` (X-API-Key)
- `GET /api/v1/projects/{project_id}/traces`
- `GET /api/v1/traces/{trace_id}`
- `POST /api/v1/traces/{trace_id}/evaluations`
- `GET /api/v1/projects/{project_id}/analytics`

Create an account, project, and API key using the OpenAPI docs, then send telemetry to the ingest endpoint.

## Security
Passwords use Argon2. Raw API keys are returned once and only hashes are stored. Dashboard queries enforce project ownership. Never send credentials, secrets, payment data, or sensitive personal information in telemetry. Before public production use, configure HTTPS, secret management, backups, rate limiting, retention, monitoring, and managed database operations.

## Development
Backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
Tests: `cd backend && pytest -q`
Frontend: `cd frontend && npm install && npm run dev`

## Roadmap
- [x] API foundation, auth, projects, API keys
- [x] Trace/span ingestion, trace explorer APIs
- [x] Cost estimates and evaluation records
- [x] Docker Compose and CI workflow
- [ ] Alembic migrations wired into deployment
- [ ] Frontend authentication and live API integration
- [ ] OpenTelemetry exporter compatibility
- [ ] Background ingestion, retention, load and security tests

Model prices in the demo catalog are illustrative defaults, not billing-grade data. Verify provider pricing before relying on cost figures.

## License
MIT.
