"""Vector DB provider 工厂：按 VECTOR_DB_PROVIDER 用 importlib 懒加载。

qdrant 由本项目实现；weaviate / milvus / relyt / pgvecto-rs / tencent / opensearch /
elasticsearch / analyticdb / lindorm 由并行适配器补齐（PENDING）。
"""
from __future__ import annotations

import importlib

from app.services.vector_db.base import SearchHit, VectorDBAdapter, VectorPoint


def get_vector_db_adapter(settings) -> VectorDBAdapter:
    provider = settings.VECTOR_DB_PROVIDER.strip().lower()
    module_name = f"app.services.vector_db.{provider.replace('-', '_')}"
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        raise ValueError(f"unsupported VECTOR_DB_PROVIDER: {provider!r} ({exc})") from exc
    adapter_cls = getattr(module, "Adapter", None)
    if adapter_cls is None:
        raise ValueError(f"vector db provider module {module_name} has no `Adapter` class")
    return adapter_cls(settings)


__all__ = ["VectorDBAdapter", "VectorPoint", "SearchHit", "get_vector_db_adapter"]
