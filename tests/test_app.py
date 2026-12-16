import os
from collections.abc import Iterator

import psycopg
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    from settings import get_settings

    monkeypatch.setenv("APP_ENV", "dev")
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/planly")
    get_settings.cache_clear()
    from main import app

    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


@pytest.mark.parametrize(
    ("path", "payload"),
    [
        ("/", {"message": "Hello World"}),
        ("/version", {"version": "0.2.0", "team": "Planly"}),
    ],
)
def test_json_routes(client: TestClient, path: str, payload: dict[str, str]) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert response.json() == payload


def test_api_documentation(client: TestClient) -> None:
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200
    assert client.get("/openapi.json").json()["info"]["version"] == "0.2.0"


def test_health_unavailable(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unavailable(*args: object, **kwargs: object) -> None:
        raise psycopg.OperationalError("test database outage")

    monkeypatch.setattr(psycopg, "connect", unavailable)
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "unhealthy", "database": "unavailable"}


def test_health_and_migration(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("Set TEST_DATABASE_URL to a migrated PostgreSQL database")

    import main
    from settings import Settings

    monkeypatch.setattr(main, "settings", Settings(DATABASE_URL=database_url))
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "database": "ok"}

    with psycopg.connect(database_url) as connection:
        row = connection.execute(
            "SELECT to_regclass('public.subscriptions')"
        ).fetchone()
        assert row is not None
        assert row[0] == "subscriptions"


def test_subscription_statuses(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("Set TEST_DATABASE_URL to a migrated PostgreSQL database")

    import main
    from settings import Settings

    monkeypatch.setattr(main, "settings", Settings(DATABASE_URL=database_url))
    response = client.get("/subscriptions/statuses")
    assert response.status_code == 200
    assert response.json() == {}
