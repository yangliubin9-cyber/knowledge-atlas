"""Database provider 工厂：按 DATABASE_PROVIDER 用 importlib 懒加载。

模块约定：app.services.database.<provider> 内必须有 `Adapter` 类。
postgres 由本项目实现；mysql / oracle / tidb 由并行适配器补齐（PENDING）。
"""
from __future__ import annotations

import importlib

from app.services.database.base import DatabaseAdapter


def get_database_adapter(settings) -> DatabaseAdapter:
    provider = settings.DATABASE_PROVIDER.strip().lower()
    module_name = f"app.services.database.{provider.replace('-', '_')}"
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        raise ValueError(f"unsupported DATABASE_PROVIDER: {provider!r} ({exc})") from exc
    adapter_cls = getattr(module, "Adapter", None)
    if adapter_cls is None:
        raise ValueError(f"database provider module {module_name} has no `Adapter` class")
    return adapter_cls(settings)


__all__ = ["DatabaseAdapter", "get_database_adapter"]
