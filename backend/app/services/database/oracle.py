"""Oracle 数据库适配器（provider: oracle）。

档位     : B 档 —— 未经真实 Oracle 实例验证（无授权实例），交付前需在客户环境实测。
SDK      : oracledb（python-oracledb，pip install oracledb），thin 模式免装 Oracle 客户端；
           同一驱动同时提供同步与异步两种 dialect。
URL      : async → oracle+oracledb_async://user:pass@host:port/?service_name=DB_NAME
           sync  → oracle+oracledb://...（alembic 用）
配置字段 : DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME（作 service_name）/
           DB_POOL_SIZE / DB_SSL_MODE
已知限制 :
- 需要 SQLAlchemy >= 2.0.31（提供 oracledb_async dialect）。
- startup_check 校验数据库字符集 AL32UTF8（需要对 nls_database_parameters 的查询权限）。
- Oracle 默认隔离级别即 READ COMMITTED，不另行下发 isolation_level。
- DB_SSL_MODE 非 disable 时应由 DBA 侧配置 tcps 监听，本适配器不注入证书参数。
"""

from __future__ import annotations

import importlib
from typing import Any
from urllib.parse import quote_plus

from .base import DatabaseAdapter


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（Oracle provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class Adapter(DatabaseAdapter):
    """Oracle 适配器：oracle+oracledb_async（async）/ oracle+oracledb（sync）。"""

    _PROVIDER: str = "Oracle"

    def __init__(self, settings: Any) -> None:
        self._settings = settings

    # ------------------------------------------------------------------ URL
    def _build_url(self, dialect: str) -> str:
        s = self._settings
        user = quote_plus(str(s.DB_USER))
        password = quote_plus(str(s.DB_PASSWORD))
        service_name = quote_plus(str(s.DB_NAME))
        return (
            f"oracle+{dialect}://{user}:{password}"
            f"@{s.DB_HOST}:{s.DB_PORT}/?service_name={service_name}"
        )

    def get_async_url(self) -> str:
        _require("oracledb", "oracledb")
        return self._build_url("oracledb_async")

    def get_sync_url(self) -> str:
        _require("oracledb", "oracledb")
        return self._build_url("oracledb")

    # --------------------------------------------------------- engine kwargs
    def engine_kwargs(self) -> dict:
        s = self._settings
        return {
            "pool_size": int(getattr(s, "DB_POOL_SIZE", 5)),
            "pool_pre_ping": True,
            "pool_recycle": 3600,
        }

    # ---------------------------------------------------------- startup 检查
    async def startup_check(self, conn: Any) -> None:
        from sqlalchemy import text  # SQLAlchemy 为核心依赖

        try:
            charset = (
                await conn.execute(
                    text(
                        "SELECT value FROM nls_database_parameters "
                        "WHERE parameter = 'NLS_CHARACTERSET'"
                    )
                )
            ).scalar_one()
        except Exception as exc:
            raise RuntimeError(
                f"Oracle startup_check 查询 NLS_CHARACTERSET 失败："
                f"{exc}（请确认当前用户对 nls_database_parameters 有查询权限）"
            ) from exc
        if str(charset).upper() != "AL32UTF8":
            raise RuntimeError(
                f"Oracle 数据库字符集必须为 AL32UTF8，当前为 {charset!r}；"
                f"请联系 DBA 确认建库字符集"
            )
