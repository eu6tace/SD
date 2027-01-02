# CHANGELOG

История ведётся по фактически опубликованным изменениям. Детали проверок и статусы задач — в ROADMAP.md и STATUS.md.

## 2027-01-02
- Re-audited main at efddaacaba28ef30568a90df9e10025af1da123d. GitHub Actions run 110 completed successfully: Backend tests, Frontend build and PostgreSQL migration/integration tests all SUCCESS.
- Added docs/DEPENDENCY_AUDIT.md: initial frontend/backend manifest and license-file audit. Confirmed no frontend package-lock.json and no root LICENSE; exact/transitive dependency inventory remains open.

## 2027-01-01
- Проверены GitHub Actions run 106 и 107 для предыдущих изменений retry: Backend tests, Frontend build и PostgreSQL migrations/integration tests — SUCCESS.
- Retry/backoff Telegram API helper и его использование при сборе subscriber count теперь подтверждены CI run 107 (commit d644fc83b187e63ed8e14f302805647ec36f9adf).
- Зафиксирован следующий приоритет этапа 5: npm lockfile + npm ci, затем inventory лицензий и security review.

## 2026-12-27
- Добавлен GitHub Actions PostgreSQL 16 migration smoke test.
- Run 75 для commit 23669823: Backend tests — success; Frontend build — success; PostgreSQL migration smoke test — success.
- Добавлен первый блок PostgreSQL integration tests для API истории подписчиков и публикаций: порядок снимков, пагинация, последние собранные реакции, 404 для неизвестного канала. Проверка ожидает CI.
- Создан единый ROADMAP на основании фактического STATUS и истории коммитов; ранее ROADMAP/CHANGELOG в репозитории отсутствовали.

## 2026-12-26
- 48e7b58: добавлен график истории подписчиков в Mini App.
- 9bf6885: стили панели истории подписчиков.

## 2026-12-25
- d62eefd: API истории публикаций и снимков подписчиков.
- 7293e71: просмотр собранных публикаций в Mini App.
- 0ca7013, 90d832a: журналирование ошибок планировщика и сбора снимков.
- 1a06349: стили истории публикаций.

## 2026-12-27 — verification baseline
- Run 72: backend tests и frontend build прошли.
- Run 73: backend tests и frontend build прошли.
- Run 75: backend tests, frontend build и PostgreSQL migration smoke test прошли.
- CI run 78: frontend build and backend unit tests passed; PostgreSQL migrations passed; history API integration tests: 2 passed, 1 failed. Root cause: pooled asyncpg connection crossed asyncio.run event loops. Added engine pool disposal between tests; awaiting rerun.
- Live Telegram and production physical checks deferred until owner returns home; automated CI and implementation continue.

## 2026-12-28
- CI run 82 for commit f3c8544: Backend tests, Frontend build and PostgreSQL migration/integration tests all SUCCESS; Stage 3 is now DONE.
- f0e75a0: added owner-protected API for collected per-post reaction snapshot history (bounded 1–365 days).
- 31604a9: added PostgreSQL integration test for grouping emoji counts into per-post reaction snapshots.
- 1e1f851: added Mini App reaction-history chart with explicit semantics; points are not presented as a channel-wide total.
- fa8989a: added responsive styling for the chart.
- CI for the reaction-history block is queued/in progress; no success claim until all jobs complete.

## 2026-12-29
- CI run 91 for fb847b8: Backend tests, Frontend build and PostgreSQL migration/integration tests all SUCCESS.
- 36cab07: separated process liveness from database readiness; /health/ready executes SELECT 1 and returns HTTP 503 when PostgreSQL is unavailable.
- 5e39885: added tests for liveness, healthy readiness and database-unavailable readiness.
- CI run 96 exposed a backend test collection error: Settings requires BOT_TOKEN, OWNER_TELEGRAM_ID and WEBAPP_URL at import time. PostgreSQL integration and frontend jobs passed.
- ac52281: health tests now set safe non-secret placeholders before importing the application.

## 2026-12-31
- Verified CI run 99 for commit 2122d0a: Backend tests, Frontend build, PostgreSQL migrations/integration tests all SUCCESS.
- b62e603: added bounded async retry helper for transient Telegram network/server/rate-limit errors.
- 40b88a9: subscriber count requests now use retry helper.
- 3e0d401, ba6c295, 442acade: retry tests added; Telegram retry_after is respected exactly rather than shortened to the local exponential-backoff cap.
- CI runs 106 and 107 completed successfully. Run 107 verified backend tests, frontend build and PostgreSQL migration/integration tests for commit d644fc83b187e63ed8e14f302805647ec36f9adf.
