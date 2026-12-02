import os

import httpx
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app.core.config import Settings
from app.db.session import create_engine
from app.main import create_app


@pytest.fixture(scope="session")
def database_settings():
    raw = os.environ.get("TEST_DATABASE_URL")
    if not raw:
        pytest.skip("Set TEST_DATABASE_URL to a disposable PostgreSQL database ending in _test")
    url = make_url(raw)
    if url.drivername != "postgresql+asyncpg" or not (url.database or "").endswith("_test"):
        pytest.fail("TEST_DATABASE_URL must point to a PostgreSQL database ending in _test")

    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("DATABASE_URL", raw)
        config = Config("alembic.ini")
        command.upgrade(config, "head")
        command.check(config)
    return Settings(database_url=raw)


@pytest.fixture
async def database(database_settings):
    engine = create_engine(database_settings.database_url)

    async def clear():
        async with engine.begin() as connection:
            await connection.execute(text("TRUNCATE submissions, opportunities"))

    try:
        await clear()
        yield engine
    finally:
        await clear()
        await engine.dispose()


@pytest.fixture
async def client(database, database_settings):
    app = create_app(database_settings)
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            yield client
