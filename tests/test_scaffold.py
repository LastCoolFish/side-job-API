from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError
from sqlalchemy.orm import configure_mappers

from app.core.config import Settings
from app.db.models import Base
from app.db.session import get_session


def test_mappers():
    configure_mappers()
    assert len(Base.metadata.tables) == 21
    for mapper in Base.registry.mappers:
        for link in mapper.relationships:
            assert link.lazy == "raise"
            assert link.back_populates


@pytest.mark.parametrize(
    "overrides",
    [
        {"postgres_password": ""},
        {"app_port": 65536},
        {"db_pool_size": 0},
        {"api_prefix": "api/"},
        {"log_level": "unknown"},
    ],
)
def test_bad_configuration(overrides):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **{"postgres_password": "test", **overrides})


@pytest.mark.asyncio
async def test_session_cleanup():
    session = AsyncMock()
    session.__aenter__.return_value = session
    request = SimpleNamespace(
        app=SimpleNamespace(state=SimpleNamespace(session_factory=lambda: session))
    )
    dep = get_session(request)
    assert await anext(dep) is session
    with pytest.raises(RuntimeError):
        await dep.athrow(RuntimeError("abort"))
    session.rollback.assert_awaited_once()
    session.__aexit__.assert_awaited_once()


def test_openapi(monkeypatch):
    monkeypatch.setenv("POSTGRES_PASSWORD", "test")
    from app.main import app

    assert app.openapi()["paths"] == {}
