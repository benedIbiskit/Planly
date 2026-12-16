# Planly

Planly — приложение для управления подписками. Проект поможет хранить сведения о сервисах, стоимости и датах следующих платежей, чтобы планировать расходы. В практике №1 подготовлены правила командной работы и минимальный backend на FastAPI.

## Команда

- [Егор (EgorMokretsov)](https://github.com/EgorMokretsov) — разработка backend, подготовка ADR.
- [Владислав Журавлев (benedIbiskit)](https://github.com/benedIbiskit) — владелец репозитория, координация проекта и настройки GitHub.
- Артем Потапов — участник разработки и ревью. GitHub-логин будет добавлен позже; после его получения владелец пригласит Артема в репозиторий.

Канал связи — [Issues проекта](https://github.com/benedIbiskit/Planly/issues) и обсуждения Pull Request.

## Стек технологий

- Python 3.12 — окружение разработки и контейнер. Минимальная версия проекта — Python 3.11.
- FastAPI — HTTP API и автоматическая документация OpenAPI.
- Uvicorn — сервер приложения.
- Git и GitHub — версии кода и Code Review.
- PostgreSQL 16, Docker Compose и uv — база данных, запуск стека и зависимости.

## Статус

Проект в разработке. В ветках практик реализованы базовое API, контейнерный запуск с PostgreSQL, миграция таблицы подписок, CI и конфигурация развёртывания через Caddy. CRUD подписок и публичное развёртывание ещё предстоят.

## Установка и запуск

Клонируйте репозиторий и выполняйте команды из его корня.

```bash
git clone https://github.com/benedIbiskit/Planly.git
cd Planly
```

### Запуск через Docker Compose

Нужны запущенный Docker Engine, Compose v2 и свободный порт 8000.

1. Создайте `.env` рядом с `compose.yaml`.

   ```bash
   cp .env.example .env
   ```

   В PowerShell используйте `Copy-Item .env.example .env`.
   Замените `changeme` в `.env` своим локальным паролем из латинских букв и цифр.
   Если порт 8000 занят, укажите, например, `APP_PORT=8001`.

2. Запустите стек.

   ```bash
   docker compose up --build
   ```

3. Во втором терминале проверьте состояние базы и ответ API.

   ```bash
   docker compose ps
   curl -i http://127.0.0.1:8000/health
   ```

   В PowerShell используйте `curl.exe -i http://127.0.0.1:8000/health`.
   У сервиса `db` ожидается состояние `healthy`. API возвращает HTTP 200 и
   `{"status":"healthy","database":"ok"}`. Если поменяли `APP_PORT`, используйте его в URL.

`Ctrl+C` останавливает запущенный в терминале стек. Команда `docker compose down` удаляет
контейнеры и сохраняет том базы. Для проверки холодного старта на одноразовых данных
выполните `docker compose down -v`, затем снова `docker compose up --build`.
Ключ `-v` удаляет данные базы. Изменение пароля уже инициализированной базы требует смены
пароля роли PostgreSQL либо пересоздания одноразового тома.

### Локальная разработка без Docker

Установите [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync --locked
uv run --locked uvicorn main:app --reload
```

Перед локальным запуском задайте `DATABASE_URL` для своей PostgreSQL. Без неё приложение завершится при старте с ошибкой конфигурации. При недоступной базе `/health` возвращает HTTP 503.

В Compose режим задаётся через `APP_ENV` в `.env`: в `dev` доступен `/docs`, в `prod` он возвращает HTTP 404. После изменения режима повторите `docker compose up -d`.

### API

| Адрес | Результат |
| --- | --- |
| `GET /` | `{"message": "Hello World"}` |
| `GET /health` | HTTP 200 и `{"status":"healthy","database":"ok"}` при доступной PostgreSQL. HTTP 503 при отсутствии подключения. |
| `GET /version` | `{"version": "0.2.0", "team": "Planly"}` |
| `/docs` | Swagger UI в `dev`. В `prod` — HTTP 404. |
| `/openapi.json` | Схема в `dev`. В `prod` — HTTP 404. |

[Снимок схемы OpenAPI](docs/openapi.json) доступен в репозитории.

Версия API — **0.2.0**, имя команды — **Planly**. Источник версии один: `app.version`; он используется в `GET /version`, OpenAPI и Swagger UI.

Пример запроса в PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/version
```

Ожидаемые поля: `version = 0.2.0`, `team = Planly`. В `/openapi.json` поле `info.version` также равно `0.2.0`; в `/docs` отображается та же версия.

Для остановки сервера нажмите `Ctrl+C`. Окружение `.venv/` создаёт uv. Оно исключено из Git.

## Развёртывание

[Инструкция для сервера](deploy/README.md) описывает запуск готового образа из GHCR, настройку Caddy, проверку HTTPS и поиск запроса в JSON-логах.

## Архитектурные решения

| ADR | Статус |
| --- | --- |
| [001 — Стратегия ветвления](docs/adr/001-branching-strategy.md) | Принято |
| [002 — Менеджер зависимостей](docs/adr/002-dependency-manager.md) | Принято |
| [003 — Конфигурация](docs/adr/003-configuration.md) | Предложено |
| [004 — Проверки CI](docs/adr/004-ci-pipeline.md) | Предложено |
| [005 — Тесты, миграции и образы](docs/adr/005-tests-and-images.md) | Предложено |
| [006 — Серверное развёртывание](docs/adr/006-server-deployment.md) | Предложено |

## Участие в разработке

Правила ветвления, коммитов и ревью: [CONTRIBUTING.md](CONTRIBUTING.md).
Отчёт практики №1: [docs/practice-1.md](docs/practice-1.md). Он сохраняет состояние на момент подготовки; фактическое слияние подтверждается [PR №1](https://github.com/benedIbiskit/Planly/pull/1).

Материалы защиты — [чек-лист](docs/defense-checklist.md) и [сценарий репетиции](docs/defense-rehearsal.md).

## Лицензия

[MIT](LICENSE).
