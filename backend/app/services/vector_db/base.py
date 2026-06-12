"""Vector DB 统一接口。"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class VectorPoint:
    id: str
    vector: list[float]
    payload: dict


@dataclass
class SearchHit:
    id: str
    score: float
    payload: dict


class VectorDBAdapter(ABC):
    @abstractmethod
    async def ensure_collection(self, name: str, dim: int, metric: str) -> None: ...

    @abstractmethod
    async def upsert(self, collection: str, points: list[VectorPoint]) -> None: ...

    @abstractmethod
    async def search(
        self, collection: str, vector: list[float], top_k: int, filter: dict | None = None
    ) -> list[SearchHit]: ...

    @abstractmethod
    async def delete(self, collection: str, ids: list[str]) -> None: ...

    @abstractmethod
    async def count(self, collection: str) -> int: ...

    @abstractmethod
    async def drop_collection(self, name: str) -> None: ...

    @abstractmethod
    async def health_check(self) -> None: ...
