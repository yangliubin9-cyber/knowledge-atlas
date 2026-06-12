"""MySQL 数据库适配器（provider: mysql）。

档位     : A 档
SDK      : asyncmy（异步驱动，pip install asyncmy）；pymysql（同步驱动，alembic 迁移用，pip install pymysql）
配置字段 : DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME / DB_POOL_SIZE / DB_SSL_MODE
已知限制 :
- startup_check 强制校验：库字符集 utf8mb4、会话时区 UTC、事务隔离级别 READ COMMITTED，
  不满足直接抛 RuntimeError（隔离级别由 engine_kwargs 的 isolation_level 下发）。
- DB_SSL_MODE=require 时只加密不校验服务端证书；verify-ca / verify-full 使用系统 CA。
"""

from __future__ import annotations

import importlib
import ssl
from typing import Any
from urllib.parse import quote_plus

from .base import DatabaseAdapter

_UTC_ALIASES = {"+00:00", "+0:00", "utc", "gmt"}


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（database provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class Adapter(DatabaseAdapter):
    """MySQL 适配器：mysql+asyncmy（async）/ mysql+pymysql（sync, alembic 用）。"""

    _ASYNC_DRIVER: tuple[str, str] = ("asyncmy", "asyncmy")
    _SYNC_DRIVER: tuple[str, str] = ("pymysql", "pymysql")
    _PROVIDER: str = "MySQL"

    def __init__(self, settings: Any) -> None:
        self._settings = settings

    # ------------------------------------------------------------------ URL
    def _build_url(self, driver: str) -> str:
        s = self._settings
        user = quote_plus(str(s.DB_USER))
        password = quote_plus(str(s.DB_PASSWORD))
        return (
            f"mysql+{driver}://{user}:{password}"
            f"@{s.DB_HOST}:{s.DB_PORT}/{s.DB_NAME}?charset=utf8mb4"
        )

    def get_async_url(self) -> str:
        module, pip_package = self._ASYNC_DRIVER
        _require(module, pip_package)  # 提前给出清晰的缺包报错
        return self._build_url(module)

    def get_sync_url(self) -> str:
        module, pip_package = self._SYNC_DRIVER
        _require(module, pip_package)
        return self._build_url(module)

    # --------------------------------------------------------- engine kwargs
    def engine_kwargs(self) -> dict:
        s = self._settings
        kwargs: dict[str, Any] = {
            "pool_size": int(getattr(s, "DB_POOL_SIZE", 5)),
            "pool_pre_ping": True,
            "pool_recycle": 3600,
            # 统一 READ COMMITTED，避免各 provider 默认隔离级别不一致
            "isolation_level": "READ COMMITTED",
        }
        ssl_mode = str(getattr(s, "DB_SSL_MODE", "") or "").strip().lower()
        if ssl_mode and ssl_mode not in {"disable", "disabled", "off", "none"}:
            context = ssl.create_default_context()
            if ssl_mode in {"require", "required", "prefer", "preferred"}:
                # 只加密、不校验证书
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
            kwargs["connect_args"] = {"ssl": context}
        return kwargs

    # ---------------------------------------------------------- startup 检查
    async def startup_check(self, conn: Any) -> None:
        await self._check_charset(conn)
        await self._check_timezone(conn)
        await self._check_isolation(conn)

    async def _scalar(self, conn: Any, sql: str) -> Any:
        from sqlalchemy import text  # SQLAlchemy 为核心依赖

        try:
            return (await conn.execute(text(sql))).scalar_one()
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(
                f"{self._PROVIDER} startup_check 查询失败（{sql}）：{exc}"
            ) from exc

    async def _check_charset(self, conn: Any) -> None:
        charset = str(await self._scalar(conn, "SELECT @@character_set_database"))
        if not charset.lower().startswith("utf8mb4"):
            raise RuntimeError(
                f"{self._PROVIDER} 数据库字符集必须为 utf8mb4，当前为 {charset!r}；"
                f"请用 utf8mb4 重建数据库或修改库级字符集"
            )

    async def _check_timezone(self, conn: Any) -> None:
        session_tz = str(await self._scalar(conn, "SELECT @@session.time_zone"))
        effective = session_tz
        if session_tz.upper() == "SYSTEM":
            effective = str(await self._scalar(conn, "SELECT @@system_time_zone"))
        if effective.strip().lower() not in _UTC_ALIASES:
            raise RuntimeError(
                f"{self._PROVIDER} 会话时区必须为 UTC（+00:00），当前为 {effective!r}；"
                f"请设置 time_zone='+00:00' 或在连接参数中指定"
            )

    async def _check_isolation(self, conn: Any) -> None:
        isolation = str(
            await self._scalar(conn, "SELECT @@session.transaction_isolation")
        )
        normalized = isolation.upper().replace("-", " ")
        if normalized != "READ COMMITTED":
            raise RuntimeError(
                f"{self._PROVIDER} 事务隔离级别必须为 READ COMMITTED，当前为 {isolation!r}；"
                f"请确认 engine_kwargs 的 isolation_level 已生效"
            )
