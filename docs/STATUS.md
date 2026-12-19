# Development status

Last updated: 2026-12-19

## Baseline

The supplied `tg-analytics-starter.zip` is the project scaffold and remains the source of truth. It contains a FastAPI/aiogram backend, SQLAlchemy entities, Telegram Mini App authentication, a React/Vite UI, Docker Compose, and initial product constraints.

## Work started

- Added root pytest configuration so tests can import the backend package consistently from the repository root.
- Expanded Telegram Mini App authentication tests for valid signatures, tampering, missing fields, and stale/future timestamps.
- Added GitHub Actions CI for backend tests and frontend production build.

## Known gaps (not yet implemented)

- Database migrations and lifecycle management.
- Channel onboarding and bot-admin permission verification.
- Bot update ingestion, update idempotency, and persistent collectors.
- Subscriber snapshots and reaction history collection.
- Authenticated API endpoints backed by PostgreSQL.
- Real dashboard data and channel management UI.
- Report generation and notification rules.
- Production deployment, HTTPS, backup/restore, and operational monitoring.

## Data integrity rules

Never infer views, forwards, or historical channel statistics from Bot API data. Missing metrics must remain unavailable (`null`) rather than being represented as zero. Store collection timestamps and source/provenance for every collected metric.
