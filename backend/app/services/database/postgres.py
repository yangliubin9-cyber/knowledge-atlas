"""PostgreSQL 适配器（asyncpg 驱动 / psycopg2 sync 给 alembic）。"""
from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import URL

from app.services.database.base import DatabaseAdapter


class PostgresAdapter(DatabaseAdapter):
    def __init__(self, settings):
        self._settings = settings

    def _url(self, drivername: str) -> str:
        s = self._settings
        return URL.create(
            drivername,
            username=s.DB_USER,
            password=s.DB_PASSWORD,
            host=s.DB_HOST,
            port=s.DB_PORT,
            database=s.DB_NAME,
        ).render_as_string(hide_password=False)

    def get_async_url(self) -> str:
        return self._url("postgresql+asyncpg")

    def get_sync_url(self) -> str:
        return self._url("postgresql+psycopg2")

    def engine_kwargs(self) -> dict:
        s = self._settings
        return {
            "pool_size": s.DB_POOL_SIZE,
            "max_overflow": 5,
            "pool_pre_ping": True,
            "pool_recycle": 1800,
            # asyncpg 接受 sslmode 风格字符串：disable/allow/prefer/require/verify-ca/verify-full
            "connect_args": {"ssl": s.DB_SSL_MODE, "timeout": 10},
        }

    async def startup_check(self, conn) -> None:
        enc = (await conn.execute(text("SHOW server_encoding"))).scalar()
        if str(enc).upper() not in {"UTF8", "UTF-8"}:
            raise RuntimeError(f"postgres server_encoding must be UTF8, got {enc!r}")
        tz = (await conn.execute(text("SHOW timezone"))).scalar()
        if str(tz) not in {"UTC", "Etc/UTC", "GMT"}:
            raise RuntimeError(f"postgres timezone must be UTC, got {tz!r}")


# 工厂约定：模块内必须暴露 Adapter 类
Adapter = PostgresAdapter
