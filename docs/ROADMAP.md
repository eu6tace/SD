# TG Analytics Mini App — ROADMAP

Единый план V1. Архитектурные решения зафиксированы в README и не пересматриваются:
Python + FastAPI + aiogram 3; React + TypeScript + Vite + Tailwind; PostgreSQL;
SQLAlchemy 2 + Alembic; Telegram Mini App; один владелец; Bot API only в V1;
MTProto/Telethon — только V2.

Статусы: DONE — реализовано и подтверждено проверкой; IN PROGRESS — выполняется;
BLOCKED — требуется внешнее действие/доступ; TODO — ожидает выполнения.

## Этап 0. Исходный каркас и архитектура — DONE
- [x] Использовать tg-analytics-starter.zip как исходный каркас.
- [x] Перенести структуру в eu6tace/SD без смены согласованного стека.
- [x] Docker Compose, backend/frontend и конфигурационные шаблоны.
Проверка: структура репозитория и production build/backend CI существуют.

## Этап 1. Безопасность владельца и подключение каналов — DONE
- [x] Проверка подписи Telegram Mini App initData, срока действия и owner ID.
- [x] Owner-only API каналов.
- [x] Проверка канала и прав администратора бота через Bot API.
Проверка: backend unit tests в GitHub Actions run 75 прошли.
Зависимости: нет.

## Этап 2. Сбор и хранение Bot API данных — DONE
- [x] PostgreSQL schema и Alembic initial migration.
- [x] Сбор новых/изменённых публикаций и агрегированных обновлений реакций.
- [x] Идемпотентность Telegram Updates.
- [x] Периодические официальные снимки количества подписчиков.
- [x] Ошибки по отдельным каналам журналируются, сбор остальных продолжается.
Проверка: unit tests run 75 и PostgreSQL migration smoke test run 75 прошли.
Ограничение: данные собираются только после подключения бота; история задним числом недоступна.

## Этап 3. API и достоверность аналитики — IN PROGRESS
- [x] Dashboard summary и маркировка Official / Collected / Calculated / Unavailable.
- [x] API истории публикаций с пагинацией.
- [x] API истории снимков подписчиков.
- [x] [Частично] Интеграционные тесты истории на PostgreSQL добавлены; требуется подтверждение CI.
- [ ] Интеграционные тесты жизненного цикла канала, транзакций коллектора и идемпотентности на PostgreSQL — расширены проверками disable_channel, повторного update_id и rollback claim; ожидают CI.
Проверка: run 78 — frontend build и backend unit tests прошли; PostgreSQL миграции прошли, два API tests passed, один failed из-за asyncpg connection pool reuse across event loops. Исправление опубликовано, ожидает CI. Live-проверка Telegram отложена до возвращения владельца домой и не блокирует автоматическую разработку.
Зависимости: PostgreSQL service job.

## Этап 4. Mini App интерфейс — IN PROGRESS
- [x] Dark Premium dashboard и список каналов.
- [x] Просмотр собранных публикаций и последних реакций.
- [x] График истории подписчиков.
- [ ] График динамики реакций по собранным снимкам.
Проверка: frontend production build run 75 прошёл.
Зависимости: API истории реакций и только реально собранные данные.

## Этап 5. Надёжность и воспроизводимость — TODO
- [ ] Retry/backoff и health checks коллектора/планировщика.
- [ ] Зафиксировать версии frontend dependencies и добавить npm lockfile.
- [ ] Провести инвентаризацию зависимостей и лицензий.
- [ ] Проверить безопасность CORS, initData, конфигурации и секретов.
Проверка: не начинался.

## Этап 6. Выпуск V1 — TODO
- [ ] Проверить полный сценарий с реальным Telegram-ботом, owner account, каналом и PostgreSQL.
- [ ] Подготовить HTTPS deployment, backup/restore и мониторинг.
- [ ] Проверить восстановление после перезапуска и эксплуатационные инструкции.
- [ ] Выпустить проверяемый V1 статус с известными ограничениями Bot API.
Блокировка: для live-проверки и production deployment потребуются доступ к Telegram-боту/каналу и инфраструктуре владельца.

## Текущая позиция
Последний подтверждённый блок: PostgreSQL migration smoke test + backend tests + frontend build (run 75).
Текущий этап: Этап 3 — интеграционные тесты API на PostgreSQL.
Следующая задача: подтвердить исправление asyncpg pool lifecycle; затем добавить PostgreSQL tests коллектора и идемпотентности. Live-проверка Telegram и production окружения отложена до возвращения владельца домой.
