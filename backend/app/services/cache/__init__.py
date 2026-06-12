"""Cache provider 工厂：按 CACHE_PROVIDER 用 importlib 懒加载。"""
from __future__ import annotations

from app.services import load_adapter
from app.services.cache.base import CacheAdapter


def get_cache_adapter(settings) -> CacheAdapter:
    return load_adapter("cache", settings.CACHE_PROVIDER, "CACHE_PROVIDER")(settings)


__all__ = ["CacheAdapter", "get_cache_adapter"]
