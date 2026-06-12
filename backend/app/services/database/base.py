"""Database 统一接口（铁律二：业务代码只调本接口，禁止 import 具体 SDK）。"""
from __future__ import annotations

from abc import ABC, abstractmethod


class DatabaseAdapter(ABC):
    """数据库 provider 适配器统一接口。"""

    # 就绪探活 SQL（方言差异由子类覆写，如 Oracle 的 SELECT 1 FROM DUAL）
    _HEALTH_CHECK_SQL: str = "SELECT 1"

    @abstractmethod
    def get_async_url(self) -> str:
        """SQLAlchemy async 连接串（应用运行时用）。"""

    @abstractmethod
    def get_sync_url(self) -> str:
        """SQLAlchemy sync 连接串（alembic 用）。"""

    @abstractmethod
    def engine_kwargs(self) -> dict:
        """create_async_engine 额外参数（连接池等）。"""

    @abstractmethod
    async def startup_check(self, conn) -> None:
        """启动期字符集/时区校验，不符抛 RuntimeError。"""

    async def health_check(self, conn) -> None:
        """就绪探针 DB 探活（默认 SELECT 1）。"""
        from sqlalchemy import text  # SQLAlchemy 为核心依赖

        await conn.execute(text(self._HEALTH_CHECK_SQL))
