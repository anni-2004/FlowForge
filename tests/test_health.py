import os
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.config import Settings

with patch.dict(os.environ, {}, clear=True):
    from app.main import app


@pytest.fixture(autouse=True)
def clean_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("APP_NAME", "DATABASE_URL", "REDIS_URL"):
        monkeypatch.delenv(name, raising=False)


def test_health_returns_ok_without_external_services() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_defaults_do_not_require_service_urls() -> None:
    settings = Settings.from_env()

    assert settings.app_name == "FlowForge"
    assert settings.database_url is None
    assert settings.redis_url is None


def test_reads_environment_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    values = {
        "APP_NAME": "Test app",
        "DATABASE_URL": "postgresql://db.example/test",
        "REDIS_URL": "redis://redis.example/0",
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)

    settings = Settings.from_env()

    assert settings.app_name == values["APP_NAME"]
    assert settings.database_url == values["DATABASE_URL"]
    assert settings.redis_url == values["REDIS_URL"]


@pytest.mark.parametrize("name", ["APP_NAME", "DATABASE_URL", "REDIS_URL"])
def test_rejects_empty_configured_values(
    monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    monkeypatch.setenv(name, " ")

    with pytest.raises(ValueError, match=name):
        Settings.from_env()