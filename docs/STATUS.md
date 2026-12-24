# Development status

Last updated: 2026-12-24

## Baseline

The supplied `tg-analytics-starter.zip` remains the original project scaffold. The repository keeps the agreed stack: FastAPI + aiogram 3, React + TypeScript + Vite, PostgreSQL + SQLAlchemy 2 + Alembic, Telegram Mini App, one owner, Bot API only in V1.

## Implemented

- Telegram Mini App `initData` signature, age, duplicate-key, and user-ID validation with regression tests.
- GitHub Actions for backend tests and frontend production build.
- Alembic initial schema for channels, subscriber snapshots, posts, reaction snapshots, and processed update IDs.
- Docker Compose startup applies migrations before API startup.
- Owner-only channel list/add/disable API. Add verifies the resolved chat is a channel and the bot is an administrator or creator.
- Bot API collector for channel posts, edits, aggregate reaction count updates, and periodic subscriber-count snapshots for active channels.\n- Telegram update_id is propagated through aiogram update middleware and claimed in the same PostgreSQL transaction as the corresponding post/reaction write via processed_updates; duplicate deliveries are ignored.\n- Reaction snapshots preserve previously seen emoji keys and explicitly record zero when a reaction disappears from the current aggregate state.
- Mini App now loads Telegram WebApp JS, sends raw `initData` to the backend, displays API errors, lists channels, adds channels, and disables monitoring.
- Dashboard endpoint now queries persisted subscriber snapshots and posts. It returns null plus `Unavailable` when subscriber data is missing, and labels derived 7-day growth as `Calculated`.

## Verification

- GitHub Actions for channel API commits `9d42ab9`, `fb1d7ab`, `3b605d1`, and docs commit `7e6d903` completed successfully (backend tests and frontend build).
- Runs for the 2026-12-24 dashboard/API and Mini App commits are queued at the time of this update. Do not treat them as passed until GitHub reports completion.
- No live Telegram bot/channel or PostgreSQL integration test has been executed in this environment.
- No local frontend build was run in this iteration.

## Important data limits

Telegram Bot API does not expose channel post views, forwards, or full historical channel analytics. Never invent them. A Bot API subscriber count is an official current observation; historical growth is calculated only from persisted snapshots. Posts and reaction counts are collected from updates after monitoring begins. Missing metrics stay null and are labeled `Unavailable`, not zero.

Telegram documents that updates are retained for no longer than 24 hours. Aggregate anonymous reaction updates require the bot to be an administrator and `message_reaction_count` to be explicitly requested in `allowed_updates`. Existing history before the bot is connected cannot be reconstructed. Source: https://core.telegram.org/bots/api#getting-updates

## Known gaps before V1

- Wire `processed_updates` into event ingestion transactionally; current post upsert and reaction snapshot unique key are only partial duplicate protection.
- Fix reaction snapshot semantics so emojis absent from a later aggregate update are explicitly recorded as zero; current collector only writes entries returned in the update.
- Start a periodic scheduler for subscriber snapshots and verify it against PostgreSQL.
- Add database-backed integration tests for channel lifecycle, dashboard aggregation, migrations, and collector transactions.
- Verify frontend/API end-to-end inside Telegram with a real bot and a real channel.
- Add post history and reaction analytics endpoints; replace the remaining minimal dashboard with useful charts and comparisons.
- Add reports, notification rules, production HTTPS deployment, backup/restore, and operational monitoring.
- Complete dependency/license inventory for any third-party source reuse. No unverified external repository code has been copied.

## Operational notes

- Repository visibility is public. Do not put secrets, bot tokens, or real `.env` files in Git.
- Production Mini App requires an HTTPS URL.
- Bot polling must run as one instance.
- No real Telegram credentials were used in CI.


## Latest implementation increment

- Added transactional update claiming: the processed_updates insert is executed in the same SQLAlchemy session/transaction as post or reaction persistence. A duplicate update_id returns without writing data.
- Added aiogram update middleware to expose the current Telegram update ID to collector functions.
- Added periodic subscriber snapshots for active channels. Default interval is 6 hours; values below 5 minutes are clamped to 5 minutes. Each channel is isolated so one inaccessible channel does not stop the rest.
- Added unit coverage for update-claim SQL construction and reaction-state normalization.
- CI status for the latest commit must be checked in GitHub Actions before treating the changes as verified. No live PostgreSQL or Telegram credentials were used.
