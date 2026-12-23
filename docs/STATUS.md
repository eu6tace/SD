# Development status

Last updated: 2026-12-23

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

- Channel onboarding and bot-admin permission verification via owner-only API: implemented; live Telegram verification remains untested.
- Update idempotency in the actual handlers (the `processed_updates` table exists but is not yet wired into ingestion).
- Scheduled subscriber snapshots and reaction history collection.
- Authenticated API endpoints backed by PostgreSQL: channel list/add/disable and dashboard channel list are implemented; live database/API integration remains untested.
- Real dashboard data and channel management UI.
- Report generation and notification rules.
- Production deployment, HTTPS, backup/restore, and operational monitoring.
- Full OSS dependency/reuse audit and license inventory.

## Data integrity rules

Never infer views, forwards, or historical channel statistics from Bot API data. Missing metrics must remain unavailable (`null`) rather than being represented as zero. Store collection timestamps and source/provenance for every collected metric. Distinguish Official, Collected, Calculated, and Unavailable values in the UI and API.

## Channel API behavior

- The owner can list channels, add a public `@username` or numeric chat ID, and disable monitoring without deleting history.
- Add-channel checks that the resolved chat is a channel and that the bot is an administrator or creator before persisting it.
- Channel ID parsing has isolated unit tests. No real bot token or live channel was used in CI.
