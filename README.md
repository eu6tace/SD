# TG Analytics Mini App

Персональная аналитика нескольких Telegram-каналов в Telegram Mini App.

## Статус

Начальный каркас V1. Основа: FastAPI + aiogram 3 + PostgreSQL + React/Vite. Сбор данных только через Telegram Bot API. MTProto/Telethon не входят в V1.

## Возможности текущего каркаса

- FastAPI health endpoint.
- Проверка Telegram Mini App `initData` на backend (HMAC-SHA256, проверка `auth_date`).
- Ограничение доступа одним владельцем через `OWNER_TELEGRAM_ID`.
- Aiogram bot с `/start` и кнопкой открытия Mini App.
- PostgreSQL + SQLAlchemy async + Alembic-ready layout.
- Базовые сущности каналов, снимков подписчиков, постов, реакций и обработанных updates.
- React + TypeScript + Vite интерфейс в стиле Dark Premium / фиолетовый акцент.
- Docker Compose для локального запуска.

## Быстрый старт

1. Скопируйте `.env.example` в `.env` и заполните `BOT_TOKEN`, `OWNER_TELEGRAM_ID`, `WEBAPP_URL`.
2. Запустите `docker compose up --build`.
3. Откройте API: `http://localhost:8000/health`.
4. Frontend в dev-режиме: `cd frontend && npm install && npm run dev`.

Для реального запуска Mini App Telegram требуется HTTPS URL. Для локальной проверки используйте HTTPS tunnel или dev-среду Telegram.

## Важные ограничения Bot API

Bot API не даёт полноценную историческую статистику канала: просмотры, пересылки и старую историю реакций нельзя считать доступными автоматически. Снимки подписчиков и реакций начинаем собирать после подключения бота. Неизвестные значения остаются `null`, а не превращаются в ноль.

## Безопасность

- Bot token хранится только на backend.
- Frontend не передаёт доверенный Telegram user ID: backend проверяет подписанный `initData`.
- Доступ разрешён только ID из `OWNER_TELEGRAM_ID`.
- Не коммитьте `.env`, Telegram credentials или session files.
