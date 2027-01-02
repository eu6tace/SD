# TG Analytics Mini App — ROADMAP

Единый план V1. Архитектура неизменна: Python + FastAPI + aiogram 3; React + TypeScript + Vite + Tailwind; PostgreSQL; SQLAlchemy 2 + Alembic; Telegram Mini App; один владелец; Bot API only в V1; MTProto/Telethon — только V2.

Статусы: DONE — реализовано и подтверждено; IN PROGRESS — выполняется; BLOCKED — требуется внешнее действие; TODO — ожидает выполнения.

## Этап 0. Исходный каркас и архитектура — DONE
- [x] tg-analytics-starter.zip использован как исходный каркас и перенесён в eu6tace/SD.
- [x] Docker Compose, backend/frontend и конфигурационные шаблоны.

## Этап 1. Безопасность владельца и подключение каналов — DONE
- [x] Проверка Telegram Mini App initData: подпись, срок действия, дубли ключей, owner ID.
- [x] Owner-only API каналов.
- [x] Проверка типа канала и прав администратора бота через Bot API.

## Этап 2. Сбор и хранение Bot API данных — DONE
- [x] PostgreSQL schema и Alembic migration.
- [x] Сбор новых/изменённых публикаций и агрегированных обновлений реакций.
- [x] Идемпотентность Telegram Updates в транзакции.
- [x] Периодические Official subscriber snapshots.
- [x] Ошибка одного канала не останавливает сбор остальных.
Ограничения: история только после подключения; нет backfill.

## Этап 3. API и достоверность аналитики — DONE
- [x] Dashboard summary и Official / Collected / Calculated / Unavailable.
- [x] Пагинированная история публикаций и история subscriber snapshots.
- [x] PostgreSQL integration tests: история, пагинация, 404, отключение канала, duplicate update claim и rollback/retry.
Проверка: CI run 82 — SUCCESS.

## Этап 4. Mini App интерфейс — DONE
- [x] Dark Premium dashboard, список каналов, публикации и последние реакции.
- [x] График истории подписчиков.
- [x] API истории агрегированных снимков реакций по публикациям.
- [x] График наблюдаемой динамики реакций с явным пояснением семантики точек.
- [x] CI run 91 подтвердил backend, frontend и PostgreSQL integration tests.

## Этап 5. Надёжность и воспроизводимость — IN PROGRESS
- [x] Разделены liveness и readiness endpoints; readiness проверяет PostgreSQL.
- [x] Health unit tests; CI run 99 прошёл.
- [x] Ограниченный retry/backoff Telegram API: сетевые/серверные ошибки и rate limit; Telegram retry_after соблюдается точно.
- [x] Retry helper и сборщик subscriber snapshots прошли Backend, Frontend и PostgreSQL CI jobs в run 107 (2026-12-31).
- [ ] Retry/backoff транзакций PostgreSQL для временных инфраструктурных ошибок с безопасным повтором всей транзакции.
- [ ] Зафиксировать frontend dependencies и добавить npm lockfile; перевести CI на npm ci.
- [x] Первичный аудит прямых зависимостей/лицензий и репозиторных lock/license файлов; подробности в [DEPENDENCY_AUDIT.md](DEPENDENCY_AUDIT.md). Полная транзитивная инвентаризация остаётся TODO до фиксации lockfiles.
- [ ] Security review CORS, initData, конфигурации и секретов.

## Этап 6. Выпуск V1 — TODO
- [ ] Live-проверка реального Telegram-бота, owner account, канала и PostgreSQL (отложена до возвращения владельца домой; не блокирует автоматическую разработку).
- [ ] HTTPS deployment, backup/restore и мониторинг.
- [ ] Проверка восстановления после рестарта и эксплуатационные инструкции.
- [ ] Финальный проверяемый V1 отчёт.

## Текущая позиция
Этапы 0–4 подтверждены предыдущими CI. Health checks подтверждены CI run 99. Telegram retry/backoff подтверждён всеми тремя заданиями CI run 107 (2026-12-31). Следующий приоритет — воспроизводимая установка frontend и аудит зависимостей.
