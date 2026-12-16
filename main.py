import logging
import os

import psycopg
from fastapi import FastAPI, Response, status

app = FastAPI(
    title="Planly",
    description="Приложение для управления подписками. API учебного проекта Planly.",
    version="0.2.0",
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
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unhealthy", "database": "DATABASE_URL is not set"}

    try:
        with psycopg.connect(database_url, connect_timeout=3) as connection:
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
