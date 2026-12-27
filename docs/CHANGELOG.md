# CHANGELOG

История ведётся по фактически опубликованным изменениям. Детали проверок и статусы задач — в ROADMAP.md и STATUS.md.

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
