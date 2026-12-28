# TG Analytics Mini App — ROADMAP

Единый план V1. Архитектура неизменна: Python + FastAPI + aiogram 3; React + TypeScript + Vite + Tailwind; PostgreSQL; SQLAlchemy 2 + Alembic; Telegram Mini App; один владелец; Bot API only в V1; MTProto/Telethon — только V2.

Статусы: DONE — реализовано и подтверждено; IN PROGRESS — выполняется; BLOCKED — требуется внешнее действие; TODO — ожидает выполнения.

## Этап 0. Исходный каркас и архитектура — DONE
- [x] tg-analytics-starter.zip использован как исходный каркас и перенесён в eu6tace/SD.
- [x] Docker Compose, backend/frontend и конфигурационные шаблоны.
Проверка: структура репозитория и CI build/test.

## Этап 1. Безопасность владельца и подключение каналов — DONE
- [x] Проверка Telegram Mini App initData: подпись, срок действия, дубли ключей, owner ID.
- [x] Owner-only API каналов.
- [x] Проверка типа канала и прав администратора бота через Bot API.
Проверка: GitHub Actions backend unit tests.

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
Проверка: CI run 82 (2026-12-27) — Backend, Frontend, PostgreSQL migration + integration tests: SUCCESS.
Run: https://github.com/eu6tace/SD/actions/runs/52097520014

## Этап 4. Mini App интерфейс — IN PROGRESS
- [x] Dark Premium dashboard, список каналов, публикации и последние реакции.
- [x] График истории подписчиков.
- [x] API истории агрегированных снимков реакций по публикациям.
- [x] График наблюдаемой динамики реакций с явным пояснением семантики точек.
- [ ] Подтвердить новые API/UI изменения в CI и исправить выявленные ошибки.
Ограничение графика: каждая точка — сумма реакций одной публикации в конкретном полученном update, а не общий показатель канала.

## Этап 5. Надёжность и воспроизводимость — TODO
- [ ] Retry/backoff, health checks коллектора и планировщика.
- [ ] Зафиксировать frontend dependencies и добавить npm lockfile.
- [ ] Инвентаризация зависимостей и лицензий.
- [ ] Security review CORS, initData, конфигурации и секретов.

## Этап 6. Выпуск V1 — TODO
- [ ] Live-проверка реального Telegram-бота, owner account, канала и PostgreSQL (отложена до возвращения владельца домой; не блокирует автоматическую разработку).
- [ ] HTTPS deployment, backup/restore и мониторинг.
- [ ] Проверка восстановления после рестарта и эксплуатационные инструкции.
- [ ] Финальный проверяемый V1 отчёт.

## Текущая позиция
Этап 3 закрыт по успешному run 82. Выполнен блок API + Mini App истории реакций; его CI ещё выполняется. Следующий блок после CI — надёжность и воспроизводимость (этап 5).
