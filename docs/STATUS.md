# Development status

Last updated: 2026-12-30

## Current roadmap position
- Stage 3 — DONE.
- Stage 4 — DONE; reaction history API and Mini App chart passed CI run 91.
- Stage 5 — IN PROGRESS; liveness/readiness separation and health tests passed in CI run 99. Added bounded retry helper for transient Telegram network/server/rate-limit errors; unit tests committed and awaiting CI.
- Canonical order: [ROADMAP.md](ROADMAP.md). Change history: [CHANGELOG.md](CHANGELOG.md).

## Architecture
The supplied tg-analytics-starter.zip is the scaffold. Stack remains Python, FastAPI, aiogram 3, React, TypeScript, Vite, Tailwind, PostgreSQL, SQLAlchemy 2, Alembic and Telegram Mini App. Single owner. Telegram Bot API only in V1; MTProto deferred to V2.

## Implemented
- Telegram Mini App initData validation (signature, age, duplicate keys and owner ID).
- Owner-only channel list/add/disable API; channel type and bot admin access verified through Bot API.
- Alembic schema for channels, subscriber snapshots, posts, reaction snapshots and processed update IDs.
- Collector persists channel posts, edits and aggregate reaction-count updates.
- Telegram update IDs are transactionally claimed with post/reaction writes; duplicates are ignored.
- Periodic subscriber snapshots; per-channel failures do not stop collection for other channels.
- Dashboard summary with explicit data availability labels.
- API history for posts, subscriber snapshots and per-post reaction snapshots.
- Mini App dashboard, channel management, post list, subscriber history chart and reaction history chart.
- /health/live reports process liveness; /health/ready and legacy /health verify PostgreSQL with SELECT 1 and return 503 when unavailable.
- `retry_async` retries only TelegramNetworkError, TelegramServerError and TelegramRetryAfter; exponential delay is bounded, while Telegram `retry_after` is honored exactly. Subscriber count collection uses this helper.

## Data semantics and limitations
- Official: values returned directly by Telegram Bot API (for example getChatMemberCount).
- Collected: posts and aggregate reaction snapshots received after monitoring is enabled.
- Calculated: derived values such as subscriber growth between stored snapshots.
- Unavailable: metrics not exposed by Bot API or not yet collected; missing values are never represented as factual zero.
- Reaction chart points are per-post aggregate states observed on a specific update, not a channel-wide total.
- Bot API does not provide channel post views, forwards, or a full historical archive. Telegram pending updates are retained no longer than 24 hours. Aggregate reaction-count updates require the bot to be an administrator and explicitly requested in allowed_updates.

## Verification
- CI run 82: Backend tests, Frontend build, PostgreSQL migrations and integration tests all SUCCESS.
- CI run 91: Backend tests, Frontend build and PostgreSQL migration/integration tests all SUCCESS.
- CI run 96: Backend tests FAILED during collection because test_health imported Settings without test environment placeholders; PostgreSQL integration and frontend jobs SUCCESS.
- Fix committed as ac522814c2820118b00056d8384cc7ce9e127d63; CI run 99 (commit 2122d0a) passed all three jobs, including health tests.
- Retry helper and tests committed on 2026-12-31; their CI validation is pending.
- No live Telegram bot/channel or production deployment test has been executed; physical verification is deferred until the owner returns home.
- Frontend dependencies still use latest; lockfile and dependency/license inventory remain outstanding.
- No real credentials or .env files are committed.

## Remaining before V1
See ROADMAP.md. Key remaining work: retry/backoff, frontend lockfile and dependency/license inventory, security review, live Telegram verification, HTTPS deployment, backup/restore and monitoring.

## Operational notes
- Run a single polling instance.
- Production Mini App requires HTTPS.
- Never commit bot tokens, owner secrets or real .env files.
