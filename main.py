import logging

import psycopg
from fastapi import FastAPI, Response, status

from settings import get_settings

settings = get_settings()

app = FastAPI(
    title="Planly",
    description="Приложение для управления подписками. API учебного проекта Planly.",
    version="0.2.0",
    docs_url="/docs" if settings.app_env == "dev" else None,
    redoc_url="/redoc" if settings.app_env == "dev" else None,
    openapi_url="/openapi.json" if settings.app_env == "dev" else None,
)

TEAM_NAME = "Planly"
logger = logging.getLogger("uvicorn.error")


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {"message": "Hello World"}


@app.get("/health", responses={503: {"description": "PostgreSQL недоступен"}})
def health_check(response: Response) -> dict[str, str]:
    """Проверить, отвечает ли PostgreSQL на запрос."""
    try:
        with psycopg.connect(
            settings.database_url.get_secret_value(),
            connect_timeout=settings.db_connect_timeout,
        ) as connection:
            connection.execute("SELECT 1")
    except psycopg.Error as error:
        logger.warning("PostgreSQL health check failed (%s)", type(error).__name__)
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unhealthy", "database": "unavailable"}

    return {"status": "healthy", "database": "ok"}


@app.get("/version")
async def version() -> dict[str, str]:
    """Версия приложения и команда-владелец."""
    return {"version": app.version, "team": TEAM_NAME}


@app.get("/subscriptions/statuses")
def subscription_statuses() -> dict[str, int]:
    with psycopg.connect(
        settings.database_url.get_secret_value(),
        connect_timeout=settings.db_connect_timeout,
    ) as connection:
        rows = connection.execute(
            "SELECT status, count(*) FROM subscriptions GROUP BY status"
        ).fetchall()
    return {subscription_status: count for subscription_status, count in rows}
