"""Cache provider 工厂：按 CACHE_PROVIDER 用 importlib 懒加载。"""
from __future__ import annotations

import importlib

from app.services.cache.base import CacheAdapter


def get_cache_adapter(settings) -> CacheAdapter:
    provider = settings.CACHE_PROVIDER.strip().lower()
    module_name = f"app.services.cache.{provider.replace('-', '_')}"
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        raise ValueError(f"unsupported CACHE_PROVIDER: {provider!r} ({exc})") from exc
    adapter_cls = getattr(module, "Adapter", None)
    if adapter_cls is None:
        raise ValueError(f"cache provider module {module_name} has no `Adapter` class")
    return adapter_cls(settings)


__all__ = ["CacheAdapter", "get_cache_adapter"]
