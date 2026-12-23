from fastapi.testclient import TestClient

from app.main import app
from app.settings import settings


def test_health():
    assert TestClient(app).get("/health").json() == {"service": "domain_mcp", "status": "ok"}


def test_settings_load():
    assert settings.env == "dev" and settings.log_level
