"""Redis 缓存适配器（redis.asyncio）。"""
from __future__ import annotations

import redis.asyncio as aioredis

from app.services.cache.base import CacheAdapter


class RedisCacheAdapter(CacheAdapter):
    def __init__(self, settings):
        self._settings = settings
        self._client = aioredis.Redis(
            host=settings.CACHE_HOST,
            port=settings.CACHE_PORT,
            password=settings.CACHE_PASSWORD or None,
            db=settings.CACHE_DB,
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=5,
        )

    async def get(self, key: str) -> str | None:
        return await self._client.get(key)

    async def set(self, key: str, value: str, ttl_seconds: int = 300) -> None:
        # 应用缓存必设 TTL
        await self._client.set(key, value, ex=max(1, int(ttl_seconds)))

    async def delete(self, key: str) -> None:
        await self._client.delete(key)

    async def health_check(self) -> None:
        await self._client.ping()

    async def aclose(self) -> None:
        await self._client.aclose()


Adapter = RedisCacheAdapter
