# Развёртывание Planly

На Linux-сервере нужны Docker с Compose v2, `curl` и `python3`. Направьте DNS-запись на сервер. Разрешите входящие подключения к 80 и 443 и используйте SSH для администрирования. Compose публикует только порты Caddy.

В GitHub Packages должен быть образ `ghcr.io/benedibiskit/planly` с тегом `sha-<полный SHA>` опубликованного коммита, содержащего изменения практики №7. Если пакет приватный, заранее выполните вход в GHCR с правом чтения пакета.

```sh
cd deploy
umask 077
cp .env.example .env
chmod 600 .env
```

В `.env` укажите действительный DNS-хост без схемы и порта в `APP_DOMAIN` и стойкий локальный пароль из латинских букв и цифр в `POSTGRES_PASSWORD`. При повторном деплое используйте текущий пароль роли PostgreSQL. Изменение значения в `.env` само по себе пароль существующей базы не меняет.

```sh
sh deploy.sh sha-<полный SHA>
```

Скрипт загружает готовый образ, ждёт PostgreSQL, применяет миграции, обновляет стек и проверяет `/health` по HTTPS. Caddy получает сертификат автоматически. Для этого DNS должен быть доступен извне, а порты 80 и 443 принимать подключения.

## Проверка с клиентской машины

```sh
curl -i http://<домен>/health
curl -i https://<домен>/health
curl -i https://<домен>/docs
curl -i -H 'X-Request-ID: planly-review-7' https://<домен>/health
```

Ожидаются редирект на HTTPS, HTTP 200 на `/health`, HTTP 404 на `/docs` и ответ с `X-Request-ID: planly-review-7`. На сервере журнал запроса можно найти командой `APP_IMAGE_TAG=sha-<полный SHA> docker compose logs app | grep planly-review-7`. JSON-запись содержит `timestamp`, `level`, `request_id`, `method`, `path`, `status_code` и `duration_ms`.
