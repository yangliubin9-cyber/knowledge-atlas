"""测试环境：ENV=test（lifespan 跳过外部依赖连接），DB 相关用 sqlite+aiosqlite。"""
from __future__ import annotations

import os

# 必须在 import app.* 之前设置（Settings 为 lru_cache 单例）
os.environ["ENV"] = "test"
os.environ["DB_PASSWORD"] = "test-password"
os.environ["APP_SECRET_KEY"] = "test-secret-key-0123456789abcdef"
os.environ.setdefault("LOG_LEVEL", "WARNING")

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.main import create_app
from app.models import Base


@pytest.fixture(scope="session")
def client():
    app = create_app()
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest_asyncio.fixture
async def sqlite_session_factory():
    """sqlite+aiosqlite 内存库 session 工厂（repo 层测试用）。"""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    await engine.dispose()
