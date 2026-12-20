# Development status

Last updated: 2026-12-20

## Baseline

The supplied `tg-analytics-starter.zip` remains the project scaffold and source of truth. The repository contains the core FastAPI/aiogram backend, SQLAlchemy entities, Telegram Mini App authentication, React/Vite frontend, and Docker Compose setup.

## Implemented

- Root pytest configuration.
- Telegram Mini App `initData` signature, age, duplicate-key, and user-ID validation with regression tests.
- GitHub Actions workflow for backend tests and frontend production build.
- Initial Alembic configuration and migration for the current SQLAlchemy persistence entities: channels, subscriber snapshots, posts, reaction snapshots, and processed update IDs.
- Backend image now includes migration assets.
- Docker Compose starts the API only after applying `alembic upgrade head`.

## Verification

- Previous CI run for commit `3edde352a3cd800577d933573ac4f56e4697fd0c`: backend tests and frontend build both passed.
- CI runs for the Alembic/migration commits are queued at the time of this update; their outcome is not yet verified.
- No live PostgreSQL migration has yet been executed in this environment.

## Known gaps (not yet implemented)

- Channel onboarding and bot-admin permission verification.
- Bot update ingestion, update idempotency in the actual handlers, and persistent collectors.
- Scheduled subscriber snapshots and reaction history collection.
- Authenticated API endpoints backed by PostgreSQL.
- Real dashboard data and channel management UI.
- Report generation and notification rules.
- Production deployment, HTTPS, backup/restore, and operational monitoring.
- Full OSS dependency/reuse audit and license inventory.

## Data integrity rules

Never infer views, forwards, or historical channel statistics from Bot API data. Missing metrics must remain unavailable (`null`) rather than being represented as zero. Store collection timestamps and source/provenance for every collected metric. Distinguish Official, Collected, Calculated, and Unavailable values in the UI and API.
