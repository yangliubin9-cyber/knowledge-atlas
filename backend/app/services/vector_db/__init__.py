"""Vector DB provider 工厂：按 VECTOR_DB_PROVIDER 用 importlib 懒加载。

qdrant 由本项目实现；weaviate / milvus / relyt / pgvecto-rs / tencent / opensearch /
elasticsearch / analyticdb / lindorm 由并行适配器补齐。
"""
from __future__ import annotations

from app.services import load_adapter
from app.services.vector_db.base import SearchHit, VectorDBAdapter, VectorPoint


def get_vector_db_adapter(settings) -> VectorDBAdapter:
    return load_adapter("vector_db", settings.VECTOR_DB_PROVIDER, "VECTOR_DB_PROVIDER")(settings)


__all__ = ["VectorDBAdapter", "VectorPoint", "SearchHit", "get_vector_db_adapter"]
