# Development status

Last updated: 2026-12-27

## Current roadmap position
- Current stage: Stage 3 — API and analytics data correctness.
- Current work block: PostgreSQL-backed integration coverage for subscriber/post history APIs.
- The canonical task order is in [ROADMAP.md](ROADMAP.md); chronological changes are in [CHANGELOG.md](CHANGELOG.md).
- ROADMAP/CHANGELOG were absent in the repository at audit time and have now been added from the existing verified status and commit history.

## Baseline and decisions
The supplied tg-analytics-starter.zip is the project scaffold. The agreed V1 stack remains Python, FastAPI, aiogram 3, React, TypeScript, Vite, Tailwind, PostgreSQL, SQLAlchemy 2, Alembic and Telegram Mini App. One owner is supported. V1 uses Telegram Bot API only; MTProto is deferred to V2.

## Implemented
- Telegram Mini App initData validation (signature, age, duplicate keys and owner ID).
- Owner-only channel list/add/disable API. Adding a channel verifies its type and bot administrator/creator status through Bot API.
- Initial Alembic schema for channels, subscriber snapshots, posts, reaction snapshots and processed update IDs.
- Docker Compose startup applies migrations before API startup.
- Bot collector for channel posts, edited posts and aggregate reaction-count updates.
- Telegram update IDs are propagated through aiogram update middleware and claimed transactionally with post/reaction writes; duplicate deliveries are ignored.
- Reaction state keeps previously observed emoji keys and writes zero when an emoji disappears from the current aggregate payload.
- Periodic subscriber snapshots for active channels; default interval is six hours, minimum five minutes. Per-channel failures are logged and do not stop other channels.
- Dashboard summary with explicit data availability labels.
- API history endpoints for channel posts (paginated) and subscriber snapshots.
- Mini App can expand a channel and view collected posts, latest collected reaction state and subscriber history chart.

## Data semantics and limitations
- Official: values returned directly by Telegram Bot API, such as a subscriber count observed by getChatMemberCount.
- Collected: posts and aggregate reaction states received after monitoring is enabled.
- Calculated: derived values such as subscriber growth between stored snapshots.
- Unavailable: values not exposed by Bot API or not yet collected. Missing data must remain null/Unavailable, never be represented as a factual zero.
- Bot API does not provide channel post views, forwards, or a full historical archive of channel analytics. Post/reaction history begins only after the bot is connected and receives updates. Telegram pending updates are retained no longer than 24 hours; aggregate reaction-count updates require the bot to be an administrator and the update type to be explicitly requested in allowed_updates.

## Verification
- Run 72: backend tests and frontend production build passed.
- Run 73: backend tests and frontend production build passed.
- Run 75 (commit 23669823): backend tests, frontend production build, and PostgreSQL 16 Alembic migration smoke test all passed.
- PostgreSQL history API tests: run 78 passed 2/3; failure was asyncpg connection reuse across event loops. Commit 7240337 disposes engine pool after each test; run 80 checks the fix. Added transactional tests for channel disable, duplicate Telegram update IDs and rollback; pending CI.
- Live Telegram/bot/channel and production physical verification is deferred until the owner returns home; automated development continues.
- No live Telegram bot/channel or production deployment test has been executed in this environment.
- Frontend dependencies still use latest; npm lockfile and dependency/license inventory remain outstanding.
- No real credentials or .env files are committed.

## Remaining before V1
See the ordered tasks and dependencies in ROADMAP.md. Key remaining work: PostgreSQL integration coverage for collector transactions and API lifecycle; reaction-history visualization; retry/backoff and health checks; pinned frontend dependencies and license inventory; live Telegram verification; deployment, HTTPS, backup/restore, monitoring and security review.

## Operational notes
- The bot polling process must run as a single instance.
- Production Mini App requires HTTPS.
- Never commit bot tokens, owner secrets or real .env files.
- Third-party source code has not been copied without license review.
