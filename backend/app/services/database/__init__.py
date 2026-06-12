"""Database provider 工厂：按 DATABASE_PROVIDER 用 importlib 懒加载。

模块约定：app.services.database.<provider> 内必须有 `Adapter` 类。
postgres 由本项目实现；mysql / oracle / tidb 由并行适配器补齐。
"""
from __future__ import annotations

from app.services import load_adapter
from app.services.database.base import DatabaseAdapter


def get_database_adapter(settings) -> DatabaseAdapter:
    return load_adapter("database", settings.DATABASE_PROVIDER, "DATABASE_PROVIDER")(settings)


__all__ = ["DatabaseAdapter", "get_database_adapter"]
