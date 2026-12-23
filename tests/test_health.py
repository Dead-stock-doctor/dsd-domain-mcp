import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.settings import settings
from app.tools import TOOLS

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"service": "domain_mcp", "status": "ok"}


async def test_tools_are_todo():
    assert set(TOOLS) == {"get_at_risk_batches", "get_stock", "get_day_context", "get_lessons", "get_posteriors"}
    with pytest.raises(NotImplementedError):
        await TOOLS["get_stock"]()


def test_settings_load():
    assert settings.env == "dev" and settings.log_level
