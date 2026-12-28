# Development status

Last updated: 2026-12-28

## Current roadmap position
- Stage 3 — DONE (PostgreSQL-backed API and lifecycle integration coverage).
- Stage 4 — IN PROGRESS (reaction snapshot history API and Mini App chart implemented; CI validation pending).
- Canonical order: [ROADMAP.md](ROADMAP.md). Change history: [CHANGELOG.md](CHANGELOG.md).

## Architecture
The supplied tg-analytics-starter.zip is the scaffold. Stack remains Python, FastAPI, aiogram 3, React, TypeScript, Vite, Tailwind, PostgreSQL, SQLAlchemy 2, Alembic and Telegram Mini App. Single owner. Telegram Bot API only in V1; MTProto deferred to V2.

## Implemented
- Telegram Mini App initData validation (signature, age, duplicate keys and owner ID).
- Owner-only channel list/add/disable API; channel type and bot admin access verified through Bot API.
- Alembic schema for channels, subscriber snapshots, posts, reaction snapshots and processed update IDs.
- Docker Compose applies migrations before API startup.
- Collector persists channel posts, edits and aggregate reaction-count updates.
- Telegram update IDs are transactionally claimed with post/reaction writes; duplicates are ignored.
- Reaction state records zero when a previously observed emoji disappears from the current aggregate payload.
- Periodic subscriber snapshots; per-channel failures do not stop other channels.
- Dashboard summary with explicit data availability labels.
- API history for posts, subscriber snapshots and per-post reaction snapshots.
- Mini App dashboard, channel management, post list, subscriber history chart and reaction history chart.

## Data semantics and limitations
- Official: values returned directly by Telegram Bot API (for example getChatMemberCount).
- Collected: posts and aggregate reaction snapshots received after monitoring is enabled.
- Calculated: derived values such as subscriber growth between stored snapshots.
- Unavailable: metrics not exposed by Bot API or not yet collected; missing values are never represented as factual zero.
- Reaction chart points are per-post aggregate states observed on a specific update, not a channel-wide total.
- Bot API does not provide channel post views, forwards, or a full historical archive. Telegram pending updates are retained no longer than 24 hours. Aggregate reaction-count updates require the bot to be an administrator and explicitly requested in allowed_updates.

## Verification
- CI run 82 (2026-12-27): Backend tests, Frontend build, PostgreSQL migrations and integration tests all SUCCESS.
  https://github.com/eu6tace/SD/actions/runs/52097520014
- New reaction-history endpoint and UI chart have been pushed; their CI runs are queued/in progress as of 2026-12-28.
- No live Telegram bot/channel or production deployment test has been executed; physical verification is deferred until the owner returns home.
- Frontend dependencies still use latest; lockfile and dependency/license inventory remain outstanding.
- No real credentials or .env files are committed.

## Remaining before V1
See ROADMAP.md. Key remaining work: CI validation of reaction history, retry/backoff and health checks, pinned frontend dependencies and license inventory, security review, live Telegram verification, HTTPS deployment, backup/restore and monitoring.

## Operational notes
- Run a single polling instance.
- Production Mini App requires HTTPS.
- Never commit bot tokens, owner secrets or real .env files.
