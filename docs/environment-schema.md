# Схема окружения Planly

## 1. Сервисы

| Сервис | Образ или сборка | Порт хоста → контейнера | Том | Порядок запуска |
| --- | --- | --- | --- | --- |
| `app` | `Dockerfile`, Python 3.12 | `127.0.0.1:${APP_PORT:-8000} → 8000` | — | После перехода `db` в состояние `healthy` |
| `db` | `postgres:16` | Только внутри сети Compose, `5432` | `pgdata:/var/lib/postgresql/data` | Готовность по TCP через `pg_isready`, каждые 5 с, таймаут 3 с, 10 попыток, стартовый период 30 с |

## 2. Переменные окружения

| Переменная | Где используется | Источник |
| --- | --- | --- |
| `APP_PORT` | Compose публикует порт API | `.env`, по умолчанию `8000` |
| `POSTGRES_PASSWORD` | PostgreSQL и подстановка в строку подключения | Локальный `.env`. В `.env.example` указан пример |
| `POSTGRES_USER` | `db` | `postgres` в Compose |
| `POSTGRES_DB` | `db` | `planly` в Compose |
| `DATABASE_URL` | `app` | `postgresql://postgres:${POSTGRES_PASSWORD}@db:5432/planly` из Compose |

## 3. Сеть и хранение

Compose разрешает имя `db` внутри общей сети. Приложение обращается к `db:5432`. API доступен с хоста через loopback. У PostgreSQL 16 путь данных — `/var/lib/postgresql/data`. Именованный том сохраняется при `docker compose down` и удаляется при `docker compose down -v`.

## 4. Готовность и отказ базы

`pg_isready` проверяет доступность серверного TCP-порта PostgreSQL. `condition: service_healthy` задаёт порядок старта. После запуска API проверяет подключение запросом `SELECT 1` при каждом обращении к `GET /health`. При отказе базы API отвечает HTTP 503. После восстановления соединения маршрут снова отдаёт HTTP 200.

## 5. История изменений

| Дата | Изменение |
| --- | --- |
| 2026-12-16 | Зафиксированы сервисы Planly, доступ к базе через `db`, том PostgreSQL 16, TCP-проверка готовности и публикация API на loopback. Конфигурация синхронизирована с `compose.yaml`. |
