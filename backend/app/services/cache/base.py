"""Cache 统一接口。key 命名规范：knowledge-atlas:<域>:<实体>；应用缓存必设 TTL。"""
from __future__ import annotations

from abc import ABC, abstractmethod


class CacheAdapter(ABC):
    @abstractmethod
    async def get(self, key: str) -> str | None: ...

    @abstractmethod
    async def set(self, key: str, value: str, ttl_seconds: int = 300) -> None: ...

    @abstractmethod
    async def delete(self, key: str) -> None: ...

    @abstractmethod
    async def health_check(self) -> None: ...
