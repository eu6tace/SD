# Development status

Last updated: 2026-12-27

## Baseline and decisions

The supplied `tg-analytics-starter.zip` is the project scaffold. The repository follows the agreed V1 stack: Python, FastAPI, aiogram 3, React, TypeScript, Vite, Tailwind, PostgreSQL, SQLAlchemy 2, Alembic and Telegram Mini App. One owner is supported. V1 uses Telegram Bot API only; MTProto is deferred to V2.

## Implemented

- Telegram Mini App `initData` validation (signature, age, duplicate keys and owner ID).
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

- **Official**: values returned directly by Telegram Bot API, such as a subscriber count observed by `getChatMemberCount`.
- **Collected**: posts and aggregate reaction states received after monitoring is enabled.
- **Calculated**: derived values such as subscriber growth between stored snapshots.
- **Unavailable**: values not exposed by Bot API or not yet collected. Missing data must remain null/Unavailable, never be represented as a factual zero.

Bot API does not provide channel post views, forwards, or a full historical archive of channel analytics. Post/reaction history begins only after the bot is connected and receives updates. Telegram documents that pending updates are retained for no longer than 24 hours; aggregate reaction-count updates require the bot to be an administrator and the update type to be explicitly requested in `allowed_updates`. See https://core.telegram.org/bots/api#getting-updates.

## Verification

- GitHub Actions run 72 for commit `48e7b589167ca4e881540171078037d877562184` completed successfully on 2026-12-27: backend tests and frontend production build passed.
- GitHub Actions run 73 for commit `9bf688555ff7b685c5978b51faa026da555f672b` completed successfully on 2026-12-27: backend tests and frontend production build passed.
- A PostgreSQL migration smoke-test job has now been added to CI; its first execution is pending.
- No live Telegram bot/channel or production deployment test has been executed in this environment.
- Frontend dependencies still use `latest`; a reproducible npm lockfile and dependency/license inventory remain outstanding.
- No real credentials or `.env` files are committed.

## Remaining before V1

1. Add database-backed integration tests for channel lifecycle, pagination, snapshot history and collector transactions.
2. Run the new PostgreSQL migration job and fix any migration/runtime failures.
3. Add meaningful reaction-history visualization using only collected snapshots.
4. Add robust collector/scheduler retry/backoff and operational health checks.
5. Verify the complete Mini App flow with a real Telegram bot, owner account, channel and PostgreSQL instance.
6. Pin frontend dependencies, generate and commit the npm lockfile, and finish dependency/license inventory.
7. Finish deployment documentation, HTTPS setup, backup/restore and production monitoring.
8. Perform a security review of owner authentication, CORS, secrets and deployment configuration.

## Operational notes

- The bot polling process must run as a single instance.
- Production Mini App requires HTTPS.
- Never commit bot tokens, owner secrets or real `.env` files.
- Third-party source code has not been copied without license review.
